"""Fact sheet of a run, and two checks of a text against it.

facts.json is the only source for any text written about a run, by a person
or by a language model.

- unsupported_numbers() lists every number or date in a text that cannot be
  traced to the fact sheet. Names (categories, processes, units, the method)
  are removed from the text first, and numbers inside names never count as
  support, so "lorry 16-32 t" does not make 16 or 32 a verified number.
  The unit counts: "26.6 kg" needs an amount in kg, not a share of 26.6%.
- unsupported_claims() is stricter. In each sentence, a number must belong to
  a fact about the categories, processes, groups or scenarios named in that
  same sentence. "Diesel gives 42.4% of acidification" fails if 42.4% is the
  diesel share of climate change. Numbers about the whole run (counts,
  thresholds, clustering scores) are accepted anywhere.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

from .contrib import abs_shares, shares
from .names import analysed_amount, clean_product, short_names

DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
NUMBER = re.compile(r"(?<![\w.])(\d+(?:,\d{3})+(?![\d,])|\d+(?:[.,]\d+)?(?:[eE][+-]?\d+)?)(?!\w)")
POWER = re.compile(r"(\d)\s*[×x*·]\s*10\s*(?:\^\s*([+\-−–]?\d+)|([⁺⁻]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+))")
SUPERSCRIPT = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻−–", "0123456789+---")
PERCENT = re.compile(r"\s*(?:%|percent\b|per cent\b|percentage points?\b|pp\b)", re.I)
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9(«\"'*-])")
NUMERIC_STRING_KEYS = {"single_score", "total", "result", "amount", "weighted"}   # numbers as text
PARSED_STRING_KEYS = {"warnings"}          # sentences whose numbers are facts
SKIP_NUMBER_KEYS = {"rank"}                # positions in a list, not results
SKIP_KEYS = {"answers"}                    # the author's own text: never support for a sentence

PEF_SOURCE = "Commission Recommendation (EU) 2021/2279, Annex I, section 6.3"
STAGE_SOURCE = "Annex I, Table 27 and section 6.3.5"
DQR_SOURCE = "Annex I, sections 4.6.5.1 and 4.6.5.8"
CLIMATE_SOURCE = "Commission Recommendation (EU) 2021/2279, Annex I, section 4.4.10"
ISO_SOURCE = "ISO 14067:2018, clause 7.2"
CRITERIA = ("TeR", "GeR", "TiR", "P")


def _r(x, digits=1):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return None
    return round(float(x), digits) + 0.0            # + 0.0 turns -0.0 into 0.0


def _positional(x: float) -> str:
    """Four significant digits without an exponent (0.0000234, not 2.34e-05)."""
    import numpy as np
    return np.format_float_positional(float(x), precision=4, unique=False, fractional=False,
                                      trim="-")


def number_text(x: float) -> str:
    """Four significant digits for a reader: 54.25, 0.005036, 6.963 × 10⁻⁶."""
    x = float(x)
    if x == 0 or not math.isfinite(x):
        return "0" if x == 0 else "n/a"
    if 1e-3 <= abs(x) < 1e6:
        return _positional(x)
    mantissa, exponent = f"{x:.3e}".split("e")
    power = str(int(exponent)).translate(str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻"))
    return f"{float(mantissa):g} × 10{power}"


def _six(x) -> float:
    """Six significant digits, enough for any number a text would quote."""
    return float(f"{float(x):.6g}")


def _unescape(text: str) -> str:
    """Markdown tables write a bar inside a cell as "\\|"; names keep their "|"."""
    return text.replace("\\|", "|")


def build_facts(exp, top, clusters, change, *, subindicators=(), credits=False,
                comparison=None, contributor=None, method_b=None, group_table=None,
                pef=None, scenarios=None, climate=None, provenance=None, report=None,
                notes=None) -> dict:
    labels = short_names(list(exp.contrib.columns), exp.meta.get("Product", ""))
    sh, sh_abs = shares(exp), abs_shares(exp)
    leaders = {}                        # the largest positive contribution: a credit does not lead
    for _, row in exp.contrib.iterrows():
        if row.max() > 0:
            leaders[row.idxmax()] = leaders.get(row.idxmax(), 0) + 1
    facts = {
        "kind": "contributions",
        "report": dict(report or {}),
        "software": exp.meta.get("Software", ""),
        "project": exp.meta.get("Project", ""),
        "export_date": exp.meta.get("Date", ""),
        "method": exp.meta.get("Method", ""),
        "indicator": exp.meta.get("Indicator", ""),
        "product": exp.meta.get("Product", ""),
        "product_name": " + ".join(clean_product(p) for p in exp.meta.get("Product", "").split(" + ")),
        "amount_analysed": analysed_amount(exp.meta.get("Product", "")),
        "settings": {k: v for k, v in exp.meta.items() if k.startswith("Exclude ")},
        "categories": int(exp.contrib.shape[0]),
        "subindicators": list(subindicators),
        "subindicators_count": len(subindicators),
        "contributors": int(exp.contrib.shape[1]),
        "credits": bool(credits),
        "warnings": list(exp.warnings),
        "notes": list(notes or []),
        "labels": labels,
        "results": [{"category": c, "unit": exp.unit[c], "total": number_text(exp.total[c]),
                     "total_value": _six(exp.total[c])} for c in exp.contrib.index],
        "leaders": [{"contributor": c, "categories_led": n}
                    for c, n in sorted(leaders.items(), key=lambda kv: -kv[1])],
        "top": [{"category": r.category, "unit": exp.unit[r.category], "rank": int(r.rank),
                 "contributor": r.contributor,
                 "amount": number_text(exp.contrib.loc[r.category, r.contributor]),
                 "amount_value": _six(exp.contrib.loc[r.category, r.contributor]),
                 "share_pct": _r(100 * r.share),
                 "share_abs_pct": _r(100 * r.share_abs),
                 "effect_pct": _r(100 * r.share * change, 2)}
                for r in top.itertuples()],
        "contributions": [
            {"category": c, "contributor": p, "unit": exp.unit[c],
             "amount": number_text(exp.contrib.loc[c, p]), "amount_value": _six(exp.contrib.loc[c, p]),
             "share_pct": _r(100 * sh.loc[c, p]), "share_abs_pct": _r(100 * sh_abs.loc[c, p])}
            for c in exp.contrib.index for p in exp.contrib.columns if exp.contrib.loc[c, p] != 0],
        "sensitivity": {"change_pct": _r(100 * change)},
        "clusters": {
            "silhouette": clusters.silhouette,
            "groups_chosen": len(set(clusters.labels)),
            "tolerance": clusters.tolerance,
            "scores": [{"groups": int(k), "silhouette": s} for k, s in sorted(clusters.scores.items())],
            "close": [int(k) for k in clusters.close],
            "groups": [{"group": int(g),
                        "categories": list(clusters.labels[clusters.labels == g].index),
                        "drivers": clusters.drivers[g]}
                       for g in sorted(set(clusters.labels))],
        },
    }
    if pef is not None:
        cats, procs, weighted = pef["categories"], pef["processes"], pef["weighted"]
        groups = pef.get("groups")
        relevant = cats[cats["most_relevant"]]
        facts["pef"] = {
            "source": PEF_SOURCE,
            "weighting_source": pef.get("weighting_source", "the weighting export"),
            "single_score": _positional(weighted.total.sum()),
            "single_score_value": _six(weighted.total.sum()),
            "unit": weighted.unit.iloc[0],
            "category_threshold_pct": 80, "minimum_categories": 3, "process_threshold_pct": 80,
            "categories": [{"category": r.category, "weighted": number_text(r.weighted),
                            "weighted_value": _six(r.weighted), "share_pct": _r(r.share_pct),
                            "cumulative_pct": _r(r.cumulative_pct),
                            "most_relevant": bool(r.most_relevant)} for r in cats.itertuples()],
            "most_relevant_categories": list(relevant["category"]),
            "relevant_total_pct": _r(relevant["cumulative_pct"].iloc[-1]),
            "relevant_count": int(len(relevant)),
            "process_counts": [{"contributor": c, "categories_count": n} for c, n in
                               Counter(procs["contributor"]).most_common()],     # ties: first one first
            "processes": [{"category": r.category, "contributor": r.contributor,
                           "share_abs_pct": _r(r.share_abs_pct), "cumulative_pct": _r(r.cumulative_pct),
                           **({"group": groups.get(r.contributor, "other")} if groups else {})}
                          for r in procs.itertuples()],
            "warnings": list(pef["warnings"]),
        }
        if pef.get("stages") is not None:
            facts["pef"].update({
                "stage_source": STAGE_SOURCE, "stage_threshold_pct": 80, "use_stage_limit_pct": 50,
                "stages": [{"category": r.category, "run": r.run, "stage": r.stage,
                            "share_pct": _r(r.share_pct), "cumulative_pct": _r(r.cumulative_pct)}
                           for r in pef["stages"].itertuples()]})
        if pef.get("quality") is not None:
            table, study, not_rated = pef["quality"]
            facts["pef"]["data_quality"] = {
                "source": DQR_SOURCE, "formula": "DQR = (TeR + GeR + TiR + P) / 4",
                "scale": "from 1 (excellent) to 5 (poor)",
                "processes": [{"contributor": r.contributor, "weight_pct": _r(r.weight_pct),
                               **{c: _r(getattr(r, c), 2) for c in CRITERIA},
                               "dqr": _r(r.DQR, 2), "level": r.level}
                              for r in table.itertuples()],
                "not_rated": list(not_rated),
                "study": None if study is None else
                {**{c: _r(study[c], 2) for c in CRITERIA}, "dqr": _r(study["DQR"], 2),
                 "level": study["level"]},
            }
    if climate is not None:
        first = climate.iloc[0]
        facts["climate_split"] = {
            "source": CLIMATE_SOURCE, "iso_source": ISO_SOURCE, "category": first["category"],
            "unit": first["unit"], "total": _positional(first["total"]), "threshold_pct": 5,
            "total_value": _six(first["total"]),
            "parts": [{"subindicator": r.subindicator, "result": number_text(r.result),
                       "result_value": _six(r.result),
                       "share_pct": _r(r.share_pct), "share_abs_pct": _r(r.share_abs_pct),
                       "report_separately": bool(r.report_separately)}
                      for r in climate.itertuples()]}
    if scenarios is not None:
        definitions, table = scenarios
        facts["scenarios"] = [
            {"scenario": name,
             "changes": [{"contributor": c, "change_pct": _r(100 * v)} for c, v in changes.items()],
             "results": [{"category": r.category, "unit": r.unit, "result": number_text(r.result),
                          "result_value": _six(r.result), "change_pct": _r(r.change_pct)}
                         for r in table[table["scenario"] == name].itertuples()]}
            for name, changes in definitions.items()]
    if comparison is not None:
        facts["comparison_contributor"] = contributor
        facts["comparison_method"] = method_b
        facts["comparison"] = [{"category_a": r.category_a, "category_b": r.category_b,
                                "share_a_pct": _r(r.share_a_pct), "share_b_pct": _r(r.share_b_pct),
                                "difference_pp": _r(r.difference_pp)}
                               for r in comparison.itertuples()]
    if group_table is not None:
        facts["groups"] = {cat: {g: _r(100 * v) for g, v in row.items()}
                           for cat, row in group_table.iterrows()}
        facts["group_results"] = [
            {"category": cat, "group": g, "unit": exp.unit[cat],
             "amount": number_text(v * abs(exp.total[cat])), "amount_value": _six(v * abs(exp.total[cat])),
             "share_pct": _r(100 * v)}
            for cat, row in group_table.iterrows() for g, v in row.items() if exp.total[cat] != 0]
    facts["provenance"] = dict(provenance or {})
    return facts


# ---------------------------------------------------------------- checks

@dataclass(frozen=True)
class Fact:
    """A number of the fact sheet. kind: "pct" (a share or a change), "amount" (with a
    unit), "count" (a plain number) or "any" (read from a sentence, so not known)."""
    value: float
    kind: str = "any"
    unit: str = ""


def plain_unit(unit: str) -> str:
    """One spelling for "kg CO2 eq", "kg CO₂-eq", "kg CO2e" and "kg CO2 equivalents"."""
    u = str(unit).translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")).lower()
    u = re.sub(r"[\s\-.]+", " ", u).strip()
    u = re.sub(r"\bequivalents?\b|\bequiv\b", "eq", u)
    return re.sub(r"co2e\b", "co2 eq", u)


def _powers(text: str) -> str:
    """"5.6 × 10⁻⁹" -> "5.6E-9"."""
    return POWER.sub(lambda m: f"{m[1]}E{int((m[2] or m[3]).translate(SUPERSCRIPT))}", text)


def _parse(token: str) -> tuple[float, int]:
    """(value, number of decimals); the decimals of 5.55E-09 are 11."""
    if re.fullmatch(r"\d+(?:,\d{3})+", token):
        return float(token.replace(",", "")), 0
    mantissa, _, exponent = token.replace(",", ".").lower().partition("e")
    decimals = len(mantissa.split(".")[1]) if "." in mantissa else 0
    return float(token.replace(",", ".")), decimals - int(exponent or 0)


def _numbers_in(text: str) -> list:
    return [_parse(t)[0] for t in NUMBER.findall(DATE.sub(" ", _powers(text)))]


def _kind(key: str, parsed_text: bool) -> str:
    if key.endswith(("_pct", "_pp")):
        return "pct"
    if key in NUMERIC_STRING_KEYS or key.endswith("_value"):
        return "amount"
    return "any" if parsed_text else "count"


def _collect(obj, key="", facts=None, dates=None, names=None, units=None, unit=""):
    """All numbers (absolute values), ISO dates, names and units in the fact sheet."""
    facts = [] if facts is None else facts
    dates = set() if dates is None else dates
    names = set() if names is None else names
    units = set() if units is None else units
    if isinstance(obj, dict):
        unit = obj.get("unit") if isinstance(obj.get("unit"), str) else unit
        for k, v in obj.items():
            if k in SKIP_KEYS:
                continue
            names.update([str(k), str(k).replace("_", " ")])
            _collect(v, str(k), facts, dates, names, units, unit)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            _collect(v, key, facts, dates, names, units, unit)
    elif isinstance(obj, bool) or obj is None:
        pass
    elif isinstance(obj, (int, float)):
        if key not in SKIP_NUMBER_KEYS and not (isinstance(obj, float) and math.isnan(obj)):
            facts.append(Fact(abs(float(obj)), _kind(key, False), unit))
    elif isinstance(obj, str):
        dates.update(DATE.findall(obj))
        if key == "unit":
            units.add(obj)
        elif key in NUMERIC_STRING_KEYS or key in PARSED_STRING_KEYS:
            facts.extend(Fact(abs(v), _kind(key, key in PARSED_STRING_KEYS), unit)
                         for v in _numbers_in(obj))
            if key in PARSED_STRING_KEYS:
                names.add(obj)
        else:
            names.update([obj, *_sentences(obj)])
    return facts, dates, names, units


def _pattern(name: str) -> re.Pattern:
    return re.compile(r"(?<!\w)" + re.escape(name) + r"(?!\w)", re.IGNORECASE)


def _patterns(names) -> list:
    """Longest names first, so a long name is removed before a shorter one inside it."""
    return [_pattern(n) for n in sorted((n for n in names if len(n.strip()) >= 2),
                                        key=len, reverse=True)]


def _strip(text: str, patterns: list) -> str:
    for p in patterns:
        text = p.sub(" ", text)
    return text


def _unit_patterns(units) -> list:
    """[(pattern, plain unit)], longest first. The first word alone counts too, so
    "26.6 kg" is read as an amount in kg CO2 eq or any other kg."""
    out = {}
    for unit in units:
        plain = plain_unit(unit)
        words = [re.escape(w) for w in plain.split()]
        if words:
            out[plain] = r"[\s\-.]*".join(words)
            out.setdefault(plain.split()[0], words[0])
    return [(re.compile(r"\s*" + p + r"(?![\w])", re.I), plain)
            for plain, p in sorted(out.items(), key=lambda kv: len(kv[0]), reverse=True)]


def _text_numbers(text: str, units: list) -> list:
    """[(token, Fact, decimals)] for the numbers of a text without its names. A number followed
    by a percent sign is a share; one followed by a unit of the facts is an amount."""
    out, position = [], 0
    while True:
        m = NUMBER.search(text, position)
        if not m:
            return out
        position = m.end()
        value, decimals = _parse(m.group(1))
        kind, unit = "any", ""
        percent = PERCENT.match(text, position)
        if percent:
            kind, position = "pct", percent.end()
        else:
            for pattern, plain in units:
                found = pattern.match(text, position)
                if found:
                    kind, unit, position = "amount", plain, found.end()
                    break
        out.append((m.group(1), Fact(value, kind, unit), decimals))


def _matches(fact: Fact, claim: Fact, decimals: int, strict: bool) -> bool:
    if "any" not in (fact.kind, claim.kind):
        if fact.kind != claim.kind:
            return False
        if claim.kind == "amount" and fact.unit:
            theirs = plain_unit(fact.unit)
            if theirs != claim.unit and theirs.split()[0] != claim.unit:
                return False
    step = 10.0 ** -decimals
    if strict:
        return abs(fact.value - claim.value) < 1e-6 * step
    half_up = math.floor(fact.value / step + 0.5 + 1e-9) * step
    return abs(round(fact.value, decimals) - claim.value) < 1e-6 * step \
        or abs(half_up - claim.value) < 1e-6 * step


def _prepare(text: str) -> str:
    """One spelling for powers of ten and for the small digits of CO₂."""
    return _powers(_unescape(text)).translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))


def unsupported_numbers(text: str, facts: dict, strict: bool = False) -> list:
    """Numbers and ISO dates in `text` that do not come from `facts`.

    Default: a number is supported when a fact rounds to it at the precision
    written (43.9 supports "44"). strict=True: the number must equal a fact
    exactly, so rounded or approximate numbers are listed for a person to check."""
    known, dates, names, units = _collect(facts)
    text = _prepare(text)
    bad = [d for d in DATE.findall(text) if d not in dates]
    work = _strip(DATE.sub(" ", text), _patterns(names - units))
    for token, claim, decimals in _text_numbers(work, _unit_patterns(units)):
        if not any(_matches(f, claim, decimals, strict) for f in known):
            bad.append(token)
    return bad


def _claim_facts(facts: dict) -> tuple[list, list]:
    """(names, facts) pairs for facts about named things, and the numbers about the whole run."""
    pairs = []

    def add(names, row):
        names, found = frozenset(n for n in names if n), _collect(row)[0]
        if names and found:
            pairs.append((names, found))

    for r in facts.get("results", []):
        add([r["category"]], r)
    for t in facts.get("top", []) + facts.get("contributions", []):
        add([t.get("category"), t.get("contributor")], t)
    for r in facts.get("leaders", []):
        add([r["contributor"]], r)
    for r in facts.get("products_results", []):
        add([r["category"], r["product"]], r)
    for r in facts.get("products_lowest", []):
        add([r["product"]], r)
    pef = facts.get("pef") or {}
    for c in pef.get("categories", []):
        add([c["category"]], {**c, "unit": pef.get("unit", "")})
    for p in pef.get("processes", []):
        add([p["category"], p["contributor"]], p)
    for p in pef.get("process_counts", []):
        add([p["contributor"]], p)
    for r in pef.get("stages", []):
        add([r["category"], r["stage"]], r)
    quality = pef.get("data_quality") or {}
    for r in quality.get("processes", []):
        add([r["contributor"]], r)
    climate = facts.get("climate_split") or {}
    if climate:
        unit = climate.get("unit", "")
        add([climate["category"]], {"total": climate["total"], "unit": unit})
        for part in climate["parts"]:
            add([part["subindicator"]], {**part, "unit": unit})
    who = facts.get("comparison_contributor")
    for r in facts.get("comparison", []):
        add([r["category_a"], who], {"a_pct": r["share_a_pct"], "b_pp": r["difference_pp"]})
        add([r["category_b"], who], {"a_pct": r["share_b_pct"], "b_pp": r["difference_pp"]})
    for category, row in (facts.get("groups") or {}).items():
        for group, v in row.items():
            add([category, group], {"share_pct": v})
    for r in facts.get("group_results", []):
        add([r["category"], r["group"]], r)
    for s in facts.get("scenarios", []):
        for ch in s["changes"]:
            add([s["scenario"], ch["contributor"]], ch)
        for r in s["results"]:
            add([s["scenario"], r["category"]], r)
    for v in facts.get("variants", []):
        for r in v["results"]:
            add([v["variant"], r["category"]], r)
        if v["main"]:
            add([v["variant"], v["main"]["category"], v["main"]["contributor"]], v["main"])
        add([v["variant"]], {"changed_count": v["changed_count"]})
    _interpretation_pairs(facts.get("interpretation") or {}, add)

    keep = {k: facts.get(k) for k in ("categories", "subindicators_count", "contributors", "sensitivity",
                                      "clusters", "warnings", "notes", "products_count")}
    interpretation = facts.get("interpretation") or {}
    keep["interpretation"] = {k: interpretation.get(k) for k in ("test_pct", "counts")}
    if pef:
        keep["pef"] = {k: pef.get(k) for k in (
            "category_threshold_pct", "minimum_categories", "process_threshold_pct",
            "relevant_total_pct", "relevant_count", "single_score", "single_score_value", "unit",
            "stage_threshold_pct", "use_stage_limit_pct", "warnings")}
        keep["study"] = {k: v for k, v in (quality.get("study") or {}).items() if k != "level"}
    if climate:
        keep["threshold_pct"] = climate.get("threshold_pct")
    return pairs, _collect(keep)[0]


def _interpretation_pairs(i: dict, add) -> None:
    """The numbers of the Interpretation section, each with the names of its sentence."""
    m = i.get("main")
    if m and "fall_pct" in m:
        add([m["category"], m["first"], m["second"]], {"fall_pct": m["fall_pct"], "rise_pct": m["rise_pct"]})
    for c in i.get("credits", []):
        add([c["category"], c["contributor"]], {"effect_pct": c["effect_pct"]})
    e = i.get("pef_end")
    if e:
        add([e["last"]], {"before_pct": e["before_pct"]})
        add([e["next"]], {"rise_pct": e["rise_pct"]})
    w = i.get("where")
    if w:
        add([w["category"]] + ([] if w["spread"] else w["processes"]), {"together_pct": w["together_pct"]})
    lw = i.get("lowest")
    if lw and "rise_pct" in lw:
        add([lw["category"], lw["lowest"], lw["next"]], {"rise_pct": lw["rise_pct"], "fall_pct": lw["fall_pct"]})
    for c in i.get("close", []):
        add([c["category"]], {"difference_pct": c["difference_pct"]})
    c = i.get("product_conclusion")
    if c:
        add([c["product"]], {"clear_count": c["clear_count"]})


def _aliases(entities, labels: dict | None = None) -> dict:
    """Full names, plus the short name of the report and the short form before the first
    comma, brace or bar ("Diesel" for "Diesel, burned in building machine {GLO}| ...")."""
    out = {}
    for e in entities:
        out.setdefault(e.lower(), set()).add(e)
        if labels and e in labels:
            out.setdefault(labels[e].lower(), set()).add(e)
        short = re.split(r",| \{|\|", e)[0].strip().lower()
        if len(short) >= 3 and short != e.lower():
            out.setdefault(short, set()).add(e)
    return out


def _sentences(text: str) -> list:
    """Table rows stay whole (a unit such as "disease inc." ends with a full stop);
    other lines are split into sentences."""
    out = []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("|"):
            out.append(line)
        elif line:
            out += [s.strip() for s in SENTENCE.split(line) if s.strip()]
    return out


def unsupported_claims(text: str, facts: dict, strict: bool = False) -> list:
    """(number, sentence) for every number that is not a fact about the things
    named in its sentence, and not a number about the whole run."""
    pairs, whole = _claim_facts(facts)
    _, dates, names, units = _collect(facts)
    entities = set().union(*(p[0] for p in pairs)) if pairs else set()
    known = _aliases(entities, facts.get("labels"))
    aliases = [(_pattern(a), known[a]) for a in sorted(known, key=len, reverse=True)]
    # numbers inside a name are no claims: "Waste treatment, BREF 2018, at plant"
    all_names, unit_patterns = _patterns((names - units) | set(known)), _unit_patterns(units)
    bad = []
    for sentence in _sentences(_prepare(text)):
        bad += [(d, sentence) for d in DATE.findall(sentence) if d not in dates]
        text_only = DATE.sub(" ", sentence)
        work, mentioned = sentence, set()               # a name may hold a date: "Plant 2026-11-24"
        for pattern, found in aliases:
            if pattern.search(work):
                mentioned |= found
                work = pattern.sub(" ", work)
        for token, claim, decimals in _text_numbers(_strip(text_only, all_names), unit_patterns):
            if any(_matches(f, claim, decimals, strict) for f in whole):
                continue
            if any(n <= mentioned and any(_matches(f, claim, decimals, strict) for f in found)
                   for n, found in pairs):
                continue
            bad.append((token, sentence))
    return bad
