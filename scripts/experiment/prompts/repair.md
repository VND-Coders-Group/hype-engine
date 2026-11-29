Repair issue #{{ISSUE}} on branch {{BRANCH}}.

Worktree: {{WORKTREE}}
Base: origin/{{BASE}}
Reason: {{FAILURE}}
Brief: {{BRIEF}}
Report: {{REPORT}}

Read the brief, the failure and the review. Fix only the cause. Do not expand the scope.
Do not rename or clean up. Follow AGENTS.md and the rules of the role.

Steps:

1. Reproduce the failure with the exact command from the brief.
2. Fix the cause.
3. Run the failing command and the checks of the issue. Record the output.
4. Commit once with a Conventional Commit message.
5. Write {{REPORT}} with the cause, the fix, the commands, the actual output and the next
   action.

Do not push. Do not open, merge or approve a pull request. Do not run pr-land. If the cause
is outside the issue, stop and write why.
