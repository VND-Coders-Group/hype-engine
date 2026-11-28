---
description: Deliver the current branch through pull request, checks and pr-land
agent: shipper
subagent: true
---
Ship $ARGUMENTS.

Use docs/project/workflow.md. Confirm the branch is agent/<issue>-<slug> and the issue is linked. Run the acceptance check and the lint. Commit with a Conventional Commit message, push the branch, open a pull request with the agent label and the template, wait for the checks, then run python scripts/agent/pr-land <pr>.

Stop on a red check, an unresolved thread or a change outside the issue. Never run gh pr merge.
