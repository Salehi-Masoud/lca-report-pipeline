"""Scenario analysis: several contributors changed at the same time.

A scenario file is a CSV with the columns scenario, contributor, change_pct,
for example "Less diesel,Diesel, burned in machinery,-30" (quoted when a name
holds a comma). Each category result is recalculated as

    new result = total + sum over the changed contributors of (contribution x change)

which assumes that results scale linearly with the amount of each contributor,
as in process LCA. It does not model new processes or changed background data.
"""
from __future__ import annotations

import csv

import numpy as np
import pandas as pd

from .reader import Export


def read_scenarios(path: str, exp: Export) -> dict:
    """Return {scenario: {contributor: change as a fraction}}."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    needed = {"scenario", "contributor", "change_pct"}
    if not rows or not needed <= set(rows[0]):
        raise ValueError(f"{path} needs the columns scenario, contributor, change_pct")
    known = list(exp.contrib.columns)
    out = {}
    for n, r in enumerate(rows, start=2):
        name, contributor = r["scenario"].strip(), r["contributor"].strip()
        if not name:
            continue
        if contributor not in known:
            raise ValueError(f"{path}, line {n}: '{contributor}' is not a contributor. "
                             f"Contributors: {known}")
        try:
            change = float(r["change_pct"]) / 100
        except ValueError:
            raise ValueError(f"{path}, line {n}: change_pct is not a number: "
                             f"{r['change_pct']!r}") from None
        if contributor in out.setdefault(name, {}):
            raise ValueError(f"{path}, line {n}: scenario '{name}' changes '{contributor}' twice")
        out[name][contributor] = change
    return out


def check_scenarios(scenarios: dict, exp: Export) -> dict:
    """The same for scenarios given as {scenario: {contributor: change in %}}."""
    out = {}
    for name, changes in scenarios.items():
        unknown = [c for c in changes if c not in exp.contrib.columns]
        if unknown:
            raise ValueError(f"Scenario '{name}': these are not contributors: {unknown}")
        out[str(name).strip()] = {c: float(v) / 100 for c, v in changes.items()}
    return out


def scenario_results(exp: Export, scenarios: dict) -> pd.DataFrame:
    rows = []
    for name, changes in scenarios.items():
        factors = pd.Series(0.0, index=exp.contrib.columns)
        for contributor, change in changes.items():
            factors[contributor] = change
        delta = exp.contrib.mul(factors, axis=1).sum(axis=1)
        for category in exp.contrib.index:
            base = float(exp.total[category])
            new = base + float(delta[category])
            pct = np.nan if base == 0 else 100 * (new - base) / abs(base)
            rows.append({"scenario": name, "category": category, "unit": exp.unit[category],
                         "baseline": base, "result": new, "change_pct": pct})
    return pd.DataFrame(rows)
