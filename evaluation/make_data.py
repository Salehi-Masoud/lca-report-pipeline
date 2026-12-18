"""Create the invented exports that the sentences of the evaluation are about (one model,
two methods, plus weighted results), and run the tool on them.

All numbers are invented. The layout copies the "Analyze" exports of LCA
software (settings lines, then a category x process table).

    python evaluation/make_data.py
"""
import csv
import os
import shutil
import sys
import tempfile

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, "evaluation", "data")
sys.path.insert(0, ROOT)

from lcareport.pipeline import run  # noqa: E402

PROCESSES = ["Diesel, burned in machinery", "Electricity, medium voltage",
             "Hazardous waste, incineration", "Refrigerant, fugitive emission",
             "Commuting, passenger car", "Protective equipment", "Metal recovery, credit"]

METHOD_A = [  # category, unit, contributions per process (invented)
    ("Climate change", "kg CO2 eq", [18.0, 4.0, 6.0, 9.0, 5.0, 2.5, -3.0]),
    ("Climate change - Fossil", "kg CO2 eq", [17.6, 3.8, 5.9, 9.0, 4.9, 0.4, -2.9]),
    ("Climate change - Biogenic", "kg CO2 eq", [0.3, 0.1, 0.1, 0.0, 0.05, 2.08, -0.08]),
    ("Climate change - Land use and LU change", "kg CO2 eq", [0.1, 0.1, 0.0, 0.0, 0.05, 0.02, -0.02]),
    ("Acidification", "mol H+ eq", [0.15, 0.03, 0.02, 0.0, 0.04, 0.002, -0.01]),
    ("Ecotoxicity, freshwater", "CTUe", [60.0, 10.0, 300.0, 0.0, 40.0, 6.0, -20.0]),
    ("Human toxicity, cancer", "CTUh", [1.5e-8, 0.5e-8, 6.0e-8, 0.0, 1.0e-8, 0.2e-8, -0.4e-8]),
    ("Particulate matter", "disease inc.", [2.0e-6, 0.4e-6, 0.3e-6, 0.0, 0.8e-6, 0.05e-6, -0.1e-6]),
    ("Land use", "Pt", [20.0, 15.0, 6.0, 0.0, 35.0, 8.0, 0.0]),
    ("Water use", "m3 depriv.", [0.4, 0.8, 0.3, 0.0, 0.2, 0.3, -0.05]),
    ("Resource use, fossils", "MJ", [250.0, 45.0, 40.0, 0.0, 70.0, 3.0, -15.0]),
]
METHOD_B = [
    ("Global warming", "kg CO2 eq", [17.8, 4.1, 5.9, 9.2, 5.1, 2.5, -3.0]),
    ("Freshwater ecotoxicity", "kg 1,4-DCB", [0.40, 0.12, 0.35, 0.0, 0.60, 0.10, -0.05]),
    ("Human carcinogenic toxicity", "kg 1,4-DCB", [0.25, 0.10, 0.30, 0.0, 0.35, 0.06, -0.02]),
]
WEIGHTED_TOTAL = {  # invented weighted results (Pt) per main category
    "Climate change": 0.031, "Resource use, fossils": 0.022, "Particulate matter": 0.016,
    "Water use": 0.009, "Ecotoxicity, freshwater": 0.008, "Human toxicity, cancer": 0.007,
    "Acidification": 0.006, "Land use": 0.004,
}


def write_export(path, method, rows, indicator="Characterization"):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Example LCA software export", None, "Date:", "2026-11-27"])
    ws.append([])
    ws.append(["Calculation: ", "Analyze"])
    ws.append(["Results: ", "Impact assessment"])
    ws.append(["Product: ", "1 t of waste treated (invented example)"])
    ws.append(["Method: ", method])
    ws.append(["Indicator: ", indicator])
    ws.append([])
    ws.append(["Impact category", "Unit", "Total", *PROCESSES])
    for category, unit, values in rows:
        ws.append([category, unit, sum(values), *values])
    wb.save(path)


def weighted_rows():
    """The same contributions scaled so that each category sums to its weighted result."""
    out = []
    for category, _, values in METHOD_A:
        if category in WEIGHTED_TOTAL:
            factor = WEIGHTED_TOTAL[category] / sum(values)
            out.append((category, "Pt", [v * factor for v in values]))
    return out


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


write_export(os.path.join(HERE, "example_method_A.xlsx"), "Example method A", METHOD_A)
write_export(os.path.join(HERE, "example_method_B.xlsx"), "Example method B", METHOD_B)
write_export(os.path.join(HERE, "example_method_A_weighting.xlsx"), "Example method A",
             weighted_rows(), indicator="Weighting")
write_csv(os.path.join(HERE, "mapping_A_to_B.csv"), ["category_a", "category_b"],
          [["Climate change", "Global warming"],
           ["Ecotoxicity, freshwater", "Freshwater ecotoxicity"],
           ["Human toxicity, cancer", "Human carcinogenic toxicity"]])
write_csv(os.path.join(HERE, "groups.csv"), ["contributor", "group"],
          [[p, "workforce" if p.startswith(("Commuting", "Protective")) else "process"]
           for p in PROCESSES])
write_csv(os.path.join(HERE, "scenarios.csv"), ["scenario", "contributor", "change_pct"],
          [["Less diesel", "Diesel, burned in machinery", -30],
           ["Electric machinery", "Diesel, burned in machinery", -60],
           ["Electric machinery", "Electricity, medium voltage", 40]])
write_csv(os.path.join(HERE, "stages.csv"), ["contributor", "stage"],
          [["Diesel, burned in machinery", "Operation"],
           ["Electricity, medium voltage", "Operation"],
           ["Hazardous waste, incineration", "Residues"],
           ["Refrigerant, fugitive emission", "Operation"],
           ["Commuting, passenger car", "Workforce"],
           ["Protective equipment", "Workforce"],
           ["Metal recovery, credit", "Recovered metals"]])
write_csv(os.path.join(HERE, "data_quality.csv"), ["contributor", "TeR", "GeR", "TiR", "P"],
          [["Diesel, burned in machinery", 2, 2, 1, 2],     # invented scores, 1 = excellent
           ["Electricity, medium voltage", 3, 1, 2, 2],
           ["Hazardous waste, incineration", 3, 3, 2, 3],
           ["Refrigerant, fugitive emission", 4, 3, 3, 4],
           ["Commuting, passenger car", 3, 2, 2, 3],
           ["Protective equipment", 4, 4, 3, 4],
           ["Metal recovery, credit", 3, 2, 3, 3]])


def data(name):
    return os.path.join(HERE, name)


with tempfile.TemporaryDirectory() as folder:
    run(data("example_method_A.xlsx"), folder,
        weighting=data("example_method_A_weighting.xlsx"), stages=data("stages.csv"),
        quality=data("data_quality.csv"), scenarios=data("scenarios.csv"), groups=data("groups.csv"),
        compare=data("example_method_B.xlsx"), mapping=data("mapping_A_to_B.csv"),
        contributor="Hazardous waste, incineration", report={"created": "2026-12-18"})
    shutil.copy(os.path.join(folder, "facts.json"), data("facts.json"))
print("Wrote the exports, the CSV files and facts.json to evaluation/data/")
