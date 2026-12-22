"""Sections whose purpose is not obvious say why they are in the report, with their source
(docs/design/2026-12-22-section-reasons.md).

The texts and sources are checked against the design; every line follows a heading, and the
report still passes the claim check.
"""
import io
import os
import re
import tempfile
import unittest
import zipfile

from lcareport import document, report, sections, significance
from lcareport.render_docx import write_docx
from lcareport.render_html import write_html
from lcareport.facts import unsupported_claims, unsupported_numbers
from lcareport.pipeline import run
from lcareport.wording import unsupported_wording
from tests.helpers import write_compare, write_export

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES = os.path.join(HERE, "examples")
WHY = ("Why this section: ", "Why this part: ")
ANNEXES = "Annex I and Annex II are the annexes of Commission Recommendation (EU) 2021/2279 (the PEF method)."

LINES = {
    "PEF hotspots":
        "Why this section: the PEF method asks to list, with their shares, the most relevant impact categories, "
        "life cycle stages, processes and elementary flows (Commission Recommendation (EU) 2021/2279, Annex I, "
        "section 6.3). The elementary flows need another export from SimaPro and are not in this report.",
    "Most relevant life cycle stages":
        "Why this section: the life cycle stages step of the hotspot analysis, from the stages that the author "
        "gave to the processes (Annex I, sections 6.3.2 and 6.3.5, and Table 27).",
    "Data quality of the most relevant processes":
        "Why this section: the PEF method rates the data quality of a study from its most relevant processes "
        "(Annex I, sections 4.6.5.1 and 4.6.5.8).",
    "Groups":
        "Why this section: the author's own groups of processes. Each group is the sum of its processes; no "
        "other method is used.",
    "Scenarios":
        "Why this section: a sensitivity check, showing how much the results change when one input changes "
        "(ISO 14044:2006, 4.5.3.3; Annex I, 6.2 (b)).",
    "Model variants":
        "Why this section: a sensitivity check of a modelling choice, such as an allocation or a dataset "
        "(ISO 14044:2006, 4.5.3.3; Annex I, 6.2 (b)).",
    "Comparison of impact assessment methods":
        "Why this section: a sensitivity check of the impact assessment, with a second method (Annex I, 6.2 (b)).",
    "How solid the main findings are":
        "Why this part: a sensitivity check of the main findings (ISO 14044:2006, 4.5.3.3; Annex I, 6.2 (b)).",
    "Completeness and consistency":
        "Why this part: the completeness and consistency checks (ISO 14044:2006, 4.5.3.2 and 4.5.3.4; Annex I, "
        "6.2 (a) and (c)).",
    "Conclusions and limits":
        "Why this part: conclusions, limits and recommendations (ISO 14044:2006, 4.5.4; Annex I, 6.4).",
    "The author's interpretation":
        "Why this part: questions that the results alone cannot answer. Each question names its source.",
}
SOLID_PRODUCTS = ("Why this part: whether the differences between the products are larger than the limits of "
                  "Humbert et al. 2009, section 2.4, and how much a result must change before the lowest product "
                  "changes (Annex I, 6.2 (b)).")


def after_headings(facts):
    """{heading: the block after it}, and the 'Why' lines with the block before each of them."""
    blocks = document.build(facts)
    after = {b.text: blocks[i + 1] for i, b in enumerate(blocks[:-1]) if isinstance(b, document.Heading)}
    whys = [(blocks[i - 1], b) for i, b in enumerate(blocks)
            if isinstance(b, document.Paragraph) and b.text.startswith(WHY)]
    return after, whys


class Checked(unittest.TestCase):
    def check(self, facts):
        """Every 'Why' line is a note right under a heading, and the report passes the claim check."""
        after, whys = after_headings(facts)
        for before, line in whys:
            self.assertIsInstance(before, document.Heading, line.text)
            self.assertEqual(line.style, "reason")
        text = report.write_markdown(facts)
        text = re.sub(r"### The author's interpretation.*?(?=\n## )", "", text, flags=re.S)
        self.assertEqual(unsupported_numbers(text, facts), [])
        self.assertEqual(unsupported_claims(text, facts), [])
        self.assertEqual(unsupported_wording(text, facts), [])
        return after, whys, report.write_markdown(facts)


class FullReportTests(Checked):
    """The chair of the examples with every input, as examples/make_example.py makes it."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        j = lambda n: os.path.join(EXAMPLES, n)  # noqa: E731
        cls.facts = run(j("chair.xlsx"), cls.tmp.name, pdf=False, compare=j("chair_ReCiPe2016.xlsx"),
                        groups=j("groups.csv"), scenarios=j("scenarios.csv"), stages=j("stages.csv"),
                        quality=j("data_quality.csv"), variants=[j("without_wood_credit.xlsx")],
                        answers=j("answers.csv"), report={"author": "lca-report-pipeline"})

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_each_section_gives_its_reason(self):
        after, whys, _ = self.check(self.facts)
        for heading, line in LINES.items():
            self.assertEqual(after[heading].text, line, heading)
        self.assertEqual(len(whys), len(LINES))

    def test_obvious_sections_have_no_reason(self):
        after, _, _ = self.check(self.facts)
        for heading in ("Summary", "Goal and scope", "Climate change by process",
                        "Contributions in all impact categories", "Interpretation", "Annex: tables",
                        "Full process names", "Method notes and limits", "Source of the results"):
            if heading in after:
                self.assertFalse(getattr(after[heading], "text", "").startswith(WHY), heading)

    def test_the_old_source_notes_are_shortened(self):
        text = report.write_markdown(self.facts)
        self.assertNotIn("Rules: ", text)
        self.assertIn("\nWeighting: EF 3.1 normalisation factors", text)
        self.assertIn("\nWhen the use stage gives more than 50%, the rule is run again without it, and the most "
                      "relevant stages are those of that run plus the use stage.", text)
        self.assertIn("\nDQR = (TeR + GeR + TiR + P) / 4.\n", text)
        self.assertNotIn("It shows how much the results depend on that choice", text)
        self.assertIn("\nThe first parts are written by fixed rules from the results. The 10% change used below "
                      "is the test change of this report, not a limit from a standard.\n", text)

    def test_method_notes_give_the_references(self):
        text = report.write_markdown(self.facts)
        self.assertIn(f"- {ANNEXES}", text)
        self.assertIn(f"- {significance.SHORT}: {significance.REFERENCE}.", text)

    def test_facts_hold_the_sources(self):
        self.assertEqual(self.facts["sections"], sections.SOURCES)

    def test_word_keeps_the_line_with_what_follows(self):
        out = io.BytesIO()
        write_docx(self.facts, out)
        xml = zipfile.ZipFile(out).read("word/document.xml").decode("utf-8")
        for paragraph in re.findall(r"<w:p>.*?</w:p>", xml):
            if "Why this part: a sensitivity check of the main findings" in paragraph:
                self.assertIn('<w:pStyle w:val="Note"/>', paragraph)
                self.assertIn("<w:keepNext/>", paragraph)
                break
        else:
            self.fail("line not found")

    def test_web_page_keeps_the_line_with_what_follows(self):
        html = write_html(self.facts)
        self.assertIn('<p class="note reason">Why this section: the life cycle stages step', html)
        rule = re.search(r"([^{}]*)\{break-after:avoid\}", html).group(1)
        self.assertIn(".reason", rule.split(","))


class ProductReportTests(Checked):
    def test_three_chairs(self):
        with tempfile.TemporaryDirectory() as out:
            facts = run(os.path.join(EXAMPLES, "chairs_compared.xlsx"), out, pdf=False)
        after, whys, text = self.check(facts)
        self.assertEqual(after["How solid the main findings are"].text, SOLID_PRODUCTS)
        self.assertEqual(after["Completeness and consistency"].text, LINES["Completeness and consistency"])
        self.assertEqual(after["Conclusions and limits"].text, LINES["Conclusions and limits"])
        self.assertEqual(len(whys), 3)
        self.assertIn(f"- {significance.SHORT}: {significance.REFERENCE}.", text)
        self.assertIn("\nThe first parts are written by fixed rules from the results.\n", text)

    def test_five_products(self):
        rows = [("Climate change", "kg CO2 eq", [5.0, 6.0, 7.0, 8.0, 9.0]),
                ("Acidification", "mol H+ eq", [1.0, 1.1, 1.2, 1.3, 1.4])]
        with tempfile.TemporaryDirectory() as out:
            path = write_compare(os.path.join(out, "five.xlsx"), rows, products=("A", "B", "C", "D", "E"))
            facts = run(path, os.path.join(out, "r"), pdf=False)
        after, _, _ = self.check(facts)
        self.assertNotIn("All impact categories", after)


class OtherReportTests(Checked):
    def test_recipe_alone_has_no_pef_lines(self):
        with tempfile.TemporaryDirectory() as out:
            facts = run(os.path.join(EXAMPLES, "chair_ReCiPe2016.xlsx"), out, pdf=False)
        after, whys, text = self.check(facts)
        self.assertNotIn("PEF hotspots", after)
        self.assertEqual(after["Completeness and consistency"].text, LINES["Completeness and consistency"])
        self.assertIn(f"- {ANNEXES}", text)
        self.assertNotIn(significance.REFERENCE, text)

    def test_export_without_climate_change(self):
        rows = [("Acidification", "mol H+ eq", 2.0, [1.0, 0.6, 0.4]),
                ("Land use", "Pt", 30.0, [10.0, 15.0, 5.0])]
        with tempfile.TemporaryDirectory() as out:
            path = write_export(os.path.join(out, "a.xlsx"), rows)
            facts = run(path, os.path.join(out, "r"), pdf=False)
        self.check(facts)


if __name__ == "__main__":
    unittest.main()
