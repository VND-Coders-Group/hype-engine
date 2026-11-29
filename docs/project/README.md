# The survival game server

This repository is a private fork of [mcrs](https://github.com/andreypfau/mcrs) for a
persistent survival game. Upstream crates stay generic. The game lives in the
application layer and in data.

## Scope

- Server only. The rendering and client crates are upstream dependencies, not a target.
- Minecraft Java Edition, the snapshot in `assets/minecraft/version.json`.
- The tavern hub, a personal home, the wilds, dungeons, the Affliction, events, commands, chat, server-side menus and data-driven content.
- No new crate and no new dependency without an RFD.

## Where the code lives

| Area | Path |
| - | - |
| Application entry and plugin wiring | `src/main.rs` |
| Gameplay modules | `src/` |
| Data pack, recipes, loot, worldgen | `assets/` |
| Specifications | `docs/spec/` |
| Project decisions | `docs/project/decisions/` |
| Agent roles | `.opencode/agents/` |
| Agent commands | `.opencode/commands/` |

Upstream code is not a place for game rules. A change belongs in an upstream crate only
when it is generic and an issue or a specification says so.

## Start here

1. `AGENTS.md` - repository rules, layers, ECS and clean-room.
2. `docs/project/agent-guide.md` - how agents work here.
3. `docs/project/architecture.md` - how a chapter plugs into the engine.
4. `docs/project/workflow.md` - issue to merged pull request.
5. `docs/project/roadmap.md` - the order of work.
6. `docs/project/experiment/README.md` - the one-week autonomous run on
   `experiment/week-1`, and its `runbook.md`.

## Commands

```sh
scripts/agent/doctor.ps1
scripts/agent/check.ps1 lint
scripts/agent/cargo.ps1 nextest run -p mcrs
scripts/agent/cargo.ps1 nextest run --workspace
```

On Linux and macOS use `cargo` and `scripts/hooks/run-checks` directly. On Windows read
`docs/project/windows.md` first.

## Pull requests

Every change starts from an issue and ends with a pull request. The branch is
`agent/<issue>-<slug>`, the pull request carries the `agent` label, and the merge goes
through `python scripts/agent/pr-land <pr>`. See `docs/project/workflow.md`.

## Upstream

`origin` is this fork. `upstream` is `https://github.com/andreypfau/mcrs`. Read
`docs/project/upstream.md` before you sync.
