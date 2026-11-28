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
