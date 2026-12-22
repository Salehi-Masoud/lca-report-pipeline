"""The interpretation of the results, as far as fixed rules can give it.

ISO 14044:2006, 4.5: the evaluation (4.5.3.2 completeness check, 4.5.3.3 sensitivity check,
4.5.3.4 consistency check) and the conclusions, limitations and recommendations (4.5.4).
Commission Recommendation (EU) 2021/2279, Annex I: 6.2 (robustness: completeness, sensitivity
and consistency checks) and 6.4 (conclusions and recommendations).

build() works out the numbers from facts.json, so they can be checked like every other fact;
sentences() writes them. Every rule has a published source:
- a difference between two products is judged with the limits of Humbert et al. 2009, section 2.4
  (significance.py); categories without a limit there are not judged;
- where the impact is: the processes that give more than 80% (Annex I, 6.3.3, absolute values 6.3.5);
- the list of most relevant categories may be extended but not cut (Annex I, 6.3.1).
The other numbers are arithmetic on the results: how much a contributor must change to lose its
place, and the effect of the change that the report tests (--change, 10% by default).

The reasons behind a result, its plausibility and the recommendations need knowledge that the
export does not hold. questions() asks the author for them; the answers are printed under the
author's name and are never used to support a sentence (see facts._collect).
"""
from __future__ import annotations

import csv
import re

from . import significance
from .findings import contributors_of, listed, low, main_category
from .names import analysed_processes
from .pef import PROCESS_THRESHOLD

SOURCES = {
    "iso": "ISO 14044:2006, 4.5.3 and 4.5.4",
    "pef": "Commission Recommendation (EU) 2021/2279, Annex I, sections 6.2 and 6.4",
    "comparisons": "ISO 14044:2006, 4.4.5",
    "differences": significance.SOURCE,
    "paper": significance.SHORT,
    "processes": "Annex I, 6.3.3",
    "categories_list": "Annex I, 6.3.1",
}
EXCLUDED = {
    "Exclude infrastructure processes": "The results leave out infrastructure processes, such as buildings and "
                                        "machines (export setting).",
    "Exclude long-term emissions": "The results leave out long-term emissions (export setting).",
}
MODEL = re.compile(r"\|\s*(Cut-off|APOS|Consequential|Conseq)\b[^|]*$", re.I)
WEIGHTED = re.compile(r"weight|single score", re.I)
CHECKS = {"zero": "categories with a result of zero", "empty": "processes without results",
          "settings": "export settings that leave out processes or emissions", "models": "ecoinvent system models",
          "quality": "the data quality of the most relevant processes"}
LISTED = 5                 # names in a sentence, before "and 3 more"
QUESTIONS = 5
GENERAL = ("Do the results answer the questions set in the goal of the study? [Annex I, 6.4 (b)]",
           "Does the model include every process that the goal and scope need? What is left out, and why? "
           "[ISO 14044:2006, 4.5.3.2; Annex I, 6.2 (a)]",
           "Which data are least certain, and could better data change the conclusions? "
           "[ISO 14044:2006, 4.5.3.3; Annex I, 6.2 (b) and 6.4 (c)]",
           "What do you recommend, to whom, and is it feasible? [ISO 14044:2006, 4.5.4; Annex I, 6.4 (c)]")
SOURCE_OF_QUESTION = re.compile(r"\s*\[[^\]]*\]\s*$")


def _r(x, digits=1):
    return None if x is None else round(float(x), digits) + 0.0


def _plural(label: str) -> bool:
    return label.startswith("Direct emissions")


def _say(label: str, one: str, many: str) -> str:
    """"Diesel rises", but "Direct emissions rise"."""
    return f"{label} {many if _plural(label) else one}"


def _either(items) -> str:
    """"a, b or c"; with semicolons when an item has a comma."""
    items = list(items)
    if len(items) > 1 and any("," in i for i in items):
        return "; ".join(items[:-1]) + "; or " + items[-1]
    text = listed(items)
    head, sep, tail = text.rpartition(" and ")
    return head + sep.replace("and", "or") + tail if sep else text


def _g(x) -> str:
    return f"{x:g}"


def _some(names: list) -> str:
    more = len(names) - LISTED
    return listed(names[:LISTED] + [f"{more} more"]) if more > 1 else listed(names)


# ------------------------------------------------------------------ numbers

def build(facts: dict, test_pct: float = 10.0) -> dict:
    """The numbers of the interpretation. test_pct: the test value in percent."""
    out = {"test_pct": _r(test_pct), "sources": dict(SOURCES), "counts": {},
           "process_threshold_pct": PROCESS_THRESHOLD}
    if facts["kind"] == "products":
        out.update(_products(facts, out["counts"]))
        categories = list(dict.fromkeys(r["category"] for r in facts["products_results"]))
    else:
        out.update(_contributions(facts, test_pct, out["counts"]))
        categories = [r["category"] for r in facts["results"]] if facts.get("variants") else []
    if categories:
        out["significance"] = significance.table(categories)
    out["checks"] = _checks(facts, out["counts"])
    out["limits"] = _limits(facts)
    return out


def _contributions(f: dict, test: float, counts: dict) -> dict:
    main = main_category(f)
    rows = contributors_of(f, main)
    plus = sorted((r for r in rows if r["amount_value"] > 0), key=lambda r: -r["amount_value"])
    out = {"main": None, "credits": [], "cancel": [], "pef_end": None, "where": None, "across": None,
           "best_scenario": None, "tradeoffs": [], "scenarios_compared": len(f.get("scenarios", []))}

    if len(plus) >= 2:
        a1, a2 = plus[0]["amount_value"], plus[1]["amount_value"]
        main_row = {"category": main, "first": plus[0]["contributor"], "second": plus[1]["contributor"]}
        fall = _r(100 * (a1 - a2) / a1)
        if fall == 0:
            main_row["tie"] = True
        else:
            main_row.update(fall_pct=fall, rise_pct=_r(100 * (a1 - a2) / a2))
        out["main"] = main_row

    for r in f["results"]:
        has = [c for c in f["contributions"] if c["category"] == r["category"]]
        if r["total_value"] == 0 and has:
            out["cancel"].append(r["category"])
    for t in f["top"]:
        if t["rank"] == 1 and t["share_pct"] is not None and abs(t["share_pct"]) > 100:
            total = next(r for r in f["results"] if r["category"] == t["category"])["total_value"]
            out["credits"].append({"category": t["category"], "contributor": t["contributor"],
                                   "effect_pct": _r(abs(t["share_pct"]) * test / 100),
                                   "negative_total": total < 0})
    out["credits"].sort(key=lambda c: -c["effect_pct"])

    p = f.get("pef")
    if p:
        cats = p["categories"]
        k = sum(1 for c in cats if c["most_relevant"])
        score = p["single_score_value"]
        before = 100 * sum(c["weighted_value"] for c in cats[:k - 1]) / score if score else None
        if k < len(cats) and before is not None and before < p["category_threshold_pct"]:
            last, nxt = cats[k - 1], cats[k]
            if nxt["weighted_value"] > 0:
                rise = _r(100 * (last["weighted_value"] / nxt["weighted_value"] - 1))
                out["pef_end"] = {"last": last["category"], "before_pct": _r(before), "next": nxt["category"],
                                  "rise_pct": rise}
        if p["process_counts"]:
            top = p["process_counts"][0]["categories_count"]
            if top >= 2:
                out["across"] = {"processes": [c["contributor"] for c in p["process_counts"]
                                               if c["categories_count"] == top],
                                 "count": top, "of": p["relevant_count"]}

    # Annex I, 6.3.3: the processes that together give more than 80%, largest first, with
    # absolute values (6.3.5)
    den = sum(abs(r["amount_value"]) for r in rows)
    if den:
        chosen, together = [], 0.0
        for r in rows:
            chosen.append(r["contributor"])
            together += abs(r["amount_value"])
            if 100 * together / den > PROCESS_THRESHOLD + 1e-9:
                break
        credits = any(r["amount_value"] < 0 for r in rows)
        out["where"] = {"category": main, "processes": chosen, "together_pct": _r(100 * together / den),
                        "of_what": " of the sum of absolute values" if credits else ""}
        if len(chosen) > LISTED + 1:
            counts["where_more"] = len(chosen) - LISTED

    scenarios = f.get("scenarios", [])
    change = {s["scenario"]: next(r["change_pct"] for r in s["results"] if r["category"] == main)
              for s in scenarios}
    if len(scenarios) >= 2:
        best = min(change, key=lambda s: change[s] if change[s] is not None else float("inf"))
        out["best_scenario"] = {"scenario": best, "category": main, "change_pct": change[best]}
    for s in scenarios:
        m = change[s["scenario"]]
        if not m:
            continue
        other = [r for r in s["results"] if r["category"] != main and r["change_pct"] and (r["change_pct"] > 0) != (m > 0)]
        if other:
            worst = max(other, key=lambda r: abs(r["change_pct"]))
            out["tradeoffs"].append({"scenario": s["scenario"], "main_change_pct": m, "category": worst["category"],
                                     "change_pct": worst["change_pct"], "more": len(other) - 1})
            if len(other) > 1:
                counts.setdefault("more", []).append(len(other) - 1)
    return out


def _by_category(f: dict) -> dict:
    """{category: [(value, product)], lowest first} of a comparison of products."""
    out = {}
    for r in f["products_results"]:
        out.setdefault(r["category"], []).append((r["amount_value"], r["product"]))
    return {c: sorted(v, key=lambda x: x[0]) for c, v in out.items()}


def _products(f: dict, counts: dict) -> dict:
    main = main_category(f)
    table = _by_category(f)
    out = {"lowest": None, "close": [], "no_limit": [], "skipped": [], "limited": 0, "product_conclusion": None,
           "iso": []}
    (l, lp), (n, np_) = table[main][:2]
    if l > 0 and n > 0:
        out["lowest"] = {"category": main, "lowest": lp, "next": np_}
        if l == n:
            out["lowest"]["tie"] = True
        else:
            out["lowest"].update(rise_pct=_r(100 * (n - l) / l), fall_pct=_r(100 * (n - l) / n))
    clear = {}
    for category, values in table.items():
        (l, lp), (n, np_) = values[:2]
        if not (l > 0 and n > 0):
            out["skipped"].append(category)
            continue
        item = {"category": category, "lowest": lp, "next": np_, "difference_pct": _r(100 * (n - l) / n)}
        judged = significance.beyond(n, l, category)       # Humbert et al. 2009, section 2.4
        if judged is None:
            out["no_limit"].append(item)
            continue
        out["limited"] += 1
        if not judged:
            out["close"].append(item)
        elif l < n:
            clear[lp] = clear.get(lp, 0) + 1
    for key in ("close", "no_limit"):
        out[key].sort(key=lambda c: c["difference_pct"])
    counts.update(close=len(out["close"]), no_limit=len(out["no_limit"]), skipped=len(out["skipped"]),
                  limited=out["limited"])
    best = sorted(f["products_lowest"], key=lambda r: -r["categories_lowest"])
    if best[0]["categories_lowest"] and (len(best) < 2 or best[0]["categories_lowest"] > best[1]["categories_lowest"]):
        out["product_conclusion"] = {"product": best[0]["product"], "lowest": best[0]["categories_lowest"],
                                     "of": f["categories"], "clear_count": clear.get(best[0]["product"], 0)}
    if WEIGHTED.search(f.get("indicator", "")):
        out["iso"].append("weighting")
    if f["categories"] == 1:
        out["iso"].append("one_category")
    return out


def _checks(f: dict, counts: dict) -> dict:
    """Completeness and consistency: what the results show, and which checks ran."""
    out = {"ran": ["zero", "settings"], "zero_categories": [], "empty_processes": [], "excluded": [],
           "system_models": {}, "weak_data": []}
    if f["kind"] == "products":
        values = {}
        for r in f["products_results"]:
            values.setdefault(r["category"], []).append(r["amount_value"])
        out["zero_categories"] = [c for c, v in values.items() if not any(v)]
    else:
        has = {c["category"] for c in f["contributions"]}
        out["zero_categories"] = [r["category"] for r in f["results"] if r["total_value"] == 0
                                  and r["category"] not in has]
        names = list(f["labels"])
        used = {c["contributor"] for c in f["contributions"]}
        analysed = set(analysed_processes(names, f.get("product", "")))
        out["empty_processes"] = [n for n in names if n not in used and n not in analysed]
        models = {}
        for n in names:
            m = MODEL.search(n)
            if m:
                model = "Consequential" if m[1].lower().startswith("conseq") else \
                    {"cut-off": "Cut-off", "apos": "APOS"}[m[1].lower()]
                models[model] = models.get(model, 0) + 1
        if len(models) > 1:
            out["system_models"] = dict(sorted(models.items(), key=lambda kv: -kv[1]))
            counts["models"] = [len(models), *models.values()]
        out["ran"] += ["empty", "models"]
        quality = (f.get("pef") or {}).get("data_quality")
        if quality:
            out["ran"].append("quality")
            out["weak_data"] = [p["contributor"] for p in quality["processes"] if p["level"] in ("fair", "poor")][:3]
        if len(out["empty_processes"]) > LISTED:
            counts["empty_more"] = len(out["empty_processes"]) - LISTED
    out["excluded"] = [k for k, v in f.get("settings", {}).items() if str(v).strip().lower() == "yes"]
    return out


def scope_gaps(facts: dict) -> list | None:
    """The parts of the goal and scope that the report does not state, or None for a free text."""
    rows = facts["report"].get("scope") or []
    given = " ".join(label.lower() for label, _ in rows)
    if rows and not given:
        return None                                        # a free text: nothing is known about it
    return [s for s in ("goal", "functional unit", "system boundary", "data sources") if s.split()[0] not in given]


def _limits(f: dict) -> list:
    out = []
    if f["kind"] != "products":
        if not (f.get("pef") or {}).get("data_quality"):
            out.append("no_quality")
        if "comparison" not in f:
            out.append("one_method")
        if not f.get("variants"):
            out.append("no_variants")
    if scope_gaps(f):
        out.append("scope")
    return out


# ------------------------------------------------------------------ sentences

def sentences(facts: dict) -> dict:
    """{"solid", "checks", "conclusions", "limits"}: lists of bullets for the report."""
    i = facts["interpretation"]
    name = lambda n: facts["labels"].get(n, n)
    test = _g(i["test_pct"])
    solid, conclusions = [], []

    if facts["kind"] == "products":
        solid, conclusions = _product_sentences(facts, i)
    else:
        m = i["main"]
        if m and m.get("tie"):
            solid.append(f"{name(m['first'])} and {name(m['second'])} give almost the same contribution to "
                         f"{low(m['category'])}, so either can be called the main contributor.")
        elif m:
            a, b = name(m["first"]), name(m["second"])
            text = (f"{_say(a, 'stays', 'stay')} the main contributor to {low(m['category'])} unless "
                    f"{'they fall' if _plural(a) else 'it falls'} by more than {m['fall_pct']}% or "
                    f"{_say(b, 'rises', 'rise')} by more than {m['rise_pct']}%.")
            text += _rated(facts, m["first"], m["second"], name)
            solid.append(text)
        for c in i["credits"][:3]:
            how = "credits are larger than the burdens" if c["negative_total"] else "credits offset part of the burdens"
            solid.append(f"In {low(c['category'])}, {how}: a change of {test}% in {name(c['contributor'])} changes "
                         f"the result by {c['effect_pct']}%.")
        if len(i["credits"]) > 3:
            solid.append(f"The same holds for {listed(low(c['category']) for c in i['credits'][3:])}.")
        for category in i["cancel"]:
            solid.append(f"In {low(category)}, burdens and credits cancel out, so changes in percent cannot be given.")
        e = i["pef_end"]
        if e:
            threshold = facts["pef"]["category_threshold_pct"]
            text = (f"The list of most relevant categories ends with {low(e['last'])}: the categories before it give "
                    f"{e['before_pct']}% of the single score, less than {threshold}%. {e['next']}, the next category, "
                    f"would take its place if its weighted result were {e['rise_pct']}% higher. The user of the PEF "
                    f"method may add categories to this list, but may not remove any ({SOURCES['categories_list']}).")
            solid.append(text)
        solid += _variant_summary(facts, name)
        conclusions = _conclusions(facts, i, name)

    checks = _check_sentences(facts, i["checks"], name)
    limits = _limit_sentences(facts, i["limits"])
    return {"solid": solid, "checks": checks, "conclusions": conclusions, "limits": limits}


def _rated(facts, first, second, name) -> str:
    rated = {p["contributor"]: p for p in (facts.get("pef") or {}).get("data_quality", {}).get("processes", [])
             if p["dqr"] is not None}
    a, b = rated.get(first), rated.get(second)
    if a and b:
        return (f" The data of {name(first)} are rated {a['level']} (DQR {a['dqr']}), those of {name(second)} "
                f"{b['level']} (DQR {b['dqr']}).")
    if a or b:
        who, p = (first, a) if a else (second, b)
        return f" The data of {name(who)} are rated {p['level']} (DQR {p['dqr']})."
    return ""


def _variant_summary(facts, name) -> list:
    variants = facts.get("variants") or []
    if not variants:
        return []
    main = main_category(facts)
    first = next((r for r in contributors_of(facts, main) if r["amount_value"] > 0), None)
    out = []
    if first and all(v["same_main"] for v in variants):
        where = "in the model variant" if len(variants) == 1 else "in every model variant"
        out.append(f"{_say(name(first['contributor']), 'stays', 'stay')} the main contributor to {low(main)} {where}.")
    for v in variants:
        if not v["same_main"] and v["main"]:
            out.append(f"In variant {v['variant']}, the main contributor to {low(main)} becomes "
                       f"{name(v['main']['contributor'])}.")
    known = [v for v in variants if v.get("relevant") and "categories" in v["relevant"]]
    if known and all(not v["relevant"]["added"] and not v["relevant"]["left_out"] for v in known):
        out.append("The most relevant categories are the same in every model variant." if len(known) > 1 else
                   "The most relevant categories are the same in the model variant.")
    return out


def _conclusions(facts, i, name) -> list:
    out = []
    w = i["where"]
    if w:
        share = (f"more than {_g(i['process_threshold_pct'])}% of {low(w['category'])}: {w['together_pct']}%"
                 f"{w['of_what']} ({SOURCES['processes']}).")
        if len(w["processes"]) == 1:
            out.append(f"{_say(name(w['processes'][0]), 'alone gives', 'alone give')} {share}")
        else:
            out.append(f"{_some([name(p) for p in w['processes']])} together give {share}")
    a = i["across"]
    if a:
        each = " each" if len(a["processes"]) > 1 else ""
        where = f"all {a['of']}" if a["count"] == a["of"] else f"{a['count']} of the {a['of']}"
        out.append(f"Improving {_either(name(p) for p in a['processes'])} acts on {where} most relevant "
                   f"categories{each}.")
    b = i["best_scenario"]
    if b:
        if b["change_pct"] is not None and b["change_pct"] < 0:
            out.append(f"Of the scenarios, {b['scenario']} lowers {low(b['category'])} the most, by "
                       f"{abs(b['change_pct'])}%.")
        else:
            out.append(f"No scenario lowers {low(b['category'])}.")
    for t in i["tradeoffs"]:
        down = t["main_change_pct"] < 0
        more = f" and {t['more']} more {'category' if t['more'] == 1 else 'categories'}" if t["more"] else ""
        out.append(f"Scenario {t['scenario']} {'lowers' if down else 'raises'} {low(main_category(facts))} but "
                   f"{'raises' if down else 'lowers'} {low(t['category'])} by {abs(t['change_pct'])}%{more}: "
                   "a trade-off between categories.")
    if i["scenarios_compared"] and not i["tradeoffs"]:
        out.append("No scenario lowers one impact category and raises another.")
    return out


def _product_sentences(facts, i) -> tuple[list, list]:
    solid, conclusions = [], []
    lw = i["lowest"]
    if lw and lw.get("tie"):
        solid.append(f"{lw['lowest']} and {lw['next']} have the same result for {low(lw['category'])}.")
    elif lw:
        solid.append(f"{lw['lowest']} stays the lowest for {low(lw['category'])} unless it rises by more than "
                     f"{lw['rise_pct']}% or {lw['next']} falls by more than {lw['fall_pct']}%.")
    m = facts["categories"]
    differences = lambda rows: listed(f"{low(c['category'])} ({c['difference_pct']}%)" for c in rows)
    if i["close"]:
        solid.append(f"In {len(i['close'])} of the {m} impact categories, the difference between the lowest product "
                     f"and the next one is within the limit for that category: {differences(i['close'])}. In these "
                     "categories, the difference is not significant by these limits.")
    if i["no_limit"]:
        n = len(i["no_limit"])
        solid.append(f"In {n} impact {'category' if n == 1 else 'categories'}, {SOURCES['paper']} give no limit, so "
                     "the difference between the lowest product and the next one is given without a judgement: "
                     f"{differences(i['no_limit'])}.")
    if i["skipped"]:
        n = len(i["skipped"])
        solid.append(f"In {n} {'category' if n == 1 else 'categories'}, the results are zero or negative and are "
                     f"not compared in percent: {listed(low(c) for c in i['skipped'])}.")
    if not i["close"] and i["limited"]:
        solid.append(f"In every {'other ' if i['skipped'] else ''}impact category with a limit, the difference "
                     "between the lowest product and the next one is more than the limit.")
    c = i["product_conclusion"]
    if c:
        clear = {c["lowest"]: "all of them", 0: "none of them"}.get(c["clear_count"], f"{c['clear_count']} of them")
        conclusions.append(f"{c['product']} has the lowest result in {c['lowest']} of the {c['of']} impact "
                           f"categories, in {clear} by more than the limit.")
    if "weighting" in i["iso"]:
        conclusions.append(f"The products are compared with weighted results. {SOURCES['comparisons']}, does not "
                           "allow weighting in a comparison that is disclosed to the public.")
    if "one_category" in i["iso"]:
        conclusions.append("The comparison has one impact category. A comparison that is disclosed to the public "
                           f"needs a sufficiently comprehensive set of impact categories ({SOURCES['comparisons']}).")
    return solid, conclusions


def _check_sentences(facts, c, name) -> list:
    out = []
    found = set()
    if c["zero_categories"]:
        found.add("zero")
        z = c["zero_categories"]
        one = len(z) == 1
        out.append(f"{listed(z)} {'is' if one else 'are'} zero in this export: either the method has no "
                   f"characterisation factors for {'it' if one else 'them'}, or the model has no data for "
                   f"{'it' if one else 'them'}.")
    if c["empty_processes"]:
        found.add("empty")
        e = c["empty_processes"]
        one = len(e) == 1
        out.append(f"{_some([name(n) for n in e])} {'has' if one else 'have'} no result in any impact category: "
                   f"{'its amount or its data' if one else 'their amounts or their data'} may be missing.")
    for key in c["excluded"]:
        found.add("settings")
        out.append(EXCLUDED.get(key, f"The export setting “{key}” is Yes."))
    if c["system_models"]:
        found.add("models")
        parts = [f"{m} ({k} {'process' if k == 1 else 'processes'})" for m, k in c["system_models"].items()]
        out.append(f"The processes come from {len(parts)} ecoinvent system models: {listed(parts)}. Each system "
                   "model has its own allocation rules, so they should not be mixed in one model.")
    quality = {p["contributor"]: p for p in (facts.get("pef") or {}).get("data_quality", {}).get("processes", [])}
    for n in c["weak_data"]:
        found.add("quality")
        p = quality[n]
        out.append(f"{name(n)} is a most relevant process with data rated {p['level']} (DQR {p['dqr']}) and "
                   f"{p['weight_pct']}% of the weight in the data quality of the study.")
    clean = [CHECKS[k] for k in CHECKS if k in c["ran"] and k not in found]
    if clean:
        out.append(f"Checked, with nothing to report: {listed(clean)}.")
    return out


def _limit_sentences(facts, limits) -> list:
    out = []
    if "no_quality" in limits:
        out.append("The data quality of the processes is not rated, so the report cannot say how reliable the "
                   "data are.")
    if "one_method" in limits:
        out.append("The hotspots are not checked with a second impact assessment method.")
    if "no_variants" in limits:
        out.append("No model variant is compared, so the effect of modelling choices, such as allocation or the "
                   "choice of datasets, is not tested.")
    if "scope" in limits:
        out.append(f"The report does not state the {listed(scope_gaps(facts))}, so the results cannot be checked "
                   "against them.")
    return out


# ------------------------------------------------------------------ the author's part

def questions(kind: str, category: str, name: str | None) -> list:
    """The questions for the author: [{"number", "question"}]. name: the main contributor (of a
    study of one product) or the product with the lowest result (of a comparison)."""
    why = " [Annex I, 6.4 (a)]"
    if kind == "products":
        first = ["Do the products have the same functional unit and comparable system boundaries? "
                 "[ISO 14044:2006, 4.2.3.7; Annex II, A.3.2]",
                 (f"Why does {name} have the lowest result for {low(category)}?" if name else
                  f"What explains the results for {low(category)}?") + why, *GENERAL[:1], *GENERAL[2:]]
    else:
        first = [(f"Why {'are' if _plural(name) else 'is'} {name} the main contributor to {low(category)}?" if name
                  else f"What explains the result for {low(category)}?") + why, *GENERAL]
    return [{"number": n, "question": q} for n, q in enumerate(first, start=1)]


def questions_of(facts: dict) -> list:
    main = main_category(facts)
    if facts["kind"] == "products":
        values = _by_category(facts)[main]
        return questions("products", main, values[0][1])
    first = next((r for r in contributors_of(facts, main) if r["amount_value"] > 0), None)
    return questions("contributions", main, facts["labels"].get(first["contributor"]) if first else None)


def read_answers(source) -> dict:
    """{number: answer} from a dictionary ({1: "text"} or {"1": {"question": ..., "answer": ...}})
    or a CSV file with the columns question,answer (the number of the question)."""
    if not source:
        return {}
    if isinstance(source, dict):
        items = [(k, v.get("answer", "") if isinstance(v, dict) else v, "The answers") for k, v in source.items()]
    else:
        with open(source, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        if rows and not {"question", "answer"} <= set(rows[0]):
            raise ValueError(f"{source} needs the columns question, answer")
        items = [(r["question"], r["answer"], f"{source}, line {n}") for n, r in enumerate(rows, start=2)]
    out = {}
    for key, text, where in items:
        try:
            number = int(str(key).strip())
        except ValueError:
            number = 0
        if not 1 <= number <= QUESTIONS:
            raise ValueError(f"{where}: the question must be a number from 1 to {QUESTIONS}, not {key!r}")
        if str(text or "").strip():
            out[number] = str(text).strip()
    return out


def changed_questions(saved: dict, now: list) -> list:
    """Messages for saved answers whose question is not the same any more. The source in brackets
    at the end of a question does not count: answers saved before it was added stay valid."""
    asked = {q["number"]: q["question"] for q in now}
    bare = lambda q: SOURCE_OF_QUESTION.sub("", q)
    out = []
    for key, item in sorted(saved.items(), key=lambda kv: str(kv[0])):
        number = int(key) if str(key).isdigit() else 0
        old = item.get("question", "") if isinstance(item, dict) else ""
        if old and number in asked and bare(old) != bare(asked[number]) and str(item.get("answer", "")).strip():
            out.append(f'The question "{old}" is now "{asked[number]}". Check your answer.')
    return out


def answer_notes(facts: dict) -> list:
    """For the author, outside the report: what the check finds in the answers, and which
    questions are not answered."""
    from .facts import unsupported_numbers
    from .wording import unsupported_wording
    answers = facts["report"].get("answers") or []
    if not answers:
        return ['No question of the interpretation is answered, so the report has no part "The author\'s '
                'interpretation".']
    out = []
    for a in answers:
        numbers = list(dict.fromkeys(unsupported_numbers(a["answer"], facts)))
        if numbers:
            out.append(f"Answer {a['number']} has numbers that are not in the results: {', '.join(numbers)}. This is "
                       "fine for numbers from other studies; check the rest.")
        for phrase, _, reason in unsupported_wording(a["answer"], facts):
            out.append(f'Answer {a["number"]}: "{phrase}": {reason}.')
    missing = [str(q["number"]) for q in questions_of(facts) if q["number"] not in {a["number"] for a in answers}]
    if missing:
        out.append(f"Not answered, so left out of the report: question{'s' if len(missing) > 1 else ''} "
                   f"{listed(missing)}.")
    return out
