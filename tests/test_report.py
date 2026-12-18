"""The report: its sentences, charts, HTML and Word file, for every kind of study."""
import csv
import io
import os
import re
import tempfile
import unittest
import xml.dom.minidom
import zipfile

import openpyxl

from lcareport import document as doc
from lcareport import render_pdf
from lcareport.charts import ink_on, minus_signs, svg, text_width, value_texts, wrap
from lcareport.facts import unsupported_claims, unsupported_numbers
from lcareport.pipeline import SameProductError, TotalsError, run
from lcareport.render_pdf import write_pdf
from lcareport.report import write_markdown
from lcareport.wording import unsupported_wording
from tests.helpers import EF31, EF_ROWS, ef_rows, write_compare, write_export

NAMES = ("Example service", "Diesel, burned in machine {GLO}| market for diesel | Cut-off, U",
         "Electricity, low voltage {IT}| market | Cut-off, U")


class ReportCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name

    def export(self, name="a.xlsx", rows=None, **options):
        options.setdefault("processes", NAMES)
        return write_export(os.path.join(self.dir, name), rows or ef_rows(), **options)

    def read(self, name, out="out"):
        with open(os.path.join(self.dir, out, name), encoding="utf-8") as f:
            return f.read()

    def go(self, export, **options):
        """Run, and check that every file can be opened and every sentence is supported."""
        facts = run(export, os.path.join(self.dir, "out"), **options)
        text = self.read("report.md")
        self.assertEqual(unsupported_numbers(text, facts), [])
        self.assertEqual(unsupported_claims(text, facts), [])
        self.assertEqual(unsupported_wording(text, facts), [])
        page = self.read("report.html")
        for chart in re.findall(r"<svg.*?</svg>", page, re.S):
            xml.dom.minidom.parseString(chart)
        with zipfile.ZipFile(os.path.join(self.dir, "out", "report.docx")) as z:
            self.assertIsNone(z.testzip())
            for name in z.namelist():
                if name.endswith((".xml", ".rels")):
                    xml.dom.minidom.parseString(z.read(name))
            types = z.read("[Content_Types].xml").decode()
            for name in z.namelist():
                if name.startswith("word/charts/chart"):
                    self.assertIn(f'PartName="/{name}"', types)
            self.assertEqual(len([n for n in z.namelist() if n.startswith("word/charts/chart")]),
                             page.count("<svg"))
        with open(os.path.join(self.dir, "out", "report.pdf"), "rb") as f:
            self.assertTrue(f.read().startswith(b"%PDF"))
        return facts, text, page


class ContributionReportTests(ReportCase):
    def test_one_export_gives_the_whole_report(self):
        facts, text, page = self.go(self.export(method=EF31))
        for part in ("## Summary", "## Climate change by process",
                     "## Contributions in all impact categories", "## PEF hotspots", "## Annex: tables", "## Method notes and limits"):
            self.assertIn(part, text)
        for part in ("## Groups", "## Scenarios", "## Comparison"):
            self.assertNotIn(part, text)
        # climate change: 60 + 30 + 10 = 100 kg
        self.assertIn("Direct emissions are the main contributor to climate change, with 60 kg CO2 eq "
                      "(60.0%), followed by Diesel (30.0%) and Electricity (10.0%).", text)
        self.assertNotIn("http", page.replace("http-equiv", ""))      # nothing is loaded from outside

    def test_credits_are_shown_apart(self):
        rows = [("Climate change", "kg CO2 eq", 80.0, [60, 40, -20])]
        facts, text, page = self.go(self.export(rows=rows))
        self.assertIn("Credits reduce climate change: the largest is Electricity, with -20 kg CO2 eq "
                      "(-25.0%).", text)
        self.assertIn('fill="#ec4647"', page)
        self.assertIn("−20", page)

    def test_a_small_or_negative_total_uses_absolute_shares(self):
        rows = [("Climate change", "kg CO2 eq", -5.0, [10, -12, -3]), ("Water use", "m3", 3.0, [1, 1, 1])]
        groups = dict(zip(NAMES, ("Site", "Energy", "Energy")))
        facts, text, _ = self.go(self.export(rows=rows), groups=groups)
        self.assertIn("with 10 kg CO2 eq (40.0% of the sum of absolute values)", text)
        self.assertIn("By group, climate change comes from Energy (-15 kg CO2 eq) and Site (10 kg CO2 eq).",
                      text)
        # a process that adds impact has a positive share, also when the total is negative
        shares = {(r["category"], r["contributor"]): r["share_pct"] for r in facts["contributions"]}
        self.assertEqual(shares[("Climate change", NAMES[0])], 200.0)

    def test_a_category_without_results_does_not_stop_the_report(self):
        rows = [("Climate change", "kg CO2 eq", 0, [0, 0, 0]), ("Water use", "m3", 6.0, [1, 2, 3])]
        _, text, _ = self.go(self.export(rows=rows), scenarios={"Half": {NAMES[2]: -50}})
        self.assertIn("## Water use by process", text)
        self.assertNotIn("| Climate change | Direct emissions", text)

    def test_only_zero_results_are_refused(self):
        with self.assertRaisesRegex(ValueError, "are zero"):
            run(self.export(rows=[("Climate change", "kg", 0, [0, 0, 0])]), self.dir)

    def test_groups_and_scenarios(self):
        groups = {NAMES[0]: "Site", NAMES[1]: "Energy <& co>", NAMES[2]: "Energy <& co>"}
        facts, text, page = self.go(self.export(), groups=groups,
                                    scenarios={"Less diesel": {NAMES[1]: -40}, "More power": {NAMES[2]: 10}})
        self.assertIn("Scenario Less diesel: climate change falls by 12.0%, from 100 to 88 kg CO2 eq", text)
        self.assertIn("| Less diesel | Diesel | -40.0% |", text)
        self.assertIn("| More power | Electricity | +10.0% |", text)
        self.assertIn("Energy &lt;&amp; co&gt;", page)
        self.assertNotIn("<& co>", page)

    def test_title_author_and_scope_are_in_every_format(self):
        details = {"title": "Chair <1>", "author": "A. Author", "scope": "Goal: test 3 chairs.\n\nFunctional "
                   "unit: 1 chair."}
        facts, text, page = self.go(self.export(), report=details)
        self.assertTrue(text.startswith("# Chair <1>"))
        self.assertIn("- Goal: test 3 chairs.", text)
        self.assertIn("<dt>Functional unit</dt><dd>1 chair.</dd>", page)
        self.assertIn("<h1>Chair &lt;1&gt;</h1>", page)
        self.assertIn("has no system boundary or data sources", doc.missing_scope(facts))

    def test_goal_and_scope_from_separate_fields(self):
        scope = {"Goal": "", "Functional unit": " 1 ton ", "System boundary": "Gate-to-gate",
                 "Data sources": "Plant data of 2025\n\nA database", "Other": None}
        facts, text, _ = self.go(self.export(), report={"scope": {k: v or "" for k, v in scope.items()}})
        self.assertEqual(facts["report"]["scope"],
                         [["Functional unit", "1 ton"], ["System boundary", "Gate-to-gate"],
                          ["Data sources", "Plant data of 2025"], ["", "A database"]])
        self.assertIn("has no goal.", doc.missing_scope(facts))
        self.assertIn("- Data sources: Plant data of 2025\n  A database", text)

    def test_without_goal_and_scope_the_author_gets_a_hint_and_the_report_has_none(self):
        facts, text, _ = self.go(self.export())
        self.assertNotIn("Goal and scope", text)
        self.assertIn("no goal, functional unit, system boundary or data sources", doc.missing_scope(facts))
        facts, text, _ = self.go(self.export(), report={"scope": "A free text about the study."})
        self.assertIn("A free text about the study.", text)
        self.assertIsNone(doc.missing_scope(facts))

    def test_a_large_process_of_climate_change_has_its_own_colour(self):
        # eight larger processes in the other categories must not hide the 25% of "Site"
        names = ["Site"] + [f"Material {i}" for i in range(9)]
        rows = [("Climate change", "kg CO2 eq", 100.0, [25.0] + [75.0 / 9] * 9)]
        rows += [(f"Category {k}", "kg", 99.0, [0.0] + [11.0] * 9) for k in range(8)]
        facts, _, _ = self.go(self.export(rows=rows, processes=names))
        chart = next(b for b in doc.build(facts) if isinstance(b, doc.Chart) and b.kind == "stacked")
        self.assertIn("Site", [s.name for s in chart.series])
        self.assertEqual(chart.series[-1].name, doc.OTHER)
        for i in range(len(chart.rows)):
            self.assertAlmostEqual(sum(s.values[i] for s in chart.series), 100.0, places=6)

    def test_a_share_is_not_rounded_twice(self):
        # 38.53% and 61.47%: the labels are 39 and 61, not 39 and 62
        rows = [("Climate change", "kg CO2 eq", 100.0, [38.53, 61.47]), ("Water use", "m3", 2.0, [1, 1])]
        _, _, page = self.go(self.export(rows=rows, processes=("A", "B")), groups={"A": "One", "B": "Two"})
        for chart in re.findall(r"<svg.*?</svg>", page, re.S)[1:3]:
            labels = re.findall(r"<text[^>]*>(\d+)</text>", chart)
            self.assertEqual(sorted(labels[:2]), ["39", "61"])

    def test_wrong_totals_stop_the_run(self):
        rows = [("Climate change", "kg CO2 eq", 100.0, [60, 20, 0]), ("Water use", "m3", 3.0, [1, 1, 1])]
        path = self.export(rows=rows)
        with self.assertRaisesRegex(TotalsError, "do not add up.*contributions add up to 80"):
            run(path, os.path.join(self.dir, "out"))
        self.assertFalse(os.path.exists(os.path.join(self.dir, "out")))
        _, text, _ = self.go(path, force=True)
        self.assertIn("Warning: Climate change: contributions add up to 80", text)

    def test_several_files_are_added_and_become_groups(self):
        a = self.export("a.xlsx", method=EF31, product="1 p Making the chair")
        b = self.export("b.xlsx", ef_rows(0.25), method=EF31, product="1 p Using the chair",
                        processes=("Using the chair", "Soap {RER}| market", "Water {RER}| market"))
        facts, text, _ = self.go([a, b])
        self.assertEqual(facts["results"][1]["total"], "125")
        self.assertIn("By group, climate change comes from Making the chair (80.0%) and Using the chair "
                      "(20.0%).", text)
        self.assertEqual([f["name"] for f in facts["provenance"]["files"]], ["a.xlsx", "b.xlsx"])

    def test_groups_from_files_have_short_names(self):
        a = self.export("a.xlsx", product="1 ton Waste treatment, BREF 2018, at plant, IT -V2")
        b = self.export("b.xlsx", product="1 ton Workers of the plant, 1 t waste treated, IT -V2")
        facts, text, page = self.go([a, b])
        self.assertEqual({r["group"] for r in facts["group_results"]}, {"Waste treatment", "Workers of the plant"})
        self.assertIn("- Analysed: Waste treatment, BREF 2018, at plant, IT -V2 + Workers of the plant, 1 t waste "
                      "treated, IT -V2", text)
        self.assertIn('<th class="n" scope="col">Workers of the plant</th>', page)      # one column per group

    def test_the_same_product_twice_is_not_added(self):
        twice = NAMES[:2] + (NAMES[1],)                    # a process that is listed twice
        old = self.export("plant_v1.xlsx", processes=twice, method=EF31)
        new = self.export("plant_v2.xlsx", ef_rows(0.5), processes=twice, method=EF31)
        with self.assertRaisesRegex(SameProductError, "plant_v1.xlsx and plant_v2.xlsx.*count it twice"):
            run([old, new], os.path.join(self.dir, "out"))
        facts, text, _ = self.go([old, new], force=True)
        total = next(r["total_value"] for r in facts["results"] if r["category"] == "Climate change")
        self.assertEqual(total, 150.0)
        self.assertIn("same product", facts["warnings"][0])
        self.assertIn("plant_v2", text)

    def test_a_weighting_export_in_the_list_is_used_for_the_hotspots(self):
        rows = [("Climate change", "kg CO2 eq", 100.0, [60, 30, 10]), ("Water use", "m3", 3.0, [1, 1, 1]),
                ("Land use", "Pt", 3.0, [1, 1, 1])]
        weighted = [(c, "mPt", t, v) for c, _, t, v in rows]
        a, w = self.export("a.xlsx", rows), self.export("w.xlsx", weighted, indicator="Weighting")
        facts, _, _ = self.go([a, w])
        self.assertEqual((facts["pef"]["single_score"], facts["pef"]["unit"]), ("106", "mPt"))

    def test_the_other_method_needs_no_mapping_file(self):
        a = self.export("a.xlsx", method=EF31)
        b = self.export("b.xlsx", [("Global warming", "kg CO2 eq", 100.0, [20, 70, 10]),
                                   ("Land use", "m2a crop eq", 3.0, [1, 1, 1])], method="ReCiPe 2016")
        facts, text, _ = self.go(a, compare=b)
        self.assertEqual(facts["comparison_contributor"], NAMES[0])           # 60% against 20%
        self.assertIn("The share of Direct emissions depends on the method: it is 60.0% of climate change "
                      "in this method, but 20.0% of global warming in the other one.", text)


class ProductReportTests(ReportCase):
    def test_a_comparison_export(self):
        rows = [(c, u, [sum(v), sum(v) * (0.7 if i % 2 else 1.3)]) for i, (c, u, v) in enumerate(EF_ROWS)]
        path = write_compare(os.path.join(self.dir, "c.xlsx"), rows, method=EF31)
        facts, text, _ = self.go(path)
        self.assertEqual(facts["kind"], "products")
        self.assertIn("Product B has the lowest result for climate change, 70 kg CO2 eq; Product A has the "
                      "highest, 100 kg CO2 eq.", text)
        self.assertIn("trade-off", text)
        with open(os.path.join(self.dir, "out", "products.csv"), encoding="utf-8") as f:
            self.assertEqual(next(csv.reader(f)), ["category", "unit", "Product A", "Product B"])

    def test_alternatives_from_one_export_each(self):
        a = self.export("a.xlsx", product="1 p Wooden chair")
        b = self.export("b.xlsx", ef_rows(0.5), product="1 p Steel chair")
        _, text, _ = self.go([a, b], products=True)
        self.assertIn("Steel chair has the lowest result in all 16 impact categories.", text)
        self.assertNotIn("trade-off", text)

    def test_two_versions_of_one_product_are_named_by_their_files(self):
        facts, _, _ = self.go([self.export("2026-11-18_plant_v1.xlsx"),
                               self.export("2026-11-24_plant_v2.xlsx", ef_rows(0.5))], products=True)
        self.assertEqual(facts["products"], ["2026-11-18_plant_v1", "2026-11-24_plant_v2"])

    def test_equal_results_are_not_called_a_trade_off(self):
        path = write_compare(os.path.join(self.dir, "c.xlsx"),
                             [("Climate change", "kg CO2 eq", [-3, 4]), ("Water use", "m3", [1, 1])])
        _, text, _ = self.go(path)
        self.assertIn("Product A has the lowest result, alone or shared with another product, in all 2", text)
        self.assertNotIn("trade-off", text)

    def test_one_file_is_not_a_comparison(self):
        with self.assertRaisesRegex(ValueError, "at least two"):
            run(self.export(), self.dir, products=True)


class ChartTests(unittest.TestCase):
    def chart(self, kind, values, **options):
        series = [doc.Series(f"S{i}", v, c) for i, (v, c) in enumerate(zip(values, doc.SERIES))]
        rows = [f"Row {i}" for i in range(len(values[0]))]
        return svg(doc.Chart(kind, "T", rows, series, options.pop("unit", "kg"), **options))

    def labels(self, text):
        return re.findall(r"<text[^>]*>([^<]*)</text>", text)

    def test_every_bar_has_its_value(self):
        labels = self.labels(self.chart("bars", [[12.5, -3.0, 0.0, 6.963e-6]]))
        for value in ("12.50", "−3.00", "0.00", "6.963 × 10⁻⁶"):        # the same decimals in one chart
            self.assertIn(value, labels)
        self.assertEqual(value_texts([345.94, 2.0], "MJ"), ["345.9", "2.0"])
        self.assertEqual(value_texts([2e-7, 1.5e-8], "CTUh"), ["2 × 10⁻⁷", "1.5 × 10⁻⁸"])
        labels = self.labels(self.chart("grouped", [[10.0, 20.0], [100.0, 0.0]], unit="%"))
        for value in ("10.0%", "20.0%", "100.0%", "0.0%"):
            self.assertIn(value, labels)

    def test_segments_from_five_percent_have_a_label(self):
        labels = self.labels(self.chart("stacked", [[50.5, 90.0], [44.5, 5.0], [5.0, 4.9], [0.0, 0.1]], unit="%"))
        self.assertEqual(labels.count("5"), 2)
        self.assertIn("51", labels)                            # 50.5 is rounded up, as in Word
        self.assertNotIn("0", labels)

    def test_bars_stay_inside_the_picture(self):
        for kind, values in (("bars", [[1e6, -1e6]]), ("grouped", [[-5.0, 3.0], [2.0, -9.0]]),
                             ("stacked", [[60.0, -30.0], [40.0, 70.0]])):
            text = self.chart(kind, values, side=["a", "b"], side_title="Total")
            for x in re.findall(r'd="M([\d.]+) [\d.]+H([\d.]+)', text):
                self.assertTrue(all(205 <= float(v) <= 720 for v in x), (kind, x))

    def test_long_names_are_wrapped(self):
        lines = wrap("A very long process name that needs much more room than there is in the chart", 200)
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[1].endswith("…"))
        self.assertTrue(all(text_width(x) <= 200 for x in lines))
        self.assertEqual(wrap("Short", 200), ["Short"])

    def test_small_helpers(self):
        self.assertEqual((ink_on("#257de0"), ink_on("#f2a600")), ("#ffffff", "#0b0b0b"))
        self.assertEqual(minus_signs("is -9.4%, lorry 16-32 t, IT -V2, PM2.5-10"),
                         "is −9.4%, lorry 16-32 t, IT -V2, PM2.5-10")


class WordTests(ReportCase):
    def test_the_charts_carry_their_numbers(self):
        self.go(self.export(method=EF31))
        with zipfile.ZipFile(os.path.join(self.dir, "out", "report.docx")) as z:
            book = openpyxl.load_workbook(io.BytesIO(z.read("word/embeddings/chart1.xlsx")))
            self.assertEqual([c.value for c in book["Data"][2]], ["Direct emissions (60.0%)", 60])
            body = z.read("word/document.xml").decode()
            self.assertIn("<w:tblHeader/>", body)
            self.assertIn("Figure 2. ", body)

    def test_a_name_cannot_become_a_formula(self):
        from lcareport.render_docx import _safe
        self.assertEqual(_safe("=1+1"), "'=1+1")
        self.assertEqual(_safe("Diesel"), "Diesel")


class PdfTests(ReportCase):
    def pdf(self, facts):
        out = io.BytesIO()
        write_pdf(facts, out)
        return out.getvalue()

    def test_the_file_has_a_title_its_own_fonts_and_is_reproducible(self):
        facts, _, _ = self.go(self.export(method=EF31), report={"title": "My chair", "created": "2026-01-02"})
        data = self.pdf(facts)
        self.assertIn(b"/Title (My chair)", data)
        self.assertIn(b"NotoSans", data)
        self.assertGreaterEqual(int(re.search(rb"/Count (\d+) /Kids", data)[1]), 3)
        self.assertEqual(data, self.pdf(facts))

    def test_tables_and_charts_have_the_width_of_the_text(self):
        facts, _, _ = self.go(self.export(method=EF31), groups=dict(zip(NAMES, "ABC")))
        for b in doc.build(facts):
            if isinstance(b, doc.Table):
                self.assertAlmostEqual(sum(render_pdf._table(b)._colWidths), render_pdf.WIDTH, delta=1)
            elif isinstance(b, doc.Chart):
                self.assertAlmostEqual(render_pdf.Drawing(b).wrap(1000, 1000)[0], render_pdf.WIDTH, delta=1)

    def test_names_from_the_export_are_never_read_as_markup(self):
        names = ("Example service", '<b>Bold & "co" <img src="file:///x.png"/>', "<para>")
        self.go(self.export(processes=names), report={"title": "<i>", "scope": {"Goal": "a < b & c"}})

    def test_characters_without_a_glyph_are_named(self):
        facts, _, _ = self.go(self.export(processes=("Żółć Ωμέγα Дизель", "柴油", "P3")))
        self.assertEqual(set(render_pdf.unknown_characters(facts)), set("柴油"))

    def test_very_long_texts_do_not_stop_the_report(self):
        long = "Very long name " * 60
        self.go(self.export(processes=(long + "1", "x" * 400, "P3")),
                report={"title": long, "scope": {"Goal": long * 12, "Data sources": "y" * 900}},
                scenarios={long: {"P3": -10}}, groups={"P3": long, long.strip() + " 1": "Other"})


class MarkdownTests(unittest.TestCase):
    def test_the_report_of_a_run_is_reproducible(self):
        with tempfile.TemporaryDirectory() as d:
            path = write_export(os.path.join(d, "a.xlsx"), ef_rows())
            facts = run(path, os.path.join(d, "out"), report={"created": "2026-01-02"})
            self.assertEqual(write_markdown(facts), write_markdown(facts))
            self.assertIn("Date: 2026-01-02", write_markdown(facts))


if __name__ == "__main__":
    unittest.main()
