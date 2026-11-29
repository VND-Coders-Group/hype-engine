#!/bin/sh
set -eu

repo=$(gh repo view --json nameWithOwner --jq .nameWithOwner)

label() {
  gh label create "$1" --repo "$repo" --color "$2" --description "$3" --force
}

label agent 1d76db "Work prepared by an AI agent"
label no-issue ededed "A small fix without an issue"
label large-change d93f0b "More than 1000 added lines, agreed in the issue"
label multi-crate fbca04 "More than one crate group, agreed in the issue"
label policy b60205 "A change to a policy file"
label needs-spec 5319e7 "The behaviour needs a specification first"
label blocked 000000 "Waiting on an owner decision or an external dependency"
label ready-to-merge 0e8a16 "Reviewed and green; pr-land may run"
label experiment 1d76db "Belongs to the autonomous week"
label experiment-dashboard 0e8a16 "The live dashboard of the autonomous run"
label exp-ready c2e0c6 "Ready for a worker"
label exp-active fbca04 "A worker owns this issue"
label exp-review d4c5f9 "The branch is under review"
label exp-ship f9d0c4 "Reviewed and waiting for pr-land"
label exp-blocked b60205 "Needs a decision, a split or a different approach"
label exp-done 0e8a16 "Merged and closed"
label run-week-1 c5def5 "The run week-1"
