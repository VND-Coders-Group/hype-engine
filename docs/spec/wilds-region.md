# The wilds and the first dungeon: the Rustfall and Relay Nine

This document states the wilds of the chapter and the first dungeon. A player leaves the tavern
through a gate, enters a region that the chunk generator makes, finds ruins and a dungeon, opens a
chest with copper and a metal, and returns to the tavern. The document states the wilds dimension,
the preset, the world seed, the gate into the wilds, the return, the structures of the region, the
dungeon, its chest, its loot table and the persistence of the region.

`hearth-door.md` owns the door loop of the tavern and the home, and this document reuses its terms
for a door. `dimension-change.md` states the packets of a change of dimension. `persistence.md`
states the save and the stored column. `container-loot.md` states the loot of a container, and
`loot.md` states a loot table. This document does not state the home, the NPC Vetch, his trade or
the Affliction.

The season gives the names that the player sees. The player knows the wilds as the Rustfall, the
first dungeon as Relay Nine, the gate into the wilds as the platform gate, and a metal item of
Relay Nine as bright wire.

## 0. Conventions

### 0.1 Terms

- **Pack stack**: as `registry.md`, section 0.1, defines it. "The data pack" in this document means
  the pack stack.
- **Save**: the save directory of the server, with the files of `persistence.md`, SAVE-FILE-001.
- **World seed**: the `seed` of `world_gen_settings.dat` (`persistence.md`, SAVE-DATA-001).
- **World preset**: an entry of the registry `minecraft:worldgen/world_preset` (`registry.md`,
  section 0.1).
- **Wilds**: the region of the chapter. Its dimension key is `mcrs:wilds`. The player knows it as
  the Rustfall.
- **Wilds dimension**: the entry `mcrs:wilds` of the registry `minecraft:dimension`. It states a
  dimension type and a chunk generator.
- **Chunk generator**: the generator of a dimension (`persistence.md`, SAVE-DATA-001). For the
  wilds, it states the noise settings and the biome source.
- **Wilds preset**: the world preset `mcrs:rustfall`. It holds the dimensions of a new world of the
  chapter.
- **Structure**: an entry of the registry `minecraft:worldgen/structure`.
- **Structure set**: an entry of the registry `minecraft:worldgen/structure_set`. It states one or
  more structures and a placement.
- **Structure start**: the site of one structure in a column (`persistence.md`, SAVE-COLUMN-003).
- **Ruin structure set**: the structure set `mcrs:wilds_ruins`.
- **Ruin structure**: a structure that the ruin structure set selects.
- **Dungeon structure set**: the structure set `mcrs:relay_nine`.
- **Dungeon structure**: the structure `mcrs:relay_nine`.
- **Dungeon**: a structure start of the dungeon structure in the wilds. The player knows the first
  dungeon as Relay Nine.
- **Dungeon entrance**: a block position of the dungeon that is a surface position.
- **Dungeon chest**: the loot container of the dungeon. It holds the dungeon loot table.
- **Dungeon loot table**: the loot table `mcrs:chests/relay_nine`.
- **Copper item**: an item of the item tag `minecraft:copper`.
- **Metal item**: an item of the item tag `mcrs:metal_items`.
- **Tavern**, **door block**, **door position**, **use**, **use of a door**, **free position**,
  **next to**, **solid block**, **normal play**: as `hearth-door.md`, section 0.1, defines them.
- **Wilds gate**: the door block of the tavern that sends a player to the wilds. The player knows
  it as the platform gate.
- **Wilds gate position**: the door position of the wilds gate.
- **Wilds return door**: the door block of the wilds that sends a player to the tavern.
- **Wilds return door position**: the door position of the wilds return door.
- **Wilds arrival point**: the block position in the wilds where a player appears after a use of
  the wilds gate.
- **Wilds return point**: the block position in the tavern where a player appears after a use of
  the wilds return door.
- **Wilds route**: the data-pack shape with the wilds gate position, the wilds return point, the
  wilds arrival point and the wilds return door position.
- **Surface position**: a free position whose column has no solid block above it.
- **On-foot route**: a sequence of adjacent block positions from a first position to a last position
  that a player follows with the movement of normal play. The player can walk, jump, fall, swim and
  climb. The route uses no command, no teleport, no block break and no block place.
- **Block change**: a change of a block state at a block position that a player causes.
- **Restart**: a stop of the server and a start of the server on the same save.
- **Loot table**, **loot container**, **table reference**, **unrolled container**, **roll**,
  **seed of a container**: as `container-loot.md`, section 0.1, defines them.

### 0.2 Provenance

The labels are those of `registry.md`, section 0.3. Each rule states its kind and its confidence.
Every rule of this document has the label `design`, because the chapter makes a choice of its own
content and its own rules. Each rule states its observer. The observer is the player, the vanilla
client, the data pack, the save file or a user of the library.

### 0.3 ID prefix

`WLD`.

### 0.4 Scope

In scope: the wilds dimension, the wilds preset, the world seed of the wilds, the gate into the
wilds, the return, the ruins, the dungeon, the dungeon chest, the dungeon loot table and the
persistence of the wilds.

Out of scope: the tavern interior, the home, the NPC Vetch and his trades, the Affliction, the
application data store, the algorithms of world generation and the layout of one structure.

### 0.5 Data of the chapter

The pack stack states these keys. A rule refers to a role of this table. A pack that ships another
key changes this table, not a rule.

| Role | Key |
| --- | --- |
| Wilds dimension | `mcrs:wilds` |
| Wilds preset | `mcrs:rustfall` |
| Ruin structure set | `mcrs:wilds_ruins` |
| Dungeon structure | `mcrs:relay_nine` |
| Dungeon structure set | `mcrs:relay_nine` |
| Dungeon loot table | `mcrs:chests/relay_nine` |
| Copper item tag | `minecraft:copper` |
| Metal item tag | `mcrs:metal_items` |

The structures of a set, the entries of a loot table, the biomes of the wilds and the items of a
tag are data. A rule states that the data pack owns them, and it does not list them.

## 1. The wilds dimension

### WLD-001: The wilds are a data-pack dimension

- **Observer:** the data pack.
- **Behavior:** the pack stack states the wilds dimension. The entry states the dimension type,
  the chunk generator, the noise settings and the biome source of the wilds. The pack stack states
  the biomes, the blocks and the dimension type that the entry names. The terrain of a column that
  the save does not hold is a function of the world seed, the entry and the column position. A
  change of the entry changes the terrain of a column that the save does not hold.
- **Edge cases:** an entry that names a key that the pack stack does not hold fails the load. The
  error names the key. A change of the entry does not change a stored column.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the wilds are content of the data
pack. A fixed block id or a fixed biome id binds the chapter to one look, and the pack can change
it.

### WLD-002: The wilds preset holds the wilds

- **Observer:** the data pack.
- **Behavior:** the pack stack states the wilds preset. The `dimensions` map of the preset holds the
  wilds dimension. A new world of the chapter takes its dimension list from the wilds preset. The
  first start writes the dimension list to the save (`persistence.md`, SAVE-DATA-001), and every
  later start reads the dimensions from the save.
- **Edge cases:** a saved world keeps its dimension list in the save. A change of the preset does
  not change that list.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a new world takes its dimensions
from one preset. The preset is data, and a pack states it.

### WLD-003: The wilds keep one world seed

- **Observer:** the save file.
- **Behavior:** the world has one seed. The server configuration states the world seed of a new
  world, or the server selects one (`persistence.md`, SAVE-NEW-003). The first start writes the
  world seed to the save. Every dimension of the save uses that seed. Every later start reads the
  seed from the save, and it writes no other seed. The terrain of a column of the wilds that the
  save does not hold is a function of the world seed, the wilds dimension and the column position.
  The world seed is data. No rule of this document states a numeric seed.
- **Edge cases:** a restart does not change the world seed and does not change the site of a
  structure start that the save holds. A change of the world seed changes a column that the save
  does not hold, and it does not change a stored column.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the wilds are one persistent
region. A random seed at each start makes the region different at each start, and a player cannot
map it.

## 2. The gate and the return

### WLD-004: The wilds route is data

- **Observer:** the data pack.
- **Behavior:** the pack stack states the wilds route. The route has these block positions:
  - the wilds gate position, in the tavern;
  - the wilds return point, in the tavern;
  - the wilds arrival point, in the wilds;
  - the wilds return door position, in the wilds.

  The block at the wilds gate position is a door block and is the wilds gate. The block at the
  wilds return door position is a door block and is the wilds return door. The wilds return point
  and the wilds arrival point are free positions. The wilds return point is next to the wilds gate
  position. The wilds arrival point is next to the wilds return door position. A change of a
  position in the route moves that part of the route. Before a player arrives, the pack places the
  wilds return door at its route position and makes the wilds arrival point free.
- **Edge cases:** the load fails with an error when the wilds gate position or the wilds return
  point is not in the tavern, when the wilds arrival point or the wilds return door position is not
  in the wilds, or when the wilds return point is not next to the wilds gate position or the wilds
  arrival point is not next to the wilds return door position. The load also fails with an error
  when the pack does not place the wilds return door at its route position or does not make the
  wilds arrival point free. The error names the position.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the door into the wilds and the
door back are content of the pack, as the hearth door is (`hearth-door.md`, HRD-004). One route
gives one gate and one return.

### WLD-005: A use of the wilds gate

- **Observer:** the player.
- **Behavior:** a use of the wilds gate by a player sends that player to the wilds arrival point.
  The player arrives in the wilds, next to the wilds return door. Every player who uses the gate
  arrives in the same wilds.
- **Edge cases:** a use of a block of the tavern that is not the wilds gate does not send the
  player to the wilds. A use of the hearth door sends the player to the home, not to the wilds
  (`hearth-door.md`, HRD-006).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the gate is the way out of the
tavern, and the wilds are shared.

### WLD-006: A use of the wilds return door

- **Observer:** the player.
- **Behavior:** a use of the wilds return door by a player sends that player to the wilds return
  point. The player arrives next to the wilds gate.
- **Edge cases:** a use of a block of the wilds next to the wilds return door does not send the
  player to the tavern. The wilds return door sends the player to the tavern, not to the home of
  the player.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the return closes the loop at the
gate, where the player left the tavern (`hearth-door.md`, HRD-010).

### WLD-007: One way out and one way back

- **Observer:** the player.
- **Behavior:** in normal play, the wilds gate is the only door of the tavern that sends a player
  to the wilds. The wilds return door is the only block of the wilds that sends a player to the
  tavern. A player cannot break the wilds gate or the wilds return door. The two doors stay at
  their door positions after a use.
- **Edge cases:** a death in the wilds returns the player to the tavern spawn point
  (`hearth-door.md`, HRD-002). A player in the wilds who does not die returns to the tavern by a
  use of the wilds return door.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: one way out and one way back keep
the wilds a single region with one door. A broken door strands a player in the wilds.

### WLD-008: The client sees the wilds

- **Observer:** the vanilla client.
- **Behavior:** a use of the wilds gate and a use of the wilds return door are a change of
  dimension. The vanilla client receives the packets of `dimension-change.md`, DIM-CHG-003, in the
  order that rule states. The client shows the new place and no error. The travel keeps the
  inventory, the health, the game mode and the effects of the player
  (`dimension-change.md`, DIM-CHG-001).
- **Edge cases:** the client accepts the wilds after a use of the wilds gate and the tavern after a
  use of the wilds return door.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the tavern and the wilds are
different dimensions, so the client must drop the old place and load the new place.

## 3. The region

### WLD-009: The wilds contain ruins

- **Observer:** the player.
- **Behavior:** the pack stack states the ruin structure set. The placement of the set selects
  structure starts in the wilds. Each start of the set places its ruin structure at its site. The
  wilds contain at least one ruin structure, and a player who explores the wilds can see it. The
  structures of the set, their templates, their biomes and the placement of the set are data.
- **Edge cases:** a structure of the set that the placement does not select does not appear. A
  change of the set changes the ruins. A structure start that the save holds stays at its site
  (`persistence.md`, SAVE-COLUMN-003).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the wilds are a region of ruins.
The pack owns the list of ruin structures, and the chapter must not name them.

### WLD-010: The dungeon is data

- **Observer:** the data pack.
- **Behavior:** the pack stack states the dungeon structure and the dungeon structure set. The set
  places at least one dungeon structure start in the wilds. The dungeon holds the dungeon chest.
  The dungeon chest is a container block, and its block entity holds the table reference to the
  dungeon loot table. The structure, the set, the templates, the placement and the loot table are
  data. A rule of this document does not state a site, a piece, a block or an item of the dungeon.
- **Edge cases:** a dungeon structure start that holds no dungeon chest is not a dungeon of the
  chapter. A change of the dungeon structure changes the dungeon.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: Relay Nine is content of the data
pack. A fixed site or a fixed piece list binds the chapter to one layout, and the pack can change
it.

### WLD-011: The dungeon is reachable on foot

- **Observer:** the player.
- **Behavior:** the dungeon has a dungeon entrance. The dungeon entrance is a surface position, and
  the entrance connects to the interior of the dungeon by an on-foot route. The wilds arrival
  point is a surface position. A player who stands at the wilds arrival point can follow an
  on-foot route to the dungeon entrance. A player who stands at the dungeon entrance can follow an
  on-foot route to the interior of the dungeon.
- **Edge cases:** the route uses no command, no teleport, no block break and no block place. A
  player who breaks a block can reach the dungeon in another way. The rule states the route that
  does not need a block break.

Provenance: `design`. Kind: semantic. Confidence: medium. Reason: a dungeon that a player cannot
enter is not a dungeon of the chapter. The data pack places the entrance at the surface and the
terrain of the wilds does not seal it.

### WLD-012: The dungeon chest holds copper and a metal

- **Observer:** the player.
- **Behavior:** the dungeon loot table holds at least one loot entry that names the item tag
  `minecraft:copper` and at least one loot entry that names the item tag `mcrs:metal_items`. No
  item of the item tag `mcrs:metal_items` is in the item tag `minecraft:copper`. At the first open
  of the dungeon chest, the roll of the dungeon loot table puts at least one copper item and at
  least one metal item into the chest. The pack stack states the two item tags and the dungeon loot
  table.
- **Edge cases:** a chest that a player opens a second time does not roll a table again
  (`container-loot.md`, CTL-ROL-005). A change of a tag changes the items of the roll.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: copper is the common salvage of the
chapter and one metal is the rare find of Relay Nine. The pack owns the items of each tag, and the
chapter must not name them.

## 4. Persistence

### WLD-013: The wilds are one save

- **Observer:** the save file.
- **Behavior:** the wilds have no save of their own. The dimensions, the world seed and the columns
  of the wilds are in the save of the server (`persistence.md`, SAVE-FILE-001). Two players who
  enter the wilds enter the same dimension and see the same blocks. The structure starts of the
  wilds are in the stored columns (`persistence.md`, SAVE-COLUMN-003). A restart reads the stored
  columns and does not place a structure start again at another site.
- **Edge cases:** a column that the save does not hold is generated from the world seed and the
  wilds dimension. A stored column keeps its blocks.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the wilds are one persistent
region. A save for each player, or a wilds that the server makes again at each start, breaks the
map and the chest of the player.

### WLD-014: An emptied chest stays empty

- **Observer:** the player.
- **Behavior:** the dungeon chest keeps its table reference and the seed of the container until a
  player opens it (`container-loot.md`, CTL-HLD-002). At the first open, the server rolls the table
  and clears the table reference. Each later save writes the stacks of the chest and no table
  reference (`container-loot.md`, CTL-ROL-005). A player who takes every stack leaves a chest with
  no stack. After a restart, the chest has no stack, and the next open does not roll a table.
- **Edge cases:** a chest that a player does not open keeps its table reference and rolls at the
  next open. A player who opens the chest but takes no stack leaves the stacks of the roll in the
  chest, and a restart keeps them.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a chest that a player emptied must
stay empty. A chest that rolls again gives every player an unlimited supply of the loot of the
dungeon.

### WLD-015: A changed block stays changed

- **Observer:** the player.
- **Behavior:** a block change in the wilds marks the section that holds the block
  (`persistence.md`, SAVE-COLUMN-002). The server writes the section to the save. After a restart,
  the block at that position is the block of the block change.
- **Edge cases:** a break, a place and a change of a block state are block changes. A block change
  in a column that the save does not hold writes the column. A restart does not put back the block
  that the terrain of the world seed places at that position.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a player must find the wilds as
the player left them. A region that the server makes again at each start loses every shelter and
every chest of the players.

## Unresolved

None
