# Workflow

One issue, one branch, one pull request. The full cycle is:

```
issue -> brief -> branch -> implement -> test -> review -> PR -> checks -> pr-land -> cleanup
```

## 1. Read the issue

```sh
gh issue view <issue>
```

The issue has a Goal, a Decision, an Observable result, Not in scope and a Check. A new
behaviour also needs a specification in `docs/spec/`. If a field is empty, ask before you
write code.

## 2. Write the brief

Copy `docs/project/task-brief.md` and fill it. The brief is what a specialist agent gets;
it is not a second issue.

## 3. Create the branch

```sh
git fetch origin
git switch -c agent/<issue>-<slug> origin/main
```

For a long task use a worktree:

```sh
git worktree add ../hype-engine-<issue> -b agent/<issue>-<slug> origin/main
```

## 4. Implement

- Use the `minigame-server` agent for gameplay and `content-data` for data.
- Use `ecs-engine` for a plugin or a system, `commands` for a command, `inventory` for a
  menu, `vanilla` for a removable behaviour.
- Do not give two agents the same files.
- Keep the diff in one crate group and under 1000 added lines. Split a larger change in
  the issue before you start.

## 5. Test

```sh
scripts/agent/cargo.ps1 nextest run -p <crate>
scripts/agent/cargo.ps1 nextest run -p <crate> --profile full
scripts/agent/check.ps1 lint
scripts/server-smoke.sh
```

Run the workspace suite once before a push:

```sh
scripts/agent/cargo.ps1 nextest run --workspace
```

## 6. Review

```
/review <branch or diff>
```

The reviewer is read-only and reports findings in severity order. Fix the findings or
answer them. Do not merge with an unresolved thread.

## 7. Open the pull request

```sh
git push -u origin agent/<issue>-<slug>
gh pr create --base main --label agent --fill
```

Edit the body to follow `.github/pull_request_template.md`. The first line is
`Closes #<issue>` for a pull request into `main`, or `Refs #<issue>` for a stack.

## 8. Wait and merge

```sh
gh pr checks --watch
python scripts/agent/pr-land <pr> [<reviewed head sha>]
```

`pr-land` approves waiting runs only for the head it was given, updates a branch that is
behind, waits for the required checks and the review bot, requires zero unresolved
threads, and squash merges. It never merges red.

## 9. Clean up

```sh
git switch main
git pull --ff-only origin main
git branch -d agent/<issue>-<slug>
git worktree remove ../hype-engine-<issue>
```

## Failure handling

- A failed check is a result. Read the log, fix the cause, rerun.
- A conflict with `main` is resolved by a rebase, not by a force push.
- A flaky test is a bug in the test or in the code. Do not retry to green.
- If `pr-land` stops with a code, read the code in `scripts/agent/pr-land` and follow it.

## Labels

| Label | Meaning |
| - | - |
| `agent` | The pull request was prepared by an agent. Required for the agent policy. |
| `no-issue` | A small fix without an issue. |
| `large-change` | More than 1000 added lines, agreed in the issue. |
| `multi-crate` | More than one crate group, agreed in the issue. |
| `policy` | A change to `.github/`, `xtask/`, `.config/`, `clippy.toml` or `AGENTS.md`. |
| `needs-spec` | The behaviour needs a specification before code. |
| `blocked` | Waiting on an owner decision or an external dependency. |
| `ready-to-merge` | Reviewed and green; `pr-land` may run. |
