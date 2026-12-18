"""Comparison exports, several exports, EF 3.1 weighting, short names and the clustering."""
import os
import tempfile
import unittest

import numpy as np
import pandas as pd

from lcareport import ef31
from lcareport.combine import combine
from lcareport.ml import average_linkage_labels, cluster_categories
from lcareport.names import analysed_amount, clean_product, short_names, unique
from lcareport.products import products_from_exports, read_products
from lcareport.reader import ProductComparison, inspect_export, read_export
from tests.helpers import EF31, ef_rows, write_compare, write_export

ROWS = [("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 10.0]),
        ("Water use", "m3", 50.0, [5.0, 40.0, 5.0])]


class TmpCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def path(self, name):
        return os.path.join(self.tmp.name, name)


class ComparisonExportTests(TmpCase):
    ROWS = [("Climate change", "kg CO2 eq", [10.0, 8.0]), ("Water use", "m3", [3.0, 4.0])]

    def test_a_comparison_is_never_read_as_contributions(self):
        path = write_compare(self.path("c.xlsx"), self.ROWS)
        with self.assertRaises(ProductComparison):
            read_export(path)
        self.assertEqual(inspect_export(path)["kind"], "products")

    def test_a_comparison_is_recognised_without_the_settings_lines(self):
        import openpyxl
        wb = openpyxl.Workbook()
        wb.active.append(["Impact category", "Unit", "Chair A", "Chair B"])
        wb.active.append(["Climate change", "kg CO2 eq", 2.0, 3.0])
        wb.save(self.path("plain.xlsx"))
        self.assertEqual(inspect_export(self.path("plain.xlsx"))["kind"], "products")

    def test_products_are_read_side_by_side(self):
        p = read_products(write_compare(self.path("c.xlsx"), self.ROWS))
        self.assertEqual(list(p.results.columns), ["Product A", "Product B"])
        self.assertEqual(p.results.loc["Water use", "Product B"], 4.0)
        self.assertEqual(p.unit["Climate change"], "kg CO2 eq")

    def test_products_come_from_several_contribution_exports(self):
        a = read_export(write_export(self.path("a.xlsx"), ROWS, product="1 p Chair A (of project X)"))
        b = read_export(write_export(self.path("b.xlsx"), [(c, u, t / 2, [v / 2 for v in x])
                                                          for c, u, t, x in ROWS], product="1 p Chair B"))
        p = products_from_exports([a, b])
        self.assertEqual(list(p.results.columns), ["Chair A", "Chair B"])
        self.assertEqual(p.results.loc["Climate change", "Chair B"], 50.0)

    def test_the_kind_of_a_weighting_export(self):
        path = write_export(self.path("w.xlsx"), ROWS, indicator="Weighting")
        self.assertEqual(inspect_export(path)["kind"], "weighting")


class CombineTests(TmpCase):
    def two(self, **kw):
        a = read_export(write_export(self.path("a.xlsx"), ROWS, product="1 ton Plant (of project X)"))
        b = read_export(write_export(self.path("b.xlsx"), [
            ("Climate change", "kg CO2 eq", 20.0, [15.0, 5.0]), ("Water use", "m3", 10.0, [2.0, 8.0])],
            processes=("P1", "Commuting"), product="1 ton Workers (of project X)", **kw))
        return a, b

    def test_totals_add_up_and_each_file_is_a_group(self):
        exp, groups = combine(list(self.two()))
        self.assertEqual(exp.total["Climate change"], 120.0)
        self.assertEqual(list(exp.contrib.columns), ["P1", "P2", "P3", "P1 (2)", "Commuting"])
        self.assertEqual(groups["P1 (2)"], "Workers")
        self.assertEqual(groups["P3"], "Plant")
        self.assertEqual(exp.meta["Product"], "1 ton Plant + 1 ton Workers")

    def test_a_process_listed_twice_in_both_files(self):
        # SimaPro lists a process once for each place where the model uses it
        rows = [("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 10.0])]
        a = read_export(write_export(self.path("a.xlsx"), rows, processes=("Oil", "Oil", "Water"),
                                     product="1 ton Plant"))
        b = read_export(write_export(self.path("b.xlsx"), rows, processes=("Water", "Oil", "Oil"),
                                     product="1 ton Workers"))
        exp, groups = combine([a, b])
        self.assertEqual(list(exp.contrib.columns),
                         ["Oil", "Oil (2)", "Water", "Water (2)", "Oil (3)", "Oil (4)"])
        self.assertEqual([groups[c] for c in exp.contrib.columns], ["Plant"] * 3 + ["Workers"] * 3)
        self.assertEqual(list(exp.contrib.loc["Climate change"]), [60.0, 30.0, 10.0] * 2)

    def test_another_method_is_refused(self):
        with self.assertRaisesRegex(ValueError, "method"):
            combine(list(self.two(method="Method Y")))

    def test_different_settings_and_amounts_are_warned_about(self):
        a = read_export(write_export(self.path("a.xlsx"), ROWS, product="1 ton Plant",
                                     settings=[("Exclude infrastructure processes: ", "No")]))
        b = read_export(write_export(self.path("b.xlsx"), ROWS, product="1 kg Workers",
                                     settings=[("Exclude infrastructure processes: ", "Yes")]))
        warnings = " ".join(combine([a, b])[0].warnings)
        self.assertIn("infrastructure", warnings)
        self.assertIn("1 kg", warnings)

    def test_other_categories_are_refused(self):
        a = read_export(write_export(self.path("a.xlsx"), ROWS))
        b = read_export(write_export(self.path("b.xlsx"), ROWS[:1]))
        with self.assertRaisesRegex(ValueError, "Water use"):
            combine([a, b])


class EF31Tests(TmpCase):
    # JRC130796 (2023), Table 10, as printed there
    TABLE_10 = {"Climate change": 7.55e3, "Ozone depletion": 5.23e-2, "Human toxicity, cancer": 1.73e-5,
                "Human toxicity, non-cancer": 1.29e-4, "Particulate matter": 5.95e-4,
                "Ionising radiation": 4.22e3, "Photochemical ozone formation": 4.09e1,
                "Acidification": 5.56e1, "Eutrophication, terrestrial": 1.77e2,
                "Eutrophication, freshwater": 1.61, "Eutrophication, marine": 1.95e1,
                "Ecotoxicity, freshwater": 5.67e4, "Land use": 8.19e5, "Water use": 1.15e4,
                "Resource use, minerals and metals": 6.36e-2, "Resource use, fossils": 6.50e4}

    def test_the_factors_are_the_published_ones(self):
        self.assertEqual(set(ef31.FACTORS), set(self.TABLE_10))
        for category, printed in self.TABLE_10.items():
            self.assertEqual(float(f"{ef31.FACTORS[category][1]:.2e}"), printed, category)
        self.assertAlmostEqual(sum(f[2] for f in ef31.FACTORS.values()), 100.0, places=6)

    def test_the_weighted_result_is_result_over_normalisation_times_weight(self):
        exp = read_export(write_export(self.path("e.xlsx"), ef_rows(), method=EF31)).main()
        w, reason = ef31.weight(exp)
        self.assertIsNone(reason)
        self.assertEqual(len(w.total), 16)
        # 100 kg / 7553.08 kg per person x 21.06% = 0.0027882 Pt = 2.7882 mPt
        self.assertAlmostEqual(w.total["Climate change"], 2.78827, places=4)
        self.assertAlmostEqual(w.contrib.loc["Climate change", "P1"], 0.6 * w.total["Climate change"])
        self.assertEqual(set(w.unit), {"mPt"})

    def test_other_methods_units_and_indicators_are_not_weighted(self):
        for rows, kw, word in ((ef_rows(), {"method": "ReCiPe 2016 Midpoint (H)"}, "EF 3.1"),
                               (ef_rows()[:-1], {"method": EF31}, "Water use"),
                               (ef_rows(), {"method": EF31, "indicator": "Normalization"}, "Normalization"),
                               ([(c, "g CO2 eq" if c == "Climate change" else u, t, v)
                                 for c, u, t, v in ef_rows()], {"method": EF31}, "g CO2 eq")):
            exp = read_export(write_export(self.path("x.xlsx"), rows, **kw)).main()
            w, reason = ef31.weight(exp)
            self.assertIsNone(w)
            self.assertIn(word, reason)


class NameTests(unittest.TestCase):
    def test_short_names_are_unique_and_readable(self):
        names = ["Service X, at plant, IT -V2",
                 "Diesel, burned in building machine {GLO}| market for diesel | Cut-off, U",
                 "Lubricating oil {RER}| market for lubricating oil | Cut-off, U",
                 "Lubricating oil {RER}| market for lubricating oil | Cut-off, U (2)",
                 "Transport, freight, lorry 16-32 metric ton, EURO5 {RER}| market | Cut-off, U",
                 "Transport, freight, sea, container ship {GLO}| market | Cut-off, U",
                 "Electricity, low voltage {IT}| market for electricity, low voltage | Cut-off, U",
                 "Electricity, low voltage {FR}| market for electricity, low voltage | Cut-off, U"]
        short = short_names(names, "1 ton Service X, at plant, IT -V2 (of project P)")
        self.assertEqual([short[n] for n in names],
                         ["Direct emissions", "Diesel", "Lubricating oil", "Lubricating oil (2)",
                          "Transport, freight, lorry 16-32 metric ton", "Transport, freight, sea",
                          "Electricity, low voltage (IT)", "Electricity, low voltage (FR)"])
        self.assertEqual(len(set(short.values())), len(names))

    def test_names_that_stay_equal_are_numbered(self):
        short = short_names(["Oil {RER}| market for oil | Cut-off, U", "Oil {RER}| oil production | Cut-off, U"], "")
        self.assertEqual(list(short.values()), ["Oil", "Oil (2)"])

    def test_a_name_that_already_ends_with_a_number(self):
        self.assertEqual(unique(["Oil", "Oil", "Oil (2)"]), ["Oil", "Oil (2)", "Oil (3)"])
        self.assertEqual(unique(["Oil (2)", "Oil", "Oil"]), ["Oil (2)", "Oil", "Oil (3)"])
        short = short_names(["Oil (2), used {GLO}| a", "Oil {RER}| b", "Oil {RER}| c"], "")
        self.assertEqual(len(set(short.values())), 3)

    def test_the_analysed_amount_and_the_product_name(self):
        text = "1 ton Waste treatment, at plant (of project My project (copy))"
        self.assertEqual(clean_product(text), "Waste treatment, at plant")
        self.assertEqual(analysed_amount(text), "1 ton")
        self.assertEqual(clean_product("Chair A"), "Chair A")
        self.assertEqual(analysed_amount("Chair A"), "")


class ClusteringTests(unittest.TestCase):
    def test_the_same_groups_as_scipy(self):
        try:
            from scipy.cluster.hierarchy import fcluster, linkage
            from scipy.spatial.distance import pdist, squareform
        except ImportError:
            self.skipTest("scipy is only needed for this test")
        rng = np.random.default_rng(3)
        for n in (3, 7, 16, 22):
            x = rng.random((n, 9)) ** 4
            condensed = pdist(x, metric="cosine")
            tree = linkage(condensed, method="average")
            for k in range(2, n):
                ours = average_linkage_labels(squareform(condensed), k)
                theirs = fcluster(tree, k, criterion="maxclust")
                self.assertEqual(len(set(zip(ours, theirs))), k, (n, k))

    def test_a_category_without_contributions_does_not_break_it(self):
        sh = pd.DataFrame([[1.0, 0.0], [0.0, 1.0], [np.nan, np.nan], [0.9, 0.1]], index=list("abcd"),
                          columns=["P1", "P2"])
        labels = cluster_categories(sh).labels
        self.assertEqual(labels["a"], labels["d"])


if __name__ == "__main__":
    unittest.main()
