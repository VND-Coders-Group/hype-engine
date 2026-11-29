# Agent guide

Read `AGENTS.md` first. It outranks this file. This file adds the rules of this fork.

## Mission

Build a full persistent multiplayer game on the mcrs server. The server is the product:
one world that survives a restart, a hub the players return to, and a chapter that grows
with the season. Rendering and the client are upstream dependencies, not a target.

## Scope

In scope:

- Gameplay plugins, the tavern hub, the home, the wilds, the dungeon, NPCs, events, scoring.
- Commands, chat, server-side menus and inventory transactions.
- Data pack content: dungeons, loot, recipes, trades, the bestiary, worldgen presets.
- Tests, fixtures, documentation and the agent workflow.

Out of scope unless an issue says otherwise:

- `mcrs_minecraft_client*`, `*_render*`, `mcrs_minecraft_mesh`, `mcrs_minecraft_model`.
- Protocol changes and new packets.
- A new crate or a new dependency without a published RFD.
- Rewriting upstream crates for a game rule.

## The loop

1. Read the issue. It has a Decision, an observable result, and a specification when the
   behaviour is new. No code starts while the Decision or the specification is open.
2. Write a brief from `docs/project/task-brief.md`.
3. Create a branch `agent/<issue>-<slug>` from `origin/main`.
4. Implement with one specialist agent, or split independent paths across agents.
5. Run the acceptance check and the tests for the touched crates.
6. Review with the `reviewer` agent.
7. Open a pull request with the `agent` label and the template.
8. Merge only with `python scripts/agent/pr-land <pr>` after the checks are green.
9. Delete the branch and the worktree.

`docs/project/workflow.md` has the commands.

## Autonomy and gates

You may create a branch, commit, push it, open a pull request and merge it through
`pr-land`. You may not:

- run `gh pr merge` or push to `main` directly;
- force-push a published branch;
- merge a red check, a draft or a pull request with an unresolved thread;
- rewrite published history;
- change `.github/`, `xtask/`, `.config/`, `clippy.toml` or `AGENTS.md` without the
  `policy` label and a reason in the issue.

Stop and ask the owner when:

- the issue has no Decision or the specification is missing;
- the change grows past 1000 added lines or crosses more than one crate group;
- the change needs a new crate, a new dependency or an RFD;
- the change touches the protocol, the clean-room boundary or a save format;
- a check fails for a reason that is not in your change.

## Branch, commit and pull request

- Branch: `agent/<issue>-<slug>`, from `origin/main`.
- Commit: Conventional Commits, plain and domain-focused. One commit is one logical step.
  No task id and no private plan id.
- Pull request title: the same style as a commit. The body follows
  `.github/pull_request_template.md` and starts with `Closes #N` or `Refs #N`.
- The `agent` label is required. The `large-change`, `multi-crate` and `policy` labels
  unlock the matching policy check.
- Include the exact commands and their actual output in the Agent report. "Tests pass" is
  not evidence.

## Reporting

Every agent report has:

- what changed and why;
- the files and crates touched;
- the commands run and their actual output;
- what failed or remains open;
- the next action.

Do not claim a result you did not observe. Do not hide a failed command.

## Context and handoff

- Read the issue, the brief and the files you need. Do not dump the whole repository into
  the context.
- Load `orchestrate` before you start a second agent.
- At 150k tokens, or before you replace a long-lived agent, load `handoff` and write the
  prompt for the next session.
- The orchestrator keeps the plan; a specialist keeps the implementation detail.

## Testing

- Run `scripts/agent/cargo.ps1 nextest run -p <crate>` on Windows, `cargo nextest run -p
  <crate>` elsewhere. Never `cargo test`.
- Run `scripts/agent/check.ps1 lint` or `scripts/hooks/run-checks lint` before a push.
- Run the workspace suite once before a push: `scripts/agent/cargo.ps1 nextest run --workspace` on Windows, `cargo nextest run --workspace` elsewhere.
- Never delete or weaken a test to go green.
- A server flow test uses the production systems and the public messages. A smoke test
  waits for a log line, not for a time.

## Windows

Native Windows cannot run `rustc-workspace-wrapper`, a POSIX script. Check the machine first, then use:

```powershell
scripts/agent/doctor.ps1
scripts/agent/cargo.ps1 --version
scripts/agent/cargo.ps1 nextest run -p mcrs
scripts/agent/check.ps1 lint
```

WSL2 with Ubuntu 24.04 is the closest to CI. Read `docs/project/windows.md`.

## Safety

- Never print or commit a token, a password or a `.env` file.
- Never run a destructive command on a path you did not create without asking.
- `git reset --hard`, `git clean` and a force push need the owner.
- A server run uses a scratch directory. Do not write into a user world.

## Definition of done

- The issue acceptance is observed, not assumed.
- The touched crates pass `nextest`; the workspace passes before a push.
- No new panic, lock, `dyn`, comment or hardcoded list violates `AGENTS.md`.
- The pull request is reviewed, green and merged through `pr-land`.
- The documentation and the decision record are updated when the change needs them.
