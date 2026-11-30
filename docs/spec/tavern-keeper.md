# The tavern keeper of the Lantern & Line

This document states the keeper of the tavern. A survivor enters the tavern, meets the keeper,
and reads the one line that the keeper gives. The document states the keeper data, the keeper
entity and the meeting. It states the line, the absence of a screen and the absence of a trade. It
states the absence of per-player state. It does not state the tavern shape, the hearth door, the
home, the counter of Relay Nine, its offers or the Affliction.

`hearth-door.md` owns the tavern, the tavern shape, the tavern spawn point and the tavern arrival
point. `trade-counter.md` owns the counter of Relay Nine, its offer set and its merchant screen.
`client-entities.md` owns the custom name and the visible flag of an entity. `login.md` owns the
server, the client and the vanilla client. This document reuses the terms of these documents.

The season gives the names that the player sees. The player knows the keeper as Mother Tallow and
the tavern as the Lantern & Line. The season gives the letters of the line. No rule of this
document states those letters.

## 0. Conventions

### 0.1 Terms

- **Server**, **client**, **vanilla client**: as `login.md`, section 0.1, defines them.
- **Pack stack**, **registry**: as `registry.md`, section 0.1, defines them.
- **Tavern**, **tavern shape**, **tavern arrival point**, **free position**, **solid block**: as
  `hearth-door.md`, section 0.1, defines them.
- **Restart**: as `wilds-region.md`, section 0.1, defines it.
- **Interaction**: as `trade-counter.md`, section 0.1, defines it.
- **Custom name**, **visible flag**: as `client-entities.md`, CENTS-DATA-002, indices 2 and 3,
  define them.
- **Living entity**: as `entity-physics.md`, section 0.1, defines it.
- **Entity type**: a key of the registry `minecraft:entity_type`.
- **Keeper data**: the part of the tavern shape that states the keeper position, the keeper entity
  type, the custom name of the keeper and the line. This document adds the keeper data to the
  tavern shape.
- **Keeper position**: the block position in the tavern that the keeper data states.
- **Keeper entity type**: the key of the registry `minecraft:entity_type` that the keeper data
  states.
- **Custom name of the keeper**: the text that the keeper data states for the keeper.
- **Keeper**: the one entity of the keeper entity type in the tavern. The player knows the keeper
  as Mother Tallow.
- **Tavern counter**: the block region of the tavern that separates the keeper position from the
  tavern arrival point. The blocks of the tavern counter are solid blocks. The keeper stands
  behind the tavern counter.
- **Line**: the welcome that the keeper gives at a meeting. The keeper data states its text.
- **Meeting**: an interaction of a player with the keeper while the player is in the tavern.
- **Quest**: a task that the server tracks for one player, with a completion state.
- **Per-player state of the keeper**: a value that the server keeps for the keeper and one player.

### 0.2 Provenance

The labels are those of `registry.md`, section 0.3. Each rule states its kind and its confidence.
Every rule of this document has the label `design`, because the keeper is original to the chapter.
Each rule states its observer. The observer is the player, the vanilla client, the server or the
data pack.

### 0.3 ID prefix

`TKV`.

### 0.4 Scope

In scope: the keeper data, the keeper position, the keeper entity type, the custom name of the
keeper, the line, the meeting, the absence of a screen, the absence of a trade, the absence of
per-player state and the result of an interaction outside the tavern.

Out of scope: the tavern shape and its other parts, the hearth door, the home, the counter of Relay
Nine, its offers and its merchant screen, the blocks of the tavern counter, the byte layout of the
protocol packets, a second NPC and the Affliction.

## 1. The keeper and the tavern

### TKV-001: The tavern shape states the keeper data

- **Observer:** the data pack and the server.
- **Behavior:** the pack stack states the tavern shape (`hearth-door.md`, HRD-004). The tavern
  shape states the keeper data. The keeper data states the keeper position, the keeper entity type,
  the custom name of the keeper and the line. The keeper position is a free position in the
  tavern, behind the tavern counter. The keeper entity type is a key of the registry
  `minecraft:entity_type` and is a living entity type. The custom name of the
  keeper is not empty. The line is not empty. The keeper data states one keeper position, one
  keeper entity type, one custom name and one line. The keeper data states no offer set, no trade,
  no quest and no per-player state.
- **Edge cases:** the load fails with an error for each of these conditions, and the error names
  the part:
  - a part of the keeper data is absent;
  - the keeper position is not a free position;
  - the keeper entity type is not an entry of the registry `minecraft:entity_type`;
  - the keeper entity type is not a living entity type;
  - the custom name of the keeper is empty;
  - the line is empty.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the keeper, her place, her body,
her name and her line are content of the data pack. A fixed coordinate, a fixed entity type or a
fixed line binds the chapter to one tavern.

### TKV-002: The tavern holds one keeper

- **Observer:** the player.
- **Behavior:** the server makes one keeper when the server places the tavern shape. The keeper is
  an entity of the keeper entity type. The keeper stands at the keeper position. The tavern holds
  one keeper. The server does not make a keeper for a player, for a join, for a respawn or for a
  meeting. A player who enters the tavern sees one keeper.
- **Edge cases:** two players who enter the tavern see the same keeper. A restart restores one
  keeper at the keeper position and does not make a second keeper.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the keeper is one presence of the
tavern, not a copy for each player. A keeper for each player breaks the shared room.

### TKV-003: The keeper stays behind the tavern counter

- **Observer:** the player and the vanilla client.
- **Behavior:** the keeper stays at the keeper position. The keeper does not follow a player. No
  player and no other entity moves the keeper from the keeper position. The keeper does not die.
  The custom name of the keeper is the text of the keeper data. The visible flag of the keeper is
  true. The vanilla client shows the name tag of the keeper with the custom name, as
  `client-entity-render.md`, CEREN-NAME-001, states. A player who stands at the tavern arrival
  point sees the keeper behind the tavern counter.
- **Edge cases:** a player who attacks the keeper gives no damage. A player who pushes the keeper
  moves no block position of the keeper. The keeper moves in no game mode and in no state of the
  world.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a keeper who wanders, follows a
player or dies ends the meeting for every player. The season calls the keeper a safe presence.

## 2. The meeting and the line

### TKV-004: A meeting sends the line to the player alone

- **Observer:** the player and the vanilla client.
- **Behavior:** a meeting is an interaction of a player with the keeper. The player is in the
  tavern at the meeting. The meeting sends the line as one chat message to that player. The
  vanilla client of that player shows the line in the chat. The keeper sends the line to no other
  player. The meeting gives no item to the player.
- **Edge cases:** a player who does not interact with the keeper reads no line. An interaction
  with an entity that is not the keeper sends no line. Two players who stand next to the keeper
  and interact each read the line in their own chat.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the line is the one thing that
the keeper gives. A line to every player in the tavern is noise for a player who does not interact.

### TKV-005: Every meeting gives the same line

- **Observer:** the player.
- **Behavior:** every meeting of a player with the keeper sends the line. A second meeting sends
  the same line as the first meeting. The line does not change with the number of meetings, the
  player or the time of day. It does not change with the state of the world or the number of
  players in the tavern. The keeper does not select the line at random. A meeting has no cooldown.
- **Edge cases:** a player who meets the keeper many times reads the same line every time. Two
  players who meet the keeper read the same line. A meeting that follows another meeting sends
  the line.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the keeper has one line. A
variant, a random pick or a cooldown makes the one line a system that the room does not need.

## 3. No screen, no trade and no state

### TKV-006: A meeting opens no screen and holds no trade

- **Observer:** the vanilla client and the player.
- **Behavior:** the keeper opens no screen. A meeting opens no screen. The vanilla client shows no
  screen after a meeting. The keeper holds no offer set and no trade. A meeting opens no merchant
  screen. A meeting changes no stack of the player inventory, no selected slot, no experience, no
  health and no game mode. The keeper is not the counter of Relay Nine. The counter of Relay Nine,
  its offer set and its merchant screen stay in `trade-counter.md` (TRD-003, TRD-009).
- **Edge cases:** an interaction with the keeper does not open the merchant screen. A player who
  holds an item in the hand keeps the item and the selected slot.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the keeper keeps the room, not a
counter. A merchant screen in the tavern duplicates the counter of Relay Nine and needs an offer
set that the tavern does not have.

### TKV-007: The keeper keeps no per-player state

- **Observer:** the server and the player.
- **Behavior:** the keeper holds no record of a meeting, of a player or of a count. It holds no
  record of a cooldown, of a welcome, of a quest or of a progress value. The keeper is one entity
  of the tavern, not one entity for each player. The save holds no value of the keeper for one
  player. A meeting writes no value to the save. The keeper gives no quest and tracks no quest. A
  meeting changes no field of the player.
- **Edge cases:** a player who meets the keeper one hundred times reads the same line at the
  hundredth meeting. A player who meets the keeper after a restart reads the same line.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a meeting has no effect that a
later meeting reads. A per-player value is a hidden save key that the meeting does not need.

## 4. The tavern and the other places

### TKV-008: A player outside the tavern cannot meet the keeper

- **Observer:** the player.
- **Behavior:** the keeper exists in the tavern only. A player in another dimension cannot see the
  keeper and cannot meet the keeper. An interaction with an entity in another dimension sends no
  line. The keeper appears in no dimension except the tavern.
- **Edge cases:** a player in the wilds or in a home who interacts with an entity reads no line. A
  player who returns to the tavern can meet the keeper.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the keeper keeps the tavern. A
keeper who appears outside the tavern follows a player, and the season does not state that.

## Unresolved

None
