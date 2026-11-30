use crate::block_break::{
    DESTRUCTION_NONE, Hit, break_block, destruction, eye_position, harvest, level_event, observed,
};
use crate::break_session::{ActiveDig, BreakSession, Crack, DelayedBreak};
use crate::bus::OutboundPlayerPacket;
use crate::client_on_ground::ClientOnGround;
use crate::column_change::ColumnChange;
use crate::dig_rate::dig_rate;
use crate::diggers::Diggers;
use crate::player_dimensions::PlayerBody;
use bevy_ecs::entity::Entity;
use bevy_ecs::message::MessageWriter;
use bevy_ecs::system::{Query, Res, ResMut};
use mcrs_minecraft_block::definition::{BlockStateFlags, Blocks};
use mcrs_minecraft_engine_world::block_drops::BlockBroken;
use mcrs_minecraft_engine_world::block_protection::ProtectedBlocks;
use mcrs_minecraft_engine_world::block_update::BlockSetRequest;
use mcrs_minecraft_engine_world::entity::physics::Transform;
use mcrs_minecraft_engine_world::session::{Owner, PlayerSession};
use mcrs_minecraft_engine_world::world::dimension::InDimension;
use mcrs_minecraft_engine_world::world::storage::view::{DimensionView, WorldView};
use mcrs_minecraft_game_mode::{GameMode, PlayerGameMode};
use mcrs_minecraft_volume::{BlockVolume, Unavailable};
use mcrs_voxel::{BlockPos, BlockStateId};

const HIT_EVENT: i32 = 2019;
const FOURTH_HIT_EVENT: i32 = 2020;

pub(crate) fn any_digger(diggers: Res<Diggers>) -> bool {
    !diggers.0.is_empty()
}

fn advance(
    crack: &mut Crack,
    rate: f32,
    breaker: PlayerSession,
    changes: &mut MessageWriter<ColumnChange>,
) {
    crack.dig.advance(rate);
    let stage = crack.dig.stage();
    if stage != crack.sent_stage {
        crack.sent_stage = stage;
        changes.write(destruction(breaker, crack.pos, stage.cast_signed()));
    }
}

fn advance_active_dig(
    mut dig: ActiveDig,
    session: PlayerSession,
    diggable: impl Fn(BlockPos) -> Result<Option<(BlockStateId, f32)>, Unavailable>,
    protection: &ProtectedBlocks,
    changes: &mut MessageWriter<ColumnChange>,
) -> Option<ActiveDig> {
    let pos = dig.crack.pos;
    if protection.contains(pos) {
        changes.write(destruction(session, pos, DESTRUCTION_NONE));
        return None;
    }
    match diggable(pos) {
        Ok(Some((_, rate))) => {
            advance(&mut dig.crack, rate, session, changes);
            if dig.crack.dig.progress() <= 1.0 {
                let effect = if dig.crack.dig.ticks().is_multiple_of(4) {
                    FOURTH_HIT_EVENT
                } else {
                    HIT_EVENT
                };
                let face = dig.face.id() as i32;
                changes.write(observed(pos, level_event(effect, pos, face), None));
            }
            Some(dig)
        }
        Ok(None) => {
            changes.write(destruction(session, pos, DESTRUCTION_NONE));
            None
        }
        Err(_) => Some(dig),
    }
}

struct Digger {
    session: PlayerSession,
    entity: Entity,
    dimension: Entity,
}

struct DigWriters<'w> {
    packets: MessageWriter<'w, OutboundPlayerPacket>,
    changes: MessageWriter<'w, ColumnChange>,
    blocks: MessageWriter<'w, BlockSetRequest>,
    broken_blocks: MessageWriter<'w, BlockBroken>,
}

fn advance_delayed_dig(
    mut delayed: DelayedBreak,
    digger: Digger,
    diggable: impl Fn(BlockPos) -> Result<Option<(BlockStateId, f32)>, Unavailable>,
    view: Option<&DimensionView<'_>>,
    protection: &ProtectedBlocks,
    definitions: &Blocks,
    writers: &mut DigWriters<'_>,
) -> Option<DelayedBreak> {
    let pos = delayed.crack.pos;
    if protection.contains(pos) {
        writers
            .changes
            .write(destruction(digger.session, pos, DESTRUCTION_NONE));
        return None;
    }
    let found = diggable(pos);
    let same_block = found
        .ok()
        .flatten()
        .filter(|(state, _)| *state == delayed.state);
    if found.is_err() {
        return Some(delayed);
    }
    let (Some((state, rate)), Some(view)) = (same_block, view) else {
        return None;
    };
    advance(
        &mut delayed.crack,
        rate,
        digger.session,
        &mut writers.changes,
    );
    if delayed.crack.dig.progress() < 1.0 {
        return Some(delayed);
    }
    let hit = Hit {
        pos,
        state,
        breaker: digger.session,
        dimension: digger.dimension,
    };
    let new_states = break_block(
        definitions,
        |pos| view.block(pos).ok(),
        &hit,
        &mut writers.packets,
        &mut writers.changes,
        &mut writers.blocks,
    );
    writers.broken_blocks.write_batch(harvest(
        definitions,
        &hit,
        &new_states,
        |pos| view.block(pos).ok(),
        digger.entity,
    ));
    None
}

#[cfg_attr(
    mcrs_lint,
    expect(
        mcrs::missed_set_if_neq,
        reason = "the dig is taken out of the component before it advances, so the take already marks the component changed"
    )
)]
pub(crate) fn advance_digs(
    mut diggers: ResMut<Diggers>,
    mut players: Query<(
        &Owner,
        &PlayerGameMode,
        &InDimension,
        &Transform,
        PlayerBody,
        &ClientOnGround,
        &mut BreakSession,
    )>,
    world: WorldView,
    definitions: Option<Res<Blocks>>,
    protection: Res<ProtectedBlocks>,
    packets: MessageWriter<OutboundPlayerPacket>,
    changes: MessageWriter<ColumnChange>,
    blocks: MessageWriter<BlockSetRequest>,
    broken_blocks: MessageWriter<BlockBroken>,
) {
    let Some(definitions) = definitions else {
        return;
    };
    let mut writers = DigWriters {
        packets,
        changes,
        blocks,
        broken_blocks,
    };
    diggers.0.retain(|&player| {
        let Ok((&Owner(session), mode, dimension, transform, body, &on_ground, mut digging)) =
            players.get_mut(player)
        else {
            return false;
        };
        let view = world
            .get(dimension.0)
            .filter(|_| mode.0 == GameMode::Survival);
        let eye = eye_position(transform.translation, body.dimensions());
        let diggable = |pos: BlockPos| -> Result<Option<(BlockStateId, f32)>, Unavailable> {
            let Some(view) = view.as_ref() else {
                return Ok(None);
            };
            let state = match view.block(pos) {
                Ok(state) => state,
                Err(Unavailable::Outside) => return Ok(None),
                Err(unreadable) => return Err(unreadable),
            };
            let air = definitions
                .state(state)
                .flags
                .contains(BlockStateFlags::IS_AIR);
            Ok((!air).then(|| (state, dig_rate(&definitions, view, state, eye, on_ground))))
        };
        if let Some(dig) = digging.dig.take() {
            digging.dig =
                advance_active_dig(dig, session, diggable, &protection, &mut writers.changes);
        }
        if let Some(delayed) = digging.delayed.take() {
            digging.delayed = advance_delayed_dig(
                delayed,
                Digger {
                    session,
                    entity: player,
                    dimension: dimension.0,
                },
                diggable,
                view.as_ref(),
                &protection,
                &definitions,
                &mut writers,
            );
        }
        !digging.is_idle()
    });
}
