use std::path::{Path, PathBuf};

use mcrs_minecraft_biome_file::BiomeFile;
use mcrs_minecraft_dimension_environment::dimension_type::DimensionTypeFile;
use mcrs_minecraft_engine_registries::test_corpus;
use mcrs_minecraft_game_registries::dimension::DimensionEntry;
use mcrs_minecraft_game_registries::registry_load::test_registries;
use mcrs_minecraft_registries::Named;
use mcrs_minecraft_survival::{
    SHAPE_PATH, TEMPLATE_PATH, TavernError, TavernPredicates, TavernShape, asset, check_registries,
    validate,
};
use mcrs_minecraft_worldgen_density::router::NoiseGeneratorSettings;
use mcrs_minecraft_worldgen_feature::pool::TemplatePool;
use mcrs_minecraft_worldgen_feature::template::{Template, TemplateBlock};
use mcrs_minecraft_worldgen_feature::template_file::decode_template;
use mcrs_minecraft_worldgen_structure::{Structure, StructureSet};
use serde::de::DeserializeOwned;

fn pack_root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../../assets/mcrs/datapacks/mcrs")
}

fn read_json<T: DeserializeOwned>(root: &Path, relative: &str) -> T {
    let path = root.join(relative);
    let bytes = std::fs::read(&path).unwrap_or_else(|error| panic!("{}: {error}", path.display()));
    serde_json::from_slice(&bytes).unwrap_or_else(|error| panic!("{}: {error}", path.display()))
}

fn served(path: &str) -> Vec<u8> {
    asset(path).unwrap_or_else(|| panic!("{path}: the builtin asset is not served"))
}

fn predicates() -> TavernPredicates<'static> {
    TavernPredicates::new(test_registries(), &test_corpus().0)
        .unwrap_or_else(|error| panic!("{error}"))
}

fn validate_shape(shape: &TavernShape, template: &Template) -> Result<(), TavernError> {
    let predicates = predicates();
    validate(
        shape,
        template,
        |id| predicates.is_door(id),
        |state| predicates.is_solid(state),
    )
}

#[test]
fn the_tavern_files_load_and_the_template_agrees_with_the_shape() {
    let root = pack_root();
    let _: DimensionEntry<Named> = read_json(&root, "minecraft/dimension/overworld.json");
    let _: DimensionTypeFile<Named> = read_json(&root, "mcrs/dimension_type/tavern.json");
    let _: BiomeFile<Named> = read_json(&root, "mcrs/worldgen/biome/tavern.json");
    let _: Structure = read_json(&root, "mcrs/worldgen/structure/tavern.json");
    let _: StructureSet = read_json(&root, "mcrs/worldgen/structure_set/tavern.json");
    let _: TemplatePool = read_json(&root, "mcrs/worldgen/template_pool/tavern.json");
    let _: NoiseGeneratorSettings = read_json(&root, "mcrs/worldgen/noise_settings/tavern.json");

    check_registries(test_registries()).unwrap_or_else(|error| panic!("{error}"));

    let shape = serde_json::from_slice::<TavernShape>(&served(SHAPE_PATH))
        .unwrap_or_else(|error| panic!("{SHAPE_PATH}: {error}"));
    let template = decode_template(&served(TEMPLATE_PATH))
        .unwrap_or_else(|error| panic!("{TEMPLATE_PATH}: {error}"));
    validate_shape(&shape, &template).unwrap_or_else(|error| panic!("{error}"));
}

#[test]
fn a_shape_whose_door_is_not_a_door_is_refused() {
    let shape = serde_json::from_slice::<TavernShape>(&served(SHAPE_PATH))
        .unwrap_or_else(|error| panic!("{SHAPE_PATH}: {error}"));
    let broken = TavernShape {
        door: shape.spawn,
        spawn: shape.door,
        arrival: shape.arrival,
    };
    let template = decode_template(&served(TEMPLATE_PATH))
        .unwrap_or_else(|error| panic!("{TEMPLATE_PATH}: {error}"));
    assert!(
        matches!(
            validate_shape(&broken, &template),
            Err(TavernError::DoorNotADoor { .. })
        ),
        "the spawn position does not hold a door block"
    );
}

#[test]
fn a_spawn_above_the_door_is_not_a_free_position() {
    let shape = serde_json::from_slice::<TavernShape>(&served(SHAPE_PATH))
        .unwrap_or_else(|error| panic!("{SHAPE_PATH}: {error}"));
    let above = TavernShape {
        spawn: [shape.door[0], shape.door[1] + 2, shape.door[2]],
        ..shape
    };
    let template = decode_template(&served(TEMPLATE_PATH))
        .unwrap_or_else(|error| panic!("{TEMPLATE_PATH}: {error}"));
    assert!(
        matches!(
            validate_shape(&above, &template),
            Err(TavernError::NotFree { position }) if position == above.spawn
        ),
        "a spawn whose floor is the door is not a free position"
    );
}

#[test]
fn a_position_at_the_i32_extreme_is_a_shape_error() {
    let shape = serde_json::from_slice::<TavernShape>(&served(SHAPE_PATH))
        .unwrap_or_else(|error| panic!("{SHAPE_PATH}: {error}"));
    let template = decode_template(&served(TEMPLATE_PATH))
        .unwrap_or_else(|error| panic!("{TEMPLATE_PATH}: {error}"));
    let cases = [
        (
            TavernShape {
                door: [0, i32::MAX, 0],
                ..shape
            },
            [0, i32::MAX, 0],
        ),
        (
            TavernShape {
                spawn: [0, i32::MIN, 0],
                ..shape
            },
            [0, i32::MIN, 0],
        ),
    ];
    for (broken, position) in cases {
        assert!(
            matches!(
                validate_shape(&broken, &template),
                Err(TavernError::Position { position: reported }) if reported == position
            ),
            "the position {position:?} at the i32 extreme is refused, not wrapped"
        );
    }
}

#[test]
fn an_explicit_air_block_at_the_spawn_is_a_free_position() {
    let shape = serde_json::from_slice::<TavernShape>(&served(SHAPE_PATH))
        .unwrap_or_else(|error| panic!("{SHAPE_PATH}: {error}"));
    let mut template = decode_template(&served(TEMPLATE_PATH))
        .unwrap_or_else(|error| panic!("{TEMPLATE_PATH}: {error}"));
    let spawn = TavernShape::local(shape.spawn)
        .unwrap_or_else(|| panic!("the spawn position is expressible inside the template"));
    template.blocks.push(TemplateBlock {
        nbt: None,
        pos: spawn,
        state: 0,
    });
    validate_shape(&shape, &template)
        .unwrap_or_else(|error| panic!("an explicit air block is a free position: {error}"));
}
