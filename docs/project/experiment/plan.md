# Live plan

The autopilot writes this file during each planning shift. It is the current plan, not a
history. The history is in the dashboard issue, the pull requests and the releases.

## Focus

The gate is still #15 (the tavern dimension, room and spawn). Its review at `89f2eb343` found
the line-budget blocker and three minor validation tests; the pre-approved `large-change` label
now settles the budget. The repair run at 15:13-16:05Z exited 1 on a rustup network timeout in
`ecs-lint` and two server tests cancelled by the 5m global timeout, not on a diff defect, so the
next dispatch must retry that repair. #42 (the scratch-start smoke script) is still implementing.
#46 merged as #49; #47 was unblocked, retitled and now depends on #15. No other item of the
minimum can move before #15 merges.

## Next issues

- #15 (active) the tavern pack, the builtin shape, spawn and respawn; retry the repair, review, merge.
- #42 (active) the scratch-start smoke script.
- #47 (after #15) the HRD-004 and chapter-commands owner alignment; it cannot run before the RFD 9
  addendum lands with #15.
- #22 (after #15) the Rustfall, the gate, death and restart; #28 (after #15 and #22) the Kept Door;
  #27 (after #22) Relay Nine; #30 (after #22) the Hark.
- #29 (after #22 and #27) Vetch; #36 (after #28 and #29) the Tally Slate; #41 (after #15, #22 and
  #28) the demo commands; #44 (last) the acceptance evidence; #48 (after #44) the retrospective.
- The Sealed Satchel implementation (#45's merged spec) stays unscheduled until #27 lands the
  container-loot seam.

## Decisions

- Live requests: the only real request, "Windows and Linux server binaries in every release", is
  covered by #10 and merged in #14. No new issue.
- No new issue this shift. Every row of the definition of done already has an open issue, and the
  queue is one serial chain behind one gate; a new issue would compete for the same worker.
- #15 carries `large-change` now (audit finding 3, the review's major finding); the 1134-line diff
  needs no split.
- #47 is retried, not split: its blocker was merge order, so it depends on #15. Its decision no
  longer names a crate, type or function (docs/spec/README.md forbids them), and its scope adds the
  one chapter-commands term from the review's minor finding.
- Season: the showrunner says no Night 13. The eight remaining issues put Nights 01-07 into the
  world; a thirteenth night would repeat them or promise what no branch ships. The horizon page
  stands and no chapter was added.
- #46 is merged as #49; its diagnostics fix is in, but clippy is still not part of the experiment
  gate (audit finding 7 stays open).

## Risks

- #15 has spent about 22 hours and two repairs; the latest attempt failed on the environment
  (rustup timeout, 5m nextest timeout). If the repair is not retried now, every remaining item
  loses hours off the 2026-12-06T13:20:09Z deadline.
- The server suite takes 260-300s against the 5m global timeout; under load two tests are cancelled.
  #15's repair and #44 may fail on the timeout rather than on the code.
- #28, #29 and #36 are large. #28 is the next gate after the wilds and owns the tavern hearth-door
  protection (HRD-011).
- The season's Nights 09-12 "Ships:" lines name places (White Ward, Bore, Sunken Rows) that are not
  in the queue; the horizon page says none is promised, but the lines read as promises. Softening
  them is a season edit, not product work, and is not scheduled.
- The dimension list freezes at #22's preset; #44 starts from scratch after the home dimension is in
  it.

## Blocked

- None. #47 was the only blocked issue and now waits behind #15 as `exp-ready`.
