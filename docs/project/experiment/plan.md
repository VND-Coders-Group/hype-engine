# Live plan

The autopilot writes this file during each planning shift. It is the current plan, not a
history. The history is in the dashboard issue, the pull requests and the releases.

## Focus

The minimum is one dependency chain and #15 gates it. #15 (the tavern dimension, room, spawn and
respawn) is in its second review; #42 (the smoke script) and #46 (the clippy refactor of the
digging guard) run in their own areas. #43 is merged as #45 (the Sealed Satchel specification), and
#47 (the hearth-door spec alignment) is the one runnable ready issue. The chain after #15 is #22
(the wilds and the gate), then #28 (the home), #27 (Relay Nine), #30 (the Hark), #29 (Vetch), #36
(the Tally Slate), #41 (the demo commands) and #44 (the acceptance evidence). #28 now depends on
#22 because its decision extends #22's `mcrs:rustfall` preset, and it now owns the tavern hearth
door insert into `ProtectedBlocks` (HRD-011).

## Next issues

- #15 (review) the tavern pack, the builtin shape, the load test and the spawn flow.
- #46 (active) the clippy refactor; #42 (active) the scratch-start smoke script; #47 (ready) the
  HRD-004 alignment.
- #22 (after #15) the Rustfall, the platform gate, the death and the restart.
- #27 and #30 (after #22) Relay Nine and the Hark; #28 (after #15 and #22) the Kept Door, a plot
  per player, the home door and the hearth door guard.
- #29 (after #22 and #27) Vetch; #36 (after #28 and #29) the Tally Slate and the first upgrades.
- #41 (after #15, #22 and #28) `/tavern`, `/home` and `/wilds`.
- #44 (last) the acceptance evidence; #48 (after #44) the retrospective.
- The Sealed Satchel open (#45's spec) is the next content step after #29; its implementation
  issue waits until #27 lands the container-loot path, so the issue names the real seam.

## Decisions

- Live requests: the only real request, "Windows and Linux server binaries in every release", is
  covered by #10 and merged in #14. No new issue this shift.
- Season: the showrunner judged the season closed at Night 12 and added a short closing page,
  "The Last Question — is there more tonight?", instead of a padded Night 13. Horizon only; it
  adds no field, shape, item or packet.
- #46 exists because the audit found the repository's own clippy red on merged `advance_digs.rs`
  while the run's lint is green; it fixes the nesting, not the gate.
- #47 exists because HRD-004 still says the data pack owns the tavern shape while #15 implements a
  builtin asset with an RFD 9 addendum; the spec is amended to one owner before #22/#28 extend it.
- #48 exists because the definition of done names the retrospective and no issue owned it; #44
  excludes the release and the retrospective.
- #28 was amended: it depends on #22 and inserts the tavern hearth door position into
  `ProtectedBlocks`, closing audit finding 2.
- The queue is counted by runnable issues, not labels: 3 active and 1 runnable ready at this
  shift; the eleven `exp-ready` labels are dependency-waiting.

## Risks

- The chain is serial with one worker: #15 -> #22 -> (#27, #28, #30) -> #29 -> #36, and #41 waits
  for three places. Every hour #15 spends in review is an hour off the deadline of
  2026-12-06T13:20:09Z.
- #28 is large (home dimension, plot, doors, tests) and may split; #36 and #29 are the next split
  candidates. #22 and #28 both edit the tavern assets, but #28 now waits for #22.
- No merged system rolls a container loot table on open; #27's chest and the satchel both need
  that seam. If #27 cannot add it, it must report the split instead of failing silently.
- The run's lint does not run clippy; #46 fixes today's diagnostics but a later merge can be red
  again. The audit's finding 7 remains open as a gate gap.
- The dimension list of a saved world freezes at #22's preset; the final acceptance and #44 start
  from scratch after the home dimension is in it.

## Blocked

- None.
