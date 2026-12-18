"""Tests for the PEF hotspot analysis, scenario analysis and the claim check.

Expected values are worked out by hand. PEF rules: Commission Recommendation
(EU) 2021/2279, Annex I, section 6.3.
"""
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout

from lcareport.__main__ import main
from lcareport.facts import unsupported_claims, unsupported_numbers
from lcareport.pef import most_relevant_categories, most_relevant_processes
from lcareport.pipeline import run
from lcareport.reader import read_export
from lcareport.scenarios import read_scenarios, scenario_results
from tests.helpers import write_export

ROWS = [
    ("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 10.0]),
    ("Water use", "m3", 50.0, [5.0, 40.0, 5.0]),
    ("Toxicity", "CTUe", 20.0, [16.0, 2.0, 2.0]),
]


def weighted(rows):
    """rows: (category, weighted total); every category split 50/30/20 over P1-P3."""
    return [(c, "Pt", t, [0.5 * t, 0.3 * t, 0.2 * t]) for c, t in rows]


class TmpCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def path(self, name):
        return os.path.join(self.tmp.name, name)

    def export(self, rows, name="a.xlsx", **kw):
        return write_export(self.path(name), rows, **kw)

    def text(self, name, content):
        with open(self.path(name), "w", encoding="utf-8") as f:
            f.write(content)
        return self.path(name)


class MostRelevantCategoryTests(TmpCase):
    def relevant(self, rows):
        exp = read_export(self.export(weighted(rows), indicator="Weighting")).main()
        return most_relevant_categories(exp)

    def test_categories_are_added_until_80_percent_of_the_single_score(self):
        table = self.relevant([("A", 40.0), ("B", 25.0), ("C", 15.0), ("D", 12.0), ("E", 8.0)])
        relevant = table[table["most_relevant"]]
        self.assertEqual(list(relevant["category"]), ["A", "B", "C"])   # 40, 65, 80: "at least 80%"
        self.assertAlmostEqual(relevant["cumulative_pct"].iloc[-1], 80.0)

    def test_at_least_three_categories_are_kept(self):
        table = self.relevant([("A", 85.0), ("B", 10.0), ("C", 3.0), ("D", 2.0)])
        self.assertEqual(list(table[table["most_relevant"]]["category"]), ["A", "B", "C"])

    def test_sub_indicators_and_total_rows_are_not_in_the_single_score(self):
        exp = read_export(self.export(weighted([("A", 60.0), ("A - part", 50.0), ("B", 30.0),
                                                ("C", 10.0), ("Total", 100.0)]),
                                      indicator="Weighting")).main()
        table = most_relevant_categories(exp)
        self.assertEqual(list(table["category"]), ["A", "B", "C"])
        self.assertAlmostEqual(table["share_pct"].iloc[0], 60.0)


class MostRelevantProcessTests(TmpCase):
    def test_processes_are_added_until_more_than_80_percent(self):
        exp = read_export(self.export([("A", "Pt", 100.0, [50.0, 30.0, 15.0, 5.0])],
                                      processes=("P1", "P2", "P3", "P4")))
        table = most_relevant_processes(exp, ["A"])
        self.assertEqual(list(table["contributor"]), ["P1", "P2", "P3"])   # 50, 80 (not > 80), 95

    def test_credits_count_with_their_absolute_value(self):
        exp = read_export(self.export([("A", "Pt", 100.0, [60.0, 50.0, -10.0])]))
        table = most_relevant_processes(exp, ["A"])
        self.assertEqual(list(table["contributor"]), ["P1", "P2"])         # 50.0, 91.7
        self.assertAlmostEqual(table["share_abs_pct"].iloc[1], 100 * 50 / 120)


class ScenarioTests(TmpCase):
    def test_several_changes_are_applied_together(self):
        exp = read_export(self.export(ROWS))
        sc = read_scenarios(self.text("s.csv", "scenario,contributor,change_pct\n"
                                               "S1,P1,-50\nS1,P2,10\n"), exp)
        table = scenario_results(exp, sc).set_index("category")
        # Climate change: 100 - 60*0.5 + 30*0.1 = 73; Water use: 50 - 2.5 + 4 = 51.5;
        # Toxicity: 20 - 8 + 0.2 = 12.2
        self.assertAlmostEqual(table.loc["Climate change", "change_pct"], -27.0)
        self.assertAlmostEqual(table.loc["Water use", "change_pct"], 3.0)
        self.assertAlmostEqual(table.loc["Toxicity", "change_pct"], -39.0)
        self.assertAlmostEqual(table.loc["Toxicity", "result"], 12.2)

    def test_an_unknown_contributor_is_named(self):
        exp = read_export(self.export(ROWS))
        with self.assertRaisesRegex(ValueError, "P9.*P1"):
            read_scenarios(self.text("s.csv", "scenario,contributor,change_pct\nS1,P9,-50\n"), exp)

    def test_a_repeated_change_is_refused(self):
        exp = read_export(self.export(ROWS))
        with self.assertRaisesRegex(ValueError, "S1.*P1"):
            read_scenarios(self.text("s.csv", "scenario,contributor,change_pct\n"
                                              "S1,P1,-50\nS1,P1,10\n"), exp)


class NumberCheckTests(unittest.TestCase):
    # problem 5: numbers inside names counted as support
    FACTS = {"top": [{"category": "Climate change", "rank": 1,
                      "contributor": "Transport, lorry 16-32 metric ton", "share_pct": 12.0}]}

    def test_numbers_inside_names_are_not_support(self):
        self.assertEqual(unsupported_numbers("A lorry gives 32% of climate change.", self.FACTS),
                         ["32"])

    def test_names_in_the_text_do_not_count_as_numbers(self):
        text = "Transport, lorry 16-32 metric ton gives 12.0% of climate change."
        self.assertEqual(unsupported_numbers(text, self.FACTS), [])

    def test_ranks_are_not_support(self):
        self.assertEqual(unsupported_numbers("It is 1 of many.", self.FACTS), ["1"])


class ClaimCheckTests(unittest.TestCase):
    FACTS = {
        "categories": 16,
        "top": [
            {"category": "Climate change", "rank": 1, "share_pct": 42.4,
             "contributor": "Diesel, burned in building machine {GLO}| market for diesel | Cut-off, U"},
            {"category": "Acidification", "rank": 1, "share_pct": 62.0,
             "contributor": "Diesel, burned in building machine {GLO}| market for diesel | Cut-off, U"},
        ],
    }

    def bad(self, text):
        return [n for n, _ in unsupported_claims(text, self.FACTS)]

    def test_a_number_given_to_the_wrong_category_is_found(self):
        self.assertEqual(self.bad("Diesel gives 42.4% of acidification."), ["42.4"])
        self.assertEqual(unsupported_numbers("Diesel gives 42.4% of acidification.", self.FACTS), [])

    def test_correct_pairs_pass_also_with_short_names_and_rounding(self):
        self.assertEqual(self.bad("Diesel gives 62% of acidification and 42.4% of climate change."), [])

    def test_a_number_not_tied_to_a_name_is_found(self):
        self.assertEqual(self.bad("The largest share is 42.4%."), ["42.4"])

    def test_numbers_about_the_whole_run_pass(self):
        self.assertEqual(self.bad("We read 16 categories."), [])

    def test_a_table_row_stays_whole_when_a_unit_ends_with_a_full_stop(self):
        facts = {"top": [{"category": "Particulate matter", "unit": "disease inc.",
                          "contributor": "Diesel, burned", "share_pct": 88.6}]}
        row = "| Particulate matter | disease inc. | Diesel, burned | 88.6% |"
        self.assertEqual(unsupported_claims(row, facts), [])

    def test_the_sentence_is_returned(self):
        result = unsupported_claims("Fine. Diesel gives 42.4% of acidification.", self.FACTS)
        self.assertEqual(result, [("42.4", "Diesel gives 42.4% of acidification.")])


class FullRunTests(TmpCase):
    def test_hotspots_and_scenarios_are_written_and_the_report_passes_both_checks(self):
        a = self.export([("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 10.0]),
                         ("Climate change - Fossil", "kg CO2 eq", 90.0, [55.0, 27.0, 8.0]),
                         ("Water use", "m3", 50.0, [5.0, 40.0, 5.0]),
                         ("Toxicity", "CTUe", 20.0, [16.0, -2.0, 6.0]),
                         ("Land use", "Pt", 10.0, [2.0, 3.0, 5.0])])
        w = self.export(weighted([("Climate change", 0.5), ("Water use", 0.2), ("Toxicity", 0.2),
                                  ("Land use", 0.1)]), name="w.xlsx", indicator="Weighting")
        b = self.export([("Global warming", "kg CO2 eq", 98.0, [58.8, 29.4, 9.8])], name="b.xlsx",
                        method="Method Y")
        mapping = self.text("m.csv", "category_a,category_b\nClimate change,Global warming\n")
        groups = self.text("g.csv", "contributor,group\nP1,process\nP2,process\nP3,workforce\n")
        scen = self.text("s.csv", "scenario,contributor,change_pct\nLess P1,P1,-30\n")
        out = self.path("out")
        facts = run(a, out, compare=b, mapping=mapping, contributor="P1", groups=groups,
                    weighting=w, scenarios=scen)
        self.assertEqual([f["name"] for f in facts["provenance"]["files"] if f["name"].endswith("csv")],
                         ["g.csv", "m.csv", "s.csv"])
        for name in ("pef_hotspots.csv", "scenarios.csv", "shares.csv", "report.md"):
            self.assertTrue(os.path.exists(os.path.join(out, name)), name)
        self.assertEqual(facts["categories"], 4)
        self.assertEqual(facts["subindicators"], ["Climate change - Fossil"])
        self.assertTrue(facts["credits"])
        self.assertEqual(facts["pef"]["most_relevant_categories"],
                         ["Climate change", "Water use", "Toxicity"])
        self.assertEqual(facts["scenarios"][0]["results"][0],
                         {"category": "Climate change", "unit": "kg CO2 eq", "result": "82",
                          "result_value": 82.0, "change_pct": -18.0})
        with open(os.path.join(out, "report.md"), encoding="utf-8") as f:
            report = f.read()
        self.assertEqual(unsupported_numbers(report, facts), [])
        self.assertEqual(unsupported_claims(report, facts), [])


class CommandLineTests(TmpCase):
    def test_claims_option_fails_on_a_wrong_pair(self):
        facts = self.text("f.json", json.dumps(ClaimCheckTests.FACTS))
        draft = self.text("d.md", "Diesel gives 42.4% of acidification.")
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(["check", draft, facts]), 0)
            self.assertEqual(main(["check", draft, facts, "--claims"]), 1)
        self.assertIn("42.4", out.getvalue())


if __name__ == "__main__":
    unittest.main()
