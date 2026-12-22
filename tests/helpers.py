"""Build small LCA-software-style Excel exports for the tests (invented numbers)."""
import openpyxl


EF31 = "Environmental Footprint 3.1 (adapted) V1.03 / EF 3.1 normalization and weighting set"
EF_ROWS = [  # the 16 EF 3.1 categories with invented results for P1, P2, P3
    ("Acidification", "mol H+ eq", [0.10, 0.02, 0.0]),
    ("Climate change", "kg CO2 eq", [60.0, 30.0, 10.0]),
    ("Climate change - Fossil", "kg CO2 eq", [58.0, 29.0, 10.0]),
    ("Climate change - Biogenic", "kg CO2 eq", [2.0, 1.0, 0.0]),
    ("Ecotoxicity, freshwater", "CTUe", [20.0, 160.0, 5.0]),
    ("Particulate matter", "disease inc.", [5e-6, 1e-6, 2e-7]),
    ("Eutrophication, marine", "kg N eq", [0.05, 0.01, 0.0]),
    ("Eutrophication, freshwater", "kg P eq", [0.001, 0.003, 0.0]),
    ("Eutrophication, terrestrial", "mol N eq", [0.5, 0.1, 0.0]),
    ("Human toxicity, cancer", "CTUh", [2e-9, 9e-9, 1e-10]),
    ("Human toxicity, non-cancer", "CTUh", [3e-7, 2e-7, 1e-8]),
    ("Ionising radiation", "kBq U-235 eq", [0.2, 0.4, 0.0]),
    ("Land use", "Pt", [20.0, 15.0, 1.0]),
    ("Ozone depletion", "kg CFC11 eq", [4e-7, 1e-7, 0.0]),
    ("Photochemical ozone formation", "kg NMVOC eq", [0.2, 0.03, 0.0]),
    ("Resource use, fossils", "MJ", [350.0, 90.0, 0.0]),
    ("Resource use, minerals and metals", "kg Sb eq", [1e-5, 4e-5, 0.0]),
    ("Water use", "m3 depriv.", [4.0, 1.0, -4.5]),
]


def ef_rows(scale=1.0):
    return [(c, u, scale * sum(v), [scale * x for x in v]) for c, u, v in EF_ROWS]


def write_compare(path, rows, products=("Product A", "Product B"), method="Method X",
                  indicator="Characterization"):
    """A "Compare" export: products side by side, without a Total column."""
    wb = openpyxl.Workbook()
    ws = wb.active
    for r in (["SimaPro 10.2.0.2", None, "Date:", "2026-11-24"], ["Project", "Example project"], [],
              ["Calculation: ", "Compare"], ["Results: ", "Impact assessment"],
              ["Product 1: ", "1 p " + products[0]], ["Method: ", method],
              ["Indicator: ", indicator], [],
              ["Impact category", "Unit", *products]):
        ws.append(r)
    for category, unit, values in rows:
        ws.append([category, unit, *values])
    wb.save(path)
    return path


def write_export(path, rows, method="Method X", indicator="Characterization",
                 header="Impact category", processes=("P1", "P2", "P3"),
                 product="1 ton Example service", settings=()):
    """rows: list of (category, unit, total, [contribution per process])."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["SimaPro 10.2.0.2", None, "Date:", "2026-11-24"])
    ws.append(["Project", "Example project"])
    ws.append([])
    ws.append(["Calculation: ", "Analyze"])
    ws.append(["Results: ", "Impact assessment"])
    ws.append(["Product: ", product])
    ws.append(["Method: ", method])
    ws.append(["Indicator: ", indicator])
    for r in settings:
        ws.append(list(r))
    ws.append([])
    ws.append([header, "Unit", "Total", *processes])
    for category, unit, total, contributions in rows:
        ws.append([category, unit, total, *contributions])
    wb.save(path)
    return path
