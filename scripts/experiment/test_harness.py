"""Unit tests for the supervisor helpers and the issue template."""

from __future__ import annotations

import json
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

import harness as h
import issues
import release


class DurationTest(unittest.TestCase):
    def test_parse(self) -> None:
        self.assertEqual(h.parse_duration("7d").total_seconds(), 604800)
        self.assertEqual(h.parse_duration("90m").total_seconds(), 5400)
        self.assertEqual(h.parse_duration("2h").total_seconds(), 7200)

    def test_reject(self) -> None:
        for value in ("", "7", "0d", "-1h", "week"):
            with self.assertRaises(ValueError):
                h.parse_duration(value)

    def test_human(self) -> None:
        self.assertEqual(h.human_duration(timedelta(days=2, hours=3)), "2d 3h")


class GoalTest(unittest.TestCase):
    def test_header_and_body(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "goal.md"
            path.write_text(
                "# Goal\n\nstatus: ready\nrun: week-1\nduration: 7d\n\n## Mission\n\nDo it.\n",
                encoding="utf-8",
            )
            header, body = h.parse_goal(path)
            self.assertEqual(header["status"], "ready")
            self.assertEqual(header["duration"], "7d")
            self.assertIn("Do it.", body)


class DiffTest(unittest.TestCase):
    def test_crate_groups(self) -> None:
        self.assertEqual(
            h.crate_groups(["crates/a/src/lib.rs", "crates/b/src/lib.rs"]),
            ["a", "b"],
        )
        self.assertEqual(h.crate_groups(["src/main.rs", "docs/x.md"]), [])
        self.assertEqual(h.crate_groups(["assets/x.json"]), [])

    def test_protected(self) -> None:
        self.assertEqual(
            h.protected_files([".github/workflows/x.yml", "src/main.rs", "AGENTS.md"]),
            [".github/workflows/x.yml", "AGENTS.md"],
        )
        self.assertEqual(h.protected_files(["src/main.rs"]), [])

    def test_manifests(self) -> None:
        self.assertEqual(
            h.manifest_files(["Cargo.toml", "crates/a/Cargo.toml", "src/main.rs", "Cargo.lock"]),
            ["Cargo.toml", "crates/a/Cargo.toml", "Cargo.lock"],
        )
        self.assertEqual(h.manifest_files(["src/main.rs"]), [])


class IssueTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.spec = h.ROOT / "docs/spec/experiment-queue-test.md"
        cls.spec.write_text(
            "# Queue test\n\n## 1. Rules\n\nA rule.\n\n## 2. Unresolved\n\nnone\n",
            encoding="utf-8",
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.spec.unlink(missing_ok=True)

    def data(self) -> dict[str, object]:
        return {
            "title": "[agent] Add the queue resource",
            "role": "minigame-server",
            "kind": "implementation",
            "area": "queue",
            "goal": "A player joins a queue and sees the size.",
            "context": "The lobby exists; the queue does not.",
            "decision": "A Queue resource and JoinQueue and LeaveQueue messages.",
            "scope": ["src/queue.rs (new)", "src/lib.rs"],
            "non_goals": ["No match start."],
            "acceptance": ["Two players join; the queue holds both."],
            "check": ["cargo nextest run -p mcrs"],
            "specification": "docs/spec/experiment-queue-test.md",
            "depends_on": [3],
            "risk": "Revert the commit.",
        }

    def test_validate(self) -> None:
        issues.validate(self.data(), h.config())

    def test_reject_open_decision(self) -> None:
        value = self.data()
        value["decision"] = "TBD"
        with self.assertRaises(ValueError):
            issues.validate(value, h.config())

    def test_roundtrip(self) -> None:
        body = issues.render_body(self.data())
        parsed = issues.parse_issue(
            {
                "number": 7,
                "title": "[agent] Add the queue resource",
                "body": body,
                "labels": [{"name": "exp-ready"}],
                "state": "OPEN",
                "url": "https://example.invalid/7",
            }
        )
        self.assertEqual(parsed["number"], 7)
        self.assertEqual(parsed["role"], "minigame-server")
        self.assertEqual(parsed["kind"], "implementation")
        self.assertEqual(parsed["area"], "queue")
        self.assertEqual(parsed["depends_on"], [3])
        self.assertIn("cargo nextest run -p mcrs", parsed["check"])

    def test_spec_ready(self) -> None:
        self.assertTrue(issues.spec_ready(self.spec))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "open.md"
            path.write_text("# Open\n\n## Unresolved\n\n- a question\n", encoding="utf-8")
            self.assertFalse(issues.spec_ready(path))
            path.write_text("# Open\n\n## Unresolved\n\nNone.\n", encoding="utf-8")
            self.assertTrue(issues.spec_ready(path))
            path.write_text("# Open\n\n## Unresolved\n\n\x60none\x60\n", encoding="utf-8")
            self.assertTrue(issues.spec_ready(path))
            path.write_text(
                "# Open\n\n- **Provenance:** source_suggested.\n",
                encoding="utf-8",
            )
            self.assertFalse(issues.spec_ready(path))

    def test_spec_issue(self) -> None:
        value = self.data()
        value["kind"] = "spec"
        value["role"] = "spec-author"
        value["area"] = "spec-queue"
        value["specification"] = "this issue writes the specification"
        value["depends_on"] = []
        issues.validate(value, h.config())


class EnvTest(unittest.TestCase):
    def test_reload(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.env"
            h.os.environ["EXPERIMENT_RELOAD_TEST"] = "old"
            path.write_text("EXPERIMENT_RELOAD_TEST=new\n", encoding="utf-8")
            h.reload_env_file(path)
            self.assertEqual(h.os.environ["EXPERIMENT_RELOAD_TEST"], "new")
            del h.os.environ["EXPERIMENT_RELOAD_TEST"]


class StateTest(unittest.TestCase):
    def test_atomic_json(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "state.json"
            h.write_json(path, {"a": 1})
            self.assertEqual(h.read_json(path), {"a": 1})
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), {"a": 1})


class ReleaseTest(unittest.TestCase):
    def test_night_number(self) -> None:
        cfg = h.config()
        self.assertEqual(release.night_number(cfg.tag_prefix + "night-03", cfg), 3)
        self.assertIsNone(release.night_number("other", cfg))


if __name__ == "__main__":
    unittest.main()
