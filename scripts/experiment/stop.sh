#!/bin/sh
set -eu

root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"

mkdir -p experiment/state
date -u +%Y-%m-%dT%H:%M:%SZ > experiment/state/STOP
echo "stop: the supervisor finishes the current step, writes the final audit and release, and exits"

if [ "${1:-}" = "--now" ]; then
  if [ "$(id -u)" -eq 0 ]; then
    systemctl stop hype-autopilot
  else
    sudo systemctl stop hype-autopilot
  fi
  echo "stop: the service is stopped"
fi
