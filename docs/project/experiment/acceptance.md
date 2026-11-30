# Acceptance evidence

The auditor writes this file. Each item of the definition of done in experiment/goal.md gets
one row with the command and the observed result. A claim without an observed result is not
evidence.

Audited 2026-11-30T13:20Z, the first daily audit of run week-1 (started 2026-11-29T13:20:09Z,
deadline 2026-12-06T13:20:09Z), on `experiment/week-1` at
`136301c02adb3d308257bbd74b2f932659391c20`. A row marked "not observed" names the issue that still
owns the item; it is not evidence, and the row is not accepted.

| Check | Command | Observed | Date |
| - | - | - | - |
| A vanilla client joins the server and spawns in the shared tavern | `grep -rn UseItemOnRequest crates/mcrs_minecraft_survival/src`; `gh issue view 15` | not observed. `TavernPlugin::build` is empty on the base, no survival code reads a packet, and #15 (the tavern dimension, room, spawn and respawn) is unmerged: branch `agent/15-agent-place-the-tavern-dimension-room-and-spawn` at `39984c23f`, 1134 added lines, no pull request. No vanilla client was run. | 2026-11-30 |
| A right-click on the tavern door puts the player in their own home; a right-click on the home door returns the player to the tavern | `grep -rl 'mcrs:home' assets/mcrs`; `grep -rn UseItemOnRequest crates/mcrs_minecraft_survival/src`; `gh issue view 28` | not observed. There is no home dimension, home shape or door use on the base; `mcrs:home` is absent from `assets/mcrs`, and #28 is unmerged. | 2026-11-30 |
| The home has a chest and a wardrobe; at least one upgrade changes the home and is visible | `grep -rl 'mcrs:home' assets/mcrs`; `gh issue view 36` | not observed. The home and its chest and wardrobe are #28; the Tally Slate and the two level rows are #36; both are unmerged. | 2026-11-30 |
| The chest, the wardrobe and the upgrade level survive a restart | `git log -1 -- docs/project/decisions/0003-application-data-store.md`; `gh issue view 28 36` | not observed. ADR 0003 is merged and chooses the player file for the level, but no home exists on the base to restart, and the restart evidence belongs to #28/#36/#44. | 2026-11-30 |
| The player can leave the tavern into a generated, persistent post-apocalyptic region | `grep -rl 'mcrs:wilds' assets/mcrs`; `gh issue view 22` | not observed. `mcrs:wilds`, the Rustfall preset and the platform gate are #22, unmerged. | 2026-11-30 |
| At least one dungeon is reachable and contains a loot chest with copper and a metal | `git ls-tree HEAD assets/mcrs`; `gh issue view 27` | not observed. There is no Relay Nine structure, loot table or chest on the base; #27 is unmerged. | 2026-11-30 |
| At least one NPC has a data-driven trade with a unique offer and a copper turn-in | `grep -rn 'Vetch\|trade_counter' crates/mcrs_minecraft_survival/src`; `gh issue view 29` | not observed. No NPC, counter or trade data exists on the base; #29 is unmerged and #43 (the Sealed Satchel specification) is in flight. | 2026-11-30 |
| At least one original Affliction creature has a distinct behavior or weakness | `gh issue view 30` | not observed. The Hark has a merged specification (`docs/spec/affliction-hark.md`) but no code or data on the base; #30 is unmerged. | 2026-11-30 |
| A death returns the player to the tavern | `gh issue view 15 22` | not observed on the base. The unmerged #15 branch has a flow test for a join and a respawn at the tavern spawn, but it has not passed a review or merged; the wilds death is #22. No death was observed by this audit. | 2026-11-30 |
| The server starts from a scratch directory; the smoke test passes; the final release contains the demo commands and the evidence | `BEVY_ASSET_ROOT=/srv/hype-autopilot MCRS_PORT=46193 MCRS_LAN_ANNOUNCE=false MCRS_ENABLE_STATUS=false /srv/hype-autopilot-target/debug/mcrs /tmp/opencode/mcrs-audit.zHbtFB`, then SIGTERM; `git ls-tree -r --name-only HEAD \| grep server-smoke`; `gh release list` | partly observed. The server started from an empty scratch directory, logged `INFO mcrs_minecraft_engine_server::world_options: dimension list source=save dimensions=3` and `Listening on 0.0.0.0:46193`, and exited 0 on SIGTERM (the debug binary in the shared target was last built from the #15 worktree, so this observes the server startup, not an untouched base binary). No `scripts/server-smoke.sh` exists on the base (#42 is in flight, untracked, no pull request), and no release contains the demo commands (#41 is unmerged). The final release is not published. | 2026-11-30 |
| The touched crates pass their tests, the lint is green, and the pull requests merge through pr-land | `gh run view 46396505648; gh run view 46420080614`; `gh pr view 24`; `grep -h 'pr-land: merged #' experiment/logs/ship-*.jsonl \| sort -u` | observed for the merged work, not yet for #15. #21: hosted `test` success 10:04Z-10:15Z and `lint` success; #35: hosted `test` success 12:35Z-12:46Z and `lint` success; #24: local `1 test run: 1 passed` and `checks: 6 passed, 0 failed`; all 14 merged pull requests logged `pr-land: merged #N`. #15's own repair reports survival 5/5, server 370/370 in 260s and `checks: 6 passed, 0 failed` at `39984c23f`, but the branch is unmerged and clippy is red on `advance_digs.rs` (see the audit). | 2026-11-30 |
| The final release is published with the acceptance evidence and the retrospective | `gh release list; git tag --list 'exp-w1-night-*'` | not observed. Only `exp-w1-night-00` exists ("Night 00 - The goal", Pre-release); its notes say no product code is part of it. Night 01 started at 13:21Z and was still running at 13:58Z; the final tag does not exist. | 2026-11-30 |

## Known gaps

- #15 (the tavern dimension, room, spawn and respawn) is in its second review at `39984c23f`; no
  pull request. It gates every other place of the loop.
- #22 (the wilds), #27 (Relay Nine), #28 (the home), #29 (Vetch), #30 (the Hark), #36 (the Tally
  Slate), #41 (the demo commands) and #44 (this evidence) are open and unmerged.
- #42 (the scratch-start smoke script) is in flight; `scripts/server-smoke.sh` is not on the base.
- #43 (the Sealed Satchel specification) is in flight; #29 otherwise ships an item that opens
  nothing.
- The final release and the retrospective are not published.
- The base's survival crate is a scaffold: `TavernPlugin` is empty and its only test asserts the
  plugin group composition.

## Final verdict

Not accepted at 2026-11-30T13:20Z. No player-loop row is observed. The server-start half of the
scratch row is observed, the test/lint/pr-land row is observed for the 14 merged pull requests
only, and the other ten rows are not observed. This is the first daily audit; the run has 144
hours left and the table is to be updated after each merge, not at the end.
