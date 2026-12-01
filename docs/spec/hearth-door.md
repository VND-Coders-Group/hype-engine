# The hearth door loop: the tavern, the home and the return

This document states the door loop of the chapter. A player joins the tavern, uses the hearth
door to enter a personal home, uses the home door to return to the tavern, and respawns in the
tavern after a death. The document states the places, the doors, the spawn of a player and the
rules that move a player from one place to another. It does not state the contents of the chest
and the wardrobe, the upgrade of the home, the Rustfall, the dungeon, the NPCs or the Affliction.
`dimension-change.md` states the packets of a change of dimension. `player-death.md` states the
death screen, the drops and the respawn.

The season gives the names that the player sees. The player knows the tavern as the Lantern &
Line, the hearth door as the Kept Door, the home as the player's room, the home door as the door
on the player's side, the chest as the salvage chest, and the wilds as the Rustfall.

## 0. Conventions

### 0.1 Terms

- **Tavern**: the shared dimension of the server. It holds the tavern shape, the hearth door and
  the world spawn.
- **Tavern shape**: the layout of the tavern. The tavern shape is a builtin asset of the server,
  composed at startup. It has the hearth door position, the tavern spawn point and the tavern
  arrival point.
- **Start piece**: the piece of a structure where the generation of the structure starts. The start
  piece of the tavern holds the tavern shape.
- **Room template**: the template of the start piece of the tavern. It states the blocks of the
  tavern room. The room template is a builtin asset of the server, composed at startup.
- **Orientation**: the rotation of a start piece around the vertical axis.
- **Tavern spawn point**: the block position in the tavern where a player who joins the server
  appears, and where a player appears after a death.
- **Tavern arrival point**: the block position in the tavern where a player appears after a use
  of a home door.
- **World spawn**: as `player-death.md`, section 0.1, defines it.
- **Respawn point**: as `player-death.md`, section 0.1, defines it.
- **Hearth door**: the door block of the tavern that sends a player to the home of that player.
- **Door block**: a block in the `minecraft:doors` block tag.
- **Door position**: the block position of the lower half of a door block.
- **Use**: the action of a player on a block with the right mouse button. The vanilla client
  sends a use to the server.
- **Use of a door**: a use of the block at the door position or of the block above that position.
- **Home**: the personal place of one player. A home holds one bed, one chest, one wardrobe, the
  home door and the home arrival point. Each player has one home.
- **Home dimension**: the dimension that holds the plot of each player. The key of the home
  dimension is `mcrs:home`.
- **Plot**: the block region of the home dimension that the home of one player occupies. Each
  player has one plot.
- **Home door**: the door block of a home that sends a player to the tavern.
- **Home arrival point**: the block position in a home where a player appears after a use of the
  hearth door.
- **Home shape**: the layout that the data pack states for a home. It has the home door position,
  the home arrival point, the bed position, the chest position and the wardrobe position.
- **Bed block**: a block in the `minecraft:beds` block tag.
- **Container block**: a block that opens an inventory for a player who uses it.
- **Bed**: the bed block of a home.
- **Chest**: the container block of a home at the chest position of the home shape.
- **Wardrobe**: the container block of a home at the wardrobe position of the home shape.
- **Door travel**: a move of one player from the tavern to a home, or from a home to the tavern,
  that a use of a door causes.
- **Solid block**: a block on which a player can stand.
- **Free position**: a block position where the block is an air block and the block below it is
  a solid block.
- **Next to**: a block position that touches another block position on one face.
- **Render distance**: as `client-fog.md`, section 0.1, defines it.
- **Normal play**: the play of a player who does not use an operator command.

### 0.2 Provenance

The labels are those of `registry.md`, section 0.3. Each rule states its kind and its confidence.
Every rule of this document has the label `design`, because the behaviour is original to the
chapter. Each rule states its observer. The observer is the player, the vanilla client, the data
pack or a user of the library.

### 0.3 ID prefix

`HRD`.

### 0.4 Scope

In scope: the tavern, the hearth door, the home, the home dimension, the plot of a player, the
home door, the spawn of a player, the death of a player and the client view of a door travel.

Out of scope: the contents of the chest and the wardrobe, the upgrade of the home, the Rustfall,
the dungeon, the NPCs, the Affliction and the store of the server.

## 1. The tavern and the spawn

### HRD-001: The tavern is the spawn of a player

- **Observer:** the player.
- **Behavior:** the dimension of the world spawn is the tavern. The block position of the world
  spawn is the tavern spawn point. A player who joins the server appears at the tavern spawn
  point.
- **Edge cases:** none.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the tavern is the shared hearth
and the place where the chapter starts. A new player must see the tavern first.

### HRD-002: The tavern is the place of the respawn

- **Observer:** the player.
- **Behavior:** a player who respawns after a death appears at the tavern spawn point.
- **Edge cases:** the rule applies to a death in the tavern, in a home and in another dimension.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a death returns the player to the
shared hearth, not to the place of the death and not to the home.

### HRD-003: A bed or a respawn anchor does not set the respawn point

- **Observer:** the player.
- **Behavior:** a use of a bed or of a respawn anchor does not set the respawn point of a player.
  A player who uses a bed or a respawn anchor and then dies respawns at the tavern spawn point.
- **Edge cases:** the rule applies to a bed or a respawn anchor in the tavern, in a home and in
  another dimension.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the tavern is the only respawn
point of the chapter. The reference sets the respawn point of a player to a used bed or a
respawn anchor (`player-death.md`, PLD-RSP-002 steps 2 and 3). The chapter does not keep that
behaviour.

## 2. The hearth door

### HRD-004: The data pack states the tavern dimension and the server composes the tavern shape

- **Observer:** the data pack and a user of the library.
- **Behavior:** the data pack states the dimension type, the dimension, the structure, the structure
  set, the template pool and the biome of the tavern. The tavern shape and the room template are
  builtin assets of the server, composed at startup. The tavern shape has these block positions:
  - the hearth door position;
  - the tavern spawn point;
  - the tavern arrival point.

  The block at the hearth door position is a door block and is the hearth door. The tavern spawn
  point is a free position. The tavern arrival point is a free position and is next to the hearth
  door position. A change of the hearth door position in the tavern shape moves the hearth door
  to that position.
- **Edge cases:** the load fails with an error when the tavern shape does not satisfy these
  conditions. The error names the position that fails.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the dimension and the structure of
the tavern are content of the data pack, so a data pack changes the tavern without a code change.
The tavern shape and the room template are builtin assets of the server, because the load reads
them together. The load fails when one of them is absent. A fixed block id binds the chapter to
one door type.

### HRD-005: The data pack states the home shape

- **Observer:** the data pack.
- **Behavior:** the data pack states one home shape. The home shape has these block positions:
  - the home door position;
  - the home arrival point;
  - the bed position;
  - the chest position;
  - the wardrobe position.

  The block at the home door position is a door block. The block at the bed position is a bed
  block. The blocks at the chest position and at the wardrobe position are container blocks. The
  home arrival point is a free position and is next to the home door position. Every home has
  the home shape.
- **Edge cases:** the load fails with an error when the home shape does not satisfy these
  conditions. The error names the position that fails.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: one home shape gives every player
the same home and keeps the home a place of the data pack. A change of the home shape changes
every home.

## 3. The home

### HRD-006: A use of the hearth door

- **Observer:** the player.
- **Behavior:** a use of the hearth door by a player sends that player to the home of that
  player. The player arrives at the home arrival point of that home.
- **Edge cases:** a use of a block of the tavern that is not the hearth door does not send the
  player to a home.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the right-click on the shared door
is the centre of the loop. The door is the same for every player, and the home is personal.

### HRD-007: A player has one home

- **Observer:** the player.
- **Behavior:** the first use of the hearth door by a player sends that player to a home with the
  home shape. Every later use of the hearth door by that player sends that player to the same
  home. The home of a player is not the home of another player.
- **Edge cases:** two players who use the hearth door at the same time arrive in two different
  homes.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the home is personal. A shared
home breaks the promise of the door.

### HRD-008: The home holds a bed, a chest and a wardrobe

- **Observer:** the player.
- **Behavior:** a home has one bed at the bed position, one chest at the chest position and one
  wardrobe at the wardrobe position of the home shape. A use of the chest opens the chest. A use
  of the wardrobe opens the wardrobe.
- **Edge cases:** a use of the bed does not set the respawn point of the player (HRD-003).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the home is a place with the
things the world no longer makes, not a menu.

### HRD-009: No path between homes

- **Observer:** the player.
- **Behavior:** in normal play, a player cannot reach the home of another player. A player in a
  home cannot see the home of another player.
- **Edge cases:** the home of a player is not in the tavern.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a home is private. The door of one
player must not open the home of another player.

### HRD-010: A use of the home door

- **Observer:** the player.
- **Behavior:** a use of the home door by a player sends that player to the tavern arrival point.
  The player arrives next to the hearth door.
- **Edge cases:** the home door sends the player to the tavern, not to the home of another
  player.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the return closes the loop at the
hearth door, where the player started.

## 4. The doors and the client

### HRD-011: The doors stay

- **Observer:** the player.
- **Behavior:** a player cannot break the hearth door or a home door. A door stays at its door
  position after a use.
- **Edge cases:** the rule applies in every game mode.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a broken door ends the loop for
one player or for every player.

### HRD-012: The client sees a change of dimension

- **Observer:** the vanilla client.
- **Behavior:** a door travel is a change of dimension. The vanilla client receives the packets of
  `dimension-change.md`, DIM-CHG-003, in the order that rule states. The client shows the new
  place and no error.
- **Edge cases:** the client accepts `mcrs:home` after a use of the hearth door. The client
  accepts the tavern after a use of a home door. The travel keeps the inventory, the health and
  the game mode of the player (`dimension-change.md`, DIM-CHG-001).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the tavern and the homes are
different dimensions. The client must drop the old place and load the new place.

## 5. The home dimensions and the plot of a player

### HRD-013: The data pack states the home dimension

- **Observer:** the data pack.
- **Behavior:** the data pack states the home dimension. The key of the home dimension is
  `mcrs:home`. Every world of the chapter has `mcrs:home` among its dimensions.
- **Edge cases:** the load fails with an error that names `mcrs:home` when the data pack states
  no dimension with that key. A world that has no `mcrs:home` among its dimensions does not open.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the home is a dimension of the
data pack, as the tavern is. The dimensions of a world are fixed when the world opens, so the key
must be present before a player uses the hearth door.

### HRD-014: A home is a plot of the home dimension

- **Observer:** the player.
- **Behavior:** a home is a plot of the home dimension, `mcrs:home`. The home shape of a plot is
  placed at the home door position of that plot. A player has one plot. Every use of the hearth
  door by a player sends that player to the plot of that player.
- **Edge cases:** two players have two plots. The plot of a player is not the plot of another
  player.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the home needs a place in the
world. One plot per player keeps the home personal, and the home shape keeps every plot the same
home.

### HRD-015: The plot of a player is persistent

- **Observer:** the player.
- **Behavior:** the plot of a player is persistent state of the server. After a restart, the plot
  of a player is the same block region. The blocks of a plot are the blocks that the plot held
  before the restart. A player who uses the hearth door after a restart arrives at the same plot.
- **Edge cases:** a restart moves no home shape of a plot and changes no block of a plot.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the home remembers what the
player carries home. A plot that moves after a restart loses the chest, the wardrobe and the level
of the player.

### HRD-016: A plot is separate and closed

- **Observer:** the player.
- **Behavior:** two plots do not touch. No block of a plot is next to a block of another plot.
  The boundary of a plot is made of blocks that normal play cannot break. A player in a plot
  cannot see another plot and cannot reach another plot.
- **Edge cases:** no block of another plot is in the render distance of the vanilla client at the
  home arrival point of a plot. A player cannot break a block of the boundary of a plot.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a home is private (HRD-009). A
player who reaches another plot, or who sees it, loses the privacy of that home.

### HRD-017: The home shape is there before the player

- **Observer:** the player.
- **Behavior:** before a player arrives at a plot, the home shape of that plot is placed. The home
  arrival point of the plot is a free position when the player arrives. The tavern arrival point
  is a free position when the player arrives at the tavern.
- **Edge cases:** a player who arrives at a plot finds the bed, the chest, the wardrobe and the
  home door of the home shape at their positions.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a player who arrives at an empty
plot falls, and a player who arrives at an occupied block is stuck. The home must exist before the
player uses the door.

### HRD-018: The client accepts the home dimension

- **Observer:** the vanilla client.
- **Behavior:** a door travel (HRD-012) is a travel from the tavern to `mcrs:home`, or a travel
  from `mcrs:home` to the tavern. The vanilla client accepts `mcrs:home`.
- **Edge cases:** the client shows the plot of the player after a use of the hearth door, and the
  tavern after a use of a home door. The client shows no error.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the home dimension is a dimension
of the data pack. The client decodes the dimension that the server sends, so it must accept the
home dimension.

## 6. The orientation of the tavern start piece

### HRD-019: The data pack states the orientation of the tavern start piece

- **Observer:** the data pack and the player.
- **Behavior:** the structure file of the tavern states the orientation of the start piece in the
  field `start_rotation`. The value of the field is one of `none`, `clockwise_90`, `180` and
  `counterclockwise_90`. The tavern states `none`. The door position, the tavern spawn point and
  the tavern arrival point of the tavern shape are positions in the frame of the start piece with
  the orientation `none`. The world block at the door position is the door block of the template of
  the start piece at the same local position. The world block at the tavern spawn point and the
  world block at the tavern arrival point are free positions. These results hold for every world
  seed.
- **Edge cases:** an absent field gives the start piece the random orientation of the reference
  (HRD-020).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the hearth door is the centre of
the loop, and its position is a position of the tavern shape. A random orientation of the start
piece moves the door block of the template away from the door position, so the world block at the
door position is not a door block.

### HRD-020: A structure file without an orientation keeps the random choice

- **Observer:** the data pack.
- **Behavior:** the field `start_rotation` is optional. A structure file that states no value for
  the field gives its start piece a random orientation, as the reference does, so no other
  structure of the pack changes. The load fails with an error that names the file when the value of
  `start_rotation` is not one of `none`, `clockwise_90`, `180` and `counterclockwise_90`.
- **Edge cases:** the rule applies to every structure file of the pack. The tavern states `none`
  (HRD-019), so the start piece of the tavern is not random.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the field is an extension of the
reference structure file. An absent field must give the reference behaviour, so a structure that
the chapter does not touch keeps its random orientation. A value outside the four is an error of
the pack, and a silent fallback hides it.

## Unresolved

None.
