# Runbook

How to run the autonomous week on a VPS, watch it and stop it.

## Owner mandate

The AI decides the design, the crate layout, the dependencies, the specifications, the RFDs,
the ADRs and the release. It records each decision and continues; it does not wait for
approval. The owner adds or removes features under Live requests in the goal. The safety
rails are the experiment branch, the protected harness, the clean-room, secret handling and
the stop switch.

## The machine

The Rust workspace is large. Three concurrent workers with a warm target directory fit on:

- 8 vCPU, 32 GB RAM, 150 GB SSD, Ubuntu 24.04.
- 16 GB RAM works with 16 GB of swap and two workers. Builds are slower.
- The target directory can pass 60 GB. Keep at least 40 GB free.
- A public IPv4 address is not needed for the experiment. The owner connects through an SSH
  tunnel or a private network.

The supervisor runs on Linux. It uses Python 3.11 or newer and only the standard library.

## Prepare the host

~~~sh
sudo apt update
sudo apt install -y build-essential pkg-config libssl-dev git curl jq python3
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
. "$HOME/.cargo/env"
cargo install cargo-nextest --locked
curl -fsSL https://opencode.ai/install | bash
~~~

Install the GitHub CLI from https://cli.github.com if the distribution does not ship it.
The bootstrap checks for it.

Install the GitHub CLI and authenticate it with a token that can read and write this
repository. Use a dedicated token for the experiment. Do not put the token in a tracked
file.

~~~sh
gh auth login
opencode auth login

login=$(gh api user --jq .login)
id=$(gh api user --jq .id)
git config user.name "$login"
git config user.email "$id+$login@users.noreply.github.com"
~~~

Set EXPERIMENT_MODEL in experiment/config.env to the model you authenticated.

## Clone the experiment branch

~~~sh
git clone https://github.com/VND-Coders-Group/hype-engine.git
cd hype-engine
git switch experiment/week-1
cp scripts/experiment/config.example.env experiment/config.env
sudo mkdir -p /srv/hype-engine-worktrees
sudo chown "$USER" /srv/hype-engine-worktrees
~~~

Edit experiment/goal.md. Set status: ready when the mission and the definition of done are
final. The supervisor refuses a draft goal.

## Install

~~~sh
scripts/experiment/doctor.py
scripts/experiment/bootstrap.sh
~~~

The bootstrap script:

- creates the labels and the dashboard issue;
- installs the pre-push hook in the main checkout;
- installs the systemd unit;
- prints the next command.

It does not start the run. That is deliberate.

## Start

~~~sh
sudo systemctl enable --now hype-autopilot
scripts/experiment/status.sh
~~~

The first start creates the run state, the baseline release and the first planning shift. The
first issues appear in a few minutes. The baseline release documents the goal before any
product code exists.

## Watch

- The dashboard issue has the live counts, the active workers and the last events.
- Each night has a pre-release with the story chapter and the merged work.
- experiment/logs/ has one log for each OpenCode step.
- journalctl -u hype-autopilot -f has the supervisor log.

The dashboard is updated every ten minutes and after each state change.

## Key rotation

Replace OPENCODE_API_KEY in experiment/config.env. The supervisor reloads that file before
each step, so the next model call uses the new key and a running run does not need a
restart. The key is not in git.

## New requests

Edit experiment/goal.md as the hype user. Add a heading `### Request: <title>` and the
player-visible result. The supervisor commits the goal and the next planning shift creates
the issue. You can also open a GitHub issue with the agent template and the experiment, run
and ready labels.

## Stop

~~~sh
scripts/experiment/stop.sh
~~~

The supervisor finishes the current step, writes the final audit and the final release, and
exits. \`systemctl stop\` and \`systemctl restart\` do the same: the supervisor reads SIGTERM as
the end of the run, not as a pause. To pause it without ending the run, kill the cgroup and
start it again:

~~~sh
sudo systemctl kill -s SIGKILL --kill-whom=all hype-autopilot
sudo systemctl start hype-autopilot
~~~

The state survives both. On the next start the supervisor reconciles the worktrees, the
branches and the open pull requests before it dispatches new work; a job that did not
survive the kill is cleared and retried.

## Recover

The supervisor starts with a reconciliation pass:

- a worktree with uncommitted changes goes to a repair step;
- a branch with commits and no pull request goes to ship;
- an open pull request with a red check goes to repair;
- an open pull request with a pass review goes back to pr-land;
- a merged pull request closes its issue and removes the worktree;
- an orphaned issue goes back to ready.

If the supervisor cannot reconcile an item after three attempts, it adds the blocked label
and writes the reason in the dashboard. The next planning shift decides what to do.

## Disk

The build cache is the largest thing on the machine. \`target/debug/build\` grows with every
feature set that the workers and the lint build, and it reached 25 GB once and filled the
disk. \`hype-disk-guard.timer\` runs every ten minutes: below 8 GB free, and with no cargo or
rustc running, it deletes \`target/debug/incremental\` and the oldest \`target/debug/build\`
entries until 16 GB are free. It logs to \`journalctl -t hype-disk-guard\`. The dependencies
in \`target/debug/deps\` stay, so a rebuilt crate is slow, not lost.

## Labels

| Label | Meaning |
| - | - |
| experiment | Belongs to the run. |
| experiment-dashboard | The pinned dashboard issue. |
| exp-ready | Ready for a worker. |
| exp-active | A worker owns it. |
| exp-review | The branch is under review. |
| exp-ship | Reviewed and waiting for pr-land. |
| exp-blocked | Needs a technical decision or a split. |
| exp-done | Merged and closed. |
| role-<name> | The specialist that owns the implementation. |

## Budget

The supervisor limits the number of concurrent workers, the length of one step, the planning
interval and the release and audit intervals. It records the cost and the token count that
each OpenCode step reports and stops at max_cost_usd when the goal sets one. Set a monthly
budget and an alert on the provider account before the run. If the provider stops answering,
the supervisor retries with a backoff and keeps the state.

A week with three workers, a planning shift every six hours, one release and one audit a day
is roughly 60 to 100 OpenCode sessions. The actual cost depends on the model and the size of
the repository context.

## Security

- Use a dedicated GitHub token for the experiment. Give it access to this repository only.
- Do not give the VPS a token for another organization.
- The pre-push hook and the branch checks are guards, not a sandbox. The agent can still run
  a command that the permissions allow. Read the permissions in .opencode/agents.
- The repository is private. Keep the dashboard and the releases free of secrets.
- The supervisor writes logs that can contain file contents and prompts. Treat
  experiment/logs as sensitive and do not commit it.

## Troubleshooting

| Symptom | Check |
| - | - |
| The service exits at once | journalctl -u hype-autopilot -n 100; the goal status and the environment file. |
| No issues appear | The planning log; gh auth status; the autopilot output. |
| A worker runs forever | The step timeout in the config; experiment/state/jobs/<issue>/; the OpenCode log. |
| pr-land exits 4 | The checks reported on the pull request; the failing job log. |
| pr-land exits 7 | The unresolved threads; the review comment. |
| The disk is full | git worktree list; scripts/agent/worktree-gc --apply; cargo clean in the main checkout. |
| The model is rate limited | Wait for the reset; the supervisor backs off. Do not restart in a loop. |
