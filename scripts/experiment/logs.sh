#!/bin/sh
set -eu

root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"

if command -v journalctl >/dev/null 2>&1; then
  exec journalctl -u hype-autopilot -f
fi

exec tail -f experiment/logs/autopilot.log
