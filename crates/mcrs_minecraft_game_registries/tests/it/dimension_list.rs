use mcrs_minecraft_dimension::Dimension;
use mcrs_minecraft_game_registries::dimension::{DimensionEntry, Dimensions, bake, bake_list};
use mcrs_minecraft_game_registries::registry_load::test_registries;
use mcrs_minecraft_game_registries::worldgen::chunk_generator::ChunkGenerator;
use mcrs_minecraft_game_registries::worldgen::world_preset::WorldPreset;
use mcrs_minecraft_registries::{Registries, Resolver};
use mcrs_minecraft_resource::ResourceKeyBuf;

use crate::common::WithFiles;

fn key(name: &str) -> ResourceKeyBuf<Dimension> {
    ResourceKeyBuf::from_location(name.parse().unwrap())
}

fn normal() -> Dimensions {
    let presets = test_registries()
        .registry::<WorldPreset>()
        .expect("the presets are loaded");
    let id = presets
        .by_name(
            &mcrs_minecraft_game_registries::world_preset_keys::NORMAL
                .location()
                .to_buf(),
        )
        .expect("the normal preset is loaded");
    presets.get(id).unwrap().dimensions.clone()
}

fn without_the_local_pack() -> Registries {
    WithFiles::over_assets()
        .hiding("mcrs/datapacks/mcrs")
        .load()
        .unwrap_or_else(|error| panic!("{error}"))
        .0
}

fn debug_dimension(set: &Registries, dimension_type: &str) -> DimensionEntry {
    DimensionEntry {
        dimension_type: set
            .id(&ResourceKeyBuf::from_location(
                dimension_type.parse().unwrap(),
            ))
            .expect("the dimension type is loaded"),
        generator: ChunkGenerator::Debug,
    }
}

fn baked(base: &Dimensions, set: &Registries) -> Vec<(ResourceKeyBuf<Dimension>, DimensionEntry)> {
    bake(base, set).expect("a list with an overworld bakes")
}

fn names(list: &[(ResourceKeyBuf<Dimension>, DimensionEntry)]) -> Vec<&str> {
    list.iter().map(|(key, _)| key.as_str()).collect()
}

#[test]
fn an_empty_dimension_list_from_the_plugin_is_refused() {
    let text = bake_list(&Dimensions::new(), &without_the_local_pack()).unwrap_err();
    assert!(text.contains("minecraft:dimension"), "{text}");
}

#[test]
fn a_dimension_list_without_the_overworld_is_refused() {
    let mut without_overworld = normal();
    without_overworld.remove(&key("minecraft:overworld"));
    let set = without_the_local_pack();
    for (case, base) in [
        ("without the overworld", without_overworld),
        ("empty", Dimensions::new()),
    ] {
        let text = bake(&base, &set).unwrap_err();
        assert!(text.contains("minecraft:dimension"), "{case}: {text}");
        assert!(text.contains("minecraft:overworld"), "{case}: {text}");
    }
}

#[test]
fn the_baked_order_ignores_input_order() {
    let set = test_registries();
    let entry = debug_dimension(set, "minecraft:overworld");
    let mut base = normal();
    base.remove(&key("minecraft:the_end"));
    for name in ["z:last", "a:first", "minecraft:the_end", "m:middle"] {
        base.insert(key(name), entry.clone());
    }

    assert_eq!(
        names(&baked(&base, set)),
        [
            "minecraft:overworld",
            "minecraft:the_nether",
            "minecraft:the_end",
            "a:first",
            "z:last",
            "m:middle",
        ]
    );
}

#[test]
fn a_registry_dimension_the_base_does_not_name_is_left_out() {
    let set = crate::loaded_registries::load_shipped_and(
        "minecraft/dimension",
        &[(
            "pack_only",
            r#"{"type":"minecraft:overworld","generator":{"type":"minecraft:debug"}}"#.to_owned(),
        )],
    )
    .unwrap_or_else(|report| panic!("{report}"));
    let base = normal();
    let list = baked(&base, &set);

    assert_eq!(
        names(&list),
        [
            "minecraft:overworld",
            "minecraft:the_nether",
            "minecraft:the_end"
        ]
    );
    assert!(!names(&list).contains(&"minecraft:pack_only"));
}

#[test]
fn a_base_dimension_the_registry_does_not_hold_is_kept() {
    let set = without_the_local_pack();
    let entry = debug_dimension(&set, "minecraft:overworld");
    let mut base = normal();
    base.insert(key("test:extra"), entry.clone());
    let list = baked(&base, &set);

    assert_eq!(
        names(&list),
        [
            "minecraft:overworld",
            "minecraft:the_nether",
            "minecraft:the_end",
            "test:extra",
        ]
    );
    assert_eq!(list[3].1, entry);
}

#[test]
fn a_data_pack_dimension_replaces_the_preset_entry_of_its_key() {
    let set = crate::loaded_registries::load_shipped_and(
        "minecraft/dimension",
        &[(
            "overworld",
            r#"{"type":"minecraft:overworld_caves","generator":{"type":"minecraft:debug"}}"#
                .to_owned(),
        )],
    )
    .unwrap_or_else(|report| panic!("{report}"));
    let base = normal();
    let list = baked(&base, &set);

    assert_eq!(
        names(&list),
        [
            "minecraft:overworld",
            "minecraft:the_nether",
            "minecraft:the_end"
        ]
    );
    assert_eq!(
        list[0].1,
        debug_dimension(&set, "minecraft:overworld_caves")
    );
    assert_ne!(list[0].1, base[&key("minecraft:overworld")]);
    assert_eq!(list[1].1, base[&key("minecraft:the_nether")]);
    assert_eq!(list[2].1, base[&key("minecraft:the_end")]);
}
