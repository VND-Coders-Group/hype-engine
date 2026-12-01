# Live plan

The autopilot writes this file during each planning shift. It is the current plan, not a
history. The history is in the dashboard issue, the pull requests and the releases.

## Focus

The gate is open. #15 merged at 2026-11-30T23:56Z (#54), the keeper specification merged
00:09Z (#57) and #47 at 00:15Z (#58); no pull request is open. Two workers were in flight
when the shift opened: #22 (the wilds dimension, the platform gate and the way back, started
23:57Z) and #52 (the tavern hearth door guard, started 00:09Z). Both close the last holes of
the minimum: #22 unblocks #27, #28 and #30, #52 makes HRD-011 true for the only door of the
loop.

The runnable queue was empty for the whole shift, so this shift created exactly one issue
that can use the third worker slot without touching the minimum path: #59, Mother Tallow at
the tavern counter. Five and a half days remain (deadline 2026-12-06T13:20:09Z).

## Next issues

- #22 and #52 in flight; both should merge next.
- After #22: #27 (Relay Nine), #28 (the home) and #30 (the Hark) become runnable and fill
  the three slots; they are the widest and the longest chain.
- Then #29 after #27; #36 after #28 and #29; #41 after #15, #22 and #28; #55 after #27,
  #28 and #29.
- #59 (keeper) was claimed at 01:42Z and runs off the minimum path; it is the first cut if
  a minimum issue needs the slot.
- #44 (acceptance evidence) after #15, #22, #27, #28, #29, #30, #36 and #42; #48 after #44.

## Decisions

- Live requests: the one real request, "Windows and Linux server binaries in every
  release", is covered by #10/#14 and observed on `exp-w1-night-01` (both archives present,
  41.0 MB and 38.3 MB). No new issue.
- Showrunner: no new chapter asked. `season.md` writes Nights 01-12 and closes at Night 12
  with "The Last Question" (no Night 13); the chapters of Nights 03-07 are exactly the
  issues already in the queue, so a new chapter would promise a place this run does not
  ship. The previous shift recorded the same answer.
- #59 is created (1 of 6). Its keeper data lives in the builtin tavern shape asset (the
  owner #47 settled), and it adds one engine component, `Invulnerable` in
  `mcrs_minecraft_engine_damage`, because no component today makes a target unhittable in
  a creative game mode; the choice is recorded in its RFD 9 addendum.
- Night 12's three threshold signs are deliberately not scheduled: they need the platform
  gate (#22) and Relay Nine (#27) and the minimum is the acceptance; cut them before the
  evidence and retrospective if the chain slips.
- Queue accounting: runnable ready 0, active 3 (#22, #52 and #59, claimed at 01:42Z),
  blocked 0. Ten issues carry `exp-ready`; nine of them wait on an open dependency, so the
  runnable count, not the label count, is what the cap counts.

## Risks

- #22 and #52 gate the minimum and are two of the three active workers; if either stalls,
  #27/#28/#30 stay blocked and the five-day chain of #29, #36 and #41 slips.
- #59 touches the survival crate and the engine damage crate and adds public engine API; a
  rejected marker leaves TKV-003 unmet and the issue comes back.
- #52 edits the same tavern shape and tavern.rs as #59; #59 rebases after #52 and keeps the
  keeper in its own module.
- #29 (the merchant screen and the offer sender) and #36 are the widest issues of the
  minimum; the server suite runs about 260-300 s against nextest's 5m timeout.
- A step longer than 6 hours is stopped and counted as a failure.

## Blocked

- None. No issue carries `exp-blocked`.
