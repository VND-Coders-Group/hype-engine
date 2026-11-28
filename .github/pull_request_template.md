Closes #

<!-- The first line names the issue: `Closes #N`, or `Refs #N` for a pull request into a
branch other than `main`, which closes nothing. The last pull request of a stack lists each
`Closes #N`. A change without an issue gets the label `no-issue`. -->

## What and why

<!-- What changes, and the problem it solves. -->

## Observable result

<!-- What a player, the client, a test or a number shows now. -->

## How it was checked

<!-- Commands you ran, for example `cargo nextest run -p <crate>`, `--profile full`, a client
run or a browser run. A test names the rule ID it checks. -->

## Models

<!-- The models you used and what each one did, for example
`Claude Opus 5.5 (Claude Code): code and tests`. Write "none" if you used no model. -->

## Agent report

<!-- For a pull request prepared by an agent. Delete this section for a human-only change. -->

- Role and brief:
- Branch: `agent/<issue>-<slug>`
- Commands run and actual output:
- Tests:
- Screenshots (client or render only):
- Risk and rollback:
- Merge: `python scripts/agent/pr-land <pr>` <!-- do not use gh pr merge -->

## Checklist

- [ ] I follow [CONTRIBUTING.md](../CONTRIBUTING.md): one issue, at most 1000 added lines, one crate group.
- [ ] Docs updated or not needed (`docs-site/`). A page whose `sources` you touched gets a warning in this PR.
- [ ] The branch is `agent/<issue>-<slug>` and the PR has the `agent` label.
- [ ] The merge goes through `scripts/agent/pr-land`, not `gh pr merge`.
- [ ] Clean-room: no names from the game's code in code, comments, tests or this PR (`docs/clean-room.md`).
