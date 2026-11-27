"""Tests for the problems found in the review of version 0.1.0.

Each test names the problem it guards against. Expected values are worked out by hand.
"""
import os
import tempfile
import unittest

import openpyxl
import pandas as pd

from lcareport.contrib import abs_shares, shares, top_contributors
from lcareport.ml import choose_groups, cluster_categories
from lcareport.reader import read_export
from lcareport.sensitivity import compare_methods
from tests.helpers import write_export

ROWS = [
    ("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 10.0]),
    ("Water use", "m3", 50.0, [5.0, 40.0, 5.0]),
    ("Toxicity", "CTUe", 20.0, [16.0, 2.0, 2.0]),
]


class TmpCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def export(self, rows, name="a.xlsx", **kw):
        return write_export(os.path.join(self.tmp.name, name), rows, **kw)


class SubIndicatorTests(TmpCase):
    # problem 1: EF 3.1 sub-indicators were counted as categories
    def test_sub_indicators_are_found_and_left_out_of_the_main_table(self):
        exp = read_export(self.export([
            ("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 10.0]),
            ("Climate change - Fossil", "kg CO2 eq", 90.0, [55.0, 27.0, 8.0]),
            ("Particulate matter - indoor", "disease inc.", 1.0, [1.0, 0.0, 0.0]),
            ("Water use", "m3", 50.0, [5.0, 40.0, 5.0])]))
        self.assertEqual(exp.sub_of, {"Climate change - Fossil": "Climate change"})
        main = exp.main()
        # no parent "Particulate matter" in the file, so that row stays a main category
        self.assertEqual(list(main.contrib.index),
                         ["Climate change", "Particulate matter - indoor", "Water use"])
        self.assertEqual(list(main.total.index), list(main.contrib.index))
        self.assertEqual(main.sub_of, {})


class ClusterChoiceTests(unittest.TestCase):
    # problem 2: the number of groups was set by the cap, not by the data
    def test_smallest_number_of_groups_close_to_the_best_is_chosen(self):
        scores = {2: 0.56, 3: 0.69, 4: 0.74, 5: 0.72, 6: 0.75}
        self.assertEqual(choose_groups(scores), (4, [6]))   # 0.74 is within 0.02 of 0.75

    def test_a_clear_best_has_no_close_alternatives(self):
        self.assertEqual(choose_groups({2: 0.90, 3: 0.50}), (2, []))

    def test_scores_are_given_for_the_numbers_of_groups_the_tree_can_form(self):
        sh = pd.DataFrame([[0.80, 0.10, 0.10], [0.70, 0.20, 0.10], [0.90, 0.05, 0.05],
                           [0.10, 0.80, 0.10], [0.05, 0.90, 0.05], [0.20, 0.70, 0.10]],
                          index=[f"C{i}" for i in range(1, 7)], columns=["P1", "P2", "P3"])
        result = cluster_categories(sh)
        # 6 categories: from 2 to 5 groups, except where the tree cannot be cut into exactly k
        self.assertIn(2, result.scores)
        self.assertTrue(set(result.scores) <= {2, 3, 4, 5})
        self.assertEqual(len(set(result.labels)), 2)
        self.assertEqual(result.close, [])


class CreditTests(TmpCase):
    # problem 3: with credits, shares did not follow the PEF absolute-value rule
    def test_absolute_shares_follow_the_pef_rule(self):
        exp = read_export(self.export([("Climate change", "kg CO2 eq", 100.0, [60.0, 50.0, -10.0])]))
        signed, absolute = shares(exp), abs_shares(exp)
        self.assertAlmostEqual(signed.loc["Climate change", "P3"], -0.10)
        self.assertAlmostEqual(absolute.loc["Climate change", "P1"], 60 / 120)
        self.assertAlmostEqual(absolute.loc["Climate change", "P3"], 10 / 120)
        top = top_contributors(signed, n=3, sh_abs=absolute)
        self.assertAlmostEqual(top.iloc[0]["share_abs"], 0.5)
        self.assertEqual(list(top["contributor"]), ["P1", "P2", "P3"])


class ReaderRobustnessTests(TmpCase):
    # problem 6: text in a number cell crashed with a raw Python error
    def test_text_in_a_number_cell_gives_a_clear_error(self):
        path = self.export([("Climate change", "kg CO2 eq", 100.0, [60.0, "x", 10.0])])
        with self.assertRaisesRegex(ValueError, r"not a number.*Climate change.*P2"):
            read_export(path)

    def test_numbers_written_as_text_are_read(self):
        exp = read_export(self.export([("Climate change", "kg CO2 eq", "100", ["60.0", 30.0, 10.0])]))
        self.assertEqual(exp.contrib.loc["Climate change", "P1"], 60.0)

    def test_a_total_row_is_skipped(self):
        exp = read_export(self.export(ROWS + [("Total", "Pt", 170.0, [81.0, 72.0, 17.0])]))
        self.assertNotIn("Total", exp.contrib.index)

    def test_a_repeated_category_is_refused(self):
        with self.assertRaisesRegex(ValueError, "Water use"):
            read_export(self.export(ROWS + [ROWS[1]]))

    def test_a_sheet_can_be_chosen(self):
        path = self.export(ROWS)
        wb = openpyxl.load_workbook(path)
        first = wb.create_sheet("Notes", 0)
        first.append(["nothing here"])
        wb.save(path)
        with self.assertRaises(ValueError):
            read_export(path)                       # the first sheet has no table
        self.assertEqual(len(read_export(path, sheet=wb.sheetnames[1]).contrib), 3)


class MappingTests(TmpCase):
    # problem 7: a wrong name in the mapping gave an unclear error
    def test_unknown_category_in_the_mapping_is_named(self):
        exp = read_export(self.export(ROWS))
        with self.assertRaisesRegex(KeyError, "Global warming.*Climate change"):
            compare_methods(exp, exp, {"Climate change": "Global warming"}, contributor="P1")


if __name__ == "__main__":
    unittest.main()
