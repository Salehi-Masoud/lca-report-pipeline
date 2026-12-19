"""Short names for charts and sentences.

"Diesel, burned in building machine {GLO}| market for ... | Cut-off, U" becomes
"Diesel". A name keeps as many of its parts as it needs to stay different from
the others; then its location is added; then a number. The full names stay in
the tables and in the annex of the report.
"""
from __future__ import annotations

import re

DIRECT = "Direct emissions"
PROJECT = re.compile(r"\s*\(of project .*\)\s*$")
AMOUNT = re.compile(r"^(\d[\d.,]*(?:[eE][+-]?\d+)?\s+\S+)\s+(?=\S)")
LOCATION = re.compile(r"\{([^}]*)\}")
REPEATED = re.compile(r" \((\d+)\)$")


def clean_product(text: str) -> str:
    """"1 ton Chair, at plant (of project X)" -> "Chair, at plant"."""
    return AMOUNT.sub("", PROJECT.sub("", text or "").strip()).strip()


def analysed_amount(text: str) -> str:
    """"1 ton Chair, at plant (of project X)" -> "1 ton"."""
    found = AMOUNT.match(PROJECT.sub("", text or "").strip())
    return found.group(1) if found else ""


def unique(names: list) -> list:
    """The names with a number where one is already used: Oil, Oil -> Oil, Oil (2). A name
    can have such a number already, when files are joined: Oil, Oil (2), Oil (2) -> ..., Oil (3)."""
    out, used = [], set()
    for name in names:
        base, n = REPEATED.sub("", name), 2
        while name in used:
            name, n = f"{base} ({n})", n + 1
        used.add(name)
        out.append(name)
    return out


def analysed_processes(names: list, product: str) -> list:
    """The columns of the analysed process itself: one for each file that was added."""
    products = {clean_product(p) for p in (product or "").split(" + ")}
    return [n for n in names if REPEATED.sub("", n) in products]


def short_names(names: list, product: str) -> dict:
    """{full name: short name}. The column of the analysed process itself holds its own
    emissions and resource use, so it is called "Direct emissions"."""
    base = {n: REPEATED.sub("", n) for n in names}
    direct = set(analysed_processes(names, product))
    parts = {b: [x.strip() for x in re.split(r"[{|]", b)[0].split(",") if x.strip()] or [b]
             for b in set(base.values())}
    used = {b: 1 for b in parts}

    def label(b):
        return ", ".join(parts[b][:used[b]])

    plain = sorted({base[n] for n in names if n not in direct})
    while True:
        groups = {}
        for b in plain:
            groups.setdefault(label(b).lower(), []).append(b)
        longer = [b for g in groups.values() if len(g) > 1 for b in g if used[b] < len(parts[b])]
        if not longer:
            break
        for b in longer:
            used[b] += 1
    final = {b: label(b) for b in plain}
    for group in groups.values():
        places = {b: (LOCATION.search(b) or [None, ""])[1] for b in group}
        if len(group) > 1 and len(set(places.values())) > 1:
            for b in group:
                if places[b]:
                    final[b] += f" ({places[b]})"
    return dict(zip(names, unique([DIRECT if n in direct else final[base[n]] for n in names])))
