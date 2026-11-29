# Experiment goal

status: draft
run: week-1
base_branch: experiment/week-1
duration: 7d
max_workers: 3
max_ready: 5
max_cost_usd: 0
step_timeout: 3h
plan_interval: 6h
release_interval: 24h
audit_interval: 24h
owner: kollakek1

## Mission

Write one paragraph here. State the player-facing result that the server must reach by the
end of the week. Do not list tasks. The AI decides the tasks.

## Definition of done

Write the checks that an observer can run at the end. Each check names what to do and what
to see. A check is not "the code is clean"; it is a command, a server log line, a packet or
a result in the world.

- [ ] A vanilla client joins the server and sees the lobby.
- [ ] Two players queue and play one complete match.
- [ ] The result of the match is visible to both players.
- [ ] The server survives a restart and the result is still there.
- [ ] The touched crates pass their tests and the lint is green.
- [ ] The final release lists the commands and the evidence.

## Constraints

- All work stays on the experiment branch named above. The main branch is not written.
- One issue is one branch and one pull request. At most 1000 added lines and one crate
  group, unless the issue carries the matching label and the owner agreed in the issue.
- No new crate, dependency, protocol change or client change without the owner.
- The clean-room rules in docs/clean-room.md apply.
- The server is headless. The vanilla client is the observer.
- The stop switch is experiment/state/STOP.

## Non-goals

- A client, a renderer, a resource pack or a website.
- A production deployment, a public address or a paid service.
- A rewrite of an upstream crate unless the issue says so.

## Budget and stop

- Wall clock: the duration above, from the first start. The AI does not extend it.
- Workers: the number above at the same time.
- Cost: set max_cost_usd above, or EXPERIMENT_MAX_COST_USD in experiment/config.env.
  0 means no limit. The supervisor records the cost that each OpenCode step reports.
- A step that runs longer than three hours is stopped and counted as a failure.
- The owner can stop the run at any time with scripts/experiment/stop.sh.

## Notes for the AI

- Read this file at the start of every planning shift.
- When the goal is ambiguous, choose the smallest player-visible result, record the choice in
  docs/project/experiment/plan.md and continue.
- Do not ask the owner a question that the repository, the data pack or this goal can answer.
- When a decision needs the owner, label the issue blocked and continue with other work.
- The story is yours. The technical scope is not: it follows the roadmap and this goal.

## Example

The owner can replace this section with a concrete goal. A useful shape is:

~~~text
By night 7, a vanilla client joins a scratch server, walks in a lobby, opens a menu, queues
for one mode, plays a complete match against a second client, sees the result and returns to
the lobby. The server restarts, the leaderboard still shows the result, and the final release
contains the demo commands and the evidence.
~~~

Do not copy the example into the mission. Write the goal that this experiment must reach.
