# RFD 9: The survival chapter server

- Authors: kollakek1
- State: published
- Labels: survival

This RFD names where the survival chapter lives: the crate that holds its plugins, the composition in
the `mcrs` server app, the data pack that carries the tavern, the homes and the wilds, and the
commands that the final release demos. Read it before the first code issue of the chapter.
`experiment/goal.md` fixes the loop, and its Owner mandate delegates each decision of the run to the
AI; this RFD is the record of the choice.

The owner set the direction in issue #3: one survival game on top of the vanilla plugin group, with
two candidate homes for the code. An agent researched this tree and wrote the text. The owner's
mandate delegates each detail that the owner did not fix to this run, and the recommendation names
each one.

`docs/project/experiment/season.md` owns the player-facing surface: the name of the season, of the
tavern, of the creatures and of the NPCs, and one chapter for each night. This RFD decides only where
the code and the content live.

## Problem

The first playable chapter of `experiment/goal.md` is one survival game on top of the vanilla plugin
group: a shared tavern that is the spawn and the respawn point, a personal home behind the tavern
door, a generated wilderness with a dungeon, an NPC with a data-driven trade and a copper turn-in,
one original hostile creature, and persistence across a restart.

The first code issue of the chapter needs one shape: which crate holds the plugins, how the server
app composes them, where the content lives, and which commands the release demos. Until that shape
exists, no code issue of the chapter can cite anything, and the constraint of the goal stops each
one: a new crate needs an RFD that records the choice. This RFD proposes the shape and records the
determination.

## What is known

These are facts of this tree, read at the base of the branch. Each row names its source.

| Fact | Source |
|---|---|
| The root package `mcrs` is the server binary. `serve()` composes `MinecraftServerPlugins`, adds `ConsolePlugin`, and runs through `run_server_loop_with`. | `src/main.rs` |
| The root package declares one target, the binary, and no library. `tests/it` imports only the crates, never the package. | `Cargo.toml`, `tests/it/*.rs` |
| The binary may read its settings from the environment; that exemption belongs to the binary alone. | `src/main.rs`, lines 1 to 4 |
| `MinecraftServerPlugins` is a plugin group. A member is removed from the built group with `disable::<T>()`; the app removes the vanilla mob brain this way when `mob_ai` is off. | `crates/mcrs_minecraft_server/src/lib.rs`, `src/main.rs` |
| Dimensions come from the data pack. `bake_dimensions` bakes the list from the dimensions that the plugin gives, from the save, or from the named preset, and merges the loaded `minecraft:dimension` registry into it. | `crates/mcrs_minecraft_engine_server/src/world_options.rs`, `crates/mcrs_minecraft_game_registries/src/dimension.rs` |
| `bake` requires the overworld first; `bake_list` takes any order. The join code takes the first dimension of the baked list for a player without a saved dimension. | `crates/mcrs_minecraft_game_registries/src/dimension.rs`, `crates/mcrs_minecraft_engine/src/coordinator/join.rs` |
| Travel between dimensions is the public message `ChangeDimensionRequest { player, to, transform }`. The respawn flow writes it when the respawn dimension differs from the current one. | `crates/mcrs_minecraft_engine_world/src/entity/player/mod.rs`, `crates/mcrs_minecraft_engine_player_vitals/src/respawn_players.rs` |
| A right-click on a block face is the public message `UseItemOnRequest { entity, hand, block_pos, face, cursor, sequence }`. A dimension plugin reads it with a `MessageReader` and orders itself after the block breaks. | `crates/mcrs_minecraft_engine/src/use_item_on_request.rs`, `crates/mcrs_minecraft_vanilla_block_place/src/block_place_plugin.rs` |
| `DimensionWorldsPlugin.spawn` becomes the resource `SpawnOverride`: the join position of every joining player, over the position in the player file. While the override is set, the saved dimension has no part in the join. | `crates/mcrs_minecraft_engine_server/src/dimension_worlds_plugin.rs`, `crates/mcrs_minecraft_engine/src/spawn_override.rs`, `crates/mcrs_minecraft_engine_server/src/configuration.rs` |
| The respawn point is the resource `SavedSpawn`, which holds `RespawnData { dimension, pos, yaw, pitch }` from the world save. A first start writes the default: the overworld at `[0, 0, 0]`. The vanilla respawn returns a dead player there and falls back to the overworld. | `crates/mcrs_minecraft_engine/src/saved_spawn.rs`, `crates/mcrs_minecraft_save/src/level.rs`, `crates/mcrs_minecraft_engine/src/world_state.rs`, `crates/mcrs_minecraft_engine_server/src/world_options.rs`, `crates/mcrs_minecraft_vanilla_respawn/src/spawn_site.rs` |
| No application data store exists today. A per-player component can ride `PersistedAppExt::register_persisted` into the player file under static keys, with a scope that chooses travel-only or the file. | `crates/mcrs_minecraft_engine/src/persistence.rs` |
| The repository data pack is `assets/mcrs/datapacks/mcrs`, "mcrs server data". `REPOSITORY_PACKS` names it and `beta`, and the default server enables both. A repository pack keeps its namespaces at the pack root. | `assets/mcrs/datapacks/mcrs/pack.mcmeta`, `crates/mcrs_minecraft_datapack/src/root.rs`, `crates/mcrs_minecraft_server/src/lib.rs` |
| A command is registered on the `VanillaCommands` set with `AppCommandsExt::add_command(build, handler)`. Commands are added after `CommandPlugin` and before the app finishes. | `crates/mcrs_minecraft_command_engine/src/app_commands.rs`, `crates/mcrs_minecraft_command_vanilla/src/plugin.rs` |
| A command changes a player only through `Worlds::teleport`, which a travel effect reaches after `AppCommandsExt::add_command_effect`. The call updates `CommandTargets`; a handler that writes `ChangeDimensionRequest` itself leaves the target state stale. | `crates/mcrs_minecraft_command_engine/src/worlds.rs`, `crates/mcrs_minecraft_command_engine/src/app_commands.rs`, `docs/command-dimensions.md` |
| No crate of this fork exists today. Layer 5 holds the `mcrs_minecraft_vanilla_*` behaviour crates and the group `mcrs_minecraft_server`. | `AGENTS.md`, "Layers"; `docs/crates.md`, sections "server" and "vanilla" |

Nothing in this RFD rests on a measurement: no code of the chapter exists yet, so no cost of a model
was measured, not of the tick, not of the memory, not of the save. A specification of the chapter
states its own measurement where one of its rules depends on one.

## Options

### A: the plugins inside the root `mcrs` package

The chapter's plugins are modules of the root package, and `serve()` composes them beside the vanilla
group.

For: no new crate, so the crate map and the composition stay as they are. The chapter has one
consumer, this binary. The package already holds server-flow tests under `tests/it`.

Against: the root package declares one target, the binary, and no library. Code under its `src/` is
importable by nothing, so the chapter's systems could not be driven with `App::update` and the
production systems, which `docs/project/architecture.md` requires for an engine behaviour. The package
also carries the exemption that lets the binary read its settings from the environment; chapter code
under that exemption escapes the library rules without a per-use reason. The package is an
application whose one job is to compose and run the server. A game with several behaviours is a
second abstraction in it.

### B: one game crate that the root app composes

One new crate of layer 5 holds the chapter's plugins as one group. The root app composes the group
beside the vanilla group and removes a member with `disable::<T>()`, as it does today for the vanilla
mob brain.

For: the chapter becomes a library. Any app takes the group, the tests of the crate drive its
systems directly, and the binary keeps only the composition. The crate matches the layer that
`AGENTS.md` gives to gameplay: removable plugins that wire behaviour into the engine. The group is the
unit that a later chapter replaces or removes.

Against: a new crate. The Owner mandate pre-approves it; this RFD records why the chapter needs it.

### Shapes that were ruled out

- **The chapter inside `mcrs_minecraft_server`.** That crate is the vanilla group. Game code in it
  rewrites an upstream crate for a game rule, which the fork scope forbids.
- **The chapter spread over the `mcrs_minecraft_vanilla_*` crates.** Those crates are vanilla
  behaviour. The chapter is a game on top of vanilla, and the spread has no removable unit.
- **A second binary beside `mcrs`.** The server is one product. A second binary doubles the
  composition and the release surface for no observer.

## The recommendation

Option B. The rest of this section states the recommendation in the detail that the owner did not fix;
each such detail is this run's choice.

### The crate

`mcrs_minecraft_survival`, layer 5, beside the `mcrs_minecraft_vanilla_*` crates. The chapter is
specific to the game, so the crate takes the `mcrs_minecraft_` prefix. It holds the chapter's plugins
and its pure rules. No crate below layer 5 depends on it.

The files, one plugin each, flat in `src/` and named after the primary item:

| File | Owns |
|---|---|
| `src/lib.rs` | the mod lines and the re-exports |
| `src/survival_plugins.rs` | the plugin group `SurvivalPlugins` |
| `src/tavern.rs` | the tavern: the shared hearth, the spawn and the respawn point |
| `src/home.rs` | the home: the private place behind the tavern door, its ownership and its upgrades |
| `src/wilds.rs` | the wilds: the generated region, the way out and the way back |
| `src/doors.rs` | the doors: a right-click on a door block moves the player to the destination that the door names |
| `src/trade.rs` | the NPC trade: the data-driven offers and the copper turn-in |
| `src/affliction.rs` | the hostile creatures on existing entity types, with server-side behaviour |
| `src/commands.rs` | the demo commands |

The first code issue may merge or split files inside the crate, but each file stays one plugin. The
group is a plugin group as `MinecraftServerPlugins` is, so the root app removes a member with
`disable::<T>()`. The server must start with any member removed, as `docs/project/architecture.md`
requires.

### The composition point

`serve()` in `src/main.rs`, in the `add_plugins` call. The chapter group is added after the vanilla
group and beside `ConsolePlugin`:

```rust
app.add_plugins((
    server,
    ConsolePlugin { language: english() },
    SurvivalPlugins,
));
```

The order after the vanilla group is not a free choice: commands are added after `CommandPlugin`,
which the vanilla group adds, and before the app finishes. The vanilla group itself stays untouched.

### The dependency direction

The crate depends downward only. It uses the engine crates of layers 3 and 4: the engine, the engine
world, the command engine, the game registries and the data pack reader. It builds on the layer-5
vanilla crates that own the behaviour it keeps, such as block place, inventory and respawn. It adds
no protocol packet, no save format and no dependency on a client, render, mesh or model crate. The
root package composes it; nothing else depends on it.

### The public points

The chapter writes no engine code. It uses the public points that exist today:

- a right-click on a door block arrives as the public message `UseItemOnRequest`; a dimension plugin
  of the chapter reads it with a `MessageReader`, as the vanilla block place does;
- the doors move a player with the public message `ChangeDimensionRequest`, which the respawn flow
  already writes the same way;
- the demo commands travel through `Worlds::teleport`, which a travel effect of the command reaches
  after `AppCommandsExt::add_command_effect` registers it; the call updates `CommandTargets`;
- the spawn and the respawn point come from the composition: `DimensionWorldsPlugin.spawn` gives the
  join position through `SpawnOverride`, and `SavedSpawn` names the dimension and the position of the
  respawn;
- per-player data rides `PersistedAppExt::register_persisted` until the ADR of the application data
  store says otherwise;
- the demo commands register with `AppCommandsExt::add_command`.

The block-break guard is a public point. A dimension plugin inserts the positions of the hearth door,
the home door, the wilds gate and the wilds return door into the resource `ProtectedBlocks` of
`mcrs_minecraft_engine_world::block_protection`, one per dimension sub-app. A break request at a
protected position leaves the block, produces no drop and sends no destruction; a position that the
resource does not hold breaks as before. The chapter still writes no engine code.

Each rule of the chapter is a new behaviour: the door travel, the upgrade, the trade, the creature. A
behaviour starts with a specification under `docs/spec/` that has no open question, as the goal
requires. This RFD names the home of the code, not the rules.

### The data pack

The tavern, the homes and the wilds ship in the repository data pack `assets/mcrs/datapacks/mcrs`,
under its `mcrs` namespace:

- the dimensions: `mcrs/dimension/<key>.json`, with the keys `mcrs:tavern`, `mcrs:home` and
  `mcrs:wilds`;
- the dimension types: `mcrs/dimension_type/<key>.json`, one file for each dimension;
- the biomes, the structures and the world presets of the wilds: the `mcrs/worldgen/` folders;
- the loot, the tags and the other content: the matching registry folders of the same namespace.

The pack is enabled by default in every start of the server, so the chapter works from a scratch
directory with no extra wiring, which the acceptance of the goal requires. The showrunner owns the
names that players see; the season doc records them. A rename of a data key is an edit of the pack
and of the chapter's specification, not of the code. The chapter code names no block, no item and no
dimension by a hardcoded id: the doors, the loot, the trades and the bestiary are data, read through
typed shapes at load.

The chapter extends the jigsaw structure file of the reference with one optional field,
`start_rotation`. The values are `none`, `clockwise_90`, `180` and `counterclockwise_90`. An absent
field keeps the random orientation of the reference, so no structure file of the pack changes unless
it states the field. The tavern states `none`, because its shape states the hearth door position,
the tavern spawn point and the tavern arrival point in the unrotated frame of the start piece. A
random orientation of the start piece moves the door block of the template away from the stated door
position, and the world block there is not the door. A value outside the four fails the load of the
pack with the file name. The rules are HRD-019 and HRD-020 of `docs/spec/hearth-door.md`. The field
is live: `JigsawConfig` carries it and `jigsaw_site` reads it, falling back to the random orientation
only when it is absent.

The home model, one home dimension with a plot per player or one dimension per player, and the
dimension that leads the baked list, are questions of the chapter's specifications. Whichever the
answers, the files live in this pack and the code lives in this crate.

### Addendum: the tavern shape asset

The tavern room template and the shape that states the hearth door position, the tavern spawn point
and the tavern arrival point are not files of the repository pack. They are builtin assets of
`mcrs_minecraft_survival`, exposed by `fn asset`, because the shape and the template are read
together by the tavern validation and a file that one of them lacks fails the load with its name.
`serve()` sets `ServerCorePlugin.builtin_assets` to that function, which falls back to the worldgen
builtin asset of the vanilla pack for every other path. The dimension, the dimension type, the
biome, the noise settings, the structure, the structure set and the template pool stay in the pack.
This addendum records where the two assets live; it changes no part of the recommendation.

### The demo commands

The final release demos the loop with three travel commands, each a player command of permission
level `All`:

| Command | Moves the player to | Demos | Permission level |
|---|---|---|
| `/tavern` | the tavern hearth | the spawn, the return step of the loop, and the place that a death returns the player to | `All` |
| `/home` | the player's own home | the home exists and is personal | `All` |
| `/wilds` | the wilds | the generated region is reachable | `All` |

Each handler emits a travel effect, and the effect calls `Worlds::teleport`. A handler does not write
`ChangeDimensionRequest` itself, because the command target state then goes stale.

The doors stay the centre of the loop; the commands are the shortcuts of the demo run. The showrunner
owns the wording. The evidence of the final release records the exact list. More commands come by an
issue, not by silence.

### What this RFD does not decide

- The application data store. A separate ADR owns it before the first write, as the goal requires.
  Until then the chapter writes no application data, and per-player data rides `register_persisted`.
- The rules of the chapter. Each new behaviour starts with a specification.
- The names and the nightly chapters. The season doc owns them.

### Migration

The work is new; nothing moves. The first code issue creates the crate with the group and one
member, regenerates `docs/crates.md` with `cargo run -p xtask -- crate-map`, and composes the group
in `serve()` in the same pull request. Each later issue adds a member. Revert is one line of
composition and one crate.

## What would reopen this

- A nightly chapter must be switched on and off as a unit. One repository pack for all content is
  then the wrong granularity, and one pack per chapter reopens the choice of the data location.
- A second game arrives in the same server and shares plugins with this one. The shared plugins then
  move to their own crates, and the one-crate rule for a game is redrawn.
- A consumer needs the chapter composed in one unit with the vanilla group, swapped per world. The
  composition then moves from `serve()` into the settings of the world, and the composition point of
  this RFD is wrong.
- The owner removes the chapter, or one of its parts, as a feature request under Live requests in the
  goal. The determination then changes, and a dated note records it.

## Objections

The second-agent pass of RFD 1 ran on this text. Its findings were corrections of fact and of
wording, and this text holds them. No objection to option B stands.

## References

- `experiment/goal.md`: the mission, the loop, the acceptance and the constraint on new crates.
- `docs/project/experiment/season.md`: the player-facing surface that the showrunner owns.
- `docs/project/architecture.md`: the shape of a game plugin on this fork.
- `docs/rfd/0001-requests-for-discussion.md`: the process that this file follows.
- `docs/crates.md`: the crate map; the sections "server" and "vanilla".
- Issue #3: the decision that this RFD answers.
- The files named in "What is known".

## Open questions

None. The determination is made by this run under the Owner mandate of `experiment/goal.md` (commit
`4d2d62e9f`): the owner delegates every decision of the run to the AI, and the RFD is the record, not
a gate. This RFD chooses option B: one new layer-5 crate `mcrs_minecraft_survival`, its group
`SurvivalPlugins` composed in `serve()` beside the vanilla group, its content in the repository pack
`assets/mcrs/datapacks/mcrs`, and the demo commands `/tavern`, `/home` and `/wilds`. The
recommendation stands. The owner reopens the decision only as a feature request under Live requests in
the goal: the removal of the chapter or of one of its parts.
