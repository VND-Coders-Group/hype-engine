---
description: Implement an issue end to end and verify it
agent: orchestrator
---
Implement $ARGUMENTS end to end.

Read the issue and docs/project/agent-guide.md. If the Decision or the specification is missing, stop and report what is needed.

Route the work to the specialist agents, one item per agent. Create the branch agent/<issue>-<slug> from origin/main. Keep the change to one crate group and under 1000 added lines.

Run the acceptance check, the touched-crate tests and the lint. Report the commands and their actual output. Do not merge.
