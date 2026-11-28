---
description: Sync this fork with upstream mcrs and run the checks
agent: upstream-sync
subagent: true
---
Sync $ARGUMENTS with upstream mcrs.

Use docs/project/upstream.md. Add the upstream remote if it is missing, fetch it, merge it into main, resolve the conflicts by the rules in that file, and run the lint and the workspace tests. Report every conflict and the commands. Do not force-push.
