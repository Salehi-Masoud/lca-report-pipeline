"""The report as Markdown, and the brief for a language model. Both are built only from
facts.json. Table rows name their category and process, so the Markdown report itself
passes the claim check (python -m lcareport check report.md facts.json --claims).
"""
from __future__ import annotations

import json

from . import document as doc


def _c(x) -> str:
    """A table cell. SimaPro names contain "|", which would end the cell, so it is escaped."""
    return str(x).replace("|", "\\|")


def _row(cells) -> str:
    return "| " + " | ".join(_c(x) for x in cells) + " |"


def _table(t: doc.Table) -> list:
    t = t.plain or t
    out = [t.caption, ""] if t.caption else []
    if t.shade:             # one row per number, so that every row names its scenario
        return out + [_row([t.head[0], t.series, "Change"]), "|---|---|---:|"] + [
            _row([r[0], t.head[i], r[i]]) for r in t.rows for i in t.shade] + [""]
    line = "|" + "|".join("---:" if i in t.right else "---" for i in range(len(t.head))) + "|"
    return out + [_row(t.head), line] + [_row(r) for r in t.rows] + [""]


def write_markdown(facts: dict) -> str:
    out = []
    for b in doc.build(facts):
        if isinstance(b, doc.Heading):
            out += ["#" * b.level + " " + b.text, ""]
        elif isinstance(b, doc.Paragraph):
            text = f"**{b.text}**" if b.style == "question" else b.text
            out += [("Warning: " if b.style == "warning" else "") + text, ""]
        elif isinstance(b, doc.Bullets):
            out += [f"- {i}" for i in b.items] + [""]
        elif isinstance(b, doc.Tiles):
            out += [f"- {label}: {value} {note}".rstrip() for label, value, note in b.items] + [""]
        elif isinstance(b, doc.KeyValues):
            out += [f"- {k}: {v}" if k else f"  {v}" for k, v in b.rows] + [""]
        elif isinstance(b, doc.Table):
            out += _table(b)
        elif isinstance(b, doc.Chart):
            out += [f"*Chart in report.pdf, report.docx and report.html: {b.title}.*", ""]
    return "\n".join(out).rstrip() + "\n"


def write_llm_brief(facts: dict) -> str:
    facts = {k: v for k, v in facts.items() if k != "contributions"}      # the long table
    return (
        "# Brief for a language-model interpretation\n\n"
        "Confidential data: the results below go to the provider of the language model. Check "
        "that you may share them.\n\n"
        "Write a short interpretation of these LCA results for a decision maker.\n\n"
        "- Use only the numbers and names in the JSON below. Do not compute new numbers.\n"
        "- In every sentence that gives a number, name the impact category and the process "
        "(or scenario) it belongs to.\n"
        "- Give the unit with every number: % for a share, the unit of the category for an amount.\n"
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
