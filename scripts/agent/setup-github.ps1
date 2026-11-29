$ErrorActionPreference = "Stop"
$repo = gh repo view --json nameWithOwner --jq .nameWithOwner

function Set-Label {
  param([string]$Name, [string]$Color, [string]$Description)
  gh label create $Name --repo $repo --color $Color --description $Description --force
  if ($LASTEXITCODE -ne 0) { throw "gh label create $Name failed" }
}

Set-Label agent 1d76db "Work prepared by an AI agent"
Set-Label no-issue ededed "A small fix without an issue"
Set-Label large-change d93f0b "More than 1000 added lines, agreed in the issue"
Set-Label multi-crate fbca04 "More than one crate group, agreed in the issue"
Set-Label policy b60205 "A change to a policy file"
Set-Label needs-spec 5319e7 "The behaviour needs a specification first"
Set-Label blocked 000000 "Waiting on an owner decision or an external dependency"
Set-Label ready-to-merge 0e8a16 "Reviewed and green; pr-land may run"
Set-Label experiment 1d76db "Belongs to the autonomous week"
Set-Label experiment-dashboard 0e8a16 "The live dashboard of the autonomous run"
Set-Label exp-ready c2e0c6 "Ready for a worker"
Set-Label exp-active fbca04 "A worker owns this issue"
Set-Label exp-review d4c5f9 "The branch is under review"
Set-Label exp-ship f9d0c4 "Reviewed and waiting for pr-land"
Set-Label exp-blocked b60205 "Needs a decision, a split or a different approach"
Set-Label exp-done 0e8a16 "Merged and closed"
Set-Label run-week-1 c5def5 "The run week-1"
