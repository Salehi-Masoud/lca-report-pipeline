"""Products side by side: from a "Compare" export, or from one export per product."""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from .facts import _r, _six, number_text
from .names import analysed_amount, clean_product, unique
from .reader import _number, find_sub_indicators, is_comparison, read_rows


@dataclass
class Products:
    meta: dict
    unit: pd.Series
    results: pd.DataFrame            # categories x products
    warnings: list = field(default_factory=list)
    sub_of: dict = field(default_factory=dict)

    def main(self) -> "Products":
        keep = [c for c in self.results.index if c not in self.sub_of]
        return Products(self.meta, self.unit[keep], self.results.loc[keep], list(self.warnings), {})


def read_products(path: str, sheet: str | None = None) -> Products:
    meta, head, records = read_rows(path, sheet)
    if not is_comparison(meta, head):
        raise ValueError(f"{path} is not a comparison of products")
    names = unique([clean_product(str(c)) for c in head[2:]])
    if len(names) < 2:
        raise ValueError(f"{path} has fewer than two products to compare")
    categories = [str(r[0]).strip() for r in records]
    unit = pd.Series([str(r[1]).strip() for r in records], index=categories, name="unit")
    results = pd.DataFrame([[_number(v, c, p, path) for v, p in zip(r[2:], names)]
                            for c, r in zip(categories, records)], index=categories, columns=names)
    return Products(meta, unit, results, [], find_sub_indicators(categories))


def products_from_exports(exports: list, names: list | None = None) -> Products:
    first = exports[0]
    for other in exports[1:]:
        if first.meta.get("Method", "") != other.meta.get("Method", "") \
                or first.meta.get("Indicator", "") != other.meta.get("Indicator", ""):
            raise ValueError("The products cannot be compared: the files do not use the same method "
                             "and indicator")
        if list(first.unit.sort_index().items()) != list(other.unit.sort_index().items()):
            raise ValueError("The products cannot be compared: the files do not have the same "
                             "categories and units")
    titles = unique(names or [clean_product(e.meta.get("Product", "")) or f"Product {i}"
                              for i, e in enumerate(exports, start=1)])
    results = pd.DataFrame({t: e.total[first.total.index] for t, e in zip(titles, exports)})
    warnings = [w for e in exports for w in e.warnings]
    amounts = [analysed_amount(e.meta.get("Product", "")) for e in exports]
    if len(set(amounts)) > 1:
        warnings.append(f"The products were calculated for different amounts ({', '.join(amounts)}). "
                        "A fair comparison needs the same functional unit.")
    return Products(dict(first.meta), first.unit, results, warnings, dict(first.sub_of))


def product_facts(full: Products, *, report=None, provenance=None) -> dict:
    """The fact sheet of a comparison. The relative result is in % of the highest product."""
    p = full.main()
    names = list(p.results.columns)
    rows, lowest, shared = [], {n: 0 for n in names}, {n: 0 for n in names}
    for c in p.results.index:
        values = p.results.loc[c]
        top = float(values.abs().max())
        least = [n for n in names if values[n] == values.min()]
        if len(least) == 1:
            lowest[least[0]] += 1
        for n in least:
            shared[n] += 1
        for n in names:
            rows.append({"category": c, "product": n, "unit": p.unit[c], "amount": number_text(values[n]),
                         "amount_value": _six(values[n]),
                         "relative_pct": _r(100 * values[n] / top) if top else None})
    return {
        "kind": "products", "report": dict(report or {}), "software": p.meta.get("Software", ""),
        "project": p.meta.get("Project", ""), "export_date": p.meta.get("Date", ""),
        "method": p.meta.get("Method", ""), "indicator": p.meta.get("Indicator", ""),
        "settings": {k: v for k, v in p.meta.items() if k.startswith("Exclude ")},
        "products": names, "products_count": len(names), "categories": len(p.results.index),
        "subindicators": list(full.sub_of), "subindicators_count": len(full.sub_of),
        "warnings": list(p.warnings), "notes": [],
        "products_results": rows,
        "products_lowest": [{"product": n, "categories_lowest": lowest[n],
                             "categories_lowest_or_equal": shared[n]} for n in names],
        "references": ["ISO 14044:2006"],
        "provenance": dict(provenance or {}),
    }
