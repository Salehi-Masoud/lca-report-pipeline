"""The functions behind the web page, called as the page calls them."""
import io
import json
import os
import tempfile
import unittest
import zipfile

from lcareport import webapi
from tests.helpers import EF31, ef_rows, write_compare, write_export

NAMES = ("Example service", "Diesel, burned in machine {GLO}| market for diesel | Cut-off, U",
         "Electricity, low voltage {IT}| market | Cut-off, U")


class WebApiTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        self.out = os.path.join(tmp.name, "out")

    def export(self, name, rows=None, **options):
        options.setdefault("processes", NAMES)
        options.setdefault("method", EF31)
        return write_export(os.path.join(self.dir, name), rows or ef_rows(), **options)

    def call(self, function, *args):
        return json.loads(function(*(a if isinstance(a, str) else json.dumps(a) for a in args)))

    def test_roles_are_proposed(self):
        other = [("Global warming", "kg CO2 eq", 100.0, [60, 30, 10])]
        files = [self.export("w.xlsx", [(c, "mPt", t, v) for c, _, t, v in ef_rows()], indicator="Weighting"),
                 self.export("a.xlsx"), self.export("r.xlsx", other, method="ReCiPe 2016")]
        bad = os.path.join(self.dir, "notes.xlsx")
        with open(bad, "w") as f:
            f.write("not an Excel file")
        found = self.call(webapi.describe, files + [bad])
        self.assertTrue(found["ok"])
        self.assertEqual([f.get("role") for f in found["files"]], ["weighting", "results", "method", None])
        self.assertIn("not a readable Excel file", found["files"][3]["error"])
        self.assertEqual((found["files"][1]["product"], found["files"][1]["amount"]), ("Example service", "1 ton"))
        self.assertEqual(found["mode"], "add")

    def test_two_versions_of_one_product_are_a_comparison(self):
        found = self.call(webapi.describe, [self.export("a.xlsx"), self.export("b.xlsx", ef_rows(0.5))])
        self.assertEqual(found["mode"], "products")

    def test_a_weighting_export_alone_is_the_result(self):
        path = self.export("w.xlsx", [(c, "mPt", t, v) for c, _, t, v in ef_rows()], indicator="Weighting")
        self.assertEqual(self.call(webapi.describe, [path])["files"][0]["role"], "results")

    def test_a_comparison_export_is_recognised(self):
        path = write_compare(os.path.join(self.dir, "c.xlsx"), [("Climate change", "kg", [1, 2])])
        self.assertEqual(self.call(webapi.describe, [path])["files"][0]["kind"], "products")

    def test_processes_are_listed_by_size(self):
        found = self.call(webapi.processes, {"results": [self.export("a.xlsx")]})
        self.assertEqual([(p["label"], p["share"]) for p in found["processes"]],
                         [("Direct emissions", 60.0), ("Diesel", 30.0), ("Electricity", 10.0)])

    def test_the_most_relevant_processes_are_listed_for_the_scores(self):
        found = self.call(webapi.processes, {"results": [self.export("a.xlsx")]})
        made = self.call(webapi.create, {"results": [self.export("a.xlsx")], "quality": {
            NAMES[0]: {"TeR": 1, "GeR": 1, "TiR": 1, "P": 1}}}, self.out)
        self.assertTrue(made["ok"], made)
        with open(os.path.join(self.out, "facts.json"), encoding="utf-8") as f:
            rated = json.load(f)["pef"]["data_quality"]["processes"]
        # the page asks for scores of the same processes, in the same order, as the report uses
        self.assertEqual([(p["name"], p["weight"]) for p in found["relevant"]],
                         [(r["contributor"], r["weight_pct"]) for r in rated])
        self.assertEqual(found["no_pef"], "")
        self.assertEqual(found["stages"], ["Raw materials", "Manufacturing", "Distribution", "Use", "End of life"])

    def test_stages_and_scores_are_in_the_report(self):
        one = {"TeR": 1, "GeR": 2, "TiR": 1, "P": 2}
        options = {"results": [self.export("a.xlsx")], "quality": {n: one for n in NAMES},
                   "stages": {NAMES[0]: "Manufacturing", NAMES[1]: "My own stage", NAMES[2]: "Use"}}
        made = self.call(webapi.create, options, self.out)
        self.assertTrue(made["ok"], made)
        for text in ("Most relevant life cycle stages", "My own stage", "DQR of the study: 1.5 (excellent)"):
            self.assertIn(text, made["html"])

    def test_without_pef_the_reason_is_given(self):
        rows = [("Global warming", "kg CO2 eq", 100.0, [60, 30, 10])]
        found = self.call(webapi.processes, {"results": [self.export("r.xlsx", rows, method="ReCiPe 2016")]})
        self.assertEqual((found["ok"], found["relevant"]), (True, []))
        self.assertIn("need the method EF 3.1", found["no_pef"])

    def test_a_weighting_export_gives_the_processes_to_rate(self):
        rows = [("Global warming", "kg CO2 eq", 100.0, [60, 30, 10]), ("Water", "m3", 10.0, [1, 8, 1])]
        files = {"results": [self.export("r.xlsx", rows, method="ReCiPe 2016")], "weighting": self.export(
            "w.xlsx", [(c, "Pt", t, v) for c, _, t, v in rows], method="ReCiPe 2016", indicator="Weighting")}
        found = self.call(webapi.processes, files)
        self.assertEqual((found["no_pef"], [p["name"] for p in found["relevant"]]), ("", [NAMES[0], NAMES[1]]))
        bad = {**files, "weighting": self.export("n.xlsx", [(c, "Pt", -t, v) for c, _, t, v in rows],
                                                 method="ReCiPe 2016", indicator="Weighting")}
        self.assertIn("not positive", self.call(webapi.processes, bad)["no_pef"])

    def test_create_download_and_check(self):
        options = {"results": [self.export("a.xlsx")], "mode": "add", "title": "My report",
                   "groups": {NAMES[0]: "Site", NAMES[1]: "Energy", NAMES[2]: "Energy"},
                   "scenarios": {"Less diesel": {NAMES[1]: -40}}}
        made = self.call(webapi.create, options, self.out)
        self.assertTrue(made["ok"], made)
        self.assertIn("<h1>My report</h1>", made["html"])
        self.assertIn("no goal, functional unit", made["notes"][-1])
        self.assertFalse(os.path.exists(os.path.join(self.out, "report.pdf")))
        self.assertEqual(self.call(webapi.pdf, self.out), {"ok": True, "unknown": ""})
        self.assertTrue(os.path.getsize(os.path.join(self.out, "report.pdf")) > 10000)
        with zipfile.ZipFile(io.BytesIO(webapi.tables_zip(self.out))) as z:
            self.assertIn("facts.json", z.namelist())
            self.assertNotIn("report.html", z.namelist())
        text = ("Diesel gives 30% of climate change. Diesel gives 60% of climate change. "
                "Climate change is 123 kg CO2 eq. Diesel is the main contributor to climate change.")
        found = self.call(webapi.check, text, self.out)["found"]
        self.assertEqual([len(f["reasons"]) for f in found], [1, 1, 1])
        self.assertIn("not for what this sentence names", found[0]["reasons"][0])
        self.assertIn("123 is not in the results", found[1]["reasons"][0])
        self.assertIn("main contributor", found[2]["reasons"][0])

    def test_the_same_product_twice_is_explained(self):
        files = [self.export("a.xlsx"), self.export("b.xlsx", ef_rows(0.5))]
        made = self.call(webapi.create, {"results": files, "mode": "add"}, self.out)
        self.assertEqual((made["ok"], made["can_force"]), (False, True))
        self.assertIn("alternatives", made["error"])
        self.assertTrue(self.call(webapi.create, {"results": files, "mode": "add", "force": True}, self.out)["ok"])
        self.assertTrue(self.call(webapi.create, {"results": files, "mode": "products"}, self.out)["ok"])

    def test_questions_answers_and_variants(self):
        options = {"results": [self.export("a.xlsx")], "author": "A. Author"}
        made = self.call(webapi.create, options, self.out)
        self.assertEqual([q["number"] for q in made["questions"]], [1, 2, 3, 4, 5])
        first = made["questions"][0]
        self.assertEqual((first["question"], first["answer"]),
                         ("Why are Direct emissions the main contributor to climate change? [Annex I, 6.4 (a)]", ""))
        options.update(answers={"1": {"question": "Why is Heat the main contributor to climate change?",
                                      "answer": "The machines run on diesel, 747.3 l per hour."}},
                       variants=[self.export("other diesel.xlsx", ef_rows(0.5))])
        made = self.call(webapi.create, options, self.out)
        self.assertTrue(made["ok"], made.get("error"))
        self.assertEqual(made["questions"][0]["answer"], "The machines run on diesel, 747.3 l per hour.")
        self.assertIn('The question "Why is Heat the main contributor to climate change?" is now "Why are Direct '
                      'emissions the main contributor to climate change? [Annex I, 6.4 (a)]". Check your answer.',
                      made["notes"])
        self.assertIn("Answer 1 has numbers that are not in the results: 747.3. This is fine for numbers from other "
                      "studies; check the rest.", made["notes"])
        self.assertIn("Written by A. Author.", made["html"])
        self.assertIn("In variant other diesel", made["html"])

    def test_errors_are_messages(self):
        rows = [("Climate change", "kg CO2 eq", 100.0, [60, 20, 0])]
        made = self.call(webapi.create, {"results": [self.export("a.xlsx", rows)]}, self.out)
        self.assertEqual((made["ok"], made["can_force"]), (False, True))
        self.assertNotIn("--force", made["error"])
        made = self.call(webapi.create, {"results": [self.export("a.xlsx", rows)], "force": True}, self.out)
        self.assertTrue(made["ok"])
        self.assertIn("contributions add up to 80", made["warnings"][0])


if __name__ == "__main__":
    unittest.main()
