"""The evaluation in evaluation/results.md must match what the checks do now."""
import csv
import json
import os
import unittest

from evaluation.evaluate import FACTS, RESULTS, SENTENCES, evaluate, summary


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        with open(FACTS, encoding="utf-8") as f:
            self.facts = json.load(f)
        with open(SENTENCES, encoding="utf-8", newline="") as f:
            self.rows = list(csv.DictReader(f))

    def test_results_md_is_up_to_date(self):
        with open(RESULTS, encoding="utf-8") as f:
            self.assertEqual(f.read(), summary(evaluate(self.facts, self.rows)),
                             "run python evaluation/evaluate.py")

    def test_every_checkable_mistake_is_found_by_the_claim_check(self):
        for r in evaluate(self.facts, self.rows):
            if r["kind"] == "error" and "not checked" not in r["mistake"]:
                self.assertTrue(r["claims"], r["sentence"])

    def test_the_number_check_lists_no_correct_sentence(self):
        for r in evaluate(self.facts, self.rows):
            if r["kind"] == "correct":
                self.assertFalse(r["check"], r["sentence"])


if __name__ == "__main__":
    unittest.main()
