---
description: Choose and run the smallest high-value test set for a change
agent: tests
subagent: true
---
Test $ARGUMENTS.

Load efficient-testing. Pick the smallest set of tests that can fail because of the change. Run cargo nextest for the touched crates. Report the exact commands and their actual output, and any test that should be added or removed. Do not weaken a test.
