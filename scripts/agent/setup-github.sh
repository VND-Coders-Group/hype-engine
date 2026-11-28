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
