# The home upgrade at the Tally Slate

This document states the upgrade of a home. A player carries the counted good of the counter to
the home, uses the Tally Slate, pays the cost of the next level and sees the room change. The
document states the upgrade site, the level rows, the level of a home, the cost, the purchase, the
room change and the persistence of the level and of the contents of the chest and the wardrobe. It
does not state the home shape, the hearth door, the layout of the chest or the wardrobe, the trade
counter, the application data store or the byte layout of the protocol packets.

`hearth-door.md` owns the home, the home shape, the home door, the chest and the wardrobe.
`trade-counter.md` owns the counter, the counted good and the trade. `persistence.md` owns the
save. `block-simulation.md` owns a block state. `inventory.md` and `item-stack.md` own the player
inventory and a stack. This document reuses the terms of these documents.

The season gives the names that the player sees. The player knows the upgrade site as the Tally
Slate. The season names level 1 the Shelves and level 2 the Little Stove.

## 0. Conventions

### 0.1 Terms

- **Pack stack**: as `registry.md`, section 0.1, defines it.
- **Home**, **home shape**, **use**, **chest**, **wardrobe**, **container block**: as
  `hearth-door.md`, section 0.1, define them.
- **Counted good**: as `trade-counter.md`, section 0.1, defines it.
- **Stack**, **count**: as `item-stack.md`, section 0.1, define them.
- **Player inventory**: as `inventory.md`, section 0.1, defines it.
- **Block state**: as `block-simulation.md`, section 0.1, defines it.
- **Restart**: as `wilds-region.md`, section 0.1, defines it.
- **Upgrade data**: the data-pack shape that states the Tally Slate position and the level rows.
- **Tally Slate position**: the block position in a home that the upgrade data states.
- **Tally Slate**: the block at the Tally Slate position of a home. The player knows it as the
  Tally Slate.
- **Use of the Tally Slate**: a use of the block at the Tally Slate position of the home of the
  player.
- **Level row**: an entry of the upgrade data. The rows are in the order of their level. The first
  row is level 1. A level row states an upgrade cost, a level name and a room change.
- **Level row of a level**: the level row at the position of that level in the order of the rows.
  The level row of level 1 is the first row.
- **Level**: the upgrade level of a home. It is a number from 0. It starts at 0. A purchase raises
  it by one to at most the maximum level. No event lowers it.
- **Maximum level**: the number of level rows of the upgrade data.
- **Upgrade cost**: the count of the counted good that a level row states.
- **Level name**: the text that a level row states for the player.
- **Room block**: an entry of a room change. It has a block position in a home and a block state.
- **Room change**: the list of room blocks that a level row states.
- **Holds the upgrade cost**: a player holds the upgrade cost of a level when the player inventory
  holds at least the count of the counted good that the level row of that level states.
- **Purchase**: the action that a use of the Tally Slate starts.

### 0.2 Provenance

The labels are those of `registry.md`, section 0.3. Each rule states its kind and its confidence.
Every rule of this document has the label `design`, because the chapter makes a choice of its own
content and its own rules. Each rule states its observer. The observer is the player, the vanilla
client or the data pack.

### 0.3 ID prefix

`HUP`.

### 0.4 Scope

In scope: the upgrade data, the Tally Slate, the level of a home, the level rows, the upgrade cost,
the level name, the purchase, the room change and the persistence of the level and of the contents
of the chest and the wardrobe.

Out of scope: the home shape, the hearth door, the bed, the chest and the wardrobe layout, the
counter and its offers, the application data store, the byte layout of the protocol packets, the
Affliction, the wilds and the dungeon.

## 1. The upgrade site

### HUP-001: The data pack states the upgrade data

- **Observer:** the data pack.
- **Behavior:** the pack stack states the upgrade data. The upgrade data states the Tally Slate
  position and the level rows. The Tally Slate position is a block position in a home. The home
  shape does not state the Tally Slate position. The block at the Tally Slate position is not an
  air block, and it is the Tally Slate. The upgrade data states at least two level rows. Each level
  row states an upgrade cost of at least one, a level name that is not empty and a room change of
  at least one room block. The position of a room block is in a home. It is not a position of the
  home shape and it is not the Tally Slate position.
- **Edge cases:** the load fails with an error for each of these conditions, and the error names
  the part:
  - the upgrade data is absent;
  - the upgrade data states fewer than two level rows;
  - an upgrade cost is 0;
  - a level name is empty;
  - a room change holds no room block;
  - the Tally Slate position is a position of the home shape;
  - the position of a room block is a position of the home shape;
  - the position of a room block is the Tally Slate position;
  - the block at the Tally Slate position is an air block;
  - a room change of a level changes the block at the position of a container block of an earlier
    level;
  - the pack stack states no counter data (`trade-counter.md`, TRD-001).

  A change of the upgrade data changes the site, the cost, the name or the room change after a
  reload.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the site, the levels and the room
change are content of the data pack. A fixed block list, price or name binds the chapter to one
room, and the pack can change it.

### HUP-002: A home has one Tally Slate

- **Observer:** the player.
- **Behavior:** a home has one Tally Slate at the Tally Slate position. The player sees the Tally
  Slate in the home at every level and after a restart. The Tally Slate is not the chest and not
  the wardrobe. A player cannot break the Tally Slate. The Tally Slate stays at its position.
- **Edge cases:** the rule applies at level 0 and at the maximum level. No room change moves the
  Tally Slate.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a site that a player can remove, or
that a level replaces, ends the upgrade for that home.

## 2. The levels

### HUP-003: The level of a home starts at zero

- **Observer:** the player.
- **Behavior:** a home has a level. The level of a home that a player enters for the first time is
  0. A purchase raises the level by one. No event lowers the level. A purchase does not raise the
  level above the maximum level. Two players have two levels that are independent.
- **Edge cases:** a change of the upgrade data does not lower the level. A home can hold a level
  above the maximum level after such a change, and a purchase then gains no level. A restart does
  not change the level (HUP-009).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the level is the progress of the
room. A level that falls loses the counted good of the player.

### HUP-004: The data pack states the cost and the name of each level

- **Observer:** the data pack.
- **Behavior:** the upgrade data states the level rows in the order of their level. The level row
  of level n states the upgrade cost, the level name and the room change of level n. The item of
  the upgrade cost is the counted good. The pack stack states the key of the counted good in the
  counter data (`trade-counter.md`, TRD-001). A change of a level row changes the cost, the name or
  the room change of that level after a reload. No rule of this document states an upgrade cost,
  an item key, a level name or a room block.
- **Edge cases:** a reload that adds a level row adds a level to every home. A reload that changes
  an upgrade cost changes the cost of the next purchase. A level row that the pack stack does not
  state does not exist.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the price and the name of the room
are content of the data pack, as the offer rows of the counter are (`trade-counter.md`, TRD-004).

## 3. The purchase

### HUP-005: A player who holds the cost buys the next level

- **Observer:** the player.
- **Behavior:** a use of the Tally Slate by a player starts a purchase. The use opens no screen. A
  player who is at a level below the maximum level and holds the upgrade cost of the next level
  pays that cost and gains that level. The purchase removes the count of the counted good from the
  player inventory, sets the level to the next level, applies the room change of the level row of
  that level and sends a message with the level name to the player. A purchase either pays the
  cost, gains the level and applies the whole room change, or changes no stack, no level and no
  block.
- **Edge cases:** a player who does not hold the upgrade cost gains no level and loses no item. A
  player at the maximum level gains no level and loses no item. The purchase takes the count from
  one stack or from more than one stack of the player inventory. A use of a block of the home that
  is not the Tally Slate does not start a purchase.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a purchase is one exchange, as a
trade at the counter is one exchange (`trade-counter.md`, TRD-007). A partial purchase takes the
counted good and gives no room.

### HUP-006: A level changes the room

- **Observer:** the player.
- **Behavior:** after the purchase of level n, the block at the position of each room block of the
  level row of level n is the block state of that room block. At each position of the room change,
  the new block state differs from the block state that the position holds before the purchase. The
  player sees the new block at each position. A room block can state a container block. A use of
  that container block opens its inventory, and the player can put a stack in it.
- **Edge cases:** a room change of a later level can replace the block of an earlier level at the
  same position. A room change does not change the block at the position of a container block of an
  earlier level. A room change does not change a position of the home shape. The player can enter
  and walk in the home after the purchase.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a level must be a place that the
player sees and uses, not a number. The room of the chapter grows with the counted good.

### HUP-007: The upgrade keeps the chest and the wardrobe

- **Observer:** the player.
- **Behavior:** a room change does not change the chest and does not change the wardrobe. After a
  purchase, a use of the chest opens the stacks that the chest held before the purchase. A use of
  the wardrobe opens the stacks that the wardrobe held before the purchase. The purchase removes no
  item from the chest and no item from the wardrobe.
- **Edge cases:** the rule applies at each level. The home keeps the contents of the chest and the
  wardrobe through each purchase and through a restart (HUP-010).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the chest and the wardrobe are the
store of the player (`hearth-door.md`, HRD-008). A room change that empties them loses the salvage
of the player.

## 4. The client

### HUP-008: The vanilla client sees the purchase

- **Observer:** the vanilla client.
- **Behavior:** after a purchase, the client of the player receives the block state of each
  position of the room change and shows the new block at each position. The client shows the level
  name as a message. The client shows no error. The client accepts a second purchase after the
  first purchase.
- **Edge cases:** the client shows the new block without a reload of the home. A use of the Tally
  Slate that changes nothing sends no block state and no message.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the change is a change of the world
that the server causes. The vanilla client must show it at once, and it must show the name of the
level that the player bought.

## 5. Persistence

### HUP-009: The level survives a restart

- **Observer:** the player.
- **Behavior:** the level of a home is persistent state of the server. After a restart, a home has
  the level that it had before the restart. A use of the Tally Slate after the restart buys the
  level of the next level row. The server writes the level at a save and reads the level at a
  start. This rule does not name the store of the level.
- **Edge cases:** a restart does not lower the level and does not add a level. A restart after a
  save keeps the level of the last purchase.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the home remembers what the player
carries home. A level that returns to 0 at each restart loses the counted good of the player.

### HUP-010: The chest and the wardrobe survive a restart

- **Observer:** the player.
- **Behavior:** after a restart, a use of the chest of a home opens the stacks that the chest held
  before the restart. A use of the wardrobe opens the stacks that the wardrobe held before the
  restart. The server writes the stacks of the chest and the wardrobe with the blocks of the home
  (`persistence.md`, SAVE-CHUNK-001; `container-loot.md`, CTL-HLD-002). A restart changes no stack
  of the chest and no stack of the wardrobe.
- **Edge cases:** a chest with no stack stays empty. A chest with a stack keeps the stack. A
  wardrobe with a stack keeps the stack.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the chest and the wardrobe are
where the player keeps what the world no longer makes. A restart that empties them loses the
salvage of the player.

## 6. The data pack

### HUP-011: No rule states a value of the upgrade

- **Observer:** the data pack.
- **Behavior:** no rule of this document states a Tally Slate position, an upgrade cost, an item
  key, a level name or a room block. The upgrade data states them. A rule of this document names a
  role of the upgrade data, and it states no value of that role. A change of the upgrade data
  changes the upgrade after a reload.
- **Edge cases:** a pack that changes an upgrade cost and a room change changes both. A pack that
  changes no level row changes no rule.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the chapter is data-driven. A price
or a block list in a rule duplicates the pack, and a change of the pack then disagrees with the
text.

## Unresolved

None.
