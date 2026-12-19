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

The scores are the analyst's judgment, given on the web page or in a CSV file.
The tool only combines them.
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


def read_quality(source, exp: Export) -> pd.DataFrame:
    """CSV with the columns contributor,TeR,GeR,TiR,P, or {contributor: {"TeR": score, ...}}.
    Returns a table indexed by contributor with the four scores, the DQR and its level."""
    if isinstance(source, dict):
        rows = [(f"Data quality of '{name}'", {**scores, "contributor": name})
                for name, scores in source.items()]
    else:
        with open(source, encoding="utf-8-sig", newline="") as f:
            lines = list(csv.DictReader(f))
        if not lines or not {"contributor", *CRITERIA} <= set(lines[0]):
            raise ValueError(f"{source} needs the columns contributor, TeR, GeR, TiR, P")
        rows = [(f"{source}, line {n}", r) for n, r in enumerate(lines, start=2)]
    known = list(exp.contrib.columns)
    records = {}
    for where, r in rows:
        name = r["contributor"].strip()
        if not name:
            continue
        if name not in known:
            raise ValueError(f"{where}: '{name}' is not a contributor. Contributors: {known}")
        if name in records:
            raise ValueError(f"{where}: '{name}' is rated twice")
        scores = []
        for c in CRITERIA:
            try:
                value = float(r.get(c))
            except (TypeError, ValueError):
                raise ValueError(f"{where}: {c} is not a number: {r.get(c)!r}") from None
            if not 1 <= value <= 5:
                raise ValueError(f"{where}: {c} must be between 1 and 5, not {value:g}")
            scores.append(value)
        records[name] = scores
    table = pd.DataFrame.from_dict(records, orient="index", columns=list(CRITERIA))
    table["DQR"] = table[list(CRITERIA)].mean(axis=1)
    table["level"] = [quality_level(x) for x in table["DQR"]]
    return table


def process_weights(weighted: Export, processes: list) -> pd.Series:
    """The weight of each most relevant process in the DQR of the study, as a fraction: its
    share of the single score among these processes, with absolute values. Heaviest first."""
    missing = [p for p in processes if p not in weighted.contrib.columns]
    if missing:
        raise ValueError(f"The weighting export has no column for: {missing}")
    contribution = weighted.contrib[processes].sum(axis=0).abs()
    if float(contribution.sum()) == 0:
        raise ValueError("The most relevant processes have no contribution to the single score")
    return (contribution / contribution.sum()).sort_values(ascending=False, kind="stable")


def study_quality(scores: pd.DataFrame, weighted: Export, processes: list):
    """DQR of the study from the most relevant processes (4.6.5.8).

    Returns (table, study, not_rated). table has one row per process with its
    weight and its scores, heaviest first: poor data matters most there. study is
    None when a most relevant process is not rated, because the DQR of the study
    needs all of them."""
    rows = []
    for p, weight in process_weights(weighted, processes).items():
        row = {"contributor": p, "weight_pct": 100 * float(weight)}
        rated = p in scores.index
        for c in (*CRITERIA, "DQR"):
            row[c] = float(scores.loc[p, c]) if rated else math.nan
        row["level"] = scores.loc[p, "level"] if rated else None
        rows.append(row)
    table = pd.DataFrame(rows)
    not_rated = [p for p in processes if p not in scores.index]
    if not_rated:
        return table, None, not_rated
    study = {c: float((table[c] * table["weight_pct"] / 100).sum()) for c in CRITERIA}
    study["DQR"] = sum(study[c] for c in CRITERIA) / len(CRITERIA)
    study["level"] = quality_level(study["DQR"])
    return table, study, []
