"""The report as a list of blocks, built only from facts.json.

report.py writes the blocks as Markdown, render_html.py as a web page, render_pdf.py as a
PDF file and render_docx.py as a Word file. All formats have the same content.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import findings as say
from . import interpretation as interp
from . import sections
from . import variants as model_variants
from .findings import low, main_category

BLUE, RED, GREY, PALE = "#257de0", "#ec4647", "#8a8a8a", "#a9c9ef"
SERIES = ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2")
OTHER, OTHER_CREDITS = "Other processes", "Other credits"


@dataclass
class Heading:
    text: str
    level: int = 2


@dataclass
class Paragraph:
    text: str
    style: str = ""                    # "", "note", "reason" (a note kept with its heading), "warning", "question"


@dataclass
class Bullets:
    items: list


@dataclass
class Tiles:
    items: list                        # (label, value, note)


@dataclass
class KeyValues:
    rows: list                         # (label, value); an empty label continues the row above


@dataclass
class Table:
    head: list
    rows: list
    caption: str = ""
    right: tuple = ()                  # columns with numbers
    shade: tuple = ()                  # columns shaded by the sign and size of their number
    merge: bool = False                # show a first cell that repeats only once
    series: str = "Scenario"           # for Markdown: what the shaded columns are
    plain: "Table | None" = None       # for Markdown: every row names what its numbers belong to


@dataclass
class Series:
    name: str
    values: list
    colour: str = BLUE


@dataclass
class Chart:
    kind: str                          # "stacked", "bars" or "grouped"
    title: str
    rows: list                         # row labels
    series: list
    unit: str
    side: list = field(default_factory=list)      # a text at the right of each row
    side_title: str = ""
    colours: list = field(default_factory=list)   # one colour per row ("bars" only)
    rule_after: tuple | None = None    # (row, text): a line below this row
    caption: str = ""


def groups(t: Table) -> list:
    """The rows of a table, split where the first cell changes (merge), or all together."""
    out = []
    for r in t.rows:
        if not out or (t.merge and r[0] != out[-1][0][0]):
            out.append([])
        out[-1].append(r)
    return out


def build(facts: dict) -> list:
    return _products(facts) if facts["kind"] == "products" else _contributions(facts)


def _pct(x) -> str:
    return "n/a" if x is None else f"{x}%"


def _change(x) -> str:
    return ("+" if (x or 0) > 0 else "") + _pct(x)


def _names(facts):
    labels = facts.get("labels", {})
    return lambda name: labels.get(name, name)


# ------------------------------------------------------------------ shared parts

def _front(facts: dict, subject: list) -> list:
    r = facts["report"]
    rows = subject + [("Method", facts["method"]), ("Author", r.get("author", "")),
                      ("Date", r.get("created", ""))]
    return [Heading(r.get("title") or "LCA results report", 1),
            KeyValues([(k, v) for k, v in rows if v])]


def _scope(facts: dict) -> list:
    """What the author wrote: (label, text) pairs, or texts without a label."""
    rows = facts["report"].get("scope") or []
    first = next((i for i, (label, _) in enumerate(rows) if label), len(rows))
    out = [Paragraph(text) for _, text in rows[:first]]
    if rows[first:]:
        out.append(KeyValues([tuple(r) for r in rows[first:]]))
    return [Heading("Goal and scope")] + out if out else []


def missing_scope(facts: dict) -> str | None:
    """A hint for the author, outside the report: what the export cannot give."""
    missing = interp.scope_gaps(facts)
    if not missing:
        return None
    return (f"The report has no {say.listed(missing).replace(' and ', ' or ')}. The export does not hold "
            "this, so add it for a complete LCA report.")


def _warnings(facts: dict) -> list:
    found = facts["warnings"] + facts.get("pef", {}).get("warnings", [])
    return [Paragraph(w, "warning") for w in found]


def _interpretation(f: dict) -> list:
    """The evaluation and the conclusions by fixed rules, and the answers of the author."""
    if "interpretation" not in f:
        return []
    i = f["interpretation"]
    said = interp.sentences(f)
    note = "The first parts are written by fixed rules from the results."
    if i.get("credits"):
        note += (f" The {i['test_pct']:g}% change used below is the test change of this report, not a limit from a "
                 "standard.")
    out = [Heading("Interpretation"), Paragraph(note, "note")]
    if f["kind"] == "products" and i.get("significance"):
        out.append(_limits(f))
    if said["solid"]:
        out += [Heading("How solid the main findings are", 3),
                _why(f, "solid_products" if f["kind"] == "products" else "solid"), Bullets(said["solid"])]
    out += [Heading("Completeness and consistency", 3), _why(f, "checks"), Bullets(said["checks"])]
    out += [Heading("Conclusions and limits", 3), _why(f, "conclusions")] + (
        [Bullets(said["conclusions"])] if said["conclusions"] else [])
    if said["limits"]:
        out += [Paragraph("Limits of this study:"), Bullets(said["limits"])]
    else:
        out.append(Paragraph("The rules find no further limit of this study in its inputs. The general limits are "
                             "in “Method notes and limits”."))
    answers = f["report"].get("answers") or []
    if answers:
        author = f["report"].get("author") or "the author"
        out += [Heading("The author's interpretation", 3), _why(f, "author"),
                Paragraph(f"Written by {author}.", "note")]
        for a in answers:
            out.append(Paragraph(a["question"], "question"))
            out += [Paragraph(" ".join(part.split())) for part in re.split(r"\n\s*\n", a["answer"]) if part.strip()]
    return out


def _why(f: dict, key: str, source: str | None = None) -> Paragraph:
    """The line under a heading: why the section is in the report, with its source."""
    return Paragraph(sections.why(f, key, source), "reason")


def _uses_limits(f: dict) -> bool:
    """The report shows the limits of Humbert et al. 2009 (products, or model variants)."""
    return bool(f.get("interpretation", {}).get("significance")) and (
        f["kind"] == "products" or bool(f.get("variants")))


def _limits(f: dict) -> Table:
    """The limits of a difference between two results, for the categories of this study."""
    i = f["interpretation"]
    return Table(["Limit", "In the paper", "Impact categories"],
                 [[r["limit"][0].upper() + r["limit"][1:], "; ".join(r["paper"]) or "not covered",
                   "; ".join(r["categories"])] for r in i["significance"]],
                 f"Limits for a difference between two results of one impact category, from "
                 f"{i['sources']['differences']}. The paper uses other names for the categories; the match is by "
                 "words in the name.")


def _variants(f: dict) -> list:
    variants = f.get("variants") or []
    if not variants:
        return []
    out = [Heading("Model variants"), _why(f, "variants"),
           Paragraph("Each model variant is the same model with another modelling choice, calculated and exported "
                     "from SimaPro. A change counts when it is more than the limit of its impact category in the "
                     "table below.")]
    if f.get("interpretation", {}).get("significance"):
        out.append(_limits(f))
    out.append(Bullets([b for v in variants for b in model_variants.bullets(f, v)]))
    n = len(variants)
    if n <= 5:
        rows = [[r["category"]] + [_change(v["results"][i]["change_pct"]) for v in variants]
                for i, r in enumerate(f["results"])]
        out.append(Table(["Impact category"] + [v["variant"] for v in variants], rows,
                         "Change of every impact category in each model variant, compared with the model. Blue is "
                         "lower, red is higher.", right=tuple(range(1, n + 1)), shade=tuple(range(1, n + 1)),
                         series="Variant"))
    return out


def _made_by_rules(facts: dict) -> str:
    if facts["report"].get("answers"):
        return ("All sentences in this report are written by fixed rules from the results, except the part “The "
                "author's interpretation”.")
    return ("All sentences in this report are written by fixed rules from the results. The interpretation for the "
            "decision at hand is the task of the author.")


def _back(facts: dict, limits: list) -> list:
    out = [Heading("Method notes and limits"),
           Bullets(limits + facts["notes"] + sections.references(facts, _uses_limits(facts)))]
    if facts["subindicators"]:
        out.append(Paragraph("These rows of the export are parts of a main category. They are left out "
                             "of the tables and charts, so that each impact counts once: "
                             + "; ".join(facts["subindicators"]) + "."))
    made = facts["provenance"]
    rows = [["Project", facts["project"]], ["Software", facts["software"]],
            ["Exported on", facts["export_date"]], ["Type of results", facts["indicator"]],
            *([k, v] for k, v in facts["settings"].items()),
            *([f["use"], f"{f['name']} (SHA256 {f['sha256']})"] for f in made.get("files", [])),
            ["Report made with", f"lcareport {made['lcareport_version']}"]]
    return out + [Heading("Source of the results"), Table(["Item", "Value"], [r for r in rows if r[1]])]


# ------------------------------------------------------------------ contributions

def _contributions(f: dict) -> list:
    name, main = _names(f), main_category(f)
    total = next(r for r in f["results"] if r["category"] == main)
    out = _front(f, [("Analysed", f["product_name"]), ("Amount", f["amount_analysed"])]) + _warnings(f)

    out.append(Heading("Summary"))
    tiles = [(main, total["total"], total["unit"])]
    if "pef" in f:
        tiles.append(("Single score", f["pef"]["single_score"], f["pef"]["unit"]))
    rows = say.contributors_of(f, main)
    top = next((r for r in rows if r["amount_value"] > 0), None)
    if top:
        key, of_what = say.share_basis(rows)
        tiles.append((f"Main contributor to {low(main)}", name(top["contributor"]),
                      _pct(top[key]) + of_what))
    out += [Tiles(tiles), Bullets([" ".join(p) for p in say.key_findings(f)])] + _scope(f)

    out += [Heading(f"{main} by process"), _detail(f, main, name)]
    if (f.get("climate_split") or {}).get("category") == main:
        out += _climate(f)
    out += [Heading("Contributions in all impact categories"),
            Paragraph("Each bar is one impact category and shows how much each process contributes. "
                      "The total result of the category is given next to its bar."), _stacked(f, name)]
    if f["credits"]:
        out.append(Paragraph("Some contributions are negative (credits). They are drawn to the left, and "
                             "each bar shows the shares of the sum of absolute values, as the PEF method "
                             "asks."))
    out += _pef(f, name) + _groups(f) + _scenarios(f, main, name) + _variants(f) + _comparison(f, name)
    out += _interpretation(f) + _annex(f, name)
    change = f["sensitivity"]["change_pct"]
    return out + _back(f, [
        "The shares describe this model only. They depend on the level of detail of the export: each "
        "column of the export is one process.",
        f"The effect of +{change:g}% and the scenarios assume that results scale linearly with each "
        "process, as in process LCA. New processes and changed background data are not modelled.",
        "The results have no uncertainty range, so small differences should not be read as "
        "meaningful.",
        _made_by_rules(f)])


def _shares(rows: list, key: str) -> dict:
    """{(category, name): share in %} of the sum of absolute values, with the sign of the amount.
    Calculated from the amounts: a rounded share must not be rounded again."""
    size = {}
    for r in rows:
        size[r["category"]] = size.get(r["category"], 0) + abs(r["amount_value"])
    return {(r["category"], r[key]): 100 * r["amount_value"] / size[r["category"]]
            if size[r["category"]] else 0 for r in rows}


def _importance(f: dict) -> dict:
    """{category: weight} to choose the processes with an own colour: half by the share of the
    category in the single score (or extra weight for the main category), half equal."""
    names, main = [r["category"] for r in f["results"]], main_category(f)
    n = len(names)
    weight = {r["category"]: r["share_pct"] / 100 for r in f.get("pef", {}).get("categories", [])}
    if not weight:
        weight = {c: 0.3 if c == main else 0.7 / max(n - 1, 1) for c in names}
    return {c: (weight.get(c, 0) + 1 / n) / 2 for c in names}


def _stacked(f: dict, name) -> Chart:
    rows, share, weight = [r["category"] for r in f["results"]], _shares(f["contributions"], "contributor"), {}
    importance = _importance(f)
    for (category, contributor), v in share.items():
        weight[contributor] = weight.get(contributor, 0) + importance[category] * abs(v)
    ranked = sorted(weight, key=lambda c: -weight[c])
    main = main_category(f)                # its three largest processes always have a colour
    shown = sorted(weight, key=lambda c: -abs(share.get((main, c), 0)))[:3]
    shown += [c for c in ranked if c not in shown][:len(SERIES) - len(shown)]
    shown.sort(key=ranked.index)
    series = [Series(name(c), [share.get((r, c), 0) for r in rows], SERIES[i])
              for i, c in enumerate(shown)]
    rest = [c for c in ranked if c not in shown]
    if rest:
        plus = [sum(max(share.get((r, c), 0), 0) for c in rest) for r in rows]
        minus = [sum(min(share.get((r, c), 0), 0) for c in rest) for r in rows]
        series.append(Series(OTHER, plus, GREY))
        if any(minus):
            series.append(Series(OTHER_CREDITS, minus, "#5f5f5f"))
    return Chart("stacked", "Contribution of each process, by impact category", rows, series, "%",
                 side=[f"{r['total']} {r['unit']}" for r in f["results"]], side_title="Total result",
                 caption="Share of each process in the result of each impact category (%). Shares "
                         "below 5% have no label; all shares are in shares.csv.")


def _detail(f: dict, category: str, name) -> Chart:
    rows = say.contributors_of(f, category)
    unit = rows[0]["unit"]
    key, of_what = say.share_basis(rows)
    shown = [r for r in rows if r["share_abs_pct"] >= 1][:12]
    shown.sort(key=lambda r: -r["amount_value"])
    rest = [r for r in rows if r not in shown]
    labels = [name(r["contributor"]) for r in shown]
    values = [r["amount_value"] for r in shown]
    side = [_pct(r[key]) for r in shown]
    if rest:
        labels.append(OTHER)
        values.append(sum(r["amount_value"] for r in rest))
        side.append(_pct(round(sum(r[key] for r in rest), 1)))
    credits = min(values, default=0) < 0
    return Chart("bars", f"{category} by process", labels, [Series(unit, values)], unit, side=side,
                 side_title="Share", colours=[RED if v < 0 else BLUE for v in values],
                 caption=f"{category} by process ({unit})"
                         + ("; credits are red and negative." if credits else ".")
                         + (f" The share is the share{of_what}." if of_what else ""))


def _climate(f: dict) -> list:
    k = f["climate_split"]
    rows = [[p["subindicator"], f"{p['result']} {k['unit']}", _pct(p["share_pct"]),
             "yes" if p["report_separately"] else "no"] for p in k["parts"]]
    return [Table(["Part of climate change", "Result", "Share of the total", "Report separately (PEF)"],
                  rows, "Fossil, biogenic and land use change emissions.", right=(1, 2)),
            Paragraph(f"PEF asks to report the parts separately when each is more than "
                      f"{k['threshold_pct']}% of the total ({k['source']}). {k['iso_source']} also asks "
                      "for them to be given separately.", "note")]


def _pef(f: dict, name) -> list:
    if "pef" not in f:
        return []
    p = f["pef"]
    rows = p["categories"]
    last = max(i for i, r in enumerate(rows) if r["most_relevant"])
    chart = Chart("bars", "Impact categories by share of the single score", [r["category"] for r in rows],
                  [Series("Share of the single score", [r["share_pct"] for r in rows])], "%",
                  side=[_pct(r["cumulative_pct"]) for r in rows], side_title="Cumulative",
                  colours=[BLUE if r["most_relevant"] else PALE for r in rows],
                  rule_after=(last, f"{p['category_threshold_pct']}% reached"),
                  caption="Share of each impact category in the single score (%). The most relevant "
                          "categories are dark blue.")
    grouped = {}
    for r in p["processes"]:
        grouped.setdefault(r["category"], []).append(
            f"{name(r['contributor'])} ({_pct(r['share_abs_pct'])})")
    out = [Heading("PEF hotspots"), _why(f, "pef", p["source"]),
           Paragraph(f"The single score is {p['single_score']} {p['unit']}. The most relevant categories "
                     f"reach at least {p['category_threshold_pct']}% of it together, and there are at "
                     f"least {p['minimum_categories']}."),
           Table(["Most relevant category", "Most relevant processes"],
                 [[c, "; ".join(v)] for c, v in grouped.items()],
                 f"Processes that together give more than {p['process_threshold_pct']}% of each most "
                 "relevant category" + (". Credits count with their absolute value." if f["credits"]
                                        else ".")),
           chart, Paragraph(f"Weighting: {p['weighting_source']}.", "note")]
    if "stages" in p:
        rerun = any(r["run"] != "all stages" for r in p["stages"])
        out += [Heading("Most relevant life cycle stages", 3), _why(f, "stages", p["stage_source"]),
                Table(["Category"] + (["Run"] if rerun else []) + ["Stage", "Share", "Cumulative"],
                      [[r["category"]] + ([r["run"]] if rerun else []) + [
                          r["stage"], _pct(r["share_pct"]), _pct(r["cumulative_pct"])]
                       for r in p["stages"]],
                      f"Stages that together give more than {p['stage_threshold_pct']}% of each most "
                      "relevant category. Stages keep their sign.",
                      right=(3, 4) if rerun else (2, 3), merge=True),
                Paragraph(f"When the use stage gives more than "
                          f"{p['use_stage_limit_pct']}%, the rule is run again without it, and the most relevant "
                          "stages are those of that run plus the use stage.", "note")]
    if "data_quality" in p:
        q = p["data_quality"]
        out += [Heading("Data quality of the most relevant processes", 3), _why(f, "data_quality", q["source"]),
                Table(["Process", "Weight", "TeR", "GeR", "TiR", "P", "DQR", "Level"],
                      [[name(r["contributor"]), _pct(r["weight_pct"])]
                       + ["n/a" if r[c] is None else str(r[c]) for c in ("TeR", "GeR", "TiR", "P", "dqr")]
                       + [r["level"] or "not rated"] for r in q["processes"]],
                      "Scores given by the author, " + q["scale"] + ". TeR: technology, GeR: geography, "
                      "TiR: time, P: precision.", right=(1, 2, 3, 4, 5, 6))]
        st = q["study"]
        out.append(Paragraph(
            f"DQR of the study: {st['dqr']} ({st['level']}), from TeR {st['TeR']}, GeR {st['GeR']}, "
            f"TiR {st['TiR']} and P {st['P']}." if st else
            "Some most relevant processes are not rated, so the DQR of the study is not calculated: "
            + "; ".join(name(n) for n in q["not_rated"]) + "."))
        out.append(Paragraph(f"{q['formula']}.", "note"))
    return out


def _group_names(rows: list) -> list:
    """Largest group first."""
    names = list(dict.fromkeys(r["group"] for r in rows))
    size = {n: sum(abs(r["share_pct"] or 0) for r in rows if r["group"] == n) for n in names}
    return sorted(names, key=lambda n: -size[n])


def _groups(f: dict) -> list:
    rows = f.get("group_results")
    if not rows:
        return []
    names = _group_names(rows)
    if len(names) > len(SERIES):
        return [Heading("Groups"), _why(f, "groups"), _group_table(f)]
    categories = [r["category"] for r in f["results"] if r["total_value"]]
    share = _shares(rows, "group")
    caption = "Share of each group in the result of each impact category (%). Shares below 5% have no label."
    if any(v < 0 for v in share.values()):
        caption = ("Share of each group in the sum of absolute values of each impact category (%). "
                   "Credits are drawn to the left. Shares below 5% have no label.")
    chart = Chart("stacked", "Share of each group, by impact category", categories,
                  [Series(n, [share.get((c, n), 0) for c in categories], SERIES[i])
                   for i, n in enumerate(names)], "%",
                  caption=caption)
    text = say.group_ranges(f)
    return [Heading("Groups"), _why(f, "groups"), chart] + ([Bullets(text)] if text else [])


def _group_table(f: dict) -> Table:
    rows = f["group_results"]
    long = Table(["Category", "Group", "Amount", "Share of the total"],
                 [[r["category"], r["group"], f"{r['amount']} {r['unit']}", _pct(r["share_pct"])]
                  for r in rows], "Results by group.", right=(2, 3), merge=True)
    names = _group_names(rows)
    if len(names) > 4:
        return long
    cell = {(r["category"], r["group"]): f"{r['amount']} ({_pct(r['share_pct'])})" for r in rows}
    return Table(["Impact category", "Total"] + names,
                 [[r["category"], f"{r['total']} {r['unit']}"] + [cell.get((r["category"], n), "") for n in names]
                  for r in f["results"]], "Results by group, with the share of the total in brackets.",
                 right=tuple(range(1, len(names) + 2)), plain=long)


def _scenarios(f: dict, main: str, name) -> list:
    if "scenarios" not in f:
        return []
    total = next(r for r in f["results"] if r["category"] == main)
    labels, values, side, text = ["As modelled"], [total["total_value"]], [""], []
    for s in f["scenarios"]:
        r = next(r for r in s["results"] if r["category"] == main)
        labels.append(s["scenario"])
        values.append(r["result_value"])
        side.append(_change(r["change_pct"]))
        text.append(say.scenario(f, s, main, widest=True))
    changes = [[s["scenario"], name(c["contributor"]), _change(c["change_pct"])]
               for s in f["scenarios"] for c in s["changes"]]
    n = len(f["scenarios"])
    out = [Heading("Scenarios"), _why(f, "scenarios"),
           Table(["Scenario", "Process", "Change"], changes, "What each scenario changes.", right=(2,),
                 merge=True),
           Chart("bars", f"{main} in each scenario", labels, [Series(total["unit"], values)],
                 total["unit"], side=side, side_title="Change", colours=[GREY] + [BLUE] * n,
                 caption=f"{main} as modelled and in each scenario ({total['unit']})."),
           Bullets(text)]
    if n <= 5:
        table = [[r["category"]] + [_change(s["results"][i]["change_pct"]) for s in f["scenarios"]]
                 for i, r in enumerate(f["results"])]
        out.append(Table(["Impact category"] + [s["scenario"] for s in f["scenarios"]], table,
                         "Change of every impact category in each scenario. Blue is lower, red is "
                         "higher.", right=tuple(range(1, n + 1)), shade=tuple(range(1, n + 1))))
    return out


def _comparison(f: dict, name) -> list:
    if "comparison" not in f:
        return []
    who = name(f["comparison_contributor"])
    rows = [r for r in f["comparison"] if r["difference_pp"] is not None]
    if not rows:
        return []
    head = ["Process", "Category", "Category in the other method", "Share", "Other method",
            "Difference (points)"]
    table = [[who, r["category_a"], r["category_b"], _pct(r["share_a_pct"]), _pct(r["share_b_pct"]),
              str(r["difference_pp"])] for r in rows]
    return [Heading("Comparison of impact assessment methods"), _why(f, "comparison"),
            Paragraph(say.comparison(f)),
            Chart("grouped", f"Share of {who} in two methods", [r["category_a"] for r in rows],
                  [Series("This method", [r["share_a_pct"] for r in rows], SERIES[0]),
                   Series("Other method", [r["share_b_pct"] for r in rows], SERIES[1])], "%",
                  caption=f"Share of {who} in paired impact categories (%). Other method: "
                          f"{f['comparison_method']}."),
            Table(head[1:], [r[1:] for r in table], f"Share of {who} in the paired categories.",
                  right=(2, 3, 4), plain=Table(head, table, "Paired categories.", right=(3, 4, 5))),
            Paragraph("The paired indicators cover the same topic but are not identical, so a difference "
                      "can come from the indicator itself.", "note")]


def _annex(f: dict, name) -> list:
    pef = {r["category"]: r for r in f.get("pef", {}).get("categories", [])}
    head, right = ["Impact category", "Result"], (1,)
    if pef:
        head, right = head + [f"Weighted ({f['pef']['unit']})", "Share of the single score"], (1, 2, 3)
    rows = []
    for r in f["results"]:
        row = [r["category"], f"{r['total']} {r['unit']}"]
        if pef:
            w = pef.get(r["category"])
            row += [w["weighted"], _pct(w["share_pct"])] if w else ["", ""]
        rows.append(row)
    change, top = f"{f['sensitivity']['change_pct']:g}", [t for t in f["top"] if t["amount_value"]]
    credits = {t["category"] for t in top if t["share_pct"] != t["share_abs_pct"]}
    out = [Heading("Annex: tables"), Table(head, rows, "Results of all impact categories.", right=right),
           Table(["Category", "Process", "Amount", "Share", f"Effect of +{change}%"],
                 [[t["category"], name(t["contributor"]), f"{t['amount']} {t['unit']}", _pct(t["share_pct"])
                   + (f" ({_pct(t['share_abs_pct'])})" if t["category"] in credits else ""),
                   _pct(t["effect_pct"])] for t in top],
                 f"Main contributors. The last column is the change of the category result when that "
                 f"process grows by {change}%."
                 + (" In brackets: the share of the sum of absolute values, where credits change it."
                    if credits else "")
                 + " All processes are in shares.csv and sensitivity.csv.",
                 right=(2, 3, 4), merge=True)]
    if len({r["group"] for r in f.get("group_results", [])}) in range(1, len(SERIES) + 1):
        out.append(_group_table(f))
    out.append(Heading("Full process names", 3))
    if "Direct emissions" in f["labels"].values():
        out.append(Paragraph("Direct emissions are the emissions and resource use entered in the analysed "
                             "process itself."))
    return out + [Table(["Short name", "Name in the export"], [[v, k] for k, v in f["labels"].items()])]


# ------------------------------------------------------------------ products

def _products(f: dict) -> list:
    main, names = main_category(f), f["products"]
    rows = f["products_results"]
    categories = list(dict.fromkeys(r["category"] for r in rows))
    cell = {(r["category"], r["product"]): r for r in rows}
    here = [cell[(main, n)] for n in names]
    unit, lowest = here[0]["unit"], min(here, key=lambda r: r["amount_value"])
    out = _front(f, [("Compared", "; ".join(names))]) + _warnings(f) + [
        Heading("Summary"),
        Tiles([(f"Lowest {low(main)}", lowest["product"], f"{lowest['amount']} {lowest['unit']}"),
               ("Products compared", str(f["products_count"]), ""),
               ("Impact categories", str(f["categories"]), "")]),
        Bullets([" ".join(p) for p in say.key_findings(f)])] + _scope(f) + [
        Heading(f"{main} of each product"),
        Chart("bars", f"{main} of each product", names, [Series(unit, [r["amount_value"] for r in here])],
              unit, side=[_pct(r["relative_pct"]) for r in here], side_title="Of the highest",
              colours=[BLUE] * len(names), caption=f"{main} of each product ({unit}).")]
    if len(names) <= 4:
        out += [Heading("All impact categories"),
                Paragraph("Each bar is the result of a product as a share of the highest product in that "
                          "category."),
                Chart("grouped", "Products in all impact categories", categories,
                      [Series(n, [cell[(c, n)]["relative_pct"] or 0 for c in categories], SERIES[i])
                       for i, n in enumerate(names)], "%",
                      caption="Result of each product in % of the highest product, by impact category.")]
    out += _interpretation(f) + [Heading("Annex: tables"),
            Table(["Category", "Product", "Result", "Of the highest"],
                  [[r["category"], r["product"], f"{r['amount']} {r['unit']}", _pct(r["relative_pct"])]
                   for r in rows], "Results of all products.", right=(2, 3), merge=True)]
    return out + _back(f, [
        "A comparison is fair only when the products have the same functional unit and comparable "
        "system boundaries. The export does not show this, so the author must check it.",
        "The results have no uncertainty range, so small differences should not be read as "
        "meaningful.",
        "A comparative claim for the public needs a critical review by a panel (ISO 14044:2006).",
        "All sentences in this report are written by fixed rules from the results"
        + (", except the part “The author's interpretation”." if f["report"].get("answers") else ".")])
