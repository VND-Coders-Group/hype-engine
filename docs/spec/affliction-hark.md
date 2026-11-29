# The Hark: the first Affliction creature

This document states the Hark, the first hostile creature of the Affliction. A player leaves the
tavern, enters the wilds and meets a tall blind creature that hunts by ear. The Hark walks toward
the loudest recent noise. It does not hear a player who crouches and walks. A louder noise at a
distance pulls it away, and a player can use that rule. The document states the data of the Hark,
its ear, its movement, its attack, its death, its spawn and the view of the vanilla client.

The Hark is one creature on an entity type that the data pack names. It is not a body of that type
with a new name. This document does not state the internals of the mob brain. `mob-brain.md` owns
the shared brain rules, and `pathfinding.md` states the path of a mob. `mob-combat-goals.md` states
the melee attack of a mob. `wilds-region.md` owns the wilds, the dungeon and Relay Nine. `loot.md`
states a loot table. `persistence.md` owns the save. This document reuses the terms of these
documents. It does not state a protocol packet, the dungeon, Vetch, the home or the tavern.

The season gives the name that the player sees. The player knows the creature as the Hark.

## 0. Conventions

### 0.1 Terms

- **Server**, **client**, **vanilla client**: as `login.md`, section 0.1, defines them.
- **Tick**, **living entity**, **dimensions**, **crouch state**: as `entity-physics.md`, section
  0.1, defines them.
- **Pack stack**, **registry**, **static registry**, **data pack**: as `registry.md`, section 0.1,
  defines them.
- **Loot table**, **drop list**: as `loot.md`, section 0.1, defines them.
- **Stack**: as `item-stack.md`, section 0.1, defines it.
- **Item entity**: as `item-entity.md`, section 0.1, defines it.
- **Wilds**, **dungeon**, **surface position**, **save**: as `wilds-region.md`, section 0.1,
  defines them.
- **Tavern**, **home**, **container block**: as `hearth-door.md`, section 0.1, defines them.
- **Feet point**, **feet distance**, **line of sight**: as `mob-goals.md`, section 0.1, defines
  them.
- **Attribute set**: as `attributes.md`, section 0.1, defines it.
- **Reach**: the reach of a melee attack, as `mob-combat-goals.md`, CGOAL-MELEE-006, defines it.
- **Crouches**: a player crouches when the crouch state of the player is true.
- **Game event**: an event with a key of the static registry `minecraft:game_event` and a position.
- **Affliction**: the hostile creatures of the chapter.
- **Bestiary**: the typed data-pack shape that states the creatures of the Affliction.
- **Bestiary entry**: one entry of the bestiary. It states an entity type, a custom name, a hearing
  range, noise sources and a loot table.
- **Creature key**: the key of a bestiary entry.
- **Entity type**: a key of the registry `minecraft:entity_type`.
- **Custom name**: the text that a bestiary entry states for its creature.
- **Hark**: the creature of the bestiary entry that the spawn data names. The player knows it as
  the Hark.
- **Noise source**: a row of a bestiary entry. It states a game event key and a loudness.
- **Loudness**: the integer that a noise source states. It is at least 1.
- **Noise**: a game event of a noise source of the bestiary entry of a Hark.
- **Noise position**: the block position of the game event of a noise.
- **Hearing range**: the distance in blocks that the bestiary entry of a Hark states.
- **Heard noise**: a noise that a Hark hears (AFH-007).
- **Noise candidate**: a heard noise that a Hark keeps (AFH-008).
- **Noise target**: the noise candidate with the greatest loudness (AFH-008).
- **Reaches a noise**: the feet distance from a Hark to the centre of the noise position is at most
  2 blocks.
- **Spawn data**: the typed data-pack shape that states the creature key of the Hark and the spawn
  sites.
- **Spawn site**: a row of the spawn data. It states a site region, a site count and a spawn delay.
- **Site region**: the place of a spawn site. It is a biome key, or the dungeon of the wilds with a
  radius of at least 1 block. The region of the dungeon is the surface positions within the radius
  of a dungeon structure start.
- **Site count**: the number of Harks that a spawn site holds.
- **Spawn delay**: the number of ticks that a spawn site waits between two spawns.
- **Hark of a site**: a Hark in the site region of a spawn site.
- **Spawn distance**: the distance from the centre of a block position to the feet point of a
  player.

### 0.2 Provenance

The labels are those of `registry.md`, section 0.3. Each rule states its kind and its confidence.
Every rule of this document has the label `design`, because the Hark is original to the chapter and
the reference has no such creature. Each rule states its observer. The observer is the player, the
vanilla client or the data pack.

### 0.3 ID prefix

`AFH`.

### 0.4 Scope

In scope: the bestiary entry of the Hark, the spawn data, the noise sources, the hearing, the crouch
rule, the distant noise, the movement of the Hark, its attack, its death, its spawn, the loot of its
death and the view of the vanilla client.

Out of scope: the internals of the mob brain, the wilds, the dungeon and its loot, Vetch and his
trade, the home and the tavern, the save, a second Affliction creature, a protocol packet and a
client asset.

## 1. The creature and its data

### AFH-001: The data pack states the bestiary entry of the Hark

- **Observer:** the data pack.
- **Behavior:** the pack stack states the bestiary. The spawn data names one creature key of the
  bestiary. That key identifies the bestiary entry of the Hark. The entry states the entity type,
  the custom name, the hearing range, the noise sources and the loot table. The entity type is a
  living entity type of the registry `minecraft:entity_type`. The custom name is not empty. The
  hearing range is from 1 block to 32 blocks. The noise sources hold the game events
  `minecraft:step`, `minecraft:block_destroy`, `minecraft:container_open` and
  `minecraft:container_close`, with one source for each. A noise source can name another entry of
  the registry `minecraft:game_event`. Each noise source states a loudness of at least 1. The
  loudness of `minecraft:step` is less than the loudness of each of the other three game events.
  The loot table is an entry of the registry `minecraft:loot_table`.
- **Edge cases:** the load fails with an error for each of these conditions, and the error names the
  part:
  - the bestiary is absent;
  - the bestiary holds no entry for the creature key that the spawn data names;
  - the entity type is not a living entity type;
  - the custom name is empty;
  - the hearing range is less than 1 block or more than 32 blocks;
  - a noise source names no entry of the registry `minecraft:game_event`;
  - the noise sources hold no source for one of the four game events;
  - a game event has more than one noise source;
  - a loudness is less than 1;
  - the loudness of `minecraft:step` is not less than the loudness of each of the other three game
    events;
  - the loot table is absent from the pack stack.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the creature, the name that the
player sees and the ear of the Hark are content of the data pack. A fixed entity type, name or range
binds the chapter to one creature, and the pack can change it.

### AFH-002: The data pack states the spawn sites

- **Observer:** the data pack.
- **Behavior:** the pack stack states the spawn data. The spawn data states one creature key and one
  or more spawn sites. One site region is a biome key. One site region is the dungeon of the wilds
  with a radius of at least 1 block. A biome key is an entry of the registry
  `minecraft:worldgen/biome`. Each spawn site states a site count of at least 1 and a spawn delay of
  at least 1 tick. A site region of a biome that the wilds do not hold makes no Hark.
- **Edge cases:** the load fails with an error for each of these conditions, and the error names the
  part:
  - the spawn data is absent;
  - the spawn data names no creature key, or more than one;
  - the spawn data holds no site region of a biome;
  - the spawn data holds no site region of the dungeon of the wilds;
  - a biome key is not an entry of the registry `minecraft:worldgen/biome`;
  - a radius is less than 1 block;
  - a site count is less than 1;
  - a spawn delay is less than 1 tick.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the places where the Hark appears
are content of the data pack. A fixed position binds the chapter to one wilds, and the pack can
change it.

### AFH-003: The vanilla client shows the custom name

- **Observer:** the vanilla client.
- **Behavior:** the client shows the custom name of the bestiary entry above a Hark. It shows the
  name at each distance at which it tracks the Hark. The name is the text of the custom name. The
  client shows no other name for the Hark.
- **Edge cases:** a Hark keeps the custom name that its entry stated at its spawn. A change of the
  entry after a reload changes the name of a Hark that spawns after the reload. It does not change
  the name of a Hark that exists.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the player must see the name of the
creature, and the name is content of the pack. The client already shows the name of an entity as a
text, and the chapter adds no client asset.

### AFH-004: A Hark is a body of its entity type

- **Observer:** the player.
- **Behavior:** a Hark has the dimensions and the attribute set of its entity type. Its melee hit
  uses the attribute `minecraft:attack_damage`. It walks at the value of `minecraft:movement_speed`.
  A Hark is an adult. It uses no other behaviour of its entity type. A Hark does not teleport. It
  does not pick up an item. It does not break a block. It does not call another entity. It does not
  burn in daylight. It does not travel to another dimension. A Hark does not despawn because of the
  distance to a player. A Hark acts only by the rules of this document.
- **Edge cases:** a Hark of an entity type that burns in daylight does not burn. A Hark of an entity
  type that breaks a door does not break a door. A Hark never becomes a baby and never grows.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the Hark keeps the body of the
entity type that the pack names, and it adds a behaviour of its own. A Hark that keeps the behaviour
of its type is a body of that type with a new name.

## 2. The ear of the Hark

### AFH-005: A noise

- **Observer:** the player.
- **Behavior:** a Hark hears a noise of its bestiary entry at the noise position. A noise is a game
  event of a noise source. The bestiary entry holds these four noise sources, with one source for
  each:
  - the game event `minecraft:step`, at the block position of the feet point of the entity that
    steps;
  - the game event `minecraft:block_destroy`, at the block position of the block that breaks;
  - the game event `minecraft:container_open`, at the block position of the container block that
    opens;
  - the game event `minecraft:container_close`, at the block position of the container block that
    closes.

  A noise source of another key is heard at the position of its game event.
- **Edge cases:** a step of a player who crouches is not a noise (AFH-006). A noise in another
  dimension is not heard (AFH-007).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the four actions are the noises of
the season. The data pack states which loudness each action has, and the rules do not hardcode a
value.

### AFH-006: A player who crouches is not heard

- **Observer:** the player.
- **Behavior:** a step of a player who crouches is not a noise. The Hark does not hear that step. A
  break of a block, an open of a container block and a close of a container block by a player who
  crouches are noises. The Hark hears them.
- **Edge cases:** the rule applies at each distance inside the hearing range. A player who crouches
  and walks near a Hark makes no noise of a step. A player who stands still makes no noise of a
  step. A player who crouches and jumps makes no noise of a step.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a player who crouches is quiet, and
a player who works is loud. The rule gives the player one way to move near the Hark and one way to
make a noise that the Hark hears.

### AFH-007: The Hark hears a noise within the hearing range

- **Observer:** the player.
- **Behavior:** a Hark hears a noise when the feet distance from the Hark to the centre of the noise
  position is at most the hearing range of its bestiary entry. A block does not stop a noise. A Hark
  hears a noise only in its dimension.
- **Edge cases:** a noise at a distance equal to the hearing range is heard. A noise at a greater
  distance is not heard. A wall between the Hark and the noise does not stop the noise. A noise in
  another dimension is not heard.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the Hark hunts by ear and not by
sight. A wall hides a player from an eye and does not hide the player from an ear. The hearing range
is content of the pack.

### AFH-008: The Hark walks toward the loudest heard noise

- **Observer:** the player.
- **Behavior:** a Hark keeps a heard noise as a noise candidate for 600 ticks after it hears the
  noise. A Hark that reaches a noise candidate drops that candidate. The noise target of a Hark is
  the noise candidate with the greatest loudness. When two candidates have the same loudness, the
  noise target is the one that the Hark heard most recently. When two candidates have the same
  loudness and the same time, the noise target is the nearer one. A Hark with a noise target follows
  a path to the noise position (`pathfinding.md`). A Hark without a noise target stands still. A
  Hark starts to walk toward its noise target within 20 ticks of the noise.
- **Edge cases:** a Hark that a wall or a fall stops stands at the nearest position that it can
  reach. A Hark that arrives at the position of its noise target stops. A Hark that drops its noise
  target walks toward the next noise target.

Provenance: `design`. Kind: semantic, and unspecified for the tick of the start of the walk.
Confidence: high. Reason: the Hark hunts the loudest noise and not the nearest player. The rule
gives the player a way to learn the ear of the Hark.

### AFH-009: A louder noise at a distance pulls the Hark away

- **Observer:** the player.
- **Behavior:** a noise of greater loudness replaces the noise target of a Hark, also when the noise
  is farther from the Hark than the current target. The Hark then walks toward the new noise target
  (AFH-008). A player who makes no noise can stand near a Hark and see the Hark leave for a louder
  noise at a distance. The loudness of a step is less than the loudness of a break, an open and a
  close (AFH-001). Thus a break, an open or a close at a distance pulls the Hark away from a player
  who crouches and walks near it.
- **Edge cases:** a noise of equal loudness replaces the target only when the Hark heard it more
  recently (AFH-008). A noise outside the hearing range does not replace the target. A noise of
  greater loudness from a second player pulls the Hark to that player.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the chapter needs one weakness of
the Hark that a player can learn and act on. A loud noise at a distance is that weakness.

## 3. Attack and death

### AFH-010: The Hark attacks what it reaches

- **Observer:** the player.
- **Behavior:** a living entity in the reach of a Hark, other than a Hark, is a target of the Hark.
  The Hark attacks the target with the smallest feet distance. The hit uses the attribute
  `minecraft:attack_damage` of the Hark (`mob-combat-goals.md`, CGOAL-MELEE-007). The hit needs no
  line of sight. The time between two hits of a Hark is at least 20 ticks.
- **Edge cases:** a player behind a Hark in its reach is a target. A player behind a wall in the
  reach is a target. A Hark that has no noise target attacks a target in its reach. An entity that
  leaves the reach is no longer a target.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the Hark is blind and it strikes
what its body meets. The player learns that the front of the Hark is not the only dangerous side.

### AFH-011: The death of a Hark gives the loot of its bestiary entry

- **Observer:** the player.
- **Behavior:** a Hark that dies when the game rule `mob_drops` is true gives the drop list of the
  loot table of its bestiary entry (`loot.md`, LOOT-OUT-001). The evaluation has the key set `entity`
  (LOOT-CTX-011). The Hark is `this_entity`. The feet point of the Hark is `origin`. The damage
  source of the death is `damage_source` (`entity-damage.md`, DMG-DTH-002). Each stack of the drop
  list that is not empty becomes one item entity, in the order of the list. The item entity appears
  at the feet point of the Hark. A stack with a count of 0 or less makes nothing. The death gives no
  experience. The loot table of the entity type does not apply.
- **Edge cases:** two Harks of the same bestiary entry give the same table. A Hark that dies with no
  player near gives the same drops. A change of the loot table changes the drops of the next Hark
  that dies.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the loot is the reward of the hunt,
and the pack states it. The loot table of the entity type can name an item that the chapter does not
use.

## 4. Spawn and the client

### AFH-012: The spawn sites make the Harks

- **Observer:** the player.
- **Behavior:** a spawn site holds each Hark of the site. A site that holds fewer Harks than its
  site count makes one Hark of the creature key of the spawn data. The site makes the Hark when the
  spawn delay of the site has passed and a surface position of the site region meets these
  conditions:
  - the spawn distance from the position to each player in the wilds is at least 16 blocks;
  - the spawn distance from the position to a player in the wilds is at most 64 blocks.

  The spawn delay of a site starts at the start of the server, at a reload and at each spawn of the
  site. A Hark that a site makes appears at that position. A Hark appears only in the wilds.
- **Edge cases:** a site region with no surface position that meets the conditions makes no Hark.
  The site makes the Hark at the first tick that has such a position. A site region of the dungeon
  makes no Hark when the wilds hold no dungeon structure start. A dead Hark is no longer a Hark of
  its site. A reload does not remove a Hark that is in a site region.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the wilds are large and a player
must meet the Hark. A fixed position or a spawn at the world start leaves the Hark far from every
player.

### AFH-013: The vanilla client shows the Hark

- **Observer:** the vanilla client.
- **Behavior:** the client shows a Hark as the entity type of its bestiary entry, with the model and
  the animation of that type. It shows the walk and the attack of the Hark. It shows the custom name
  (AFH-003). It receives no packet for the Hark that a vanilla entity does not use. It shows no
  error. A player who joins after a spawn sees the Hark. A player who joins after the death of a
  Hark does not see it.
- **Edge cases:** a player who enters the wilds sees each Hark of the wilds that the client tracks.
  A Hark in a chunk that no client tracks is not shown. A player sees the same position of a Hark as
  the server states it.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the client is vanilla and the
chapter adds no client asset. The entity type of the pack gives the model, the animation and the
name tag.

## 5. The data pack

### AFH-014: No rule states a value of the Hark

- **Observer:** the data pack.
- **Behavior:** no rule of this document states a custom name, an entity type, a loudness, a hearing
  range, a biome key, a site count, a spawn delay or a loot table. The data pack states them. A rule
  of this document names a role of the data, and it states no value of that role. A change of the
  data changes each Hark that spawns after a reload, and the noise that an existing Hark follows.
- **Edge cases:** a pack that changes the custom name changes the name of each Hark that spawns
  after the reload. A pack that changes a loudness changes the noise that the Hark follows. A pack
  that changes the spawn data changes the sites of the Hark.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the chapter is data-driven. A value
in a rule duplicates the pack, and a change of the pack then disagrees with the text.

## Unresolved

None
