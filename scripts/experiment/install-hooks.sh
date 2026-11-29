#!/bin/sh
set -eu

root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"

gitdir=$(git rev-parse --git-common-dir)
case "$gitdir" in
  /*) ;;
  [A-Za-z]:/*) ;;
  *) gitdir="$root/$gitdir" ;;
esac
if command -v cygpath >/dev/null 2>&1; then
  gitdir=$(cygpath -u "$gitdir")
fi

cp scripts/experiment/hooks/pre-push "$gitdir/hooks/pre-push"
chmod 755 "$gitdir/hooks/pre-push"
echo "installed the pre-push hook in $gitdir/hooks/pre-push"
