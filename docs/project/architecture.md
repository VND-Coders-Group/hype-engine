# Architecture

The project is a persistent survival game built on mcrs. It uses layers 1 to 5 of
`AGENTS.md`: wire, network, game data, engine and vanilla behaviour. It does not use
layers 6 and 7 except when an issue explicitly asks for a client.

## The shape of a chapter subsystem

A chapter subsystem is a Bevy plugin plus data, not a manager object.

- A plugin registers resources, messages and systems. It is removable: the server must
  start without it.
- A resource holds authoritative truth: the match state, the queue, the scores, the
  arena assignment.
- A message reports a temporal fact: a player joined an arena, a team scored, a round
  ended. A consumer that needs the history reads the message.
- Systems transform every entity that has the components they name. A per-match system
  is a system with a query, not a method on a match object.
- Content is data: kits, arenas, loot, recipes and worldgen presets are JSON in the data
  pack, read through the typed registry shapes.

## State

Classify every value before you store it:

| Kind | Example | Rule |
| - | - | - |
| Authoritative truth | match phase, queue, score, arena id | one owner, written by actions |
| Derived | "the match is full", score percentage | compute on read, do not store |
| Materialized derived | `InMatch` marker, visibility set | one derivation path, stated update rule |
| Temporal fact | "player A scored 3" | a message, not a field |

A match phase is an enum value in a resource, not a set of boolean markers. Use a Bevy
state only when the whole schedule changes with it.

## Worlds and dimensions

- The lobby and each arena are dimensions. The dimension and its type come from the data
  pack.
- The main app does not write a dimension world directly. It sends a field of `DimInput`
  and reads a field of `DimOutput`.
- A player moves between dimensions through the engine public messages. Do not keep a
  second position or a second inventory in a match resource.
- A dimension that no player can reach is unloaded by the engine. A chapter subsystem does not own
  chunk lifetime.

## Players and flow

```
join -> lobby -> queue -> arena -> result -> lobby
```

- The lobby is the default dimension.
- The queue is a resource with player ids and a deadline.
- Starting a match assigns an arena, teleports the players, resets the arena and sets the
  phase. Each step is a message or a command effect, not a chain of field writes.
- A disconnect, a death and a leave are the same transition: remove the player from the
  match, then decide whether the match ends.
- The result is a message. Persistence is a separate consumer.

## Commands

- `/lobby`, `/queue`, `/leave`, `/start` and `/spectate` are registered in the command
  registry with a permission level.
- A command reads its arguments and emits a message. It does not run the match.
- Suggestions come from the same data the command reads. Do not hardcode a list that the
  registry owns.

## Chat and menus

- Server chat goes through the chat server plugin and the text codec.
- A server-side menu is an inventory menu and a transaction. The client predicts; the
  server validates. The shared slots stay in `Slots`; do not copy them into a match
  resource.
- A click is data. A rejected click returns a result, not a panic.

## Content

- Kits, arenas, loot and recipes are data pack files with typed shapes, validated at load.
- A new map is data and a structure, not a new crate.
- A generated report is regenerated with `cargo run -p mcrs_minecraft_update`; never edit
  it by hand.
- The version is `assets/minecraft/version.json`. A `DataVersion` mismatch is a loud error.

## Tick

The tick runs in phases: ingest packets, simulate in parallel, resolve cross-entity
effects serially, project derived state, encode packets. A chapter system follows the
same phases.

- No system takes `&mut World`.
- No blocking socket, disk read or sleep in a system.
- No allocation in a steady-state tick.
- Work is proportional to change: a player who does nothing and an idle arena cost
  nothing.

## Persistence

The world save is the Anvil save. Scores, statistics and leaderboards are application
data; choose their store in an ADR before the first write. Do not put application data in
a chunk NBT as a side channel.

## Testing

- A pure rule is a kernel test without Bevy.
- An engine behaviour is a test with `App::update` and the production systems.
- A server flow is an integration test over the public messages.
- A smoke test starts the server with `mcrs_minecraft_probe` or the `mcrs_minecraft_mcp`
  tool and waits for a log line. Do not wait for a fixed time.

## Anti-patterns

- A `MatchManager` with `update()` and a mutable map.
- `Arc<Mutex<...>>` between the match, the world and the network.
- A hardcoded kit, arena or command list.
- A second inventory, position or game mode in a chapter resource.
- A boolean marker for every phase.
- A system that writes another world directly.
