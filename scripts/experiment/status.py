#!/usr/bin/env python3
"""Print the state of the autonomous week."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

import harness as h
import issues


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--live", action="store_true", help="query the open issues")
    args = parser.parse_args(argv)
    cfg = h.config()
    state = h.load_state()
    if not state:
        print("the run has not started")
        return 1
    deadline = h.parse_time(state["deadline_at"])
    left = h.human_duration(deadline - h.utcnow())
    summary: dict[str, Any] = {
        "run": state.get("run"),
        "base_branch": state.get("base_branch"),
        "started_at": state.get("started_at"),
        "deadline_at": state.get("deadline_at"),
        "remaining": left,
        "finished": state.get("finished"),
        "stop_reason": state.get("stop_reason"),
        "usage": h.usage_summary(cfg, state),
        "active": state.get("active", {}),
        "last_plan_at": state.get("last_plan_at"),
        "last_release_at": state.get("last_release_at"),
        "last_audit_at": state.get("last_audit_at"),
        "events": state.get("events", [])[-5:],
    }
    if args.live:
        items = issues.open_issues(cfg)
        summary["counts"] = {
            label: sum(1 for item in items if label in item["labels"])
            for label in ("exp-ready", "exp-active", "exp-blocked", "exp-done")
        }
    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0
    print(f"run: {summary['run']} on {summary['base_branch']}")
    print(f"status: {'finished' if summary['finished'] else 'running'} ({left} left)")
    print(f"usage: {summary['usage']}")
    print(f"last plan: {summary['last_plan_at']}")
    print(f"last release: {summary['last_release_at']}")
    print(f"last audit: {summary['last_audit_at']}")
    active = summary["active"]
    if active:
        print("active:")
        for number, entry in sorted(active.items(), key=lambda pair: int(pair[0])):
            print(f"  #{number} {entry.get('stage')} {entry.get('title')}")
    else:
        print("active: none")
    if args.live:
        print("counts: " + ", ".join(f"{key}={value}" for key, value in summary["counts"].items()))
    if summary["events"]:
        print("last events:")
        for event in summary["events"]:
            print(f"  {event.get('at')} {event.get('kind')}: {event.get('message')}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
