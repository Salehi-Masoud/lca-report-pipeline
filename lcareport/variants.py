"""Model variants: the same model with another modelling choice, as a sensitivity check.

ISO 14044:2006, 4.5.3.3, and the PEF method (Commission Recommendation (EU) 2021/2279, Annex I,
6.2 (b)) ask how much the results depend on methodological choices, such as the allocation, the
data sources or the end of life. Each choice is calculated in SimaPro and exported as one file.
This module compares each file with the model: the change of every category result, the main
contributor of the main category, and the most relevant categories of the PEF method. A change
counts when it is more than the limit of its category in Humbert et al. 2009, section 2.4
(significance.py); categories without a limit there are shown, not judged.
"""
from __future__ import annotations

import os

from . import significance
from .facts import _r, _six, number_text
from .findings import contributors_of, listed, low, main_category
from .names import analysed_processes, short_names


def name_of(path: str) -> str:
    """The name of a variant: its file name without the extension, "_" read as a space."""
    return " ".join(os.path.splitext(os.path.basename(path))[0].replace("_", " ").split())


def check(base, other, name: str) -> None:
    """A variant must have the method, the indicator and the categories of the model."""
    for key in ("Method", "Indicator"):
        if base.meta.get(key, "") != other.meta.get(key, ""):
            raise ValueError(f"The model variant '{name}' does not use the same method and indicator as the "
                             f"results ({base.meta.get('Method', '')}). Export the variant with the same method.")
    missing = [c for c in base.contrib.index if c not in other.total.index]
    if missing:
        raise ValueError(f"The model variant '{name}' does not have these impact categories of the results: "
                         f"{', '.join(missing)}.")
    units = [c for c in base.contrib.index if base.unit[c] != other.unit[c]]
    if units:
        raise ValueError(f"The model variant '{name}' has other units for {', '.join(units)}.")


def compare(facts: dict, base, other, name: str, relevant=None) -> dict:
    """The facts of one variant. relevant: (most relevant categories of the variant, None) or
    (None, the reason why there are none), when the model has PEF hotspots."""
    check(base, other, name)
    results = []
    for c in base.contrib.index:
        b, v = float(base.total[c]), float(other.total[c])
        results.append({"category": c, "unit": base.unit[c], "result": number_text(v), "result_value": _six(v),
                        "change_pct": None if b == 0 else _r(100 * (v - b) / abs(b)),
                        "beyond": None if b == 0 else significance.beyond(b, v, c)})
    main = main_category(facts)
    first = next((r["contributor"] for r in contributors_of(facts, main) if r["amount_value"] > 0), None)
    row = other.contrib.loc[main]
    found = None
    if row.max() > 0:
        c = row.idxmax()
        total, amount = float(other.total[main]), float(row[c])
        plain = total != 0 and abs(amount / total) <= 1
        found = {"category": main, "contributor": c, "unit": base.unit[main], "amount": number_text(amount),
                 "amount_value": _six(amount),
                 "share_pct": _r(100 * amount / abs(total)) if plain else _r(100 * abs(amount) / row.abs().sum()),
                 "of_what": "" if plain else " of the sum of absolute values"}
        mine = set(analysed_processes(list(other.contrib.columns), other.meta.get("Product", "")))
        theirs = set(analysed_processes(list(facts["labels"]), facts.get("product", "")))
        same = c == first or (c in mine and first in theirs)
        if c not in facts["labels"]:
            label = short_names(list(other.contrib.columns), other.meta.get("Product", ""))[c]
            taken = set(facts["labels"].values())
            facts["labels"][c] = label if label not in taken or c in mine else c
    else:
        same = first is None
    out = {"variant": name, "results": results, "main": found, "same_main": same,
           "changed_count": sum(1 for r in results if r["beyond"]),
           "relevant": None}
    if relevant is not None:
        categories, reason = relevant
        if categories is None:
            out["relevant"] = {"reason": reason}
        else:
            model = facts["pef"]["most_relevant_categories"]
            out["relevant"] = {"categories": list(categories),
                               "added": [c for c in categories if c not in model],
                               "left_out": [c for c in model if c not in categories]}
    return out


def _change(x) -> str:
    return ("+" if x > 0 else "") + f"{x}%"


def bullets(facts: dict, v: dict) -> list:
    """The sentences about one variant."""
    name = lambda n: facts["labels"].get(n, n)
    main = main_category(facts)
    base = next(r for r in facts["results"] if r["category"] == main)
    r = next(r for r in v["results"] if r["category"] == main)
    unit, it = r["unit"], f"In variant {v['variant']}"
    change = r["change_pct"]
    if change is None:
        out = [f"{it}, {low(main)} is {r['result']} {unit}, against {base['total']} {unit} in the model."]
    elif change == 0:
        out = [f"{it}, {low(main)} is the same as in the model: {r['result']} {unit}."]
    else:
        out = [f"{it}, {low(main)} is {abs(change)}% {'higher' if change > 0 else 'lower'} than in the model: "
               f"{r['result']} instead of {base['total']} {unit}."]
    m = v["main"]
    if m and v["same_main"]:
        who = name(m["contributor"])
        out.append(f"{it}, {who} {'stay' if who.startswith('Direct emissions') else 'stays'} the main contributor "
                   f"to {low(main)}.")
    elif m:
        out.append(f"{it}, the main contributor to {low(main)} becomes {name(m['contributor'])}, with {m['amount']} "
                   f"{m['unit']} ({m['share_pct']}%{m['of_what']}).")
    k = v["changed_count"]
    if k:
        changed = sorted((x for x in v["results"] if x["beyond"]), key=lambda x: -abs(x["change_pct"]))
        out.append(f"{it}, {k} of the {facts['categories']} impact categories {'differs' if k == 1 else 'differ'} "
                   "from the model by more than the limit: "
                   + listed(f"{low(x['category'])} ({_change(x['change_pct'])})" for x in changed) + ".")
    elif any(x["beyond"] is not None for x in v["results"]):
        out.append(f"{it}, no impact category differs from the model by more than the limit.")
    rel = v.get("relevant")
    if rel and "categories" in rel:
        gains, loses = rel["added"], rel["left_out"]
        if gains or loses:
            parts = ([f"gains {listed(low(c) for c in gains)}"] if gains else []) + \
                    ([f"loses {listed(low(c) for c in loses)}"] if loses else [])
            out.append(f"{it}, the list of most relevant categories {' and '.join(parts)}.")
        else:
            out.append(f"{it}, the most relevant categories are the same as in the model.")
    elif rel:
        out.append(f"{it}, the most relevant categories are not found: {rel['reason']}.")
    return out
