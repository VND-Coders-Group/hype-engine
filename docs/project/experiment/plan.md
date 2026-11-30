# Live plan

The autopilot writes this file during each planning shift. It is the current plan, not a
history. The history is in the dashboard issue, the pull requests and the releases.

## Focus

The tavern and the home model are in (#12, #20). The minimum path is a dependency chain that
#15 gates: #15 (the tavern dimension, room, spawn and the unrotated start) sits behind #35 (the
data-pack start rotation), #35 behind #34 (its specification). #34, #37 and #15 are in flight;
the runnable ready queue was 0 at the start of this shift. #22, #27, #28, #29, #30 and the new
#36 wait in dependency order.

## Next issues

- #35 (after #34) the optional start rotation of a jigsaw structure, `docs/spec/hearth-door.md`
  HRD-019 and HRD-020.
- #15 (after #35) the tavern pack, the builtin shape, the load test and the spawn flow.
- #22 (after #15) the Rustfall dimension, the gate and the return; then #27, #28 and #30;
  #29 after #22 and #27.
- #36 (after #28 and #29) the Tally Slate and the first two home upgrades.
- #37 (now) the specification of the demo commands; its implementation follows, then the
  acceptance evidence issue (scratch start, restart, `acceptance.md`).

## Decisions

- #15 is split: the review's blocker is a worldgen behaviour, so it became #34 (spec) and #35
  (implementation) and #15 states the value. Its two smaller findings are in its acceptance.
- Night 11, "The Last Stall", is added to the season: the Sunken Rows past the Bore's last
  bulkhead, its vault safes and the trophy wall as the last row of the Tally Slate. A horizon
  chapter, no new technical scope.
- The live request "Windows and Linux server binaries in every release" stays covered by #10,
  merged in #14; no new issue.
- #36 stores the level in the player-file component of ADR 0003 (`mcrs:survival_home_level`),
  pays the cost with the counted good of #29 out of the inventory stacks, and writes no copper
  balance key.
- The demo commands are specified before they are coded, because no file under `docs/spec/`
  states them; RFD 9 keeps the design note.

## Risks

- #34 -> #35 -> #15 gates the whole minimum; #15 was dispatched with the pre-shift brief, so its
  review may report the rotation finding again until #35 is merged.
- #36 and #29 are large; they carry `large-change` and `multi-crate` and split before the pull
  request if code and data pass 1000 added lines.
- The dimension list of a saved world freezes at #22's preset; the final acceptance starts from
  scratch after every dimension is in it.
- The deadline is 2026-12-06T13:20:09Z and one worker runs at a time on most steps.

## Blocked

- None. #15 left the blocked queue this shift with a narrower body and a new dependency.
