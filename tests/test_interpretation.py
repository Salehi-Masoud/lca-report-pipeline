"""The Interpretation section: the evaluation, the conclusions and the author's answers.

Expected values are worked out by hand from the example files (examples/) and from small
invented exports. Rules: ISO 14044:2006, 4.5.3 and 4.5.4; Commission Recommendation (EU)
2021/2279, Annex I, sections 6.2 and 6.4.
"""
import csv
import os
import re
import tempfile
import unittest

from lcareport import interpretation as interp
from lcareport.facts import unsupported_claims, unsupported_numbers
from lcareport.pipeline import run
from lcareport.settings import read_settings
from lcareport.wording import unsupported_wording
from tests.helpers import EF31, write_compare, write_export

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES = os.path.join(HERE, "examples")
NAMES = ("Example service", "Diesel, burned in machine {GLO}| market for diesel | Cut-off, U",
         "Electricity, low voltage {IT}| market | Cut-off, U")


def without_author(text: str) -> str:
    """The report without the part that the author wrote: the checks do not apply to it."""
    return re.sub(r"### The author's interpretation.*?(?=\n## )", "", text, flags=re.S)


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
        """Run, and check every sentence that the tool wrote."""
        facts = run(export, self.path("out"), pdf=False, **options)
        with open(self.path("out/report.md"), encoding="utf-8") as f:
            self.text = f.read()
        checked = without_author(self.text)
        self.assertEqual(unsupported_numbers(checked, facts), [])
        self.assertEqual(unsupported_claims(checked, facts), [])
        self.assertEqual(unsupported_wording(checked, facts), [])
        return facts


class ChairTests(unittest.TestCase):
    """The invented chair of the examples, with every input of make_example.py."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        e = lambda name: os.path.join(EXAMPLES, name)
        cls.facts = run(e("chair.xlsx"), cls.tmp.name, compare=e("chair_ReCiPe2016.xlsx"),
                        groups=e("groups.csv"), scenarios=e("scenarios.csv"), stages=e("stages.csv"),
                        quality=e("data_quality.csv"), pdf=False,
                        report={"scope": "Goal: test\nFunctional unit: 1 chair\nSystem boundary: cradle to gate\n"
                                         "Data sources: invented"})
        with open(os.path.join(cls.tmp.name, "report.md"), encoding="utf-8") as f:
            cls.text = f.read()
        cls.said = interp.sentences(cls.facts)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_the_main_contributor_and_how_much_it_can_change(self):
        # Electricity 1.175 and Acrylic varnish 0.886 kg CO2 eq:
        # (1.175 - 0.886) / 1.175 = 24.6%; (1.175 - 0.886) / 0.886 = 32.6%
        main = self.facts["interpretation"]["main"]
        self.assertEqual((main["fall_pct"], main["rise_pct"], main["close"]), (24.6, 32.6, False))
        self.assertIn("Electricity stays the main contributor to climate change unless it falls by more than "
                      "24.6% or Acrylic varnish rises by more than 32.6%. The data of Electricity are rated "
                      "excellent (DQR 1.25), those of Acrylic varnish fair (DQR 3.25).", self.said["solid"])

    def test_a_result_that_credits_make_sensitive(self):
        # land use: Sawnwood 310 of 282.1 Pt = 109.9%, so 10% of it changes the result by 11.0%
        self.assertIn("In land use, credits offset part of the burdens: a change of 10% in Sawnwood changes "
                      "the result by 11.0%.", self.said["solid"])

    def test_the_end_of_the_list_of_most_relevant_categories(self):
        # the first six categories give 79.7%; acidification 0.0206408 / freshwater eutrophication 0.0181224 - 1
        end = self.facts["interpretation"]["pef_end"]
        self.assertEqual((end["before_pct"], end["rise_pct"], end["close"]), (79.7, 13.9, False))
        self.assertIn("The list of most relevant categories ends with acidification: the categories before it "
                      "give 79.7% of the single score, less than 80%. Eutrophication, freshwater, the next "
                      "category, would take its place if its weighted result were 13.9% higher.",
                      self.said["solid"])

    def test_completeness_and_consistency(self):
        self.assertEqual(self.said["checks"], [
            "Acrylic varnish is a most relevant process with data rated fair (DQR 3.25) and 16.2% of the weight "
            "in the data quality of the study.",
            "Checked, with nothing to report: categories with a result of zero, processes without results, "
            "export settings that leave out processes or emissions and ecoinvent system models."])

    def test_conclusions(self):
        # (1.175 + 0.886 + 0.7807) / 4.7291 = 60.1%; 43.6% with two processes is not more than half
        self.assertEqual(self.said["conclusions"], [
            "A change in Electricity, Acrylic varnish or Heat has the largest effect on climate change: together "
            "they give 60.1% of it.",
            "Improving Acrylic varnish, Steel or Sawnwood acts on 6 of the 7 most relevant categories each.",
            "Of the scenarios, Both changes lowers climate change the most, by 23.0%.",
            "No scenario lowers one impact category and raises another."])

    def test_limits_name_only_what_this_study_lacks(self):
        self.assertEqual(self.said["limits"], [
            "No model variant is compared, so the effect of modelling choices, such as allocation or the "
            "choice of datasets, is not tested."])

    def test_the_section_is_in_the_report_and_passes_every_check(self):
        for part in ("## Interpretation", "### How solid the main findings are", "### Completeness and consistency",
                     "### Conclusions and limits"):
            self.assertIn(part, self.text)
        self.assertLess(self.text.index("## Interpretation"), self.text.index("## Annex: tables"))
        self.assertGreater(self.text.index("## Interpretation"), self.text.index("## Comparison of impact"))
        self.assertIn("The 10% used below is the test value of this report, not a limit from a standard.", self.text)
        self.assertNotIn("The author's interpretation", self.text)
        self.assertEqual(unsupported_numbers(self.text, self.facts), [])
        self.assertEqual(unsupported_claims(self.text, self.facts), [])
        self.assertEqual(unsupported_wording(self.text, self.facts), [])

    def test_questions_for_the_author(self):
        self.assertEqual([q["question"] for q in interp.questions_of(self.facts)], [
            "Why is Electricity the main contributor to climate change?",
            "How do these results compare with other studies of similar products?",
            "Does the model include every process that the goal and scope need? What is left out, and why?",
            "Which data are least certain, and could better data change the conclusions?",
            "What do you recommend, to whom, and is it feasible?"])


class ProductTests(unittest.TestCase):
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

    def test_the_lowest_product_and_how_much_it_can_change(self):
        # Wooden chair 4.7291 and Plywood chair 6.07228 kg CO2 eq: 1.34318 / 4.7291 = 28.4%; / 6.07228 = 22.1%
        self.assertIn("Wooden chair stays the lowest for climate change unless it rises by more than 28.4% or "
                      "Plywood chair falls by more than 22.1%.", self.said["solid"])

    def test_categories_where_the_order_is_uncertain(self):
        self.assertIn("In 3 of the 16 impact categories, the lowest product is less than 10% below the next one: "
                      "particulate matter (3.9%); photochemical ozone formation (6.3%); and human toxicity, "
                      "cancer (7.4%). In these categories, the order of the products is uncertain.",
                      self.said["solid"])

    def test_conclusion_and_questions(self):
        self.assertIn("Wooden chair has the lowest result in 15 of the 16 impact categories, in 12 of them by "
                      "10% or more.", self.said["conclusions"])
        questions = [q["question"] for q in interp.questions_of(self.facts)]
        self.assertEqual(questions[:2], [
            "Do the products have the same functional unit and comparable system boundaries?",
            "Why does Wooden chair have the lowest result for climate change?"])

    def test_the_section_passes_every_check(self):
        self.assertIn("## Interpretation", self.text)
        self.assertLess(self.text.index("## Interpretation"), self.text.index("## Annex: tables"))
        self.assertEqual(unsupported_numbers(self.text, self.facts), [])
        self.assertEqual(unsupported_claims(self.text, self.facts), [])
        self.assertEqual(unsupported_wording(self.text, self.facts), [])


class RuleTests(Case):
    def test_two_equal_contributions(self):
        self.go(self.export([("Climate change", "kg CO2 eq", 110.0, [50.0, 50.0, 10.0])]))
        self.assertIn("Direct emissions and Diesel give almost the same contribution to climate change, so either "
                      "can be called the main contributor.", self.text)

    def test_a_close_order_is_called_uncertain(self):
        # (100 - 95) / 100 = 5.0%, less than the 10% tested
        self.go(self.export([("Climate change", "kg CO2 eq", 205.0, [100.0, 95.0, 10.0])]))
        self.assertIn("Direct emissions stay the main contributor to climate change unless they fall by more "
                      "than 5.0% or Diesel rises by more than 5.3%. This is less than the 10% tested in this "
                      "report, so the order of these two processes is uncertain.", self.text)

    def test_names_with_commas_are_kept_apart(self):
        self.assertEqual(interp._either(["Transport, car, petrol", "Transport, car, diesel"]),
                         "Transport, car, petrol; or Transport, car, diesel")
        self.assertEqual(interp._either(["Electricity", "Acrylic varnish", "Heat"]), "Electricity, Acrylic varnish or Heat")

    def test_the_test_value_follows_the_change_of_the_report(self):
        self.go(self.export([("Climate change", "kg CO2 eq", 205.0, [100.0, 95.0, 10.0])]), change=0.04)
        self.assertNotIn("order of these two processes is uncertain", self.text)
        self.assertIn("Direct emissions stay the main contributor to climate change unless they fall by more "
                      "than 5.0% or Diesel rises by more than 5.3%.", self.text)
        self.assertIn("The 4% used below is the test value", self.text)

    def test_one_positive_process_gives_no_order(self):
        self.go(self.export([("Climate change", "kg CO2 eq", 80.0, [100.0, -20.0, 0.0])]))
        self.assertNotIn("stays the main contributor", self.text)

    def test_burdens_and_credits_that_cancel_out(self):
        self.go(self.export([("Climate change", "kg CO2 eq", 0.0, [10.0, -10.0, 0.0]),
                             ("Water use", "m3", 6.0, [1.0, 2.0, 3.0])]))
        self.assertIn("In climate change, burdens and credits cancel out, so changes in percent cannot be given.",
                      self.text)

    def test_credits_larger_than_the_burdens(self):
        self.go(self.export([("Climate change", "kg CO2 eq", -5.0, [10.0, -12.0, -3.0]),
                             ("Water use", "m3", 6.0, [1.0, 2.0, 3.0])]))
        self.assertIn("In climate change, credits are larger than the burdens: a change of 10% in Diesel changes "
                      "the result by 24.0%.", self.text)

    def test_a_category_and_a_process_without_results(self):
        self.go(self.export([("Climate change", "kg CO2 eq", 100.0, [60.0, 40.0, 0.0]),
                             ("Water use", "m3", 0.0, [0.0, 0.0, 0.0])]))
        self.assertIn("Water use is zero in this export: either the method has no characterisation factors for it, "
                      "or the model has no data for it.", self.text)
        self.assertIn("Electricity has no result in any impact category: its amount or its data may be missing.",
                      self.text)

    def test_the_analysed_process_without_direct_emissions_is_normal(self):
        self.go(self.export([("Climate change", "kg CO2 eq", 100.0, [0.0, 60.0, 40.0])]))
        self.assertNotIn("has no result in any impact category", self.text)

    def test_export_settings_that_leave_something_out(self):
        self.go(self.export([("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 10.0])],
                            settings=[("Exclude infrastructure processes: ", "Yes"),
                                      ("Exclude long-term emissions: ", "No")]))
        self.assertIn("The results leave out infrastructure processes, such as buildings and machines (export "
                      "setting).", self.text)
        self.assertNotIn("long-term emissions (export setting)", self.text)

    def test_two_ecoinvent_system_models(self):
        names = ("Example service", "Diesel {GLO}| market for diesel | Cut-off, U",
                 "Electricity {IT}| market for electricity | APOS, U", "Heat {CH}| market for heat | Cut-off, S")
        self.go(self.export([("Climate change", "kg CO2 eq", 100.0, [10.0, 50.0, 30.0, 10.0])], processes=names))
        self.assertIn("The processes come from 2 ecoinvent system models: Cut-off (2 processes) and APOS "
                      "(1 process). Each system model has its own allocation rules, so they should not be mixed "
                      "in one model.", self.text)

    def test_a_scenario_with_a_trade_off(self):
        rows = [("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 10.0]),
                ("Water use", "m3", 15.0, [5.0, -10.0, 20.0])]
        # less diesel: climate change -15.0%; water use +5 m3 of 15 = +33.3%
        self.go(self.export(rows), scenarios={"Less diesel": {NAMES[1]: -50}, "More power": {NAMES[2]: 10}})
        self.assertIn("Scenario Less diesel lowers climate change but raises water use by 33.3%: a trade-off "
                      "between categories.", self.text)
        self.assertIn("Of the scenarios, Less diesel lowers climate change the most, by 15.0%.", self.text)

    def test_one_process_with_more_than_half(self):
        self.go(self.export([("Climate change", "kg CO2 eq", 100.0, [70.0, 20.0, 10.0])]))
        self.assertIn("A change in Direct emissions has the largest effect on climate change: they give 70.0% of it.",
                      self.text)

    def test_a_result_spread_over_many_processes(self):
        names = tuple(f"Process {i}" for i in range(10))
        self.go(self.export([("Climate change", "kg CO2 eq", 100.0, [10.0] * 10)], processes=names))
        self.assertIn("Climate change is spread over many processes: the 4 largest give 40.0% of it together.",
                      self.text)

    def test_limits_without_scope_quality_or_second_method(self):
        self.go(self.export([("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 10.0])]))
        for limit in ("The data quality of the processes is not rated, so the report cannot say how reliable the "
                      "data are.", "The hotspots are not checked with a second impact assessment method.",
                      "The report does not state the goal, functional unit, system boundary and data sources, "
                      "so the results cannot be checked against them."):
            self.assertIn(limit, self.text)


class ProductRuleTests(Case):
    def compare(self, rows, **options):
        return write_compare(self.path("c.xlsx"), rows, **options)

    def test_results_that_cannot_be_compared_in_percent(self):
        self.go(self.compare([("Climate change", "kg CO2 eq", [10.0, 20.0]), ("Water use", "m3", [-1.0, 2.0])]))
        self.assertIn("In 1 category, the results are zero or negative and are not compared in percent: water use.",
                      self.text)
        self.assertIn("In every other impact category, the lowest product is at least 10% below the next one.",
                      self.text)

    def test_weighting_in_a_comparison(self):
        self.go(self.compare([("Total", "Pt", [10.0, 20.0]), ("Climate change", "Pt", [5.0, 9.0])],
                             indicator="Weighting"))
        self.assertIn("The products are compared with weighted results. ISO 14044:2006, 4.4.5, does not allow "
                      "weighting in a comparison that is disclosed to the public.", self.text)

    def test_one_impact_category(self):
        self.go(self.compare([("Climate change", "kg CO2 eq", [10.0, 20.0])]))
        self.assertIn("The comparison has one impact category. A comparison that is disclosed to the public needs a "
                      "sufficiently comprehensive set of impact categories (ISO 14044:2006, 4.4.5).", self.text)


class AnswerTests(Case):
    ROWS = [("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 10.0])]

    def test_answers_are_printed_under_the_author(self):
        self.go(self.export(self.ROWS), report={"author": "A. Author"},
                answers={1: "The machines run on diesel.\n\nThe second paragraph.", "3": "", 5: "Use less diesel."})
        part = self.text[self.text.index("### The author's interpretation"):]
        self.assertIn("Written by A. Author.", part)
        self.assertIn("**Why are Direct emissions the main contributor to climate change?**\n\nThe machines run on "
                      "diesel.\n\nThe second paragraph.", part)
        self.assertIn("**What do you recommend, to whom, and is it feasible?**\n\nUse less diesel.", part)
        self.assertNotIn("What is left out", part)
        self.assertIn("except the part “The author's interpretation”", self.text)

    def test_answers_from_a_file(self):
        path = self.path("answers.csv")
        with open(path, "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows([["question", "answer"], ["2", "Close to other studies."]])
        self.go(self.export(self.ROWS), answers=path)
        self.assertIn("**How do these results compare with other studies of similar products?**", self.text)
        self.assertIn("Written by the author.", self.text)

    def test_a_question_that_does_not_exist(self):
        with self.assertRaisesRegex(ValueError, "number from 1 to 5"):
            run(self.export(self.ROWS), self.path("out"), answers={7: "Text"}, pdf=False)

    def test_numbers_of_an_answer_are_never_support(self):
        facts = self.go(self.export(self.ROWS), answers={2: "Other studies give 5.2 kg CO2 eq."})
        self.assertEqual(unsupported_numbers("Other studies give 5.2 kg CO2 eq.", facts), ["5.2"])
        self.assertEqual(interp.answer_notes(facts), [
            "Answer 2 has numbers that are not in the results: 5.2. This is fine for numbers from other "
            "studies; check the rest.",
            "Not answered, so left out of the report: questions 1, 3, 4 and 5."])

    def test_wrong_words_in_an_answer_are_named(self):
        facts = self.go(self.export(self.ROWS), answers={1: "Diesel is the main contributor to climate change."})
        self.assertIn('Answer 1: "main contributor": the largest contributor to Climate change is Example service.',
                      interp.answer_notes(facts))

    def test_no_answers(self):
        facts = self.go(self.export(self.ROWS))
        self.assertEqual(interp.answer_notes(facts), [
            'No question of the interpretation is answered, so the report has no part "The author\'s '
            'interpretation".'])

    def test_answers_in_the_settings_file(self):
        settings = self.path("my settings.json")
        with open(settings, "w", encoding="utf-8") as f:
            f.write('{"lcareport_settings": 1, "answers": {"1": {"question": "Why is Heat the main contributor to '
                    'climate change?", "answer": "Old answer."}, "5": {"question": "What do you recommend, to '
                    'whom, and is it feasible?", "answer": "Use less diesel."}}}')
        facts = self.go(self.export(self.ROWS), settings=settings)
        self.assertIn("Old answer.", self.text)
        self.assertIn("Use less diesel.", self.text)
        self.assertEqual(facts["provenance"]["settings_changes"], [
            'The question "Why is Heat the main contributor to climate change?" is now "Why are Direct emissions '
            'the main contributor to climate change?". Check your answer.'])

    def test_a_settings_file_of_version_0_4_0_has_no_answers(self):
        self.assertEqual(read_settings('{"lcareport_settings": 1, "title": "T"}')["answers"], {})
        with self.assertRaisesRegex(ValueError, "answers"):
            read_settings('{"lcareport_settings": 1, "answers": {"1": "not a table"}}')


class VariantTests(Case):
    ROWS = [("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 10.0]),
            ("Water use", "m3", 50.0, [5.0, 40.0, 5.0]),
            ("Land use", "Pt", 20.0, [10.0, 9.0, 1.0])]

    def test_a_file_name_with_a_date_and_underscores(self):
        # found with real exports: the check removed the date before it looked for the name
        other = self.export([("Climate change", "kg CO2 eq", 112.0, [60.0, 42.0, 10.0])] + self.ROWS[1:],
                            "L1_mass_allocation_2026-11-24.xlsx")
        facts = self.go(self.export(self.ROWS), variants=[other])
        self.assertEqual(facts["variants"][0]["variant"], "L1 mass allocation 2026-11-24")
        self.assertIn("In variant L1 mass allocation 2026-11-24, climate change is 12.0% higher", self.text)

    def test_a_variant_where_the_findings_hold(self):
        other = self.export([("Climate change", "kg CO2 eq", 112.0, [60.0, 42.0, 10.0]),
                             ("Water use", "m3", 50.0, [5.0, 40.0, 5.0]),
                             ("Land use", "Pt", 20.0, [10.0, 9.0, 1.0])], "mass allocation.xlsx")
        facts = self.go(self.export(self.ROWS), variants=[other])
        self.assertEqual(facts["variants"][0]["variant"], "mass allocation")
        self.assertIn("## Model variants", self.text)
        self.assertIn("In variant mass allocation, climate change is 12.0% higher than in the model: 112 instead "
                      "of 100 kg CO2 eq.", self.text)
        self.assertIn("In variant mass allocation, Direct emissions stay the main contributor to climate change.",
                      self.text)
        self.assertIn("In variant mass allocation, 1 of the 3 impact categories changes by more than 10%: climate "
                      "change (+12.0%).", self.text)
        self.assertIn("| Climate change | mass allocation | +12.0% |", self.text)
        self.assertIn("Direct emissions stay the main contributor to climate change in the model variant.",
                      self.text)
        self.assertNotIn("No model variant is compared", self.text)

    def test_a_variant_with_another_main_contributor(self):
        other = self.export([("Climate change", "kg CO2 eq", 100.0, [20.0, 70.0, 10.0]),
                             ("Water use", "m3", 50.0, [5.0, 40.0, 5.0]),
                             ("Land use", "Pt", 20.0, [10.0, 9.0, 1.0])], "other diesel.xlsx")
        self.go(self.export(self.ROWS), variants=[other])
        self.assertIn("In variant other diesel, the main contributor to climate change becomes Diesel, with 70 kg CO2 "
                      "eq (70.0%).", self.text)
        self.assertIn("In variant other diesel, climate change is the same as in the model: 100 kg CO2 eq.",
                      self.text)
        self.assertEqual(unsupported_wording("In variant other diesel, Diesel is the main contributor to climate "
                                             "change.", self.facts_of()), [])
        self.assertNotEqual(unsupported_wording("Diesel is the main contributor to climate change.",
                                                self.facts_of()), [])

    def facts_of(self):
        import json
        with open(self.path("out/facts.json"), encoding="utf-8") as f:
            return json.load(f)

    def test_a_variant_needs_the_same_method(self):
        other = self.export(self.ROWS, "b.xlsx", method="Method Y")
        with self.assertRaisesRegex(ValueError, "same method"):
            run(self.export(self.ROWS), self.path("out"), variants=[other], pdf=False)

    def test_a_variant_needs_the_same_categories(self):
        other = self.export(self.ROWS[:2], "b.xlsx")
        with self.assertRaisesRegex(ValueError, "Land use"):
            run(self.export(self.ROWS), self.path("out"), variants=[other], pdf=False)

    def test_variants_need_one_results_file(self):
        with self.assertRaisesRegex(ValueError, "one results file"):
            run([self.export(self.ROWS), self.export(self.ROWS, "b.xlsx", product="1 p Other")], self.path("out"),
                variants=[self.export(self.ROWS, "c.xlsx")], pdf=False)

    def test_variants_are_not_for_a_comparison_of_products(self):
        path = write_compare(self.path("c.xlsx"), [("Climate change", "kg CO2 eq", [10.0, 20.0])])
        with self.assertRaisesRegex(ValueError, "contribution"):
            run(path, self.path("out"), variants=[self.export(self.ROWS)], pdf=False)

    def test_the_most_relevant_categories_of_a_variant(self):
        # land use is 0.07% of the single score in the model and 40% in the variant
        rows = [(c, u, sum(v), v) for c, u, v in _ef()]
        other = [(c, u, t * (1000 if c == "Land use" else 1), [x * (1000 if c == "Land use" else 1) for x in v])
                 for c, u, t, v in rows]
        facts = self.go(self.export(rows, method=EF31), variants=[self.export(other, "more land.xlsx", method=EF31)])
        relevant = facts["variants"][0]["relevant"]
        self.assertIn("Land use", relevant["added"])
        self.assertIn("In variant more land, the list of most relevant categories gains land use", self.text)


class CommandTests(Case):
    ROWS = [("Climate change", "kg CO2 eq", 100.0, [60.0, 30.0, 10.0])]

    def test_the_questions_go_out_and_the_answers_come_back(self):
        from lcareport.__main__ import main
        export, out = self.export(self.ROWS), self.path("out")
        self.assertEqual(main(["run", export, "--out", out]), 0)
        with open(os.path.join(out, "questions.csv"), encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([r["question"] for r in rows], ["1", "2", "3", "4", "5"])
        self.assertEqual(rows[0]["text"], "Why are Direct emissions the main contributor to climate change?")
        self.assertEqual({r["answer"] for r in rows}, {""})
        rows[0]["answer"] = "The machines run on diesel."
        answers = self.path("answers.csv")
        with open(answers, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, ["question", "text", "answer"])
            w.writeheader()
            w.writerows(rows)
        variant = self.export([("Climate change", "kg CO2 eq", 90.0, [50.0, 30.0, 10.0])], "lower diesel.xlsx")
        self.assertEqual(main(["run", export, "--out", out, "--answers", answers, "--variant", variant]), 0)
        with open(os.path.join(out, "report.md"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn("The machines run on diesel.", text)
        self.assertIn("In variant lower diesel, climate change is 10.0% lower than in the model", text)
        with open(os.path.join(out, "questions.csv"), encoding="utf-8") as f:
            self.assertEqual(next(csv.DictReader(f))["answer"], "The machines run on diesel.")
        self.assertTrue(os.path.exists(os.path.join(out, "variants.csv")))


def _ef():
    from tests.helpers import EF_ROWS
    return [(c, u, v) for c, u, v in EF_ROWS if not c.startswith("Climate change - ")]


if __name__ == "__main__":
    unittest.main()
