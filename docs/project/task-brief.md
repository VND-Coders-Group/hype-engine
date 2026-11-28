# Task brief

A brief is the contract between the orchestrator and one specialist agent. It is short,
specific and testable.

## Template

```
Role: <agent>
Issue: #<n> - <title>
Goal: <one sentence>

Context:
- <links to the issue, the spec, the ADR, the fixture>
- <the current behaviour and the problem>

Scope:
- <files and crates this agent owns>
- <what it may add>

Non-goals:
- <what it must not touch>

Constraints:
- <the layer, the data source, the public message, the performance budget>

Acceptance:
- <the observable result>
- <the exact command and the expected output>

Report:
- what changed, commands and actual output, what failed, next action
```

## Example

```
Role: minigame-server
Issue: #42 - Add the arena queue
Goal: A player can join a queue and start a match with the other queued players.

Context:
- docs/project/architecture.md, sections "State" and "Worlds and dimensions".
- The lobby is the default dimension; the arena dimension comes from the data pack.
- There is no queue yet.

Scope:
- src/queue.rs (new), src/lib.rs (module), src/main.rs (plugin registration).
- A Queue resource, JoinQueue and LeaveQueue messages, a queue system.

Non-goals:
- No scoring, no kits, no new dimension, no client change.

Constraints:
- A message per transition; no MatchManager object.
- The queue is authoritative truth in one resource.
- The tick does not block and does not allocate in the steady state.

Acceptance:
- Two players join, the queue holds both, a start removes both and assigns one arena.
- scripts/agent/cargo.ps1 nextest run -p mcrs passes.
- mcrs_minecraft_probe shows the arena assignment in the log.
```
