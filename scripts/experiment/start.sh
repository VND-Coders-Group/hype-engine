#!/bin/sh
set -eu

root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"

if ! python3 scripts/experiment/autopilot.py --check; then
  echo "start: the doctor is not green; fix the items above" >&2
  exit 1
fi

if [ -f experiment/state/STOP ]; then
  rm -f experiment/state/STOP
  echo "start: removed the stop switch"
fi

if systemctl cat hype-autopilot >/dev/null 2>&1; then
  if [ "$(id -u)" -eq 0 ]; then
    systemctl start hype-autopilot
  else
    sudo systemctl start hype-autopilot
  fi
  echo "start: the service is up; scripts/experiment/status.sh"
else
  exec python3 scripts/experiment/autopilot.py
fi
