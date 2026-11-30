use std::path::Path;

use bevy_app::{App, AppExit, Plugin};
use bevy_asset::AssetServer;
use bevy_asset::io::AssetSourceId;
use bevy_ecs::message::MessageWriter;
use bevy_ecs::prelude::Res;
use bevy_state::prelude::*;
use bevy_tasks::block_on;
use mcrs_minecraft_assets::AppState;
use mcrs_minecraft_assets::asset::read_whole;
use mcrs_minecraft_biome::source::BiomeSource;
use mcrs_minecraft_biome_file::BiomeFile;
use mcrs_minecraft_block::block_keys::Block;
use mcrs_minecraft_block::block_tag_keys;
use mcrs_minecraft_block::definition::{BlockDefinitions, BlockStateFlags, Blocks};
use mcrs_minecraft_dimension_environment::dimension_type::DimensionTypeFile;
use mcrs_minecraft_game_registries::dimension::DimensionEntry;
use mcrs_minecraft_game_registries::worldgen::chunk_generator::ChunkGenerator;
use mcrs_minecraft_registries::{CurrentRegistries, Registries, Tags};
use mcrs_minecraft_resource::{ResourceLocation, ResourceLocationBuf, TagId, rl};
use mcrs_minecraft_worldgen_density::router::NoiseGeneratorSettings;
use mcrs_minecraft_worldgen_feature::pool::TemplatePool;
use mcrs_minecraft_worldgen_feature::template::{PaletteState, Template};
use mcrs_minecraft_worldgen_feature::template_file::{TemplateFileError, decode_template};
use mcrs_minecraft_worldgen_structure::{Structure, StructureSet};
use thiserror::Error;

use crate::tavern_asset::{self, TavernShape, palette_id, template_state};

const DIMENSION_PATH: &str = "minecraft/dimension/overworld.json";
const DIMENSION_TYPE_PATH: &str = "mcrs/dimension_type/tavern.json";
const BIOME_PATH: &str = "mcrs/worldgen/biome/tavern.json";
const STRUCTURE_PATH: &str = "mcrs/worldgen/structure/tavern.json";
const STRUCTURE_SET_PATH: &str = "mcrs/worldgen/structure_set/tavern.json";
const TEMPLATE_POOL_PATH: &str = "mcrs/worldgen/template_pool/tavern.json";
const NOISE_SETTINGS_PATH: &str = "mcrs/worldgen/noise_settings/tavern.json";
const DOORS_PATH: &str = "minecraft/tags/block/doors.json";

#[derive(Debug, Error)]
#[non_exhaustive]
pub enum TavernError {
    #[error("{path}: the registry holds no {entry}")]
    Registry {
        path: &'static str,
        entry: &'static str,
    },
    #[error("{path}: the overworld does not use mcrs:tavern")]
    DimensionType { path: &'static str },
    #[error("{path}: the overworld is not a noise generator")]
    Generator { path: &'static str },
    #[error("{path}: the generator does not use the mcrs:tavern noise settings")]
    Settings { path: &'static str },
    #[error("{path}: the biomes are not mcrs:tavern")]
    BiomeSource { path: &'static str },
    #[error(
        "{path}: the noise settings name a spawn target, so the tavern cannot sit at the origin"
    )]
    SpawnTarget { path: &'static str },
    #[error("{path}: the asset source is unavailable: {reason}")]
    Source { path: &'static str, reason: String },
    #[error("{path}: {reason}")]
    Read { path: &'static str, reason: String },
    #[error("{path}: {source}")]
    Json {
        path: &'static str,
        source: serde_json::Error,
    },
    #[error("{path}: {source}")]
    Template {
        path: &'static str,
        source: TemplateFileError,
    },
    #[error("the hearth door position {position:?} holds {block}")]
    DoorNotADoor {
        position: [i32; 3],
        block: ResourceLocationBuf,
    },
    #[error("the {position:?} is not a free position")]
    NotFree { position: [i32; 3] },
    #[error("the arrival position {position:?} is not next to the hearth door {door:?}")]
    ArrivalNotNextToDoor { position: [i32; 3], door: [i32; 3] },
    #[error("the position {position:?} cannot be expressed inside the tavern template")]
    Position { position: [i32; 3] },
}

pub struct TavernPlugin;

impl Plugin for TavernPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(OnEnter(AppState::Playing), validate_tavern);
    }
}

fn validate_tavern(
    registries: Option<Res<CurrentRegistries>>,
    asset_server: Option<Res<AssetServer>>,
    blocks: Option<Res<Blocks>>,
    mut exit: MessageWriter<AppExit>,
) {
    let (Some(registries), Some(asset_server), Some(blocks)) = (registries, asset_server, blocks)
    else {
        return;
    };
    if let Err(error) = check(&registries, &asset_server, &blocks) {
        tracing::error!("the tavern does not load: {error}");
        exit.write(AppExit::error());
    } else {
        tracing::info!("minecraft:overworld holds the mcrs:tavern structure");
    }
}

fn check(
    registries: &Registries,
    asset_server: &AssetServer,
    definitions: &BlockDefinitions,
) -> Result<(), TavernError> {
    check_registries(registries)?;
    let shape =
        serde_json::from_slice::<TavernShape>(&read(asset_server, tavern_asset::SHAPE_PATH)?)
            .map_err(|source| TavernError::Json {
                path: tavern_asset::SHAPE_PATH,
                source,
            })?;
    let template =
        decode_template(&read(asset_server, tavern_asset::TEMPLATE_PATH)?).map_err(|source| {
            TavernError::Template {
                path: tavern_asset::TEMPLATE_PATH,
                source,
            }
        })?;
    let predicates = TavernPredicates::new(registries, definitions)?;
    validate(
        &shape,
        &template,
        |id| predicates.is_door(id),
        |state| predicates.is_solid(state),
    )
}

pub struct TavernPredicates<'a> {
    tags: Tags<Block>,
    doors: TagId<Block>,
    definitions: &'a BlockDefinitions,
}

impl<'a> TavernPredicates<'a> {
    pub fn new(
        registries: &Registries,
        definitions: &'a BlockDefinitions,
    ) -> Result<Self, TavernError> {
        let tags = registries.tags::<Block>().ok_or(TavernError::Registry {
            path: DOORS_PATH,
            entry: "minecraft:doors",
        })?;
        let doors = tags
            .id(block_tag_keys::DOORS)
            .ok_or(TavernError::Registry {
                path: DOORS_PATH,
                entry: "minecraft:doors",
            })?;
        Ok(Self {
            tags,
            doors,
            definitions,
        })
    }

    #[must_use]
    pub fn is_door(&self, id: &ResourceLocationBuf) -> bool {
        palette_id(id).is_some_and(|block| self.tags.contains(self.doors, block.id()))
    }

    #[must_use]
    pub fn is_solid(&self, state: &PaletteState) -> bool {
        palette_id(&state.id)
            .is_some_and(|block| block != Block::Air && !self.tags.contains(self.doors, block.id()))
            && solid(self.definitions, state)
    }
}

fn solid(definitions: &BlockDefinitions, state: &PaletteState) -> bool {
    let Some(entry) = definitions.block(state.id.as_str()) else {
        return false;
    };
    let id = state
        .properties
        .as_ref()
        .map_or(entry.default_state_id, |properties| {
            properties
                .iter()
                .fold(entry.default_state_id, |id, (name, value)| {
                    entry.with_text(id, name, value).unwrap_or(id)
                })
        });
    definitions
        .state(id)
        .flags
        .contains(BlockStateFlags::LEGACY_SOLID)
}

pub fn check_registries(registries: &Registries) -> Result<(), TavernError> {
    let dimensions = registries
        .registry::<DimensionEntry>()
        .ok_or(TavernError::Registry {
            path: DIMENSION_PATH,
            entry: "minecraft:overworld",
        })?;
    let overworld =
        dimensions
            .by_name(rl!("minecraft:overworld"))
            .ok_or(TavernError::Registry {
                path: DIMENSION_PATH,
                entry: "minecraft:overworld",
            })?;
    let entry = dimensions.get(overworld).ok_or(TavernError::Registry {
        path: DIMENSION_PATH,
        entry: "minecraft:overworld",
    })?;
    check_dimension_type(registries, entry)?;
    check_noise_settings(registries, entry)?;
    check_biome(registries, entry)?;
    check_presence(registries)
}

fn check_dimension_type(
    registries: &Registries,
    entry: &DimensionEntry,
) -> Result<(), TavernError> {
    let types = registries
        .registry::<DimensionTypeFile>()
        .ok_or(TavernError::Registry {
            path: DIMENSION_TYPE_PATH,
            entry: "mcrs:tavern",
        })?;
    let tavern_type = types
        .by_name(rl!("mcrs:tavern"))
        .ok_or(TavernError::Registry {
            path: DIMENSION_TYPE_PATH,
            entry: "mcrs:tavern",
        })?;
    if entry.dimension_type == tavern_type {
        Ok(())
    } else {
        Err(TavernError::DimensionType {
            path: DIMENSION_PATH,
        })
    }
}

fn check_noise_settings(
    registries: &Registries,
    entry: &DimensionEntry,
) -> Result<(), TavernError> {
    let settings =
        registries
            .registry::<NoiseGeneratorSettings>()
            .ok_or(TavernError::Registry {
                path: NOISE_SETTINGS_PATH,
                entry: "mcrs:tavern",
            })?;
    let settings_id = settings
        .by_name(rl!("mcrs:tavern"))
        .ok_or(TavernError::Registry {
            path: NOISE_SETTINGS_PATH,
            entry: "mcrs:tavern",
        })?;
    let ChunkGenerator::Noise(noise) = &entry.generator else {
        return Err(TavernError::Generator {
            path: DIMENSION_PATH,
        });
    };
    if noise.settings != settings_id {
        return Err(TavernError::Settings {
            path: DIMENSION_PATH,
        });
    }
    let noise_settings = settings.get(settings_id).ok_or(TavernError::Registry {
        path: NOISE_SETTINGS_PATH,
        entry: "mcrs:tavern",
    })?;
    if !noise_settings.spawn_target.is_empty() {
        return Err(TavernError::SpawnTarget {
            path: NOISE_SETTINGS_PATH,
        });
    }
    Ok(())
}

fn check_biome(registries: &Registries, entry: &DimensionEntry) -> Result<(), TavernError> {
    let biomes = registries
        .registry::<BiomeFile>()
        .ok_or(TavernError::Registry {
            path: BIOME_PATH,
            entry: "mcrs:tavern",
        })?;
    let biome = biomes
        .by_name(rl!("mcrs:tavern"))
        .ok_or(TavernError::Registry {
            path: BIOME_PATH,
            entry: "mcrs:tavern",
        })?;
    let ChunkGenerator::Noise(noise) = &entry.generator else {
        return Err(TavernError::Generator {
            path: DIMENSION_PATH,
        });
    };
    match &noise.biome_source {
        BiomeSource::Fixed { biome: source } if *source == biome => Ok(()),
        _ => Err(TavernError::BiomeSource {
            path: DIMENSION_PATH,
        }),
    }
}

fn check_presence(registries: &Registries) -> Result<(), TavernError> {
    for (path, found) in [
        (
            STRUCTURE_PATH,
            present::<Structure>(registries, rl!("mcrs:tavern")),
        ),
        (
            STRUCTURE_SET_PATH,
            present::<StructureSet>(registries, rl!("mcrs:tavern")),
        ),
        (
            TEMPLATE_POOL_PATH,
            present::<TemplatePool>(registries, rl!("mcrs:tavern")),
        ),
    ] {
        if !found {
            return Err(TavernError::Registry {
                path,
                entry: "mcrs:tavern",
            });
        }
    }
    Ok(())
}

fn present<V: mcrs_minecraft_resource::RegistryValue + 'static>(
    registries: &Registries,
    name: ResourceLocation<'_>,
) -> bool {
    registries
        .registry::<V>()
        .is_some_and(|registry| registry.by_name(name).is_some())
}

fn read(asset_server: &AssetServer, path: &'static str) -> Result<Vec<u8>, TavernError> {
    let source = asset_server
        .get_source(AssetSourceId::Default)
        .map_err(|error| TavernError::Source {
            path,
            reason: error.to_string(),
        })?;
    block_on(read_whole(source.reader(), Path::new(path))).map_err(|error| TavernError::Read {
        path,
        reason: error.to_string(),
    })
}

pub fn validate(
    shape: &TavernShape,
    template: &Template,
    is_door: impl Fn(&ResourceLocationBuf) -> bool,
    is_solid: impl Fn(&PaletteState) -> bool,
) -> Result<(), TavernError> {
    let door = local(template, shape.door)?;
    match template_state(template, door) {
        Some(state) if is_door(&state.id) => {}
        Some(state) => {
            return Err(TavernError::DoorNotADoor {
                position: shape.door,
                block: state.id.clone(),
            });
        }
        None => {
            return Err(TavernError::DoorNotADoor {
                position: shape.door,
                block: rl!("minecraft:air").to_buf(),
            });
        }
    }
    free(template, shape.spawn, &is_solid)?;
    free(template, shape.arrival, &is_solid)?;
    let touches = i64::from(shape.arrival[0]).abs_diff(i64::from(shape.door[0]))
        + i64::from(shape.arrival[1]).abs_diff(i64::from(shape.door[1]))
        + i64::from(shape.arrival[2]).abs_diff(i64::from(shape.door[2]));
    if touches != 1 {
        return Err(TavernError::ArrivalNotNextToDoor {
            position: shape.arrival,
            door: shape.door,
        });
    }
    Ok(())
}

fn free(
    template: &Template,
    position: [i32; 3],
    is_solid: &impl Fn(&PaletteState) -> bool,
) -> Result<(), TavernError> {
    let at = local(template, position)?;
    let below = position[1]
        .checked_sub(1)
        .ok_or(TavernError::Position { position })?;
    let below = local(template, [position[0], below, position[2]])?;
    let clear =
        template_state(template, at).is_none_or(|state| Block::Air.location() == state.id.as_str());
    let floor = template_state(template, below).is_some_and(is_solid);
    if clear && floor {
        Ok(())
    } else {
        Err(TavernError::NotFree { position })
    }
}

fn local(template: &Template, position: [i32; 3]) -> Result<[i32; 3], TavernError> {
    let local = TavernShape::local(position).ok_or(TavernError::Position { position })?;
    let fits = local
        .iter()
        .zip(template.size)
        .all(|(&value, size)| value >= 0 && value < size);
    if fits {
        Ok(local)
    } else {
        Err(TavernError::Position { position })
    }
}
