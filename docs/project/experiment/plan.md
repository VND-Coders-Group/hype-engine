# Live plan

The autopilot writes this file during each planning shift. It is the current plan, not a
history. The history is in the dashboard issue, the pull requests and the releases.

## Focus

The first code change is shipping: #12 (the survival crate, the group and the composition) is
in `exp-ship`. #18 (ADR 0003, the application data store) is active. #15 (the tavern dimension,
room and spawn) waits on #12. #17 (the Hark specification), #20 (the home model) and #21 (the
block-break guard) are runnable; #22 (the wilds dimension, gate and return) waits on #15 and
#21. The ready queue is 3 of 4.

The plan found two gaps this shift. The home model was left by RFD 9 to the specifications,
which did not choose one; #20 settles it as one `mcrs:home` dimension with a plot per player,
because a dimension is baked once at startup and the runtime has no per-player dimension. The
door rules HRD-011 and WLD-007 had no public seam, because `BlockActionRequest` is private and
no protect or cancel point exists; #21 adds a `ProtectedBlocks` resource per dimension.

## Next issues

- #15 (ready) the tavern dimension, room and spawn — `docs/spec/hearth-door.md` HRD-001,
  HRD-002 and HRD-004, `multi-crate`, `policy`. Use the `mcrs/` namespace for `mcrs:*` keys
  and `minecraft/` only for the `minecraft:overworld` override, as the issue comment says.
- #20 (ready) the home dimension and the plot of a player — `docs/spec/hearth-door.md`.
- #21 (ready) the block-break guard — `docs/spec/hearth-door.md`, HRD-011.
- #22 (ready after #15 and #21) the wilds dimension, the platform gate and the way back —
  `docs/spec/wilds-region.md` WLD-001 through WLD-008 and WLD-013, `multi-crate`, `policy`.
- #17 (ready) the Hark specification — `docs/spec/affliction-hark.md`.
- After #15, #20 and #21: the home implementation (HRD-005 through HRD-018), then the dungeon
  (WLD-009 through WLD-014), the trade counter, the Hark implementation and the persistence
  evidence. Create each only when its spec is in the tree and a ready slot is free.

## Decisions

- The live request "Windows and Linux server binaries in every release" is covered by #10,
  merged in #14; no new issue.
- Night 09, "The Ward Keeps a Lamp", is added to the season as the next horizon chapter: the
  White Ward behind Night 08's key, one lit intake lamp and the Pale Custodian, which will not
  cross lamplight. It is not scheduled before the deadline; Nights 01-07 remain the chapter.
- The home is one `mcrs:home` dimension with one plot per player, not one dimension per
  player. #20 writes the rules: the plot persists, two plots do not touch, and a boundary that
  normal play cannot break keeps them private.
- The doors and the wilds gate are protected by #21, not by a chapter re-place loop. #21 adds
  an addendum to RFD 9 naming the guard as a public point the chapter uses.
- The wilds implementation (#22) is created now because `wilds-region.md` is complete and
  #21 unblocks WLD-007. The home implementation waits for #20's rules; no implementation issue
  cites a model that is not written yet.
- #22 owns the `mcrs:rustfall` preset with `minecraft:overworld` and `mcrs:wilds`. The home
  implementation adds `mcrs:home` to the same preset and depends on #22; the final acceptance
  world is made after both.

## Risks

- #21 touches the break path in two engine crates of one prefix. A guard placed after the dig
  starts would still drop the block; the test observes the block, `BlockBroken` and the drop.
  If it cannot pass, the door rule is not silently dropped: the spec returns to the author.
- #20 must not require a per-player dimension. If it does, the home implementation stops and
  the issue returns to the author.
- #15 may exceed 1000 added lines and touches the survival crate, the server test crate, the
  root application and assets; it carries `multi-crate` and `policy`. Split it before the pull
  request if the code and the authored pack exceed the limit; generated data is excluded.
- The overworld-as-tavern and the home and wilds dimensions freeze the dimension list of a
  saved world. The final acceptance starts from scratch, after every dimension is in the
  preset.
- The ready queue has one slot free. A new issue may be created only after a ready issue moves
  or closes; the next is the home implementation.

## Blocked

- None. #12 was blocked earlier and is retried; it is in `exp-ship` now. No issue is blocked.
