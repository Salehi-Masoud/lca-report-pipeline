"""Process names as SimaPro writes them: with "|" inside, and the same process
used twice, so it appears as two columns with the same name."""
import os
import re
import tempfile
import unittest

from lcareport.facts import _positional, unsupported_claims, unsupported_numbers
from lcareport.pipeline import run
from tests.helpers import write_export

DIESEL = "Diesel, burned in building machine {GLO}| market for diesel | Cut-off, U"
OIL = "Lubricating oil {RER}| market for lubricating oil | Cut-off, U"
LORRY = ("Transport, freight, lorry 16-32 metric ton, EURO5 {RER}| market for transport, "
         "freight, lorry 16-32 metric ton, EURO5 | Cut-off, U")
CELL = re.compile(r"(?<!\\)\|")            # a cell border: a bar that is not escaped


def tables(report):
    """Lists of consecutive table lines."""
    out, current = [], []
    for line in report.splitlines() + [""]:
        if line.startswith("|"):
            current.append(line)
        elif current:
            out.append(current)
            current = []
    return out


class SimaProNameTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        p = lambda name: os.path.join(self.tmp.name, name)
        names = (DIESEL, OIL, OIL, LORRY)
        a = write_export(p("a.xlsx"), [("Climate change", "kg CO2 eq", 100.0, [60.0, 10.0, 5.0, 25.0]),
                                       ("Water use", "m3", 50.0, [5.0, 35.0, 5.0, 5.0]),
                                       ("Toxicity", "CTUe", 20.0, [16.0, 2.0, 1.0, 1.0])],
                         processes=names)
        w = write_export(p("w.xlsx"), [("Climate change", "Pt", 0.5, [0.3, 0.05, 0.025, 0.125]),
                                       ("Water use", "Pt", 0.3, [0.03, 0.21, 0.03, 0.03]),
                                       ("Toxicity", "Pt", 0.2, [0.16, 0.02, 0.01, 0.01])],
                         indicator="Weighting", processes=names)
        with open(p("s.csv"), "w", encoding="utf-8") as f:
            f.write(f'scenario,contributor,change_pct\nLess oil,"{OIL} (2)",-50\n')
        self.out = p("out")
        self.facts = run(a, self.out, weighting=w, scenarios=p("s.csv"))
        with open(os.path.join(self.out, "report.md"), encoding="utf-8") as f:
            self.report = f.read()

    def tearDown(self):
        self.tmp.cleanup()

    def test_bars_in_names_do_not_break_the_tables(self):
        found = tables(self.report)
        self.assertGreaterEqual(len(found), 4)
        for table in found:
            width = len(CELL.split(table[0]))
            for row in table:
                self.assertEqual(len(CELL.split(row)), width, row)

    def test_the_same_process_twice_is_kept_as_two_contributors(self):
        self.assertEqual(self.facts["contributors"], 4)
        changes = self.facts["scenarios"][0]["changes"]
        self.assertEqual(changes, [{"contributor": f"{OIL} (2)", "change_pct": -50.0}])
        water = [r for r in self.facts["scenarios"][0]["results"] if r["category"] == "Water use"]
        self.assertEqual(water[0]["change_pct"], -5.0)         # -50% of 5 out of 50

    def test_the_report_passes_both_checks(self):
        self.assertEqual(unsupported_numbers(self.report, self.facts, strict=True), [])
        self.assertEqual(unsupported_claims(self.report, self.facts), [])

    def test_escaped_bars_in_a_draft_are_read_as_bars(self):
        # "16-32" is part of the name; it is removed only if the whole name is recognised
        draft = LORRY.replace("|", "\\|") + " gives 25.0% of climate change."
        self.assertEqual(unsupported_numbers(draft, self.facts), [])
        self.assertEqual(unsupported_claims(draft, self.facts), [])


class SingleScoreTests(unittest.TestCase):
    def test_four_significant_digits_without_an_exponent(self):
        self.assertEqual(_positional(2.504187), "2.504")
        self.assertEqual(_positional(0.0000234), "0.0000234")
        self.assertEqual(_positional(1.0), "1")


if __name__ == "__main__":
    unittest.main()
