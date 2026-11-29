Audit the autonomous week {{RUN}} at the deadline {{DEADLINE}}.

Base: {{BASE}}
Brief: {{BRIEF}}
Audit file: {{AUDIT}}

Read the goal, the definition of done, docs/project/experiment/plan.md,
docs/project/experiment/acceptance.md, the open and merged issues, the recent pull requests
and the recent test output.

Check:

1. Goal progress. For each item of the definition of done, state observed, not observed or
   unknown, with the command and the result.
2. Test honesty. Sample the tests added in this run. Can each test fail because of our code?
   Was a test deleted or weakened?
3. Policy. Look for a comment outside examples, an unwrap or a panic, Arc or a lock or dyn
   in new code, a hardcoded list, a protected file, or a change outside the issue.
4. The server. If the repository has a smoke script, run it with a scratch directory and
   stop it. If it does not, say so.
5. The queue. List a stale issue, a blocked issue and an open pull request that needs a
   decision.

Write {{AUDIT}} with:

## Verdict

On track, at risk or off track. One paragraph.

## Evidence

A table: check, command, observed, date.

## Findings

In severity order, with a path and a line when possible.

## Recommendations

The smallest next actions. At most five.

Update docs/project/experiment/acceptance.md with observed evidence only. Do not edit code.
Do not push. Do not merge.
