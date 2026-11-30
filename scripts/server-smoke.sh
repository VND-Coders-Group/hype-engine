#!/bin/sh
set -eu

root=$(cd "$(dirname "$0")/.." && pwd)
scratch=$(mktemp -d "${TMPDIR:-/tmp}/mcrs-server-smoke.XXXXXX")
log=$scratch/server.log
pid=

cleanup() {
    if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
        kill -TERM "$pid" 2>/dev/null || true
        wait "$pid" 2>/dev/null || true
    fi
    rm -rf "$scratch"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'exit 129' HUP

show_log() {
    printf '%s\n' "--- end of the server log ---" >&2
    tail -n 40 "$log" >&2 2>/dev/null || true
}

if ! command -v python3 >/dev/null 2>&1; then
    printf '%s\n' "python3 is needed to find a free port" >&2
    exit 1
fi

port=$(python3 -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1]); s.close()')

if ! cargo build --manifest-path "$root/Cargo.toml" --release --locked -p mcrs; then
    printf '%s\n' "the server did not build" >&2
    exit 1
fi

target=$(cargo metadata --manifest-path "$root/Cargo.toml" --format-version 1 --no-deps --locked | python3 -c 'import json, sys; print(json.load(sys.stdin)["target_directory"])')
bin=$target/release/mcrs

(
    cd "$scratch"
    BEVY_ASSET_ROOT=$root
    MCRS_PORT=$port
    MCRS_LAN_ANNOUNCE=false
    MCRS_ENABLE_STATUS=false
    export BEVY_ASSET_ROOT MCRS_PORT MCRS_LAN_ANNOUNCE MCRS_ENABLE_STATUS
    exec "$bin" "$scratch"
) >"$log" 2>&1 &
pid=$!

attempt=0
attempts=600
while [ "$attempt" -lt "$attempts" ]; do
    if grep -q 'dimension list' "$log" 2>/dev/null; then
        break
    fi
    if ! kill -0 "$pid" 2>/dev/null; then
        if wait "$pid"; then status=0; else status=$?; fi
        printf 'the server exited with status %s before the dimension list\n' "$status" >&2
        show_log
        exit 1
    fi
    sleep 0.2
    attempt=$((attempt + 1))
done

if [ "$attempt" -ge "$attempts" ]; then
    printf '%s\n' "the server did not log the dimension list" >&2
    show_log
    exit 1
fi

if ! kill -0 "$pid" 2>/dev/null; then
    if wait "$pid"; then status=0; else status=$?; fi
    printf 'the server exited with status %s after the dimension list\n' "$status" >&2
    show_log
    exit 1
fi

kill -TERM "$pid" 2>/dev/null || true
if wait "$pid"; then status=0; else status=$?; fi

line=$(grep 'dimension list' "$log" | head -n 1)
printf '%s\n' "$line"
printf 'server exit status %s\n' "$status"

if [ "$status" -ne 0 ]; then
    show_log
    exit 1
fi
