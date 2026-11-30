#!/usr/bin/env python3
"""Shared helpers for the autonomous week.

The module holds the paths, the configuration, the GitHub calls, the OpenCode
subprocesses, the worktrees and the state file. The supervisor, the issue queue
and the release tool all use it. Only the Python standard library is required.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[2]
EXPERIMENT = ROOT / "experiment"
STATE = EXPERIMENT / "state"
LOGS = EXPERIMENT / "logs"
JOBS = STATE / "jobs"
RUN_FILE = STATE / "run.json"

RUN_LABEL = "experiment"
DASHBOARD_LABEL = "experiment-dashboard"
STAGES = ("exp-ready", "exp-active", "exp-review", "exp-ship", "exp-blocked", "exp-done")
PROTECTED = (
    ".github/",
    "xtask/",
    ".config/",
    "clippy.toml",
    "AGENTS.md",
    "scripts/experiment/",
    ".opencode/",
    "experiment/goal.md",
)


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def iso(moment: datetime | None = None) -> str:
    return (moment or utcnow()).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_time(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def parse_duration(text: str) -> timedelta:
    match = re.fullmatch(r"\s*(\d+)\s*([smhdw])\s*", text or "")
    if not match:
        raise ValueError(f"not a duration: {text!r}")
    amount = int(match.group(1))
    unit = match.group(2)
    seconds = {"s": 1, "m": 60, "h": 3600, "d": 86400, "w": 604800}[unit]
    if amount <= 0:
        raise ValueError(f"a duration must be positive: {text!r}")
    return timedelta(seconds=amount * seconds)


def human_duration(delta: timedelta) -> str:
    seconds = max(0, int(delta.total_seconds()))
    days, seconds = divmod(seconds, 86400)
    hours, seconds = divmod(seconds, 3600)
    minutes, _ = divmod(seconds, 60)
    if days:
        return f"{days}d {hours}h"
    if hours:
        return f"{hours}h {minutes}m"
    return f"{minutes}m"


def slug(text: str, limit: int = 48) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return (cleaned[:limit].rstrip("-") or "task")


def parse_goal(path: Path | None = None) -> tuple[dict[str, str], str]:
    path = path or EXPERIMENT / "goal.md"
    text = path.read_text(encoding="utf-8")
    header: dict[str, str] = {}
    for line in text.splitlines():
        if line.startswith("## "):
            break
        match = re.match(r"^([a-z_]+):\s*(.*?)\s*$", line, re.IGNORECASE)
        if match:
            header[match.group(1).lower()] = match.group(2)
    return header, text


def load_env_file(path: Path | None = None) -> None:
    path = path or EXPERIMENT / "config.env"
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def reload_env_file(path: Path | None = None) -> None:
    path = path or EXPERIMENT / "config.env"
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            os.environ[key] = value


@dataclass(frozen=True)
class Config:
    run: str
    base_branch: str
    duration: timedelta
    max_workers: int
    max_ready: int
    plan_interval: timedelta
    release_interval: timedelta
    audit_interval: timedelta
    tick: timedelta
    step_timeout: timedelta
    max_cost_usd: float
    deadline: datetime | None
    worktree_root: Path
    model: str | None
    goal_status: str

    @property
    def run_label(self) -> str:
        return f"run-{self.run}"

    @property
    def tag_prefix(self) -> str:
        return "exp-" + self.run.replace("week-", "w") + "-"

    @property
    def default_deadline(self) -> datetime:
        return utcnow() + self.duration


def config() -> Config:
    load_env_file()
    header, _ = parse_goal()
    status = header.get("status", "draft").lower()
    base = os.environ.get("EXPERIMENT_BASE_BRANCH") or header.get("base_branch", "experiment/week-1")
    run = os.environ.get("EXPERIMENT_RUN") or header.get("run", "week-1")

    def number(name: str, default: int) -> int:
        value = os.environ.get(f"EXPERIMENT_{name.upper()}") or header.get(name) or str(default)
        return int(value)

    def duration(name: str, default: str) -> timedelta:
        value = os.environ.get(f"EXPERIMENT_{name.upper()}") or header.get(name) or default
        return parse_duration(value)

    raw_deadline = os.environ.get("EXPERIMENT_DEADLINE") or header.get("deadline") or ""
    deadline = parse_time(raw_deadline) if raw_deadline else None
    raw_cost = os.environ.get("EXPERIMENT_MAX_COST_USD") or header.get("max_cost_usd") or "0"
    worktree_root = Path(
        os.environ.get("EXPERIMENT_WORKTREE_ROOT")
        or header.get("worktree_root")
        or (ROOT.parent / "hype-engine-worktrees" / run)
    ).expanduser()

    ensure_dirs()
    return Config(
        run=run,
        base_branch=base,
        duration=duration("duration", "7d"),
        max_workers=number("max_workers", 3),
        max_ready=number("max_ready", 5),
        plan_interval=duration("plan_interval", "6h"),
        release_interval=duration("release_interval", "24h"),
        audit_interval=duration("audit_interval", "24h"),
        tick=duration("tick", "30s"),
        step_timeout=duration("step_timeout", "3h"),
        max_cost_usd=float(raw_cost),
        deadline=deadline,
        worktree_root=worktree_root,
        model=os.environ.get("EXPERIMENT_MODEL") or None,
        goal_status=status,
    )


def ensure_dirs() -> None:
    for path in (EXPERIMENT, STATE, LOGS, JOBS):
        path.mkdir(parents=True, exist_ok=True)


def assert_experiment_branch(branch: str) -> None:
    if not branch or branch in ("main", "master"):
        raise SystemExit(f"refusing to work on {branch!r}: the experiment needs its own branch")
    if not branch.startswith("experiment/") and not os.environ.get("EXPERIMENT_ALLOW_BASE"):
        raise SystemExit(
            f"refusing base branch {branch!r}: expected a branch under experiment/ "
            "(set EXPERIMENT_ALLOW_BASE=1 to override)"
        )


def platform_command(command: list[str]) -> list[str]:
    """Resolve a command on Windows, where a CLI is often a .cmd or .ps1 shim."""
    if os.name != "nt" or not command:
        return command
    resolved = shutil.which(command[0])
    if not resolved:
        return command
    lower = resolved.lower()
    if lower.endswith((".cmd", ".bat")):
        return ["cmd", "/c", resolved, *command[1:]]
    if lower.endswith(".ps1"):
        return [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            resolved,
            *command[1:],
        ]
    return [resolved, *command[1:]]


def run(
    command: list[str],
    cwd: Path | None = None,
    timeout: float | None = None,
    env: dict[str, str] | None = None,
    check: bool = True,
) -> subprocess.CompletedProcess[str]:
    child_env = os.environ.copy()
    if env:
        child_env.update(env)
    command = platform_command(command)
    try:
        result = subprocess.run(
            command,
            cwd=str(cwd or ROOT),
            timeout=timeout,
            env=child_env,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as error:
        if check:
            raise RuntimeError(f"{command[0]} is not on PATH") from error
        return subprocess.CompletedProcess(command, 127, "", f"{command[0]} is not on PATH")
    except OSError as error:
        if check:
            raise RuntimeError(f"{' '.join(command)} cannot start: {error}") from error
        return subprocess.CompletedProcess(command, 126, "", str(error))
    if check and result.returncode != 0:
        detail = (result.stderr or result.stdout or "").strip()
        raise RuntimeError(f"{' '.join(command)} failed ({result.returncode}): {detail[-4000:]}")
    return result


def git(*args: str, cwd: Path | None = None, check: bool = True) -> str:
    return run(["git", *args], cwd=cwd, check=check).stdout.strip()


def gh(*args: str, cwd: Path | None = None, check: bool = True) -> str:
    return run(["gh", *args], cwd=cwd, check=check).stdout.strip()


def gh_json(*args: str, cwd: Path | None = None) -> Any:
    text = gh(*args, cwd=cwd)
    return json.loads(text) if text else None


def repo_slug() -> str:
    return gh("repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner")


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    os.replace(temporary, path)


def write_json(path: Path, value: Any) -> None:
    atomic_write(path, json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def read_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def load_state() -> dict[str, Any] | None:
    return read_json(RUN_FILE)


def save_state(state: dict[str, Any]) -> None:
    write_json(RUN_FILE, state)


def initial_state(cfg: Config) -> dict[str, Any]:
    started = utcnow()
    deadline = cfg.deadline or (started + cfg.duration)
    return {
        "run": cfg.run,
        "base_branch": cfg.base_branch,
        "started_at": iso(started),
        "deadline_at": iso(deadline),
        "finished": False,
        "finished_at": None,
        "stop_reason": None,
        "last_plan_at": None,
        "last_release_at": None,
        "last_audit_at": None,
        "last_dashboard_at": None,
        "release_number": 0,
        "baseline_released": False,
        "active": {},
        "aux": {},
        "usage": {"cost_usd": 0.0, "tokens": 0, "steps": 0},
        "events": [],
        "failures": {},
        "backoff_until": None,
    }


def append_event(state: dict[str, Any], kind: str, message: str, **extra: Any) -> None:
    event = {"at": iso(), "kind": kind, "message": message}
    event.update(extra)
    events = state.setdefault("events", [])
    events.append(event)
    del events[:-100]
    line = json.dumps(event, ensure_ascii=False)
    try:
        LOGS.mkdir(parents=True, exist_ok=True)
        with (LOGS / "autopilot.log").open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")
    except OSError:
        pass
    print(f"[{event['at']}] {kind}: {message}", flush=True)


def notify(text: str) -> None:
    url = os.environ.get("EXPERIMENT_WEBHOOK_URL")
    if not url:
        return
    payload = json.dumps({"content": text[:1900]}).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "hype-autopilot"},
        method="POST",
    )
    try:
        urllib.request.urlopen(request, timeout=15).close()
    except (urllib.error.URLError, OSError) as error:
        print(f"notify: {error}", file=sys.stderr, flush=True)


def render_prompt(name: str, **values: Any) -> str:
    path = Path(__file__).resolve().parent / "prompts" / f"{name}.md"
    text = path.read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", str(value))
    missing = re.findall(r"\{\{[A-Z_]+\}\}", text)
    if missing:
        raise ValueError(f"prompt {name} has unfilled placeholders: {sorted(set(missing))}")
    return text


class Job:
    """One OpenCode subprocess with a log file and a timeout."""

    def __init__(
        self,
        name: str,
        agent: str,
        prompt: str,
        cwd: Path,
        files: Iterable[Path] = (),
        title: str | None = None,
        timeout: float | None = None,
    ) -> None:
        self.name = name
        self.agent = agent
        self.cwd = Path(cwd)
        self.started = time.monotonic()
        self.started_at = iso()
        self.timeout = timeout
        self.timed_out = False
        self.log_path = LOGS / f"{name}-{self.started_at.replace(':', '')}.jsonl"
        command = [
            "opencode",
            "run",
            "--standalone",
            "--agent",
            agent,
            "--auto",
            "--archived",
            "--format",
            "json",
        ]
        if title:
            command += ["--title", title]
        model = os.environ.get("EXPERIMENT_MODEL")
        if model:
            command += ["--model", model]
        for file in files:
            command += ["--file", str(file)]
        command.append(prompt)
        self.command = platform_command(command)
        self.log = self.log_path.open("w", encoding="utf-8")
        self.process = subprocess.Popen(
            self.command,
            cwd=str(self.cwd),
            stdout=self.log,
            stderr=subprocess.STDOUT,
            env=os.environ.copy(),
            start_new_session=os.name == "posix",
            text=True,
        )

    def poll(self) -> int | None:
        code = self.process.poll()
        if code is None and self.timeout is not None:
            if time.monotonic() - self.started > self.timeout:
                self.stop()
                self.timed_out = True
                return self.process.poll()
        return code

    def stop(self) -> None:
        if self.process.poll() is not None:
            return
        try:
            if os.name == "posix":
                os.killpg(os.getpgid(self.process.pid), signal.SIGTERM)
            else:
                subprocess.run(
                    ["taskkill", "/F", "/T", "/PID", str(self.process.pid)],
                    capture_output=True,
                    text=True,
                )
        except (ProcessLookupError, PermissionError, OSError):
            try:
                self.process.terminate()
            except OSError:
                pass
        try:
            self.process.wait(timeout=20)
        except subprocess.TimeoutExpired:
            try:
                self.process.kill()
            except OSError:
                pass

    def close(self) -> None:
        try:
            self.log.close()
        except OSError:
            pass

    def tail(self, lines: int = 60) -> str:
        self.close()
        try:
            content = self.log_path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            return ""
        return "\n".join(content[-lines:])

    def usage(self) -> tuple[float, int, int, int, int, int, str | None]:
        self.close()
        cost = 0.0
        input_tokens = 0
        cache_read_tokens = 0
        cache_write_tokens = 0
        output_tokens = 0
        steps = 0
        session = None
        try:
            lines = self.log_path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            return (
                cost,
                input_tokens,
                cache_read_tokens,
                cache_write_tokens,
                output_tokens,
                steps,
                session,
            )
        for line in lines:
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            session = session or event.get("sessionID")
            part = event.get("part") or {}
            if event.get("type") == "step_finish":
                steps += 1
                value = part.get("cost")
                if isinstance(value, (int, float)):
                    cost += float(value)
                usage = part.get("tokens") or {}
                if isinstance(usage, dict):
                    cache = usage.get("cache") or {}
                    input_tokens += int(usage.get("input", 0))
                    cache_read_tokens += int(cache.get("read", 0))
                    cache_write_tokens += int(cache.get("write", 0))
                    output_tokens += int(usage.get("output", 0)) + int(usage.get("reasoning", 0))
        return (
            cost,
            input_tokens,
            cache_read_tokens,
            cache_write_tokens,
            output_tokens,
            steps,
            session,
        )


IN_PRICE_PER_M = 0.036
OUT_PRICE_PER_M = 0.50
CACHE_READ_PRICE_PER_M = 0.0036


def priced_cost(
    input_tokens: int,
    cache_read_tokens: int,
    cache_write_tokens: int,
    output_tokens: int,
) -> float:
    return round(
        (input_tokens + cache_write_tokens) / 1_000_000 * IN_PRICE_PER_M
        + cache_read_tokens / 1_000_000 * CACHE_READ_PRICE_PER_M
        + output_tokens / 1_000_000 * OUT_PRICE_PER_M,
        6,
    )


def record_usage(state: dict[str, Any], job: Job) -> None:
    (
        provider_cost,
        input_tokens,
        cache_read_tokens,
        cache_write_tokens,
        output_tokens,
        steps,
        session,
    ) = job.usage()
    usage = state.setdefault("usage", {"cost_usd": 0.0, "tokens": 0, "steps": 0})
    usage["cost_usd"] = round(
        float(usage.get("cost_usd", 0.0))
        + priced_cost(input_tokens, cache_read_tokens, cache_write_tokens, output_tokens),
        6,
    )
    usage["provider_cost_usd"] = round(float(usage.get("provider_cost_usd", 0.0)) + provider_cost, 6)
    usage["tokens"] = (
        int(usage.get("tokens", 0))
        + input_tokens
        + cache_read_tokens
        + cache_write_tokens
        + output_tokens
    )
    usage["input_tokens"] = int(usage.get("input_tokens", 0)) + input_tokens
    usage["cache_read_tokens"] = int(usage.get("cache_read_tokens", 0)) + cache_read_tokens
    usage["cache_write_tokens"] = int(usage.get("cache_write_tokens", 0)) + cache_write_tokens
    usage["output_tokens"] = int(usage.get("output_tokens", 0)) + output_tokens
    usage["steps"] = int(usage.get("steps", 0)) + steps
    if session:
        usage["last_session"] = session


def budget_left(cfg: Config, state: dict[str, Any]) -> float | None:
    if cfg.max_cost_usd <= 0:
        return None
    return round(cfg.max_cost_usd - float(state.get("usage", {}).get("cost_usd", 0.0)), 4)


def worktree_path(cfg: Config, issue: int) -> Path:
    return cfg.worktree_root / f"{cfg.run}-{issue}"


def worktree_list() -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    current: dict[str, str] = {}
    for line in git("worktree", "list", "--porcelain").splitlines():
        if not line:
            if current:
                entries.append(current)
            current = {}
            continue
        key, _, value = line.partition(" ")
        current[key] = value
    if current:
        entries.append(current)
    return entries


def branch_exists(branch: str) -> bool:
    return run(["git", "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}"], check=False).returncode == 0


def remote_branch_exists(branch: str) -> bool:
    return run(
        ["git", "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{branch}"], check=False
    ).returncode == 0


def ensure_worktree(cfg: Config, issue: int, title: str) -> tuple[Path, str]:
    slug_text = slug(title)
    branch = f"agent/{issue}-{slug_text}"
    path = worktree_path(cfg, issue)
    git("fetch", "origin", cfg.base_branch, "--prune")
    if path.exists():
        for entry in worktree_list():
            if Path(entry.get("worktree", "")).resolve() == path.resolve():
                return path, branch
        raise RuntimeError(f"the path {path} exists and is not a worktree")
    path.parent.mkdir(parents=True, exist_ok=True)
    if branch_exists(branch):
        git("worktree", "add", str(path), branch)
    elif remote_branch_exists(branch):
        git("worktree", "add", str(path), f"origin/{branch}")
    else:
        git("worktree", "add", "-b", branch, str(path), f"origin/{cfg.base_branch}")
    return path, branch


def remove_worktree(cfg: Config, issue: int, branch: str) -> None:
    path = worktree_path(cfg, issue)
    if path.exists():
        status = run(["git", "status", "--porcelain"], cwd=path, check=False).stdout.strip()
        if status:
            return
        run(["git", "worktree", "remove", str(path)], check=False)
    run(["git", "worktree", "prune"], check=False)
    run(["git", "branch", "-D", branch], check=False)


def head(path: Path) -> str:
    return git("rev-parse", "HEAD", cwd=path)


def commits_ahead(path: Path, base_branch: str) -> int:
    text = git("rev-list", "--count", f"origin/{base_branch}..HEAD", cwd=path, check=False)
    return int(text or 0)


def dirty(path: Path) -> bool:
    return bool(run(["git", "status", "--porcelain"], cwd=path, check=False).stdout.strip())


def diff_files(path: Path, base_branch: str) -> list[str]:
    text = git("diff", "--name-only", f"origin/{base_branch}...HEAD", cwd=path, check=False)
    return [line for line in text.splitlines() if line.strip()]


def diff_stats(path: Path, base_branch: str) -> tuple[int, int, int]:
    text = git("diff", "--numstat", f"origin/{base_branch}...HEAD", cwd=path, check=False)
    added = deleted = 0
    files = 0
    for line in text.splitlines():
        parts = line.split("\t")
        if len(parts) != 3:
            continue
        files += 1
        if parts[0].isdigit():
            added += int(parts[0])
        if parts[1].isdigit():
            deleted += int(parts[1])
    return added, deleted, files


def crate_groups(files: Iterable[str]) -> list[str]:
    groups = set()
    for file in files:
        parts = file.split("/")
        if len(parts) > 2 and parts[0] == "crates":
            groups.add(parts[1])
    return sorted(groups)


def protected_files(files: Iterable[str]) -> list[str]:
    return [file for file in files if any(file == p or file.startswith(p) for p in PROTECTED)]


def manifest_files(files: Iterable[str]) -> list[str]:
    return [
        file
        for file in files
        if file == "Cargo.lock" or file == "Cargo.toml" or file.endswith("/Cargo.toml")
    ]


def new_crates(path: Path, base_branch: str, files: Iterable[str]) -> list[str]:
    changed = {
        file.split("/")[1]
        for file in files
        if file.startswith("crates/") and len(file.split("/")) > 2
    }
    if not changed:
        return []
    listing = git("ls-tree", "-d", "--name-only", f"origin/{base_branch}", "crates/", cwd=path, check=False)
    existing = {line.rstrip("/").split("/")[-1] for line in listing.splitlines() if line.strip()}
    return sorted(changed - existing)


def issue(n: int) -> dict[str, Any]:
    return gh_json(
        "issue",
        "view",
        str(n),
        "--json",
        "number,title,body,state,labels,createdAt,updatedAt,closedAt,url",
    )


def issue_closed(n: int) -> bool:
    result = run(["gh", "issue", "view", str(n), "--json", "state"], check=False)
    if result.returncode != 0:
        return False
    try:
        return json.loads(result.stdout or "{}").get("state") == "CLOSED"
    except json.JSONDecodeError:
        return False


def pr_for_branch(branch: str) -> dict[str, Any] | None:
    values = gh_json(
        "pr",
        "list",
        "--head",
        branch,
        "--state",
        "all",
        "--limit",
        "5",
        "--json",
        "number,state,isDraft,title,url,headRefOid,baseRefName,mergeStateStatus",
    )
    return values[0] if values else None


def pr(n: int) -> dict[str, Any]:
    return gh_json(
        "pr",
        "view",
        str(n),
        "--json",
        "number,state,isDraft,title,body,url,headRefOid,baseRefName,mergeStateStatus,mergedAt,labels",
    )


def pr_checks(n: int) -> list[dict[str, str]]:
    result = run(["gh", "pr", "checks", str(n), "--json", "name,bucket"], check=False)
    if result.returncode != 0 or not result.stdout.strip():
        return []
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        return []


def review_threads(n: int) -> list[dict[str, str]]:
    owner, name = repo_slug().split("/", 1)
    query = (
        "query($owner: String!, $name: String!, $number: Int!) {"
        " repository(owner: $owner, name: $name) { pullRequest(number: $number) {"
        " reviewThreads(first: 100) { nodes { id isResolved comments(first: 3) {"
        " nodes { body path line author { login } } } } } } } }"
    )
    result = run(
        [
            "gh",
            "api",
            "graphql",
            "-f",
            f"query={query}",
            "-f",
            f"owner={owner}",
            "-f",
            f"name={name}",
            "-F",
            f"number={n}",
            "--jq",
            ".data.repository.pullRequest.reviewThreads.nodes",
        ],
        check=False,
    )
    if result.returncode != 0 or not result.stdout.strip():
        return []
    try:
        nodes = json.loads(result.stdout)
    except json.JSONDecodeError:
        return []
    open_threads = []
    for node in nodes:
        if node.get("isResolved"):
            continue
        comments = (node.get("comments") or {}).get("nodes") or []
        body = "\n".join((comment.get("body") or "")[:1200] for comment in comments)
        open_threads.append({"id": node.get("id", ""), "body": body})
    return open_threads


def resolve_thread(thread_id: str) -> None:
    mutation = (
        "mutation($id: ID!) { resolveReviewThread(input: {threadId: $id}) {"
        " thread { id isResolved } } }"
    )
    gh("api", "graphql", "-f", f"query={mutation}", "-f", f"id={thread_id}")


def post_comment(n: int, body: str) -> None:
    path = STATE / f"comment-{n}.md"
    atomic_write(path, body)
    gh("pr", "comment", str(n), "--body-file", str(path))


def usage_summary(cfg: Config, state: dict[str, Any]) -> str:
    usage = state.get("usage", {})
    cost = float(usage.get("cost_usd", 0.0))
    tokens = int(usage.get("tokens", 0))
    spent_in = int(usage.get("input_tokens", 0))
    cached = int(usage.get("cache_read_tokens", 0))
    spent_out = int(usage.get("output_tokens", 0))
    if cfg.max_cost_usd > 0:
        head = f"${cost:.2f} estimated / ${cfg.max_cost_usd:.2f}"
    else:
        head = f"${cost:.2f} estimated"
    rate = f"in ${IN_PRICE_PER_M:.3f}, cache ${CACHE_READ_PRICE_PER_M:.4f}, out ${OUT_PRICE_PER_M:.2f} per 1M"
    return f"{head}, {tokens:,} tokens (in {spent_in:,}, cache {cached:,}, out {spent_out:,}; {rate})"


class RunLock:
    """One supervisor for one state directory."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.handle = None

    def __enter__(self) -> "RunLock":
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if os.name == "posix":
            import fcntl

            self.handle = self.path.open("a+", encoding="utf-8")
            try:
                fcntl.flock(self.handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as error:
                raise SystemExit(f"another supervisor holds {self.path}") from error
            self.handle.seek(0)
            self.handle.truncate()
            self.handle.write(str(os.getpid()))
            self.handle.flush()
        else:
            if self.path.exists():
                old = self.path.read_text(encoding="utf-8").strip()
                if old.isdigit() and pid_alive(int(old)):
                    raise SystemExit(f"another supervisor holds {self.path}")
            self.path.write_text(str(os.getpid()), encoding="utf-8")
        return self

    def __exit__(self, *_: Any) -> None:
        if self.handle is not None:
            try:
                self.handle.close()
            except OSError:
                pass
            return
        try:
            self.path.unlink()
        except OSError:
            pass


def pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True
