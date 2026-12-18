"""Normalisation and weighting of EF 3.1 results, so that one export is enough.

weighted result (Pt) = characterised result / normalisation factor x weight

- Normalisation factors, per person and year: Andreasi Bassi et al. (2023),
  Updated characterisation and normalisation factors for the Environmental
  Footprint 3.1 method, JRC130796, Table 10. The report prints three digits;
  the further digits are those used by SimaPro (EF 3.1 adapted, V1.03).
- Weights, with the toxicity categories and the robustness factors: Sala et
  al. (2018), Development of a weighting approach for the Environmental
  Footprint, JRC, Table 31.

The factors are used only when the method, the 16 categories and their units
are those of EF 3.1. Otherwise weight() says why not.
"""
from __future__ import annotations

import re

import pandas as pd

from .reader import Export

SOURCE = ("EF 3.1 normalisation factors (JRC130796, 2023, Table 10) and weighting factors "
          "(Sala et al., 2018, JRC, Table 31)")

FACTORS = {  # category: (unit, normalisation factor per person, weight in %)
    "Acidification": ("mol H+ eq", 55.5695, 6.20),
    "Climate change": ("kg CO2 eq", 7553.08, 21.06),
    "Ecotoxicity, freshwater": ("CTUe", 56716.6, 1.92),
    "Particulate matter": ("disease inc.", 5.95367e-4, 8.96),
    "Eutrophication, marine": ("kg N eq", 19.5452, 2.96),
    "Eutrophication, freshwater": ("kg P eq", 1.60685, 2.80),
    "Eutrophication, terrestrial": ("mol N eq", 176.755, 3.71),
    "Human toxicity, cancer": ("CTUh", 1.72528e-5, 2.13),
    "Human toxicity, non-cancer": ("CTUh", 1.28736e-4, 1.84),
    "Ionising radiation": ("kBq U-235 eq", 4220.16, 5.01),
    "Land use": ("Pt", 819498.0, 7.94),
    "Ozone depletion": ("kg CFC11 eq", 0.0523484, 6.31),
    "Photochemical ozone formation": ("kg NMVOC eq", 40.8592, 4.78),
    "Resource use, fossils": ("MJ", 65004.3, 8.32),
    "Resource use, minerals and metals": ("kg Sb eq", 0.0636226, 7.55),
    "Water use": ("m3 depriv.", 11468.7, 8.51),
}


def _plain(text: str) -> str:
    return re.sub(r"[^a-z0-9+]", "", text.lower())


def is_ef31(method: str) -> bool:
    return bool(re.search(r"(environmental footprint|\bEF)\s*(method\s*)?3\.1", method or "", re.I))


def weight(exp: Export) -> tuple[Export | None, str | None]:
    """(weighted export in mPt, None), or (None, the reason why it is not possible).
    `exp` holds the main categories only."""
    method, indicator = exp.meta.get("Method", ""), exp.meta.get("Indicator", "")
    if not is_ef31(method):
        return None, f"the PEF rules need the method EF 3.1, and this export uses '{method}'"
    if not indicator.lower().startswith("characteri"):
        return None, f"the PEF rules need characterised results, and this export gives '{indicator}'"
    found = {_plain(c): c for c in exp.total.index}
    missing = [c for c in FACTORS if _plain(c) not in found]
    if missing:
        return None, f"the export does not have these EF 3.1 categories: {', '.join(missing)}"
    factor = {}
    for category, (unit, normal, weight_pct) in FACTORS.items():
        name = found[_plain(category)]
        if _plain(exp.unit[name]) != _plain(unit):
            return None, f"the unit of {category} is '{exp.unit[name]}' instead of '{unit}'"
        factor[name] = 1000 * weight_pct / 100 / normal           # mPt per unit
    factors = pd.Series(factor)
    contrib = exp.contrib.loc[factors.index].mul(factors, axis=0)
    total = (exp.total[factors.index] * factors).rename("total")
    meta = {**exp.meta, "Indicator": "Weighting"}
    return Export(meta, pd.Series("mPt", index=factors.index, name="unit"), total, contrib), None
