"""Read a contribution table exported from LCA software (Excel).

Expected layout, as in SimaPro "Analyze" exports: a few setting lines
("Method: ...", "Indicator: ...", "Product: ..."), then a header row that
starts with "Impact category" or "Damage category", then one row per
category with its unit, its total and the contribution of each process.

A "Compare" export has the products side by side and no total. It looks
almost the same, so it is recognised here and never read as contributions
(see products.py).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import openpyxl
import pandas as pd

from .names import unique

HEADERS = ("Impact category", "Damage category")


class ProductComparison(ValueError):
    """The file compares products, so it has no contributions."""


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


def _number(value, category, column: str, path: str) -> float:
    if value is None or (isinstance(value, str) and value.strip() == ""):
        return 0.0
    if not isinstance(value, bool):
        try:
            return float(value)
        except (TypeError, ValueError):
            pass
    raise ValueError(f"{path}: not a number for '{category}', column '{column}': {value!r}")


def read_rows(path: str, sheet: str | None = None) -> tuple[dict, list, list]:
    """(settings, header row, category rows) of an export."""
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
    if rows[0] and isinstance(rows[0][0], str) and not rows[0][0].strip().endswith(":"):
        meta["Software"] = rows[0][0].strip()
    for r in rows[:header]:
        if r and isinstance(r[0], str) and r[0].strip() == "Project" and len(r) > 1 and r[1]:
            meta["Project"] = str(r[1]).strip()
        for label, value in zip(r, r[1:]):
            if isinstance(label, str) and label.strip().endswith(":") and value is not None:
                meta.setdefault(label.strip().rstrip(":").strip(), str(value).strip())
    if "Date" in meta:
        meta["Date"] = meta["Date"][:10]

    head = rows[header]
    while head and head[-1] is None:
        head = head[:-1]
    records = []
    for r in rows[header + 1:]:
        if not r or r[0] is None or str(r[0]).strip() == "":
            break
        if str(r[0]).strip().lower() == "total":
            continue
        records.append(list(r[:len(head)]) + [None] * (len(head) - len(r)))
    if not records:
        raise ValueError(f"The category table in {path} has no rows")
    categories = [str(r[0]).strip() for r in records]
    repeated = sorted({c for c in categories if categories.count(c) > 1})
    if repeated:
        raise ValueError(f"{path}: these categories appear more than once: {repeated}")
    return meta, head, records


def is_comparison(meta: dict, head: list) -> bool:
    calculation = meta.get("Calculation", "").lower()
    if calculation.startswith("compare"):
        return True
    return len(head) > 2 and str(head[2]).strip().lower() != "total" \
        and not calculation.startswith("analy")


def inspect_export(path: str, sheet: str | None = None) -> dict:
    """What a file is, for a message or a web page: kind ("contributions", "weighting"
    or "products"), settings, and the names of its categories and columns."""
    meta, head, records = read_rows(path, sheet)
    if is_comparison(meta, head):
        kind, columns = "products", head[2:]
    else:
        weighted = any(w in meta.get("Indicator", "").lower() for w in ("weight", "single score"))
        kind, columns = "weighting" if weighted else "contributions", head[3:]
    return {"kind": kind, "meta": meta, "categories": [str(r[0]).strip() for r in records],
            "columns": unique([str(c).strip() for c in columns])}


def read_export(path: str, tolerance: float = 0.01, sheet: str | None = None) -> Export:
    meta, head, records = read_rows(path, sheet)
    if is_comparison(meta, head):
        raise ProductComparison(f"{path} compares products, so it has no contributions to rank")
    processes = unique([str(c).strip() for c in head[3:]])
    categories = [str(r[0]).strip() for r in records]
    unit = pd.Series([str(r[1]).strip() for r in records], index=categories, name="unit")
    total = pd.Series([_number(r[2], c, "Total", path) for c, r in zip(categories, records)],
                      index=categories, name="total")
    contrib = pd.DataFrame([[_number(v, c, p, path) for v, p in zip(r[3:], processes)]
                            for c, r in zip(categories, records)],
                           index=categories, columns=processes)

    warnings = []
    sums, sizes = contrib.sum(axis=1), contrib.abs().sum(axis=1)
    for c in categories:
        s, t = float(sums[c]), float(total[c])
        # the second part allows for rounding when large credits leave a small total
        if abs(s - t) > tolerance * abs(t) + 1e-6 * float(sizes[c]):
            gap = f"{100 * (s - t) / t:.1f}%" if t else "the total is zero"
            warnings.append(f"{c}: contributions add up to {s:.4g}, but the total is "
                            f"{t:.4g} (difference {gap})")
    return Export(meta, unit, total, contrib, warnings, find_sub_indicators(categories))
