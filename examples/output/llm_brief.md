# Brief for a language-model interpretation

Confidential data: the results below go to the provider of the language model. Check that you may share them.

Write a short interpretation of these LCA results for a decision maker.

- Use only the numbers and names in the JSON below. Do not compute new numbers.
- In every sentence that gives a number, name the impact category and the process (or scenario) it belongs to.
- Give the unit with every number: % for a share, the unit of the category for an amount.
- Shares describe this model only; do not generalise to other plants or products.
- The effect of a change and the scenarios assume linear scaling; say so if you use them.
- If PEF hotspots are given, start from the most relevant categories and processes.
- If a data quality rating is given, say which most relevant processes have the weakest data.
- Use words such as "main contributor", "more than half" or "increases" only when the
  facts show it, and name the process, category or scenario in the same sentence.
- If a method comparison is given, say where the hotspot depends on the method.

Check the draft before use. The first command finds numbers that are not in the facts;
the second also finds numbers given to the wrong category or process, and words such as
"main contributor" or "increases" that the facts do not support:

    python -m lcareport check draft.md facts.json
    python -m lcareport check draft.md facts.json --claims

```json
{
  "kind": "contributions",
  "report": {
    "title": "A wooden chair (invented example)",
    "author": "lca-report-pipeline",
    "created": "2026-12-18",
    "scope": [
      [
        "Goal",
        "To find which parts of making a wooden chair matter most. The chair is invented."
      ],
      [
        "Functional unit",
        "One chair for one person, at the gate of the plant."
      ],
      [
        "System boundary",
        "From raw materials to the packed chair, without use and end of life."
      ],
      [
        "Data sources",
        "All numbers are invented."
      ]
    ],
    "answers": [
      {
        "number": 1,
        "question": "Why is Electricity the main contributor to climate change? [Annex I, 6.4 (a)]",
        "answer": "The kilns that dry the wood and the machines that cut it run on electricity from the Italian grid, which still depends on natural gas."
      },
      {
        "number": 3,
        "question": "Does the model include every process that the goal and scope need? What is left out, and why? [ISO 14044:2006, 4.5.3.2; Annex I, 6.2 (a)]",
        "answer": "The model leaves out the buildings and machines of the plant, and the use of the chair, which needs no energy. The end of life is modelled only as a credit for the wood residues."
      },
      {
        "number": 4,
        "question": "Which data are least certain, and could better data change the conclusions? [ISO 14044:2006, 4.5.3.3; Annex I, 6.2 (b) and 6.4 (c)]",
        "answer": "The varnish has the weakest data, and its share is large in several impact categories. Data from the supplier would make the results more reliable."
      },
      {
        "number": 5,
        "question": "What do you recommend, to whom, and is it feasible? [ISO 14044:2006, 4.5.4; Annex I, 6.4 (c)]",
        "answer": "The plant should buy electricity from renewable sources or produce it on site, and test a water-based varnish with its supplier. Both changes are feasible for a small plant."
      }
    ]
  },
  "software": "SimaPro layout, invented example",
  "project": "Example project",
  "export_date": "2026-12-18",
  "method": "Environmental Footprint 3.1 (adapted) V1.03 / EF 3.1 normalization and weighting set",
  "indicator": "Characterization",
  "product": "1 p Wooden chair, at plant",
  "product_name": "Wooden chair, at plant",
  "amount_analysed": "1 p",
  "settings": {},
  "categories": 16,
  "subindicators": [
    "Climate change - Biogenic",
    "Climate change - Fossil",
    "Climate change - Land use and LU change"
  ],
  "subindicators_count": 3,
  "contributors": 9,
  "credits": true,
  "warnings": [],
  "notes": [
    "The impact categories of the two methods are paired by name, not by a published table: Climate change with Global warming; Ozone depletion with Stratospheric ozone depletion; Ionising radiation with Ionizing radiation; Photochemical ozone formation with Ozone formation, Human health; Particulate matter with Fine particulate matter formation; Acidification with Terrestrial acidification; Eutrophication, freshwater with Freshwater eutrophication; Ecotoxicity, freshwater with Freshwater ecotoxicity; Human toxicity, cancer with Human carcinogenic toxicity; Human toxicity, non-cancer with Human non-carcinogenic toxicity; Land use; Water use with Water consumption; Resource use, fossils with Fossil resource scarcity; and Resource use, minerals and metals with Mineral resource scarcity. Other pairs can be given in a CSV file with the columns category_a, category_b (--mapping)."
  ],
  "labels": {
    "Wooden chair, at plant": "Direct emissions",
    "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U": "Sawnwood",
    "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U": "Steel",
    "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U": "Acrylic varnish",
    "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U": "Electricity",
    "Heat, natural gas {Europe without Switzerland}| market for heat | Cut-off, U": "Heat",
    "Transport, freight, lorry 16-32 metric ton {RER}| market for transport | Cut-off, U": "Transport",
    "Corrugated board box {RER}| market for corrugated board box | Cut-off, U": "Corrugated board box",
    "Wood residues, credit for wood chips {RER}| market for wood chips | Cut-off, U": "Wood residues"
  },
  "results": [
    {
      "category": "Acidification",
      "unit": "mol H+ eq",
      "total": "0.0185",
      "total_value": 0.0185
    },
    {
      "category": "Climate change",
      "unit": "kg CO2 eq",
      "total": "4.729",
      "total_value": 4.7291
    },
    {
      "category": "Ecotoxicity, freshwater",
      "unit": "CTUe",
      "total": "37.1",
      "total_value": 37.1
    },
    {
      "category": "Particulate matter",
      "unit": "disease inc.",
      "total": "2.39 × 10⁻⁷",
      "total_value": 2.39e-07
    },
    {
      "category": "Eutrophication, marine",
      "unit": "kg N eq",
      "total": "0.0045",
      "total_value": 0.0045
    },
    {
      "category": "Eutrophication, freshwater",
      "unit": "kg P eq",
      "total": "0.00104",
      "total_value": 0.00104
    },
    {
      "category": "Eutrophication, terrestrial",
      "unit": "mol N eq",
      "total": "0.0415",
      "total_value": 0.0415
    },
    {
      "category": "Human toxicity, cancer",
      "unit": "CTUh",
      "total": "4.46 × 10⁻⁹",
      "total_value": 4.46e-09
    },
    {
      "category": "Human toxicity, non-cancer",
      "unit": "CTUh",
      "total": "4.78 × 10⁻⁸",
      "total_value": 4.78e-08
    },
    {
      "category": "Ionising radiation",
      "unit": "kBq U-235 eq",
      "total": "0.259",
      "total_value": 0.259
    },
    {
      "category": "Land use",
      "unit": "Pt",
      "total": "282.1",
      "total_value": 282.1
    },
    {
      "category": "Ozone depletion",
      "unit": "kg CFC11 eq",
      "total": "1.11 × 10⁻⁷",
      "total_value": 1.11e-07
    },
    {
      "category": "Photochemical ozone formation",
      "unit": "kg NMVOC eq",
      "total": "0.0288",
      "total_value": 0.0288
    },
    {
      "category": "Resource use, fossils",
      "unit": "MJ",
      "total": "70.5",
      "total_value": 70.5
    },
    {
      "category": "Resource use, minerals and metals",
      "unit": "kg Sb eq",
      "total": "2.99 × 10⁻⁵",
      "total_value": 2.99e-05
    },
    {
      "category": "Water use",
      "unit": "m3 depriv.",
      "total": "1.08",
      "total_value": 1.08
    }
  ],
  "leaders": [
    {
      "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
      "categories_led": 4
    },
    {
      "contributor": "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
      "categories_led": 4
    },
    {
      "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
      "categories_led": 3
    },
    {
      "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
      "categories_led": 3
    },
    {
      "contributor": "Corrugated board box {RER}| market for corrugated board box | Cut-off, U",
      "categories_led": 1
    },
    {
      "contributor": "Wooden chair, at plant",
      "categories_led": 1
    }
  ],
  "top": [
    {
      "category": "Acidification",
      "unit": "mol H+ eq",
      "rank": 1,
      "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
      "amount": "0.0048",
      "amount_value": 0.0048,
      "share_pct": 25.9,
      "share_abs_pct": 21.1,
      "effect_pct": 2.59
    },
    {
      "category": "Acidification",
      "unit": "mol H+ eq",
      "rank": 2,
      "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
      "amount": "0.0042",
      "amount_value": 0.0042,
      "share_pct": 22.7,
      "share_abs_pct": 18.5,
      "effect_pct": 2.27
    },
    {
      "category": "Acidification",
      "unit": "mol H+ eq",
      "rank": 3,
      "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
      "amount": "0.0035",
      "amount_value": 0.0035,
      "share_pct": 18.9,
      "share_abs_pct": 15.4,
      "effect_pct": 1.89
    },
    {
      "category": "Climate change",
      "unit": "kg CO2 eq",
      "rank": 1,
      "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
      "amount": "1.175",
      "amount_value": 1.175,
      "share_pct": 24.8,
      "share_abs_pct": 21.1,
      "effect_pct": 2.48
    },
    {
      "category": "Climate change",
      "unit": "kg CO2 eq",
      "rank": 2,
      "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
      "amount": "0.886",
      "amount_value": 0.886,
      "share_pct": 18.7,
      "share_abs_pct": 15.9,
      "effect_pct": 1.87
    },
    {
      "category": "Climate change",
      "unit": "kg CO2 eq",
      "rank": 3,
      "contributor": "Heat, natural gas {Europe without Switzerland}| market for heat | Cut-off, U",
      "amount": "0.7807",
      "amount_value": 0.7807,
      "share_pct": 16.5,
      "share_abs_pct": 14.0,
      "effect_pct": 1.65
    },
    {
      "category": "Ecotoxicity, freshwater",
      "unit": "CTUe",
      "rank": 1,
      "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
      "amount": "11.5",
      "amount_value": 11.5,
      "share_pct": 31.0,
      "share_abs_pct": 27.7,
      "effect_pct": 3.1
    },
    {
      "category": "Ecotoxicity, freshwater",
      "unit": "CTUe",
      "rank": 2,
      "contributor": "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
      "amount": "9.8",
      "amount_value": 9.8,
      "share_pct": 26.4,
      "share_abs_pct": 23.6,
      "effect_pct": 2.64
    },
    {
      "category": "Ecotoxicity, freshwater",
      "unit": "CTUe",
      "rank": 3,
      "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
      "amount": "6.2",
      "amount_value": 6.2,
      "share_pct": 16.7,
      "share_abs_pct": 14.9,
      "effect_pct": 1.67
    },
    {
      "category": "Particulate matter",
      "unit": "disease inc.",
      "rank": 1,
      "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
      "amount": "9 × 10⁻⁸",
      "amount_value": 9e-08,
      "share_pct": 37.7,
      "share_abs_pct": 29.7,
      "effect_pct": 3.77
    },
    {
      "category": "Particulate matter",
      "unit": "disease inc.",
      "rank": 2,
      "contributor": "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
      "amount": "4.4 × 10⁻⁸",
      "amount_value": 4.4e-08,
      "share_pct": 18.4,
      "share_abs_pct": 14.5,
      "effect_pct": 1.84
    },
    {
      "category": "Particulate matter",
      "unit": "disease inc.",
      "rank": 3,
      "contributor": "Corrugated board box {RER}| market for corrugated board box | Cut-off, U",
      "amount": "3.6 × 10⁻⁸",
      "amount_value": 3.6e-08,
      "share_pct": 15.1,
      "share_abs_pct": 11.9,
      "effect_pct": 1.51
    },
    {
      "category": "Eutrophication, marine",
      "unit": "kg N eq",
      "rank": 1,
      "contributor": "Corrugated board box {RER}| market for corrugated board box | Cut-off, U",
      "amount": "0.0012",
      "amount_value": 0.0012,
      "share_pct": 26.7,
      "share_abs_pct": 21.8,
      "effect_pct": 2.67
    },
    {
      "category": "Eutrophication, marine",
      "unit": "kg N eq",
      "rank": 2,
      "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
      "amount": "0.0011",
      "amount_value": 0.0011,
      "share_pct": 24.4,
      "share_abs_pct": 20.0,
      "effect_pct": 2.44
    },
    {
      "category": "Eutrophication, marine",
      "unit": "kg N eq",
      "rank": 3,
      "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
      "amount": "8 × 10⁻⁴",
      "amount_value": 0.0008,
      "share_pct": 17.8,
      "share_abs_pct": 14.5,
      "effect_pct": 1.78
    },
    {
      "category": "Eutrophication, freshwater",
      "unit": "kg P eq",
      "rank": 1,
      "contributor": "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
      "amount": "3.1 × 10⁻⁴",
      "amount_value": 0.00031,
      "share_pct": 29.8,
      "share_abs_pct": 27.7,
      "effect_pct": 2.98
    },
    {
      "category": "Eutrophication, freshwater",
      "unit": "kg P eq",
      "rank": 2,
      "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
      "amount": "2.2 × 10⁻⁴",
      "amount_value": 0.00022,
      "share_pct": 21.2,
      "share_abs_pct": 19.6,
      "effect_pct": 2.12
    },
    {
      "category": "Eutrophication, freshwater",
      "unit": "kg P eq",
      "rank": 3,
      "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
      "amount": "2.1 × 10⁻⁴",
      "amount_value": 0.00021,
      "share_pct": 20.2,
      "share_abs_pct": 18.8,
      "effect_pct": 2.02
    },
    {
      "category": "Eutrophication, terrestrial",
      "unit": "mol N eq",
      "rank": 1,
      "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
      "amount": "0.0125",
      "amount_value": 0.0125,
      "share_pct": 30.1,
      "share_abs_pct": 23.2,
      "effect_pct": 3.01
    },
    {
      "category": "Eutrophication, terrestrial",
      "unit": "mol N eq",
      "rank": 2,
      "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
      "amount": "0.0085",
      "amount_value": 0.0085,
      "share_pct": 20.5,
      "share_abs_pct": 15.8,
      "effect_pct": 2.05
    },
    {
      "category": "Eutrophication, terrestrial",
      "unit": "mol N eq",
      "rank": 3,
      "contributor": "Corrugated board box {RER}| market for corrugated board box | Cut-off, U",
      "amount": "0.0075",
      "amount_value": 0.0075,
      "share_pct": 18.1,
      "share_abs_pct": 13.9,
      "effect_pct": 1.81
    },
    {
      "category": "Human toxicity, cancer",
      "unit": "CTUh",
      "rank": 1,
      "contributor": "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
      "amount": "2.6 × 10⁻⁹",
      "amount_value": 2.6e-09,
      "share_pct": 58.3,
      "share_abs_pct": 54.9,
      "effect_pct": 5.83
    },
    {
      "category": "Human toxicity, cancer",
      "unit": "CTUh",
      "rank": 2,
      "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
      "amount": "6 × 10⁻¹⁰",
      "amount_value": 6e-10,
      "share_pct": 13.5,
      "share_abs_pct": 12.7,
      "effect_pct": 1.35
    },
    {
      "category": "Human toxicity, cancer",
      "unit": "CTUh",
      "rank": 3,
      "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
      "amount": "4.1 × 10⁻¹⁰",
      "amount_value": 4.1e-10,
      "share_pct": 9.2,
      "share_abs_pct": 8.6,
      "effect_pct": 0.92
    },
    {
      "category": "Human toxicity, non-cancer",
      "unit": "CTUh",
      "rank": 1,
      "contributor": "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
      "amount": "1.1 × 10⁻⁸",
      "amount_value": 1.1e-08,
      "share_pct": 23.0,
      "share_abs_pct": 20.1,
      "effect_pct": 2.3
    },
    {
      "category": "Human toxicity, non-cancer",
      "unit": "CTUh",
      "rank": 2,
      "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
      "amount": "9 × 10⁻⁹",
      "amount_value": 9e-09,
      "share_pct": 18.8,
      "share_abs_pct": 16.4,
      "effect_pct": 1.88
    },
    {
      "category": "Human toxicity, non-cancer",
      "unit": "CTUh",
      "rank": 3,
      "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
      "amount": "8.9 × 10⁻⁹",
      "amount_value": 8.9e-09,
      "share_pct": 18.6,
      "share_abs_pct": 16.2,
      "effect_pct": 1.86
    },
    {
      "category": "Ionising radiation",
      "unit": "kBq U-235 eq",
      "rank": 1,
      "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
      "amount": "0.12",
      "amount_value": 0.12,
      "share_pct": 46.3,
      "share_abs_pct": 43.0,
      "effect_pct": 4.63
    },
    {
      "category": "Ionising radiation",
      "unit": "kBq U-235 eq",
      "rank": 2,
      "contributor": "Corrugated board box {RER}| market for corrugated board box | Cut-off, U",
      "amount": "0.05",
      "amount_value": 0.05,
      "share_pct": 19.3,
      "share_abs_pct": 17.9,
      "effect_pct": 1.93
    },
    {
      "category": "Ionising radiation",
      "unit": "kBq U-235 eq",
      "rank": 3,
      "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
      "amount": "0.04",
      "amount_value": 0.04,
      "share_pct": 15.4,
      "share_abs_pct": 14.3,
      "effect_pct": 1.54
    },
    {
      "category": "Land use",
      "unit": "Pt",
      "rank": 1,
      "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
      "amount": "310",
      "amount_value": 310.0,
      "share_pct": 109.9,
      "share_abs_pct": 65.7,
      "effect_pct": 10.99
    },
    {
      "category": "Land use",
      "unit": "Pt",
      "rank": 2,
      "contributor": "Wood residues, credit for wood chips {RER}| market for wood chips | Cut-off, U",
      "amount": "-95",
      "amount_value": -95.0,
      "share_pct": -33.7,
      "share_abs_pct": 20.1,
      "effect_pct": -3.37
    },
    {
      "category": "Land use",
      "unit": "Pt",
      "rank": 3,
      "contributor": "Corrugated board box {RER}| market for corrugated board box | Cut-off, U",
      "amount": "45",
      "amount_value": 45.0,
      "share_pct": 16.0,
      "share_abs_pct": 9.5,
      "effect_pct": 1.6
    },
    {
      "category": "Ozone depletion",
      "unit": "kg CFC11 eq",
      "rank": 1,
      "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
      "amount": "3.4 × 10⁻⁸",
      "amount_value": 3.4e-08,
      "share_pct": 30.6,
      "share_abs_pct": 28.1,
      "effect_pct": 3.06
    },
    {
      "category": "Ozone depletion",
      "unit": "kg CFC11 eq",
      "rank": 2,
      "contributor": "Heat, natural gas {Europe without Switzerland}| market for heat | Cut-off, U",
      "amount": "2.3 × 10⁻⁸",
      "amount_value": 2.3e-08,
      "share_pct": 20.7,
      "share_abs_pct": 19.0,
      "effect_pct": 2.07
    },
    {
      "category": "Ozone depletion",
      "unit": "kg CFC11 eq",
      "rank": 3,
      "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
      "amount": "2.1 × 10⁻⁸",
      "amount_value": 2.1e-08,
      "share_pct": 18.9,
      "share_abs_pct": 17.4,
      "effect_pct": 1.89
    },
    {
      "category": "Photochemical ozone formation",
      "unit": "kg NMVOC eq",
      "rank": 1,
      "contributor": "Wooden chair, at plant",
      "amount": "0.012",
      "amount_value": 0.012,
      "share_pct": 41.7,
      "share_abs_pct": 35.3,
      "effect_pct": 4.17
    },
    {
      "category": "Photochemical ozone formation",
      "unit": "kg NMVOC eq",
      "rank": 2,
      "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
      "amount": "0.0052",
      "amount_value": 0.0052,
      "share_pct": 18.1,
      "share_abs_pct": 15.3,
      "effect_pct": 1.81
    },
    {
      "category": "Photochemical ozone formation",
      "unit": "kg NMVOC eq",
      "rank": 3,
      "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
      "amount": "0.0036",
      "amount_value": 0.0036,
      "share_pct": 12.5,
      "share_abs_pct": 10.6,
      "effect_pct": 1.25
    },
    {
      "category": "Resource use, fossils",
      "unit": "MJ",
      "rank": 1,
      "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
      "amount": "18.5",
      "amount_value": 18.5,
      "share_pct": 26.2,
      "share_abs_pct": 23.1,
      "effect_pct": 2.62
    },
    {
      "category": "Resource use, fossils",
      "unit": "MJ",
      "rank": 2,
      "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
      "amount": "16.4",
      "amount_value": 16.4,
      "share_pct": 23.3,
      "share_abs_pct": 20.5,
      "effect_pct": 2.33
    },
    {
      "category": "Resource use, fossils",
      "unit": "MJ",
      "rank": 3,
      "contributor": "Heat, natural gas {Europe without Switzerland}| market for heat | Cut-off, U",
      "amount": "11.9",
      "amount_value": 11.9,
      "share_pct": 16.9,
      "share_abs_pct": 14.9,
      "effect_pct": 1.69
    },
    {
      "category": "Resource use, minerals and metals",
      "unit": "kg Sb eq",
      "rank": 1,
      "contributor": "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
      "amount": "9.5 × 10⁻⁶",
      "amount_value": 9.5e-06,
      "share_pct": 31.8,
      "share_abs_pct": 30.0,
      "effect_pct": 3.18
    },
    {
      "category": "Resource use, minerals and metals",
      "unit": "kg Sb eq",
      "rank": 2,
      "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
      "amount": "8.8 × 10⁻⁶",
      "amount_value": 8.8e-06,
      "share_pct": 29.4,
      "share_abs_pct": 27.8,
      "effect_pct": 2.94
    },
    {
      "category": "Resource use, minerals and metals",
      "unit": "kg Sb eq",
      "rank": 3,
      "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
      "amount": "6.1 × 10⁻⁶",
      "amount_value": 6.1e-06,
      "share_pct": 20.4,
      "share_abs_pct": 19.2,
      "effect_pct": 2.04
    },
    {
      "category": "Water use",
      "unit": "m3 depriv.",
      "rank": 1,
      "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
      "amount": "0.42",
      "amount_value": 0.42,
      "share_pct": 38.9,
      "share_abs_pct": 35.6,
      "effect_pct": 3.89
    },
    {
      "category": "Water use",
      "unit": "m3 depriv.",
      "rank": 2,
      "contributor": "Corrugated board box {RER}| market for corrugated board box | Cut-off, U",
      "amount": "0.25",
      "amount_value": 0.25,
      "share_pct": 23.1,
      "share_abs_pct": 21.2,
      "effect_pct": 2.31
    },
    {
      "category": "Water use",
      "unit": "m3 depriv.",
      "rank": 3,
      "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
      "amount": "0.21",
      "amount_value": 0.21,
      "share_pct": 19.4,
      "share_abs_pct": 17.8,
      "effect_pct": 1.94
    }
  ],
  "sensitivity": {
    "change_pct": 10.0
  },
  "pef": {
    "source": "Commission Recommendation (EU) 2021/2279, Annex I, section 6.3",
    "weighting_source": "EF 3.1 normalisation factors (JRC130796, 2023, Table 10) and weighting factors (Sala et al., 2018, JRC, Table 31)",
    "single_score": "0.445",
    "single_score_value": 0.444977,
    "unit": "mPt",
    "category_threshold_pct": 80,
    "minimum_categories": 3,
    "process_threshold_pct": 80,
    "categories": [
      {
        "category": "Climate change",
        "weighted": "0.1319",
        "weighted_value": 0.13186,
        "share_pct": 29.6,
        "cumulative_pct": 29.6,
        "most_relevant": true
      },
      {
        "category": "Resource use, fossils",
        "weighted": "0.09023",
        "weighted_value": 0.090234,
        "share_pct": 20.3,
        "cumulative_pct": 49.9,
        "most_relevant": true
      },
      {
        "category": "Particulate matter",
        "weighted": "0.03597",
        "weighted_value": 0.0359684,
        "share_pct": 8.1,
        "cumulative_pct": 58.0,
        "most_relevant": true
      },
      {
        "category": "Resource use, minerals and metals",
        "weighted": "0.03548",
        "weighted_value": 0.0354819,
        "share_pct": 8.0,
        "cumulative_pct": 66.0,
        "most_relevant": true
      },
      {
        "category": "Photochemical ozone formation",
        "weighted": "0.03369",
        "weighted_value": 0.0336923,
        "share_pct": 7.6,
        "cumulative_pct": 73.5,
        "most_relevant": true
      },
      {
        "category": "Land use",
        "weighted": "0.02733",
        "weighted_value": 0.0273323,
        "share_pct": 6.1,
        "cumulative_pct": 79.7,
        "most_relevant": true
      },
      {
        "category": "Acidification",
        "weighted": "0.02064",
        "weighted_value": 0.0206408,
        "share_pct": 4.6,
        "cumulative_pct": 84.3,
        "most_relevant": true
      },
      {
        "category": "Eutrophication, freshwater",
        "weighted": "0.01812",
        "weighted_value": 0.0181224,
        "share_pct": 4.1,
        "cumulative_pct": 88.4,
        "most_relevant": false
      },
      {
        "category": "Ecotoxicity, freshwater",
        "weighted": "0.01256",
        "weighted_value": 0.0125593,
        "share_pct": 2.8,
        "cumulative_pct": 91.2,
        "most_relevant": false
      },
      {
        "category": "Eutrophication, terrestrial",
        "weighted": "0.008711",
        "weighted_value": 0.00871064,
        "share_pct": 2.0,
        "cumulative_pct": 93.2,
        "most_relevant": false
      },
      {
        "category": "Water use",
        "weighted": "0.008014",
        "weighted_value": 0.00801381,
        "share_pct": 1.8,
        "cumulative_pct": 95.0,
        "most_relevant": false
      },
      {
        "category": "Human toxicity, non-cancer",
        "weighted": "0.006832",
        "weighted_value": 0.00683197,
        "share_pct": 1.5,
        "cumulative_pct": 96.5,
        "most_relevant": false
      },
      {
        "category": "Eutrophication, marine",
        "weighted": "0.006815",
        "weighted_value": 0.00681497,
        "share_pct": 1.5,
        "cumulative_pct": 98.0,
        "most_relevant": false
      },
      {
        "category": "Human toxicity, cancer",
        "weighted": "0.005506",
        "weighted_value": 0.00550624,
        "share_pct": 1.2,
        "cumulative_pct": 99.3,
        "most_relevant": false
      },
      {
        "category": "Ionising radiation",
        "weighted": "0.003075",
        "weighted_value": 0.00307474,
        "share_pct": 0.7,
        "cumulative_pct": 100.0,
        "most_relevant": false
      },
      {
        "category": "Ozone depletion",
        "weighted": "1.338 × 10⁻⁴",
        "weighted_value": 0.000133798,
        "share_pct": 0.0,
        "cumulative_pct": 100.0,
        "most_relevant": false
      }
    ],
    "most_relevant_categories": [
      "Climate change",
      "Resource use, fossils",
      "Particulate matter",
      "Resource use, minerals and metals",
      "Photochemical ozone formation",
      "Land use",
      "Acidification"
    ],
    "relevant_total_pct": 84.3,
    "relevant_count": 7,
    "process_counts": [
      {
        "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
        "categories_count": 6
      },
      {
        "contributor": "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
        "categories_count": 6
      },
      {
        "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
        "categories_count": 6
      },
      {
        "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
        "categories_count": 5
      },
      {
        "contributor": "Corrugated board box {RER}| market for corrugated board box | Cut-off, U",
        "categories_count": 5
      },
      {
        "contributor": "Wood residues, credit for wood chips {RER}| market for wood chips | Cut-off, U",
        "categories_count": 3
      },
      {
        "contributor": "Heat, natural gas {Europe without Switzerland}| market for heat | Cut-off, U",
        "categories_count": 2
      },
      {
        "contributor": "Transport, freight, lorry 16-32 metric ton {RER}| market for transport | Cut-off, U",
        "categories_count": 1
      },
      {
        "contributor": "Wooden chair, at plant",
        "categories_count": 1
      }
    ],
    "processes": [
      {
        "category": "Climate change",
        "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
        "share_abs_pct": 21.1,
        "cumulative_pct": 21.1,
        "group": "Energy and finishing"
      },
      {
        "category": "Climate change",
        "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
        "share_abs_pct": 15.9,
        "cumulative_pct": 37.1,
        "group": "Energy and finishing"
      },
      {
        "category": "Climate change",
        "contributor": "Heat, natural gas {Europe without Switzerland}| market for heat | Cut-off, U",
        "share_abs_pct": 14.0,
        "cumulative_pct": 51.1,
        "group": "Energy and finishing"
      },
      {
        "category": "Climate change",
        "contributor": "Corrugated board box {RER}| market for corrugated board box | Cut-off, U",
        "share_abs_pct": 12.2,
        "cumulative_pct": 63.4,
        "group": "Packaging"
      },
      {
        "category": "Climate change",
        "contributor": "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
        "share_abs_pct": 11.9,
        "cumulative_pct": 75.3,
        "group": "Materials"
      },
      {
        "category": "Climate change",
        "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
        "share_abs_pct": 9.0,
        "cumulative_pct": 84.3,
        "group": "Materials"
      },
      {
        "category": "Resource use, fossils",
        "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
        "share_abs_pct": 23.1,
        "cumulative_pct": 23.1,
        "group": "Energy and finishing"
      },
      {
        "category": "Resource use, fossils",
        "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
        "share_abs_pct": 20.5,
        "cumulative_pct": 43.6,
        "group": "Energy and finishing"
      },
      {
        "category": "Resource use, fossils",
        "contributor": "Heat, natural gas {Europe without Switzerland}| market for heat | Cut-off, U",
        "share_abs_pct": 14.9,
        "cumulative_pct": 58.4,
        "group": "Energy and finishing"
      },
      {
        "category": "Resource use, fossils",
        "contributor": "Corrugated board box {RER}| market for corrugated board box | Cut-off, U",
        "share_abs_pct": 11.5,
        "cumulative_pct": 69.9,
        "group": "Packaging"
      },
      {
        "category": "Resource use, fossils",
        "contributor": "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
        "share_abs_pct": 9.0,
        "cumulative_pct": 78.9,
        "group": "Materials"
      },
      {
        "category": "Resource use, fossils",
        "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
        "share_abs_pct": 7.6,
        "cumulative_pct": 86.5,
        "group": "Materials"
      },
      {
        "category": "Particulate matter",
        "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
        "share_abs_pct": 29.7,
        "cumulative_pct": 29.7,
        "group": "Materials"
      },
      {
        "category": "Particulate matter",
        "contributor": "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
        "share_abs_pct": 14.5,
        "cumulative_pct": 44.2,
        "group": "Materials"
      },
      {
        "category": "Particulate matter",
        "contributor": "Corrugated board box {RER}| market for corrugated board box | Cut-off, U",
        "share_abs_pct": 11.9,
        "cumulative_pct": 56.1,
        "group": "Packaging"
      },
      {
        "category": "Particulate matter",
        "contributor": "Wood residues, credit for wood chips {RER}| market for wood chips | Cut-off, U",
        "share_abs_pct": 10.6,
        "cumulative_pct": 66.7,
        "group": "Materials"
      },
      {
        "category": "Particulate matter",
        "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
        "share_abs_pct": 10.2,
        "cumulative_pct": 76.9,
        "group": "Energy and finishing"
      },
      {
        "category": "Particulate matter",
        "contributor": "Transport, freight, lorry 16-32 metric ton {RER}| market for transport | Cut-off, U",
        "share_abs_pct": 9.9,
        "cumulative_pct": 86.8,
        "group": "Transport"
      },
      {
        "category": "Resource use, minerals and metals",
        "contributor": "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
        "share_abs_pct": 30.0,
        "cumulative_pct": 30.0,
        "group": "Materials"
      },
      {
        "category": "Resource use, minerals and metals",
        "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
        "share_abs_pct": 27.8,
        "cumulative_pct": 57.7,
        "group": "Energy and finishing"
      },
      {
        "category": "Resource use, minerals and metals",
        "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
        "share_abs_pct": 19.2,
        "cumulative_pct": 77.0,
        "group": "Energy and finishing"
      },
      {
        "category": "Resource use, minerals and metals",
        "contributor": "Corrugated board box {RER}| market for corrugated board box | Cut-off, U",
        "share_abs_pct": 8.5,
        "cumulative_pct": 85.5,
        "group": "Packaging"
      },
      {
        "category": "Photochemical ozone formation",
        "contributor": "Wooden chair, at plant",
        "share_abs_pct": 35.3,
        "cumulative_pct": 35.3,
        "group": "Energy and finishing"
      },
      {
        "category": "Photochemical ozone formation",
        "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
        "share_abs_pct": 15.3,
        "cumulative_pct": 50.6,
        "group": "Materials"
      },
      {
        "category": "Photochemical ozone formation",
        "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
        "share_abs_pct": 10.6,
        "cumulative_pct": 61.2,
        "group": "Energy and finishing"
      },
      {
        "category": "Photochemical ozone formation",
        "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
        "share_abs_pct": 7.9,
        "cumulative_pct": 69.1,
        "group": "Energy and finishing"
      },
      {
        "category": "Photochemical ozone formation",
        "contributor": "Wood residues, credit for wood chips {RER}| market for wood chips | Cut-off, U",
        "share_abs_pct": 7.6,
        "cumulative_pct": 76.8,
        "group": "Materials"
      },
      {
        "category": "Photochemical ozone formation",
        "contributor": "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
        "share_abs_pct": 7.4,
        "cumulative_pct": 84.1,
        "group": "Materials"
      },
      {
        "category": "Land use",
        "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
        "share_abs_pct": 65.7,
        "cumulative_pct": 65.7,
        "group": "Materials"
      },
      {
        "category": "Land use",
        "contributor": "Wood residues, credit for wood chips {RER}| market for wood chips | Cut-off, U",
        "share_abs_pct": 20.1,
        "cumulative_pct": 85.8,
        "group": "Materials"
      },
      {
        "category": "Acidification",
        "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
        "share_abs_pct": 21.1,
        "cumulative_pct": 21.1,
        "group": "Energy and finishing"
      },
      {
        "category": "Acidification",
        "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
        "share_abs_pct": 18.5,
        "cumulative_pct": 39.6,
        "group": "Energy and finishing"
      },
      {
        "category": "Acidification",
        "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
        "share_abs_pct": 15.4,
        "cumulative_pct": 55.1,
        "group": "Materials"
      },
      {
        "category": "Acidification",
        "contributor": "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
        "share_abs_pct": 13.7,
        "cumulative_pct": 68.7,
        "group": "Materials"
      },
      {
        "category": "Acidification",
        "contributor": "Corrugated board box {RER}| market for corrugated board box | Cut-off, U",
        "share_abs_pct": 11.9,
        "cumulative_pct": 80.6,
        "group": "Packaging"
      }
    ],
    "warnings": [],
    "stage_source": "Annex I, sections 6.3.2 and 6.3.5, and Table 27",
    "stage_threshold_pct": 80,
    "use_stage_limit_pct": 50,
    "stages": [
      {
        "category": "Climate change",
        "run": "all stages",
        "stage": "Raw materials",
        "share_pct": 57.7,
        "cumulative_pct": 57.7
      },
      {
        "category": "Climate change",
        "run": "all stages",
        "stage": "Manufacturing",
        "share_pct": 42.4,
        "cumulative_pct": 100.1
      },
      {
        "category": "Resource use, fossils",
        "run": "all stages",
        "stage": "Raw materials",
        "share_pct": 58.2,
        "cumulative_pct": 58.2
      },
      {
        "category": "Resource use, fossils",
        "run": "all stages",
        "stage": "Manufacturing",
        "share_pct": 40.1,
        "cumulative_pct": 98.3
      },
      {
        "category": "Particulate matter",
        "run": "all stages",
        "stage": "Raw materials",
        "share_pct": 84.1,
        "cumulative_pct": 84.1
      },
      {
        "category": "Resource use, minerals and metals",
        "run": "all stages",
        "stage": "Raw materials",
        "share_pct": 67.6,
        "cumulative_pct": 67.6
      },
      {
        "category": "Resource use, minerals and metals",
        "run": "all stages",
        "stage": "Manufacturing",
        "share_pct": 31.1,
        "cumulative_pct": 98.7
      },
      {
        "category": "Photochemical ozone formation",
        "run": "all stages",
        "stage": "Manufacturing",
        "share_pct": 54.9,
        "cumulative_pct": 54.9
      },
      {
        "category": "Photochemical ozone formation",
        "run": "all stages",
        "stage": "Raw materials",
        "share_pct": 46.9,
        "cumulative_pct": 101.7
      },
      {
        "category": "Land use",
        "run": "all stages",
        "stage": "Raw materials",
        "share_pct": 129.9,
        "cumulative_pct": 129.9
      },
      {
        "category": "Acidification",
        "run": "all stages",
        "stage": "Raw materials",
        "share_pct": 73.0,
        "cumulative_pct": 73.0
      },
      {
        "category": "Acidification",
        "run": "all stages",
        "stage": "Manufacturing",
        "share_pct": 30.8,
        "cumulative_pct": 103.8
      }
    ],
    "data_quality": {
      "source": "Annex I, sections 4.6.5.1 and 4.6.5.8",
      "formula": "DQR = (TeR + GeR + TiR + P) / 4",
      "scale": "from 1 (excellent) to 5 (poor)",
      "processes": [
        {
          "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
          "weight_pct": 16.7,
          "TeR": 1.0,
          "GeR": 1.0,
          "TiR": 2.0,
          "P": 1.0,
          "dqr": 1.25,
          "level": "excellent"
        },
        {
          "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
          "weight_pct": 16.7,
          "TeR": 2.0,
          "GeR": 2.0,
          "TiR": 3.0,
          "P": 2.0,
          "dqr": 2.25,
          "level": "good"
        },
        {
          "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
          "weight_pct": 16.2,
          "TeR": 4.0,
          "GeR": 2.0,
          "TiR": 4.0,
          "P": 3.0,
          "dqr": 3.25,
          "level": "fair"
        },
        {
          "contributor": "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
          "weight_pct": 13.0,
          "TeR": 3.0,
          "GeR": 3.0,
          "TiR": 3.0,
          "P": 2.0,
          "dqr": 2.75,
          "level": "good"
        },
        {
          "contributor": "Corrugated board box {RER}| market for corrugated board box | Cut-off, U",
          "weight_pct": 11.7,
          "TeR": 3.0,
          "GeR": 2.0,
          "TiR": 3.0,
          "P": 3.0,
          "dqr": 2.75,
          "level": "good"
        },
        {
          "contributor": "Wood residues, credit for wood chips {RER}| market for wood chips | Cut-off, U",
          "weight_pct": 8.1,
          "TeR": 3.0,
          "GeR": 2.0,
          "TiR": 3.0,
          "P": 3.0,
          "dqr": 2.75,
          "level": "good"
        },
        {
          "contributor": "Heat, natural gas {Europe without Switzerland}| market for heat | Cut-off, U",
          "weight_pct": 8.0,
          "TeR": 2.0,
          "GeR": 2.0,
          "TiR": 2.0,
          "P": 2.0,
          "dqr": 2.0,
          "level": "very good"
        },
        {
          "contributor": "Transport, freight, lorry 16-32 metric ton {RER}| market for transport | Cut-off, U",
          "weight_pct": 6.4,
          "TeR": 2.0,
          "GeR": 2.0,
          "TiR": 3.0,
          "P": 3.0,
          "dqr": 2.5,
          "level": "good"
        },
        {
          "contributor": "Wooden chair, at plant",
          "weight_pct": 3.3,
          "TeR": 2.0,
          "GeR": 1.0,
          "TiR": 2.0,
          "P": 3.0,
          "dqr": 2.0,
          "level": "very good"
        }
      ],
      "not_rated": [],
      "study": {
        "TeR": 2.48,
        "GeR": 1.93,
        "TiR": 2.88,
        "P": 2.29,
        "dqr": 2.4,
        "level": "good"
      }
    }
  },
  "climate_split": {
    "source": "Commission Recommendation (EU) 2021/2279, Annex I, section 4.4.10",
    "iso_source": "ISO 14067:2018, clause 7.2",
    "category": "Climate change",
    "unit": "kg CO2 eq",
    "total": "4.729",
    "threshold_pct": 5,
    "total_value": 4.7291,
    "parts": [
      {
        "subindicator": "Climate change - Biogenic",
        "result": "0.0857",
        "result_value": 0.0857,
        "share_pct": 1.8,
        "share_abs_pct": 1.8,
        "report_separately": false
      },
      {
        "subindicator": "Climate change - Fossil",
        "result": "4.59",
        "result_value": 4.59,
        "share_pct": 97.1,
        "share_abs_pct": 97.1,
        "report_separately": true
      },
      {
        "subindicator": "Climate change - Land use and LU change",
        "result": "0.0534",
        "result_value": 0.0534,
        "share_pct": 1.1,
        "share_abs_pct": 1.1,
        "report_separately": false
      }
    ]
  },
  "scenarios": [
    {
      "scenario": "Own solar power",
      "changes": [
        {
          "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
          "change_pct": -70.0
        }
      ],
      "results": [
        {
          "category": "Acidification",
          "unit": "mol H+ eq",
          "result": "0.01514",
          "result_value": 0.01514,
          "change_pct": -18.2
        },
        {
          "category": "Climate change",
          "unit": "kg CO2 eq",
          "result": "3.907",
          "result_value": 3.9066,
          "change_pct": -17.4
        },
        {
          "category": "Ecotoxicity, freshwater",
          "unit": "CTUe",
          "result": "34.93",
          "result_value": 34.93,
          "change_pct": -5.8
        },
        {
          "category": "Particulate matter",
          "unit": "disease inc.",
          "result": "2.25 × 10⁻⁷",
          "result_value": 2.25e-07,
          "change_pct": -5.9
        },
        {
          "category": "Eutrophication, marine",
          "unit": "kg N eq",
          "result": "0.00394",
          "result_value": 0.00394,
          "change_pct": -12.4
        },
        {
          "category": "Eutrophication, freshwater",
          "unit": "kg P eq",
          "result": "8.93 × 10⁻⁴",
          "result_value": 0.000893,
          "change_pct": -14.1
        },
        {
          "category": "Eutrophication, terrestrial",
          "unit": "mol N eq",
          "result": "0.03555",
          "result_value": 0.03555,
          "change_pct": -14.3
        },
        {
          "category": "Human toxicity, cancer",
          "unit": "CTUh",
          "result": "4.236 × 10⁻⁹",
          "result_value": 4.236e-09,
          "change_pct": -5.0
        },
        {
          "category": "Human toxicity, non-cancer",
          "unit": "CTUh",
          "result": "4.157 × 10⁻⁸",
          "result_value": 4.157e-08,
          "change_pct": -13.0
        },
        {
          "category": "Ionising radiation",
          "unit": "kBq U-235 eq",
          "result": "0.175",
          "result_value": 0.175,
          "change_pct": -32.4
        },
        {
          "category": "Land use",
          "unit": "Pt",
          "result": "277.9",
          "result_value": 277.9,
          "change_pct": -1.5
        },
        {
          "category": "Ozone depletion",
          "unit": "kg CFC11 eq",
          "result": "9.63 × 10⁻⁸",
          "result_value": 9.63e-08,
          "change_pct": -13.2
        },
        {
          "category": "Photochemical ozone formation",
          "unit": "kg NMVOC eq",
          "result": "0.02691",
          "result_value": 0.02691,
          "change_pct": -6.6
        },
        {
          "category": "Resource use, fossils",
          "unit": "MJ",
          "result": "59.02",
          "result_value": 59.02,
          "change_pct": -16.3
        },
        {
          "category": "Resource use, minerals and metals",
          "unit": "kg Sb eq",
          "result": "2.374 × 10⁻⁵",
          "result_value": 2.374e-05,
          "change_pct": -20.6
        },
        {
          "category": "Water use",
          "unit": "m3 depriv.",
          "result": "0.933",
          "result_value": 0.933,
          "change_pct": -13.6
        }
      ]
    },
    {
      "scenario": "Less varnish",
      "changes": [
        {
          "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
          "change_pct": -30.0
        }
      ],
      "results": [
        {
          "category": "Acidification",
          "unit": "mol H+ eq",
          "result": "0.01724",
          "result_value": 0.01724,
          "change_pct": -6.8
        },
        {
          "category": "Climate change",
          "unit": "kg CO2 eq",
          "result": "4.463",
          "result_value": 4.4633,
          "change_pct": -5.6
        },
        {
          "category": "Ecotoxicity, freshwater",
          "unit": "CTUe",
          "result": "33.65",
          "result_value": 33.65,
          "change_pct": -9.3
        },
        {
          "category": "Particulate matter",
          "unit": "disease inc.",
          "result": "2.297 × 10⁻⁷",
          "result_value": 2.297e-07,
          "change_pct": -3.9
        },
        {
          "category": "Eutrophication, marine",
          "unit": "kg N eq",
          "result": "0.00429",
          "result_value": 0.00429,
          "change_pct": -4.7
        },
        {
          "category": "Eutrophication, freshwater",
          "unit": "kg P eq",
          "result": "9.74 × 10⁻⁴",
          "result_value": 0.000974,
          "change_pct": -6.3
        },
        {
          "category": "Eutrophication, terrestrial",
          "unit": "mol N eq",
          "result": "0.03952",
          "result_value": 0.03952,
          "change_pct": -4.8
        },
        {
          "category": "Human toxicity, cancer",
          "unit": "CTUh",
          "result": "4.28 × 10⁻⁹",
          "result_value": 4.28e-09,
          "change_pct": -4.0
        },
        {
          "category": "Human toxicity, non-cancer",
          "unit": "CTUh",
          "result": "4.525 × 10⁻⁸",
          "result_value": 4.525e-08,
          "change_pct": -5.3
        },
        {
          "category": "Ionising radiation",
          "unit": "kBq U-235 eq",
          "result": "0.247",
          "result_value": 0.247,
          "change_pct": -4.6
        },
        {
          "category": "Land use",
          "unit": "Pt",
          "result": "279.7",
          "result_value": 279.7,
          "change_pct": -0.9
        },
        {
          "category": "Ozone depletion",
          "unit": "kg CFC11 eq",
          "result": "1.008 × 10⁻⁷",
          "result_value": 1.008e-07,
          "change_pct": -9.2
        },
        {
          "category": "Photochemical ozone formation",
          "unit": "kg NMVOC eq",
          "result": "0.02772",
          "result_value": 0.02772,
          "change_pct": -3.8
        },
        {
          "category": "Resource use, fossils",
          "unit": "MJ",
          "result": "64.95",
          "result_value": 64.95,
          "change_pct": -7.9
        },
        {
          "category": "Resource use, minerals and metals",
          "unit": "kg Sb eq",
          "result": "2.807 × 10⁻⁵",
          "result_value": 2.807e-05,
          "change_pct": -6.1
        },
        {
          "category": "Water use",
          "unit": "m3 depriv.",
          "result": "0.954",
          "result_value": 0.954,
          "change_pct": -11.7
        }
      ]
    },
    {
      "scenario": "Both changes",
      "changes": [
        {
          "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
          "change_pct": -70.0
        },
        {
          "contributor": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
          "change_pct": -30.0
        }
      ],
      "results": [
        {
          "category": "Acidification",
          "unit": "mol H+ eq",
          "result": "0.01388",
          "result_value": 0.01388,
          "change_pct": -25.0
        },
        {
          "category": "Climate change",
          "unit": "kg CO2 eq",
          "result": "3.641",
          "result_value": 3.6408,
          "change_pct": -23.0
        },
        {
          "category": "Ecotoxicity, freshwater",
          "unit": "CTUe",
          "result": "31.48",
          "result_value": 31.48,
          "change_pct": -15.1
        },
        {
          "category": "Particulate matter",
          "unit": "disease inc.",
          "result": "2.157 × 10⁻⁷",
          "result_value": 2.157e-07,
          "change_pct": -9.7
        },
        {
          "category": "Eutrophication, marine",
          "unit": "kg N eq",
          "result": "0.00373",
          "result_value": 0.00373,
          "change_pct": -17.1
        },
        {
          "category": "Eutrophication, freshwater",
          "unit": "kg P eq",
          "result": "8.27 × 10⁻⁴",
          "result_value": 0.000827,
          "change_pct": -20.5
        },
        {
          "category": "Eutrophication, terrestrial",
          "unit": "mol N eq",
          "result": "0.03357",
          "result_value": 0.03357,
          "change_pct": -19.1
        },
        {
          "category": "Human toxicity, cancer",
          "unit": "CTUh",
          "result": "4.056 × 10⁻⁹",
          "result_value": 4.056e-09,
          "change_pct": -9.1
        },
        {
          "category": "Human toxicity, non-cancer",
          "unit": "CTUh",
          "result": "3.902 × 10⁻⁸",
          "result_value": 3.902e-08,
          "change_pct": -18.4
        },
        {
          "category": "Ionising radiation",
          "unit": "kBq U-235 eq",
          "result": "0.163",
          "result_value": 0.163,
          "change_pct": -37.1
        },
        {
          "category": "Land use",
          "unit": "Pt",
          "result": "275.5",
          "result_value": 275.5,
          "change_pct": -2.3
        },
        {
          "category": "Ozone depletion",
          "unit": "kg CFC11 eq",
          "result": "8.61 × 10⁻⁸",
          "result_value": 8.61e-08,
          "change_pct": -22.4
        },
        {
          "category": "Photochemical ozone formation",
          "unit": "kg NMVOC eq",
          "result": "0.02583",
          "result_value": 0.02583,
          "change_pct": -10.3
        },
        {
          "category": "Resource use, fossils",
          "unit": "MJ",
          "result": "53.47",
          "result_value": 53.47,
          "change_pct": -24.2
        },
        {
          "category": "Resource use, minerals and metals",
          "unit": "kg Sb eq",
          "result": "2.191 × 10⁻⁵",
          "result_value": 2.191e-05,
          "change_pct": -26.7
        },
        {
          "category": "Water use",
          "unit": "m3 depriv.",
          "result": "0.807",
          "result_value": 0.807,
          "change_pct": -25.3
        }
      ]
    }
  ],
  "comparison_contributor": "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
  "comparison_method": "ReCiPe 2016 Midpoint (H) V1.11 / World (2010) H",
  "comparison": [
    {
      "category_a": "Climate change",
      "category_b": "Global warming",
      "share_a_pct": 14.0,
      "share_b_pct": 14.0,
      "difference_pp": 0.0
    },
    {
      "category_a": "Ozone depletion",
      "category_b": "Stratospheric ozone depletion",
      "share_a_pct": 7.2,
      "share_b_pct": 6.6,
      "difference_pp": -0.6
    },
    {
      "category_a": "Ionising radiation",
      "category_b": "Ionizing radiation",
      "share_a_pct": 7.7,
      "share_b_pct": 7.7,
      "difference_pp": 0.0
    },
    {
      "category_a": "Photochemical ozone formation",
      "category_b": "Ozone formation, Human health",
      "share_a_pct": 8.7,
      "share_b_pct": 13.0,
      "difference_pp": 4.3
    },
    {
      "category_a": "Particulate matter",
      "category_b": "Fine particulate matter formation",
      "share_a_pct": 18.4,
      "share_b_pct": 19.3,
      "difference_pp": 0.9
    },
    {
      "category_a": "Acidification",
      "category_b": "Terrestrial acidification",
      "share_a_pct": 16.8,
      "share_b_pct": 16.8,
      "difference_pp": 0.0
    },
    {
      "category_a": "Eutrophication, freshwater",
      "category_b": "Freshwater eutrophication",
      "share_a_pct": 29.8,
      "share_b_pct": 28.1,
      "difference_pp": -1.7
    },
    {
      "category_a": "Ecotoxicity, freshwater",
      "category_b": "Freshwater ecotoxicity",
      "share_a_pct": 26.4,
      "share_b_pct": 55.0,
      "difference_pp": 28.6
    },
    {
      "category_a": "Human toxicity, cancer",
      "category_b": "Human carcinogenic toxicity",
      "share_a_pct": 58.3,
      "share_b_pct": 69.1,
      "difference_pp": 10.8
    },
    {
      "category_a": "Human toxicity, non-cancer",
      "category_b": "Human non-carcinogenic toxicity",
      "share_a_pct": 23.0,
      "share_b_pct": 23.0,
      "difference_pp": 0.0
    },
    {
      "category_a": "Land use",
      "category_b": "Land use",
      "share_a_pct": 1.2,
      "share_b_pct": 1.2,
      "difference_pp": 0.0
    },
    {
      "category_a": "Water use",
      "category_b": "Water consumption",
      "share_a_pct": 8.3,
      "share_b_pct": 8.3,
      "difference_pp": 0.0
    },
    {
      "category_a": "Resource use, fossils",
      "category_b": "Fossil resource scarcity",
      "share_a_pct": 10.2,
      "share_b_pct": 10.2,
      "difference_pp": 0.0
    },
    {
      "category_a": "Resource use, minerals and metals",
      "category_b": "Mineral resource scarcity",
      "share_a_pct": 31.8,
      "share_b_pct": 64.0,
      "difference_pp": 32.2
    }
  ],
  "groups": {
    "Acidification": {
      "Energy and finishing": 53.5,
      "Materials": 24.3,
      "Packaging": 14.6,
      "Transport": 7.6
    },
    "Climate change": {
      "Energy and finishing": 61.1,
      "Materials": 15.8,
      "Packaging": 14.4,
      "Transport": 8.7
    },
    "Ecotoxicity, freshwater": {
      "Energy and finishing": 41.2,
      "Materials": 37.2,
      "Packaging": 14.6,
      "Transport": 7.0
    },
    "Particulate matter": {
      "Energy and finishing": 29.7,
      "Materials": 42.7,
      "Packaging": 15.1,
      "Transport": 12.6
    },
    "Eutrophication, marine": {
      "Energy and finishing": 37.8,
      "Materials": 26.7,
      "Packaging": 26.7,
      "Transport": 8.9
    },
    "Eutrophication, freshwater": {
      "Energy and finishing": 42.3,
      "Materials": 34.6,
      "Packaging": 20.2,
      "Transport": 2.9
    },
    "Eutrophication, terrestrial": {
      "Energy and finishing": 41.0,
      "Materials": 30.1,
      "Packaging": 18.1,
      "Transport": 10.8
    },
    "Human toxicity, cancer": {
      "Energy and finishing": 24.0,
      "Materials": 64.3,
      "Packaging": 7.4,
      "Transport": 4.3
    },
    "Human toxicity, non-cancer": {
      "Energy and finishing": 39.7,
      "Materials": 34.5,
      "Packaging": 16.7,
      "Transport": 9.0
    },
    "Ionising radiation": {
      "Energy and finishing": 62.9,
      "Materials": 15.4,
      "Packaging": 19.3,
      "Transport": 2.3
    },
    "Land use": {
      "Energy and finishing": 5.1,
      "Materials": 77.5,
      "Packaging": 16.0,
      "Transport": 1.5
    },
    "Ozone depletion": {
      "Energy and finishing": 70.3,
      "Materials": 12.6,
      "Packaging": 9.0,
      "Transport": 8.1
    },
    "Photochemical ozone formation": {
      "Energy and finishing": 67.4,
      "Materials": 17.7,
      "Packaging": 7.6,
      "Transport": 7.3
    },
    "Resource use, fossils": {
      "Energy and finishing": 66.4,
      "Materials": 12.1,
      "Packaging": 13.0,
      "Transport": 8.5
    },
    "Resource use, minerals and metals": {
      "Energy and finishing": 51.5,
      "Materials": 35.1,
      "Packaging": 9.0,
      "Transport": 4.3
    },
    "Water use": {
      "Energy and finishing": 60.2,
      "Materials": 13.9,
      "Packaging": 23.1,
      "Transport": 2.8
    }
  },
  "group_results": [
    {
      "category": "Acidification",
      "group": "Energy and finishing",
      "unit": "mol H+ eq",
      "amount": "0.0099",
      "amount_value": 0.0099,
      "share_pct": 53.5
    },
    {
      "category": "Acidification",
      "group": "Materials",
      "unit": "mol H+ eq",
      "amount": "0.0045",
      "amount_value": 0.0045,
      "share_pct": 24.3
    },
    {
      "category": "Acidification",
      "group": "Packaging",
      "unit": "mol H+ eq",
      "amount": "0.0027",
      "amount_value": 0.0027,
      "share_pct": 14.6
    },
    {
      "category": "Acidification",
      "group": "Transport",
      "unit": "mol H+ eq",
      "amount": "0.0014",
      "amount_value": 0.0014,
      "share_pct": 7.6
    },
    {
      "category": "Climate change",
      "group": "Energy and finishing",
      "unit": "kg CO2 eq",
      "amount": "2.892",
      "amount_value": 2.8917,
      "share_pct": 61.1
    },
    {
      "category": "Climate change",
      "group": "Materials",
      "unit": "kg CO2 eq",
      "amount": "0.747",
      "amount_value": 0.747,
      "share_pct": 15.8
    },
    {
      "category": "Climate change",
      "group": "Packaging",
      "unit": "kg CO2 eq",
      "amount": "0.68",
      "amount_value": 0.68,
      "share_pct": 14.4
    },
    {
      "category": "Climate change",
      "group": "Transport",
      "unit": "kg CO2 eq",
      "amount": "0.4104",
      "amount_value": 0.4104,
      "share_pct": 8.7
    },
    {
      "category": "Ecotoxicity, freshwater",
      "group": "Energy and finishing",
      "unit": "CTUe",
      "amount": "15.3",
      "amount_value": 15.3,
      "share_pct": 41.2
    },
    {
      "category": "Ecotoxicity, freshwater",
      "group": "Materials",
      "unit": "CTUe",
      "amount": "13.8",
      "amount_value": 13.8,
      "share_pct": 37.2
    },
    {
      "category": "Ecotoxicity, freshwater",
      "group": "Packaging",
      "unit": "CTUe",
      "amount": "5.4",
      "amount_value": 5.4,
      "share_pct": 14.6
    },
    {
      "category": "Ecotoxicity, freshwater",
      "group": "Transport",
      "unit": "CTUe",
      "amount": "2.6",
      "amount_value": 2.6,
      "share_pct": 7.0
    },
    {
      "category": "Particulate matter",
      "group": "Energy and finishing",
      "unit": "disease inc.",
      "amount": "7.1 × 10⁻⁸",
      "amount_value": 7.1e-08,
      "share_pct": 29.7
    },
    {
      "category": "Particulate matter",
      "group": "Materials",
      "unit": "disease inc.",
      "amount": "1.02 × 10⁻⁷",
      "amount_value": 1.02e-07,
      "share_pct": 42.7
    },
    {
      "category": "Particulate matter",
      "group": "Packaging",
      "unit": "disease inc.",
      "amount": "3.6 × 10⁻⁸",
      "amount_value": 3.6e-08,
      "share_pct": 15.1
    },
    {
      "category": "Particulate matter",
      "group": "Transport",
      "unit": "disease inc.",
      "amount": "3 × 10⁻⁸",
      "amount_value": 3e-08,
      "share_pct": 12.6
    },
    {
      "category": "Eutrophication, marine",
      "group": "Energy and finishing",
      "unit": "kg N eq",
      "amount": "0.0017",
      "amount_value": 0.0017,
      "share_pct": 37.8
    },
    {
      "category": "Eutrophication, marine",
      "group": "Materials",
      "unit": "kg N eq",
      "amount": "0.0012",
      "amount_value": 0.0012,
      "share_pct": 26.7
    },
    {
      "category": "Eutrophication, marine",
      "group": "Packaging",
      "unit": "kg N eq",
      "amount": "0.0012",
      "amount_value": 0.0012,
      "share_pct": 26.7
    },
    {
      "category": "Eutrophication, marine",
      "group": "Transport",
      "unit": "kg N eq",
      "amount": "4 × 10⁻⁴",
      "amount_value": 0.0004,
      "share_pct": 8.9
    },
    {
      "category": "Eutrophication, freshwater",
      "group": "Energy and finishing",
      "unit": "kg P eq",
      "amount": "4.4 × 10⁻⁴",
      "amount_value": 0.00044,
      "share_pct": 42.3
    },
    {
      "category": "Eutrophication, freshwater",
      "group": "Materials",
      "unit": "kg P eq",
      "amount": "3.6 × 10⁻⁴",
      "amount_value": 0.00036,
      "share_pct": 34.6
    },
    {
      "category": "Eutrophication, freshwater",
      "group": "Packaging",
      "unit": "kg P eq",
      "amount": "2.1 × 10⁻⁴",
      "amount_value": 0.00021,
      "share_pct": 20.2
    },
    {
      "category": "Eutrophication, freshwater",
      "group": "Transport",
      "unit": "kg P eq",
      "amount": "3 × 10⁻⁵",
      "amount_value": 3e-05,
      "share_pct": 2.9
    },
    {
      "category": "Eutrophication, terrestrial",
      "group": "Energy and finishing",
      "unit": "mol N eq",
      "amount": "0.017",
      "amount_value": 0.017,
      "share_pct": 41.0
    },
    {
      "category": "Eutrophication, terrestrial",
      "group": "Materials",
      "unit": "mol N eq",
      "amount": "0.0125",
      "amount_value": 0.0125,
      "share_pct": 30.1
    },
    {
      "category": "Eutrophication, terrestrial",
      "group": "Packaging",
      "unit": "mol N eq",
      "amount": "0.0075",
      "amount_value": 0.0075,
      "share_pct": 18.1
    },
    {
      "category": "Eutrophication, terrestrial",
      "group": "Transport",
      "unit": "mol N eq",
      "amount": "0.0045",
      "amount_value": 0.0045,
      "share_pct": 10.8
    },
    {
      "category": "Human toxicity, cancer",
      "group": "Energy and finishing",
      "unit": "CTUh",
      "amount": "1.07 × 10⁻⁹",
      "amount_value": 1.07e-09,
      "share_pct": 24.0
    },
    {
      "category": "Human toxicity, cancer",
      "group": "Materials",
      "unit": "CTUh",
      "amount": "2.87 × 10⁻⁹",
      "amount_value": 2.87e-09,
      "share_pct": 64.3
    },
    {
      "category": "Human toxicity, cancer",
      "group": "Packaging",
      "unit": "CTUh",
      "amount": "3.3 × 10⁻¹⁰",
      "amount_value": 3.3e-10,
      "share_pct": 7.4
    },
    {
      "category": "Human toxicity, cancer",
      "group": "Transport",
      "unit": "CTUh",
      "amount": "1.9 × 10⁻¹⁰",
      "amount_value": 1.9e-10,
      "share_pct": 4.3
    },
    {
      "category": "Human toxicity, non-cancer",
      "group": "Energy and finishing",
      "unit": "CTUh",
      "amount": "1.9 × 10⁻⁸",
      "amount_value": 1.9e-08,
      "share_pct": 39.7
    },
    {
      "category": "Human toxicity, non-cancer",
      "group": "Materials",
      "unit": "CTUh",
      "amount": "1.65 × 10⁻⁸",
      "amount_value": 1.65e-08,
      "share_pct": 34.5
    },
    {
      "category": "Human toxicity, non-cancer",
      "group": "Packaging",
      "unit": "CTUh",
      "amount": "8 × 10⁻⁹",
      "amount_value": 8e-09,
      "share_pct": 16.7
    },
    {
      "category": "Human toxicity, non-cancer",
      "group": "Transport",
      "unit": "CTUh",
      "amount": "4.3 × 10⁻⁹",
      "amount_value": 4.3e-09,
      "share_pct": 9.0
    },
    {
      "category": "Ionising radiation",
      "group": "Energy and finishing",
      "unit": "kBq U-235 eq",
      "amount": "0.163",
      "amount_value": 0.163,
      "share_pct": 62.9
    },
    {
      "category": "Ionising radiation",
      "group": "Materials",
      "unit": "kBq U-235 eq",
      "amount": "0.04",
      "amount_value": 0.04,
      "share_pct": 15.4
    },
    {
      "category": "Ionising radiation",
      "group": "Packaging",
      "unit": "kBq U-235 eq",
      "amount": "0.05",
      "amount_value": 0.05,
      "share_pct": 19.3
    },
    {
      "category": "Ionising radiation",
      "group": "Transport",
      "unit": "kBq U-235 eq",
      "amount": "0.006",
      "amount_value": 0.006,
      "share_pct": 2.3
    },
    {
      "category": "Land use",
      "group": "Energy and finishing",
      "unit": "Pt",
      "amount": "14.4",
      "amount_value": 14.4,
      "share_pct": 5.1
    },
    {
      "category": "Land use",
      "group": "Materials",
      "unit": "Pt",
      "amount": "218.5",
      "amount_value": 218.5,
      "share_pct": 77.5
    },
    {
      "category": "Land use",
      "group": "Packaging",
      "unit": "Pt",
      "amount": "45",
      "amount_value": 45.0,
      "share_pct": 16.0
    },
    {
      "category": "Land use",
      "group": "Transport",
      "unit": "Pt",
      "amount": "4.2",
      "amount_value": 4.2,
      "share_pct": 1.5
    },
    {
      "category": "Ozone depletion",
      "group": "Energy and finishing",
      "unit": "kg CFC11 eq",
      "amount": "7.8 × 10⁻⁸",
      "amount_value": 7.8e-08,
      "share_pct": 70.3
    },
    {
      "category": "Ozone depletion",
      "group": "Materials",
      "unit": "kg CFC11 eq",
      "amount": "1.4 × 10⁻⁸",
      "amount_value": 1.4e-08,
      "share_pct": 12.6
    },
    {
      "category": "Ozone depletion",
      "group": "Packaging",
      "unit": "kg CFC11 eq",
      "amount": "1 × 10⁻⁸",
      "amount_value": 1e-08,
      "share_pct": 9.0
    },
    {
      "category": "Ozone depletion",
      "group": "Transport",
      "unit": "kg CFC11 eq",
      "amount": "9 × 10⁻⁹",
      "amount_value": 9e-09,
      "share_pct": 8.1
    },
    {
      "category": "Photochemical ozone formation",
      "group": "Energy and finishing",
      "unit": "kg NMVOC eq",
      "amount": "0.0194",
      "amount_value": 0.0194,
      "share_pct": 67.4
    },
    {
      "category": "Photochemical ozone formation",
      "group": "Materials",
      "unit": "kg NMVOC eq",
      "amount": "0.0051",
      "amount_value": 0.0051,
      "share_pct": 17.7
    },
    {
      "category": "Photochemical ozone formation",
      "group": "Packaging",
      "unit": "kg NMVOC eq",
      "amount": "0.0022",
      "amount_value": 0.0022,
      "share_pct": 7.6
    },
    {
      "category": "Photochemical ozone formation",
      "group": "Transport",
      "unit": "kg NMVOC eq",
      "amount": "0.0021",
      "amount_value": 0.0021,
      "share_pct": 7.3
    },
    {
      "category": "Resource use, fossils",
      "group": "Energy and finishing",
      "unit": "MJ",
      "amount": "46.8",
      "amount_value": 46.8,
      "share_pct": 66.4
    },
    {
      "category": "Resource use, fossils",
      "group": "Materials",
      "unit": "MJ",
      "amount": "8.5",
      "amount_value": 8.5,
      "share_pct": 12.1
    },
    {
      "category": "Resource use, fossils",
      "group": "Packaging",
      "unit": "MJ",
      "amount": "9.2",
      "amount_value": 9.2,
      "share_pct": 13.0
    },
    {
      "category": "Resource use, fossils",
      "group": "Transport",
      "unit": "MJ",
      "amount": "6",
      "amount_value": 6.0,
      "share_pct": 8.5
    },
    {
      "category": "Resource use, minerals and metals",
      "group": "Energy and finishing",
      "unit": "kg Sb eq",
      "amount": "1.54 × 10⁻⁵",
      "amount_value": 1.54e-05,
      "share_pct": 51.5
    },
    {
      "category": "Resource use, minerals and metals",
      "group": "Materials",
      "unit": "kg Sb eq",
      "amount": "1.05 × 10⁻⁵",
      "amount_value": 1.05e-05,
      "share_pct": 35.1
    },
    {
      "category": "Resource use, minerals and metals",
      "group": "Packaging",
      "unit": "kg Sb eq",
      "amount": "2.7 × 10⁻⁶",
      "amount_value": 2.7e-06,
      "share_pct": 9.0
    },
    {
      "category": "Resource use, minerals and metals",
      "group": "Transport",
      "unit": "kg Sb eq",
      "amount": "1.3 × 10⁻⁶",
      "amount_value": 1.3e-06,
      "share_pct": 4.3
    },
    {
      "category": "Water use",
      "group": "Energy and finishing",
      "unit": "m3 depriv.",
      "amount": "0.65",
      "amount_value": 0.65,
      "share_pct": 60.2
    },
    {
      "category": "Water use",
      "group": "Materials",
      "unit": "m3 depriv.",
      "amount": "0.15",
      "amount_value": 0.15,
      "share_pct": 13.9
    },
    {
      "category": "Water use",
      "group": "Packaging",
      "unit": "m3 depriv.",
      "amount": "0.25",
      "amount_value": 0.25,
      "share_pct": 23.1
    },
    {
      "category": "Water use",
      "group": "Transport",
      "unit": "m3 depriv.",
      "amount": "0.03",
      "amount_value": 0.03,
      "share_pct": 2.8
    }
  ],
  "provenance": {
    "lcareport_version": "0.7.0",
    "files": [
      {
        "use": "Results file",
        "name": "chair.xlsx",
        "sha256": "8a772b91c882291af49576abc5a0b01c58c36fe7ec5fe1d4513cd626c6bc138e"
      },
      {
        "use": "Groups",
        "name": "groups.csv",
        "sha256": "d94adffb5ed48f2f0b31ed13319befc2bdf828f585ed00342d4b9420aef60ad7"
      },
      {
        "use": "File of the other method",
        "name": "chair_ReCiPe2016.xlsx",
        "sha256": "821b8cfa473d0f06bb9229b32777bf7559888466c70b1d8fe118041d790733a9"
      },
      {
        "use": "Life cycle stages",
        "name": "stages.csv",
        "sha256": "a54458b9922609b86b150545fcd31b57f15b835744254accef237020cb40768c"
      },
      {
        "use": "Data quality scores",
        "name": "data_quality.csv",
        "sha256": "94f5161ea24cf47b2d4de9c3b759dec0cf1104214d4166ae0ceeb49bb0256225"
      },
      {
        "use": "Scenarios",
        "name": "scenarios.csv",
        "sha256": "327f4847e29357ce1efae7d7e08d19d290547b444f3b571e03906821fa12a651"
      },
      {
        "use": "Model variant",
        "name": "without_wood_credit.xlsx",
        "sha256": "5774f20f4deaae71ecf17831a605bb7d16bee6eaff36ad31eeb31bfcdcd31fe4"
      },
      {
        "use": "Answers to the questions",
        "name": "answers.csv",
        "sha256": "7c62c57ec0892bea636be186aa3ec479c4c39393f340ffa825ba54e7706d9e76"
      }
    ]
  },
  "variants": [
    {
      "variant": "without wood credit",
      "results": [
        {
          "category": "Acidification",
          "unit": "mol H+ eq",
          "result": "0.0206",
          "result_value": 0.0206,
          "change_pct": 11.4,
          "beyond": false
        },
        {
          "category": "Climate change",
          "unit": "kg CO2 eq",
          "result": "5.144",
          "result_value": 5.1441,
          "change_pct": 8.8,
          "beyond": false
        },
        {
          "category": "Ecotoxicity, freshwater",
          "unit": "CTUe",
          "result": "39.3",
          "result_value": 39.3,
          "change_pct": 5.9,
          "beyond": false
        },
        {
          "category": "Particulate matter",
          "unit": "disease inc.",
          "result": "2.71 × 10⁻⁷",
          "result_value": 2.71e-07,
          "change_pct": 13.4,
          "beyond": false
        },
        {
          "category": "Eutrophication, marine",
          "unit": "kg N eq",
          "result": "0.005",
          "result_value": 0.005,
          "change_pct": 11.1,
          "beyond": false
        },
        {
          "category": "Eutrophication, freshwater",
          "unit": "kg P eq",
          "result": "0.00108",
          "result_value": 0.00108,
          "change_pct": 3.8,
          "beyond": false
        },
        {
          "category": "Eutrophication, terrestrial",
          "unit": "mol N eq",
          "result": "0.0477",
          "result_value": 0.0477,
          "change_pct": 14.9,
          "beyond": false
        },
        {
          "category": "Human toxicity, cancer",
          "unit": "CTUh",
          "result": "4.6 × 10⁻⁹",
          "result_value": 4.6e-09,
          "change_pct": 3.1,
          "beyond": false
        },
        {
          "category": "Human toxicity, non-cancer",
          "unit": "CTUh",
          "result": "5.13 × 10⁻⁸",
          "result_value": 5.13e-08,
          "change_pct": 7.3,
          "beyond": false
        },
        {
          "category": "Ionising radiation",
          "unit": "kBq U-235 eq",
          "result": "0.269",
          "result_value": 0.269,
          "change_pct": 3.9,
          "beyond": null
        },
        {
          "category": "Land use",
          "unit": "Pt",
          "result": "377.1",
          "result_value": 377.1,
          "change_pct": 33.7,
          "beyond": null
        },
        {
          "category": "Ozone depletion",
          "unit": "kg CFC11 eq",
          "result": "1.16 × 10⁻⁷",
          "result_value": 1.16e-07,
          "change_pct": 4.5,
          "beyond": null
        },
        {
          "category": "Photochemical ozone formation",
          "unit": "kg NMVOC eq",
          "result": "0.0314",
          "result_value": 0.0314,
          "change_pct": 9.0,
          "beyond": null
        },
        {
          "category": "Resource use, fossils",
          "unit": "MJ",
          "result": "75.3",
          "result_value": 75.3,
          "change_pct": 6.8,
          "beyond": false
        },
        {
          "category": "Resource use, minerals and metals",
          "unit": "kg Sb eq",
          "result": "3.08 × 10⁻⁵",
          "result_value": 3.08e-05,
          "change_pct": 3.0,
          "beyond": null
        },
        {
          "category": "Water use",
          "unit": "m3 depriv.",
          "result": "1.13",
          "result_value": 1.13,
          "change_pct": 4.6,
          "beyond": null
        }
      ],
      "main": {
        "category": "Climate change",
        "contributor": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
        "unit": "kg CO2 eq",
        "amount": "1.175",
        "amount_value": 1.175,
        "share_pct": 22.8,
        "of_what": ""
      },
      "same_main": true,
      "changed_count": 0,
      "relevant": {
        "categories": [
          "Climate change",
          "Resource use, fossils",
          "Particulate matter",
          "Photochemical ozone formation",
          "Resource use, minerals and metals",
          "Land use"
        ],
        "added": [],
        "left_out": [
          "Acidification"
        ]
      }
    }
  ],
  "interpretation": {
    "test_pct": 10.0,
    "sources": {
      "iso": "ISO 14044:2006, 4.5.3 and 4.5.4",
      "pef": "Commission Recommendation (EU) 2021/2279, Annex I, sections 6.2 and 6.4",
      "comparisons": "ISO 14044:2006, 4.4.5",
      "differences": "Humbert et al. 2009, section 2.4",
      "paper": "Humbert et al. 2009",
      "processes": "Annex I, 6.3.3",
      "categories_list": "Annex I, 6.3.1"
    },
    "counts": {},
    "process_threshold_pct": 80.0,
    "main": {
      "category": "Climate change",
      "first": "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
      "second": "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
      "fall_pct": 24.6,
      "rise_pct": 32.6
    },
    "credits": [
      {
        "category": "Land use",
        "contributor": "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U",
        "effect_pct": 11.0,
        "negative_total": false
      }
    ],
    "cancel": [],
    "pef_end": {
      "last": "Acidification",
      "before_pct": 79.7,
      "next": "Eutrophication, freshwater",
      "rise_pct": 13.9
    },
    "where": {
      "category": "Climate change",
      "processes": [
        "Electricity, medium voltage {IT}| market for electricity, medium voltage | Cut-off, U",
        "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
        "Heat, natural gas {Europe without Switzerland}| market for heat | Cut-off, U",
        "Corrugated board box {RER}| market for corrugated board box | Cut-off, U",
        "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
        "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U"
      ],
      "together_pct": 84.3,
      "of_what": " of the sum of absolute values"
    },
    "across": {
      "processes": [
        "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U",
        "Steel, low-alloyed {GLO}| market for steel, low-alloyed | Cut-off, U",
        "Sawnwood, beech, kiln dried {RER}| market for sawnwood, beech | Cut-off, U"
      ],
      "count": 6,
      "of": 7
    },
    "best_scenario": {
      "scenario": "Both changes",
      "category": "Climate change",
      "change_pct": -23.0
    },
    "tradeoffs": [],
    "scenarios_compared": 3,
    "significance": [
      {
        "limit": "10%",
        "limit_pct": 10.0,
        "factor": null,
        "paper": [
          "global warming",
          "energy"
        ],
        "categories": [
          "Climate change",
          "Resource use, fossils"
        ]
      },
      {
        "limit": "30%",
        "limit_pct": 30.0,
        "factor": null,
        "paper": [
          "acidification",
          "respiratory inorganics",
          "eutrophication"
        ],
        "categories": [
          "Acidification",
          "Particulate matter",
          "Eutrophication, marine",
          "Eutrophication, freshwater",
          "Eutrophication, terrestrial"
        ]
      },
      {
        "limit": "factor 10",
        "limit_pct": null,
        "factor": 10.0,
        "paper": [
          "toxicity"
        ],
        "categories": [
          "Ecotoxicity, freshwater",
          "Human toxicity, cancer",
          "Human toxicity, non-cancer"
        ]
      },
      {
        "limit": "no limit",
        "limit_pct": null,
        "factor": null,
        "paper": [],
        "categories": [
          "Ionising radiation",
          "Land use",
          "Ozone depletion",
          "Photochemical ozone formation",
          "Resource use, minerals and metals",
          "Water use"
        ]
      }
    ],
    "checks": {
      "ran": [
        "zero",
        "settings",
        "empty",
        "models",
        "quality"
      ],
      "zero_categories": [],
      "empty_processes": [],
      "excluded": [],
      "system_models": {},
      "weak_data": [
        "Acrylic varnish, without water {RER}| market for acrylic varnish | Cut-off, U"
      ]
    },
    "limits": []
  },
  "sections": {
    "scenarios": "ISO 14044:2006, 4.5.3.3; Annex I, 6.2 (b)",
    "variants": "ISO 14044:2006, 4.5.3.3; Annex I, 6.2 (b)",
    "comparison": "Annex I, 6.2 (b)",
    "solid": "ISO 14044:2006, 4.5.3.3; Annex I, 6.2 (b)",
    "solid_products": "Annex I, 6.2 (b)",
    "checks": "ISO 14044:2006, 4.5.3.2 and 4.5.3.4; Annex I, 6.2 (a) and (c)",
    "conclusions": "ISO 14044:2006, 4.5.4; Annex I, 6.4",
    "paper": "Humbert et al. 2009, section 2.4",
    "annexes": "Commission Recommendation (EU) 2021/2279",
    "reference": "Humbert S, Rossi V, Margni M, Jolliet O, Loerincik Y (2009). Life cycle assessment of two baby food packaging alternatives: glass jars vs. plastic pots. Int J Life Cycle Assess 14:95-106"
  }
}
```
