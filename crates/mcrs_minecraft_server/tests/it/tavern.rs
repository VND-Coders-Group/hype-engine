use std::path::{Path, PathBuf};

use bevy_app::{App, PluginGroup};
use bevy_ecs::entity::Entity;
use bevy_ecs::world::World;
use bevy_math::DVec3;
use bytes::Bytes;
use mcrs_minecraft_block::block_keys::Block;
use mcrs_minecraft_block::block_tag_keys;
use mcrs_minecraft_block::definition::Blocks;
use mcrs_minecraft_engine::bus::{InboundPlayerPacket, PacketPayload};
use mcrs_minecraft_engine::muxer::dim_inputs::DimInputs;
use mcrs_minecraft_engine::muxer::game_packets::GAME_SERVERBOUND;
use mcrs_minecraft_engine_server::{Placement, runner};
use mcrs_minecraft_engine_world::session::PlayerSession;
use mcrs_minecraft_engine_world::world::storage::section::SectionIndex;
use mcrs_minecraft_engine_world::world::storage::section_stage::SectionStage;
use mcrs_minecraft_network::metrics::PacketDispatcher;
use mcrs_minecraft_network::{ConnectionState, Instant};
use mcrs_minecraft_protocol::uuid::Uuid;
use mcrs_minecraft_protocol::{Bounded, Encode, Packet};
use mcrs_minecraft_protocol_game::serverbound::{
    ClientCommandAction, ServerboundChatCommand, ServerboundClientCommand,
};
use mcrs_minecraft_registries::CurrentRegistries;
use mcrs_minecraft_server::MinecraftServerPlugins;
use mcrs_minecraft_survival::SurvivalPlugins;
use mcrs_voxel::{BlockPos, BlockStateId, SectionPos};

use crate::configuration_registries::ASSETS;
use crate::host_app::{self, Arrival, label_of, sent_to};
use crate::support;
use crate::world_server::{
    OVERWORLD, block_state, dimension_of, lockstep_tick, tick_until, wait_for_generation,
};

const PLAYER: Uuid = Uuid::from_u128(15);
const TAVERN_SPAWN: DVec3 = DVec3::new(0.5, 0.0, 0.5);
const TAVERN_FLOOR: BlockPos = BlockPos::new(0, -1, 0);

fn scratch(name: &str) -> PathBuf {
    let dir = std::env::temp_dir().join(format!("mcrs-tavern-{name}-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).expect("the scratch world directory is created");
    dir
}

fn server(save: &Path) -> App {
    let mut plugins = MinecraftServerPlugins::embedded();
    plugins.core.asset_path = Some(ASSETS.to_owned());
    plugins.core.builtin_assets = mcrs_minecraft_survival::asset;
    plugins.core.worlds = Placement::Inline;
    plugins.core.muxer = Placement::Inline;
    plugins.network.announce_on_lan = false;
    plugins.worlds.world = Some(save.to_path_buf());
    plugins.worlds.preset = "beta".to_owned();
    plugins.worlds.default_op_level = 2;
    let mut app = App::new();
    app.add_plugins((plugins.build(), SurvivalPlugins));
    app.finish();
    app.cleanup();
    support::update_until_playing(&mut app);
    runner::between_ticks(&mut app);
    app
}

fn ticks(app: &mut App, label: Entity, session: PlayerSession, n: usize) -> Vec<PacketPayload> {
    let mut packets = Vec::new();
    for _ in 0..n {
        packets.extend(lockstep_tick(app, label));
    }
    sent_to(session, packets)
}

fn queue<P: Packet + Encode>(app: &mut App, dim: Entity, anchor: Entity, packet: &P) {
    let mut data = Vec::new();
    packet.encode(&mut data).expect("the test packet encodes");
    let data = Bytes::from(data);
    let trigger = PacketDispatcher::serverbound()
        .with_play(GAME_SERVERBOUND)
        .dispatch(ConnectionState::Game, P::ID, &data)
        .expect("the test packet dispatches");
    let session = host_app::session_of(app, anchor).expect("the anchor has a session");
    let sent = app
        .world_mut()
        .resource_mut::<DimInputs>()
        .try_send_serverbound(
            dim,
            InboundPlayerPacket {
                session,
                id: P::ID,
                trigger,
                data,
                acknowledged_tick: 0,
                arrival: Instant::now(),
            },
        );
    assert!(sent.is_ok(), "the dimension takes the packet");
}

fn block_at(world: &mut World, pos: BlockPos) -> Option<BlockStateId> {
    let dimension = dimension_of(world);
    let index = world.get::<SectionIndex>(dimension)?;
    let section = index.get(SectionPos::from(pos))?;
    if world.get::<SectionStage>(section) != Some(&SectionStage::Loaded) {
        return None;
    }
    let blocks = index.blocks(SectionPos::from(pos))?;
    blocks.0.get_cell(
        pos.x.rem_euclid(16) as usize,
        pos.y.rem_euclid(16) as usize,
        pos.z.rem_euclid(16) as usize,
    )
}

fn first_position(packets: &[PacketPayload]) -> Option<DVec3> {
    packets.iter().find_map(|packet| match packet {
        PacketPayload::PlayerPosition(position) => Some(position.position),
        _ => None,
    })
}

fn last_position(packets: &[PacketPayload]) -> Option<DVec3> {
    packets.iter().rev().find_map(|packet| match packet {
        PacketPayload::PlayerPosition(position) => Some(position.position),
        _ => None,
    })
}

#[test]
fn a_join_and_a_respawn_appear_at_the_tavern_spawn() {
    let dir = scratch("spawn");
    let mut app = server(&dir);
    let label = label_of(&app, OVERWORLD);
    wait_for_generation(&mut app, label);
    let arrival = Arrival {
        uuid: PLAYER,
        name: "player",
        position: DVec3::ZERO,
        view_distance: 2,
    };
    let anchor = host_app::admit_unplaced(&mut app, label, &arrival);
    let session = host_app::session_of(&app, anchor).expect("the anchor has a session");
    let joined = ticks(&mut app, label, session, 20);

    let login = joined
        .iter()
        .find_map(|packet| match packet {
            PacketPayload::PlayerLogin(login) => Some(login),
            _ => None,
        })
        .expect("the join sends a login");
    assert_eq!(
        login.player_spawn_info.dimension_type_id,
        support::dimension_type("mcrs:tavern"),
        "HRD-001: the dimension of the world spawn is the tavern"
    );
    assert_eq!(
        first_position(&joined),
        Some(TAVERN_SPAWN),
        "HRD-001: a player who joins appears at the tavern spawn point"
    );

    let planks = block_state(&app, "minecraft:spruce_planks");
    tick_until(
        &mut app,
        label,
        "the tavern floor is loaded",
        move |world| block_at(world, TAVERN_FLOOR) == Some(planks),
    );

    let door = block_at(host_app::world(&mut app, label), BlockPos::new(2, 0, 2))
        .expect("the hearth door position is loaded");
    let world = app.world();
    let blocks = world.resource::<Blocks>();
    let entry = blocks.owner(door).expect("the hearth door holds a block");
    let block = blocks
        .id_of(entry.identifier.as_str())
        .expect("the template door block is declared");
    let tags = world
        .resource::<CurrentRegistries>()
        .tags::<Block>()
        .expect("the block tags are loaded");
    let doors = tags
        .id(block_tag_keys::DOORS)
        .expect("the doors tag is loaded");
    assert!(
        tags.contains(doors, block),
        "HRD-019: the world block at the shape door position is a door block"
    );

    queue(
        &mut app,
        label,
        anchor,
        &ServerboundChatCommand {
            command: Bounded("tp @s 2.5 0 0.5"),
        },
    );
    let moved = ticks(&mut app, label, session, 2);
    assert_eq!(
        last_position(&moved),
        Some(DVec3::new(2.5, 0.0, 0.5)),
        "the player moves away from the tavern spawn before the death"
    );

    queue(
        &mut app,
        label,
        anchor,
        &ServerboundChatCommand {
            command: Bounded("kill @s"),
        },
    );
    let _ = ticks(&mut app, label, session, 2);
    queue(
        &mut app,
        label,
        anchor,
        &ServerboundClientCommand {
            action: ClientCommandAction::PerformRespawn,
        },
    );
    let respawned = ticks(&mut app, label, session, 6);

    assert_eq!(
        last_position(&respawned),
        Some(TAVERN_SPAWN),
        "HRD-002: a player who respawns after a death appears at the tavern spawn point"
    );

    drop(app);
    let _ = std::fs::remove_dir_all(dir);
}
