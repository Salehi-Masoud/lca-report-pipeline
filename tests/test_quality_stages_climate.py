"""Tests for the most relevant life cycle stages, the data quality rating (DQR)
and the climate change sub-indicators.

Rules from Commission Recommendation (EU) 2021/2279, Annex I: Table 27 and
6.3.5 (stages), 4.6.5.1 and 4.6.5.8 (DQR), 4.4.10 with footnote 42 (climate
change sub-indicators). Expected values are worked out by hand.
"""
import math
import os
import tempfile
import unittest

from lcareport.pef import climate_change_split, most_relevant_stages
from lcareport.quality import quality_level, read_quality, study_quality
from lcareport.reader import read_export
from tests.helpers import write_export


class TmpCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def path(self, name):
        return os.path.join(self.tmp.name, name)

    def export(self, rows, name="a.xlsx", **kw):
        return read_export(write_export(self.path(name), rows, **kw))

    def text(self, name, content):
        with open(self.path(name), "w", encoding="utf-8") as f:
            f.write(content)
        return self.path(name)


class StageTests(TmpCase):
    STAGES = {"P1": "Production", "P2": "Use", "P3": "End of life"}

    def stages(self, contributions, stages=None):
        exp = self.export([("Climate change", "kg CO2 eq", sum(contributions), contributions)])
        table = most_relevant_stages(exp, ["Climate change"], stages or self.STAGES)
        return [(r.run, r.stage, round(r.cumulative_pct, 6)) for r in table.itertuples()]

    def test_stages_are_added_until_more_than_80_percent(self):
        # 50 + 30 = 80 is not "more than 80%", so the third stage is needed
        self.assertEqual(self.stages([50.0, 30.0, 20.0],
                                     {"P1": "Production", "P2": "Transport", "P3": "End of life"}),
                         [("all stages", "Production", 50.0), ("all stages", "Transport", 80.0),
                          ("all stages", "End of life", 100.0)])

    def test_credits_are_not_taken_as_absolute_values_for_stages(self):
        # Signed: production 85% is already more than 80%. With absolute values it
        # would be 85/130 = 65.4% and transport would be needed too (6.3.5).
        result = self.stages([85.0, 30.0, -15.0],
                             {"P1": "Production", "P2": "Transport", "P3": "Recycling credit"})
        self.assertEqual(result, [("all stages", "Production", 85.0)])

    def test_a_use_stage_above_half_is_left_out_in_a_second_run(self):
        result = self.stages([30.0, 60.0, 10.0])
        self.assertEqual(result, [("all stages", "Use", 60.0), ("all stages", "Production", 90.0),
                                  ("without the use stage", "Production", 75.0),
                                  ("without the use stage", "End of life", 100.0)])

    def test_a_contributor_without_a_stage_is_named(self):
        with self.assertRaisesRegex(ValueError, "no life cycle stage.*P3"):
            self.stages([50.0, 30.0, 20.0], {"P1": "Production", "P2": "Use"})

    def test_a_name_in_the_stage_file_that_is_not_a_contributor_is_named(self):
        with self.assertRaisesRegex(ValueError, "not contributors.*P9"):
            self.stages([50.0, 30.0, 20.0], {**self.STAGES, "P9": "Use"})


class QualityLevelTests(unittest.TestCase):
    def test_levels_follow_table_22(self):
        self.assertEqual([quality_level(x) for x in (1.0, 1.5, 1.75, 2.0, 2.25, 3.0, 3.5, 4.0, 4.25)],
                         ["excellent", "excellent", "very good", "very good", "good", "good",
                          "fair", "fair", "poor"])


class QualityTests(TmpCase):
    def weighted(self, p2_sign=1.0):
        # Single-score contribution of each process (column sums): P1 30, P2 50, P3 20
        return self.export([("A", "Pt", 55.0 if p2_sign > 0 else -5.0, [20.0, 30.0 * p2_sign, 5.0]),
                            ("B", "Pt", 45.0 if p2_sign > 0 else 5.0, [10.0, 20.0 * p2_sign, 15.0])],
                           name="w.xlsx", indicator="Weighting")

    def scores(self, content):
        return read_quality(self.text("q.csv", content), self.weighted())

    def test_dqr_is_the_average_of_the_four_criteria(self):
        table = self.scores("contributor,TeR,GeR,TiR,P\nP1,1,2,2,1\nP2,2,2,2,3\nP3,4,4,4,5\n")
        self.assertEqual(list(table["DQR"]), [1.5, 2.25, 4.25])
        self.assertEqual(list(table["level"]), ["excellent", "good", "poor"])

    def test_scores_can_be_a_dictionary(self):
        scores = {"P1": {"TeR": 1, "GeR": 2, "TiR": 2, "P": 1}}
        self.assertEqual(list(read_quality(scores, self.weighted())["DQR"]), [1.5])
        for bad, message in (({"P1": {"TeR": 1, "GeR": 2, "TiR": 2}}, "'P1'.*P is not a number"),
                             ({"P9": scores["P1"]}, "'P9' is not a contributor")):
            with self.assertRaisesRegex(ValueError, message):
                read_quality(bad, self.weighted())

    def test_study_dqr_is_weighted_by_the_single_score(self):
        # The example of 4.6.5.2: 30 and 50 of the total give weights of 37.5% and 62.5%
        scores = self.scores("contributor,TeR,GeR,TiR,P\nP1,1,1,1,1\nP2,3,3,3,3\nP3,5,5,5,5\n")
        table, study, missing = study_quality(scores, self.weighted(), ["P1", "P2"])
        self.assertEqual(list(table["contributor"]), ["P2", "P1"])          # heaviest first
        self.assertEqual([round(w, 6) for w in table["weight_pct"]], [62.5, 37.5])
        self.assertEqual(missing, [])
        self.assertAlmostEqual(study["TeR"], 2.25)
        self.assertAlmostEqual(study["DQR"], 2.25)
        self.assertEqual(study["level"], "good")

    def test_a_credit_counts_by_its_absolute_value_in_the_weights(self):
        scores = read_quality(self.text("q.csv", "contributor,TeR,GeR,TiR,P\nP1,1,1,1,1\nP2,3,3,3,3\n"),
                              self.weighted(-1.0))
        table, study, _ = study_quality(scores, self.weighted(-1.0), ["P1", "P2"])
        self.assertEqual([round(w, 6) for w in table["weight_pct"]], [62.5, 37.5])
        self.assertAlmostEqual(study["DQR"], 2.25)

    def test_no_study_dqr_when_a_most_relevant_process_is_not_rated(self):
        scores = self.scores("contributor,TeR,GeR,TiR,P\nP1,1,1,1,1\n")
        table, study, missing = study_quality(scores, self.weighted(), ["P1", "P2"])
        self.assertIsNone(study)
        self.assertEqual(missing, ["P2"])
        self.assertTrue(math.isnan(table.set_index("contributor").loc["P2", "DQR"]))

    def test_a_score_outside_1_to_5_is_refused(self):
        with self.assertRaisesRegex(ValueError, "between 1 and 5"):
            self.scores("contributor,TeR,GeR,TiR,P\nP1,1,6,1,1\n")

    def test_an_unknown_contributor_is_named(self):
        with self.assertRaisesRegex(ValueError, "'P9' is not a contributor"):
            self.scores("contributor,TeR,GeR,TiR,P\nP9,1,1,1,1\n")

    def test_missing_columns_are_named(self):
        with self.assertRaisesRegex(ValueError, "TeR, GeR, TiR, P"):
            self.scores("contributor,TeR,GeR\nP1,1,1\n")


class ClimateSplitTests(TmpCase):
    def split(self, fossil, biogenic, luluc):
        total = fossil + biogenic + luluc
        exp = self.export([("Climate change", "kg CO2 eq", total, [total, 0.0, 0.0]),
                           ("Climate change - Fossil", "kg CO2 eq", fossil, [fossil, 0.0, 0.0]),
                           ("Climate change - Biogenic", "kg CO2 eq", biogenic, [biogenic, 0.0, 0.0]),
                           ("Climate change - Land use and LU change", "kg CO2 eq", luluc,
                            [luluc, 0.0, 0.0]),
                           ("Water use", "m3", 5.0, [5.0, 0.0, 0.0])])
        return climate_change_split(exp)

    def test_sub_indicators_above_5_percent_are_reported_separately(self):
        # Footnote 42: biogenic 7% and land use 3% -> report the total and biogenic
        table = self.split(90.0, 7.0, 3.0)
        self.assertEqual(list(table["report_separately"]), [True, True, False])
        self.assertEqual([round(s, 6) for s in table["share_abs_pct"]], [90.0, 7.0, 3.0])

    def test_absolute_values_are_used(self):
        # removals of 8: signed share -8.5%; with absolute values 8/110 = 7.3%
        table = self.split(100.0, -8.0, 2.0)
        biogenic = table[table["subindicator"] == "Climate change - Biogenic"].iloc[0]
        self.assertAlmostEqual(biogenic["share_pct"], -800 / 94)
        self.assertAlmostEqual(biogenic["share_abs_pct"], 800 / 110)
        self.assertTrue(biogenic["report_separately"])

    def test_no_split_without_climate_change_sub_indicators(self):
        exp = self.export([("Climate change", "kg CO2 eq", 10.0, [5.0, 3.0, 2.0])])
        self.assertIsNone(climate_change_split(exp))


class FullRunTests(TmpCase):
    def test_stages_quality_and_climate_split_are_written_and_the_report_passes_the_checks(self):
        from lcareport.facts import unsupported_claims, unsupported_numbers
        from lcareport.pipeline import run
        from lcareport.wording import unsupported_wording
        a = write_export(self.path("a.xlsx"), [
            ("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 10.0]),
            ("Climate change - Fossil", "kg CO2 eq", 90.0, [55.0, 27.0, 8.0]),
            ("Climate change - Biogenic", "kg CO2 eq", 7.0, [4.0, 2.0, 1.0]),
            ("Climate change - Land use and LU change", "kg CO2 eq", 3.0, [1.0, 1.0, 1.0]),
            ("Water use", "m3", 50.0, [5.0, 40.0, 5.0]),
            ("Toxicity", "CTUe", 20.0, [16.0, -2.0, 6.0])])
        w = write_export(self.path("w.xlsx"), [("Climate change", "Pt", 0.5, [0.3, 0.15, 0.05]),
                                               ("Water use", "Pt", 0.3, [0.03, 0.24, 0.03]),
                                               ("Toxicity", "Pt", 0.2, [0.16, -0.02, 0.06])],
                         indicator="Weighting")
        stages = self.text("st.csv", "contributor,stage\nP1,Operation\nP2,Supply\nP3,End of life\n")
        quality = self.text("q.csv", "contributor,TeR,GeR,TiR,P\nP1,1,2,1,2\nP2,2,2,3,3\nP3,3,3,3,4\n")
        out = self.path("out")
        facts = run(a, out, weighting=w, stages=stages, quality=quality)
        for name in ("pef_stages.csv", "data_quality.csv", "climate_change_split.csv"):
            self.assertTrue(os.path.exists(os.path.join(out, name)), name)
        self.assertEqual([p["report_separately"] for p in facts["climate_split"]["parts"]],
                         [True, True, False])
        self.assertIsNotNone(facts["pef"]["data_quality"]["study"])
        self.assertTrue(facts["pef"]["stages"])
        with open(os.path.join(out, "report.md"), encoding="utf-8") as f:
            report = f.read()
        self.assertEqual(unsupported_numbers(report, facts, strict=True), [])
        self.assertEqual(unsupported_claims(report, facts), [])
        self.assertEqual(unsupported_wording(report, facts), [])

    def test_stages_without_a_weighting_export_are_refused(self):
        from lcareport.pipeline import run
        a = write_export(self.path("a.xlsx"), [("Climate change", "kg CO2 eq", 10.0, [5.0, 3.0, 2.0])])
        stages = self.text("st.csv", "contributor,stage\nP1,A\nP2,B\nP3,C\n")
        with self.assertRaisesRegex(ValueError, "need the PEF hotspots"):
            run(a, self.path("out"), stages=stages)


if __name__ == "__main__":
    unittest.main()
