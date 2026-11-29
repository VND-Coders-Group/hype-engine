# 0002 - The autonomous week

- Status: accepted
- Date: 2026-11-29

## Context

The owner wants one experiment in which an AI runs the project for a week without a human in
the loop. The AI invents the creative direction, creates issues, writes code, reviews it,
opens pull requests, merges them through pr-land and publishes intermediate results as
releases. The runtime is OpenCode on a VPS.

The repository already has an agent pack, an issue template, a policy check, a review
workflow and pr-land. It does not have a scheduler, a queue, a worktree fleet, a release
cadence, a budget, a stop switch or a recovery path.

## Decision

- The experiment runs on the long-lived branch experiment/week-1. Pull requests target that
  branch. The main branch is not written.
- A deterministic supervisor owns the clock, the state, the budget and the worktrees. It
  calls short OpenCode sessions for planning, implementation, review, shipping, release
  notes and audit.
- The existing specialist agents implement one issue each. The new roles are autopilot,
  showrunner, release-manager and auditor.
- A new issue is a GitHub issue with the agent template. The ready queue is a label. The
  dependencies are issue numbers in the body.
- The only merge path is pr-land. The supervisor refuses main and the pre-push hook rejects
  a push to main and a non-fast-forward update.
- The nightly release is a GitHub pre-release with the story chapter, the merged work and
  the evidence. The final release is not a pre-release.
- The run is bounded by a wall-clock deadline, a worker count, a step timeout and a stop
  switch. It has no token budget of its own.
- The branch runs only the agent policy check on GitHub, because the full checks workflow
  targets main. The local checks and the AI review are the quality gate for the experiment.
  The final merge to main, if the owner makes one, runs the full checks.

## Consequences

- The main branch stays clean and the experiment can be discarded.
- The full Rust checks do not run on every experiment pull request. The supervisor runs the
  touched-crate tests and the lint on the VPS before it ships.
- The owner's GitHub account authors every commit, pull request and release. The token is
  the security boundary.
- A week of sessions costs real money. The owner sets a provider budget before the start.
- The policy check still enforces the review budget, the crate groups, the protected paths
  and the agent report on every experiment pull request.

## Alternatives

- A single long OpenCode session. Rejected: its context passes the limit, a restart loses
  the work and one failure stops the loop.
- A GitHub Actions loop. Rejected: the owner wants OpenCode on a VPS, and the loop needs a
  long-lived process with worktrees and a wall clock.
- Direct work on main. Rejected: the experiment must not risk the product branch.
- A new crate for the harness. Rejected: the harness is scripts and documentation. A new
  crate would need an RFD and would add a dependency to the product.
