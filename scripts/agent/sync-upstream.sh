#!/bin/sh
set -eu

upstream=${UPSTREAM_REMOTE:-upstream}
url=https://github.com/andreypfau/mcrs

if ! git remote get-url "$upstream" >/dev/null 2>&1; then
  git remote add "$upstream" "$url"
fi

git fetch "$upstream" --prune
git switch main
git merge --no-edit "$upstream/main"

printf '%s\n' "Resolve the conflicts by docs/project/upstream.md, then run:"
printf '%s\n' "  scripts/agent/check.ps1 lint"
printf '%s\n' "  scripts/agent/cargo.ps1 nextest run --workspace"
