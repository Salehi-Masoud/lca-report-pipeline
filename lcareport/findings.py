"""Key findings in sentences. Every sentence is built by a fixed rule from facts.json,
so it passes the same claim check as a text written by a person or a language model."""
from __future__ import annotations

MAIN = ("climate change", "global warming")


def main_category(facts: dict) -> str:
    """The category shown in detail: climate change, or the first one with a result."""
    rows = facts.get("contributions") or facts.get("products_results")
    names = list(dict.fromkeys(r["category"] for r in rows if r["amount_value"]))
    return next((n for n in names if n.lower().startswith(MAIN)), names[0])


def low(name: str) -> str:
    """"Climate change" inside a sentence: "climate change"."""
    return name if len(name) < 2 or name[1].isupper() else name[0].lower() + name[1:]


def listed(items) -> str:
    """"a, b and c"; with semicolons when an item has a comma."""
    items = list(items)
    if len(items) < 2:
        return "".join(items)
    if len(items) > 2 and any("," in i for i in items):
        return "; ".join(items[:-1]) + "; and " + items[-1]
    return ", ".join(items[:-1]) + " and " + items[-1]


def contributors_of(facts: dict, category: str) -> list:
    """Contributions to a category, largest first."""
    rows = [r for r in facts["contributions"] if r["category"] == category]
    return sorted(rows, key=lambda r: -abs(r["amount_value"]))


def share_basis(rows: list) -> tuple[str, str]:
    """(key of the share, text after it). Large credits make the total small or negative. A share
    of it can then be above 100%, so the share of the sum of absolute values is given instead."""
    if any(r["share_pct"] is None or abs(r["share_pct"]) > 100 for r in rows):
        return "share_abs_pct", " of the sum of absolute values"
    return "share_pct", ""


def _verb(label: str, one: str, many: str) -> str:
    """"Diesel is", but "Direct emissions are"."""
    return f"{label} {many if label.startswith('Direct emissions') else one}"


def main_contributors(facts: dict, category: str) -> list:
    label = facts["labels"]
    rows = contributors_of(facts, category)
    key, of_what = share_basis(rows)
    plus = [r for r in rows if r["amount_value"] > 0]
    minus = [r for r in rows if r["amount_value"] < 0]
    out = []
    if plus:
        first, others = plus[0], [r for r in plus[1:3] if r["share_abs_pct"] >= 5]
        text = (f"{_verb(label[first['contributor']], 'is', 'are')} the main contributor to {low(category)}, with "
                f"{first['amount']} {first['unit']} ({first[key]}%{of_what})")
        if others:
            text += ", followed by " + listed(f"{label[r['contributor']]} ({r[key]}%)" for r in others)
        out.append(text + ".")
    if minus and minus[0]["share_abs_pct"] >= 1:
        r = minus[0]
        out.append(f"Credits reduce {low(category)}: the largest is {label[r['contributor']]}, with "
                   f"{r['amount']} {r['unit']} ({r[key]}%{of_what}).")
    return out


def leader(facts: dict) -> str | None:
    if not facts["leaders"] or facts["categories"] < 3:
        return None
    first, m = facts["leaders"][0], facts["categories"]
    n = first["categories_led"]
    if n < 2:
        return None
    return (f"{_verb(facts['labels'][first['contributor']], 'gives', 'give')} the largest contribution in "
            + (f"all {m} impact categories." if n == m else f"{n} of the {m} impact categories."))


def pef(facts: dict) -> list:
    p = facts.get("pef")
    if not p:
        return []
    out = [f"The most relevant impact categories are "
           f"{listed(low(c) for c in p['most_relevant_categories'])}.",
           f"Together they give {p['relevant_total_pct']}% of the single score "
           f"({p['single_score']} {p['unit']})."]
    if p["process_counts"]:
        first = p["process_counts"][0]
        n, m = first["categories_count"], p["relevant_count"]
        out.append(f"{_verb(facts['labels'][first['contributor']], 'is', 'are')} a most relevant process in "
                   + (f"all {m} of these categories." if n == m else f"{n} of these {m} categories."))
    return out


def _odd(r: dict) -> bool:
    """Large credits: a share of the total says little."""
    return r["share_pct"] is None or abs(r["share_pct"]) > 100


def groups(facts: dict, category: str) -> str | None:
    rows = [r for r in facts.get("group_results", []) if r["category"] == category]
    if len(rows) < 2:
        return None
    rows.sort(key=lambda r: -abs(r["amount_value"]))
    odd = any(map(_odd, rows))
    return (f"By group, {low(category)} comes from "
            + listed(f"{r['group']} (" + (f"{r['amount']} {r['unit']})" if odd else f"{r['share_pct']}%)")
                     for r in rows) + ".")


def group_ranges(facts: dict) -> list:
    """The lowest and highest share of each group over the categories."""
    rows = facts.get("group_results", [])
    names = list(dict.fromkeys(r["group"] for r in rows))
    if len(names) < 2 or facts["categories"] < 3 or any(map(_odd, rows)):
        return []
    out = []
    for name in names:
        own = sorted((r for r in rows if r["group"] == name), key=lambda r: r["share_pct"])
        a, b = own[0], own[-1]
        out.append(f"The share of {name} goes from {a['share_pct']}% in {low(a['category'])} to "
                   f"{b['share_pct']}% in {low(b['category'])}.")
    return out


def scenario(facts: dict, s: dict, category: str, widest: bool = False) -> str:
    total = next(r for r in facts["results"] if r["category"] == category)
    r = next(r for r in s["results"] if r["category"] == category)
    change = r["change_pct"]
    text = f"Scenario {s['scenario']}: {low(category)} "
    if change:
        # a total close to zero gives huge percentages; then the two results say more
        by = f" by {abs(change)}%," if abs(change) <= 1000 else ""
        text += (f"{'falls' if change < 0 else 'rises'}{by} from {total['total']} to "
                 f"{r['result']} {r['unit']}")
    else:
        text += "hardly changes"
    if widest:
        most = max((x for x in s["results"] if x["change_pct"] is not None),
                   key=lambda x: abs(x["change_pct"]), default=None)
        if most and most["category"] != category and most["change_pct"]:
            text += (f". In scenario {s['scenario']}, the largest change is {most['change_pct']}%, in "
                     f"{low(most['category'])}")
    return text + "."


def comparison(facts: dict) -> str | None:
    rows = [r for r in facts.get("comparison", []) if r["difference_pp"] is not None]
    if not rows:
        return None
    r = max(rows, key=lambda x: abs(x["difference_pp"]))
    who = facts["labels"].get(facts["comparison_contributor"], facts["comparison_contributor"])
    if abs(r["difference_pp"]) < 10:
        return (f"The share of {who} hardly depends on the method: the two methods differ by "
                f"{abs(r['difference_pp'])} percentage points at most, in {low(r['category_a'])}.")
    return (f"The share of {who} depends on the method: it is {r['share_a_pct']}% of "
            f"{low(r['category_a'])} in this method, but {r['share_b_pct']}% of "
            f"{low(r['category_b'])} in the other one.")


def key_findings(facts: dict) -> list:
    """Short paragraphs (lists of sentences) for the summary."""
    if facts["kind"] == "products":
        return product_findings(facts)
    main = main_category(facts)
    out = [main_contributors(facts, main)]
    out += [[leader(facts)], pef(facts), [groups(facts, main)]]
    out += [[scenario(facts, s, main)] for s in facts.get("scenarios", [])[:3]]
    out.append([comparison(facts)])
    return [p for p in out if p and p[0]]


def product_findings(facts: dict) -> list:
    main = main_category(facts)
    rows = sorted((r for r in facts["products_results"] if r["category"] == main),
                  key=lambda r: r["amount_value"])
    out = [[f"{rows[0]['product']} has the lowest result for {low(main)}, "
            f"{rows[0]['amount']} {rows[0]['unit']}; {rows[-1]['product']} has the highest, "
            f"{rows[-1]['amount']} {rows[-1]['unit']}."]]
    m = facts["categories"]
    best = sorted(facts["products_lowest"], key=lambda r: -r["categories_lowest"])
    never_beaten = [r for r in best if r["categories_lowest_or_equal"] == m]
    if best[0]["categories_lowest"] == m:
        out.append([f"{best[0]['product']} has the lowest result in all {m} impact categories."])
    elif never_beaten:
        out.append([f"{r['product']} has the lowest result, alone or shared with another product, in "
                    f"all {m} impact categories." for r in never_beaten])
    else:
        leading = [r for r in best if r["categories_lowest"]]
        if leading:
            out.append([f"{leading[0]['product']} has the lowest result in "
                        f"{leading[0]['categories_lowest']} of the {m} impact categories"
                        + "".join(f", {r['product']} in {r['categories_lowest']}" for r in leading[1:])
                        + "."])
        out.append(["No product is the lowest in every category, so the choice between them "
                    "involves a trade-off."])
    return [p for p in out if p]
