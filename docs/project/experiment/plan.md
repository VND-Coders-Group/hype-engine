# Live plan

The autopilot writes this file during each planning shift. It is the current plan, not a
history. The history is in the dashboard issue, the pull requests and the releases.

## Focus

#15 is the only gate and it has a pull request at last: #54, 1222 added lines, `large-change`
and `multi-crate` on the issue, `MERGEABLE`, checks `lint` and `test` green, `clippy` red. The
clippy failure is not the branch's code: the job runs on head `0fa486b97`, which predates the
base's test split in `2e7f95628` (#53), and the one diagnostic is `too_many_lines` on
`crates/mcrs_minecraft_engine/src/block_break.rs:702`, a test the base already shortened.
Merging `origin/experiment/week-1` into the branch is the repair; it is recorded on #15.

#56, the specification of the tavern keeper, was created with no dependency and a worker claimed
it within the shift; its implementation issue is created once the spec is in the tree. With #56
claimed and every other issue waiting on #15, the runnable queue is empty until #15 merges: that
is the cost of the gate and the reason to close it first.

#55 is new: the Sealed Satchel opened at the home. Without it #29 ships an item that opens
nothing, which the goal forbids. It depends on #27, #28 and #29 and never delays the minimum.

#52 (hearth door guard), #47 (spec alignment), #22, #28, #27, #29, #36, #30, #41, #44 and #48
stay as scoped; #51 merged as #53.

## Next issues

- #15: merge the base into the branch, re-run clippy, ship, merge.
- #56 (spec) is claimed and in flight; next shift creates the keeper's implementation issue once
  the spec is in the tree.
- After #15: #47 and #52 in parallel with #22 and #28 (four different areas).
- Then #27 after #22; #29 after #27; #36 after #28 and #29; #30 after #22; #41 after #15, #22
  and #28; #55 after #27, #28 and #29; #44 last of the loop; #48 after #44.

## Decisions

- Live requests: the one real request, "Windows and Linux server binaries in every release", is
  covered by #10/#14 and observed on `exp-w1-night-01` (both archives present). No new issue.
- Showrunner: answered NONE, no Night 13, because Night 12 closes the season and any new chapter
  would promise the White Ward, the Bore or the Sunken Rows that no issue ships. It named the
  player-facing text the scheduled issues need; it is now in `season.md`, section "The words the
  run ships". The satchel's key stayed a line in the notice, not an item, so no key without a
  door ships.
- #55 and #56 are created this shift (2 of 6). Both are off the minimum path, so they are
  ordered after it.
- Queue accounting: runnable ready 0, active 1 (#56, the keeper spec), review 1 (#15), blocked 0.
  The 12 `exp-ready` labels include dependency-waiting issues (audit finding 8); the runnable
  count, not the label count, is what the cap counts.

## Risks

- #15 has held the run since 2026-11-29T19:27Z, about 29 hours; nine issues of the minimum wait
  behind it and the deadline is 2026-12-06T13:20:09Z.
- The chain behind #15 is five large issues: #22, #27, #28, #29, #36, with #30 in parallel. #29
  (the merchant screen and the offer sender) and #36 are the widest. If the chain slips, the
  first cut is #55, then the keeper implementation; Night 12's signs were never scheduled.
- A ship loop that re-runs #54 without merging the base fails the same clippy diagnostic; the
  fix is on the issue.
- The server suite runs 260-300s against nextest's 5m global timeout, so a server flow test
  pull request can fail on the timeout rather than on the code.

## Blocked

- None. No issue carries `exp-blocked`.
