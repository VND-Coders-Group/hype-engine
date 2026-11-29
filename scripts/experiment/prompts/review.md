Review the branch and the diff of issue #{{ISSUE}} at {{HEAD}}.

Worktree: {{WORKTREE}}
Base: origin/{{BASE}}
Brief: {{BRIEF}}
Verdict file: {{REVIEW}}

Read the brief, the issue, the specification, the worker report and the diff. Follow
AGENTS.md, docs/project/agent-guide.md and docs/project/review-checklist.md.

You are read-only. Do not edit project files. The only file you write is {{REVIEW}}. Do not
run a mutating command. Do not push and do not write a pull request.

Check the diff against the issue, not against your taste. Look for:

- a panic, an unwrap or an out-of-bounds index;
- Arc, Rc, a lock, interior mutability, dyn or Any in new code;
- a comment outside examples;
- a dependency from a lower layer to a higher one;
- a hardcoded list that the data pack owns;
- an allocation or a structural change on a hot path;
- a duplicated fact between truth and a projection;
- a client type copied into a shared component;
- a test that cannot fail because of our code, or a test that was weakened;
- a diff outside the issue, over 1000 added lines or over one crate group;
- a secret, a token or a .env file.

Write {{REVIEW}} with exactly this shape:

VERDICT: pass
HEAD: {{HEAD}}
FINDINGS:
- none

or

VERDICT: findings
HEAD: {{HEAD}}
FINDINGS:
- [blocker|major|minor] path:line - the rule or reason - the smallest fix

A pass is a decision that the change can merge after the checks. A finding needs a concrete
fix. Do not approve or merge.
