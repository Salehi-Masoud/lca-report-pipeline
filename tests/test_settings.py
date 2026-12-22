"""Saved settings: what the user filled in, used again for a new export."""
import json
import os
import tempfile
import unittest

from lcareport import webapi
from lcareport.__main__ import main
from lcareport.pipeline import run
from lcareport.settings import match, read_settings
from tests.helpers import EF31, ef_rows, write_compare, write_export

DIESEL = "Diesel, burned in machine {GLO}| market for diesel | Cut-off, U"
POWER = "Electricity, low voltage {IT}| market | Cut-off, U"
GAS = "Heat, natural gas {RER}| market | Cut-off, U"
OLD = ["Plant, version 2", DIESEL, POWER]
SCORES = {"TeR": 1, "GeR": 2, "TiR": 3, "P": 2}
SAVED = {"lcareport_settings": 1, "title": "Plant", "author": "A. Person", "scope": {"Goal": "Find the hotspots"},
         "groups": {OLD[0]: "Site", DIESEL: "Energy", POWER: "Energy"},
         "stages": {OLD[0]: "Manufacturing", DIESEL: "Manufacturing", POWER: "Use"},
         "quality": {OLD[0]: SCORES, DIESEL: SCORES},
         "scenarios": {"Less diesel": {DIESEL: -30}, "Less of both": {DIESEL: -30, POWER: -10}},
         "processes": OLD, "analysed": [OLD[0]]}


class ReadTests(unittest.TestCase):
    def test_a_saved_file_is_read(self):
        self.assertEqual(read_settings(json.dumps(SAVED)), {**SAVED, "answers": {}})

    def test_missing_parts_are_empty(self):
        found = read_settings('{"lcareport_settings": 1, "title": "Plant"}')
        self.assertEqual((found["title"], found["author"], found["groups"], found["processes"]), ("Plant", "", {}, []))

    def test_another_file_is_refused(self):
        for text in ("not JSON", "[1, 2]", '{"title": "Plant"}', '"lcareport_settings"'):
            with self.assertRaisesRegex(ValueError, "not a settings file"):
                read_settings(text)

    def test_a_damaged_file_is_refused(self):
        for part in ({"groups": [1]}, {"quality": {"P1": 3}}, {"scenarios": {"A": {"P1": "x"}}},
                     {"scenarios": {"A": {"P1": True}}}, {"title": 5}, {"processes": "P1"}, {"stages": {"P1": None}}):
            with self.assertRaisesRegex(ValueError, "damaged"):
                read_settings(json.dumps({**SAVED, **part}))

    def test_a_file_of_a_newer_version_is_explained(self):
        with self.assertRaisesRegex(ValueError, "newer version"):
            read_settings('{"lcareport_settings": 2}')


class MatchTests(unittest.TestCase):
    def test_the_same_processes_keep_everything(self):
        found, changes = match(SAVED, OLD, "1 ton Plant, version 2")
        self.assertEqual((found, changes), (SAVED, []))

    def test_a_renamed_model_keeps_the_settings_of_its_own_column(self):
        # SimaPro names the column of the analysed process after the model
        found, changes = match(SAVED, ["Plant, version 3", DIESEL, POWER], "1 ton Plant, version 3")
        self.assertEqual(found["groups"]["Plant, version 3"], "Site")
        self.assertEqual(found["stages"]["Plant, version 3"], "Manufacturing")
        self.assertEqual(found["quality"]["Plant, version 3"], SCORES)
        self.assertNotIn(OLD[0], found["groups"])
        self.assertEqual((found["processes"], found["analysed"]), (["Plant, version 3", DIESEL, POWER], ["Plant, version 3"]))
        self.assertEqual(changes, [])

    def test_new_and_missing_processes_are_named(self):
        found, changes = match(SAVED, [OLD[0], DIESEL, GAS], "1 ton Plant, version 2")
        self.assertEqual(found["groups"], {OLD[0]: "Site", DIESEL: "Energy"})
        self.assertEqual(len(changes), 3)
        self.assertIn("No longer in the results: Electricity", changes[0])
        self.assertIn("New in the results: Heat", changes[1])

    def test_a_scenario_with_a_missing_process_is_left_out_as_a_whole(self):
        # "Less of both" without the electricity would be another scenario with the same name
        found, changes = match(SAVED, [OLD[0], DIESEL], "1 ton Plant, version 2")
        self.assertEqual(found["scenarios"], {"Less diesel": {DIESEL: -30}})
        self.assertIn("Less of both", changes[-1])
        self.assertNotIn("Less diesel", changes[-1])

    def test_processes_without_settings_give_no_message(self):
        empty = {**SAVED, "groups": {}, "stages": {}, "quality": {}, "scenarios": {}}
        self.assertEqual(match(empty, [OLD[0], GAS], "1 ton Plant, version 2")[1], [])
        only_diesel = {**empty, "scenarios": {"Less diesel": {DIESEL: -30}}}
        self.assertEqual(match(only_diesel, [OLD[0], DIESEL, GAS], "1 ton Plant, version 2")[1], [])

    def test_a_long_list_is_cut(self):
        names = OLD + [f"Part number {i}" for i in range(20)]
        _, changes = match(SAVED, names, "1 ton Plant, version 2")
        self.assertIn("and 15 more", changes[0])


class RunTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir, self.out = tmp.name, os.path.join(tmp.name, "out")
        self.settings = os.path.join(self.dir, "plant settings.json")
        with open(self.settings, "w", encoding="utf-8") as f:
            json.dump(SAVED, f)

    def export(self, name="a.xlsx", version=3, processes=None):
        return write_export(os.path.join(self.dir, name), ef_rows(), method=EF31, product=f"1 ton Plant, version {version}",
                            processes=processes or (f"Plant, version {version}", DIESEL, POWER))

    def test_the_report_has_everything_of_the_settings(self):
        facts = run(self.export(), self.out, settings=self.settings)
        self.assertEqual((facts["report"]["title"], facts["report"]["scope"]), ("Plant", [["Goal", "Find the hotspots"]]))
        self.assertEqual({r["group"] for r in facts["group_results"]}, {"Site", "Energy"})
        self.assertEqual([s["scenario"] for s in facts["scenarios"]], ["Less diesel", "Less of both"])
        self.assertIn("stages", facts["pef"])
        self.assertIn("data_quality", facts["pef"])
        self.assertIn("plant settings.json", [f["name"] for f in facts["provenance"]["files"]])

    def test_an_option_of_the_command_has_priority(self):
        facts = run(self.export(), self.out, settings=self.settings, report={"title": "Other"},
                    groups={"Plant, version 3": "Only"})
        self.assertEqual((facts["report"]["title"], facts["report"]["author"]), ("Other", "A. Person"))
        self.assertEqual({r["group"] for r in facts["group_results"]}, {"Only", "other"})

    def test_a_method_without_pef_uses_the_rest(self):
        path = write_export(os.path.join(self.dir, "r.xlsx"), [("Global warming", "kg CO2 eq", 100.0, [60, 30, 10])],
                            method="ReCiPe 2016", product="1 ton Plant, version 2", processes=OLD)
        facts = run(path, self.out, settings=self.settings)
        self.assertEqual({r["group"] for r in facts["group_results"]}, {"Site", "Energy"})
        self.assertNotIn("pef", facts)
        self.assertIn("life cycle stages and data quality", facts["provenance"]["settings_changes"][0])

    def test_stages_are_left_out_when_a_new_process_has_none(self):
        facts = run(self.export(processes=("Plant, version 3", DIESEL, GAS)), self.out, settings=self.settings)
        self.assertNotIn("stages", facts["pef"])
        self.assertIn(f"Without a stage: {GAS}", facts["provenance"]["settings_changes"][-1])

    def test_a_product_comparison_uses_the_texts(self):
        path = write_compare(os.path.join(self.dir, "c.xlsx"), [("Climate change", "kg", [1, 2])])
        facts = run(path, self.out, settings=self.settings)
        self.assertEqual(facts["report"]["title"], "Plant")
        self.assertIn("comparison", facts["provenance"]["settings_changes"][0])

    def test_the_command(self):
        self.assertEqual(main(["run", self.export(), "--out", self.out, "--settings", self.settings]), 0)
        with open(os.path.join(self.out, "facts.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["report"]["title"], "Plant")
        self.assertEqual(main(["run", self.export(), "--out", self.out, "--settings", self.export("b.xlsx")]), 2)

    def test_the_web_page_matches_and_reports(self):
        found = json.loads(webapi.settings(json.dumps(SAVED)))
        self.assertEqual((found["ok"], found["settings"]), (True, {**SAVED, "answers": {}}))
        self.assertIn("not a settings file", json.loads(webapi.settings("{}"))["error"])
        options = {"results": [self.export(processes=("Plant, version 3", DIESEL, GAS))], "settings": SAVED}
        found = json.loads(webapi.processes(json.dumps(options)))
        self.assertEqual(found["settings"]["groups"], {"Plant, version 3": "Site", DIESEL: "Energy"})
        self.assertEqual(len(found["changes"]), 3)
        self.assertEqual([p["name"] for p in found["processes"] if p["analysed"]], ["Plant, version 3"])


if __name__ == "__main__":
    unittest.main()
