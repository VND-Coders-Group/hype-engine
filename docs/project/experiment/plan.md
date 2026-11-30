# Live plan

The autopilot writes this file during each planning shift. It is the current plan, not a
history. The history is in the dashboard issue, the pull requests and the releases.

## Focus

#15 is unblocked and active again. The review at `1b4d41e82` had one stale finding (the
`large-change` label is on the issue since 2026-11-30T17:31Z) and one real minor one
(`TavernShape::canonical` is `pub` and only its own module calls it). The repair is that
visibility, then the second review. It is still the only gate.

#51 is unblocked with a widened scope. The experiment workflow has no clippy job, and the
base is red: on `origin/experiment/week-1` at `26682b424`, `cargo clippy -p
mcrs_minecraft_engine --all-targets -- -D warnings` fails on the 187-line protected-block test
in `block_break.rs`. The issue now scopes the job and that test split, which is what the
review of `d101de9b8` asked for; the branch already holds both commits.

#52 is new: the tavern hearth door guard (HRD-011, audit finding 2 had no owner). It depends
on #15 and inserts the door's two positions into `ProtectedBlocks`; it is not in #15's diff.

#47's spec commit `9e4ee05c5` is in worktree `week-1-47`, unpushed and without a pull
request; it is the last spec-alignment item and waits on #15.

#42 merged as #50; `scripts/server-smoke.sh` is on the base.

## Next issues

- #15 (active) repair, second review, pull request, merge.
- #51 (ready) continue at `d101de9b8`, review, pull request.
- #47 (after #15) push the existing commit, review, pull request.
- #22 (after #15), then #27 and #28; #29 and #30 after #22; #36 after #28 and #29; #52 after
  #15; #41 any time after #15; #44 last; #48 after #44.
- The Sealed Satchel open at the home (Night 08) stays unscheduled until #27 lands the
  container-loot seam; it is the first content cut if the minimum slips.

## Decisions

- Live requests: the one real request, "Windows and Linux server binaries in every release",
  is covered by #10/#14 and observed: `exp-w1-night-01` carries
  `mcrs-server-linux-x86_64.tar.gz` and `mcrs-server-windows-x86_64.zip`. No new issue.
- Showrunner: answers NONE again. Season night 12 already closes the season and says there
  is no Night 13; a new chapter would promise the White Ward, the Bore or the Sunken Rows,
  which no issue ships. `season.md` is unchanged.
- #15: no scope change. The `large-change` label is the record for the 1134-line diff and
  the owner mandate pre-approves it; only the `canonical` visibility changes.
- #51: widened instead of split, because the clippy job cannot be green without the test
  split and the work is already on the branch; `multi-crate` added, `policy` already held.
- #52: separate from #15 so the gate does not grow again; #22, #28 and #36 insert their own
  positions into the same guard.
- Queue accounting: 1 runnable ready (#51), 1 active (#15), #52 dependency-blocked on #15.
  The other `exp-ready` labels are dependency-waiting (audit finding 8); the dashboard's
  label count is not the runnable count.

## Risks

- #15 has held the run for two days. Every hour it is unmerged is an hour off the
  2026-12-06T13:20:09Z deadline for the eight items behind it.
- #15 is 1134 lines and needs a third review pass; the repair is one line, but the review
  latency is the cost.
- The clippy job #51 adds will run on every experiment pull request; a missed assertion in
  the test split is caught by `cargo nextest run -p mcrs_minecraft_engine`.
- The server suite takes 260-300s against the 5m global timeout; #15's retry and #44 may fail
  on the timeout rather than on the code.
- The season's Nights 08-12 name places the run does not schedule; the horizon says none is
  promised, but the lines still read as promises.

## Blocked

- None. #15 and #51 were unblocked this shift with a narrower repair, and no issue is left
  without a decision.
