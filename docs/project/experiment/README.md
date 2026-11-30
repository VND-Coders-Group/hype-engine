# The autonomous week

This directory describes a one-week experiment: an AI runs a full game project on a VPS
without a human in the loop. It plans a story, writes issues, implements them in parallel,
reviews the changes, opens pull requests, merges them through pr-land and publishes nightly
releases. The owner writes one goal and watches. The AI makes every decision; the owner's
only interventions are feature additions or removals.

The experiment runs on a long-lived branch. The main branch is not written. The decision is
recorded in docs/project/decisions/0002-autonomous-week.md.

## The contract

- experiment/goal.md is the only input the owner writes. It has a status line, a mission, a
  definition of done, constraints, non-goals and a duration.
- The owner pre-approves every new crate, dependency, RFD, ADR, specification and save
  format. The AI records the decision and proceeds; it does not wait for approval.
- The owner can add a request under Live requests in experiment/goal.md. The autopilot turns
  it into an issue at the next planning shift; a request is not silently dropped.
- The run starts when the status is ready. It stops at the end of the duration, on the stop
  switch, or when the supervisor cannot continue.
- The output is the experiment branch, one dashboard issue and a release for each night.
- The owner can stop the run at any time. Nothing in the loop needs the owner to continue.

## The loop

~~~text
goal.md
   |
   v
autopilot.py  (clock, state, budget, worktrees, subprocesses)
   |
   |-- plan shift ------> autopilot + showrunner -> docs/project/experiment/plan.md
   |                                             -> GitHub issues with the agent template
   |
   |-- workers (N) -----> specialist agents in one worktree each
   |                       implement, test, commit, never push
   |
   |-- review ----------> reviewer, a new session, read-only, verdict in review.md
   |
   |-- ship ------------> shipper -> local checks -> push -> pull request
   |                                  -> pr-land -> experiment branch
   |
   |-- every night -----> release-manager -> GitHub pre-release with notes
   |
   |-- every day -------> auditor -> evidence, drift, policy, goal progress
   v
dashboard issue + releases + experiment branch
~~~

The supervisor is deterministic. It owns time, concurrency, the worktrees and the state
machine. It never writes product code. The agents own the content: what to build, how to
build it, whether it is good, and what the release says.

A session is short by design. Each step starts a new OpenCode session with one brief. A
failure is a report, not a reason to continue a long context.

## Roles

| Agent | Mode | Job |
| - | - | - |
| autopilot | primary | One planning shift: read the state, refine the plan, create or re-scope issues, handle blocked work. |
| showrunner | subagent | The story: the world, the hub, the modes, the nightly chapters, the names and the player-facing text. |
| <specialist> | all | Implement one issue in one worktree. The existing specialist pack. |
| reviewer | all | Read the diff against the issue and the rules. A verdict, not a fix. |
| shipper | all | Local checks, push, pull request, pr-land. The only role that pushes. |
| release-manager | all | Write the release notes from the merged work and the story. Does not publish. |
| auditor | all | Daily evidence: goal progress, test honesty, policy, drift. |

The supervisor publishes the release and updates the dashboard. The agents write files; the
supervisor acts on GitHub with the scripts in scripts/experiment.

## Gates

An issue reaches a worker only when all of these hold:

- it carries the experiment label and the ready label;
- its Decision is settled and not "TBD";
- its Specification is a file in the tree, or the issue is the specification itself;
- every issue it depends on is closed;
- its area does not overlap an area that a worker already owns;
- the ready queue is below the configured maximum.

A branch reaches a pull request only when all of these hold:

- the worker committed and left a clean worktree;
- the reviewer wrote a pass verdict for that commit;
- the local test of the touched crates and the lint passed;
- the diff stays within the issue, 1000 added lines and one crate group.

A pull request merges only through pr-land. pr-land waits for the checks that GitHub reports,
for the reviewed head and for zero unresolved threads. It never merges red.

## Files

| Path | Owner | Meaning |
| - | - | - |
| experiment/goal.md | owner | The mission and the rules of the run. |
| docs/project/experiment/season.md | showrunner | The story and the nightly chapters. |
| docs/project/experiment/plan.md | autopilot | The live plan, the decisions and the risks. |
| docs/project/experiment/acceptance.md | auditor | The evidence for the definition of done. |
| experiment/state/ | supervisor | Run state, jobs, reports and logs. Ignored by git. |
| experiment/logs/ | supervisor | One log for each OpenCode step. Ignored by git. |

## The story

The showrunner invents the creative direction: the world the server presents, the hub, the
name of the season, the modes, the map themes, the progression and one chapter for each
night. The story is player-facing. It never changes the technical scope, the layer rules or
the clean-room rules.

Each nightly release carries one chapter, the work that shipped and the chapter that comes
next. The final release carries the retrospective and the demo.

## Safety

- The experiment branch is the only base for a pull request. The supervisor refuses main.
- A pre-push hook rejects a push to main and a non-fast-forward update.
- A worker issue does not change the harness, the agents or the goal. The supervisor blocks a
  diff that touches them unless the issue carries the policy label. The policy label is also
  the pre-approved token for a new crate or dependency that cites its RFD/ADR.
- The shipper is the only role with git push. The implementers deny it.
- The autopilot and the shipper deny gh pr merge. pr-land is the only merge path.
- The supervisor stops a step that runs longer than the step timeout in the goal. The
  template uses three hours, which covers a cold build of the workspace.
- A failed issue gets at most three attempts. Then it is blocked and the next planning shift
  decides: retry, split, re-scope or close.
- The run stops at the deadline even when the queue is full.

## Cost

The run is bounded by the number of workers, the step timeout, the planning interval and the
release and audit intervals. The supervisor also records the cost and the token count that
each OpenCode step reports. Set max_cost_usd in the goal, or EXPERIMENT_MAX_COST_USD in the
config, to stop at a ceiling. A provider that reports no cost is bounded by the step and
worker limits only, so set a budget on the provider account. A rough estimate for a week is
in the runbook.

## Start here

1. Read experiment/goal.md and fill it. Set the status to ready.
2. Read docs/project/experiment/runbook.md and prepare the VPS.
3. Run scripts/experiment/doctor.py.
4. Run scripts/experiment/bootstrap.sh and start the service.
5. Watch the dashboard issue and the nightly releases.

CI probe line two.
