"""Markdown report and language-model brief, both built only from facts.json.

Every table row names its category and contributor, so the report itself
passes the claim check (python -m lcareport check report.md facts.json --claims).
"""
from __future__ import annotations

import json


def _v(x, suffix=""):
    return "n/a" if x is None else f"{x}{suffix}"


def _c(x) -> str:
    """A table cell. SimaPro names contain "|", which would end the cell, so it is escaped."""
    return str(x).replace("|", "\\|")


def write_markdown(facts: dict) -> str:
    change = f"{facts['sensitivity']['change_pct']:g}"
    out = [
        "# LCA contribution, hotspot and scenario report",
        "",
        f"Method: {facts['method']}. Indicator: {facts['indicator']}. Product: {facts['product']}.",
        f"{facts['categories']} impact categories and {facts['contributors']} contributors were read.",
    ]
    n = facts["subindicators_count"]
    if n:
        out.append(f"{n} sub-indicator{' is part' if n == 1 else 's are parts'} of a main category "
                   f"(listed at the end). {'It is' if n == 1 else 'They are'} left out of the tables "
                   "below and kept in shares.csv.")
    out.append("")
    if facts["warnings"]:
        out += ["**Warnings from the input check:**", ""] + [f"- {w}" for w in facts["warnings"]] + [""]

    credits = facts["credits"]
    head = "| Category | Unit | Contributor | Share of the total |"
    line = "|---|---|---|---|"
    if credits:
        head += " Share, absolute values (PEF) |"
        line += "---|"
    out += ["## Main contributors", "", head + f" Effect of +{change}% |", line + "---|"]
    for t in facts["top"]:
        row = f"| {_c(t['category'])} | {_c(t['unit'])} | {_c(t['contributor'])} | {_v(t['share_pct'], '%')} |"
        if credits:
            row += f" {_v(t['share_abs_pct'], '%')} |"
        out.append(row + f" {_v(t['effect_pct'], '%')} |")
    out += ["", f"Effect of +{change}%: change of the category result when that contributor alone "
            "grows by that amount, assuming that results scale linearly with each contributor, "
            "as in process LCA. The values for every contributor are in sensitivity.csv."]
    if credits:
        out += ["", "Some contributions are negative (credits). The absolute-value share follows "
                "the PEF rule: every contribution counts as positive and the total is their sum."]

    if "climate_split" in facts:
        k = facts["climate_split"]
        out += ["", "## Climate change: fossil, biogenic and land use", "",
                f"Following {k['source']}, the sub-indicators are reported separately when each is "
                f"more than {k['threshold_pct']}% of {k['category']}, with absolute values. "
                f"{k['iso_source']} also asks for fossil, biogenic and land use change emissions to "
                "be given separately. The values are those of the sub-indicators of the method; the "
                "tool does not recalculate biogenic carbon.", "",
                f"{k['category']}: {k['total']} {k['unit']}.", "",
                "| Sub-indicator | Result | Share of the total | Share, absolute values "
                "| Report separately |", "|---|---|---|---|---|"]
        for part in k["parts"]:
            out.append(f"| {_c(part['subindicator'])} | {part['result']} {_c(k['unit'])} "
                       f"| {_v(part['share_pct'], '%')} | {_v(part['share_abs_pct'], '%')} "
                       f"| {'yes' if part['report_separately'] else 'no'} |")

    if "pef" in facts:
        p = facts["pef"]
        out += ["", "## PEF hotspots", "",
                f"Following {p['source']}. Single score: {p['single_score']} {p['unit']}.", ""]
        if p["warnings"]:
            out += [f"- {w}" for w in p["warnings"]] + [""]
        out += ["### Most relevant impact categories", "",
                f"The categories that together reach at least {p['category_threshold_pct']}% of the "
                f"single score, from the largest down, and at least {p['minimum_categories']}.", "",
                "| Category | Share of the single score | Cumulative | Most relevant |",
                "|---|---|---|---|"]
        for c in p["categories"]:
            out.append(f"| {_c(c['category'])} | {_v(c['share_pct'], '%')} | {_v(c['cumulative_pct'], '%')} "
                       f"| {'yes' if c['most_relevant'] else ''} |")
        has_group = any("group" in r for r in p["processes"])
        out += ["", "### Most relevant processes", "",
                "For each most relevant category, the processes that together contribute more than "
                f"{p['process_threshold_pct']}%, using absolute values.", "",
                "| Category | Process | Share (absolute values) | Cumulative |"
                + (" Group |" if has_group else ""),
                "|---|---|---|---|" + ("---|" if has_group else "")]
        for r in p["processes"]:
            out.append(f"| {_c(r['category'])} | {_c(r['contributor'])} | {_v(r['share_abs_pct'], '%')} "
                       f"| {_v(r['cumulative_pct'], '%')} |" + (f" {_c(r['group'])} |" if has_group else ""))
        if "stages" in p:
            rerun = any(r["run"] != "all stages" for r in p["stages"])
            out += ["", "### Most relevant life cycle stages", "",
                    f"Following {p['stage_source']}: for each most relevant category, the life cycle "
                    f"stages that together contribute more than {p['stage_threshold_pct']}%. Stages "
                    "keep their sign, so credits are not turned into absolute values. When the use "
                    f"stage gives more than {p['use_stage_limit_pct']}%, the rule is run again "
                    "without it.", "",
                    "| Category |" + (" Run |" if rerun else "") + " Stage | Share | Cumulative |",
                    "|---|" + ("---|" if rerun else "") + "---|---|---|"]
            for r in p["stages"]:
                out.append(f"| {_c(r['category'])} |" + (f" {_c(r['run'])} |" if rerun else "")
                           + f" {_c(r['stage'])} | {_v(r['share_pct'], '%')} "
                             f"| {_v(r['cumulative_pct'], '%')} |")
        if "data_quality" in p:
            q = p["data_quality"]
            out += ["", "### Data quality of the most relevant processes", "",
                    f"Following {q['source']}. For each process, {q['formula']}, with each criterion "
                    f"scored {q['scale']}. The weight is the share of the process in the single score, "
                    "among the most relevant processes, with absolute values.", "",
                    "| Process | Weight | TeR | GeR | TiR | P | DQR | Level |",
                    "|---|---|---|---|---|---|---|---|"]
            for r in q["processes"]:
                out.append(f"| {_c(r['contributor'])} | {_v(r['weight_pct'], '%')} | {_v(r['TeR'])} "
                           f"| {_v(r['GeR'])} | {_v(r['TiR'])} | {_v(r['P'])} | {_v(r['dqr'])} "
                           f"| {r['level'] or 'not rated'} |")
            st = q["study"]
            if st:
                out += ["", f"DQR of the study: {st['dqr']} ({st['level']}), from TeR {st['TeR']}, "
                        f"GeR {st['GeR']}, TiR {st['TiR']} and P {st['P']}, each the weighted average "
                        "over the most relevant processes."]
            else:
                out += ["", "Some most relevant processes are not rated, so the DQR of the study is "
                        "not calculated: " + "; ".join(q["not_rated"]) + "."]

    if "scenarios" in facts:
        out += ["", "## Scenarios", "",
                "Each scenario changes several contributors at the same time. Results are assumed "
                "to scale linearly with each contributor; new processes and changed background "
                "data are not modelled.", "",
                "| Scenario | Contributor | Change |", "|---|---|---|"]
        for s in facts["scenarios"]:
            for ch in s["changes"]:
                out.append(f"| {_c(s['scenario'])} | {_c(ch['contributor'])} | {_v(ch['change_pct'], '%')} |")
        out += ["", "| Scenario | Category | Change of the result |", "|---|---|---|"]
        for s in facts["scenarios"]:
            for r in s["results"]:
                out.append(f"| {_c(s['scenario'])} | {_c(r['category'])} | {_v(r['change_pct'], '%')} |")

    c = facts["clusters"]
    out += ["", "## Categories driven by the same processes", "",
            "Hierarchical clustering of the contribution profiles (cosine distance, average linkage)."]
    if c["scores"]:
        scores = "; ".join(f"{s['groups']} groups: {s['silhouette']}" for s in c["scores"])
        out += [f"Mean silhouette by number of groups: {scores}.",
                f"The smallest number of groups within {c['tolerance']} of the best score is used: "
                f"{c['groups_chosen']} groups, silhouette {c['silhouette']}."]
        if c["close"]:
            out.append("Other numbers of groups score almost the same ("
                       + ", ".join(str(k) for k in c["close"])
                       + "), so the grouping is not clear-cut.")
    else:
        out.append("There are too few categories to form groups.")
    out += ["", "| Group | Categories | Main drivers |", "|---|---|---|"]
    for g in c["groups"]:
        out.append(f"| {g['group']} | {_c('; '.join(g['categories']))} | {_c('; '.join(g['drivers']))} |")

    if "groups" in facts:
        out += ["", "## Groups of contributors", "", "| Category | Group | Share of the total |",
                "|---|---|---|"]
        for cat, row in facts["groups"].items():
            for name in sorted(row):
                out.append(f"| {_c(cat)} | {_c(name)} | {_v(row[name], '%')} |")

    if "comparison" in facts:
        who = facts["comparison_contributor"]
        out += ["", "## Comparison of impact assessment methods", "",
                f"Share of one contributor in paired categories, against {facts['comparison_method']}.", "",
                "| Contributor | Category | Paired category | Share | Share (other method) "
                "| Difference (pp) |", "|---|---|---|---|---|---|"]
        for r in facts["comparison"]:
            out.append(f"| {_c(who)} | {_c(r['category_a'])} | {_c(r['category_b'])} | {_v(r['share_a_pct'], '%')} "
                       f"| {_v(r['share_b_pct'], '%')} | {_v(r['difference_pp'])} |")

    if facts["subindicators"]:
        out += ["", "## Sub-indicators (in shares.csv only)", ""] + [f"- {s}" for s in facts["subindicators"]]

    out += ["", "## Provenance", ""] + [f"- {k.replace('_', ' ')}: {v}"
                                         for k, v in facts["provenance"].items()]
    return "\n".join(out) + "\n"


def write_llm_brief(facts: dict) -> str:
    return (
        "# Brief for a language-model interpretation\n\n"
        "Write a short interpretation of these LCA results for a decision maker.\n\n"
        "- Use only the numbers and names in the JSON below. Do not compute new numbers.\n"
        "- In every sentence that gives a number, name the impact category and the process "
        "(or scenario) it belongs to.\n"
        "- Shares describe this model only; do not generalise to other plants or products.\n"
        "- The effect of a change and the scenarios assume linear scaling; say so if you use them.\n"
        "- If PEF hotspots are given, start from the most relevant categories and processes.\n"
        "- If a data quality rating is given, say which most relevant processes have the weakest data.\n"
        "- Use words such as \"main contributor\", \"more than half\" or \"increases\" only when the\n"
        "  facts show it, and name the process, category or scenario in the same sentence.\n"
        "- If a method comparison is given, say where the hotspot depends on the method.\n\n"
        "Check the draft before use. The first command finds numbers that are not in the facts;\n"
        "the second also finds numbers given to the wrong category or process, and words such as\n"
        "\"main contributor\" or \"increases\" that the facts do not support:\n\n"
        "    python -m lcareport check draft.md facts.json\n"
        "    python -m lcareport check draft.md facts.json --claims\n\n"
        "```json\n" + json.dumps(facts, indent=2, ensure_ascii=False) + "\n```\n"
    )
