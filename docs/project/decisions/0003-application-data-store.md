# 0003 - The application data store

- Status: accepted
- Date: 2026-11-30

## Context

The survival chapter keeps per-player progress that is not world geometry: the level of a home and
the copper balance of a player. The world save already owns the chest and the wardrobe of a home,
because their stacks are block entity data of the home dimension and are written with the column by
the Anvil save (`docs/spec/persistence.md`, SAVE-CHUNK-001; `docs/spec/home-upgrade.md`, HUP-010).
The level and the balance have no owner yet, and the goal forbids the first write before this record
exists.

The engine writes per-player components into the player file `players/data/<uuid>.dat`
(`docs/spec/persistence.md`, SAVE-PLAYER-001). `PersistedAppExt::register_persisted` registers a
component under a static key and a `PersistScope`. `PersistScope::Persisted` puts the component in
the player file. `PersistScope::TravelOnly` keeps it only for the trip between dimensions and drops
it when the player leaves. The `PersistedRegistry` that a start builds is the known key set of the
player file: each root key must be claimed by a codec, and a key that no codec claims fails the
load.

`docs/rfd/0009-survival-chapter.md` leaves the store to this record. `docs/project/architecture.md`
states the constraint: the world save is the Anvil save, application data gets a store in an ADR,
and application data never goes into chunk NBT as a side channel.

## Decision

- The store is the existing per-player player file. The chapter registers its components with
  `PersistedAppExt::register_persisted` and `PersistScope::Persisted`. It adds no file, no crate,
  no dependency and no second write path.
- The chapter reserves the static key prefix `mcrs:survival_` in the player file. Every application
  key of the chapter starts with it, and no other consumer registers a key with it.
- The home level is the component under the static key `mcrs:survival_home_level`. Its value is a
  compound with the int `version` and the int `level`. Version 1 holds a `level` from 0. The store
  sets no upper bound: the maximum level comes from the upgrade data, and a level above it after a
  data change stays readable (HUP-003).
- The copper balance is the component under the static key `mcrs:survival_copper`. Its value is a
  compound with the int `version` and the long `balance`. Version 1 holds a `balance` from 0.
- Both components use `PersistScope::Persisted`. `TravelOnly` is wrong for them: a dimension
  change, a leave and a restart must keep the value.
- A player without the key joins with the initial value, level 0 or balance 0. The component is
  inserted at join, so the next save writes the key.
- A key that is present must decode. An unknown `version`, a missing field, a wrong type or a
  negative value is `PersistedError::Decode`. The load of the player fails, the error names the
  player and the failing codec, and the player becomes `UnreadablePlayerDat`. The server never
  writes that file again, so the file is not reset to defaults (`docs/spec/persistence.md`,
  SAVE-FILE-002 and SAVE-PLAYER-001). A root key that no codec claims is
  `PersistedError::UnclaimedFileKey` and fails the load the same way.
- A key rename is not silent. The old key becomes unclaimed and fails the load. A changed meaning of
  either key takes a new `version` and an explicit conversion in a later decision, never a guess at
  load.
- The chest and the wardrobe stay in the home dimension. Their stacks are block entity data and are
  saved with the column (HUP-010). They are not copied into the player file, and no chapter key
  mirrors them.
- Every later persistence issue of the chapter cites this record and adds only keys under the
  reserved prefix.

### Migration

No world has these keys. The two keys are new, and no existing world has them. A world that starts
after this record gives every player level 0 and balance 0, and the first save writes both keys. No
conversion runs. The `version` field is the place for a later change: a version other than 1 fails
the load until a decision states the conversion.

## Consequences

- The player file stays the only per-player write path. The autosave snapshot, the IO task pool, the
  shutdown flush and the unreadable-file rule apply unchanged.
- A home level and a copper balance follow the player UUID, in every dimension and across a
  restart.
- A bad value costs the whole player file, not only the chapter fields. That is the existing
  player-file rule and the reason to keep each decode narrow and tested.
- The prefix is a review convention, not a registry guard. The registry refuses a codec that shares
  some keys but not all, and `register_persisted` logs that refusal and applies nothing. A codec over
  exactly the same keys replaces the earlier one, so a same-key collision hands the key to the later
  codec and registers without an error. The claim alone never fails a load: a root key that no codec
  claims is `PersistedError::UnclaimedFileKey`, and a claimed key fails only if its value does not
  decode (`PersistedError::Decode`).
- The player file grows by two root keys. A file without them is still a valid player file.
- A player file written by a later version with a newer `version` field does not open here. It is
  marked unreadable, not reset.

## Alternatives

- A JSON sidecar per player, such as `players/data/<uuid>.json` or a chapter file. Rejected: it adds
  a second write path, a second atomic replace, a second failure path and a second consistency rule
  before the first chapter byte exists. The player file already opens, snapshots, queues and flushes
  per player.
- SQLite. Rejected: it adds a dependency, a schema and migration surface, a connection lifecycle and
  a transaction boundary next to the player file. That is a second store and a second failure mode
  for two integers, and the chapter has no query that needs it.
- A saved-data file below `data/mcrs/`. Rejected: a saved-data file is per world, not per player. A
  per-player map would need its own index, its own consistency rule and its own write path, which is
  the sidecar again under another name.
- The home level or the copper balance in chunk NBT or a block entity. Rejected:
  `docs/project/architecture.md` names it a side channel, and it ties progress to a dimension and a
  loaded chunk. The chest and the wardrobe are different: a container stores its stacks with its
  block entity by definition, and HUP-010 keeps that ownership.
- `PersistScope::TravelOnly`. Rejected: it survives a dimension change but not a leave or a restart,
  which is the row that the chapter promises.
