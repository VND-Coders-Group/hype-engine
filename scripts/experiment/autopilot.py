#!/usr/bin/env python3
"""The supervisor of the autonomous week.

The supervisor owns the clock, the state, the worktrees, the subprocesses and
the budget. It calls one short OpenCode session for each step and acts on the
result. The agents decide what to build; the supervisor decides when.

usage:
  python3 scripts/experiment/autopilot.py --check
  python3 scripts/experiment/autopilot.py
  python3 scripts/experiment/autopilot.py --once
  python3 scripts/experiment/autopilot.py --finish
"""

from __future__ import annotations

import argparse
import json
import os
import re
import signal
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import harness as h
import issues
import release

MAX_REPAIRS = 3
MAX_IMPLEMENT_ATTEMPTS = 3
PLAN_RETRY = h.parse_duration("20m")
IDLE_PLAN_RETRY = h.parse_duration("30m")
BACKOFF = h.parse_duration("15m")
DASHBOARD_EVERY = h.parse_duration("10m")


class Supervisor:
    def __init__(self, cfg: h.Config, once: bool = False) -> None:
        self.cfg = cfg
        self.once = once
        self.state = h.load_state() or h.initial_state(cfg)
        self.jobs: dict[str, h.Job] = {}
        self.stop_requested = False
        self.ready_cache: tuple[float, list[dict[str, Any]]] | None = None

    def request_stop(self, signum: int, _frame: Any) -> None:
        self.stop_requested = True
        h.append_event(self.state, "signal", f"received signal {signum}; finishing the current step")
        h.save_state(self.state)

    def deadline(self) -> datetime:
        return h.parse_time(self.state["deadline_at"])

    def done(self) -> str | None:
        if self.state.get("finished"):
            return self.state.get("stop_reason") or "finished"
        if self.stop_requested:
            return "stop requested"
        if (h.STATE / "STOP").exists():
            return "stop switch"
        if h.utcnow() >= self.deadline():
            return "deadline"
        left = h.budget_left(self.cfg, self.state)
        if left is not None and left <= 0:
            return "budget"
        return None

    def prepare(self) -> None:
        h.assert_experiment_branch(self.cfg.base_branch)
        current = h.git("branch", "--show-current", check=False)
        if current != self.cfg.base_branch:
            raise SystemExit(
                f"the supervisor must run on {self.cfg.base_branch}, not {current or 'a detached head'}"
            )
        os.environ.setdefault("CARGO_TARGET_DIR", str(h.ROOT / "target"))
        os.environ["PR_LAND_ALLOWED_BASE"] = self.cfg.base_branch
        h.ensure_dirs()
        self.cfg.worktree_root.mkdir(parents=True, exist_ok=True)
        h.append_event(self.state, "start", f"supervisor starts {self.cfg.run}")
        if not self.state.get("started_at"):
            self.state["started_at"] = h.iso()
        h.git("fetch", "origin", self.cfg.base_branch, "--prune", check=False)
        if not self.state.get("labels_ready"):
            issues.ensure_labels(self.cfg)
            self.state["labels_ready"] = True
        issues.dashboard(self.state, self.cfg)
        self.state["last_dashboard_at"] = h.iso()
        self.commit_docs()
        if not self.state.get("last_release_at"):
            self.state["last_release_at"] = h.iso()
        if not self.state.get("last_audit_at"):
            self.state["last_audit_at"] = h.iso()
        if self.state.get("aux"):
            h.append_event(self.state, "recover", "clear the jobs that did not survive the restart")
            self.state["aux"] = {}
        self.maybe_baseline()
        self.reconcile()
        self.recover_orphans()
        self.advance_active()
        h.save_state(self.state)

    def maybe_baseline(self) -> None:
        if self.state.get("baseline_released"):
            return
        retry = self.state.get("baseline_retry_at")
        if retry and h.utcnow() < h.parse_time(retry):
            return
        try:
            url = release.baseline(self.cfg)
            self.state["baseline_released"] = True
            self.state["last_release_at"] = h.iso()
            self.state.pop("baseline_retry_at", None)
            h.append_event(self.state, "release", f"baseline release: {url or 'already exists'}")
        except (RuntimeError, ValueError) as error:
            self.state["baseline_retry_at"] = h.iso(h.utcnow() + h.parse_duration("10m"))
            h.append_event(self.state, "error", f"baseline release failed: {error}")

    def tick(self) -> None:
        if self.state.get("finished"):
            return
        self.maybe_baseline()
        self.poll_jobs()
        self.maybe_plan()
        self.dispatch()
        self.maybe_release()
        self.maybe_audit()
        self.maybe_dashboard()
        h.save_state(self.state)

    def run(self) -> None:
        self.prepare()
        if self.once:
            self.tick()
            return
        while True:
            reason = self.done()
            if reason:
                h.append_event(self.state, "stop", f"the run stops: {reason}")
                self.finish(reason)
                return
            self.tick()
            h.save_state(self.state)
            time.sleep(max(5.0, self.cfg.tick.total_seconds()))

    def start_job(
        self,
        name: str,
        agent: str,
        prompt: str,
        cwd: Path,
        files: list[Path] | tuple[Path, ...] = (),
        title: str | None = None,
    ) -> bool:
        if name in self.jobs:
            return True
        h.reload_env_file()
        h.append_event(self.state, "job", f"start {name} ({agent})", cwd=str(cwd))
        job = h.Job(
            name=name,
            agent=agent,
            prompt=prompt,
            cwd=cwd,
            files=files,
            title=title,
            timeout=self.cfg.step_timeout.total_seconds(),
        )
        self.jobs[name] = job
        return True

    def poll_jobs(self) -> None:
        for name, job in list(self.jobs.items()):
            code = job.poll()
            if code is None:
                continue
            self.finish_job(name, job, code)
            del self.jobs[name]

    def finish_job(self, name: str, job: h.Job, code: int) -> None:
        h.record_usage(self.state, job)
        tail = job.tail(40)
        if job.timed_out:
            code = -1
        h.append_event(
            self.state,
            "job",
            f"finish {name} ({code})",
            log=str(job.log_path),
            timed_out=job.timed_out,
        )
        if code != 0 and tail:
            h.append_event(self.state, "job-tail", tail[-2000:])
        kind, _, number_text = name.partition("-")
        number = int(number_text) if number_text.isdigit() else None
        if name == "plan":
            self.finish_plan(code, tail)
        elif name == "release":
            self.finish_release(code, tail)
        elif name == "audit":
            self.finish_audit(code, tail)
        elif kind == "implement" and number is not None:
            self.finish_implement(number, code, tail)
        elif kind == "review" and number is not None:
            self.finish_review(number, code, tail)
        elif kind == "repair" and number is not None:
            self.finish_repair(number, code, tail)
        elif kind == "ship" and number is not None:
            self.finish_ship(number, code, tail)
        h.save_state(self.state)

    def active(self, number: int) -> dict[str, Any] | None:
        return self.state.get("active", {}).get(str(number))

    def requeue(self, number: int, reason: str) -> None:
        entry = self.active(number)
        if entry:
            h.append_event(self.state, "requeue", f"#{number}: {reason}")
            self.state.get("active", {}).pop(str(number), None)
        issues.stage(number, "exp-ready")
        h.save_state(self.state)

    def block(self, number: int, reason: str) -> None:
        entry = self.active(number)
        if entry:
            h.append_event(self.state, "block", f"#{number}: {reason}")
            h.atomic_write(h.JOBS / str(number) / "blocked.md", reason)
            self.state.get("active", {}).pop(str(number), None)
        issues.block(number, reason, self.cfg)
        h.notify(f"experiment {self.cfg.run}: issue #{number} is blocked: {reason[:500]}")
        h.save_state(self.state)

    def fail(self, number: int, reason: str, failure: str) -> None:
        entry = self.active(number)
        if not entry:
            return
        entry["attempts"] = int(entry.get("attempts", 0)) + 1
        entry["failure"] = reason
        h.atomic_write(h.JOBS / str(number) / "failure.md", failure[-16000:])
        if entry["attempts"] >= MAX_IMPLEMENT_ATTEMPTS:
            self.block(number, f"three attempts failed: {reason}")
            return
        self.start_repair(number, reason)

    def write_brief(self, value: dict[str, Any], path: Path, branch: str) -> Path:
        number = int(value["number"])
        directory = h.JOBS / str(number)
        directory.mkdir(parents=True, exist_ok=True)
        brief = directory / "brief.md"
        text = f"""# Brief

Role: {value.get('role', '')}
Issue: #{number} - {value.get('title', '')}
Goal: {value.get('goal', '')}
Branch: {branch}
Worktree: {path}
Base: origin/{self.cfg.base_branch}
Report: {directory / 'worker.md'}

## Issue

{value.get('body', '')}

## Rules

- Read AGENTS.md and docs/project/agent-guide.md first.
- Implement only the Scope of the issue. Do not rename or clean up outside it.
- Load the skills that the issue needs: rust-style, efficient-testing, bevy-ecs and
  bevy-developer for state, review-pr for a review.
- Library code never panics. No unwrap, expect, panic, unreachable, todo or out-of-bounds
  indexing outside tests.
- No Arc, Rc, Mutex, RwLock, RefCell, dyn or Any in new library code. One owner.
- No comments outside examples, except // SAFETY:.
- Data-driven: read the asset or the registry. Do not hardcode a list that the data pack owns.
- One issue, one branch, one pull request. Keep the diff under 1000 added lines and one
  crate group, unless the issue carries the matching label. The owner has pre-approved the
  large-change and multi-crate labels.
- Run the Check commands of the issue. Record the exact command and the actual output.
- Commit once with a Conventional Commit message. Do not push. Do not open or merge a pull
  request.
- Write {directory / 'worker.md'} with: what changed, files, commands and actual output,
  what failed, next action. Keep it under 50 lines.

## Current state

- The base branch is {self.cfg.base_branch}.
- Other workers may own other areas. Do not edit a path outside the Scope.
- If the issue is too large, stop and write the reason in the report. Do not split it yourself.
"""
        h.atomic_write(brief, text)
        return brief

    def start_implement(self, value: dict[str, Any]) -> None:
        number = int(value["number"])
        existing = self.active(number)
        if existing and existing.get("job") in self.jobs:
            return
        path, branch = h.ensure_worktree(self.cfg, number, value["title"])
        brief = self.write_brief(value, path, branch)
        report = h.JOBS / str(number) / "worker.md"
        prompt = h.render_prompt(
            "work",
            ROLE=value.get("role", ""),
            ISSUE=number,
            TITLE=value.get("title", ""),
            WORKTREE=path,
            BRANCH=branch,
            BASE=self.cfg.base_branch,
            REPORT=report,
            BRIEF=brief,
        )
        self.state.setdefault("active", {})[str(number)] = {
            "issue": number,
            "title": value.get("title", ""),
            "role": value.get("role", ""),
            "area": value.get("area", ""),
            "branch": branch,
            "worktree": str(path),
            "stage": "implementing",
            "job": f"implement-{number}",
            "started_at": h.iso(),
            "attempts": 0,
            "repairs": 0,
            "review_rounds": 0,
            "reviewed_head": None,
            "pr": None,
            "failure": None,
        }
        started = self.start_job(
            f"implement-{number}",
            value.get("role", "minigame-server"),
            prompt,
            path,
            files=[brief],
            title=f"{self.cfg.run} #{number} implement",
        )
        if started:
            issues.claim(number)
        h.notify(f"{self.cfg.run}: start #{number} {value.get('title', '')}")
        h.save_state(self.state)

    def start_review(self, number: int) -> None:
        entry = self.active(number)
        if not entry:
            return
        path = Path(entry["worktree"])
        if not path.exists():
            self.requeue(number, "the worktree is missing")
            return
        if not h.commits_ahead(path, self.cfg.base_branch):
            self.requeue(number, "the branch has no commit")
            return
        head = h.head(path)
        directory = h.JOBS / str(number)
        report = directory / "worker.md"
        brief = directory / "review-brief.md"
        text = f"""# Review brief

Issue: #{number} - {entry.get('title', '')}
Branch: {entry.get('branch', '')}
Head: {head}
Worktree: {path}
Base: origin/{self.cfg.base_branch}
Worker report: {report}
Review file: {directory / 'review.md'}

## The issue

{h.issue(number).get('body', '')}

## The worker report

{report.read_text(encoding='utf-8') if report.exists() else 'missing'}

## What to do

Review the diff against the issue and the repository rules. Read AGENTS.md,
docs/project/agent-guide.md, docs/project/review-checklist.md, the specification and the
diff. Do not edit files. Do not run a mutating command.

Write {directory / 'review.md'} with exactly this shape:

VERDICT: pass
HEAD: {head}
FINDINGS:
- none

or

VERDICT: findings
HEAD: {head}
FINDINGS:
- [severity] path:line - the rule or reason - the smallest fix

Check the scope, a panic or an out-of-bounds index, Arc or a lock or dyn in new code,
a comment outside examples, a dependency from a lower layer to a higher one, a hardcoded
list that the data pack owns, an allocation or a structural change on a hot path, a
duplicated fact, a client type copied into a shared component, and a test that cannot
fail or that was weakened.
"""
        h.atomic_write(brief, text)
        prompt = h.render_prompt(
            "review",
            ISSUE=number,
            HEAD=head,
            WORKTREE=path,
            BASE=self.cfg.base_branch,
            BRIEF=brief,
            REVIEW=directory / "review.md",
        )
        entry["stage"] = "reviewing"
        entry["job"] = f"review-{number}"
        issues.stage(number, "exp-review")
        self.start_job(
            f"review-{number}",
            "reviewer",
            prompt,
            path,
            files=[brief],
            title=f"{self.cfg.run} #{number} review",
        )
        h.save_state(self.state)

    def start_repair(self, number: int, reason: str) -> None:
        entry = self.active(number)
        if not entry:
            return
        if int(entry.get("repairs", 0)) >= MAX_REPAIRS:
            self.block(number, f"three repairs failed: {reason}")
            return
        path = Path(entry["worktree"])
        if not path.exists():
            self.requeue(number, "the worktree is missing")
            return
        directory = h.JOBS / str(number)
        failure = directory / "failure.md"
        if not failure.exists():
            h.atomic_write(failure, reason)
        review = directory / "review.md"
        brief = directory / "repair-brief.md"
        text = f"""# Repair brief

Issue: #{number} - {entry.get('title', '')}
Branch: {entry.get('branch', '')}
Worktree: {path}
Reason: {reason}
Failure: {failure}
Review: {review if review.exists() else 'none'}
Report: {directory / 'repair.md'}

## The failure

{failure.read_text(encoding='utf-8')[-12000:] if failure.exists() else reason}

## The review

{review.read_text(encoding='utf-8')[-8000:] if review.exists() else 'none'}

## What to do

Fix only the cause of the failure. Do not expand the scope. Do not rename or clean up.
Run the check that failed and the checks of the issue. Commit once. Do not push.
Write {directory / 'repair.md'} with the commands, the actual output and the next action.
"""
        h.atomic_write(brief, text)
        prompt = h.render_prompt(
            "repair",
            ISSUE=number,
            WORKTREE=path,
            BRANCH=entry.get("branch", ""),
            BASE=self.cfg.base_branch,
            FAILURE=reason,
            BRIEF=brief,
            REPORT=directory / "repair.md",
        )
        entry["stage"] = "repairing"
        entry["repairs"] = int(entry.get("repairs", 0)) + 1
        entry["job"] = f"repair-{number}"
        issues.stage(number, "exp-active")
        self.start_job(
            f"repair-{number}",
            entry.get("role", "minigame-server"),
            prompt,
            path,
            files=[brief],
            title=f"{self.cfg.run} #{number} repair",
        )
        h.save_state(self.state)

    def start_ship(self, number: int) -> None:
        entry = self.active(number)
        if not entry:
            return
        path = Path(entry["worktree"])
        if not path.exists():
            self.requeue(number, "the worktree is missing")
            return
        if h.dirty(path):
            self.start_repair(number, "the worktree is dirty before ship")
            return
        head = h.head(path)
        review = h.JOBS / str(number) / "review.md"
        directory = h.JOBS / str(number)
        worker = directory / "worker.md"
        if not review.exists() or f"HEAD: {head}" not in review.read_text(encoding="utf-8"):
            self.start_review(number)
            return
        if "VERDICT: pass" not in review.read_text(encoding="utf-8"):
            self.start_repair(number, "the review did not pass")
            return
        added, _, _ = h.diff_stats(path, self.cfg.base_branch)
        files = h.diff_files(path, self.cfg.base_branch)
        groups = h.crate_groups(files)
        protected = h.protected_files(files)
        value = h.issue(number)
        labels = [label.get("name") for label in value.get("labels", [])]
        if added > 1000 and "large-change" not in labels:
            self.block(number, f"the diff adds {added} lines; split it before ship")
            return
        if len(groups) > 1 and "multi-crate" not in labels:
            self.block(number, f"the diff touches {', '.join(groups)}; split it before ship")
            return
        if protected and "policy" not in labels:
            self.block(number, f"the diff changes a policy file: {', '.join(protected)}")
            return
        manifests = h.manifest_files(files)
        if manifests and "policy" not in labels:
            self.block(number, f"the diff changes a manifest without the policy label: {', '.join(manifests)}")
            return
        new_crates = h.new_crates(path, self.cfg.base_branch, files)
        if new_crates and "policy" not in labels:
            self.block(number, f"the diff adds a crate without the policy label: {', '.join(new_crates)}")
            return
        brief = directory / "ship-brief.md"
        text = f"""# Ship brief

Issue: #{number} - {entry.get('title', '')}
Branch: {entry.get('branch', '')}
Worktree: {path}
Head: {head}
Base: {self.cfg.base_branch}
Review: {review}
Worker report: {worker}
Ship report: {directory / 'ship.md'}

## The review

{review.read_text(encoding='utf-8')[-8000:]}

## The worker report

{worker.read_text(encoding='utf-8')[-6000:] if worker.exists() else 'missing'}

## What to do

1. Confirm that the worktree is clean and HEAD is {head}.
2. Run the local gate. Use the Check commands of the issue for the touched crates and
   run scripts/hooks/run-checks lint. Record the exact commands and the actual output.
3. If a check fails, stop before the push, write SHIP: blocked and the log in the ship
   report, and return.
4. Push the branch to origin.
5. Open a pull request to {self.cfg.base_branch} with the labels agent, experiment,
   {self.cfg.run_label}. The first line is Refs #{number}. The body follows
   .github/pull_request_template.md and has these exact sections:
   ## What and why
   ## Observable result
   ## How it was checked
   ## Models
   ## Agent report
   - Role and brief:
   - Branch: {entry.get('branch', '')}
   - Commands run and actual output:
   - Tests:
   - Risk and rollback:
6. The owner has pre-approved large-change, multi-crate and policy. Add them when the issue
   scope needs them; a new crate or dependency cites its RFD/ADR. Do not add policy for the
   harness, the agents or the goal.
7. Get the head SHA and run:
   python3 scripts/agent/pr-land <pr> <head-sha> --base {self.cfg.base_branch}
   Do not run gh pr merge. Do not force-push.
8. Write {directory / 'ship.md'} with:
   SHIP: merged|failed|blocked
   PR: #<number>
   HEAD: <sha>
   EXIT: <pr-land exit code or 1>
   then the commands, the actual output and the failing check log.
"""
        h.atomic_write(brief, text)
        prompt = h.render_prompt(
            "ship",
            ISSUE=number,
            WORKTREE=path,
            BRANCH=entry.get("branch", ""),
            BASE=self.cfg.base_branch,
            HEAD=head,
            BRIEF=brief,
            REPORT=directory / "ship.md",
            RUN=self.cfg.run,
            RUN_LABEL=self.cfg.run_label,
        )
        entry["stage"] = "shipping"
        entry["job"] = f"ship-{number}"
        issues.stage(number, "exp-ship")
        self.start_job(
            f"ship-{number}",
            "shipper",
            prompt,
            path,
            files=[brief],
            title=f"{self.cfg.run} #{number} ship",
        )
        h.save_state(self.state)

    def finish_implement(self, number: int, code: int, tail: str) -> None:
        entry = self.active(number)
        if not entry:
            return
        path = Path(entry["worktree"])
        if code != 0:
            self.fail(number, f"the implementer exited {code}", tail)
            return
        if not path.exists():
            self.fail(number, "the worktree is missing", tail)
            return
        if h.dirty(path):
            self.fail(number, "the worktree is dirty after the implementer", tail)
            return
        if not h.commits_ahead(path, self.cfg.base_branch):
            self.fail(number, "the implementer made no commit", tail)
            return
        self.start_review(number)

    def finish_review(self, number: int, code: int, tail: str) -> None:
        entry = self.active(number)
        if not entry:
            return
        path = Path(entry["worktree"])
        review = h.JOBS / str(number) / "review.md"
        if code != 0 or not review.exists():
            entry["review_rounds"] = int(entry.get("review_rounds", 0)) + 1
            if entry["review_rounds"] >= 2:
                self.block(number, "the reviewer did not write a verdict")
            else:
                self.start_review(number)
            return
        text = review.read_text(encoding="utf-8")
        head = h.head(path) if path.exists() else ""
        reviewed = re.search(r"^HEAD:\s*([0-9a-f]{40})", text, re.MULTILINE)
        if reviewed and reviewed.group(1) != head:
            entry["review_rounds"] = int(entry.get("review_rounds", 0)) + 1
            if entry["review_rounds"] >= 2:
                self.block(number, "the review is stale after two rounds")
            else:
                self.start_review(number)
            return
        if "VERDICT: pass" in text:
            entry["reviewed_head"] = head
            entry["review_rounds"] = int(entry.get("review_rounds", 0)) + 1
            self.start_ship(number)
            return
        entry["review_rounds"] = int(entry.get("review_rounds", 0)) + 1
        if entry["review_rounds"] >= 2:
            self.block(number, "the review still reports findings after two rounds")
            return
        self.start_repair(number, "the review reports findings")

    def finish_repair(self, number: int, code: int, tail: str) -> None:
        entry = self.active(number)
        if not entry:
            return
        path = Path(entry["worktree"])
        if code != 0:
            self.fail(number, f"the repair exited {code}", tail)
            return
        if not path.exists() or h.dirty(path):
            self.fail(number, "the worktree is missing or dirty after the repair", tail)
            return
        if not h.commits_ahead(path, self.cfg.base_branch):
            self.fail(number, "the repair made no commit", tail)
            return
        threads = entry.get("threads") or []
        for thread in threads:
            if thread.get("id"):
                h.resolve_thread(thread["id"])
        if threads:
            try:
                h.post_comment(int(entry["pr"]), f"Addressed in {h.head(path)}.")
            except (RuntimeError, ValueError, TypeError):
                pass
            entry["threads"] = []
        self.start_review(number)

    def finish_ship(self, number: int, code: int, tail: str) -> None:
        entry = self.active(number)
        if not entry:
            return
        report = h.JOBS / str(number) / "ship.md"
        text = report.read_text(encoding="utf-8") if report.exists() else ""
        pr_match = re.search(r"^PR:\s*#?(\d+)", text, re.MULTILINE)
        exit_match = re.search(r"^EXIT:\s*(-?\d+)", text, re.MULTILINE)
        pr_number = int(pr_match.group(1)) if pr_match else entry.get("pr")
        pr_exit = int(exit_match.group(1)) if exit_match else code
        if pr_number:
            entry["pr"] = pr_number
            try:
                value = h.pr(int(pr_number))
            except RuntimeError:
                value = {}
            if value.get("baseRefName") and value["baseRefName"] != self.cfg.base_branch:
                self.block(number, f"the pull request targets {value['baseRefName']}, not {self.cfg.base_branch}")
                return
            if value.get("state") == "MERGED":
                h.append_event(self.state, "merged", f"#{number} merged in #{pr_number}")
                issues.done(number, int(pr_number), self.cfg)
                h.remove_worktree(self.cfg, number, entry.get("branch", ""))
                self.state.get("active", {}).pop(str(number), None)
                h.notify(f"{self.cfg.run}: #{number} merged in #{pr_number}")
                self.commit_docs()
                return
        failure = text or tail or f"the shipper exited {code}"
        if pr_number:
            try:
                threads = h.review_threads(int(pr_number))
            except RuntimeError:
                threads = []
            if threads:
                entry["threads"] = threads
                failure += "\n\nUnresolved review threads:\n" + "\n".join(
                    thread.get("body", "") for thread in threads
                )
            try:
                checks = h.pr_checks(int(pr_number))
            except RuntimeError:
                checks = []
            if checks:
                failure += "\n\nChecks:\n" + "\n".join(
                    f"{check.get('name')}: {check.get('bucket')}" for check in checks
                )
        self.fail(number, f"pr-land exited {pr_exit}", failure)

    def finish_plan(self, code: int, tail: str) -> None:
        self.state["last_plan_at"] = h.iso()
        self.state.setdefault("aux", {}).pop("plan", None)
        if code == 0:
            self.state["plan_failures"] = 0
            self.state.pop("backoff_until", None)
            h.append_event(self.state, "plan", "the planning shift finished")
            self.commit_docs()
            return
        self.state["backoff_until"] = h.iso(h.utcnow() + BACKOFF)
        self.state["plan_failures"] = int(self.state.get("plan_failures", 0)) + 1
        h.append_event(self.state, "error", f"the planning shift failed ({code}): {tail[-1000:]}")
        if self.state["plan_failures"] >= 3:
            h.notify(f"{self.cfg.run}: planning failed three times")

    def finish_release(self, code: int, tail: str) -> None:
        aux = self.state.get("aux", {}).pop("release", None) or {}
        tag = aux.get("tag")
        title = aux.get("title")
        notes = h.STATE / "release-notes.md"
        if not tag or not title:
            return
        if code != 0 or not notes.exists():
            h.atomic_write(notes, release.fallback_notes(self.cfg, tag))
        self.commit_docs()
        try:
            url = release.publish(self.cfg, tag, title, notes)
            self.state["last_release_at"] = h.iso()
            self.state["release_number"] = int(self.state.get("release_number", 0)) + 1
            h.append_event(self.state, "release", f"published {tag}: {url}")
            h.notify(f"{self.cfg.run}: release {tag}\n{url}")
        except (RuntimeError, ValueError) as error:
            h.append_event(self.state, "error", f"the release {tag} failed: {error}")
            self.state["last_release_at"] = h.iso()

    def finish_audit(self, code: int, tail: str) -> None:
        self.state.setdefault("aux", {}).pop("audit", None)
        self.state["last_audit_at"] = h.iso()
        if code != 0:
            h.append_event(self.state, "error", f"the audit failed ({code}): {tail[-1000:]}")
        else:
            h.append_event(self.state, "audit", "the daily audit finished")
        self.commit_docs()

    def maybe_plan(self) -> None:
        if "plan" in self.state.get("aux", {}):
            return
        backoff = self.state.get("backoff_until")
        now = h.utcnow()
        if backoff and now < h.parse_time(backoff):
            return
        last = self.state.get("last_plan_at")
        if last and now - h.parse_time(last) < self.cfg.plan_interval:
            idle = not self.state.get("active")
            if not idle or now - h.parse_time(last) < IDLE_PLAN_RETRY:
                return
        ready = len(self.ready())
        if ready >= self.cfg.max_ready:
            return
        max_new = max(1, self.cfg.max_ready - ready)
        prompt = h.render_prompt(
            "plan",
            RUN=self.cfg.run,
            BASE=self.cfg.base_branch,
            DEADLINE=self.state.get("deadline_at"),
            READY=ready,
            ACTIVE=len(self.state.get("active", {})),
            BLOCKED=sum(
                1 for item in issues.open_issues(self.cfg) if "exp-blocked" in item["labels"]
            ),
            MAX_NEW=max_new,
            MAX_READY=self.cfg.max_ready,
        )
        self.state.setdefault("aux", {})["plan"] = {"started_at": h.iso()}
        self.start_job("plan", "autopilot", prompt, h.ROOT, title=f"{self.cfg.run} planning shift")
        h.save_state(self.state)

    def ready(self) -> list[dict[str, Any]]:
        now = time.monotonic()
        if self.ready_cache and now - self.ready_cache[0] < 30:
            return self.ready_cache[1]
        values = issues.ready(self.cfg)
        self.ready_cache = (now, values)
        return values

    def dispatch(self) -> None:
        active = self.state.get("active", {})
        if len(active) >= self.cfg.max_workers:
            return
        busy = {entry.get("area") for entry in active.values()}
        for value in self.ready():
            if len(active) >= self.cfg.max_workers:
                break
            area = value.get("area", "")
            if not area or area in busy:
                continue
            self.start_implement(value)
            active = self.state.get("active", {})
            busy = {entry.get("area") for entry in active.values()}

    def maybe_release(self) -> None:
        if "release" in self.state.get("aux", {}):
            return
        now = h.utcnow()
        last = self.state.get("last_release_at")
        if last and now - h.parse_time(last) < self.cfg.release_interval:
            return
        tag = release.next_tag(self.cfg)
        if not release.should_release(self.cfg):
            self.state["last_release_at"] = h.iso()
            h.append_event(self.state, "release", "no new commit since the last release")
            return
        last_tag = release.last_tag(self.cfg)
        header, _ = h.parse_goal()
        brief = h.STATE / "release-brief.md"
        text = f"""# Release brief

Tag: {tag}
Title: {self.cfg.run} - {tag}
Branch: {self.cfg.base_branch}
Last tag: {last_tag or 'none'}
Notes: {h.STATE / 'release-notes.md'}

## The goal

{header.get('status', 'draft')}

## Merged pull requests since the last release

{json.dumps(release.merged_pulls(self.cfg), indent=2, ensure_ascii=False)[:12000]}

## The plan

{(h.ROOT / 'docs/project/experiment/plan.md').read_text(encoding='utf-8')[:6000]}

## The season

{(h.ROOT / 'docs/project/experiment/season.md').read_text(encoding='utf-8')[:6000]}

## The acceptance evidence

{(h.ROOT / 'docs/project/experiment/acceptance.md').read_text(encoding='utf-8')[:6000]}
"""
        h.atomic_write(brief, text)
        prompt = h.render_prompt(
            "release",
            TAG=tag,
            TITLE=f"{self.cfg.run} - {tag}",
            BASE=self.cfg.base_branch,
            BRIEF=brief,
            NOTES=h.STATE / "release-notes.md",
        )
        self.state.setdefault("aux", {})["release"] = {
            "tag": tag,
            "title": f"{self.cfg.run} - {tag}",
            "started_at": h.iso(),
        }
        self.start_job("release", "release-manager", prompt, h.ROOT, files=[brief], title=f"{tag} notes")
        h.save_state(self.state)

    def maybe_audit(self) -> None:
        if "audit" in self.state.get("aux", {}):
            return
        now = h.utcnow()
        last = self.state.get("last_audit_at")
        if last and now - h.parse_time(last) < self.cfg.audit_interval:
            return
        brief = h.STATE / "audit-brief.md"
        text = f"""# Audit brief

Run: {self.cfg.run}
Base: {self.cfg.base_branch}
Deadline: {self.state.get('deadline_at')}
Acceptance: {h.ROOT / 'docs/project/experiment/acceptance.md'}
Audit: {h.STATE / 'audit.md'}

Read experiment/goal.md, docs/project/experiment/plan.md, the merged pull requests, the
open issues and the recent test output. Check the goal progress, the honesty of the tests,
the policy rules and the server smoke path. Write the audit. Update the acceptance file
with observed evidence only.
"""
        h.atomic_write(brief, text)
        prompt = h.render_prompt(
            "audit",
            RUN=self.cfg.run,
            BASE=self.cfg.base_branch,
            DEADLINE=self.state.get("deadline_at"),
            BRIEF=brief,
            AUDIT=h.STATE / "audit.md",
        )
        self.state.setdefault("aux", {})["audit"] = {"started_at": h.iso()}
        self.start_job("audit", "auditor", prompt, h.ROOT, files=[brief], title=f"{self.cfg.run} audit")
        h.save_state(self.state)

    def maybe_dashboard(self) -> None:
        now = h.utcnow()
        last = self.state.get("last_dashboard_at")
        if last and now - h.parse_time(last) < DASHBOARD_EVERY:
            return
        self.state["last_dashboard_at"] = h.iso()
        try:
            issues.dashboard(self.state, self.cfg)
        except (RuntimeError, ValueError) as error:
            h.append_event(self.state, "error", f"the dashboard update failed: {error}")

    def reconcile(self) -> None:
        active = self.state.get("active", {})
        for key, entry in list(active.items()):
            number = int(key)
            try:
                value = h.issue(number)
            except RuntimeError:
                self.requeue(number, "the issue cannot be read")
                continue
            if value.get("state") == "CLOSED":
                h.append_event(self.state, "reconcile", f"#{number} is closed; drop it")
                closed_pr = h.pr_for_branch(entry["branch"]) if entry.get("branch") else None
                active.pop(key, None)
                if closed_pr and closed_pr.get("state") == "MERGED":
                    h.remove_worktree(self.cfg, number, entry.get("branch", ""))
                continue
            path = Path(entry.get("worktree", ""))
            pr_value = None
            if entry.get("branch"):
                pr_value = h.pr_for_branch(entry["branch"])
            if pr_value and pr_value.get("state") == "MERGED":
                issues.done(number, int(pr_value["number"]), self.cfg)
                h.remove_worktree(self.cfg, number, entry.get("branch", ""))
                active.pop(key, None)
                continue
            if pr_value and pr_value.get("state") == "OPEN":
                if pr_value.get("baseRefName") and pr_value["baseRefName"] != self.cfg.base_branch:
                    self.block(number, f"the pull request targets {pr_value['baseRefName']}, not {self.cfg.base_branch}")
                    continue
                entry["pr"] = pr_value["number"]
                review = h.JOBS / str(number) / "review.md"
                head = pr_value.get("headRefOid", "")
                if review.exists() and f"HEAD: {head}" in review.read_text(encoding="utf-8") and "VERDICT: pass" in review.read_text(encoding="utf-8"):
                    entry["reviewed_head"] = head
                    entry["stage"] = "shipping"
                    entry["job"] = None
                else:
                    entry["stage"] = "reviewing"
                    entry["job"] = None
                continue
            if path.exists() and not h.dirty(path) and h.commits_ahead(path, self.cfg.base_branch):
                entry["stage"] = "reviewing"
                entry["job"] = None
            elif path.exists() and h.dirty(path):
                entry["stage"] = "repairing"
                entry["job"] = None
                entry["failure"] = "the worktree was dirty after a restart"
            else:
                active.pop(key, None)
                issues.stage(number, "exp-ready")
        h.save_state(self.state)

    def recover_orphans(self) -> None:
        active = {int(key) for key in self.state.get("active", {})}
        for item in issues.open_issues(self.cfg):
            if item["number"] in active:
                continue
            if not any(label in item["labels"] for label in ("exp-active", "exp-review", "exp-ship")):
                continue
            h.append_event(self.state, "recover", f"requeue orphaned issue #{item['number']}")
            issues.stage(item["number"], "exp-ready")

    def advance_active(self) -> None:
        for key, entry in list(self.state.get("active", {}).items()):
            if entry.get("job") and entry["job"] in self.jobs:
                continue
            number = int(key)
            stage = entry.get("stage")
            if stage == "reviewing":
                self.start_review(number)
            elif stage == "shipping":
                self.start_ship(number)
            elif stage == "repairing":
                self.start_repair(number, entry.get("failure") or "resume after a restart")
            elif stage == "implementing":
                path = Path(entry.get("worktree", ""))
                if path.exists() and h.commits_ahead(path, self.cfg.base_branch) and not h.dirty(path):
                    self.start_review(number)
                elif path.exists() and h.dirty(path):
                    self.start_repair(number, "resume a dirty worktree")
                else:
                    value = h.issue(number)
                    self.start_implement(
                        {
                            "number": number,
                            "title": value.get("title", ""),
                            "role": entry.get("role", "minigame-server"),
                            "area": entry.get("area", ""),
                            "body": value.get("body", ""),
                            "goal": entry.get("title", ""),
                        }
                    )

    def commit_docs(self) -> None:
        current = h.git("branch", "--show-current", check=False)
        if current != self.cfg.base_branch:
            h.append_event(self.state, "docs", f"the checkout is on {current or 'a detached head'}; skip the docs push")
            return
        h.git("fetch", "origin", self.cfg.base_branch, "--prune", check=False)
        status = h.run(["git", "status", "--porcelain"], cwd=h.ROOT, check=False).stdout.strip()
        allowed = ("docs/project/experiment/", "experiment/goal.md")
        if status:
            lines = [
                line for line in status.splitlines() if not any(path in line for path in allowed)
            ]
            if lines:
                h.append_event(self.state, "docs", "the main checkout is dirty outside the experiment docs")
                return
            h.run(["git", "add", "docs/project/experiment", "experiment/goal.md"], cwd=h.ROOT, check=False)
            h.run(
                ["git", "commit", "-m", "docs(experiment): record the goal, the live plan and the evidence"],
                cwd=h.ROOT,
                check=False,
            )
        pull = h.run(
            ["git", "pull", "--rebase", "origin", self.cfg.base_branch],
            cwd=h.ROOT,
            check=False,
        )
        if pull.returncode != 0:
            h.run(["git", "rebase", "--abort"], cwd=h.ROOT, check=False)
            h.append_event(self.state, "docs", f"the docs rebase failed: {pull.stderr[-1000:]}")
            return
        ahead = h.git("rev-list", "--count", f"origin/{self.cfg.base_branch}..HEAD", check=False)
        if ahead in ("", "0"):
            return
        result = h.run(["git", "push", "origin", self.cfg.base_branch], cwd=h.ROOT, check=False)
        if result.returncode != 0:
            h.append_event(self.state, "docs", f"the docs push failed: {result.stderr[-1000:]}")
        else:
            h.append_event(self.state, "docs", "the experiment docs are pushed")

    def finish(self, reason: str) -> None:
        if self.state.get("finished"):
            return
        h.append_event(self.state, "finish", f"start the final sequence: {reason}")
        deadline = h.utcnow() + h.parse_duration("10m")
        while self.jobs and h.utcnow() < deadline:
            self.poll_jobs()
            time.sleep(5)
        for name, job in list(self.jobs.items()):
            job.stop()
            self.finish_job(name, job, -1)
        self.commit_docs()
        self.final_audit()
        self.final_release(reason)
        self.state["finished"] = True
        self.state["finished_at"] = h.iso()
        self.state["stop_reason"] = reason
        try:
            issues.dashboard(self.state, self.cfg)
        except (RuntimeError, ValueError):
            pass
        h.notify(f"{self.cfg.run}: finished ({reason}). The final release is on the branch.")
        h.save_state(self.state)

    def final_audit(self) -> None:
        h.reload_env_file()
        prompt = h.render_prompt(
            "audit",
            RUN=self.cfg.run,
            BASE=self.cfg.base_branch,
            DEADLINE=self.state.get("deadline_at"),
            BRIEF=h.STATE / "audit-brief.md",
            AUDIT=h.STATE / "audit-final.md",
        )
        job = h.Job(
            name="audit-final",
            agent="auditor",
            prompt=prompt,
            cwd=h.ROOT,
            files=[h.STATE / "audit-brief.md"] if (h.STATE / "audit-brief.md").exists() else [],
            title=f"{self.cfg.run} final audit",
            timeout=h.parse_duration("45m").total_seconds(),
        )
        while job.poll() is None:
            time.sleep(5)
        h.record_usage(self.state, job)
        h.append_event(self.state, "audit", f"the final audit exited {job.poll()}")
        self.commit_docs()

    def final_release(self, reason: str) -> None:
        tag = release.next_tag(self.cfg, final=True)
        if tag in release.tags(self.cfg):
            h.append_event(self.state, "release", "the final release already exists")
            return
        header, _ = h.parse_goal()
        notes = h.STATE / "release-notes-final.md"
        text = [
            f"# {self.cfg.run} - Final",
            "",
            f"The run stopped because: {reason}.",
            "",
            "## The goal",
            "",
            header.get("status", "draft"),
            "",
            "## The work",
            "",
            release.fallback_notes(self.cfg, tag, final=True),
            "",
            "## Evidence",
            "",
            "Read docs/project/experiment/acceptance.md on the branch.",
            "",
        ]
        audit = h.STATE / "audit-final.md"
        if audit.exists():
            text += ["## The final audit", "", audit.read_text(encoding="utf-8")[:12000], ""]
        h.atomic_write(notes, "\n".join(text))
        try:
            url = release.publish(
                self.cfg,
                tag,
                f"{self.cfg.run} - Final",
                notes,
                final=True,
            )
            h.append_event(self.state, "release", f"published {tag}: {url}")
        except (RuntimeError, ValueError) as error:
            h.append_event(self.state, "error", f"the final release failed: {error}")


def check() -> int:
    cfg = h.config()
    header, goal_text = h.parse_goal()
    failures = []
    print(f"run: {cfg.run}")
    print(f"base branch: {cfg.base_branch}")
    print(f"goal status: {cfg.goal_status}")
    print(f"workers: {cfg.max_workers}, ready limit: {cfg.max_ready}")
    print(f"duration: {h.human_duration(cfg.duration)}, deadline: {cfg.deadline or 'from the first start'}")
    print(f"worktree root: {cfg.worktree_root}")
    if cfg.goal_status != "ready":
        failures.append("experiment/goal.md is not ready")
    if "Write one paragraph here" in goal_text:
        failures.append("the mission is still the template")
    try:
        h.assert_experiment_branch(cfg.base_branch)
    except SystemExit as error:
        failures.append(str(error))
    for command in (["git", "--version"], ["gh", "--version"], ["opencode", "--version"], [sys.executable, "--version"]):
        result = h.run(command, check=False)
        if result.returncode != 0:
            failures.append(f"{command[0]} is not available")
    auth = h.run(["gh", "auth", "status"], check=False)
    if auth.returncode != 0:
        failures.append("gh is not authenticated")
    branch = h.git("branch", "--show-current", check=False)
    print(f"current branch: {branch or 'detached'}")
    if not branch:
        failures.append("the checkout is detached")
    elif branch != cfg.base_branch:
        failures.append(f"the checkout is on {branch}, not {cfg.base_branch}")
    if h.run(["cargo", "nextest", "--version"], check=False).returncode != 0:
        failures.append("cargo-nextest is not available")
    free = shutil_disk_free(h.ROOT)
    print(f"free disk: {free / (1024 ** 3):.1f} GiB")
    if free < 20 * 1024 ** 3:
        failures.append("less than 20 GiB free")
    if failures:
        print("doctor: blocked")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("doctor: ready")
    return 0


def shutil_disk_free(path: Path) -> int:
    import shutil

    return shutil.disk_usage(path).free


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate the environment and the goal")
    parser.add_argument("--once", action="store_true", help="prepare and run one tick")
    parser.add_argument("--finish", action="store_true", help="write the final audit and release")
    args = parser.parse_args(argv)
    if args.check:
        return check()
    cfg = h.config()
    _, goal_text = h.parse_goal()
    if cfg.goal_status != "ready" or "Write one paragraph here" in goal_text:
        print("experiment/goal.md is not ready; write the mission and set status: ready", file=sys.stderr)
        return 2
    supervisor = Supervisor(cfg, once=args.once)
    signal.signal(signal.SIGTERM, supervisor.request_stop)
    signal.signal(signal.SIGINT, supervisor.request_stop)
    with h.RunLock(h.STATE / "autopilot.lock"):
        if args.finish:
            supervisor.prepare()
            supervisor.finish("finish requested")
            return 0
        try:
            supervisor.run()
        except Exception as error:  # noqa: BLE001 - the supervisor must report and restart
            h.append_event(supervisor.state, "fatal", f"{type(error).__name__}: {error}")
            h.save_state(supervisor.state)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
