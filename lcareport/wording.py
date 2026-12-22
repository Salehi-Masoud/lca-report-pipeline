"""Check the words of a text against facts.json, not only its numbers.

A sentence can be wrong without a wrong number: "Diesel is the main
contributor to water use", "less diesel increases water use", "land use is a
most relevant category". unsupported_wording() finds these claims when the
sentence names the processes, categories or scenarios they are about:

- rank words: main, largest, biggest, dominant, leading, primary, principal,
  greatest or top contributor (also source, driver, hotspot, share, process);
  "second largest", "third largest"; "one of the main contributors";
- "more than half", "over half", "majority", "most of"; "less than half";
- direction of a scenario result: increases, rises, higher ... against
  reduces, lowers, falls, cuts ...;
- "the most relevant category", "most relevant categories", "most relevant
  process", against the PEF results.

A sentence that names a model variant is checked against the results of that
variant. Sentences with a negation (not, no, never, ...) are not checked, and
neither are sentences that do not name what the claim is about. A person still
reads the text.
"""
from __future__ import annotations

import re

from .facts import _aliases, _pattern, _sentences, _unescape

NEGATION = re.compile(r"\b(not|no|never|neither|nor|without)\b|n't", re.I)
ONE_OF = re.compile(r"\bone of the (main|largest|biggest|leading|top|major|principal)\b", re.I)
SECOND = re.compile(r"\bsecond[- ](largest|biggest|main|most important)\b", re.I)
THIRD = re.compile(r"\bthird[- ](largest|biggest|main|most important)\b", re.I)
FIRST = re.compile(r"\b(main|largest|biggest|dominant|leading|primary|principal|greatest|top)\s+"
                   r"(contributors?|contributions?|sources?|drivers?|hotspots?|shares?|process(es)?)\b",
                   re.I)
MORE_HALF = re.compile(r"\b(more than|over|above) half\b|\bmajority\b|\bmost of\b", re.I)
LESS_HALF = re.compile(r"\b(less than|under|below) half\b", re.I)
UP = re.compile(r"\b(increase[sd]?|increasing|rise[sn]?|rising|rose|grows?|grew|grown|higher|"
                r"raises?|raised|worsens?|worsened)\b", re.I)
DOWN = re.compile(r"\b(decrease[sd]?|decreasing|reduce[sd]?|reducing|reductions?|lowers?|lowered|"
                  r"lowering|falls?|fell|drops?|dropped|cuts?|less(?! than)|savings?|saves?|saved|"
                  r"declines?|declined)\b", re.I)
THE_MOST_RELEVANT = re.compile(r"\bthe most[- ]relevant (impact )?category\b", re.I)
MOST_RELEVANT = re.compile(r"\bmost[- ]relevant (impact )?categor(y|ies)\b", re.I)
MOST_RELEVANT_PROCESS = re.compile(r"\bmost[- ]relevant process(es)?\b", re.I)


def _short(name: str) -> str:
    return re.split(r",| \{|\|", name)[0].strip()


def _names(names) -> str:
    return " or ".join(sorted(_short(n) for n in names))


def _blank(text: str, match: re.Match) -> str:
    return text[:match.start()] + " " * (match.end() - match.start()) + text[match.end():]


class _Facts:
    def __init__(self, facts: dict):
        top = facts.get("top", [])
        pef = facts.get("pef") or {}
        scenarios = facts.get("scenarios", [])
        self.by_rank = {(t["category"], t["rank"]): {t["contributor"]} for t in top}
        # With credits, the largest contribution by size can be negative; "the main
        # contributor" then usually means the largest positive one. Both are accepted.
        positive = {}
        for t in top:
            size = t.get("amount_value", t.get("share_pct")) or 0
            if size > 0:
                positive.setdefault(t["category"], []).append((size, t))
        for category, items in positive.items():
            items = [t for _, t in sorted(items, key=lambda x: -x[0])]
            for k, t in enumerate(items, start=1):
                self.by_rank.setdefault((category, k), set()).add(t["contributor"])
        self.ranked = {}
        for t in top:
            self.ranked.setdefault(t["category"], set()).add(t["contributor"])
        self.share = {(t["category"], t["contributor"]): t.get("share_pct") for t in top}
        self.most_relevant = list(pef.get("most_relevant_categories", []))
        self.relevant_processes = {(p["category"], p["contributor"]) for p in pef.get("processes", [])}
        variants = facts.get("variants", [])
        self.result = {(s["scenario"], r["category"]): r["change_pct"]
                       for s in scenarios for r in s["results"]}
        self.result.update({(v["variant"], r["category"]): r["change_pct"] for v in variants for r in v["results"]})
        self.variant_main = {(v["variant"], v["main"]["category"]): v["main"]["contributor"]
                             for v in variants if v["main"]}
        self.variant_relevant = {v["variant"]: v["relevant"]["categories"] for v in variants
                                 if (v.get("relevant") or {}).get("categories") is not None}
        self.variants = {v["variant"] for v in variants}
        self.categories = ({t["category"] for t in top}
                           | {c["category"] for c in pef.get("categories", [])}
                           | {c for _, c in self.result})
        self.contributors = ({t["contributor"] for t in top}
                             | {p["contributor"] for p in pef.get("processes", [])}
                             | {ch["contributor"] for s in scenarios for ch in s["changes"]}
                             | set(self.variant_main.values()))
        self.scenarios = {s["scenario"] for s in scenarios} | self.variants


def unsupported_wording(text: str, facts: dict) -> list:
    """(phrase, sentence, reason) for every checked claim that the facts do not support."""
    f = _Facts(facts)
    entities = f.categories | f.contributors | f.scenarios
    aliases = [(_pattern(a), found) for a, found in
               sorted(_aliases(entities, facts.get("labels")).items(),
                      key=lambda kv: len(kv[0]), reverse=True)]
    bad = []
    for sentence in _sentences(_unescape(text)):
        work, mentioned = sentence, set()
        for pattern, found in aliases:
            if pattern.search(work):
                mentioned |= found
                work = pattern.sub(" ", work)
        cats = sorted(mentioned & f.categories)
        who = mentioned & f.contributors
        scen = sorted(mentioned & f.scenarios)
        variants = mentioned & f.variants
        if not mentioned or NEGATION.search(work):
            continue

        def flag(match, reason):
            bad.append((match.group(0), sentence, reason))

        if who and variants:                     # only the main contributor of a variant is known
            for m in FIRST.finditer(work):
                for c in cats:
                    expected = {f.variant_main[(v, c)] for v in variants if (v, c) in f.variant_main}
                    if expected and not expected & who:
                        flag(m, f"the largest contributor to {c} in this variant is {_names(expected)}")
        elif who:
            for m in ONE_OF.finditer(work):
                for c in cats:
                    if c in f.ranked and not who & f.ranked[c]:
                        flag(m, f"none of the named processes is among the main contributors "
                                f"listed for {c}")
                work = _blank(work, m)
            for rank, pattern in ((2, SECOND), (3, THIRD)):
                for m in pattern.finditer(work):
                    for c in cats:
                        expected = f.by_rank.get((c, rank))
                        if expected and not expected & who:
                            flag(m, f"number {rank} for {c} is {_names(expected)}")
                    work = _blank(work, m)
            for m in FIRST.finditer(work):
                for c in cats:
                    expected = f.by_rank.get((c, 1))
                    if expected and not expected & who:
                        flag(m, f"the largest contributor to {c} is {_names(expected)}")
            if len(who) == 1:
                (x,) = who
                for pattern, more in ((MORE_HALF, True), (LESS_HALF, False)):
                    for m in pattern.finditer(work):
                        for c in cats:
                            share = f.share.get((c, x))
                            if share is None:
                                if more and c in f.ranked:
                                    flag(m, f"{_short(x)} is not among the main contributors to {c}")
                            elif (share <= 50) if more else (share >= 50):
                                flag(m, f"{_short(x)} gives {share}% of {c}")

        if scen and cats:
            up, down = UP.search(work), DOWN.search(work)
            if bool(up) != bool(down):
                m = up or down
                for s in scen:
                    for c in cats:
                        change = f.result.get((s, c))
                        if change is not None and ((up and change <= 0) or (down and change >= 0)):
                            flag(m, f"the scenario {s} changes {c} by {change}%")

        if variants:
            # a sentence about a variant can name a category that it gains or loses
            known = [f.variant_relevant[v] for v in variants if v in f.variant_relevant]
            for m in MOST_RELEVANT.finditer(work):
                for c in cats:
                    if known and not any(c in k for k in known) and c not in f.most_relevant:
                        flag(m, f"{c} is not a most relevant category in this variant or in the model")
        elif f.most_relevant:
            m = THE_MOST_RELEVANT.search(work)
            if m:
                if cats and f.most_relevant[0] not in cats:
                    flag(m, f"the most relevant category is {f.most_relevant[0]}")
                work = _blank(work, m)
            for m in MOST_RELEVANT.finditer(work):
                for c in cats:
                    if c not in f.most_relevant:
                        flag(m, f"{c} is not a most relevant category")
            for m in MOST_RELEVANT_PROCESS.finditer(work):
                for x in who:
                    pairs = [(c, x) for c in cats] if cats else [(c, x) for c in f.most_relevant]
                    if not any(p in f.relevant_processes for p in pairs):
                        flag(m, f"{_short(x)} is not a most relevant process"
                                + (f" for {', '.join(cats)}" if cats else ""))
    return bad
