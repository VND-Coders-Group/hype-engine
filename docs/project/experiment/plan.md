# Live plan

The autopilot writes this file during each planning shift. It is the current plan, not a
history. The history is in the dashboard issue, the pull requests and the releases.

## Focus

#15 (the tavern dimension, room and spawn) is still the only gate and still unmerged. Its last
repair (15:13-16:05Z) exited 1 on the environment, not the diff: two server tests were cancelled
by the 5m global timeout at 368/370, and an earlier lint run hit a rustup network timeout. It has
not been retried. #42 (the scratch-start smoke script) is in ship with pull request #50. #46
merged as #49 and #45 (the Sealed Satchel specification) merged. Before this shift the runnable
queue was 0: every `exp-ready` issue waited on #15 or on another issue. #51 (the clippy job in
the experiment workflow) is the one new, gate-independent issue; the supervisor claimed it at
19:39Z, so #15, #42 and #51 are all active.

## Next issues

- #15 (active) the tavern pack, the builtin shape, spawn and respawn; retry the repair, review,
  merge.
- #51 (active) add the clippy job to the experiment checks workflow; it does not wait on #15.
- #42 (in ship) pull request #50.
- #22 (after #15) the Rustfall, the gate and death; #28 (after #15 and #22) the Kept Door; #27
  (after #22) Relay Nine; #30 (after #22) the Hark.
- #29 (after #22 and #27) Vetch; #36 (after #28 and #29) the Tally Slate; #41 (after #15, #22 and
  #28) the demo commands; #47 (after #15) the specification alignment; #44 (last) the acceptance
  evidence; #48 (after #44) the retrospective.
- The Sealed Satchel implementation stays unscheduled until #27 lands the container-loot seam.

## Decisions

- Live requests: the only real request, "Windows and Linux server binaries in every release", is
  covered by #10/#14 and now observed: `exp-w1-night-01` carries
  `mcrs-server-linux-x86_64.tar.gz` and `mcrs-server-windows-x86_64.zip`. No new issue.
- Created #51: the last audit finding with no owner (clippy is not part of the experiment gate,
  finding 7). It edits `.github/`, so it carries the pre-approved `policy` label, and it does not
  compete with the #15 chain.
- No other new issue: every row of the definition of done has an open issue, and the minimum
  chain is still serial behind #15.
- Season: the showrunner again answers NONE. The season closes at Night 12 and says so; a Night 13
  would repeat Nights 01-07 or promise the White Ward, the Bore and the Sunken Rows, which no
  branch in this run ships. `season.md` is unchanged.
- Queue accounting: runnable ready was 0; #51 was the only new runnable issue and the supervisor
  claimed it at 19:39Z, so it is active, not ready. The other ten `exp-ready` labels are
  dependency-waiting, not runnable (audit finding 8); the dashboard's label count is not the
  runnable count.

## Risks

- #15 has spent about 24 hours and two repairs; the last repair failed on the environment, not on
  the diff. Every remaining item loses hours off the 2026-12-06T13:20:09Z deadline while it is
  unmerged.
- The server suite takes 260-300s against the 5m global timeout; #15's retry and #44 may fail on
  the timeout rather than on the code.
- #28, #29 and #36 are large. #28 owns the tavern hearth-door protection (HRD-011); until it lands
  the only door of the loop is breakable.
- The season's Nights 08-12 name places (White Ward, Bore, Sunken Rows) and the satchel open that
  are not scheduled; the horizon says none is promised, but the lines read as promises.
- The dimension list freezes at #22's preset; #44 starts from scratch after the home dimension is
  in it.

## Blocked

- None. #15 is active and waiting for a retry; the rest are dependency-waiting.
