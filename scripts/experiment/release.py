#!/usr/bin/env python3
"""Nightly and final releases of the autonomous week.

The release manager writes the notes. This module validates them, picks the
next tag and publishes the release on the experiment branch. It never writes
product code and it never merges.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import harness as h


def releases() -> list[dict[str, Any]]:
    values = h.gh_json(
        "release",
        "list",
        "--limit",
        "200",
        "--json",
        "tagName,name,isPrerelease,publishedAt",
    )
    return values or []


def tags(cfg: h.Config) -> list[str]:
    text = h.git("tag", "--list", f"{cfg.tag_prefix}*", "--sort=-v:refname", check=False)
    local = {line for line in text.splitlines() if line.strip()}
    remote = {
        str(item.get("tagName", ""))
        for item in releases()
        if str(item.get("tagName", "")).startswith(cfg.tag_prefix)
    }
    names = {name for name in (local | remote) if name}

    def order(tag: str) -> tuple[int, int]:
        if tag.endswith("-final"):
            return (1, 0)
        number = night_number(tag, cfg)
        return (0, number if number is not None else -1)

    return sorted(names, key=order, reverse=True)


def night_number(tag: str, cfg: h.Config) -> int | None:
    match = re.fullmatch(re.escape(cfg.tag_prefix) + r"night-(\d+)", tag)
    return int(match.group(1)) if match else None


def next_tag(cfg: h.Config, final: bool = False) -> str:
    if final:
        return f"{cfg.tag_prefix}final"
    numbers = [night_number(tag, cfg) for tag in tags(cfg)]
    existing = [number for number in numbers if number is not None]
    return f"{cfg.tag_prefix}night-{(max(existing) + 1) if existing else 0:02d}"


def last_tag(cfg: h.Config) -> str | None:
    ordered = tags(cfg)
    return ordered[0] if ordered else None


def commits_since(cfg: h.Config, tag: str | None) -> list[str]:
    h.git("fetch", "origin", cfg.base_branch, "--prune", check=False)
    revision = f"{tag}..origin/{cfg.base_branch}" if tag else f"origin/{cfg.base_branch}"
    text = h.git("log", "--oneline", "--no-decorate", "-40", revision, check=False)
    return [line for line in text.splitlines() if line.strip()]


def should_release(cfg: h.Config) -> bool:
    return bool(commits_since(cfg, last_tag(cfg)))


def merged_pulls(cfg: h.Config, limit: int = 40) -> list[dict[str, Any]]:
    values = h.gh_json(
        "pr",
        "list",
        "--state",
        "merged",
        "--base",
        cfg.base_branch,
        "--limit",
        str(limit),
        "--json",
        "number,title,mergedAt,url,author",
    )
    return values or []


def fallback_notes(cfg: h.Config, tag: str, final: bool = False) -> str:
    header, _ = h.parse_goal()
    pulls = merged_pulls(cfg)
    commits = commits_since(cfg, last_tag(cfg))
    lines = [
        f"# {cfg.run} - {tag}",
        "",
        "This release was published without the release manager. The notes are the commit list.",
        "",
        "## What shipped",
        "",
    ]
    if pulls:
        for pull in pulls[:20]:
            lines.append(f"- #{pull['number']} {pull['title']}")
    else:
        lines.append("- no merged pull request yet")
    lines += ["", "## Commits", "", "~~~text"]
    lines += commits[:30] or ["no commit"]
    lines += ["~~~", "", "## Goal", "", header.get("status", "draft"), ""]
    if final:
        lines += ["## Final", "", "The run reached its deadline. Read the dashboard and the acceptance file.", ""]
    return "\n".join(lines)


def validate_notes(path: Path) -> str:
    if not path.exists():
        raise ValueError(f"the release notes {path} do not exist")
    text = path.read_text(encoding="utf-8").strip()
    if len(text) < 80:
        raise ValueError("the release notes are too short")
    if not re.search(r"^#\s+", text, re.MULTILINE):
        raise ValueError("the release notes need a top-level heading")
    return text + "\n"


def publish(
    cfg: h.Config,
    tag: str,
    title: str,
    notes: Path,
    final: bool = False,
    target: str | None = None,
) -> str:
    if tag in tags(cfg):
        raise ValueError(f"the tag {tag} already exists")
    validate_notes(notes)
    command = [
        "gh",
        "release",
        "create",
        tag,
        "--target",
        target or cfg.base_branch,
        "--title",
        title,
        "--notes-file",
        str(notes),
    ]
    if final:
        command.append("--latest=true")
    else:
        command += ["--prerelease", "--latest=false"]
    result = h.run(command)
    url = result.stdout.strip().splitlines()[-1] if result.stdout.strip() else ""
    print(f"published {tag}: {url}")
    return url


def baseline(cfg: h.Config) -> str | None:
    tag = f"{cfg.tag_prefix}night-00"
    if tag in tags(cfg):
        return None
    header, _ = h.parse_goal()
    notes = h.STATE / "baseline-notes.md"
    text = [
        f"# {cfg.run} - Night 00 - The goal",
        "",
        "The run starts. No product code is part of this release.",
        "",
        "## Mission",
        "",
        header.get("status", "draft"),
        "",
        "## The definition of done",
        "",
        "Read experiment/goal.md on the experiment branch.",
        "",
        "## The rules",
        "",
        f"- Base branch: {cfg.base_branch}",
        f"- Deadline: {cfg.deadline.isoformat() if cfg.deadline else 'the duration in the goal'}",
        f"- Workers: {cfg.max_workers}",
        "- One issue, one branch, one pull request, through pr-land.",
        "",
        "## Next",
        "",
        "The first planning shift writes the season, creates the specifications and starts the lobby.",
        "",
    ]
    h.atomic_write(notes, "\n".join(text))
    return publish(cfg, tag, f"{cfg.run} - Night 00 - The goal", notes, target=cfg.base_branch)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("next")
    sub.add_parser("list")
    sub.add_parser("should")
    sub.add_parser("baseline")
    sub.add_parser("fallback")
    publish_parser = sub.add_parser("publish")
    publish_parser.add_argument("--tag", required=True)
    publish_parser.add_argument("--title", required=True)
    publish_parser.add_argument("--notes", required=True)
    publish_parser.add_argument("--final", action="store_true")
    args = parser.parse_args(argv)
    cfg = h.config()
    h.assert_experiment_branch(cfg.base_branch)

    if args.command == "next":
        print(next_tag(cfg))
        return 0
    if args.command == "list":
        for release_value in releases():
            print(f"{release_value['tagName']}\t{release_value.get('isPrerelease')}\t{release_value.get('publishedAt', '')}")
        return 0
    if args.command == "should":
        print("yes" if should_release(cfg) else "no")
        return 0
    if args.command == "baseline":
        url = baseline(cfg)
        print(url or "the baseline release already exists")
        return 0
    if args.command == "fallback":
        print(fallback_notes(cfg, next_tag(cfg), final=False))
        return 0
    if args.command == "publish":
        url = publish(
            cfg,
            args.tag,
            args.title,
            Path(args.notes),
            final=args.final,
        )
        print(url)
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
