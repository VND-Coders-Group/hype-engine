# The Hark: the first Affliction creature

This document states the Hark, the first creature of the Affliction. A player leaves the tavern,
enters the wilds and meets a tall blind creature that hunts by ear. The Hark walks toward the
loudest recent noise. It does not hear a player who crouches and walks. A louder noise at a
distance pulls it away, and a player can use that rule. The document states the data of the Hark,
its ear, its body, its spawn and the view of the vanilla client.

The Hark is one creature on an entity type that the data pack names. This document does not state
the internals of the mob brain. `mob-brain.md` owns the shared brain rules, and `pathfinding.md`
states the path of a mob. `mob-combat-goals.md` states the melee attack of a mob.
`entity-damage.md` states the death of an entity. `wilds-region.md` owns the wilds and the
dungeon. `persistence.md` owns the save. This document reuses the terms of these documents. It
does not state a protocol packet, the dungeon, Vetch, the home or the tavern.

The season gives the name that the player sees. The player knows the creature as the Hark.

## 0. Conventions

### 0.1 Terms

- **Server**, **client**, **vanilla client**: as `login.md`, section 0.1, defines them.
- **Tick**, **living entity**, **crouch state**: as `entity-physics.md`, section 0.1, defines
  them.
- **Dimension**: an entry of the registry `minecraft:dimension`.
- **Pack stack**, **registry**, **static registry**, **data pack**: as `registry.md`, section 0.1,
  defines them.
- **Wilds**, **wilds dimension**, **surface position**, **save**: as `wilds-region.md`, section
  0.1, defines them.
- **Feet point**, **feet distance**: as `mob-goals.md`, section 0.1, defines them.
- **Attribute set**: as `attributes.md`, section 0.1, defines it.
- **Collision shape**: as `movement-checks.md`, section 0.1, defines it.
- **Biome of a block**: as `section-biomes.md`, BIO-SEC-008, defines it.
- **Custom name**, **visible flag**: as `client-entities.md`, CENTS-DATA-002, indices 2 and 3,
  define them.
- **Tracks**: a vanilla client tracks a Hark when the server pairs the client and the Hark
  (`entity-tracking.md`, TRK-RNG-002).
- **Crouches**: a player crouches when the crouch state of the player is true.
- **Game event**: an event with a key of the static registry `minecraft:game_event` and a block
  position.
- **Affliction**: the creatures of the chapter that hunt the player.
- **Bestiary**: the typed data-pack shape that states the bestiary entry of the Hark.
- **Bestiary entry**: the typed data-pack entry that states the Hark. It states the entity type,
  the creature name, the hearing range, the noise sources and the spawn data.
- **Entity type**: a key of the registry `minecraft:entity_type`.
- **Creature name**: the text that the bestiary entry states for the Hark.
- **Hearing range**: the distance in blocks that the bestiary entry states. It is from 1 block to
  32 blocks.
- **Noise source**: a row of the bestiary entry. It states a game event key and a loudness.
- **Loudness**: the integer that a noise source states. It is at least 1.
- **Noise**: a game event with the key of a noise source.
- **Noise position**: the block position of a noise.
- **Noise distance**: the distance from the centre of a noise position to the feet point of the
  Hark.
- **Hark**: a living entity in the wilds dimension with the entity type of the bestiary entry.
  The player knows it as the Hark.
- **Heard noise**: a noise that a Hark hears (AFH-007).
- **Noise candidate**: a heard noise that a Hark keeps (AFH-008).
- **Noise target**: the noise candidate with the greatest loudness (AFH-008).
- **Reaches a noise**: the noise distance from a Hark to the noise position is at most 2 blocks.
- **Spawn data**: the part of the bestiary entry that states one spawn site and the living cap.
- **Spawn site**: the biome key that the spawn data states.
- **Living cap**: the number that the spawn data states. It is at least 1.
- **Living count**: the number of Harks.
- **Spawn position**: a surface position of the wilds that meets AFH-010.
- **Spawn distance**: the distance from the centre of a block position to the feet point of a
  player.

### 0.2 Provenance

The labels are those of `registry.md`, section 0.3. Each rule states its kind and its confidence.
Every rule of this document has the label `design`, because the Hark is original to the chapter
and the reference has no such creature. Each rule states its observer. The observer is the player,
the vanilla client or the data pack.

### 0.3 ID prefix

`AFH`.

### 0.4 Scope

In scope: the bestiary entry of the Hark, its spawn data, the noise sources, the hearing, the
crouch rule, the distant noise, the body of the Hark, the spawn site, the spawn position, the
living cap and the view of the vanilla client.

Out of scope: the internals of the mob brain, the wilds, the dungeon and its loot, Vetch and his
trade, the home and the tavern, the save, a second Affliction creature, a protocol packet and a
client asset. The death of a Hark and the drops of its entity type are out of scope except the
inheritance of AFH-002.

## 1. The creature and its data

### AFH-001: The data pack states the bestiary entry of the Hark

- **Observer:** the data pack.
- **Behavior:** the pack stack states the bestiary. The bestiary holds one entry, the bestiary
  entry of the Hark. The entry states the entity type, the creature name, the hearing range, the
  noise sources and the spawn data. The entity type is a living entity type of the registry
  `minecraft:entity_type`. The creature name is not empty. The hearing range is from 1 block to 32
  blocks. The entry states at least two noise sources. One noise source names the game event
  `minecraft:step`. The loudness of that source is less than the loudness of at least one other
  noise source. Each noise source names an entry of the registry `minecraft:game_event`. Two noise
  sources do not name the same game event. Each loudness is at least 1. The spawn data states one
  spawn site and the living cap. The spawn site is an entry of the registry
  `minecraft:worldgen/biome`. The living cap is at least 1.
- **Edge cases:** the load fails with an error for each of these conditions, and the error names
  the part:
  - the bestiary is absent;
  - the bestiary does not hold one entry;
  - the entity type is not a living entity type;
  - the creature name is empty;
  - the hearing range is less than 1 block or more than 32 blocks;
  - the entry states fewer than two noise sources;
  - no noise source names `minecraft:step`;
  - the loudness of the step source is not less than the loudness of another source;
  - a noise source names no entry of the registry `minecraft:game_event`;
  - two noise sources name the same game event;
  - a loudness is less than 1;
  - the spawn site is not an entry of the registry `minecraft:worldgen/biome`;
  - the living cap is less than 1.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the creature, the name that the
player sees and the ear of the Hark are content of the data pack. A fixed entity type, name or
range binds the chapter to one creature, and the pack can change it.

### AFH-002: A Hark is a body of its entity type

- **Observer:** the player.
- **Behavior:** a Hark keeps the collision shape, the attribute set, the melee attack and the
  drops of its entity type. The game rule `minecraft:mob_drops` applies to its drops. A Hark uses
  no other behaviour of its entity type. A Hark does not travel to another dimension. A Hark acts
  by the rules of this document.
- **Edge cases:** a Hark of an entity type with no melee attack does not attack. A Hark of an
  entity type with no drop drops nothing. A Hark never becomes a baby and never grows.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the Hark keeps the body of the
entity type that the pack names, and it adds a behaviour of its own. A Hark that keeps the
behaviour of its type is a body of that type with a new name.

### AFH-003: The server sets the creature name and the visible flag

- **Observer:** the player.
- **Behavior:** when the server makes a Hark, it sets the custom name of the Hark to the creature
  name of the bestiary entry. It sets the visible flag of the Hark to true. A player sees the
  custom name above the Hark (AFH-004).
- **Edge cases:** a Hark keeps the custom name that its entry stated at its spawn. A change of the
  entry after a reload changes the name of a Hark that spawns after the reload. It does not change
  the name of a Hark that exists.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the player must see the name of
the creature, and the name is content of the pack. The client shows a name tag only with the
visible flag or on the crosshair target (`client-entity-render.md`, CEREN-NAME-001).

### AFH-004: The vanilla client shows the name tag within 64 blocks

- **Observer:** the vanilla client.
- **Behavior:** a vanilla client shows the name tag of a Hark when it tracks the Hark and the
  squared distance from the camera to the Hark is less than `64²`, as `client-entity-render.md`,
  CEREN-NAME-001, states. The name tag shows the custom name. The client shows no other name tag
  for the Hark.
- **Edge cases:** a Hark at a squared distance of `64²` or more has no name tag. A Hark that the
  client does not track has no name tag.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the chapter adds no client asset,
and the vanilla client already shows the name of an entity as a text.

## 2. The ear of the Hark

### AFH-005: A noise

- **Observer:** the player.
- **Behavior:** a noise is a game event with the key of a noise source of the bestiary entry. The
  noise position is the block position of the game event. The Hark hears a noise at the noise
  position.
- **Edge cases:** a game event with another key is not a noise. A noise in another dimension is
  not heard (AFH-007).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the noise sources of the pack
state the actions that the Hark hears. A rule that states a game event other than the required
step source duplicates the pack.

### AFH-006: A player who crouches is not heard

- **Observer:** the player.
- **Behavior:** the game event `minecraft:step` of a player who crouches is not a noise. The Hark
  does not hear that step. The game event `minecraft:step` of a player who does not crouch is a
  noise. Another game event of a player who crouches is a noise when its key is a noise source of
  the bestiary entry.
- **Edge cases:** the rule applies at each distance inside the hearing range. A player who
  crouches and walks makes no noise of a step. A player who stands still makes no noise of a step.
  A player who crouches and breaks a block makes a noise when the entry states a source for the
  game event of the break.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a player who crouches is quiet,
and a player who works is loud. The rule gives the player one way to move near the Hark and one
way to make a noise that the Hark hears.

### AFH-007: The Hark hears a noise within the hearing range

- **Observer:** the player.
- **Behavior:** a Hark hears a noise when the noise distance from the Hark to the noise position is
  at most the hearing range of the bestiary entry. A block does not stop a noise. A Hark hears a
  noise only in its dimension.
- **Edge cases:** a noise distance equal to the hearing range is heard. A noise distance greater
  than the hearing range is not heard. A wall between the Hark and the noise does not stop the
  noise. A noise in another dimension is not heard.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the Hark hunts by ear and not by
sight. A wall hides a player from an eye and does not hide the player from an ear. The hearing
range is content of the pack.

### AFH-008: The Hark walks toward the loudest recent noise

- **Observer:** the player.
- **Behavior:** a Hark keeps a heard noise as a noise candidate for 600 ticks after it hears the
  noise. A Hark that reaches a noise candidate drops that candidate. The noise target of a Hark is
  the noise candidate with the greatest loudness. When two candidates have the same loudness, the
  noise target is the one that the Hark heard most recently. When two candidates have the same
  loudness and the same time, the noise target is the one with the smaller noise distance. A Hark
  with a noise target follows a path to the noise position (`pathfinding.md`). A Hark without a
  noise target stands still.
- **Edge cases:** a Hark that a wall or a fall stops stands at the nearest position that it can
  reach. A Hark that arrives at the position of its noise target stops. A Hark that drops its
  noise target walks toward the next noise target.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the Hark hunts the loudest noise
and not the nearest player. The rule gives the player a way to learn the ear of the Hark.

### AFH-009: A louder noise at a distance pulls the Hark away

- **Observer:** the player.
- **Behavior:** a noise of greater loudness than the noise target replaces the noise target, also
  when the noise position is farther from the Hark than the position of the current target. The
  Hark then walks toward the new noise target (AFH-008). A player who makes no noise can stand
  near a Hark and see the Hark leave for a louder noise at a distance. The bestiary entry states a
  step source and a louder source (AFH-001). Thus a player who crouches and walks near a Hark
  stays unheard, while a louder noise at a distance pulls the Hark away.
- **Edge cases:** a noise of equal loudness replaces the target only when the Hark hears it more
  recently (AFH-008). A noise outside the hearing range does not replace the target. A noise of
  greater loudness from a second player pulls the Hark to that player.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the chapter needs one weakness of
the Hark that a player can learn and act on. A loud noise at a distance is that weakness.

## 3. Spawn and the client

### AFH-010: The spawn check makes a Hark while the living count is below the cap

- **Observer:** the player.
- **Behavior:** the spawn data states one spawn site and the living cap. In each tick, the server
  does one fixed spawn check. When the living count is less than the living cap, the check makes
  one Hark at a spawn position when such a position exists. A spawn position is a surface
  position of the wilds with these properties:
  - the biome of the block is the spawn site;
  - the spawn distance from the position to each player in the wilds is at least 16 blocks;
  - the spawn distance from the position to a player in the wilds is at most 64 blocks.

  The Hark appears at the spawn position. The server makes no more than one Hark in one tick. A
  Hark appears only in the wilds.
- **Edge cases:** a spawn site that the wilds do not hold makes no Hark. A wilds with no player
  makes no Hark. A spawn site with no spawn position makes no Hark. A living count equal to the
  living cap makes no Hark. A Hark that follows a noise away from the spawn site stays in the
  wilds and stays in the living count. A dead Hark is not a Hark and does not count. When more
  than one position meets the conditions, the server selects one; the selection is unspecified.

Provenance: `design`. Kind: semantic, and unspecified for the selection of the spawn position.
Confidence: high. Reason: the wilds are large and a player must meet the Hark. The living count
from the dimension caps the Harks and keeps a Hark that follows a noise. A fixed position or a
count for one site leaves the Hark far from a player or lets the wilds accumulate Harks.

### AFH-011: The vanilla client shows the Hark

- **Observer:** the vanilla client.
- **Behavior:** the client shows a Hark as the entity type of its bestiary entry, with the model
  and the animation of that type. It shows the walk and the attack of the Hark. It shows the name
  tag (AFH-004). The client shows no error. A player who joins after the removal of a Hark does
  not see it.
- **Edge cases:** a player in the wilds sees each Hark that the client tracks. A Hark in a chunk
  that the client does not track is not shown. A player sees the same position of a Hark as the
  server states it.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the client is vanilla and the
chapter adds no client asset. The entity type of the pack gives the model, the animation and the
name tag.

### AFH-012: No rule states a value of the Hark

- **Observer:** the data pack.
- **Behavior:** no rule of this document states the value of the entity type, the creature name,
  the hearing range, a loudness, a game event key other than `minecraft:step`, the spawn site or
  the living cap. The data pack states them. A rule of this document names a role of the data, and
  it states no value of that role. A change of the data changes each Hark that spawns after a
  reload, and the hearing range and the noise sources of every Hark.
- **Edge cases:** a pack that changes the creature name changes the name of each Hark that spawns
  after the reload. A pack that changes a loudness changes the noise that a Hark follows. A pack
  that changes the spawn data changes the spawn site and the living cap.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the chapter is data-driven. A
value in a rule duplicates the pack, and a change of the pack then disagrees with the text.

## Unresolved

None
