$ErrorActionPreference = "Stop"
$upstream = if ($env:UPSTREAM_REMOTE) { $env:UPSTREAM_REMOTE } else { "upstream" }
$url = "https://github.com/andreypfau/mcrs"

git remote get-url $upstream 2>$null
if ($LASTEXITCODE -ne 0) {
  git remote add $upstream $url
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

git fetch $upstream --prune
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
git switch main
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
git merge --no-edit "$upstream/main"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Output "Resolve the conflicts by docs/project/upstream.md, then run:"
Write-Output "  scripts/agent/check.ps1 lint"
Write-Output "  scripts/agent/cargo.ps1 nextest run --workspace"
