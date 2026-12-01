"""Tests of harvest.py on a hand-made transcript in the shape Claude Code writes.

Run: python3 -m unittest test_harvest -v   (from this directory)
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "harvest.py"
REPORT = "The report. " + "It found three things worth trying and says why. " * 12
BRIEF = "Research task: find cheap ways to score the toy."


def transcript(path):
    def user(text, ts):
        return {"type": "user", "timestamp": ts, "message": {"role": "user", "content": text}}

    def call(tid, desc, prompt, ts):
        return {"type": "assistant", "timestamp": ts, "message": {"role": "assistant", "content": [
            {"type": "tool_use", "id": tid, "name": "Agent",
             "input": {"description": desc, "prompt": prompt}}]}}

    def result(tid, text, ts):
        return {"type": "user", "timestamp": ts, "isMeta": True, "message": {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": tid, "content": [{"type": "text", "text": text}]}]}}

    lines = [
        user("climb the toy score please", "2026-01-05T10:00:00.000Z"),
        call("toolu_a", "Research: toy metrics", BRIEF, "2026-01-05T10:01:00.000Z"),
        result("toolu_a", REPORT, "2026-01-05T10:05:00.000Z"),
        {"type": "attachment", "timestamp": "2026-01-05T10:06:00.000Z",
         "attachment": {"type": "queued_command", "prompt": "what about looping the scorer twice"}},
        call("toolu_b", "Fix the build", "make it compile", "2026-01-05T10:07:00.000Z"),
        result("toolu_b", "Done. " * 100, "2026-01-05T10:09:00.000Z"),
    ]
    path.write_text("".join(json.dumps(l) + "\n" for l in lines))


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)


class Harvest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.backlog = root / "backlog"
        self.backlog.mkdir()
        self.sessions = root / "sessions"
        self.sessions.mkdir()
        transcript(self.sessions / "0123abcd-session.jsonl")

    def tearDown(self):
        self.tmp.cleanup()

    def reports(self):
        d = self.backlog / "reports"
        return sorted(p.name for p in d.iterdir()) if d.exists() else []

    def test_saves_a_research_report_brief_first(self):
        r = run("--dir", self.backlog, self.sessions)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.reports(), ["2026-01-05T1001_research-toy-metrics.md"])
        text = (self.backlog / "reports" / self.reports()[0]).read_text()
        self.assertLess(text.index(BRIEF), text.index("It found three things"))

    def test_skips_what_is_already_saved_and_non_research_agents(self):
        run("--dir", self.backlog, self.sessions)
        r = run("--dir", self.backlog, self.sessions)
        self.assertIn("0 new", r.stdout)
        self.assertEqual(len(self.reports()), 1)
        self.assertFalse(any("fix-the-build" in n for n in self.reports()))

    def test_said_lists_typed_and_queued_lines_since_a_day(self):
        out = run("--dir", self.backlog, "--said", "2026-01-01", self.sessions).stdout
        self.assertIn("climb the toy score please", out)
        self.assertIn("what about looping the scorer twice", out)
        self.assertNotIn("Research task", out)
        later = run("--dir", self.backlog, "--said", "2026-02-01", self.sessions).stdout
        self.assertEqual(later.strip(), "")

    def test_needs_a_transcript_directory(self):
        r = run("--dir", self.backlog)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("usage", r.stderr)
        self.assertEqual(self.reports(), [])
        r = run("--dir", self.backlog, "--said", "2026-01-01")
        self.assertNotEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
