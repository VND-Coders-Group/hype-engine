# The Sealed Satchel opened at the home

This document states the open of a sealed satchel at the home. A player buys a sealed satchel at
the counter, carries it home, uses it at the home and receives the contents of the contents table.
The document states the place of the open, the contents table, the inventory-fit condition, the
removal of the sealed satchel, the single evaluation of the contents table, the delivery of the
contents and the result in every other place. It does not state the counter, its offers, the copper
turn-in, the home shape, the hearth door, the home upgrade, the layout of the chest and the
wardrobe, the item keys of the contents or the byte layout of the protocol packets.

`trade-counter.md` owns the counter, the sealed satchel item, the unique offer and the refusal to
open a sealed satchel in Relay Nine. `hearth-door.md` owns the home, the plot, the home dimension
and the home shape. `loot.md` and `container-loot.md` own the loot table and the roll.
`inventory.md` and `item-stack.md` own the player inventory and the stack. This document reuses the
terms of these documents.

The season gives the names that the player sees. The player knows the item as the Sealed Satchel
and the place as the player's room. The season names the contents. No rule of this document states
an item key of the contents.

## 0. Conventions

### 0.1 Terms

- **Server**, **client**: as `login.md`, section 0.1, defines them.
- **Pack stack**, **registry**: as `registry.md`, section 0.1, defines them.
- **Loot table**, **table**, **drop list**, **context**, **luck**, **key set**, **keyed stream**,
  **draw**: as `loot.md`, section 0.1, defines them.
- **Sealed satchel item**, **open of a sealed satchel**, **counter data**: as `trade-counter.md`,
  section 0.1, defines them. The player knows the item as the Sealed Satchel.
- **Relay Nine**: as `wilds-region.md`, section 0.1, defines it.
- **Tavern**, **home**, **plot**, **home dimension**, **use**, **home arrival point**: as
  `hearth-door.md`, section 0.1, defines them.
- **Stack**, **empty stack**: as `item-stack.md`, section 0.1, defines them.
- **Player inventory**: as `inventory.md`, section 0.1, defines it.
- **Insert rule**: as `inventory.md`, INV-INS-001, states it.
- **Position of the player**: the three coordinates of the player in the dimension of the player.
- **Block position of the player**: the block position that holds the position of the player.
- **Threshold**: the block region of the plot of one player. A block position is at the threshold
  when the position is in that region. A player is at the threshold when the dimension of the
  player is `mcrs:home` and the block position of the player is at the threshold of the plot of
  that player.
- **Contents table**: the loot table whose key the counter data states for the contents of a sealed
  satchel.
- **Contents**: the drop list that one evaluation of the contents table gives.
- **Open**: the open of a sealed satchel (`trade-counter.md`, section 0.1). This document calls it
  the open.

### 0.2 Provenance

The labels are those of `registry.md`, section 0.3. Each rule states its kind and its confidence.
Every rule of this document has the label `design`, because the chapter makes a choice of its own
content and its own rules. Each rule states its observer. The observer is the player, the server,
the vanilla client or the data pack.

### 0.3 ID prefix

`SLP`.

### 0.4 Scope

In scope: the open of a sealed satchel at the home, the threshold, the contents table and its key
in the counter data, the inventory-fit condition, the removal of the sealed satchel, the
evaluation of the contents table, the delivery of the contents and the result of an open in every
other place.

Out of scope: the counter, its offers, the copper turn-in and the sealed satchel item of the
unique offer (`trade-counter.md`); the home shape, the hearth door, the chest and the wardrobe
(`hearth-door.md`); the home upgrade (`home-upgrade.md`); the item keys and the names of the
contents; the byte layout of the protocol packets; the White Ward, the Bore, the Lodger and the key
door.

## 1. The contents table

### SLP-001: The data pack states the contents table

- **Observer:** the server and the data pack.
- **Behavior:** the pack stack states the counter data (`trade-counter.md`, TRD-001). This
  document adds one part to the counter data: the key of the contents table. The key is a key of
  the registry `minecraft:loot_table`. The contents table states its pools, its entries, its
  conditions and its stacks. No rule of this document states an item key or a count of the
  contents. The season names the contents. A change of the contents table changes the contents
  after a reload. A change of the key in the counter data changes the contents table after a
  reload.
- **Edge cases:** the load fails with an error that names the counter data when the counter data
  states no key of the contents table. The load fails with an error that names the key when the
  pack stack holds no loot table with that key (`registry.md`, REG-REF-002). The load fails with
  an error that names the entry when the contents table names an item key that the pack stack does
  not hold (`registry.md`, REG-REF-002). The contents table obeys the load rules of `loot.md`. A
  contents table that gives an empty drop list is allowed.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the contents are content of the
data pack. A fixed list of items binds the chapter to one reveal, and the pack can change it. The
season owns the names of the contents.

## 2. The open

### SLP-002: The open gives the contents only at the home

- **Observer:** the player.
- **Behavior:** an open gives the contents only when the player is at the threshold of the home of
  that player. The home of the player is the plot of that player (`hearth-door.md`, HRD-007 and
  HRD-014). In every other place, the open does not give the contents and SLP-006 states the
  result.
- **Edge cases:** an open in the tavern, in Relay Nine or in the wilds is not at the threshold. An
  open at the home arrival point of the player is at the threshold. An open at a block position
  outside the plot of the player is not at the threshold. A player cannot reach the plot of
  another player in normal play (`hearth-door.md`, HRD-009).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the home is the only place of the
chapter where the satchel opens. An open in the tavern or in the wilds removes the reason to walk
home.

### SLP-003: The contents fit the player inventory

- **Observer:** the player.
- **Behavior:** the contents fit the player inventory when the insert rule (`inventory.md`,
  INV-INS-001) puts each item of the contents into the player inventory, and the number of items
  that find no room is 0 (`inventory.md`, INV-INS-002). A stack of the contents that is the empty
  stack adds no item and does not stop the fit. The server divides a stack of the contents before
  the fit (`loot.md`, LOOT-OUT-001).
- **Edge cases:** the contents fit when each slot that they need is a slot that the insert rule
  selects. The contents fit also when an armour slot or the off-hand slot holds a stack. The
  contents do not fit when the player inventory holds no slot for a stack of the contents, also
  when the stack of the used sealed satchel item holds one item. A player who holds no sealed
  satchel item makes no open (SLP-008).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the open is one exchange, and the
fit check keeps the sealed satchel of a player whose inventory is too full.

### SLP-004: An open at the home gives the contents

- **Observer:** the player.
- **Behavior:** an open at the threshold of the home of the player gives the contents of one
  evaluation of the contents table (`loot.md`, LOOT-EVL-001), when the contents fit the player
  inventory (SLP-003). Thus a fitting open rolls the contents table once. The contents are the drop
  list of that evaluation. Such an open removes exactly one sealed satchel item from the player
  inventory and puts each stack of the contents into the player inventory with the insert rule
  (`inventory.md`, INV-INS-001). The open gives every stack of the contents, or gives no item. An
  open that does not fit removes no item and gives no item.
- **Edge cases:** the open removes one item from the stack that the player uses, and that stack
  keeps its other items. An open with an empty drop list removes one sealed satchel item and
  gives no item. The open makes no second evaluation of the contents table. The open removes no
  other item.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the open is one exchange, as a
trade at the counter is one exchange (`trade-counter.md`, TRD-007). A partial open takes the
satchel and gives nothing.

### SLP-005: A fitting open evaluates the contents table with the context of the player

- **Observer:** the server and the data pack.
- **Behavior:** a fitting open evaluates the contents table with the key set `chest` (`loot.md`,
  LOOT-CTX-011). The context holds the parameter `origin` at the position of the player and the
  parameter `this_entity` as the player. The luck is the luck of the player (`loot.md`,
  LOOT-CTX-015). The evaluation takes its draws from a keyed stream (`loot.md`, LOOT-RND-009). The
  fourth value of the key is the UUID of the player.
- **Edge cases:** a contents table of a type other than `chest` uses this context all the same
  (`loot.md`, LOOT-CTX-012). The load checks the contents table against its own type (`loot.md`,
  LOOT-CTX-013). The field `random_sequence` of the contents table has no effect on the draws
  (`loot.md`, LOOT-RND-009).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: each fitting open is one roll at
one player, and a keyed stream gives the same distribution for each open. The context gives a
condition of the table the place of the player.

### SLP-006: An open in every other place changes nothing

- **Observer:** the player.
- **Behavior:** an open of a sealed satchel by a player who is not at the threshold of the home of
  that player gives no item, removes no item and opens no screen. The sealed satchel item stays in
  the player inventory. This is the result in Relay Nine (`trade-counter.md`, TRD-008), in the
  tavern, in the wilds and in every other place.
- **Edge cases:** the rule applies to a player in the home dimension whose block position is
  outside the plot of that player. An open at the threshold whose contents do not fit (SLP-003)
  is not this rule.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: Vetch opens no satchel where the
dust can hear. The player carries the satchel home, and only the home opens it.

### SLP-007: The open changes no screen, no block and no container

- **Observer:** the player.
- **Behavior:** an open opens no screen for the player. The open changes no block of the home. The
  open changes no level of the home (`home-upgrade.md`, HUP-003). The open changes no stack of the
  chest and no stack of the wardrobe (`hearth-door.md`, HRD-008). The open sends no message to the
  player.
- **Edge cases:** the rule applies to an open that fits and to an open that does not fit. An open
  in a place that is not the threshold also opens no screen (SLP-006).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the reveal is the contents of the
player inventory, not a menu. The home is where the player keeps the chest and the wardrobe, and
an open must not touch them.

### SLP-008: A second sealed satchel opens the second time

- **Observer:** the player.
- **Behavior:** a player who holds at least two sealed satchel items and is at the threshold can
  make a second open after the first open. A second open that fits removes exactly one sealed
  satchel item and gives the contents of a new evaluation of the contents table (SLP-004). The
  first open changes no part of the contents table and no part of the home. A player who uses a
  stack of one sealed satchel item and makes an open that fits holds no sealed satchel item after
  the open.
- **Edge cases:** a player who holds no sealed satchel item makes no open. A second open that does
  not fit removes no item. Each open is one exchange (SLP-004).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the player can buy another
satchel at the counter. A first open that stops the second binds the chapter to one reveal for
each player.

## Unresolved

None
