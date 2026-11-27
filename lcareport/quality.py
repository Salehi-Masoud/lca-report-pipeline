"""Data quality rating (DQR) as defined by the PEF method.

Commission Recommendation (EU) 2021/2279, Annex I:

- 4.6.5.1: DQR = (TeR + GeR + TiR + P) / 4 (Equation 19), where TeR, GeR and
  TiR are the technological, geographical and time-related representativeness
  and P is the precision, each scored from 1 (excellent) to 5 (poor).
- Table 22: overall level. DQR <= 1.5 excellent, <= 2.0 very good,
  <= 3.0 good, <= 4.0 fair, above 4 poor.
- 4.6.5.8: the DQR of the PEF study. Each criterion is the weighted average
  over all most relevant processes, weighted by their relative contribution to
  the single overall score; then Equation 20 (the same average of the four).

The scores are the analyst's judgment, given in a CSV file. The tool only
combines them.
"""
from __future__ import annotations

import csv
import math

import pandas as pd

from .reader import Export

CRITERIA = ("TeR", "GeR", "TiR", "P")
LEVELS = ((1.5, "excellent"), (2.0, "very good"), (3.0, "good"), (4.0, "fair"))
EPS = 1e-9


def quality_level(dqr: float) -> str:
    for limit, name in LEVELS:
        if dqr <= limit + EPS:
            return name
    return "poor"


def read_quality(path: str, exp: Export) -> pd.DataFrame:
    """CSV with the columns contributor,TeR,GeR,TiR,P. Returns a table indexed by
    contributor with the four scores, the DQR and its level."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or not {"contributor", *CRITERIA} <= set(rows[0]):
        raise ValueError(f"{path} needs the columns contributor, TeR, GeR, TiR, P")
    known = list(exp.contrib.columns)
    records = {}
    for n, r in enumerate(rows, start=2):
        name = r["contributor"].strip()
        if not name:
            continue
        if name not in known:
            raise ValueError(f"{path}, line {n}: '{name}' is not a contributor. Contributors: {known}")
        if name in records:
            raise ValueError(f"{path}, line {n}: '{name}' is rated twice")
        scores = []
        for c in CRITERIA:
            try:
                value = float(r[c])
            except (TypeError, ValueError):
                raise ValueError(f"{path}, line {n}: {c} is not a number: {r[c]!r}") from None
            if not 1 <= value <= 5:
                raise ValueError(f"{path}, line {n}: {c} must be between 1 and 5, not {value:g}")
            scores.append(value)
        records[name] = scores
    table = pd.DataFrame.from_dict(records, orient="index", columns=list(CRITERIA))
    table["DQR"] = table[list(CRITERIA)].mean(axis=1)
    table["level"] = [quality_level(x) for x in table["DQR"]]
    return table


def study_quality(scores: pd.DataFrame, weighted: Export, processes: list):
    """DQR of the study from the most relevant processes (4.6.5.8).

    Returns (table, study, not_rated). table has one row per process with its
    weight (share of the single score among the most relevant processes, with
    absolute values) and its scores. study is None when a most relevant process
    is not rated, because the DQR of the study needs all of them."""
    missing = [p for p in processes if p not in weighted.contrib.columns]
    if missing:
        raise ValueError(f"The weighting export has no column for: {missing}")
    contribution = weighted.contrib[processes].sum(axis=0).abs()
    if float(contribution.sum()) == 0:
        raise ValueError("The most relevant processes have no contribution to the single score")
    weights = contribution / contribution.sum()
    rows = []
    for p in processes:
        row = {"contributor": p, "weight_pct": 100 * float(weights[p])}
        rated = p in scores.index
        for c in (*CRITERIA, "DQR"):
            row[c] = float(scores.loc[p, c]) if rated else math.nan
        row["level"] = scores.loc[p, "level"] if rated else None
        rows.append(row)
    table = (pd.DataFrame(rows).sort_values("weight_pct", ascending=False, kind="stable")
             .reset_index(drop=True))          # heaviest first: poor data matters most there
    not_rated = [p for p in processes if p not in scores.index]
    if not_rated:
        return table, None, not_rated
    study = {c: float((table[c] * table["weight_pct"] / 100).sum()) for c in CRITERIA}
    study["DQR"] = sum(study[c] for c in CRITERIA) / len(CRITERIA)
    study["level"] = quality_level(study["DQR"])
    return table, study, []
