"""When the difference between two results of one impact category is large enough to call.

Humbert S, Rossi V, Margni M, Jolliet O, Loerincik Y (2009). Life cycle assessment of two baby
food packaging alternatives: glass jars vs. plastic pots. Int J Life Cycle Assess 14:95-106,
section 2.4: "any difference lower than 10% is not considered significant for the energy and
global warming scores. The difference needs to be higher than 30% to be significant for
respiratory inorganics or acidification and eutrophication. For the toxicity categories, an
order of magnitude (factor 10) difference is typically required for a difference to be
significant". The paper gives no limit for the other categories.

The paper names the categories of IMPACT 2002+. They are matched with the categories of other
methods by words in the name (LIMITS); the report shows the match in a table.
"""
from __future__ import annotations

SOURCE = "Humbert et al. 2009, section 2.4"
SHORT = "Humbert et al. 2009"
REFERENCE = ("Humbert S, Rossi V, Margni M, Jolliet O, Loerincik Y (2009). Life cycle assessment of two baby food "
             "packaging alternatives: glass jars vs. plastic pots. Int J Life Cycle Assess 14:95-106")

# (words in the category name, name in the paper, limit in percent, factor); the first match counts
LIMITS = (
    (("climate change", "global warming"), "global warming", 10.0, None),
    (("fossil", "energy"), "energy", 10.0, None),
    (("particulate", "respiratory inorganics"), "respiratory inorganics", 30.0, None),
    (("acidification", "acid/nutri"), "acidification", 30.0, None),
    (("eutrophication",), "eutrophication", 30.0, None),
    (("toxicity", "carcinogen"), "toxicity", None, 10.0),
)


def limit(category: str) -> dict | None:
    """{"limit": "10%", "pct": 10.0, "factor": None, "paper": "global warming"}, or None when the
    paper gives no limit for the category."""
    name = category.lower()
    for words, paper, pct, factor in LIMITS:
        if any(w in name for w in words):
            return {"limit": f"{pct:g}%" if pct else f"factor {factor:g}", "pct": pct, "factor": factor,
                    "paper": paper}
    return None


def beyond(reference: float, other: float, category: str) -> bool | None:
    """True when `other` differs from `reference` by more than the limit of the category (a
    percentage of the reference, or a factor between the two). None when the category has no
    limit, or when a percentage of a reference of zero cannot be given."""
    found = limit(category)
    if found is None:
        return None
    if found["factor"]:
        if reference == other:
            return False
        if reference * other <= 0:                      # a zero, or two signs
            return True
        a, b = abs(reference), abs(other)
        return max(a, b) / min(a, b) >= found["factor"]
    if reference == 0:
        return None
    return 100 * abs(other - reference) / abs(reference) > found["pct"]


def table(categories) -> list:
    """The rows of the table of limits for these categories: [{"limit", "limit_pct", "factor", "paper",
    "categories"}], with a last row for the categories without a limit."""
    rows, none = {}, []
    for c in categories:
        found = limit(c)
        if found is None:
            none.append(c)
            continue
        row = rows.setdefault(found["limit"], {"limit": found["limit"], "limit_pct": found["pct"],
                                               "factor": found["factor"], "paper": [], "categories": []})
        if found["paper"] not in row["paper"]:
            row["paper"].append(found["paper"])
        row["categories"].append(c)
    order = sorted(rows.values(), key=lambda r: (r["factor"] is not None, r["limit_pct"] or 0))
    if none:
        order.append({"limit": "no limit", "limit_pct": None, "factor": None, "paper": [], "categories": none})
    return order
