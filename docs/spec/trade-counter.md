# Vetch's counter: the copper turn-in and the Sealed Satchel

This document states the trade counter of Relay Nine. A player finds one NPC in the dungeon, opens
the counter screen, turns copper items in for a counted good, and buys one sealed satchel with
copper items and a metal item. The document states the counter, its offers, the copper turn-in,
the sealed satchel, the screen and the identity of an offer. It does not state the home upgrade,
the price of the home upgrade, the application data store, the byte layout of the protocol packets
or the Affliction.

`wilds-region.md` owns Relay Nine, its dungeon, its chest and its loot. This document reuses the
terms of `wilds-region.md`, section 0.1, for Relay Nine, the dungeon, a copper item and a metal
item. `hearth-door.md` owns the terms free position and normal play. `login.md` owns server,
client, vanilla client, serverbound and clientbound.

The season gives the names that the player sees. The player knows the counter as Vetch, the item
of the unique offer as the Sealed Satchel, and a metal item as bright wire.

## 0. Conventions

### 0.1 Terms

- **Server**, **client**, **vanilla client**, **serverbound**, **clientbound**: as `login.md`,
  section 0.1, defines them.
- **Pack stack**, **registry**, **data-pack registry**: as `registry.md`, section 0.1, defines
  them.
- **Relay Nine**, **dungeon**, **copper item**, **metal item**: as `wilds-region.md`, section 0.1,
  defines them.
- **Free position**, **normal play**: as `hearth-door.md`, section 0.1, defines them.
- **Stack**: as `item-stack.md`, section 0.1, defines it.
- **Player inventory**: as `inventory.md`, section 0.1, defines it.
- **Item key**: the key of an entry of the registry `minecraft:item`.
- **Trade registry**: the data-pack registry `minecraft:villager_trade`.
- **Offer row**: an entry of the trade registry. The `wants` value is its first cost. The
  `additional_wants` value, when present, is its second cost. The `gives` value is its result. A
  cost is an item key and a count. A result is an item key and a count.
- **Counter data**: the data-pack shape that states the entity type, the custom name, the counter
  site, the offer set, the counted good item key and the sealed satchel item key.
- **Counter**: the NPC entity of Relay Nine. The player knows it as Vetch.
- **Counter site**: the block position in Relay Nine where the counter stands.
- **Custom name**: the text that the counter data states for the counter.
- **Offer set**: the list of keys of the trade registry in the counter data.
- **Offer**: one offer row of the offer set, as the counter screen shows it.
- **Merchant screen**: the screen that the vanilla client shows for the menu type
  `minecraft:merchant`.
- **Counter screen**: the merchant screen that an interaction with the counter opens.
- **Interaction**: the action of a player on an entity with the right mouse button. The vanilla
  client sends the serverbound `interact` packet.
- **Copper turn-in**: the offer of the counter whose result item is the counted good.
- **Counted good**: the item that the copper turn-in gives. The home upgrade spends the counted
  good.
- **Unique offer**: the offer of the counter whose result item is the sealed satchel item.
- **Sealed satchel item**: the item that the counter data names for the Sealed Satchel. The player
  knows it as the Sealed Satchel.
- **Open of a sealed satchel**: the action of a player with the sealed satchel item and the right
  mouse button. The vanilla client sends the serverbound `use_item` packet.
- **Bright wire**: a metal item of Relay Nine. The player knows a metal item as bright wire.
- **Trade**: the removal of the costs of an offer from the player inventory and the delivery of the
  result.

### 0.2 Provenance

The labels are those of `registry.md`, section 0.3. Each rule states its kind and its confidence.
Every rule of this document has the label `design`, because the chapter makes a choice of its own
content and its own rules. Each rule states its observer. The observer is the player, the vanilla
client or the data pack.

### 0.3 ID prefix

`TRD`.

### 0.4 Scope

In scope: the counter, the counter data, the offer set, the copper turn-in, the unique offer, the
trade of an offer, the counter screen and the refusal to open a sealed satchel in Relay Nine.

Out of scope: the home upgrade, its price and its use of the counted good, the application data
store, an open of a sealed satchel outside Relay Nine, the Affliction and the byte layout of the
protocol packets.

## 1. The counter

### TRD-001: The data pack states the counter

- **Observer:** the data pack.
- **Behavior:** the pack stack states the counter data. The counter data states the entity type,
  the custom name, the counter site, the offer set, the counted good item key and the sealed
  satchel item key. The entity type is a key of the registry `minecraft:entity_type`. The counter
  site is a free position in Relay Nine. Each key of the offer set is an entry of the trade
  registry. The counted good item key and the sealed satchel item key are keys of the registry
  `minecraft:item`. The offer set holds exactly one copper turn-in and exactly one unique offer.
- **Edge cases:** the load fails with an error when a part of the counter data is absent or names
  a key that the pack stack does not hold. The error names the part. The load fails with an error
  when the offer set names the same key twice, holds no copper turn-in, holds no unique offer, or
  holds more than one of either. The load fails with an error when a cost of the copper turn-in
  holds no copper item, or when the costs of the unique offer do not include a copper item and a
  metal item. The error names the offer set.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the counter, his place and his
offers are content of the data pack. A fixed coordinate or a fixed offer list binds the chapter to
one dungeon, and the pack can change it.

### TRD-002: A player finds the counter in Relay Nine

- **Observer:** the player.
- **Behavior:** the dungeon holds one counter. The counter stands at the counter site and has the
  custom name. A player who enters the dungeon can see the counter. The counter stays at the
  counter site. The counter does not follow a player. The counter does not die.
- **Edge cases:** a player cannot damage the counter. A player cannot push the counter from the
  counter site.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: Vetch keeps a counter in Relay
Nine. A counter that moves, follows a player or dies stops the trade.

### TRD-003: An interaction opens the counter screen

- **Observer:** the player.
- **Behavior:** an interaction of a player with the counter opens the counter screen for that
  player. A player who is in another dimension cannot interact with the counter.
- **Edge cases:** an interaction with an entity that is not the counter does not open the counter
  screen. An interaction with the counter while the counter screen is open does not open a second
  screen.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the player meets Vetch through the
trade screen, and an interaction is the way to the offers of the counter.

## 2. The offers

### TRD-004: Each offer is one row of the trade registry

- **Observer:** the data pack.
- **Behavior:** the offer set of the counter is a list of keys of the trade registry. Each offer
  on the counter screen is one row of the offer set. The data pack states the offer rows and the
  offer set. No rule of this document states a list of offers. A change of a row changes the offer
  after a reload.
- **Edge cases:** a row that the offer set does not name does not appear on the counter screen. A
  key that the trade registry does not hold fails the load (TRD-001).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the trades are content of the
data pack. A fixed offer list binds the chapter to one economy, and the pack can change it.

### TRD-005: The copper turn-in

- **Observer:** the player.
- **Behavior:** the copper turn-in is the offer of the counter whose result item is the counted
  good. A cost of the copper turn-in holds at least one copper item. A player who trades the
  copper turn-in pays the costs of its row and receives the counted good. The data pack states the
  key of the counted good and the counts of the costs and the result.
- **Edge cases:** the offer set holds one copper turn-in (TRD-001). A player who does not hold a
  cost cannot trade the copper turn-in (TRD-007). The counted good is the item that the home
  upgrade spends.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: copper is the common salvage of
the chapter. The turn-in gives the player one good to carry home, and the data pack states its
value.

### TRD-006: The unique offer

- **Observer:** the player.
- **Behavior:** the unique offer is the offer of the counter whose result item is the sealed
  satchel item. A cost of the unique offer holds at least one copper item. Another cost of the
  unique offer holds at least one metal item. A player who trades the unique offer pays the costs
  of its row and receives the sealed satchel item. The data pack states the key of the sealed
  satchel item and the counts of the costs and the result.
- **Edge cases:** the offer set holds one unique offer (TRD-001). No other offer of the counter
  has the sealed satchel item as result. A player who holds no metal item cannot trade the unique
  offer (TRD-007).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the Sealed Satchel is the one
special offer of the counter. The chapter prices it in copper and in the rare metal of Relay Nine,
and the data pack states both.

### TRD-007: A trade

- **Observer:** the player.
- **Behavior:** a player who selects an offer on the counter screen and holds the costs of its row
  trades the offer. The trade removes the costs from the player inventory and gives the result. A
  trade either removes every cost and gives the result, or changes no stack. A trade
  that the player cannot pay does not occur. A trade that cannot give the result does not occur.
- **Edge cases:** a player who selects an offer and holds no cost sees no result and loses no
  item. A player who selects an offer and holds a cost in a stack that is too small sees no result
  and loses no item.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a trade is one exchange. A partial
exchange takes an item from the player and gives nothing, and the player cannot trust the counter.

## 3. The sealed satchel

### TRD-008: A sealed satchel does not open in Relay Nine

- **Observer:** the player.
- **Behavior:** an open of a sealed satchel by a player in Relay Nine gives no item, removes no
  item and opens no screen. The sealed satchel item stays in the player inventory. No offer
  of the counter opens a sealed satchel. A player can carry the sealed satchel item out of Relay
  Nine.
- **Edge cases:** the rule applies in the dungeon and in every other place of Relay Nine. An open
  of a sealed satchel in the tavern or in a home is out of scope of this document. A later
  specification states it.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: Vetch refuses to open a satchel in
Relay Nine. The player carries it home, and the home is the place of the open.

## 4. The screen and the identity of an offer

### TRD-009: The vanilla client shows the counter screen

- **Observer:** the vanilla client.
- **Behavior:** an interaction with the counter sends the clientbound `open_screen` packet with the
  menu type `minecraft:merchant` and the custom name as title. The client then receives the
  clientbound `merchant_offers` packet with the same container id. That packet holds one offer for
  each row of the offer set, in the order of the offer set. Each offer holds the costs and the
  result of its row. The packet states trade level 1, experience 0, no progress and no restock.
  The client shows the merchant screen with these offers. The client shows no offer as out of
  stock. The client shows no error.
- **Edge cases:** the client accepts the counter screen after the player closes it and interacts
  again. The client shows the costs and the result of each offer as the data pack states them.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the merchant screen is the trade
screen that the protocol and the vanilla client already carry. The chapter does not add a packet
or a client mod.

### TRD-010: A counter shows only the offers of its offer set

- **Observer:** the player.
- **Behavior:** the counter screen shows exactly the offers of the offer set of the counter. The
  counter screen shows no offer that the data pack does not give to the counter. The counter
  screen shows no offer of another counter.
- **Edge cases:** when the data pack gives the same offer row to two counters, each counter shows
  it. When the data pack gives an offer row to no counter, no counter shows it.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the identity of a counter is its
offer set. A screen that shows an offer of another counter confuses the player and breaks the
count of the offers.

## Unresolved

None
