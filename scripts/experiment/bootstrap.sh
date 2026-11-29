#!/bin/sh
set -eu

root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"

branch=$(git branch --show-current)
case "$branch" in
  experiment/*) ;;
  *)
    echo "bootstrap: switch to the experiment branch first, not $branch" >&2
    exit 1
    ;;
esac

if [ "$(id -u)" -eq 0 ] && [ -z "${SUDO_USER:-}" ] && [ "${HYPE_ALLOW_ROOT:-0}" != "1" ]; then
  echo "bootstrap: run it as the service user with sudo, not as root (set HYPE_ALLOW_ROOT=1 to override)" >&2
  exit 1
fi

user=${SUDO_USER:-$(id -un)}
home=$(getent passwd "$user" | cut -d: -f6)
if [ -z "$home" ]; then
  home=$HOME
fi
if [ "$(id -u)" -eq 0 ]; then
  sudo=
else
  sudo=sudo
fi

for command in python3 gh git opencode cargo; do
  if ! command -v "$command" >/dev/null 2>&1; then
    echo "bootstrap: $command is not on PATH; read docs/project/experiment/runbook.md" >&2
    exit 1
  fi
done

if ! cargo nextest --version >/dev/null 2>&1; then
  echo "bootstrap: cargo-nextest is not installed; run: cargo install cargo-nextest --locked" >&2
  exit 1
fi

if ! gh auth status >/dev/null 2>&1; then
  echo "bootstrap: gh is not authenticated" >&2
  exit 1
fi

if ! git config user.email >/dev/null 2>&1; then
  echo "bootstrap: set git user.name and user.email; see docs/project/experiment/runbook.md" >&2
  exit 1
fi

scripts/experiment/install-hooks.sh
python3 scripts/experiment/issues.py labels

if [ ! -f experiment/config.env ]; then
  cp scripts/experiment/config.example.env experiment/config.env
  chmod 600 experiment/config.env
  echo "bootstrap: created experiment/config.env; edit it for the VPS"
fi

unit=scripts/experiment/systemd/hype-autopilot.service
tmp=$(mktemp)
sed -e "s|__ROOT__|$root|g" -e "s|__USER__|$user|g" -e "s|__HOME__|$home|g" "$unit" > "$tmp"
$sudo install -m 644 "$tmp" /etc/systemd/system/hype-autopilot.service
rm -f "$tmp"
$sudo systemctl daemon-reload

cat <<EOF
bootstrap: installed

Next:
  1. edit experiment/goal.md and set status: ready
  2. scripts/experiment/start.sh
  3. scripts/experiment/status.sh
EOF
