"""Exercise the actual checklist against disposable records and inputs."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import hero_progress as hp


class HeroReview(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.rules = self.root / "workflow.md"
        self.rules.write_bytes((hp.HEROES / "workflow.md").read_bytes())
        self.enterContext(patch.multiple(hp, RECORDS=self.root / "reviews", HEROES=self.root))
        self.hero = "CSC_TEST_Hall"
        self.call("--init", "--next", "Hold for retint")

    def call(self, *args, expected=0):
        with redirect_stdout(StringIO()) as out, redirect_stderr(out):
            self.assertEqual(hp.main([self.hero, *args]), expected)
        return out.getvalue()

    def check(self, key, *args):
        self.call("--record", key, "checked", "--note", "observed in test", *args)

    def test_out_of_order_and_explicit_change(self):
        self.check("game")
        self.check("blockout")
        self.assertIn("game [checked]", self.call("--details"))
        result = self.call("--change", "paint", "--note", "retint")
        self.assertIn("game [stale]", result)
        self.assertIn("blockout [checked]", self.call("--details"))
        self.assertIn("Hold for retint", self.call("--ready", expected=1))

    def test_replacing_watched_source_keeps_downstream_stale(self):
        source = self.root / "paint"
        source.write_bytes(b"old")
        self.check("paint", "--watch", str(source))
        self.check("atlas")
        self.check("shell")
        source.write_bytes(b"new")
        self.assertIn("atlas [stale]", self.call())
        self.check("paint", "--watch", str(source))
        self.assertIn("atlas [stale]", self.call())
        self.assertIn("shell [checked]", self.call("--details"))
        source.unlink()
        self.assertIn("paint [stale]", self.call())

    def test_coverage_and_rule_changes(self):
        for key in hp.checklist():
            self.check(key)
        self.assertIn("Missing native", self.call("--ready", expected=1))
        (self.root / (self.hero + ".json")).write_text("{}")
        self.call("--ready")
        self.call("--record", "site", "waiting", "--note", "missing base")
        self.call("--ready", expected=1)
        self.check("site")
        with self.rules.open("a", encoding="utf-8") as file:
            file.write("\n| new_test | site | Added later |\n")
        self.assertIn("open (1) new_test", self.call("--ready", expected=1))
        self.call("--record", "new_test", "na", "--note", "outside this stage")
        self.call("--ready")
        self.rules.write_text(self.rules.read_text(encoding="utf-8").replace(
            "| paint | allocation, references |", "| paint | allocation, references | Extra check."), encoding="utf-8")
        self.assertIn("acceptance [stale]", self.call("--ready", expected=1))

    def test_bad_writes(self):
        for args in [("--init",), ("--record", "brief", "checked"),
                     ("--record", "acceptance", "na", "--note", "skip")]:
            with self.assertRaises(SystemExit):
                self.call(*args)


if __name__ == "__main__":
    unittest.main()
