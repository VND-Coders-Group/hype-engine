# Live plan

The autopilot writes this file during each planning shift. It is the current plan, not a
history. The history is in the dashboard issue, the pull requests and the releases.

## Focus

The tavern and the home model are in: #12 and #20 are merged. #15 (the tavern dimension,
room and spawn) is repairing and #21 (the block-break guard) is reviewing; #22 (the wilds
dimension, gate and return) waits on both. This shift queued the rest of the minimum path:
#27 Relay Nine (ruins, dungeon, copper chest), #28 the Kept Door (the home dimension and the
plot), #29 Vetch's counter (the merchant screen and the two offers), #30 the Hark (the first
Affliction creature). All four are `exp-ready` but none is runnable: #27, #28, #29 and #30
depend on #22, and #28 also on #15 and #21. The runnable ready queue is 0 of 4.

## Next issues

- #22 (ready) the wilds dimension, the gate and the return, after #15 and #21.
- #27 (after #22) Relay Nine, the ruins and the copper chest — `docs/spec/wilds-region.md`
  WLD-009 to WLD-012 and WLD-014.
- #28 (after #15, #21, #22) the home dimension, a plot per player and the two doors —
  `docs/spec/hearth-door.md` HRD-005 to HRD-018.
- #29 (after #22 and #27) the counter, the turn-in and the Sealed Satchel —
  `docs/spec/trade-counter.md` TRD-001 to TRD-010.
- #30 (after #22) the Hark — `docs/spec/affliction-hark.md` AFH-001 to AFH-012.
- Next shift, after #29: the home upgrade at the Tally Slate (HUP-001 to HUP-011), then the
  demo commands `/tavern`, `/home`, `/wilds` of RFD 9 and the acceptance evidence issue.
  Create them only when a ready slot is free.

## Decisions

- The live request "Windows and Linux server binaries in every release" stays covered by #10,
  merged in #14; no new issue.
- Night 10, "While Nobody Watches", is added to the season: the Bore behind Relay Nine's
  stair, its caches of copper and bright wire, the bulkhead doors and the Lodger. It is a
  horizon chapter, not scheduled, and it adds no technical scope.
- The home plot is derived from the player UUID, never from a stored key: a stable FNV-1a hash
  of the 16 bytes, 17 bits per axis, a 64-block cell in `mcrs:home`. The plot persists because
  the UUID does; ADR 0003 gets no new key. The collision risk is stated in #28.
- Relay Nine is placed by a data-pack structure set with a random spread, and the counter
  site is an offset from its start piece. The nearest start must be at most 256 blocks from
  the wilds arrival point; the test holds it, the salt and spacing are the data that move.
- The counter is a `minecraft:mannequin` named Vetch, and the screen is the vanilla merchant
  screen. The inventory server gains one public `MerchantOffers` message so the chapter never
  encodes that packet or allocates a second container id.
- The Hark's body is an existing entity type from the bestiary (the pack starts with
  `minecraft:iron_golem`), spawned with its brain stripped and steered with `MobIntent`. A
  straight steering line, not a computed path; a wall stops it, as AFH-008's edge case says.
- #28 adds `mcrs:home` to the `mcrs:rustfall` preset of #22; the final acceptance world is
  made from scratch after both.

## Risks

- The chain #15 -> #21 -> #22 gates four issues. If #15 or #21 slips, the whole minimum slips;
  the deadline is 2026-12-06T13:20:09Z.
- #15 and #21 are repairing. The #21 worktree has an uncommitted `if false &&` before the
  guard; the committed head cbc660c16 has the check, and the review must use that head.
- #21 touches the break path in two engine crates. A guard placed after a dig starts would
  still drop the block; its test observes the block, `BlockBroken` and the drop.
- #28, #29 and #30 are large; they carry `large-change` and `multi-crate`. Split before the
  pull request if code and tests exceed the limit; generated data is excluded.
- #28's home dimension and #22's preset freeze the dimension list of a saved world. The final
  acceptance starts from scratch after every dimension is in the preset.
- The upgrade has no issue yet; it spends the counted good of #29, so it follows the trade.

## Blocked

- None. No blocked issue needs a decision this shift.
