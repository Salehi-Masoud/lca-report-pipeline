"""Create the example exports: an invented wooden chair, with the method EF 3.1.

All numbers are invented and only show what the tool does. The layout is the one of the
exports of SimaPro. The process names look like names of a database, but no database
values are used.

    python examples/make_example.py
"""
import csv
import os
import sys

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from lcareport.pipeline import run  # noqa: E402

EF31 = "Environmental Footprint 3.1 (adapted) V1.03 / EF 3.1 normalization and weighting set"
RECIPE = "ReCiPe 2016 Midpoint (H) V1.11 / World (2010) H"
CHAIR = "Wooden chair, at plant"
CUT = " | Cut-off, U"
WOOD = "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech" + CUT
STEEL = "Steel, low-alloyed {GLO}| market for steel, low-alloyed" + CUT
VARNISH = "Acrylic varnish, without water {RER}| market for acrylic varnish" + CUT
POWER = "Electricity, medium voltage {IT}| market for electricity, medium voltage" + CUT
HEAT = "Heat, natural gas {Europe without Switzerland}| market for heat" + CUT
LORRY = "Transport, freight, lorry 16-32 metric ton {RER}| market for transport" + CUT
BOX = "Corrugated board box {RER}| market for corrugated board box" + CUT
CREDIT = "Wood residues, credit for wood chips {RER}| market for wood chips" + CUT
PLANT = [CHAIR, WOOD, STEEL, VARNISH, POWER, HEAT, LORRY, BOX, CREDIT]

ROWS = [  # category, unit, contribution of each process of PLANT (invented)
    ("Acidification", "mol H+ eq", [0, 3.5e-3, 3.1e-3, 4.2e-3, 4.8e-3, 0.9e-3, 1.4e-3, 2.7e-3, -2.1e-3]),
    ("Climate change", "kg CO2 eq", None),
    ("Climate change - Biogenic", "kg CO2 eq",
     [0, 0.03, 0.001, 0.004, 0.02, 0.0005, 0.0002, 0.05, -0.02]),
    ("Climate change - Fossil", "kg CO2 eq", [0.05, 0.42, 0.66, 0.88, 1.15, 0.78, 0.41, 0.62, -0.38]),
    ("Climate change - Land use and LU change", "kg CO2 eq",
     [0, 0.05, 0.001, 0.002, 0.005, 0.0002, 0.0002, 0.01, -0.015]),
    ("Ecotoxicity, freshwater", "CTUe", [0, 6.2, 9.8, 11.5, 3.1, 0.7, 2.6, 5.4, -2.2]),
    ("Particulate matter", "disease inc.",
     [1.5e-8, 9.0e-8, 4.4e-8, 3.1e-8, 2.0e-8, 0.5e-8, 3.0e-8, 3.6e-8, -3.2e-8]),
    ("Eutrophication, marine", "kg N eq", [0, 1.1e-3, 0.6e-3, 0.7e-3, 0.8e-3, 0.2e-3, 0.4e-3, 1.2e-3, -0.5e-3]),
    ("Eutrophication, freshwater", "kg P eq",
     [0, 0.9e-4, 3.1e-4, 2.2e-4, 2.1e-4, 0.1e-4, 0.3e-4, 2.1e-4, -0.4e-4]),
    ("Eutrophication, terrestrial", "mol N eq",
     [0, 12.5e-3, 6.2e-3, 6.6e-3, 8.5e-3, 1.9e-3, 4.5e-3, 7.5e-3, -6.2e-3]),
    ("Human toxicity, cancer", "CTUh",
     [0, 4.1e-10, 2.6e-9, 6.0e-10, 3.2e-10, 1.5e-10, 1.9e-10, 3.3e-10, -1.4e-10]),
    ("Human toxicity, non-cancer", "CTUh",
     [0, 9.0e-9, 1.1e-8, 8.5e-9, 8.9e-9, 1.6e-9, 4.3e-9, 8.0e-9, -3.5e-9]),
    ("Ionising radiation", "kBq U-235 eq", [0, 0.03, 0.02, 0.04, 0.12, 0.003, 0.006, 0.05, -0.01]),
    ("Land use", "Pt", [0, 310, 3.5, 8.0, 6.0, 0.4, 4.2, 45, -95]),
    ("Ozone depletion", "kg CFC11 eq",
     [0, 1.1e-8, 0.8e-8, 3.4e-8, 2.1e-8, 2.3e-8, 0.9e-8, 1.0e-8, -0.5e-8]),
    ("Photochemical ozone formation", "kg NMVOC eq",
     [1.2e-2, 5.2e-3, 2.5e-3, 3.6e-3, 2.7e-3, 1.1e-3, 2.1e-3, 2.2e-3, -2.6e-3]),
    ("Resource use, fossils", "MJ", [0, 6.1, 7.2, 18.5, 16.4, 11.9, 6.0, 9.2, -4.8]),
    ("Resource use, minerals and metals", "kg Sb eq",
     [0, 1.9e-6, 9.5e-6, 6.1e-6, 8.8e-6, 0.5e-6, 1.3e-6, 2.7e-6, -0.9e-6]),
    ("Water use", "m3 depriv.", [0, 0.11, 0.09, 0.42, 0.21, 0.02, 0.03, 0.25, -0.05]),
]
PARTS = [r[2] for r in ROWS if r[0].startswith("Climate change - ")]
ROWS = [(c, u, v or [sum(p) for p in zip(*PARTS)]) for c, u, v in ROWS]

# The delivery to the customer: the same categories, as invented multiples of the processes above.
DELIVERY = "Delivery to the customer"
VAN = "Transport, freight, light commercial vehicle {Europe without Switzerland}| market for transport" + CUT
WASTE = "Waste paperboard {Europe without Switzerland}| market group for waste paperboard" + CUT
DELIVERY_ROWS = [(c, u, [0, 1.9 * v[6], 0.12 * v[7]]) for c, u, v in ROWS]

# The same chair with ReCiPe 2016: (unit, the EF category it is derived from, factor, {process: change}).
RECIPE_ROWS = {
    "Global warming": ("kg CO2 eq", "Climate change", 1.01, {}),
    "Stratospheric ozone depletion": ("kg CFC11 eq", "Ozone depletion", 9.0, {BOX: 2.0}),
    "Ionizing radiation": ("kBq Co-60 eq", "Ionising radiation", 1.1, {}),
    "Ozone formation, Human health": ("kg NOx eq", "Photochemical ozone formation", 0.6, {CHAIR: 0.2}),
    "Fine particulate matter formation": ("kg PM2.5 eq", "Particulate matter", 3.1e4, {POWER: 1.8, WOOD: 0.7}),
    "Ozone formation, Terrestrial ecosystems": ("kg NOx eq", "Photochemical ozone formation", 0.62, {CHAIR: 0.3}),
    "Terrestrial acidification": ("kg SO2 eq", "Acidification", 0.8, {}),
    "Freshwater eutrophication": ("kg P eq", "Eutrophication, freshwater", 1.3, {POWER: 1.3}),
    "Marine eutrophication": ("kg N eq", "Eutrophication, marine", 0.05, {BOX: 3.0, HEAT: 0.2}),
    "Terrestrial ecotoxicity": ("kg 1,4-DCB", "Ecotoxicity, freshwater", 0.7, {LORRY: 6.0}),
    "Freshwater ecotoxicity": ("kg 1,4-DCB", "Ecotoxicity, freshwater", 0.004, {STEEL: 2.4, VARNISH: 0.3}),
    "Marine ecotoxicity": ("kg 1,4-DCB", "Ecotoxicity, freshwater", 0.006, {STEEL: 2.2, VARNISH: 0.3}),
    "Human carcinogenic toxicity": ("kg 1,4-DCB", "Human toxicity, cancer", 6e7, {STEEL: 1.6}),
    "Human non-carcinogenic toxicity": ("kg 1,4-DCB", "Human toxicity, non-cancer", 9e7, {}),
    "Land use": ("m2a crop eq", "Land use", 0.012, {}),
    "Mineral resource scarcity": ("kg Cu eq", "Resource use, minerals and metals", 900, {STEEL: 2.5, POWER: 0.2}),
    "Fossil resource scarcity": ("kg oil eq", "Resource use, fossils", 0.024, {}),
    "Water consumption": ("m3", "Water use", 0.024, {}),
}


def recipe_rows():
    source = {c: v for c, _, v in ROWS}
    return [(c, u, [x * factor * change.get(p, 1) for p, x in zip(PLANT, source[ef])])
            for c, (u, ef, factor, change) in RECIPE_ROWS.items()]


def write(name, header, table):
    wb = openpyxl.Workbook()
    ws = wb.active
    for row in (["SimaPro layout, invented example", None, "Date:", "2026-12-18"],
                ["Project", "Example project"], [], *([k + ": ", v] for k, v in header), [], *table):
        ws.append(row)
    path = os.path.join(HERE, name)
    wb.save(path)
    return path


def analyze(name, product, processes, rows, method=EF31):
    return write(name, [("Calculation", "Analyze"), ("Results", "Impact assessment"), ("Product", "1 p " + product),
                        ("Method", method), ("Indicator", "Characterization")],
                 [["Impact category", "Unit", "Total", *processes],
                  *([c, u, sum(v), *v] for c, u, v in rows)])


def compare(name, products):
    return write(name, [("Calculation", "Compare"), ("Results", "Impact assessment"),
                        *((f"Product {i}", "1 p " + p) for i, p in enumerate(products, start=1)),
                        ("Method", EF31), ("Indicator", "Characterization")],
                 [["Impact category", "Unit", *products],
                  *([c, u, *(sum(x * f for x, f in zip(v, factors)) for factors in products.values())]
                    for c, u, v in ROWS)])


def table(name, head, rows):
    path = os.path.join(HERE, name)
    with open(path, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([head, *rows])
    return path


def answers(name):
    """Invented answers of the author to questions 1, 3, 4 and 5 of the interpretation."""
    return table(name, ["question", "answer"], [
        [1, "The kilns that dry the wood and the machines that cut it run on electricity from the Italian grid, "
            "which still depends on natural gas."],
        [3, "The model leaves out the buildings and machines of the plant, and the use of the chair, which needs "
            "no energy. The end of life is modelled only as a credit for the wood residues."],
        [4, "The varnish has the weakest data, and its share is large in several impact categories. Data from "
            "the supplier would make the results more reliable."],
        [5, "The plant should buy electricity from renewable sources or produce it on site, and test a "
            "water-based varnish with its supplier. Both changes are feasible for a small plant."]])


if __name__ == "__main__":
    chair = analyze("chair.xlsx", CHAIR, PLANT, ROWS)
    # a model variant: the same chair without the credit for the wood residues
    no_credit = analyze("without_wood_credit.xlsx", CHAIR, PLANT[:-1], [(c, u, v[:-1]) for c, u, v in ROWS])
    other_method = analyze("chair_ReCiPe2016.xlsx", CHAIR, PLANT, recipe_rows(), RECIPE)
    analyze("chair_delivery.xlsx", DELIVERY, [DELIVERY, VAN, WASTE], DELIVERY_ROWS)
    compare("chairs_compared.xlsx", {  # invented: the factor of each process of the wooden chair
        "Wooden chair": [1] * 9,
        "Steel chair": [0.2, 0.1, 6.5, 0.8, 1.4, 0.6, 1.1, 1.0, 0.1],
        "Plywood chair": [1.1, 0.7, 1.0, 1.3, 1.5, 1.6, 0.9, 1.0, 0.5]})
    groups = table("groups.csv", ["contributor", "group"],
                   [[CHAIR, "Energy and finishing"], [WOOD, "Materials"], [STEEL, "Materials"],
                    [VARNISH, "Energy and finishing"], [POWER, "Energy and finishing"],
                    [HEAT, "Energy and finishing"], [LORRY, "Transport"], [BOX, "Packaging"], [CREDIT, "Materials"]])
    scenarios = table("scenarios.csv", ["scenario", "contributor", "change_pct"],
                      [["Own solar power", POWER, -70], ["Less varnish", VARNISH, -30],
                       ["Both changes", POWER, -70], ["Both changes", VARNISH, -30]])
    stages = table("stages.csv", ["contributor", "stage"],
                   [[CHAIR, "Manufacturing"], [WOOD, "Raw materials"], [STEEL, "Raw materials"],
                    [VARNISH, "Raw materials"], [POWER, "Manufacturing"], [HEAT, "Manufacturing"],
                    [LORRY, "Distribution"], [BOX, "Raw materials"], [CREDIT, "End of life"]])
    quality = table("data_quality.csv", ["contributor", "TeR", "GeR", "TiR", "P"],       # invented scores
                    [[CHAIR, 2, 1, 2, 3], [WOOD, 2, 2, 3, 2], [STEEL, 3, 3, 3, 2], [VARNISH, 4, 2, 4, 3],
                     [POWER, 1, 1, 2, 1], [HEAT, 2, 2, 2, 2], [LORRY, 2, 2, 3, 3], [BOX, 3, 2, 3, 3],
                     [CREDIT, 3, 2, 3, 3]])
    with open(os.path.join(HERE, "goal_and_scope.txt"), encoding="utf-8") as f:
        scope = f.read()
    run(chair, os.path.join(HERE, "output"), compare=other_method, groups=groups, scenarios=scenarios,
        stages=stages, quality=quality, variants=[no_credit], answers=answers("answers.csv"),
        report={"title": "A wooden chair (invented example)", "author": "lca-report-pipeline",
                "scope": scope, "created": "2026-12-18"})
    print("Wrote the example exports, the CSV files and the report to examples/")
