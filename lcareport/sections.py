"""Why a section is in the report: one line under its heading, with its published source.

Only sections whose purpose is not obvious have a line; the guide explains every section
(docs/design/2026-12-22-section-reasons.md). The PEF steps take their source from the facts of
their own step; the other sources are here and are written to facts.json, so that the claim
check can match them.

- Sensitivity checks (scenarios, model variants, a second method, how solid the findings are):
  ISO 14044:2006, 4.5.3.3; Commission Recommendation (EU) 2021/2279, Annex I, 6.2 (b), p. 82.
- Completeness and consistency checks: ISO 14044:2006, 4.5.3.2 and 4.5.3.4; Annex I, 6.2 (a), (c).
- Conclusions, limits and recommendations: ISO 14044:2006, 4.5.4; Annex I, 6.4, p. 87.
- Differences between products: Humbert et al. 2009, section 2.4.
"""
from __future__ import annotations

from . import significance

ISO_SENSITIVITY = "ISO 14044:2006, 4.5.3.3; Annex I, 6.2 (b)"

SOURCES = {
    "scenarios": ISO_SENSITIVITY,
    "variants": ISO_SENSITIVITY,
    "comparison": "Annex I, 6.2 (b)",
    "solid": ISO_SENSITIVITY,
    "solid_products": "Annex I, 6.2 (b)",
    "checks": "ISO 14044:2006, 4.5.3.2 and 4.5.3.4; Annex I, 6.2 (a) and (c)",
    "conclusions": "ISO 14044:2006, 4.5.4; Annex I, 6.4",
    "paper": significance.SOURCE,
    "annexes": "Commission Recommendation (EU) 2021/2279",
    "reference": significance.REFERENCE,
}

TEXTS = {
    "pef": "the PEF method asks to list, with their shares, the most relevant impact categories, life cycle "
           "stages, processes and elementary flows ({source}). The elementary flows need another export from "
           "SimaPro and are not in this report.",
    "stages": "the life cycle stages step of the hotspot analysis, from the stages that the author gave to the "
              "processes ({source}).",
    "data_quality": "the PEF method rates the data quality of a study from its most relevant processes ({source}).",
    "groups": "the author's own groups of processes. Each group is the sum of its processes; no other method is "
              "used.",
    "scenarios": "a sensitivity check, showing how much the results change when one input changes ({source}).",
    "variants": "a sensitivity check of a modelling choice, such as an allocation or a dataset ({source}).",
    "comparison": "a sensitivity check of the impact assessment, with a second method ({source}).",
    "solid": "a sensitivity check of the main findings ({source}).",
    "solid_products": "whether the differences between the products are larger than the limits of {paper}, and "
                      "how much a result must change before the lowest product changes ({source}).",
    "checks": "the completeness and consistency checks ({source}).",
    "conclusions": "conclusions, limits and recommendations ({source}).",
    "author": "questions that the results alone cannot answer. Each question names its source.",
}

PARTS = {"solid", "solid_products", "checks", "conclusions", "author"}


def why(facts: dict, key: str, source: str | None = None) -> str:
    """The line under a heading. source: for the PEF steps, the source their own facts hold."""
    known = facts["sections"]
    text = TEXTS[key].format(source=known.get(key, "") if source is None else source, paper=known["paper"])
    return ("Why this part: " if key in PARTS else "Why this section: ") + text


def references(facts: dict, limits: bool) -> list:
    """The full names of the sources that the lines cite in short, for the method notes."""
    known = facts["sections"]
    out = [f"Annex I and Annex II are the annexes of {known['annexes']} (the PEF method)."]
    if limits:
        out.append(f"{significance.SHORT}: {known['reference']}.")
    return out
