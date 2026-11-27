"""Fact sheet of a run, and two checks of a text against it.

facts.json is the only source for any text written about a run, by a person
or by a language model.

- unsupported_numbers() lists every number or date in a text that cannot be
  traced to the fact sheet. Names (categories, processes, units, the method)
  are removed from the text first, and numbers inside names never count as
  support, so "lorry 16-32 t" does not make 16 or 32 a verified number.
- unsupported_claims() is stricter. In each sentence, a number must belong to
  a fact about the categories, processes, groups or scenarios named in that
  same sentence. "Diesel gives 42.4% of acidification" fails if 42.4% is the
  diesel share of climate change. Numbers about the whole run (counts,
  thresholds, clustering scores) are accepted anywhere.
"""
from __future__ import annotations

import math
import re

DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
NUMBER = re.compile(r"(?<![\w.])(\d+(?:,\d{3})+(?![\d,])|\d+(?:[.,]\d+)?)(?!\w)")
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9(«\"'*-])")
NUMERIC_STRING_KEYS = {"single_score", "total", "result"}   # numbers written as text, to keep their format
PARSED_STRING_KEYS = {"warnings"}          # sentences whose numbers are facts
SKIP_NUMBER_KEYS = {"rank"}                # positions in a list, not results

PEF_SOURCE = "Commission Recommendation (EU) 2021/2279, Annex I, section 6.3"
STAGE_SOURCE = "Annex I, Table 27 and section 6.3.5"
DQR_SOURCE = "Annex I, sections 4.6.5.1 and 4.6.5.8"
CLIMATE_SOURCE = "Commission Recommendation (EU) 2021/2279, Annex I, section 4.4.10"
ISO_SOURCE = "ISO 14067:2018, clause 7.2"
CRITERIA = ("TeR", "GeR", "TiR", "P")


def _r(x, digits=1):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return None
    return round(float(x), digits)


def _positional(x: float) -> str:
    """Four significant digits without an exponent (0.0000234, not 2.34e-05)."""
    import numpy as np
    return np.format_float_positional(float(x), precision=4, unique=False, fractional=False,
                                      trim="-")


def _unescape(text: str) -> str:
    """Markdown tables write a bar inside a cell as "\\|"; names keep their "|"."""
    return text.replace("\\|", "|")


def build_facts(exp, top, clusters, change, *, subindicators=(), credits=False,
                comparison=None, contributor=None, method_b=None, group_table=None,
                pef=None, scenarios=None, climate=None, provenance=None) -> dict:
    facts = {
        "method": exp.meta.get("Method", ""),
        "indicator": exp.meta.get("Indicator", ""),
        "product": exp.meta.get("Product", ""),
        "categories": int(exp.contrib.shape[0]),
        "subindicators": list(subindicators),
        "subindicators_count": len(subindicators),
        "contributors": int(exp.contrib.shape[1]),
        "credits": bool(credits),
        "warnings": list(exp.warnings),
        "top": [{"category": r.category, "unit": exp.unit[r.category], "rank": int(r.rank),
                 "contributor": r.contributor, "share_pct": _r(100 * r.share),
                 "share_abs_pct": _r(100 * r.share_abs),
                 "effect_pct": _r(100 * r.share * change, 2)}
                for r in top.itertuples()],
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
            "single_score": _positional(weighted.total.sum()),
            "unit": weighted.unit.iloc[0],
            "category_threshold_pct": 80, "minimum_categories": 3, "process_threshold_pct": 80,
            "categories": [{"category": r.category, "share_pct": _r(r.share_pct),
                            "cumulative_pct": _r(r.cumulative_pct),
                            "most_relevant": bool(r.most_relevant)} for r in cats.itertuples()],
            "most_relevant_categories": list(relevant["category"]),
            "relevant_total_pct": _r(relevant["cumulative_pct"].iloc[-1]),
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
            "parts": [{"subindicator": r.subindicator, "result": _positional(r.result),
                       "share_pct": _r(r.share_pct), "share_abs_pct": _r(r.share_abs_pct),
                       "report_separately": bool(r.report_separately)}
                      for r in climate.itertuples()]}
    if scenarios is not None:
        definitions, table = scenarios
        facts["scenarios"] = [
            {"scenario": name,
             "changes": [{"contributor": c, "change_pct": _r(100 * v)} for c, v in changes.items()],
             "results": [{"category": r.category, "change_pct": _r(r.change_pct)}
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
    facts["provenance"] = dict(provenance or {})
    return facts


# ---------------------------------------------------------------- checks

def _parse(token: str) -> tuple[float, int]:
    if re.fullmatch(r"\d+(?:,\d{3})+", token):
        return float(token.replace(",", "")), 0
    token = token.replace(",", ".")
    return float(token), (len(token.split(".")[1]) if "." in token else 0)


def _numbers_in(text: str) -> list:
    return [_parse(t)[0] for t in NUMBER.findall(DATE.sub(" ", text))]


def _collect(obj, key=None, numbers=None, dates=None, names=None):
    """All numbers (absolute values), ISO dates and names (strings) in the facts."""
    numbers = [] if numbers is None else numbers
    dates = set() if dates is None else dates
    names = set() if names is None else names
    if isinstance(obj, dict):
        for k, v in obj.items():
            names.add(str(k))
            _collect(v, k, numbers, dates, names)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            _collect(v, key, numbers, dates, names)
    elif isinstance(obj, bool) or obj is None:
        pass
    elif isinstance(obj, (int, float)):
        if key not in SKIP_NUMBER_KEYS and not (isinstance(obj, float) and math.isnan(obj)):
            numbers.append(abs(float(obj)))
    elif isinstance(obj, str):
        dates.update(DATE.findall(obj))
        if key in NUMERIC_STRING_KEYS or key in PARSED_STRING_KEYS:
            numbers.extend(_numbers_in(obj))
        if key not in NUMERIC_STRING_KEYS:
            names.add(obj)
    return numbers, dates, names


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


def _matches(fact: float, value: float, decimals: int, strict: bool) -> bool:
    if strict:
        return abs(fact - value) < 1e-9
    half_up = math.floor(fact * 10 ** decimals + 0.5 + 1e-9) / 10 ** decimals
    return abs(round(fact, decimals) - value) < 1e-9 or abs(half_up - value) < 1e-9


def unsupported_numbers(text: str, facts: dict, strict: bool = False) -> list:
    """Numbers and ISO dates in `text` that do not come from `facts`.

    Default: a number is supported when a fact rounds to it at the precision
    written (43.9 supports "44"). strict=True: the number must equal a fact
    exactly, so rounded or approximate numbers are listed for a person to check."""
    numbers, dates, names = _collect(facts)
    text = _unescape(text)
    bad = [d for d in DATE.findall(text) if d not in dates]
    for token in NUMBER.findall(_strip(DATE.sub(" ", text), _patterns(names))):
        value, decimals = _parse(token)
        if not any(_matches(f, value, decimals, strict) for f in numbers):
            bad.append(token)
    return bad


def _values(*xs) -> list:
    return [abs(float(x)) for x in xs
            if isinstance(x, (int, float)) and not isinstance(x, bool) and not math.isnan(x)]


def _claim_facts(facts: dict) -> tuple[list, list]:
    """(names, values) pairs for facts about named things, and the numbers about the whole run."""
    pairs = []

    def add(names, *values):
        names = frozenset(n for n in names if n)
        vals = _values(*values)
        if names and vals:
            pairs.append((names, vals))

    for t in facts.get("top", []):
        add([t.get("category"), t.get("contributor")], t.get("share_pct"), t.get("share_abs_pct"),
            t.get("effect_pct"))
    pef = facts.get("pef") or {}
    for c in pef.get("categories", []):
        add([c["category"]], c["share_pct"], c["cumulative_pct"])
    for p in pef.get("processes", []):
        add([p["category"], p["contributor"]], p["share_abs_pct"], p["cumulative_pct"])
    for r in pef.get("stages", []):
        add([r["category"], r["stage"]], r["share_pct"], r["cumulative_pct"])
    quality = pef.get("data_quality") or {}
    for r in quality.get("processes", []):
        add([r["contributor"]], r["weight_pct"], *(r[c] for c in CRITERIA), r["dqr"])
    climate = facts.get("climate_split") or {}
    if climate:
        add([climate["category"]], *_numbers_in(climate["total"]))
        for part in climate["parts"]:
            add([part["subindicator"]], part["share_pct"], part["share_abs_pct"],
                *_numbers_in(part["result"]))
    who = facts.get("comparison_contributor")
    for r in facts.get("comparison", []):
        add([r["category_a"], who], r["share_a_pct"], r["difference_pp"])
        add([r["category_b"], who], r["share_b_pct"], r["difference_pp"])
    for category, row in (facts.get("groups") or {}).items():
        for group, v in row.items():
            add([category, group], v)
    for s in facts.get("scenarios", []):
        for ch in s["changes"]:
            add([s["scenario"], ch["contributor"]], ch["change_pct"])
        for r in s["results"]:
            add([s["scenario"], r["category"]], r["change_pct"])

    whole = _values(facts.get("categories"), facts.get("subindicators_count"),
                    facts.get("contributors"), (facts.get("sensitivity") or {}).get("change_pct"))
    whole += _collect(facts.get("clusters", {}))[0]
    whole += _collect({"warnings": facts.get("warnings", [])})[0]
    if pef:
        whole += _values(pef.get("category_threshold_pct"), pef.get("minimum_categories"),
                         pef.get("process_threshold_pct"), pef.get("relevant_total_pct"))
        whole += _numbers_in(pef.get("single_score", ""))
        whole += _values(pef.get("stage_threshold_pct"), pef.get("use_stage_limit_pct"))
        study = quality.get("study") or {}
        whole += _values(*(study.get(c) for c in (*CRITERIA, "dqr")))
        whole += _collect({"warnings": pef.get("warnings", [])})[0]
    if climate:
        whole += _values(climate.get("threshold_pct"))
    return pairs, whole


def _aliases(entities) -> dict:
    """Full names, plus the short form before the first comma, brace or bar
    ("Diesel" for "Diesel, burned in building machine {GLO}| market for ...")."""
    out = {}
    for e in entities:
        out.setdefault(e.lower(), set()).add(e)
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
    _, dates, names = _collect(facts)
    entities = set().union(*(p[0] for p in pairs)) if pairs else set()
    aliases = [(_pattern(a), found) for a, found in
               sorted(_aliases(entities).items(), key=lambda kv: len(kv[0]), reverse=True)]
    others = _patterns(names - entities)
    bad = []
    for sentence in _sentences(_unescape(text)):
        bad +=[(d, sentence) for d in DATE.findall(sentence) if d not in dates]
        work, mentioned = DATE.sub(" ", sentence), set()
        for pattern, found in aliases:
            if pattern.search(work):
                mentioned |= found
                work = pattern.sub(" ", work)
        for token in NUMBER.findall(_strip(work, others)):
            value, decimals = _parse(token)
            if any(_matches(f, value, decimals, strict) for f in whole):
                continue
            if any(n <= mentioned and any(_matches(f, value, decimals, strict) for f in vals)
                   for n, vals in pairs):
                continue
            bad.append((token, sentence))
    return bad
