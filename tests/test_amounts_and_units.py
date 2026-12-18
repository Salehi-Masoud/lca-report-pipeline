"""The facts hold amounts with their units, and the checks compare value and unit."""
import os
import tempfile
import unittest

from lcareport.facts import number_text, unsupported_claims, unsupported_numbers
from lcareport.pipeline import run
from tests.helpers import EF31, ef_rows, write_export

NAMES = ("Example service", "Diesel, burned in machine {GLO}| market for diesel | Cut-off, U",
         "Electricity, low voltage {IT}| market | Cut-off, U")


class AmountTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        path = os.path.join(cls.tmp.name, "a.xlsx")
        write_export(path, ef_rows(0.5), method=EF31, processes=NAMES)
        scen = os.path.join(cls.tmp.name, "s.csv")
        with open(scen, "w", encoding="utf-8") as f:
            f.write(f'scenario,contributor,change_pct\nLess diesel,"{NAMES[1]}",-40\n')
        groups = {NAMES[0]: "Site", NAMES[1]: "Energy", NAMES[2]: "Energy"}
        cls.facts = run(path, os.path.join(cls.tmp.name, "out"), scenarios=scen, groups=groups)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def both(self, text):
        return (unsupported_numbers(text, self.facts), [b[0] for b in unsupported_claims(text, self.facts)])

    def test_totals_and_amounts_are_facts(self):
        # totals x 0.5: climate change 50 kg, of which diesel 15 kg; toxicity 5.55e-9 CTUh
        row = next(r for r in self.facts["results"] if r["category"] == "Climate change")
        self.assertEqual((row["total"], row["total_value"], row["unit"]), ("50", 50.0, "kg CO2 eq"))
        self.assertEqual(self.facts["labels"][NAMES[0]], "Direct emissions")

    def test_correct_amounts_are_accepted(self):
        for text in ("Climate change is 50 kg CO2 eq.", "Climate change is 50.0 kg CO2-eq.",
                     "Climate change is 50 kg CO₂ equivalents, of which Diesel gives 15.0 kg.",
                     "Diesel gives 15 kg CO2 eq of climate change, which is 30% of it.",
                     "Human toxicity, cancer is 5.55E-09 CTUh.", "Human toxicity, cancer is 5.6 × 10⁻⁹ CTUh.",
                     "Human toxicity, cancer is 5.55 x 10^-9 CTUh.",
                     "Less diesel changes climate change to 44 kg CO2 eq, a change of -12%.",
                     "Energy gives 20 kg CO2 eq of climate change."):
            self.assertEqual(self.both(text), ([], []), text)

    def test_a_percentage_does_not_support_an_amount(self):
        # 40% is the share of energy in climate change; 40 kg is not a result
        self.assertEqual(self.both("Energy gives 40 kg CO2 eq of climate change."), (["40"], ["40"]))
        # 30 kg is a result, but of the direct emissions: only the claim check can see this
        self.assertEqual(self.both("Diesel gives 30 kg CO2 eq of climate change."), ([], ["30"]))
        # 15 kg is the amount of diesel; 15% is nothing
        self.assertEqual(self.both("Diesel gives 15% of climate change.")[1], ["15"])

    def test_the_unit_must_be_the_unit_of_the_fact(self):
        self.assertEqual(self.both("Climate change is 50 MJ.")[1], ["50"])

    def test_wrong_small_numbers_are_found(self):
        self.assertEqual(self.both("Human toxicity, cancer is 7.2E-09 CTUh.")[0], ["7.2E-09"])
        self.assertEqual(self.both("Human toxicity, cancer is 5.55E-08 CTUh.")[0], ["5.55E-08"])

    def test_short_names_are_understood(self):
        self.assertEqual(self.both("Direct emissions give 60% of climate change."), ([], []))

    def test_contributors_below_the_top_are_facts_too(self):
        facts = {"contributions": [{"category": "Land use", "contributor": "Glue, PVA", "unit": "Pt",
                                    "amount": "0.4", "amount_value": 0.4, "share_pct": 0.7,
                                    "share_abs_pct": 0.7}]}
        self.assertEqual(unsupported_claims("Glue gives 0.7% of land use, or 0.4 Pt.", facts), [])

    def test_numbers_are_written_for_people(self):
        for value, text in ((54.253989, "54.25"), (437.95448, "438"), (0.0050356, "0.005036"),
                            (6.963e-6, "6.963 × 10⁻⁶"), (3.4e-10, "3.4 × 10⁻¹⁰"), (0.0, "0"),
                            (1234567.0, "1.235 × 10⁶"), (12345.6, "12350"), (-2.5, "-2.5")):
            self.assertEqual(number_text(value), text)
        facts = {"results": [{"category": "X", "unit": "CTUh", "total": number_text(6.963e-6),
                              "total_value": 6.963e-6}]}
        self.assertEqual(unsupported_numbers("X is 6.963 × 10⁻⁶ CTUh.", facts, strict=True), [])


if __name__ == "__main__":
    unittest.main()
