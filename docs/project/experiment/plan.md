# Live plan

The autopilot writes this file during each planning shift. It is the current plan, not a
history. The history is in the dashboard issue, the pull requests and the releases.

## Focus

The gate and the tavern are on the base: #15 merged at 23:56Z (#54), the keeper
specification at 00:09Z (#57) and #47 at 00:15Z (#58). Two workers were in flight when the
shift opened: #22 (the wilds dimension, the platform gate and the way back, started 23:57Z)
and #59 (Mother Tallow, repairing since 03:10Z). The one blocked issue was #52, the tavern
hearth-door guard: it was already implemented, reviewed pass at `2f7336ec0`, and stopped by
the ship check for touching a manifest. This shift unblocked it, so all three worker slots
are now busy: #22, #59 and #52.

With no runnable issue behind them, the shift created one specification, #60, that fills the
first free slot and closes the only place of the season without a spec: Night 12's three
threshold signs. Five days and nine hours remain (deadline 2026-12-06T13:20:09Z).

## Next issues

- #52 ships this shift; then #22, #59.
- After #22: #27 (Relay Nine), #28 (the home) and #30 (the Hark) become runnable at once and
  fill the three slots.
- After #27: #29 (Vetch). After #28 and #29: #36 (the Tally Slate). After #27, #28 and #29:
  #55 (the satchel). After #22 and #28: #41 (the demo commands).
- After everything of the loop: #44 (acceptance evidence), then #48 (the retrospective).
- #60 merges its specification; its implementation issue follows after #22, #27 and #60.

## Decisions

- Live requests: the one real request, "Windows and Linux server binaries in every
  release", is covered by #10/#14 and observed on `exp-w1-night-01` (both archives present,
  41.0 MB and 38.3 MB). No new issue.
- Showrunner: no new chapter asked. `season.md` writes Nights 01-12 and closes at Night 12
  with "The Last Question"; a Night 13 would promise a place this run does not ship, while
  Nights 03-07 are still unmerged. The previous two shifts recorded the same answer.
- #52 is unblocked rather than split: the block was the manifest rule, not the work. The
  diff adds `mcrs_minecraft_engine_world` and `mcrs_voxel`, two crates already in the
  workspace, so the survival plugin can insert the loaded door into `ProtectedBlocks`. The
  `policy` label is set (pre-approved), the body now names the two manifest lines and cites
  RFD 9, and the issue is back at exp-ready. No new crate, no external dependency.
- #60 is created (1 of 6): a spec issue for Night 12's three signs, area `spec-story`. The
  season names the three lines and three places, no spec covered them, and the runnable
  queue was empty. The implementation is not scheduled before #22 and #27 place the gate
  and Relay Nine.
- Night 12's signs remain the first cut if the minimum needs their slot; #60 costs one
  specification, not a place.
- Queue accounting: runnable ready 1 (#60), active 3 (#22, #59, #52), blocked 0. Nine
  issues carry `exp-ready` and wait on an open dependency; the runnable count is what the
  cap counts.

## Risks

- #22 has run 3.9 hours of its 6-hour step. If it times out, #27, #28 and #30 stay blocked
  and the chain of #29, #36, #55 and #41 slips; the wilds are the whole gate.
- #59 touches the survival crate and the engine damage crate; if its diff adds a dependency
  it meets the same manifest rule #52 met, and it does not carry `policy` today.
- #22 and #28 both change the world preset, and the save freezes the dimension list; the
  acceptance run must start from an empty directory after both merge, or the home dimension
  is missing from that save.
- #29 and #36 are large issues on one chain (#27 -> #29 -> #36 -> #55); a review cycle of
  two rounds on each is the main way the week runs out.
- A step longer than 6 hours is stopped and counted as a failure.

## Blocked

- None. No issue carries `exp-blocked`. #52 was the only block and was retried at 03:50Z.
