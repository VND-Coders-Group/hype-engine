# 0001 - Project scope

- Status: accepted
- Date: 2026-11-28

## Context

This repository is a private fork of mcrs. The product is a server-side minigame project.
The work is done by AI agents with a human owner who reviews and merges.

## Decision

- The product is server only. Layers 1 to 5 of `AGENTS.md` are in scope; layers 6 and 7
  are upstream dependencies.
- Game rules live in the application layer and in data. An upstream crate changes only
  when the change is generic and an issue or a specification says so.
- A new crate or dependency needs an RFD.
- Agents run the full cycle: branch, commit, push, pull request, checks and merge through
  `scripts/agent/pr-land`. They never merge red and never push to `main` directly.
- The agent documentation and instructions are in English.
- One issue is one branch and one pull request. The review budget is 1000 added lines and
  one crate group.

## Consequences

- The client and rendering crates are not tested for a game change.
- A game rule that belongs upstream is either accepted upstream or kept in `src/` with a
  decision record.
- The owner remains the only person who can change the policy files without the `policy`
  label.

## Alternatives

- A separate crate per minigame. Rejected for now: it needs an RFD and a stable plugin
  point.
- A client-side minigame. Rejected: the product is server side.
- Direct pushes to `main`. Rejected: the review and `pr-land` gates are the safety net.
