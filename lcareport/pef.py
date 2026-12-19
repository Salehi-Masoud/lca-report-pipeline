"""Hotspots as defined by the PEF method.

Commission Recommendation (EU) 2021/2279, Annex I, section 6.3:

- Most relevant impact categories: from the normalised and weighted results,
  all categories that together contribute at least 80% of the single overall
  score, counted from the largest contribution down. At least three.
- Most relevant processes: for each most relevant category, the processes
  that together contribute more than 80%. Contributions are taken as absolute
  values, and the total is recalculated from them, so credits count by size.

The processes are the columns of the export, so the result depends on the
level of detail chosen when exporting from the LCA software.
"""
from __future__ import annotations

import pandas as pd

from .contrib import abs_shares
from .reader import Export

CATEGORY_THRESHOLD = 80.0
MINIMUM_CATEGORIES = 3
PROCESS_THRESHOLD = 80.0
STAGE_THRESHOLD = 80.0
USE_STAGE_LIMIT = 50.0
USE_STAGE_NAMES = {"use", "use stage", "use phase"}
STAGES = ("Raw materials", "Manufacturing", "Distribution", "Use", "End of life")   # Annex I, 4.2
SUBINDICATOR_THRESHOLD = 5.0
EPS = 1e-9


def most_relevant_categories(weighted: Export, threshold: float = CATEGORY_THRESHOLD,
                             minimum: int = MINIMUM_CATEGORIES) -> pd.DataFrame:
    """weighted: an export of normalised and weighted results (main categories only)."""
    totals = weighted.total
    single = float(totals.sum())
    if single <= 0:
        raise ValueError("The single score (sum of the weighted results) is not positive, "
                         "so the 80% rule cannot be applied")
    names = list(totals.index)
    order = sorted(range(len(names)), key=lambda i: -float(totals.iloc[i]))   # stable for ties
    rows, cumulative, reached = [], 0.0, False
    for position, i in enumerate(order):
        share = 100 * float(totals.iloc[i]) / single
        cumulative += share
        relevant = not reached or position < minimum
        rows.append({"category": names[i], "weighted": float(totals.iloc[i]),
                     "share_pct": share, "cumulative_pct": cumulative, "most_relevant": relevant})
        if cumulative >= threshold - EPS:
            reached = True
    return pd.DataFrame(rows)


def most_relevant_processes(exp: Export, categories: list,
                            threshold: float = PROCESS_THRESHOLD) -> pd.DataFrame:
    """Processes that together contribute more than `threshold` percent of each
    category, using absolute values."""
    sh = abs_shares(exp)
    missing = [c for c in categories if c not in sh.index]
    if missing:
        raise KeyError(f"Most relevant categories missing from the export: {missing}. "
                       f"Categories: {list(sh.index)}")
    rows = []
    for category in categories:
        ranked = (100 * sh.loc[category]).sort_values(ascending=False, kind="stable")
        cumulative = 0.0
        for contributor, share in ranked.items():
            if share <= 0:
                break
            cumulative += float(share)
            rows.append({"category": category, "contributor": contributor,
                         "share_abs_pct": float(share), "cumulative_pct": cumulative})
            if cumulative > threshold + EPS:
                break
    return pd.DataFrame(rows, columns=["category", "contributor", "share_abs_pct", "cumulative_pct"])


def stage_contributions(exp: Export, stages: dict) -> pd.DataFrame:
    """Categories x life cycle stages: the signed sum of the contributions of each stage."""
    columns = list(exp.contrib.columns)
    unknown = [s for s in stages if s not in columns]
    if unknown:
        raise ValueError(f"These names with a life cycle stage are not contributors: {unknown}. "
                         f"Contributors: {columns}")
    missing = [c for c in columns if c not in stages]
    if missing:
        raise ValueError(f"These contributors have no life cycle stage: {missing}")
    labels = [stages[c] for c in columns]
    return exp.contrib.T.groupby(labels, sort=False).sum().T


def _stage_rule(category: str, row: pd.Series, run: str, threshold: float) -> list:
    total = float(row.sum())
    if total == 0:
        return []
    ranked = (100 * row / total).sort_values(ascending=False, kind="stable")
    out, cumulative = [], 0.0
    for stage, share in ranked.items():
        if share <= 0:
            break
        cumulative += float(share)
        out.append({"category": category, "run": run, "stage": stage,
                    "share_pct": float(share), "cumulative_pct": cumulative})
        if cumulative > threshold + EPS:
            break
    return out


def most_relevant_stages(exp: Export, categories: list, stages: dict,
                         threshold: float = STAGE_THRESHOLD,
                         use_limit: float = USE_STAGE_LIMIT) -> pd.DataFrame:
    """Life cycle stages that together contribute more than `threshold` percent of
    each category (Annex I, Table 27). Stages keep their sign: the absolute-value
    procedure does not apply to them (6.3.5). If the use stage is more than
    `use_limit` percent, the rule is run again without it."""
    table = stage_contributions(exp, stages)
    rows = []
    for category in categories:
        row = table.loc[category]
        rows += _stage_rule(category, row, "all stages", threshold)
        use = [s for s in row.index if str(s).strip().lower() in USE_STAGE_NAMES]
        total = float(row.sum())
        if use and total and 100 * float(row[use].sum()) / total > use_limit + EPS:
            rows += _stage_rule(category, row.drop(use), "without the use stage", threshold)
    return pd.DataFrame(rows, columns=["category", "run", "stage", "share_pct", "cumulative_pct"])


def climate_change_split(full: Export, threshold: float = SUBINDICATOR_THRESHOLD):
    """The sub-indicators of climate change (fossil, biogenic, land use), with
    the rule of Annex I, 4.4.10: report them separately if each is more than 5%
    of climate change, using absolute values (footnote 42). Returns None when
    the export has no climate change sub-indicators."""
    parents = [p for p in dict.fromkeys(full.sub_of.values())
               if p.strip().lower().startswith("climate change")]
    if not parents:
        return None
    parent = parents[0]
    subs = [s for s, p in full.sub_of.items() if p == parent]
    values = full.total[subs].astype(float)
    total = float(full.total[parent])
    abs_sum = float(values.abs().sum())
    rows = []
    for s in subs:
        share_abs = 100 * abs(float(values[s])) / abs_sum if abs_sum else float("nan")
        rows.append({"category": parent, "unit": full.unit[parent], "total": total,
                     "subindicator": s, "result": float(values[s]),
                     "share_pct": 100 * float(values[s]) / abs(total) if total else float("nan"),
                     "share_abs_pct": share_abs,
                     "report_separately": bool(share_abs > threshold + EPS)})
    return pd.DataFrame(rows)


def check_inputs(weighted: Export, exp: Export) -> list:
    """Warnings about the weighting export."""
    out = []
    indicator = weighted.meta.get("Indicator", "")
    if indicator and not any(w in indicator.lower() for w in ("weight", "single score")):
        out.append(f"The weighting export says 'Indicator: {indicator}'. The PEF rule needs "
                   "normalised and weighted results.")
    if weighted.meta.get("Method", "") != exp.meta.get("Method", ""):
        out.append("The weighting export and the main export do not name the same method.")
    negative = [c for c in weighted.total.index if weighted.total[c] < 0]
    if negative:
        out.append(f"Negative weighted results: {negative}. They lower the single score.")
    if len(set(weighted.unit)) > 1:
        out.append(f"The weighted results have more than one unit: {sorted(set(weighted.unit))}")
    return out
