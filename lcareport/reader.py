"""Read a contribution table exported from LCA software (Excel).

Expected layout, as in SimaPro "Analyze" exports: a few setting lines
("Method: ...", "Indicator: ...", "Product: ..."), then a header row that
starts with "Impact category" or "Damage category", then one row per
category with its unit, its total and the contribution of each process.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import openpyxl
import pandas as pd

HEADERS = ("Impact category", "Damage category")


@dataclass
class Export:
    meta: dict
    unit: pd.Series
    total: pd.Series
    contrib: pd.DataFrame          # categories x contributors
    warnings: list = field(default_factory=list)
    sub_of: dict = field(default_factory=dict)   # sub-indicator -> its main category

    def main(self) -> "Export":
        """The same export without sub-indicators (for example "Climate change - Fossil"
        when "Climate change" is also in the table)."""
        keep = [c for c in self.contrib.index if c not in self.sub_of]
        return Export(self.meta, self.unit[keep], self.total[keep], self.contrib.loc[keep],
                      list(self.warnings), {})


def find_sub_indicators(categories: list) -> dict:
    """Rows named "<category> - <part>" whose main category is also in the table."""
    names = set(categories)
    out = {}
    for c in categories:
        if " - " in c:
            parent = c.split(" - ")[0].strip()
            if parent in names and parent != c:
                out[c] = parent
    return out


def _unique(names: list) -> list:
    seen, out = {}, []
    for n in names:
        seen[n] = seen.get(n, 0) + 1
        out.append(n if seen[n] == 1 else f"{n} ({seen[n]})")
    return out


def _number(value, category, column: str, path: str) -> float:
    if value is None or (isinstance(value, str) and value.strip() == ""):
        return 0.0
    if not isinstance(value, bool):
        try:
            return float(value)
        except (TypeError, ValueError):
            pass
    raise ValueError(f"{path}: not a number for '{category}', column '{column}': {value!r}")


def read_export(path: str, tolerance: float = 0.01, sheet: str | None = None) -> Export:
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        ws = wb[sheet] if sheet else wb.worksheets[0]
        rows = [list(r) for r in ws.iter_rows(values_only=True)]
    finally:
        wb.close()   # read-only workbooks keep the file open (locked on Windows) until closed
    header = next((i for i, r in enumerate(rows)
                   if r and isinstance(r[0], str) and r[0].strip() in HEADERS), None)
    if header is None:
        raise ValueError(f"No 'Impact category' or 'Damage category' table found in {path}")

    meta = {}
    for r in rows[:header]:
        if r and isinstance(r[0], str) and r[0].strip().endswith(":") and len(r) > 1 \
                and r[1] is not None:
            meta[r[0].strip().rstrip(":").strip()] = str(r[1]).strip()

    head = rows[header]
    while head and head[-1] is None:
        head = head[:-1]
    processes = _unique([str(c).strip() for c in head[3:]])
    width = 3 + len(processes)

    records = []
    for r in rows[header + 1:]:
        if not r or r[0] is None or str(r[0]).strip() == "":
            break
        if str(r[0]).strip().lower() == "total":
            continue
        records.append(list(r[:width]) + [None] * (width - len(r)))
    if not records:
        raise ValueError(f"The category table in {path} has no rows")

    categories = [str(r[0]).strip() for r in records]
    repeated = sorted({c for c in categories if categories.count(c) > 1})
    if repeated:
        raise ValueError(f"{path}: these categories appear more than once: {repeated}")

    unit = pd.Series([str(r[1]).strip() for r in records], index=categories, name="unit")
    total = pd.Series([_number(r[2], c, "Total", path) for c, r in zip(categories, records)],
                      index=categories, name="total")
    contrib = pd.DataFrame([[_number(v, c, p, path) for v, p in zip(r[3:], processes)]
                            for c, r in zip(categories, records)],
                           index=categories, columns=processes)

    warnings = []
    sums = contrib.sum(axis=1)
    for c in categories:
        s = float(sums[c])
        if total[c] != 0 and abs(s - total[c]) > tolerance * abs(total[c]):
            warnings.append(f"{c}: contributions add up to {s:.4g}, but the total is "
                            f"{total[c]:.4g} (difference {100 * (s - total[c]) / total[c]:.1f}%)")
    return Export(meta, unit, total, contrib, warnings, find_sub_indicators(categories))
