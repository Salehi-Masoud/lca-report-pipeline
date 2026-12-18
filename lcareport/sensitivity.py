"""One-at-a-time sensitivity and comparison of impact assessment methods.

One-at-a-time sensitivity on exported results assumes that each result
scales linearly with the amount of the contributor, which holds for the
linear models of process LCA. A change of x in a contributor with share s
changes the category result by s * x.
"""
from __future__ import annotations

import pandas as pd

from .contrib import shares
from .reader import Export


# Pairs of EF 3.1 and ReCiPe 2016 midpoint categories with the same topic. The indicators are
# not identical. Marine eutrophication is left out: in ReCiPe it does not count nitrogen to air.
EF_TO_RECIPE = {
    "Climate change": "Global warming",
    "Ozone depletion": "Stratospheric ozone depletion",
    "Ionising radiation": "Ionizing radiation",
    "Photochemical ozone formation": "Ozone formation, Human health",
    "Particulate matter": "Fine particulate matter formation",
    "Acidification": "Terrestrial acidification",
    "Eutrophication, freshwater": "Freshwater eutrophication",
    "Ecotoxicity, freshwater": "Freshwater ecotoxicity",
    "Human toxicity, cancer": "Human carcinogenic toxicity",
    "Human toxicity, non-cancer": "Human non-carcinogenic toxicity",
    "Land use": "Land use",
    "Water use": "Water consumption",
    "Resource use, fossils": "Fossil resource scarcity",
    "Resource use, minerals and metals": "Mineral resource scarcity",
}


def default_mapping(a: Export, b: Export) -> dict:
    """Pairs for two methods: the same names, or EF 3.1 with ReCiPe 2016 midpoint (both ways)."""
    best = {}
    for pairs in (EF_TO_RECIPE, {v: k for k, v in EF_TO_RECIPE.items()},
                  {c: c for c in a.contrib.index}):
        found = {x: y for x, y in pairs.items() if x in a.contrib.index and y in b.contrib.index}
        best = max(best, found, key=len)
    if not best:
        raise ValueError("The two methods have no known pairs of categories. Give them in a CSV "
                         "file with the columns category_a, category_b")
    return best


def widest_difference(a: Export, b: Export, mapping: dict) -> str:
    """The contributor whose share differs most between the two methods."""
    both = [c for c in a.contrib.columns if c in b.contrib.columns]
    if not both:
        raise ValueError("The two exports have no process in common, so the methods cannot be "
                         "compared. Export the same model with both methods")
    sa, sb = shares(a), shares(b)
    gap = {c: [abs(sb.loc[y, c] - sa.loc[x, c]) for x, y in mapping.items()] for c in both}
    return max(both, key=lambda c: max((g for g in gap[c] if g == g), default=0))     # g != g: no share


def one_at_a_time(exp: Export, change: float = 0.10) -> pd.DataFrame:
    """Change each contributor by `change` (0.10 = +10%), one at a time, and
    report the change of every category result, largest first."""
    sh = shares(exp)
    table = sh.rename_axis("category").reset_index().melt(
        id_vars="category", var_name="contributor", value_name="share_pct")
    table = table[["contributor", "category", "share_pct"]]
    table["share_pct"] = 100 * table["share_pct"]
    table["result_change_pct"] = table["share_pct"] * change
    return table.sort_values("result_change_pct", key=lambda s: s.abs(), ascending=False,
                             kind="stable").reset_index(drop=True)


def compare_methods(a: Export, b: Export, mapping: dict, contributor: str) -> pd.DataFrame:
    """Share of one contributor in paired categories of two methods.
    mapping = {category in a: category in b}. Large differences show where a
    hotspot depends on the impact assessment method."""
    for exp, name in ((a, "first"), (b, "second")):
        if contributor not in exp.contrib.columns:
            raise KeyError(f"'{contributor}' is not a contributor in the {name} export. "
                           f"Contributors: {list(exp.contrib.columns)}")
    missing_a = [c for c in mapping if c not in a.contrib.index]
    missing_b = [c for c in mapping.values() if c not in b.contrib.index]
    if missing_a:
        raise KeyError(f"Not in the first export: {missing_a}. Categories: {list(a.contrib.index)}")
    if missing_b:
        raise KeyError(f"Not in the second export: {missing_b}. Categories: {list(b.contrib.index)}")
    sa, sb = shares(a), shares(b)
    rows = []
    for cat_a, cat_b in mapping.items():
        share_a = 100 * sa.loc[cat_a, contributor]
        share_b = 100 * sb.loc[cat_b, contributor]
        rows.append({"category_a": cat_a, "category_b": cat_b, "share_a_pct": share_a,
                     "share_b_pct": share_b, "difference_pp": share_b - share_a})
    return pd.DataFrame(rows)
