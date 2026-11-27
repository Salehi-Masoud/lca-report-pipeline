"""Build small LCA-software-style Excel exports for the tests (invented numbers)."""
import openpyxl


def write_export(path, rows, method="Method X", indicator="Characterization",
                 header="Impact category", processes=("P1", "P2", "P3")):
    """rows: list of (category, unit, total, [contribution per process])."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["SimaPro 10.2.0.2", None, "Date:", "2026-11-24"])
    ws.append(["Project", "Example project"])
    ws.append([])
    ws.append(["Calculation: ", "Analyze"])
    ws.append(["Results: ", "Impact assessment"])
    ws.append(["Product: ", "1 ton Example service"])
    ws.append(["Method: ", method])
    ws.append(["Indicator: ", indicator])
    ws.append([])
    ws.append([header, "Unit", "Total", *processes])
    for category, unit, total, contributions in rows:
        ws.append([category, unit, total, *contributions])
    wb.save(path)
    return path
