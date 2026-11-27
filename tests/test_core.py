"""Tests for reading exports, contributions, groups, sensitivity and method comparison.

All expected values are worked out by hand from the small invented exports below.
"""
import math
import os
import tempfile
import unittest

from lcareport.contrib import group_shares, shares, top_contributors
from lcareport.reader import read_export
from lcareport.sensitivity import compare_methods, one_at_a_time
from tests.helpers import write_export

ROWS = [  # category, unit, total, contributions of P1, P2, P3
    ("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 10.0]),
    ("Water use", "m3", 50.0, [5.0, 40.0, 5.0]),
    ("Toxicity", "CTUe", 20.0, [16.0, 2.0, 2.0]),
]


class ExportTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = write_export(os.path.join(self.tmp.name, "a.xlsx"), ROWS)

    def tearDown(self):
        self.tmp.cleanup()


class ReaderTests(ExportTestCase):
    def test_settings_and_table_are_read(self):
        exp = read_export(self.path)
        self.assertEqual(exp.meta["Method"], "Method X")
        self.assertEqual(exp.meta["Product"], "1 ton Example service")
        self.assertEqual(list(exp.contrib.index), ["Climate change", "Water use", "Toxicity"])
        self.assertEqual(list(exp.contrib.columns), ["P1", "P2", "P3"])
        self.assertEqual(exp.total["Water use"], 50.0)
        self.assertEqual(exp.unit["Toxicity"], "CTUe")
        self.assertEqual(exp.warnings, [])

    def test_damage_exports_are_read_too(self):
        path = write_export(os.path.join(self.tmp.name, "d.xlsx"),
                            [("Human health", "DALY", 2.0, [1.0, 1.0, 0.0])],
                            header="Damage category")
        self.assertEqual(list(read_export(path).contrib.index), ["Human health"])

    def test_contributions_that_do_not_add_up_give_a_warning(self):
        path = write_export(os.path.join(self.tmp.name, "w.xlsx"),
                            [("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 0.0])])
        warnings = read_export(path).warnings
        self.assertEqual(len(warnings), 1)
        self.assertIn("Climate change", warnings[0])

    def test_a_file_without_a_category_table_is_refused(self):
        path = write_export(os.path.join(self.tmp.name, "x.xlsx"), ROWS, header="Something else")
        with self.assertRaisesRegex(ValueError, "category"):
            read_export(path)


class ContributionTests(ExportTestCase):
    def test_shares_divide_each_contribution_by_the_total(self):
        s = shares(read_export(self.path))
        self.assertAlmostEqual(s.loc["Climate change", "P1"], 0.60)
        self.assertAlmostEqual(s.loc["Water use", "P2"], 0.80)
        self.assertAlmostEqual(s.loc["Toxicity", "P1"], 0.80)

    def test_top_contributors_are_ranked_per_category(self):
        top = top_contributors(shares(read_export(self.path)), n=2)
        water = top[top["category"] == "Water use"]
        self.assertEqual(list(water["contributor"]), ["P2", "P1"])   # 0.80, then 0.10 (P1 before P3)
        self.assertEqual(list(water["rank"]), [1, 2])

    def test_group_shares_add_the_contributors_of_each_group(self):
        g = group_shares(read_export(self.path), {"P1": "process", "P2": "process"})
        self.assertAlmostEqual(g.loc["Climate change", "process"], 0.90)
        self.assertAlmostEqual(g.loc["Climate change", "other"], 0.10)
        self.assertAlmostEqual(g.loc["Water use", "other"], 0.10)


class SensitivityTests(ExportTestCase):
    def test_one_at_a_time_change_is_share_times_change(self):
        table = one_at_a_time(read_export(self.path), change=0.10)
        row = table[(table["contributor"] == "P1") & (table["category"] == "Climate change")]
        self.assertAlmostEqual(row["result_change_pct"].iloc[0], 6.0)   # 60% share x 10%
        tox = table[(table["contributor"] == "P1") & (table["category"] == "Toxicity")]
        self.assertAlmostEqual(tox["result_change_pct"].iloc[0], 8.0)

    def test_methods_are_compared_on_mapped_categories(self):
        other = write_export(os.path.join(self.tmp.name, "b.xlsx"),
                             [("Freshwater ecotoxicity", "kg 1,4-DCB", 10.0, [3.0, 5.0, 2.0]),
                              ("Global warming", "kg CO2 eq", 98.0, [58.8, 29.4, 9.8])],
                             method="Method Y")
        cmp = compare_methods(read_export(self.path), read_export(other),
                              {"Toxicity": "Freshwater ecotoxicity",
                               "Climate change": "Global warming"}, contributor="P1")
        tox = cmp[cmp["category_a"] == "Toxicity"].iloc[0]
        self.assertAlmostEqual(tox["share_a_pct"], 80.0)
        self.assertAlmostEqual(tox["share_b_pct"], 30.0)
        self.assertAlmostEqual(tox["difference_pp"], -50.0)
        cc = cmp[cmp["category_a"] == "Climate change"].iloc[0]
        self.assertAlmostEqual(cc["difference_pp"], 0.0)

    def test_unknown_contributor_is_reported(self):
        with self.assertRaisesRegex(KeyError, "P9"):
            compare_methods(read_export(self.path), read_export(self.path),
                            {"Toxicity": "Toxicity"}, contributor="P9")


if __name__ == "__main__":
    unittest.main()
