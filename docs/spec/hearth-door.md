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
- **Tavern shape**: the layout that the data pack states for the tavern. It has the hearth door
  position, the tavern spawn point and the tavern arrival point.
- **Tavern spawn point**: the block position in the tavern where a player who joins the server
  for the first time appears, and where a player appears after a death.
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
- **Normal play**: the play of a player who does not use an operator command.

### 0.2 Provenance

The labels are those of `registry.md`, section 0.3. Each rule states its kind and its confidence.
Every rule of this document has the label `design`, because the behaviour is original to the
chapter. Each rule states its observer. The observer is the player, the vanilla client, the data
pack or a user of the library.

### 0.3 ID prefix

`HRD`.

### 0.4 Scope

In scope: the tavern, the hearth door, the home, the home door, the spawn of a player, the death
of a player and the client view of a door travel.

Out of scope: the contents of the chest and the wardrobe, the upgrade of the home, the Rustfall,
the dungeon, the NPCs, the Affliction and the store of the server.

## 1. The tavern and the spawn

### HRD-001: The tavern is the spawn of a player

- **Observer:** the player.
- **Behavior:** the dimension of the world spawn is the tavern. The block position of the world
  spawn is the tavern spawn point. A player who joins the server for the first time appears at the
  tavern spawn point.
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

### HRD-004: The data pack states the tavern

- **Observer:** the data pack.
- **Behavior:** the data pack states the dimension of the tavern and the tavern shape. The tavern
  shape has these block positions:
  - the hearth door position;
  - the tavern spawn point;
  - the tavern arrival point.

  The block at the hearth door position is a door block. The tavern spawn point is a free
  position. The tavern arrival point is a free position and is next to the hearth door position.
  The server must not select the hearth door from a block id in code. A change of the data pack
  changes the hearth door position without a change of code.
- **Edge cases:** the load fails with an error when the tavern shape does not satisfy these
  conditions. The error names the position that fails.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the tavern is content of the
data pack. A fixed block id binds the chapter to one door type.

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
the same home and keeps the home a place of the data pack. A change of the data pack changes
every home without a change of code.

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
- **Edge cases:** the client accepts the dimension of the home of a player after a use of the
  hearth door. The client accepts the tavern after a use of a home door. The travel keeps the
  inventory, the health and the game mode of the player (`dimension-change.md`, DIM-CHG-001).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the tavern and the homes are
different dimensions. The client must drop the old place and load the new place.

## Unresolved

None.
