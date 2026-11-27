"""Tests for the wording check: claims without a wrong number, such as "the
main contributor", "more than half", "increases" or "most relevant"."""
import unittest

from lcareport.wording import unsupported_wording

DIESEL = "Diesel, burned in machinery"
ELECTRICITY = "Electricity, medium voltage"
REFRIGERANT = "Refrigerant, fugitive emission"

FACTS = {
    "top": [
        {"category": "Climate change", "rank": 1, "contributor": DIESEL, "share_pct": 45.6},
        {"category": "Climate change", "rank": 2, "contributor": REFRIGERANT, "share_pct": 22.8},
        {"category": "Water use", "rank": 1, "contributor": ELECTRICITY, "share_pct": 40.0},
        {"category": "Water use", "rank": 2, "contributor": DIESEL, "share_pct": 20.0},
        {"category": "Particulate matter", "rank": 1, "contributor": DIESEL, "share_pct": 76.9},
    ],
    "pef": {
        "most_relevant_categories": ["Climate change", "Particulate matter", "Water use"],
        "categories": [{"category": c} for c in
                       ("Climate change", "Particulate matter", "Water use", "Land use")],
        "processes": [{"category": "Climate change", "contributor": DIESEL},
                      {"category": "Climate change", "contributor": REFRIGERANT},
                      {"category": "Water use", "contributor": ELECTRICITY}],
    },
    "scenarios": [{"scenario": "Less diesel",
                   "changes": [{"contributor": DIESEL, "change_pct": -30.0}],
                   "results": [{"category": "Climate change", "change_pct": -13.7},
                               {"category": "Water use", "change_pct": -6.0},
                               {"category": "Land use", "change_pct": 0.0}]}],
}


def flagged(text):
    return [phrase.lower() for phrase, _, _ in unsupported_wording(text, FACTS)]


class RankTests(unittest.TestCase):
    def test_a_wrong_main_contributor_is_found_with_the_right_one_named(self):
        found = unsupported_wording("Diesel is the main contributor to water use.", FACTS)
        self.assertEqual(len(found), 1)
        self.assertIn("Electricity", found[0][2])

    def test_correct_main_contributors_pass(self):
        self.assertEqual(flagged("Diesel is the largest contributor to climate change."), [])
        self.assertEqual(flagged("Electricity is the main source of water use, and diesel the "
                                 "largest contributor to particulate matter."), [])

    def test_second_largest(self):
        self.assertEqual(flagged("Diesel is the second largest contributor to water use."), [])
        self.assertEqual(flagged("Diesel is the second largest contributor to climate change."),
                         ["second largest"])

    def test_one_of_the_main_contributors(self):
        self.assertEqual(flagged("Diesel is one of the main contributors to water use."), [])
        self.assertEqual(flagged("Refrigerant is one of the main contributors to water use."),
                         ["one of the main"])

    def test_with_a_large_credit_the_largest_positive_contributor_is_also_accepted(self):
        facts = {"top": [
            {"category": "Water use", "rank": 1, "contributor": "Wastewater, treatment", "share_pct": -95.2},
            {"category": "Water use", "rank": 2, "contributor": "Tap water, market", "share_pct": 93.7},
            {"category": "Water use", "rank": 3, "contributor": "Cotton, woven", "share_pct": 41.0}]}
        check = lambda s: [p for p, _, _ in unsupported_wording(s, facts)]
        self.assertEqual(check("Tap water is the main contributor to water use."), [])
        self.assertEqual(check("Wastewater is the largest contribution to water use."), [])
        self.assertEqual(check("Cotton is the main contributor to water use."), ["main contributor"])
        self.assertEqual(check("Cotton is the second largest contributor to water use."), [])

    def test_a_negated_sentence_is_not_checked(self):
        self.assertEqual(flagged("Diesel is not the main contributor to water use."), [])


class ShareWordTests(unittest.TestCase):
    def test_more_than_half(self):
        self.assertEqual(flagged("Diesel gives more than half of particulate matter."), [])
        self.assertEqual(flagged("Diesel gives more than half of climate change."),
                         ["more than half"])

    def test_less_than_half(self):
        self.assertEqual(flagged("Electricity gives less than half of water use."), [])
        self.assertEqual(flagged("Diesel gives less than half of particulate matter."),
                         ["less than half"])


class DirectionTests(unittest.TestCase):
    def test_the_direction_of_a_scenario_result_is_checked(self):
        self.assertEqual(flagged("Less diesel reduces climate change and water use."), [])
        self.assertEqual(flagged("Less diesel increases water use."), ["increases"])

    def test_words_inside_the_scenario_name_do_not_count(self):
        # "Less" is part of the name; "less than" is not a direction word
        self.assertEqual(flagged("Less diesel lowers climate change by less than a fifth."), [])

    def test_no_change_is_neither_up_nor_down(self):
        self.assertEqual(flagged("Less diesel reduces land use."), ["reduces"])


class MostRelevantTests(unittest.TestCase):
    def test_most_relevant_categories(self):
        self.assertEqual(flagged("Climate change and water use are most relevant categories."), [])
        self.assertEqual(flagged("Land use is a most relevant category."), ["most relevant category"])

    def test_the_most_relevant_category(self):
        self.assertEqual(flagged("Climate change is the most relevant category."), [])
        self.assertEqual(flagged("Water use is the most relevant category."),
                         ["the most relevant category"])

    def test_most_relevant_processes(self):
        self.assertEqual(flagged("Refrigerant is a most relevant process for climate change."), [])
        self.assertEqual(flagged("Refrigerant is a most relevant process for water use."),
                         ["most relevant process"])


class TextTests(unittest.TestCase):
    def test_sentences_without_names_are_not_checked(self):
        self.assertEqual(flagged("The main contributors are listed below. Results increase."), [])

    def test_the_sentence_and_reason_are_returned(self):
        phrase, sentence, reason = unsupported_wording(
            "Fine. Less diesel increases water use.", FACTS)[0]
        self.assertEqual(sentence, "Less diesel increases water use.")
        self.assertIn("-6.0%", reason)


if __name__ == "__main__":
    unittest.main()
