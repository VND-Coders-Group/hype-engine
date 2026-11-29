# Live plan

The autopilot writes this file during each planning shift. It is the current plan, not a
history. The history is in the dashboard issue, the pull requests and the releases.

## Focus

The first shift primed the pipeline with documents, not code. The showrunner wrote the
season (The Lamplight Season: the Lantern & Line tavern, the Kept Door, the Rustfall,
Relay Nine, Vetch, the Hark). The queue holds the RFD for the home of the chapter code,
the specification of the hearth door loop, and the specification of the wilds and the
first dungeon. Mid-shift the owner pushed 4d2d62e9f: the Owner mandate in
experiment/goal.md delegates every determination to the autopilot, pre-approves every
new crate and label, and makes the RFD a record, not a gate. The code issues cite RFD 9
when it merges; no step waits on the owner. The owner's interventions are feature
additions or removals, which arrive as live requests.

## Next issues

- #4 (active) the hearth door loop — a worker is writing docs/spec/hearth-door.md now.
- #3 (ready, retried) the RFD — the second review found 8 findings; the fix list is on
  the issue; the retry starts when the worker is free.
- #5 (ready, gated) the wilds and the first dungeon — starts when #4 closes.
- Next shift: the ADR for the application data store (before the first persistence
  write), the trade specification for Vetch's counter, the Affliction specification for
  the Hark, and the first code issue of the chapter, which cites RFD 9.

## Decisions

- No live request stands in experiment/goal.md: the Live requests section holds only the
  template. No owner issue with the experiment label waits for adoption.
- The RFD (#3) recommends one new layer-5 crate composed by the root mcrs app. The
  mandate pre-approves it; the determination is recorded in the RFD, not asked.
- The blocked #3 was retried, not split: the review findings are eight precise document
  fixes in one file; the fix list and the rebase instruction are on the issue.
- The engine facts the issues cite, checked this shift: the root package `mcrs` is the
  server binary and composes `MinecraftServerPlugins`; dimensions come from the data
  pack; the doors travel through the public message `ChangeDimensionRequest`; the demo
  commands travel through `Worlds::teleport` via `add_command_effect`; a right-click on
  a block is the public message `UseItemOnRequest`; `SpawnOverride` replaces the join
  position of every joining player; per-player data can ride
  `PersistedAppExt::register_persisted`; no application data store exists yet.
- The evidence path: `tools/mcrs_minecraft_mcp` builds and starts the mcrs server; the
  smoke test of the final release builds on it.
- Two fragments appeared in this file during the shift that no session authored; their
  content matches the Owner mandate the owner pushed at 14:06 UTC. I rewrote them in my
  own wording above; the wording is mine, the mandate is the owner's.

## Risks

- The base branch is lint-red by one line of the owner's harness: a trailing comment at
  `scripts/experiment/autopilot.py:1245`. The path is protected, so no issue of this run
  can fix it; the owner was asked on the dashboard. Until it is clean, every code pull
  request fails its CI lint, while `docs/`-only pull requests skip it and keep merging.
  The queue issues carry a baseline note.
- A reviewer that counts the base defect as a finding of a branch can block that
  branch; the retry instruction names it as the known baseline.
- Nothing consumes `UseItemOnRequest` today except `BlockPlacePlugin`; the door plugin
  must coexist with it.
- The trade layer is keys-only in the engine: Vetch's counter needs new runtime
  behaviour on top of the registries.
- The Hark hunts by sound: a noise model for the wilds is a research step before the
  Affliction specification is final.
- The application data store does not exist; the ADR must land before the first write.

## Blocked

None. #3 was blocked after two review rounds and was retried with the fix list on the
issue.
