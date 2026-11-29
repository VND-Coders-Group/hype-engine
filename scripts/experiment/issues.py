#!/usr/bin/env python3
"""The GitHub issue queue of the autonomous week.

An issue is the contract between the autopilot and one worker. This module
renders the agent issue template, validates it, creates it and moves it through
the labels. The supervisor never edits an issue body by hand.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import harness as h

ROLES = (
    "minigame-server",
    "content-data",
    "ecs-engine",
    "commands",
    "inventory",
    "vanilla",
    "tests",
    "docs",
    "spec-author",
)
KINDS = ("spec", "implementation", "docs", "ops")
STAGES = ("exp-ready", "exp-active", "exp-review", "exp-ship", "exp-blocked", "exp-done")

LABELS = {
    "agent": ("1d76db", "Work prepared by an AI agent"),
    "no-issue": ("ededed", "A small fix without an issue"),
    "large-change": ("d93f0b", "More than 1000 added lines, agreed in the issue"),
    "multi-crate": ("fbca04", "More than one crate group, agreed in the issue"),
    "policy": ("b60205", "A change to a policy file"),
    "needs-spec": ("5319e7", "The behaviour needs a specification first"),
    "ready-to-merge": ("0e8a16", "Reviewed and green; pr-land may run"),
    "experiment": ("1d76db", "Belongs to the autonomous week"),
    "experiment-dashboard": ("0e8a16", "The live dashboard of the run"),
    "exp-ready": ("c2e0c6", "Ready for a worker"),
    "exp-active": ("fbca04", "A worker owns this issue"),
    "exp-review": ("d4c5f9", "The branch is under review"),
    "exp-ship": ("f9d0c4", "Reviewed and waiting for pr-land"),
    "exp-blocked": ("b60205", "Needs a decision, a split or a different approach"),
    "exp-done": ("0e8a16", "Merged and closed"),
    "kind-spec": ("5319e7", "Writes a specification"),
    "kind-implementation": ("0052cc", "Writes product code"),
    "kind-docs": ("0075ca", "Writes documentation"),
    "kind-ops": ("006b75", "Server operations, a smoke test or a demo"),
    "blocked": ("000000", "Waiting on a decision or an external dependency"),
}

SIZE_LIMIT = 1000


def ensure_labels(cfg: h.Config) -> None:
    labels = dict(LABELS)
    labels[cfg.run_label] = ("c5def5", f"The run {cfg.run}")
    for role in ROLES:
        labels[f"role-{role}"] = ("d4c5f9", f"The {role} role owns the implementation")
    for name, (color, description) in labels.items():
        h.run(
            ["gh", "label", "create", name, "--color", color, "--description", description, "--force"],
            check=False,
        )


def spec_ready(path: Path) -> bool:
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    if re.search(
        r"(?im)^\s*(?:[-*]\s*)?\*{0,2}Provenance:\*{0,2}\s*source_suggested\b",
        text,
    ):
        return False
    match = re.search(
        r"^##\s+(?:\d+\.\s*)?Unresolved\s*\n+(.*?)(?=^## |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    if not match:
        return True
    body = re.sub(r"[-*\s`]+", "", match.group(1)).lower().rstrip(".:;,!?")
    return body in ("", "none")


def _as_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str):
        return [line.strip("-* ").strip() for line in value.splitlines() if line.strip("-* ").strip()]
    return []


def render_body(data: dict[str, Any]) -> str:
    def bullets(items: list[str]) -> str:
        return "\n".join(f"- {item}" for item in items) if items else "- none"

    checks = _as_list(data.get("check"))
    depends = data.get("depends_on") or []
    depends_text = ", ".join(f"#{number}" for number in depends) if depends else "none"
    return f"""### Goal

{str(data.get("goal", "")).strip()}

### Context

{str(data.get("context", "")).strip()}

### Decision

{str(data.get("decision", "")).strip()}

### Scope

{bullets(_as_list(data.get("scope")))}

### Not in scope

{bullets(_as_list(data.get("non_goals")) or ["nothing to exclude"])}

### Acceptance

{bullets(_as_list(data.get("acceptance")))}

### Check

~~~text
{chr(10).join(checks) if checks else "none"}
~~~

### Specification

{str(data.get("specification", "")).strip()}

### Agent role

{str(data.get("role", "")).strip()}

### Kind

{str(data.get("kind", "")).strip()}

### Area

{str(data.get("area", "")).strip()}

### Depends on

{depends_text}

### Risk and rollback

{str(data.get("risk", "")).strip()}
"""


def parse_body(body: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {}
    current = None
    for line in (body or "").splitlines():
        match = re.match(r"^###\s+(.+?)\s*$", line)
        if match:
            current = match.group(1).strip().lower()
            sections[current] = []
            continue
        if current is not None:
            sections[current].append(line)
    return {name: "\n".join(lines).strip() for name, lines in sections.items()}


def issue_labels(value: dict[str, Any]) -> list[str]:
    labels = value.get("labels") or []
    return [label.get("name", "") for label in labels if isinstance(label, dict)]


def parse_issue(value: dict[str, Any]) -> dict[str, Any]:
    sections = parse_body(value.get("body", ""))
    depends = []
    for number in re.findall(r"#(\d+)", sections.get("depends on", "")):
        depends.append(int(number))
    return {
        "number": value.get("number"),
        "title": value.get("title", ""),
        "url": value.get("url", ""),
        "labels": issue_labels(value),
        "state": value.get("state", "OPEN"),
        "goal": sections.get("goal", ""),
        "context": sections.get("context", ""),
        "decision": sections.get("decision", ""),
        "scope": sections.get("scope", ""),
        "acceptance": sections.get("acceptance", ""),
        "check": sections.get("check", ""),
        "specification": sections.get("specification", ""),
        "role": sections.get("agent role", ""),
        "kind": sections.get("kind", ""),
        "area": sections.get("area", ""),
        "depends_on": depends,
        "risk": sections.get("risk and rollback", ""),
        "body": value.get("body", ""),
    }


def validate(data: dict[str, Any], cfg: h.Config) -> None:
    errors = []
    title = str(data.get("title", "")).strip()
    if not title:
        errors.append("title is empty")
    if title and not title.startswith("[agent]"):
        errors.append("title must start with [agent]")
    role = str(data.get("role", "")).strip()
    if role not in ROLES:
        errors.append(f"role must be one of {', '.join(ROLES)}")
    kind = str(data.get("kind", "")).strip()
    if kind not in KINDS:
        errors.append(f"kind must be one of {', '.join(KINDS)}")
    area = str(data.get("area", "")).strip()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,31}", area):
        errors.append("area must be 2 to 32 lowercase letters, digits or hyphens")
    for field in ("goal", "decision", "risk"):
        value = str(data.get(field, "")).strip()
        if len(value) < 8 or value.lower() in ("tbd", "none", "todo"):
            errors.append(f"{field} is not settled")
    if not _as_list(data.get("scope")):
        errors.append("scope is empty")
    if not _as_list(data.get("acceptance")):
        errors.append("acceptance is empty")
    if not _as_list(data.get("check")):
        errors.append("check is empty")
    specification = str(data.get("specification", "")).strip()
    if kind == "implementation":
        if not specification.startswith("docs/spec/"):
            errors.append("an implementation issue needs a path under docs/spec/")
        elif not (h.ROOT / specification).exists():
            errors.append(f"the specification {specification} does not exist in the tree")
        elif not spec_ready(h.ROOT / specification):
            errors.append(f"the specification {specification} has open questions")
    elif kind == "spec":
        if specification.lower() not in ("this issue writes it", "this issue writes the specification"):
            errors.append("a spec issue must say: this issue writes the specification")
    else:
        if specification and specification.lower() not in ("none needed", "none"):
            if not (h.ROOT / specification).exists():
                errors.append(f"the specification {specification} does not exist in the tree")
    depends = data.get("depends_on") or []
    if not isinstance(depends, list) or any(not isinstance(number, int) for number in depends):
        errors.append("depends_on must be a list of issue numbers")
    if errors:
        raise ValueError("; ".join(errors))


def create(data: dict[str, Any], cfg: h.Config, dry_run: bool = False) -> int | None:
    validate(data, cfg)
    body = render_body(data)
    role = str(data["role"]).strip()
    kind = str(data["kind"]).strip()
    labels = ["agent", "experiment", cfg.run_label, f"role-{role}", f"kind-{kind}", "exp-ready"]
    path = h.STATE / "issues" / (h.slug(str(data["title"])) + ".md")
    h.atomic_write(path, body)
    if dry_run:
        print(json.dumps({"title": data["title"], "labels": labels, "body": body}, indent=2))
        return None
    command = ["gh", "issue", "create", "--title", str(data["title"]).strip(), "--body-file", str(path)]
    for label in labels:
        command += ["--label", label]
    result = h.run(command)
    url = result.stdout.strip().splitlines()[-1] if result.stdout.strip() else ""
    number = int(url.rstrip("/").split("/")[-1]) if url.rstrip("/").split("/")[-1].isdigit() else None
    if number is None:
        raise RuntimeError(f"gh issue create did not print an issue number: {result.stdout!r}")
    print(f"created #{number}: {data['title']}")
    return number


def open_issues(cfg: h.Config) -> list[dict[str, Any]]:
    values = h.gh_json(
        "issue",
        "list",
        "--label",
        cfg.run_label,
        "--state",
        "open",
        "--limit",
        "200",
        "--json",
        "number,title,body,labels,createdAt,updatedAt,url,state",
    )
    return [parse_issue(value) for value in values or []]


def ready(cfg: h.Config) -> list[dict[str, Any]]:
    candidates = []
    for item in open_issues(cfg):
        labels = item["labels"]
        if "exp-ready" not in labels or "exp-active" in labels or "exp-blocked" in labels:
            continue
        if item["kind"] == "implementation" and not spec_ready(h.ROOT / item["specification"]):
            continue
        if item["kind"] not in KINDS:
            continue
        if any(not h.issue_closed(number) for number in item["depends_on"]):
            continue
        candidates.append(item)
    return sorted(candidates, key=lambda item: item["number"])


def edit_labels(number: int, add: list[str], remove: list[str]) -> None:
    command = ["gh", "issue", "edit", str(number)]
    for label in add:
        command += ["--add-label", label]
    for label in remove:
        command += ["--remove-label", label]
    if len(command) > 4:
        h.run(command)


def stage(number: int, value: str) -> None:
    if value not in STAGES:
        raise ValueError(f"unknown stage {value}")
    remove = [item for item in STAGES if item != value]
    edit_labels(number, [value], remove)


def claim(number: int) -> None:
    edit_labels(number, ["exp-active"], ["exp-ready", "exp-review", "exp-ship", "exp-blocked"])


def block(number: int, reason: str, cfg: h.Config) -> None:
    stage(number, "exp-blocked")
    edit_labels(number, ["blocked"], [])
    body = f"Blocked in {cfg.run}: {reason[:1800]}"
    h.run(["gh", "issue", "comment", str(number), "--body", body], check=False)


def done(number: int, pr: int, cfg: h.Config) -> None:
    stage(number, "exp-done")
    h.run(["gh", "issue", "comment", str(number), "--body", f"Merged in #{pr} on {cfg.base_branch}."], check=False)
    h.run(["gh", "issue", "close", str(number)], check=False)


def labels_of(item: dict[str, Any]) -> str:
    return ", ".join(item["labels"])


def dashboard(state: dict[str, Any] | None, cfg: h.Config) -> str:
    header, goal_text = h.parse_goal()
    items = open_issues(cfg)
    counts = {label: 0 for label in STAGES}
    for item in items:
        for label in STAGES:
            if label in item["labels"]:
                counts[label] += 1
    closed = h.gh_json(
        "issue",
        "list",
        "--label",
        "exp-done",
        "--label",
        cfg.run_label,
        "--state",
        "closed",
        "--limit",
        "200",
        "--json",
        "number",
    )
    counts["exp-done"] = len(closed or [])
    mission_match = re.search(r"^## Mission\s*\n+(.*?)(?=^## |\Z)", goal_text, re.MULTILINE | re.DOTALL)
    mission = " ".join(mission_match.group(1).split())[:700] if mission_match else ""
    active = (state or {}).get("active", {})
    events = list(reversed((state or {}).get("events", [])))[:8]
    deadline_at = (state or {}).get("deadline_at")
    remaining = ""
    if deadline_at:
        remaining = h.human_duration(h.parse_time(deadline_at) - h.utcnow())
    status = "not started" if state is None else ("finished" if state.get("finished") else "running")
    started = (state or {}).get("started_at", "not started")
    usage = h.usage_summary(cfg, state or {})
    deadline_line = f"**Deadline:** {deadline_at} ({remaining} left)" if deadline_at else "**Deadline:** not started"
    lines = [
        "<!-- experiment-dashboard -->",
        f"# {cfg.run} - dashboard",
        "",
        f"**Status:** {status}",
        f"**Started:** {started}",
        deadline_line,
        f"**Branch:** {cfg.base_branch}",
        f"**Usage:** {usage}",
        f"**Ready:** {counts['exp-ready']} | **Active:** {counts['exp-active']} | "
        f"**Review:** {counts['exp-review']} | **Ship:** {counts['exp-ship']} | "
        f"**Blocked:** {counts['exp-blocked']} | **Done:** {counts['exp-done']}",
        "",
        "## Now",
        "",
    ]
    if active:
        lines += ["| Issue | Title | Stage | Started |", "| - | - | - | - |"]
        for key, entry in sorted(active.items(), key=lambda pair: int(pair[0])):
            lines.append(
                f"| #{key} | {entry.get('title', '')} | {entry.get('stage', '')} | {entry.get('started_at', '')} |"
            )
    else:
        lines.append("No worker is active.")
    lines += ["", "## Last events", ""]
    if events:
        for event in events:
            lines.append(f"- {event.get('at', '')} - {event.get('kind', '')}: {event.get('message', '')}")
    else:
        lines.append("- none yet")
    lines += [
        "",
        "## Goal",
        "",
        f"**Status:** {header.get('status', 'draft')}",
        "",
        mission or "The mission is in experiment/goal.md.",
        "",
        "The live plan is docs/project/experiment/plan.md.",
        "",
    ]
    body = "\n".join(lines)
    path = h.STATE / "dashboard.md"
    h.atomic_write(path, body)
    found = h.gh_json(
        "issue",
        "list",
        "--label",
        "experiment-dashboard",
        "--label",
        cfg.run_label,
        "--state",
        "open",
        "--limit",
        "5",
        "--json",
        "number,title,url",
    )
    if found:
        number = found[0]["number"]
        h.run(["gh", "issue", "edit", str(number), "--body-file", str(path)])
        return found[0].get("url", "")
    result = h.run(
        [
            "gh",
            "issue",
            "create",
            "--title",
            f"[experiment] {cfg.run} dashboard",
            "--body-file",
            str(path),
            "--label",
            "experiment",
            "--label",
            "experiment-dashboard",
            "--label",
            cfg.run_label,
        ]
    )
    url = result.stdout.strip().splitlines()[-1]
    number = int(url.rstrip("/").split("/")[-1])
    h.run(["gh", "issue", "pin", str(number)], check=False)
    return url


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("labels")

    create_parser = sub.add_parser("create")
    create_parser.add_argument("--file", required=True)
    create_parser.add_argument("--dry-run", action="store_true")

    list_parser = sub.add_parser("list")
    list_parser.add_argument("--label", default="exp-ready")
    list_parser.add_argument("--json", action="store_true")

    sub.add_parser("ready")
    sub.add_parser("dashboard")

    claim_parser = sub.add_parser("claim")
    claim_parser.add_argument("number", type=int)

    stage_parser = sub.add_parser("stage")
    stage_parser.add_argument("number", type=int)
    stage_parser.add_argument("stage", choices=STAGES)

    block_parser = sub.add_parser("block")
    block_parser.add_argument("number", type=int)
    block_parser.add_argument("--reason", required=True)

    done_parser = sub.add_parser("done")
    done_parser.add_argument("number", type=int)
    done_parser.add_argument("--pr", type=int, required=True)

    parse_parser = sub.add_parser("parse")
    parse_parser.add_argument("number", type=int)

    args = parser.parse_args(argv)
    cfg = h.config()
    h.assert_experiment_branch(cfg.base_branch)

    if args.command == "labels":
        ensure_labels(cfg)
        print("labels are ready")
        return 0
    if args.command == "create":
        data = json.loads(Path(args.file).read_text(encoding="utf-8"))
        create(data, cfg, dry_run=args.dry_run)
        return 0
    if args.command == "list":
        values = [item for item in open_issues(cfg) if args.label in item["labels"]]
        if args.json:
            print(json.dumps(values, indent=2, ensure_ascii=False))
        else:
            for item in values:
                print(f"#{item['number']}\t{item['role']}\t{item['area']}\t{item['title']}")
        return 0
    if args.command == "ready":
        values = ready(cfg)
        print(json.dumps(values, indent=2, ensure_ascii=False))
        return 0
    if args.command == "dashboard":
        url = dashboard(h.load_state(), cfg)
        print(url)
        return 0
    if args.command == "claim":
        claim(args.number)
        return 0
    if args.command == "stage":
        stage(args.number, args.stage)
        return 0
    if args.command == "block":
        block(args.number, args.reason, cfg)
        return 0
    if args.command == "done":
        done(args.number, args.pr, cfg)
        return 0
    if args.command == "parse":
        print(json.dumps(parse_issue(h.issue(args.number)), indent=2, ensure_ascii=False))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
