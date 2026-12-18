"""Contribution analysis: shares, main contributors and groups of contributors."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .reader import Export


def shares(exp: Export) -> pd.DataFrame:
    """Share of the category total from each contributor (0.6 = 60%). Negative contributions
    (credits) give negative shares, also when the total itself is negative."""
    return exp.contrib.div(exp.total.abs().replace(0, np.nan), axis=0)


def abs_shares(exp: Export) -> pd.DataFrame:
    """Shares as the PEF method asks for them when there are credits
    (Recommendation (EU) 2021/2279, Annex I, 6.3): every contribution is taken
    as a positive value and the total is recalculated as their sum."""
    a = exp.contrib.abs()
    return a.div(a.sum(axis=1).replace(0, np.nan), axis=0)


def top_contributors(sh: pd.DataFrame, n: int = 3, sh_abs: pd.DataFrame | None = None) -> pd.DataFrame:
    """The n largest contributors (by absolute share) for each category.
    Ties keep the order of the export's columns."""
    rows = []
    for category, row in sh.iterrows():
        order = row if sh_abs is None else sh_abs.loc[category]      # also ranks when the total is zero
        ranked = order.sort_values(key=lambda s: s.abs(), ascending=False, kind="stable").head(n)
        for rank, contributor in enumerate(ranked.index, start=1):
            item = {"category": category, "rank": rank, "contributor": contributor,
                    "share": float(row[contributor])}
            if sh_abs is not None:
                item["share_abs"] = float(sh_abs.loc[category, contributor])
            rows.append(item)
    return pd.DataFrame(rows)


def group_shares(exp: Export, groups: dict) -> pd.DataFrame:
    """Share of each category total from groups of contributors, for example
    process vs workforce. Contributors not listed fall into 'other'."""
    labels = [groups.get(c, "other") for c in exp.contrib.columns]
    summed = exp.contrib.T.groupby(labels).sum().T
    return summed.div(exp.total.abs().replace(0, np.nan), axis=0)
