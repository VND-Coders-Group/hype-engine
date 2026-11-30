use std::collections::BTreeMap;

use mcrs_minecraft_block::block_keys::Block;
use mcrs_minecraft_core::VERSION;
use mcrs_minecraft_nbt::nbt_compress::to_gzip_bytes_vec;
use mcrs_minecraft_resource::ResourceLocationBuf;
use mcrs_minecraft_worldgen_feature::template::{PaletteState, Template, TemplateBlock};
use serde::{Deserialize, Serialize};

pub const SHAPE_PATH: &str = "mcrs/tavern/shape.json";
pub const TEMPLATE_PATH: &str = "mcrs/structure/tavern.nbt";
pub const ORIGIN: [i32; 3] = [0, -1, 0];

const SPAWN: [i32; 3] = [0, 0, 0];
const DOOR: [i32; 3] = [2, 0, 2];
const ARRIVAL: [i32; 3] = [1, 0, 2];

const SIZE: [i32; 3] = [5, 5, 5];
const FLOOR: i32 = 0;
const CEILING: i32 = 4;
const PILLARS: [[i32; 2]; 4] = [[1, 1], [1, 3], [3, 1], [3, 3]];

const PLANKS: usize = 1;
const DOOR_LOWER: usize = 2;
const DOOR_UPPER: usize = 3;
const CEILING_SLAB: usize = 4;

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub struct TavernShape {
    pub door: [i32; 3],
    pub spawn: [i32; 3],
    pub arrival: [i32; 3],
}

impl TavernShape {
    pub(crate) fn canonical() -> Self {
        Self {
            door: DOOR,
            spawn: SPAWN,
            arrival: ARRIVAL,
        }
    }

    pub fn local(absolute: [i32; 3]) -> Option<[i32; 3]> {
        Some([
            absolute[0].checked_sub(ORIGIN[0])?,
            absolute[1].checked_sub(ORIGIN[1])?,
            absolute[2].checked_sub(ORIGIN[2])?,
        ])
    }
}

pub fn asset(path: &str) -> Option<Vec<u8>> {
    match path {
        TEMPLATE_PATH => template_bytes(&TavernShape::canonical()),
        SHAPE_PATH => serde_json::to_vec(&TavernShape::canonical()).ok(),
        _ => mcrs_minecraft_worldgen_builtin::asset(path),
    }
}

fn template_bytes(shape: &TavernShape) -> Option<Vec<u8>> {
    let template = template(shape);
    to_gzip_bytes_vec(&template).ok()
}

fn template(shape: &TavernShape) -> Template {
    let mut blocks = Vec::new();
    for x in 0..SIZE[0] {
        for z in 0..SIZE[2] {
            blocks.push(block([x, FLOOR, z], PLANKS));
            blocks.push(block([x, CEILING, z], CEILING_SLAB));
        }
    }
    for [x, z] in PILLARS {
        for y in 1..CEILING {
            blocks.push(block([x, y, z], PLANKS));
        }
    }
    if let Some(door) = TavernShape::local(shape.door) {
        blocks.push(block(door, DOOR_LOWER));
        if let Some(above) = door[1].checked_add(1) {
            blocks.push(block([door[0], above, door[2]], DOOR_UPPER));
        }
    }
    Template {
        size: SIZE,
        entities: Vec::new(),
        blocks,
        palette: Some(palette()),
        palettes: None,
        data_version: VERSION.world_version,
    }
}

fn block(pos: [i32; 3], state: usize) -> TemplateBlock {
    TemplateBlock {
        nbt: None,
        pos,
        state: i32::try_from(state).unwrap_or_default(),
    }
}

fn palette() -> Vec<PaletteState> {
    vec![
        state(Block::Air),
        state(Block::SprucePlanks),
        door("lower"),
        door("upper"),
        ceiling_slab(),
    ]
}

fn ceiling_slab() -> PaletteState {
    let properties = [("type", "bottom"), ("waterlogged", "false")]
        .into_iter()
        .map(|(key, value)| (key.to_owned(), value.to_owned()))
        .collect::<BTreeMap<String, String>>();
    PaletteState {
        id: Block::SpruceSlab.location().to_buf(),
        properties: Some(properties),
    }
}

fn state(block: Block) -> PaletteState {
    PaletteState {
        id: block.location().to_buf(),
        properties: None,
    }
}

fn door(half: &str) -> PaletteState {
    let properties = [
        ("facing", "north"),
        ("half", half),
        ("hinge", "left"),
        ("open", "false"),
        ("powered", "false"),
    ]
    .into_iter()
    .map(|(key, value)| (key.to_owned(), value.to_owned()))
    .collect::<BTreeMap<String, String>>();
    PaletteState {
        id: Block::OakDoor.location().to_buf(),
        properties: Some(properties),
    }
}

pub(crate) fn template_state(template: &Template, local: [i32; 3]) -> Option<&PaletteState> {
    let palette = match (&template.palette, &template.palettes) {
        (Some(palette), _) => palette.as_slice(),
        (None, Some(palettes)) => palettes.first()?.as_slice(),
        (None, None) => return None,
    };
    let placed = template.blocks.iter().find(|block| block.pos == local)?;
    palette.get(usize::try_from(placed.state).ok()?)
}

pub(crate) fn palette_id(id: &ResourceLocationBuf) -> Option<Block> {
    Block::ALL
        .iter()
        .copied()
        .find(|block| block.location() == id.as_str())
}
