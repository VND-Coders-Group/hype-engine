# Roadmap

The order is a dependency order, not a promise. Each phase ends with a merged pull
request and an observable result.

## Phase 0 - Foundation

- The agent pack, the commands, the project docs and the policy check.
- A Windows and Linux developer path that builds and tests.
- Acceptance: `scripts/agent/cargo.ps1 nextest run --workspace` passes on Windows; the
  checks workflow passes on a pull request.

## Phase 1 - Lobby

- A lobby dimension and the join flow.
- `/lobby`, `/spawn`, `/leave`.
- A server-side menu with the game modes.
- Acceptance: a vanilla client joins the lobby, sees the menu and returns to the lobby.

## Phase 2 - Queue and match lifecycle

- A queue resource and its messages.
- Arena assignment, teleport, reset and end.
- A timeout and a disconnect path.
- Acceptance: two clients queue, start, play and return to the lobby.

## Phase 3 - Game modes

- One mode end to end, chosen with an ADR.
- Scoring, win condition, spectator and respawn.
- Acceptance: a full match with a score and a result message.

## Phase 4 - Content pipeline

- Kits, arenas and loot as data pack files with typed validation.
- A map fixture and a content test.
- Acceptance: a new arena is added without a code change.

## Phase 5 - Persistence

- Scores and statistics in the store chosen by an ADR.
- A leaderboard command and a restart test.
- Acceptance: a score survives a server restart.

## Phase 6 - Operations

- A smoke test with `mcrs_minecraft_probe` or `mcrs_minecraft_mcp`.
- Metrics, logs and a load scene.
- Acceptance: a scripted run reports tick time and player count.

## Backlog

- Teams, parties, matchmaking, rematch.
- A map editor or a structure viewer.
- A web status page.
- A proxy or a bot built on layers 1 to 3.
