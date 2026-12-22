"""Every rule of the report has a published source (review of 22 December 2026).

- Differences between two results: Humbert et al. 2009, section 2.4 (10% for global warming and
  energy, 30% for respiratory inorganics, acidification and eutrophication, a factor of 10 for
  toxicity; no limit for the other categories).
- Where the impact is: Annex I, 6.3.3 (processes that give more than 80%, absolute values, 6.3.5).
- Life cycle stages: Annex I, 6.3.2 (after the run without the use stage, the list is that result
  plus the use stage).
- Questions for the author: Annex I, 6.2 and 6.4; ISO 14044:2006, 4.5.

Expected values are worked out by hand.
"""
import importlib
import json
import os
import tempfile
import unittest

from lcareport import interpretation as interp
from lcareport import significance
from lcareport.facts import STAGE_SOURCE, unsupported_claims, unsupported_numbers
from lcareport.pipeline import run
from lcareport.wording import unsupported_wording
from tests.helpers import EF31, write_compare, write_export

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES = os.path.join(HERE, "examples")
NAMES = ("Example service", "Diesel, burned in machine {GLO}| market for diesel | Cut-off, U",
         "Electricity, low voltage {IT}| market | Cut-off, U")


class LimitTests(unittest.TestCase):
    def test_the_limits_of_the_paper_for_ef_names(self):
        self.assertEqual(significance.limit("Climate change")["limit"], "10%")
        self.assertEqual(significance.limit("Resource use, fossils")["limit"], "10%")
        self.assertEqual(significance.limit("Particulate matter")["limit"], "30%")
        self.assertEqual(significance.limit("Acidification")["limit"], "30%")
        self.assertEqual(significance.limit("Eutrophication, marine")["limit"], "30%")
        self.assertEqual(significance.limit("Human toxicity, cancer")["limit"], "factor 10")
        self.assertEqual(significance.limit("Ecotoxicity, freshwater")["limit"], "factor 10")

    def test_categories_that_the_paper_does_not_cover(self):
        for name in ("Ozone depletion", "Ionising radiation", "Photochemical ozone formation", "Land use",
                     "Water use", "Resource use, minerals and metals"):
            self.assertIsNone(significance.limit(name), name)

    def test_names_of_other_methods(self):
        self.assertEqual(significance.limit("Global warming")["paper"], "global warming")
        self.assertEqual(significance.limit("Climate change - Fossil")["paper"], "global warming")
        self.assertEqual(significance.limit("Fossil resource scarcity")["paper"], "energy")
        self.assertEqual(significance.limit("Non-renewable energy")["paper"], "energy")
        self.assertEqual(significance.limit("Respiratory inorganics")["paper"], "respiratory inorganics")
        self.assertEqual(significance.limit("Fine particulate matter formation")["paper"], "respiratory inorganics")
        self.assertEqual(significance.limit("Terrestrial acid/nutri")["paper"], "acidification")
        self.assertEqual(significance.limit("Carcinogens")["paper"], "toxicity")

    def test_a_difference_in_percent(self):
        # 100 and 89: 11% of 100 is more than 10%; 100 and 91: 9% is not
        self.assertTrue(significance.beyond(100.0, 89.0, "Climate change"))
        self.assertFalse(significance.beyond(100.0, 91.0, "Climate change"))
        self.assertFalse(significance.beyond(100.0, 70.0, "Acidification"))       # 30% is not more than 30%
        self.assertTrue(significance.beyond(100.0, 69.0, "Acidification"))

    def test_a_factor_of_ten(self):
        self.assertFalse(significance.beyond(100.0, 11.0, "Human toxicity, cancer"))   # factor 9.1
        self.assertTrue(significance.beyond(100.0, 10.0, "Human toxicity, cancer"))
        self.assertTrue(significance.beyond(1.0, 10.0, "Human toxicity, cancer"))
        self.assertFalse(significance.beyond(1.0, 2.0, "Human toxicity, cancer"))      # +100% is no factor 10

    def test_no_limit_and_no_reference(self):
        self.assertIsNone(significance.beyond(100.0, 10.0, "Land use"))
        self.assertIsNone(significance.beyond(0.0, 10.0, "Climate change"))
        self.assertTrue(significance.beyond(10.0, -10.0, "Human toxicity, cancer"))  # other sign
        self.assertTrue(significance.beyond(10.0, 0.0, "Human toxicity, cancer"))


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name

    def path(self, name):
        return os.path.join(self.dir, name)

    def export(self, rows, name="a.xlsx", **options):
        options.setdefault("processes", NAMES)
        return write_export(self.path(name), rows, **options)

    def go(self, export, **options):
        facts = run(export, self.path("out"), pdf=False, **options)
        with open(self.path("out/report.md"), encoding="utf-8") as f:
            self.text = f.read()
        self.assertEqual(unsupported_numbers(self.text, facts), [])
        self.assertEqual(unsupported_claims(self.text, facts), [])
        self.assertEqual(unsupported_wording(self.text, facts), [])
        return facts


class ProductLimitTests(unittest.TestCase):
    """The chairs of the examples: the lowest product and the next one in each category."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.facts = run(os.path.join(EXAMPLES, "chairs_compared.xlsx"), cls.tmp.name, pdf=False)
        with open(os.path.join(cls.tmp.name, "report.md"), encoding="utf-8") as f:
            cls.text = f.read()
        cls.said = interp.sentences(cls.facts)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_differences_within_the_limit_of_their_category(self):
        # (0.02256 - 0.0185) / 0.02256 = 18.0% for acidification: within 30%; human toxicity,
        # cancer 4.818 / 4.46 = 1.08: within a factor of 10
        self.assertIn("In 8 of the 16 impact categories, the difference between the lowest product and the next one "
                      "is within the limit for that category: particulate matter (3.9%); human toxicity, cancer "
                      "(7.4%); ecotoxicity, freshwater (10.6%); eutrophication, marine (11.9%); human toxicity, "
                      "non-cancer (12.1%); eutrophication, terrestrial (13.1%); eutrophication, freshwater (13.8%); "
                      "and acidification (18.0%). In these categories, the difference is not significant by these "
                      "limits.", self.said["solid"])

    def test_categories_without_a_limit_are_not_judged(self):
        self.assertIn("In 6 impact categories, Humbert et al. 2009 give no limit, so the difference between the "
                      "lowest product and the next one is given without a judgement: photochemical ozone formation "
                      "(6.3%); resource use, minerals and metals (17.4%); water use (17.7%); ionising radiation "
                      "(21.1%); ozone depletion (22.3%); and land use (55.0%).", self.said["solid"])

    def test_the_conclusion_counts_only_differences_beyond_the_limit(self):
        # climate change 22.1% > 10% and resource use, fossils 22.8% > 10%
        self.assertIn("Wooden chair has the lowest result in 15 of the 16 impact categories, in 2 of them by more "
                      "than the limit.", self.said["conclusions"])

    def test_the_table_of_limits_is_in_the_report(self):
        part = self.text[self.text.index("## Interpretation"):]
        self.assertIn("| 10% | global warming; energy | Climate change; Resource use, fossils |", part)
        self.assertIn("| Factor 10 | toxicity | Ecotoxicity, freshwater; Human toxicity, cancer; Human toxicity, "
                      "non-cancer |", part)
        self.assertIn("| No limit | not covered |", part)
        self.assertIn("Humbert et al. 2009, section 2.4", part)
        self.assertNotIn("tested in this report", self.text)
        self.assertEqual(unsupported_numbers(self.text, self.facts), [])
        self.assertEqual(unsupported_claims(self.text, self.facts), [])
        self.assertEqual(unsupported_wording(self.text, self.facts), [])


class ProductRuleTests(Case):
    def test_every_difference_beyond_its_limit(self):
        self.go(write_compare(self.path("c.xlsx"), [("Climate change", "kg CO2 eq", [10.0, 20.0]),
                                                    ("Acidification", "mol H+ eq", [1.0, 2.0])]))
        self.assertIn("In every impact category with a limit, the difference between the lowest product and the "
                      "next one is more than the limit.", self.text)
        self.assertIn("Product A has the lowest result in 2 of the 2 impact categories, in all of them by more than "
                      "the limit.", self.text)


class VariantLimitTests(Case):
    ROWS = [("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 10.0]),
            ("Human toxicity, cancer", "CTUh", 10.0, [5.0, 4.0, 1.0]),
            ("Land use", "Pt", 20.0, [10.0, 9.0, 1.0])]

    def test_each_category_has_its_own_limit(self):
        # climate change +12%: more than 10%; human toxicity x3: no factor 10; land use x2: no limit
        other = self.export([("Climate change", "kg CO2 eq", 112.0, [60.0, 42.0, 10.0]),
                             ("Human toxicity, cancer", "CTUh", 30.0, [15.0, 12.0, 3.0]),
                             ("Land use", "Pt", 40.0, [20.0, 18.0, 2.0])], "b.xlsx")
        facts = self.go(self.export(self.ROWS), variants=[other])
        self.assertEqual(facts["variants"][0]["changed_count"], 1)
        self.assertIn("In variant b, 1 of the 3 impact categories differs from the model by more than the limit: "
                      "climate change (+12.0%).", self.text)
        part = self.text[self.text.index("## Model variants"):]
        self.assertIn("| No limit | not covered | Land use |", part)

    def test_a_factor_of_ten_in_toxicity(self):
        other = self.export([self.ROWS[0], ("Human toxicity, cancer", "CTUh", 100.0, [50.0, 40.0, 10.0]),
                             self.ROWS[2]], "b.xlsx")
        self.go(self.export(self.ROWS), variants=[other])
        self.assertIn("In variant b, 1 of the 3 impact categories differs from the model by more than the limit: "
                      "human toxicity, cancer (+900.0%).", self.text)

    def test_no_category_beyond_its_limit(self):
        other = self.export([("Climate change", "kg CO2 eq", 105.0, [60.0, 35.0, 10.0])] + self.ROWS[1:], "b.xlsx")
        self.go(self.export(self.ROWS), variants=[other])
        self.assertIn("In variant b, no impact category differs from the model by more than the limit.", self.text)


class SolidTests(Case):
    def test_a_close_order_gets_no_judgement(self):
        # (100 - 95) / 100 = 5.0%: the numbers are given, no source says when an order is uncertain
        self.go(self.export([("Climate change", "kg CO2 eq", 205.0, [100.0, 95.0, 10.0])]))
        self.assertIn("Direct emissions stay the main contributor to climate change unless they fall by more "
                      "than 5.0% or Diesel rises by more than 5.3%.", self.text)
        self.assertNotIn("is uncertain", self.text)
        self.assertNotIn("test change", self.text)

    def test_the_test_change_is_named_only_where_it_is_used(self):
        self.go(self.export([("Climate change", "kg CO2 eq", -5.0, [10.0, -12.0, -3.0]),
                             ("Water use", "m3", 6.0, [1.0, 2.0, 3.0])]), change=0.04)
        self.assertIn("In climate change, credits are larger than the burdens: a change of 4% in Diesel changes "
                      "the result by 9.6%.", self.text)
        self.assertIn("The 4% change used below is the test change of this report, not a limit from a standard.",
                      self.text)


class ChairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        e = lambda name: os.path.join(EXAMPLES, name)
        cls.out = cls.tmp.name
        cls.facts = run(e("chair.xlsx"), cls.out, compare=e("chair_ReCiPe2016.xlsx"), groups=e("groups.csv"),
                        scenarios=e("scenarios.csv"), stages=e("stages.csv"), quality=e("data_quality.csv"),
                        pdf=False)
        with open(os.path.join(cls.out, "report.md"), encoding="utf-8") as f:
            cls.text = f.read()
        cls.said = interp.sentences(cls.facts)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_the_end_of_the_list_of_most_relevant_categories(self):
        self.assertIn("The list of most relevant categories ends with acidification: the categories before it "
                      "give 79.7% of the single score, less than 80%. Eutrophication, freshwater, the next "
                      "category, would take its place if its weighted result were 13.9% higher. The user of the "
                      "PEF method may add categories to this list, but may not remove any (Annex I, 6.3.1).",
                      self.said["solid"])

    def test_where_the_impact_is_follows_the_80_percent_rule(self):
        # absolute values (wood residues -0.415 is a credit): 1.175 + 0.886 + 0.7807 + 0.68 + 0.662 + 0.5
        # = 4.6837 of 5.5591 = 84.3%; without sawnwood 75.3%
        self.assertIn("Electricity, Acrylic varnish, Heat, Corrugated board box, Steel and Sawnwood together give "
                      "more than 80% of climate change: 84.3% of the sum of absolute values (Annex I, 6.3.3).",
                      self.said["conclusions"])

    def test_no_grouping_of_categories(self):
        self.assertNotIn("clusters", self.facts)
        self.assertNotIn("Categories driven by the same processes", self.text)
        self.assertFalse(os.path.exists(os.path.join(self.out, "clusters.csv")))
        with self.assertRaises(ImportError):
            importlib.import_module("lcareport.ml")

    def test_the_method_comparison_gives_both_shares(self):
        self.assertNotIn("hardly depends", self.text)
        self.assertNotIn("depends on the method", self.text)

    def test_the_pairs_of_categories_are_named_in_the_method_notes(self):
        notes = self.text[self.text.index("## Method notes and limits"):]
        self.assertIn("The impact categories of the two methods are paired by name, not by a published table: "
                      "Climate change with Global warming", notes)

    def test_the_stage_rule_names_the_use_stage(self):
        self.assertIn("6.3.2", STAGE_SOURCE)
        self.assertIn("When the use stage gives more than 50%, the rule is run again without it, and the most "
                      "relevant stages are those of that run plus the use stage.", self.text)

    def test_every_sentence_passes_the_checks(self):
        self.assertEqual(unsupported_numbers(self.text, self.facts), [])
        self.assertEqual(unsupported_claims(self.text, self.facts), [])
        self.assertEqual(unsupported_wording(self.text, self.facts), [])


class WhereTests(Case):
    def test_two_processes_above_80_percent(self):
        self.go(self.export([("Climate change", "kg CO2 eq", 100.0, [70.0, 20.0, 10.0])]))
        self.assertIn("Direct emissions and Diesel together give more than 80% of climate change: 90.0% "
                      "(Annex I, 6.3.3).", self.text)

    def test_one_process_above_80_percent(self):
        self.go(self.export([("Climate change", "kg CO2 eq", 100.0, [10.0, 85.0, 5.0])]))
        self.assertIn("Diesel alone gives more than 80% of climate change: 85.0% (Annex I, 6.3.3).", self.text)

    def test_many_processes(self):
        names = tuple(f"Process {i}" for i in range(10))
        self.go(self.export([("Climate change", "kg CO2 eq", 100.0, [10.0] * 10)], processes=names))
        self.assertIn("Process 0, Process 1, Process 2, Process 3, Process 4 and 4 more together give more than "
                      "80% of climate change: 90.0% (Annex I, 6.3.3).", self.text)
        self.assertNotIn("spread", self.text)


class ComparisonTests(Case):
    def test_both_shares_of_the_widest_difference(self):
        a = self.export([("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 10.0])], method=EF31)
        b = self.export([("Global warming", "kg CO2 eq", 100.0, [55.0, 35.0, 10.0])], "b.xlsx", method="ReCiPe 2016")
        self.go(a, compare=b, contributor=NAMES[0])
        self.assertIn("The share of Direct emissions is 60.0% of climate change in this method and 55.0% of global "
                      "warming in the other one.", self.text)
        self.assertNotIn("hardly", self.text)

    def test_pairs_from_a_file(self):
        a = self.export([("Toxicity", "CTUe", 20.0, [16.0, 2.0, 2.0])])
        b = self.export([("Freshwater ecotoxicity", "kg 1,4-DCB", 10.0, [3.0, 5.0, 2.0])], "b.xlsx",
                        method="Method Y")
        mapping = self.path("pairs.csv")
        with open(mapping, "w", encoding="utf-8") as f:
            f.write("category_a,category_b\nToxicity,Freshwater ecotoxicity\n")
        self.go(a, compare=b, mapping=mapping)
        self.assertIn("The impact categories of the two methods are paired as given in pairs.csv.", self.text)


class QuestionTests(unittest.TestCase):
    def test_each_question_names_its_source(self):
        self.assertEqual([q["question"] for q in interp.questions("contributions", "Climate change", "Diesel")], [
            "Why is Diesel the main contributor to climate change? [Annex I, 6.4 (a)]",
            "Do the results answer the questions set in the goal of the study? [Annex I, 6.4 (b)]",
            "Does the model include every process that the goal and scope need? What is left out, and why? "
            "[ISO 14044:2006, 4.5.3.2; Annex I, 6.2 (a)]",
            "Which data are least certain, and could better data change the conclusions? "
            "[ISO 14044:2006, 4.5.3.3; Annex I, 6.2 (b) and 6.4 (c)]",
            "What do you recommend, to whom, and is it feasible? [ISO 14044:2006, 4.5.4; Annex I, 6.4 (c)]"])
        self.assertEqual([q["question"] for q in interp.questions("products", "Climate change", "Chair A")][:3], [
            "Do the products have the same functional unit and comparable system boundaries? "
            "[ISO 14044:2006, 4.2.3.7; Annex II, A.3.2]",
            "Why does Chair A have the lowest result for climate change? [Annex I, 6.4 (a)]",
            "Do the results answer the questions set in the goal of the study? [Annex I, 6.4 (b)]"])

    def test_a_new_source_alone_does_not_ask_to_check_the_answer(self):
        saved = {"5": {"question": "What do you recommend, to whom, and is it feasible?", "answer": "Less diesel."}}
        self.assertEqual(interp.changed_questions(saved, interp.questions("contributions", "Climate change", "X")),
                         [])


if __name__ == "__main__":
    unittest.main()
