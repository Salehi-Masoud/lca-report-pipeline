"""Add several exports of one system, for example life cycle stages that are
separate models. Each file becomes a group, so the report shows its share."""
from __future__ import annotations

import pandas as pd

from .names import analysed_amount, clean_product, unique
from .reader import Export

SAME = ("Exclude infrastructure processes", "Exclude long-term emissions")


def combine(exports: list, names: list | None = None) -> tuple[Export, dict]:
    """(the sum of the exports, {contributor: group}). The exports must use the same
    method, indicator, categories and units. `names` are the group names; by default
    the product name of each file."""
    first = exports[0]
    for other in exports[1:]:
        for key in ("Method", "Indicator"):
            a, b = first.meta.get(key, ""), other.meta.get(key, "")
            if a != b:
                raise ValueError(f"The files cannot be added: the {key.lower()} is '{a}' in one "
                                 f"and '{b}' in another")
        different = sorted(set(first.total.index) ^ set(other.total.index))
        if different:
            raise ValueError(f"The files cannot be added: these categories are not in all of them: "
                             f"{', '.join(different)}")
        units = [c for c in first.unit.index if first.unit[c] != other.unit[c]]
        if units:
            raise ValueError(f"The files cannot be added: the units differ for {', '.join(units)}")

    warnings = [w for e in exports for w in e.warnings]
    for key in SAME:
        values = {e.meta[key] for e in exports if key in e.meta}
        if len(values) > 1:
            warnings.append(f"The setting '{key}' is not the same in all files.")
    amounts = [analysed_amount(e.meta.get("Product", "")) for e in exports]
    if len(set(amounts)) > 1:
        warnings.append(f"The files were calculated for different amounts ({', '.join(amounts)}). "
                        "They are added as exported, so check that they belong to the same "
                        "functional unit.")

    order = first.total.index
    products = [clean_product(e.meta.get("Product", "")) or f"File {i}"
                for i, e in enumerate(exports, start=1)]
    titles = unique(names or products)
    columns = unique([c for e in exports for c in e.contrib.columns])
    contrib = pd.concat([e.contrib.loc[order] for e in exports], axis=1)
    contrib.columns = columns
    owners = [t for t, e in zip(titles, exports) for _ in e.contrib.columns]
    total = sum(e.total[order] for e in exports).rename("total")
    meta = {**first.meta, "Product": " + ".join(
        f"{a} {p}".strip() for a, p in zip(amounts, products))}
    return (Export(meta, first.unit, total, contrib, warnings, dict(first.sub_of)),
            dict(zip(columns, owners)))
