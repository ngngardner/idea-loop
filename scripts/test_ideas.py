"""Tests of ideas.py: each runs the script as a subprocess on a backlog in a temp dir.

Run: python3 -m unittest test_ideas -v   (from this directory)
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "ideas.py"

ENTRY = """### a cheaper probe of the thing
- status: open
- direction: measure
- source: arXiv 2401.00001 (Some Paper)
- idea: do the thing
- evidence: none
- reopen: an hour
"""


def run(*args, env=None):
    e = dict(os.environ)
    e.pop("IDEAS_DIR", None)
    e.update(env or {})
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                          capture_output=True, text=True, env=e)


class Backlog(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name) / "backlog"
        r = run("init", self.d, "--name", "toy", "--subject", "the scorer",
                "--directions", "measure,other")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)

    def tearDown(self):
        self.tmp.cleanup()

    def add(self, text, *flags):
        f = Path(self.tmp.name) / "new.md"
        f.write_text(text)
        return run("--dir", self.d, "add", f, *flags)

    def test_init_writes_a_self_contained_backlog(self):
        d = self.d
        cfg = json.loads((d / "directions.json").read_text())
        self.assertEqual(set(cfg["directions"]), {"measure", "other"})
        self.assertEqual((cfg["name"], cfg["subject"]), ("toy", "the scorer"))
        self.assertTrue((d / "ideas.py").exists() and (d / "harvest.py").exists())
        self.assertTrue((d / "reports").is_dir() and (d / "README.md").exists())
        self.assertIn("toy", (d / "README.md").read_text())
        self.assertEqual(run("--dir", d, "check").returncode, 0)
        # the copy inside the backlog works with no --dir at all
        r = subprocess.run([sys.executable, str(d / "ideas.py"), "counts"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("measure", r.stdout)

    def test_init_refuses_an_existing_backlog(self):
        before = (self.d / "directions.json").read_bytes()
        r = run("init", self.d, "--name", "x", "--subject", "y", "--directions", "a")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual((self.d / "directions.json").read_bytes(), before)

    def test_init_keeps_reports_that_are_already_there(self):
        d2 = Path(self.tmp.name) / "second"
        (d2 / "reports").mkdir(parents=True)
        (d2 / "reports" / "old.md").write_text("kept")
        r = run("init", d2, "--name", "t", "--subject", "s", "--directions", "a")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((d2 / "reports" / "old.md").read_text(), "kept")

    def test_commands_refuse_a_directory_without_directions(self):
        empty = Path(self.tmp.name) / "empty"
        empty.mkdir()
        for cmd in (["counts"], ["open"], ["check"], ["add", "nofile"]):
            r = run("--dir", empty, *cmd)
            self.assertNotEqual(r.returncode, 0, cmd)
            self.assertIn("init", r.stderr)
        self.assertEqual(list(empty.iterdir()), [])

    def test_the_directory_can_come_from_the_environment(self):
        r = run("counts", env={"IDEAS_DIR": str(self.d)})
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_add_gives_the_next_id_of_its_direction(self):
        self.assertEqual(self.add(ENTRY).returncode, 0)
        self.add(ENTRY.replace("2401.00001", "2401.00002").replace("cheaper", "second"))
        text = (self.d / "measure.md").read_text()
        self.assertIn("### measure-1: a cheaper probe of the thing", text)
        self.assertIn("### measure-2: a second probe of the thing", text)

    def test_add_refuses_a_malformed_file_whole(self):
        bad = ENTRY + "\n" + ENTRY.replace("2401.00001", "2401.00009").replace("cheaper", "broken") \
            .replace("- reopen: an hour\n", "")
        before = (self.d / "measure.md").read_text()
        r = self.add(bad)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("a broken probe of the thing", r.stderr)
        self.assertIn("reopen", r.stderr)
        self.assertEqual((self.d / "measure.md").read_text(), before)

    def test_add_refuses_an_unknown_direction(self):
        r = self.add(ENTRY.replace("direction: measure", "direction: speed"))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("measure, other", r.stderr)

    def test_add_prints_a_known_paper_beside_the_old_entry(self):
        self.add(ENTRY)
        again = ENTRY.replace("cheaper", "renamed")
        r = self.add(again)
        self.assertEqual(r.returncode, 0)
        self.assertIn("measure-1", r.stdout)
        self.assertNotIn("renamed", (self.d / "measure.md").read_text())
        self.add(again, "--force")
        self.assertIn("### measure-2: a renamed probe", (self.d / "measure.md").read_text())

    def test_set_changes_status_and_dates_the_evidence(self):
        self.add(ENTRY)
        r = run("--dir", self.d, "set", "measure-1", "dropped", "0.612 -> 0.609, inside noise 0.01")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = run("--dir", self.d, "show", "measure-1").stdout
        self.assertIn("- status: dropped", out)
        self.assertRegex(out, r"\[\d{4}-\d{2}-\d{2}, was open\] 0\.612")

    def test_open_lists_live_entries_only(self):
        self.add(ENTRY)
        self.add(ENTRY.replace("2401.00001", "2401.00002").replace("cheaper", "second"))
        run("--dir", self.d, "set", "measure-1", "dropped", "lost")
        out = run("--dir", self.d, "open").stdout
        self.assertIn("measure-2", out)
        self.assertNotIn("measure-1", out)

    def test_brief_lists_every_entry_and_the_subject(self):
        self.add(ENTRY)
        out = run("--dir", self.d, "brief", "measure").stdout
        self.assertIn("measure-1", out)
        self.assertIn("the scorer", out)
        self.assertIn("measure | other", out)
        self.assertIn(str(self.d), out)

    def test_check_fails_on_a_duplicate_id_or_bad_status(self):
        self.add(ENTRY)
        f = self.d / "measure.md"
        f.write_text(f.read_text() + "\n" + f.read_text().split("\n\n", 2)[-1])
        self.assertNotEqual(run("--dir", self.d, "check").returncode, 0)
        f.write_text(f.read_text().replace("- status: open", "- status: maybe"))
        r = run("--dir", self.d, "check")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("status", r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
