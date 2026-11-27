# Brief for a language-model interpretation

Write a short interpretation of these LCA results for a decision maker.

- Use only the numbers and names in the JSON below. Do not compute new numbers.
- In every sentence that gives a number, name the impact category and the process (or scenario) it belongs to.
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
  "method": "Example method A",
  "indicator": "Characterization",
  "product": "1 t of waste treated (invented example)",
  "categories": 8,
  "subindicators": [
    "Climate change - Fossil",
    "Climate change - Biogenic",
    "Climate change - Land use and LU change"
  ],
  "subindicators_count": 3,
  "contributors": 7,
  "credits": true,
  "warnings": [],
  "top": [
    {
      "category": "Climate change",
      "unit": "kg CO2 eq",
      "rank": 1,
      "contributor": "Diesel, burned in machinery",
      "share_pct": 43.4,
      "share_abs_pct": 37.9,
      "effect_pct": 4.34
    },
    {
      "category": "Climate change",
      "unit": "kg CO2 eq",
      "rank": 2,
      "contributor": "Refrigerant, fugitive emission",
      "share_pct": 21.7,
      "share_abs_pct": 18.9,
      "effect_pct": 2.17
    },
    {
      "category": "Climate change",
      "unit": "kg CO2 eq",
      "rank": 3,
      "contributor": "Hazardous waste, incineration",
      "share_pct": 14.5,
      "share_abs_pct": 12.6,
      "effect_pct": 1.45
    },
    {
      "category": "Acidification",
      "unit": "mol H+ eq",
      "rank": 1,
      "contributor": "Diesel, burned in machinery",
      "share_pct": 64.7,
      "share_abs_pct": 59.5,
      "effect_pct": 6.47
    },
    {
      "category": "Acidification",
      "unit": "mol H+ eq",
      "rank": 2,
      "contributor": "Commuting, passenger car",
      "share_pct": 17.2,
      "share_abs_pct": 15.9,
      "effect_pct": 1.72
    },
    {
      "category": "Acidification",
      "unit": "mol H+ eq",
      "rank": 3,
      "contributor": "Electricity, medium voltage",
      "share_pct": 12.9,
      "share_abs_pct": 11.9,
      "effect_pct": 1.29
    },
    {
      "category": "Ecotoxicity, freshwater",
      "unit": "CTUe",
      "rank": 1,
      "contributor": "Hazardous waste, incineration",
      "share_pct": 75.8,
      "share_abs_pct": 68.8,
      "effect_pct": 7.58
    },
    {
      "category": "Ecotoxicity, freshwater",
      "unit": "CTUe",
      "rank": 2,
      "contributor": "Diesel, burned in machinery",
      "share_pct": 15.2,
      "share_abs_pct": 13.8,
      "effect_pct": 1.52
    },
    {
      "category": "Ecotoxicity, freshwater",
      "unit": "CTUe",
      "rank": 3,
      "contributor": "Commuting, passenger car",
      "share_pct": 10.1,
      "share_abs_pct": 9.2,
      "effect_pct": 1.01
    },
    {
      "category": "Human toxicity, cancer",
      "unit": "CTUh",
      "rank": 1,
      "contributor": "Hazardous waste, incineration",
      "share_pct": 68.2,
      "share_abs_pct": 62.5,
      "effect_pct": 6.82
    },
    {
      "category": "Human toxicity, cancer",
      "unit": "CTUh",
      "rank": 2,
      "contributor": "Diesel, burned in machinery",
      "share_pct": 17.0,
      "share_abs_pct": 15.6,
      "effect_pct": 1.7
    },
    {
      "category": "Human toxicity, cancer",
      "unit": "CTUh",
      "rank": 3,
      "contributor": "Commuting, passenger car",
      "share_pct": 11.4,
      "share_abs_pct": 10.4,
      "effect_pct": 1.14
    },
    {
      "category": "Particulate matter",
      "unit": "disease inc.",
      "rank": 1,
      "contributor": "Diesel, burned in machinery",
      "share_pct": 58.0,
      "share_abs_pct": 54.8,
      "effect_pct": 5.8
    },
    {
      "category": "Particulate matter",
      "unit": "disease inc.",
      "rank": 2,
      "contributor": "Commuting, passenger car",
      "share_pct": 23.2,
      "share_abs_pct": 21.9,
      "effect_pct": 2.32
    },
    {
      "category": "Particulate matter",
      "unit": "disease inc.",
      "rank": 3,
      "contributor": "Electricity, medium voltage",
      "share_pct": 11.6,
      "share_abs_pct": 11.0,
      "effect_pct": 1.16
    },
    {
      "category": "Land use",
      "unit": "Pt",
      "rank": 1,
      "contributor": "Commuting, passenger car",
      "share_pct": 41.7,
      "share_abs_pct": 41.7,
      "effect_pct": 4.17
    },
    {
      "category": "Land use",
      "unit": "Pt",
      "rank": 2,
      "contributor": "Diesel, burned in machinery",
      "share_pct": 23.8,
      "share_abs_pct": 23.8,
      "effect_pct": 2.38
    },
    {
      "category": "Land use",
      "unit": "Pt",
      "rank": 3,
      "contributor": "Electricity, medium voltage",
      "share_pct": 17.9,
      "share_abs_pct": 17.9,
      "effect_pct": 1.79
    },
    {
      "category": "Water use",
      "unit": "m3 depriv.",
      "rank": 1,
      "contributor": "Electricity, medium voltage",
      "share_pct": 41.0,
      "share_abs_pct": 39.0,
      "effect_pct": 4.1
    },
    {
      "category": "Water use",
      "unit": "m3 depriv.",
      "rank": 2,
      "contributor": "Diesel, burned in machinery",
      "share_pct": 20.5,
      "share_abs_pct": 19.5,
      "effect_pct": 2.05
    },
    {
      "category": "Water use",
      "unit": "m3 depriv.",
      "rank": 3,
      "contributor": "Hazardous waste, incineration",
      "share_pct": 15.4,
      "share_abs_pct": 14.6,
      "effect_pct": 1.54
    },
    {
      "category": "Resource use, fossils",
      "unit": "MJ",
      "rank": 1,
      "contributor": "Diesel, burned in machinery",
      "share_pct": 63.6,
      "share_abs_pct": 59.1,
      "effect_pct": 6.36
    },
    {
      "category": "Resource use, fossils",
      "unit": "MJ",
      "rank": 2,
      "contributor": "Commuting, passenger car",
      "share_pct": 17.8,
      "share_abs_pct": 16.5,
      "effect_pct": 1.78
    },
    {
      "category": "Resource use, fossils",
      "unit": "MJ",
      "rank": 3,
      "contributor": "Electricity, medium voltage",
      "share_pct": 11.5,
      "share_abs_pct": 10.6,
      "effect_pct": 1.15
    }
  ],
  "sensitivity": {
    "change_pct": 10.0
  },
  "clusters": {
    "silhouette": 0.71,
    "groups_chosen": 2,
    "tolerance": 0.02,
    "scores": [
      {
        "groups": 2,
        "silhouette": 0.71
      },
      {
        "groups": 3,
        "silhouette": 0.61
      },
      {
        "groups": 4,
        "silhouette": 0.65
      },
      {
        "groups": 5,
        "silhouette": 0.61
      },
      {
        "groups": 6,
        "silhouette": 0.48
      },
      {
        "groups": 7,
        "silhouette": 0.23
      }
    ],
    "close": [],
    "groups": [
      {
        "group": 1,
        "categories": [
          "Climate change",
          "Acidification",
          "Particulate matter",
          "Land use",
          "Water use",
          "Resource use, fossils"
        ],
        "drivers": [
          "Diesel, burned in machinery",
          "Commuting, passenger car"
        ]
      },
      {
        "group": 2,
        "categories": [
          "Ecotoxicity, freshwater",
          "Human toxicity, cancer"
        ],
        "drivers": [
          "Hazardous waste, incineration",
          "Diesel, burned in machinery"
        ]
      }
    ]
  },
  "pef": {
    "source": "Commission Recommendation (EU) 2021/2279, Annex I, section 6.3",
    "single_score": "0.103",
    "unit": "Pt",
    "category_threshold_pct": 80,
    "minimum_categories": 3,
    "process_threshold_pct": 80,
    "categories": [
      {
        "category": "Climate change",
        "share_pct": 30.1,
        "cumulative_pct": 30.1,
        "most_relevant": true
      },
      {
        "category": "Resource use, fossils",
        "share_pct": 21.4,
        "cumulative_pct": 51.5,
        "most_relevant": true
      },
      {
        "category": "Particulate matter",
        "share_pct": 15.5,
        "cumulative_pct": 67.0,
        "most_relevant": true
      },
      {
        "category": "Water use",
        "share_pct": 8.7,
        "cumulative_pct": 75.7,
        "most_relevant": true
      },
      {
        "category": "Ecotoxicity, freshwater",
        "share_pct": 7.8,
        "cumulative_pct": 83.5,
        "most_relevant": true
      },
      {
        "category": "Human toxicity, cancer",
        "share_pct": 6.8,
        "cumulative_pct": 90.3,
        "most_relevant": false
      },
      {
        "category": "Acidification",
        "share_pct": 5.8,
        "cumulative_pct": 96.1,
        "most_relevant": false
      },
      {
        "category": "Land use",
        "share_pct": 3.9,
        "cumulative_pct": 100.0,
        "most_relevant": false
      }
    ],
    "most_relevant_categories": [
      "Climate change",
      "Resource use, fossils",
      "Particulate matter",
      "Water use",
      "Ecotoxicity, freshwater"
    ],
    "relevant_total_pct": 83.5,
    "processes": [
      {
        "category": "Climate change",
        "contributor": "Diesel, burned in machinery",
        "share_abs_pct": 37.9,
        "cumulative_pct": 37.9,
        "group": "process"
      },
      {
        "category": "Climate change",
        "contributor": "Refrigerant, fugitive emission",
        "share_abs_pct": 18.9,
        "cumulative_pct": 56.8,
        "group": "process"
      },
      {
        "category": "Climate change",
        "contributor": "Hazardous waste, incineration",
        "share_abs_pct": 12.6,
        "cumulative_pct": 69.5,
        "group": "process"
      },
      {
        "category": "Climate change",
        "contributor": "Commuting, passenger car",
        "share_abs_pct": 10.5,
        "cumulative_pct": 80.0,
        "group": "workforce"
      },
      {
        "category": "Climate change",
        "contributor": "Electricity, medium voltage",
        "share_abs_pct": 8.4,
        "cumulative_pct": 88.4,
        "group": "process"
      },
      {
        "category": "Resource use, fossils",
        "contributor": "Diesel, burned in machinery",
        "share_abs_pct": 59.1,
        "cumulative_pct": 59.1,
        "group": "process"
      },
      {
        "category": "Resource use, fossils",
        "contributor": "Commuting, passenger car",
        "share_abs_pct": 16.5,
        "cumulative_pct": 75.7,
        "group": "workforce"
      },
      {
        "category": "Resource use, fossils",
        "contributor": "Electricity, medium voltage",
        "share_abs_pct": 10.6,
        "cumulative_pct": 86.3,
        "group": "process"
      },
      {
        "category": "Particulate matter",
        "contributor": "Diesel, burned in machinery",
        "share_abs_pct": 54.8,
        "cumulative_pct": 54.8,
        "group": "process"
      },
      {
        "category": "Particulate matter",
        "contributor": "Commuting, passenger car",
        "share_abs_pct": 21.9,
        "cumulative_pct": 76.7,
        "group": "workforce"
      },
      {
        "category": "Particulate matter",
        "contributor": "Electricity, medium voltage",
        "share_abs_pct": 11.0,
        "cumulative_pct": 87.7,
        "group": "process"
      },
      {
        "category": "Water use",
        "contributor": "Electricity, medium voltage",
        "share_abs_pct": 39.0,
        "cumulative_pct": 39.0,
        "group": "process"
      },
      {
        "category": "Water use",
        "contributor": "Diesel, burned in machinery",
        "share_abs_pct": 19.5,
        "cumulative_pct": 58.5,
        "group": "process"
      },
      {
        "category": "Water use",
        "contributor": "Hazardous waste, incineration",
        "share_abs_pct": 14.6,
        "cumulative_pct": 73.2,
        "group": "process"
      },
      {
        "category": "Water use",
        "contributor": "Protective equipment",
        "share_abs_pct": 14.6,
        "cumulative_pct": 87.8,
        "group": "workforce"
      },
      {
        "category": "Ecotoxicity, freshwater",
        "contributor": "Hazardous waste, incineration",
        "share_abs_pct": 68.8,
        "cumulative_pct": 68.8,
        "group": "process"
      },
      {
        "category": "Ecotoxicity, freshwater",
        "contributor": "Diesel, burned in machinery",
        "share_abs_pct": 13.8,
        "cumulative_pct": 82.6,
        "group": "process"
      }
    ],
    "warnings": [],
    "stage_source": "Annex I, Table 27 and section 6.3.5",
    "stage_threshold_pct": 80,
    "use_stage_limit_pct": 50,
    "stages": [
      {
        "category": "Climate change",
        "run": "all stages",
        "stage": "Operation",
        "share_pct": 74.7,
        "cumulative_pct": 74.7
      },
      {
        "category": "Climate change",
        "run": "all stages",
        "stage": "Workforce",
        "share_pct": 18.1,
        "cumulative_pct": 92.8
      },
      {
        "category": "Resource use, fossils",
        "run": "all stages",
        "stage": "Operation",
        "share_pct": 75.1,
        "cumulative_pct": 75.1
      },
      {
        "category": "Resource use, fossils",
        "run": "all stages",
        "stage": "Workforce",
        "share_pct": 18.6,
        "cumulative_pct": 93.6
      },
      {
        "category": "Particulate matter",
        "run": "all stages",
        "stage": "Operation",
        "share_pct": 69.6,
        "cumulative_pct": 69.6
      },
      {
        "category": "Particulate matter",
        "run": "all stages",
        "stage": "Workforce",
        "share_pct": 24.6,
        "cumulative_pct": 94.2
      },
      {
        "category": "Water use",
        "run": "all stages",
        "stage": "Operation",
        "share_pct": 61.5,
        "cumulative_pct": 61.5
      },
      {
        "category": "Water use",
        "run": "all stages",
        "stage": "Workforce",
        "share_pct": 25.6,
        "cumulative_pct": 87.2
      },
      {
        "category": "Ecotoxicity, freshwater",
        "run": "all stages",
        "stage": "Residues",
        "share_pct": 75.8,
        "cumulative_pct": 75.8
      },
      {
        "category": "Ecotoxicity, freshwater",
        "run": "all stages",
        "stage": "Operation",
        "share_pct": 17.7,
        "cumulative_pct": 93.4
      }
    ],
    "data_quality": {
      "source": "Annex I, sections 4.6.5.1 and 4.6.5.8",
      "formula": "DQR = (TeR + GeR + TiR + P) / 4",
      "scale": "from 1 (excellent) to 5 (poor)",
      "processes": [
        {
          "contributor": "Diesel, burned in machinery",
          "weight_pct": 42.5,
          "TeR": 2.0,
          "GeR": 2.0,
          "TiR": 1.0,
          "P": 2.0,
          "dqr": 1.75,
          "level": "very good"
        },
        {
          "contributor": "Hazardous waste, incineration",
          "weight_pct": 19.6,
          "TeR": 3.0,
          "GeR": 3.0,
          "TiR": 2.0,
          "P": 3.0,
          "dqr": 2.75,
          "level": "good"
        },
        {
          "contributor": "Commuting, passenger car",
          "weight_pct": 15.4,
          "TeR": 3.0,
          "GeR": 2.0,
          "TiR": 2.0,
          "P": 3.0,
          "dqr": 2.5,
          "level": "good"
        },
        {
          "contributor": "Electricity, medium voltage",
          "weight_pct": 12.2,
          "TeR": 3.0,
          "GeR": 1.0,
          "TiR": 2.0,
          "P": 2.0,
          "dqr": 2.0,
          "level": "very good"
        },
        {
          "contributor": "Refrigerant, fugitive emission",
          "weight_pct": 6.2,
          "TeR": 4.0,
          "GeR": 3.0,
          "TiR": 3.0,
          "P": 4.0,
          "dqr": 3.5,
          "level": "fair"
        },
        {
          "contributor": "Protective equipment",
          "weight_pct": 4.1,
          "TeR": 4.0,
          "GeR": 4.0,
          "TiR": 3.0,
          "P": 4.0,
          "dqr": 3.75,
          "level": "fair"
        }
      ],
      "not_rated": [],
      "study": {
        "TeR": 2.68,
        "GeR": 2.22,
        "TiR": 1.68,
        "P": 2.56,
        "dqr": 2.28,
        "level": "good"
      }
    }
  },
  "climate_split": {
    "source": "Commission Recommendation (EU) 2021/2279, Annex I, section 4.4.10",
    "iso_source": "ISO 14067:2018, clause 7.2",
    "category": "Climate change",
    "unit": "kg CO2 eq",
    "total": "41.5",
    "threshold_pct": 5,
    "parts": [
      {
        "subindicator": "Climate change - Fossil",
        "result": "38.7",
        "share_pct": 93.3,
        "share_abs_pct": 93.3,
        "report_separately": true
      },
      {
        "subindicator": "Climate change - Biogenic",
        "result": "2.55",
        "share_pct": 6.1,
        "share_abs_pct": 6.1,
        "report_separately": true
      },
      {
        "subindicator": "Climate change - Land use and LU change",
        "result": "0.25",
        "share_pct": 0.6,
        "share_abs_pct": 0.6,
        "report_separately": false
      }
    ]
  },
  "scenarios": [
    {
      "scenario": "Less diesel",
      "changes": [
        {
          "contributor": "Diesel, burned in machinery",
          "change_pct": -30.0
        }
      ],
      "results": [
        {
          "category": "Climate change",
          "change_pct": -13.0
        },
        {
          "category": "Acidification",
          "change_pct": -19.4
        },
        {
          "category": "Ecotoxicity, freshwater",
          "change_pct": -4.5
        },
        {
          "category": "Human toxicity, cancer",
          "change_pct": -5.1
        },
        {
          "category": "Particulate matter",
          "change_pct": -17.4
        },
        {
          "category": "Land use",
          "change_pct": -7.1
        },
        {
          "category": "Water use",
          "change_pct": -6.2
        },
        {
          "category": "Resource use, fossils",
          "change_pct": -19.1
        }
      ]
    },
    {
      "scenario": "Electric machinery",
      "changes": [
        {
          "contributor": "Diesel, burned in machinery",
          "change_pct": -60.0
        },
        {
          "contributor": "Electricity, medium voltage",
          "change_pct": 40.0
        }
      ],
      "results": [
        {
          "category": "Climate change",
          "change_pct": -22.2
        },
        {
          "category": "Acidification",
          "change_pct": -33.6
        },
        {
          "category": "Ecotoxicity, freshwater",
          "change_pct": -8.1
        },
        {
          "category": "Human toxicity, cancer",
          "change_pct": -8.0
        },
        {
          "category": "Particulate matter",
          "change_pct": -30.1
        },
        {
          "category": "Land use",
          "change_pct": -7.1
        },
        {
          "category": "Water use",
          "change_pct": 4.1
        },
        {
          "category": "Resource use, fossils",
          "change_pct": -33.6
        }
      ]
    }
  ],
  "comparison_contributor": "Hazardous waste, incineration",
  "comparison_method": "Example method B",
  "comparison": [
    {
      "category_a": "Climate change",
      "category_b": "Global warming",
      "share_a_pct": 14.5,
      "share_b_pct": 14.2,
      "difference_pp": -0.3
    },
    {
      "category_a": "Ecotoxicity, freshwater",
      "category_b": "Freshwater ecotoxicity",
      "share_a_pct": 75.8,
      "share_b_pct": 23.0,
      "difference_pp": -52.7
    },
    {
      "category_a": "Human toxicity, cancer",
      "category_b": "Human carcinogenic toxicity",
      "share_a_pct": 68.2,
      "share_b_pct": 28.8,
      "difference_pp": -39.3
    }
  ],
  "groups": {
    "Climate change": {
      "process": 81.9,
      "workforce": 18.1
    },
    "Acidification": {
      "process": 81.9,
      "workforce": 18.1
    },
    "Ecotoxicity, freshwater": {
      "process": 88.4,
      "workforce": 11.6
    },
    "Human toxicity, cancer": {
      "process": 86.4,
      "workforce": 13.6
    },
    "Particulate matter": {
      "process": 75.4,
      "workforce": 24.6
    },
    "Land use": {
      "process": 48.8,
      "workforce": 51.2
    },
    "Water use": {
      "process": 74.4,
      "workforce": 25.6
    },
    "Resource use, fossils": {
      "process": 81.4,
      "workforce": 18.6
    }
  },
  "provenance": {
    "input_sha256": "a773f89451412023d11758004a341d4d737c3e15de0ab9b9a820681c6e475e72",
    "lcareport_version": "0.2.0",
    "compare_sha256": "7bd65da2da2451778bb7e84af92d5f84d3e49bc10988f0e45271000b92abd583",
    "weighting_sha256": "d260097a57d4057f756ea7864b17208732fcb76da00206b647414a4208eb597c",
    "stages_sha256": "dde76005d9619dfc5d7524b0cb8b3d02c6916dadc6ab7c6097bc0fa570d39137",
    "quality_sha256": "b048a5fe6f086d5b00fac35dd950b20bfc3a672e9e89797225624ff306616846",
    "scenarios_sha256": "167f4d1ebdc37b5e52137a7cf66e73e6b99db24ff28c82535226c8eaf7c1e37d"
  }
}
```
