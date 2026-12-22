"""Tests for the fact sheet, the report, the number check and the command line."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

from lcareport.facts import unsupported_numbers
from lcareport.pipeline import run
from tests.helpers import write_export

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class StrictCheckTests(unittest.TestCase):
    FACTS = {"top": [{"share_pct": 43.9}, {"share_pct": 82.9}, {"share_pct": 45.0}]}

    def test_rounded_numbers_pass_the_default_check(self):
        self.assertEqual(unsupported_numbers("about 44% and 83%", self.FACTS), [])

    def test_strict_check_wants_the_exact_number(self):
        self.assertEqual(unsupported_numbers("about 44% and 83%", self.FACTS, strict=True),
                         ["44", "83"])
        self.assertEqual(unsupported_numbers("43.9% and 45%", self.FACTS, strict=True), [])


class PipelineTests(unittest.TestCase):
    def test_full_run_writes_outputs_and_a_checked_report(self):
        with tempfile.TemporaryDirectory() as d:
            a = write_export(os.path.join(d, "a.xlsx"), [
                ("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 10.0]),
                ("Water use", "m3", 50.0, [5.0, 40.0, 5.0]),
                ("Toxicity", "CTUe", 20.0, [16.0, 2.0, 2.0])])
            b = write_export(os.path.join(d, "b.xlsx"), [
                ("Freshwater ecotoxicity", "kg 1,4-DCB", 10.0, [3.0, 5.0, 2.0])], method="Method Y")
            mapping = os.path.join(d, "map.csv")
            with open(mapping, "w", encoding="utf-8") as f:
                f.write("category_a,category_b\nToxicity,Freshwater ecotoxicity\n")
            groups = os.path.join(d, "groups.csv")
            with open(groups, "w", encoding="utf-8") as f:
                f.write("contributor,group\nP1,process\nP2,process\nP3,workforce\n")
            out = os.path.join(d, "out")
            facts = run(a, out, compare=b, mapping=mapping, contributor="P1", groups=groups)
            for name in ("shares.csv", "top_contributors.csv", "sensitivity.csv", "comparison.csv", "group_shares.csv", "facts.json", "report.md",
                         "llm_brief.md"):
                self.assertTrue(os.path.exists(os.path.join(out, name)), name)
            self.assertEqual(facts["categories"], 3)
            self.assertEqual(facts["comparison"][0]["difference_pp"], -50.0)
            self.assertEqual(facts["groups"]["Climate change"]["workforce"], 10.0)
            with open(os.path.join(out, "report.md"), encoding="utf-8") as f:
                self.assertEqual(unsupported_numbers(f.read(), facts), [])


class CommandLineTests(unittest.TestCase):
    def check(self, text):
        with tempfile.TemporaryDirectory() as d:
            facts = os.path.join(d, "facts.json")
            with open(facts, "w", encoding="utf-8") as f:
                json.dump({"top": [{"category": "Climate change", "share_pct": 60.0}]}, f)
            draft = os.path.join(d, "draft.md")
            with open(draft, "w", encoding="utf-8") as f:
                f.write(text)
            return subprocess.run([sys.executable, "-m", "lcareport", "check", draft, facts],
                                  cwd=ROOT, capture_output=True, text=True)

    def test_check_fails_on_an_invented_number(self):
        result = self.check("Diesel gives 72% of climate change.")
        self.assertEqual(result.returncode, 1)
        self.assertIn("72", result.stdout)

    def test_check_passes_on_a_supported_text(self):
        self.assertEqual(self.check("Diesel gives 60% of climate change.").returncode, 0)


if __name__ == "__main__":
    unittest.main()
