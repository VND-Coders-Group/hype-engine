Ship issue #{{ISSUE}} from branch {{BRANCH}}.

Worktree: {{WORKTREE}}
Base: {{BASE}}
Reviewed head: {{HEAD}}
Brief: {{BRIEF}}
Report: {{REPORT}}
Run label: {{RUN_LABEL}}

Read the brief, the issue, the review and the worker report. You do not change code.

Steps:

1. Confirm the worktree is clean and HEAD is {{HEAD}}.
2. Run the local gate:
   - the Check commands of the issue for the touched crates;
   - cargo run -p xtask -- commit for the comment, parity and formatting checks.
   The full lint and the tests run in CI on the pull request; do not spend the worker time of
   this machine on scripts/hooks/run-checks lint. If the hosted run cannot start (a queued
   run with no runner, or a billing failure), run the full lint locally and say so in the
   report, because the merge waits for the hosted check.
   Record the exact commands and the actual output.
3. If a check fails, stop before the push. Write SHIP: blocked and the failing log in the
   report. Do not push a red branch.
4. Push the branch to origin.
5. Open a pull request to {{BASE}} with the labels agent, experiment and {{RUN_LABEL}}.
   The first line of the body is Refs #{{ISSUE}} because the base branch is not main.
   Use .github/pull_request_template.md and keep these sections:
   ## What and why
   ## Observable result
   ## How it was checked
   ## Models
   ## Agent report
   - Role and brief:
   - Branch: {{BRANCH}}
   - Commands run and actual output:
   - Tests:
   - Risk and rollback:
   The policy check requires the section ## Agent report, the words Commands run and the
   word Tests.
6. The owner has pre-approved large-change, multi-crate and policy. Add them when the issue
   scope needs them; a new crate or dependency cites its RFD/ADR. Do not add policy for the
   harness, the agents or the goal. Do not add a label that the issue does not support.
7. Get the head SHA of the pushed branch and run:
   python3 scripts/agent/pr-land <pr> <head-sha> --base {{BASE}}
   Do not run gh pr merge. Do not force-push. Do not push to main.
8. Write {{REPORT}} with:
   SHIP: merged|failed|blocked
   PR: #<number>
   HEAD: <sha>
   EXIT: <the pr-land exit code or 1>
   then the commands, the actual output and the failing check log.

If pr-land exits 4, 5, 6, 7, 8 or 9, the pull request stays open. Record the code and the
message. The supervisor sends the branch to a repair step.
