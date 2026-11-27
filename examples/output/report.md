# LCA contribution, hotspot and scenario report

Method: Example method A. Indicator: Characterization. Product: 1 t of waste treated (invented example).
8 impact categories and 7 contributors were read.
3 sub-indicators are parts of a main category (listed at the end). They are left out of the tables below and kept in shares.csv.

## Main contributors

| Category | Unit | Contributor | Share of the total | Share, absolute values (PEF) | Effect of +10% |
|---|---|---|---|---|---|
| Climate change | kg CO2 eq | Diesel, burned in machinery | 43.4% | 37.9% | 4.34% |
| Climate change | kg CO2 eq | Refrigerant, fugitive emission | 21.7% | 18.9% | 2.17% |
| Climate change | kg CO2 eq | Hazardous waste, incineration | 14.5% | 12.6% | 1.45% |
| Acidification | mol H+ eq | Diesel, burned in machinery | 64.7% | 59.5% | 6.47% |
| Acidification | mol H+ eq | Commuting, passenger car | 17.2% | 15.9% | 1.72% |
| Acidification | mol H+ eq | Electricity, medium voltage | 12.9% | 11.9% | 1.29% |
| Ecotoxicity, freshwater | CTUe | Hazardous waste, incineration | 75.8% | 68.8% | 7.58% |
| Ecotoxicity, freshwater | CTUe | Diesel, burned in machinery | 15.2% | 13.8% | 1.52% |
| Ecotoxicity, freshwater | CTUe | Commuting, passenger car | 10.1% | 9.2% | 1.01% |
| Human toxicity, cancer | CTUh | Hazardous waste, incineration | 68.2% | 62.5% | 6.82% |
| Human toxicity, cancer | CTUh | Diesel, burned in machinery | 17.0% | 15.6% | 1.7% |
| Human toxicity, cancer | CTUh | Commuting, passenger car | 11.4% | 10.4% | 1.14% |
| Particulate matter | disease inc. | Diesel, burned in machinery | 58.0% | 54.8% | 5.8% |
| Particulate matter | disease inc. | Commuting, passenger car | 23.2% | 21.9% | 2.32% |
| Particulate matter | disease inc. | Electricity, medium voltage | 11.6% | 11.0% | 1.16% |
| Land use | Pt | Commuting, passenger car | 41.7% | 41.7% | 4.17% |
| Land use | Pt | Diesel, burned in machinery | 23.8% | 23.8% | 2.38% |
| Land use | Pt | Electricity, medium voltage | 17.9% | 17.9% | 1.79% |
| Water use | m3 depriv. | Electricity, medium voltage | 41.0% | 39.0% | 4.1% |
| Water use | m3 depriv. | Diesel, burned in machinery | 20.5% | 19.5% | 2.05% |
| Water use | m3 depriv. | Hazardous waste, incineration | 15.4% | 14.6% | 1.54% |
| Resource use, fossils | MJ | Diesel, burned in machinery | 63.6% | 59.1% | 6.36% |
| Resource use, fossils | MJ | Commuting, passenger car | 17.8% | 16.5% | 1.78% |
| Resource use, fossils | MJ | Electricity, medium voltage | 11.5% | 10.6% | 1.15% |

Effect of +10%: change of the category result when that contributor alone grows by that amount, assuming that results scale linearly with each contributor, as in process LCA. The values for every contributor are in sensitivity.csv.

Some contributions are negative (credits). The absolute-value share follows the PEF rule: every contribution counts as positive and the total is their sum.

## Climate change: fossil, biogenic and land use

Following Commission Recommendation (EU) 2021/2279, Annex I, section 4.4.10, the sub-indicators are reported separately when each is more than 5% of Climate change, with absolute values. ISO 14067:2018, clause 7.2 also asks for fossil, biogenic and land use change emissions to be given separately. The values are those of the sub-indicators of the method; the tool does not recalculate biogenic carbon.

Climate change: 41.5 kg CO2 eq.

| Sub-indicator | Result | Share of the total | Share, absolute values | Report separately |
|---|---|---|---|---|
| Climate change - Fossil | 38.7 kg CO2 eq | 93.3% | 93.3% | yes |
| Climate change - Biogenic | 2.55 kg CO2 eq | 6.1% | 6.1% | yes |
| Climate change - Land use and LU change | 0.25 kg CO2 eq | 0.6% | 0.6% | no |

## PEF hotspots

Following Commission Recommendation (EU) 2021/2279, Annex I, section 6.3. Single score: 0.103 Pt.

### Most relevant impact categories

The categories that together reach at least 80% of the single score, from the largest down, and at least 3.

| Category | Share of the single score | Cumulative | Most relevant |
|---|---|---|---|
| Climate change | 30.1% | 30.1% | yes |
| Resource use, fossils | 21.4% | 51.5% | yes |
| Particulate matter | 15.5% | 67.0% | yes |
| Water use | 8.7% | 75.7% | yes |
| Ecotoxicity, freshwater | 7.8% | 83.5% | yes |
| Human toxicity, cancer | 6.8% | 90.3% |  |
| Acidification | 5.8% | 96.1% |  |
| Land use | 3.9% | 100.0% |  |

### Most relevant processes

For each most relevant category, the processes that together contribute more than 80%, using absolute values.

| Category | Process | Share (absolute values) | Cumulative | Group |
|---|---|---|---|---|
| Climate change | Diesel, burned in machinery | 37.9% | 37.9% | process |
| Climate change | Refrigerant, fugitive emission | 18.9% | 56.8% | process |
| Climate change | Hazardous waste, incineration | 12.6% | 69.5% | process |
| Climate change | Commuting, passenger car | 10.5% | 80.0% | workforce |
| Climate change | Electricity, medium voltage | 8.4% | 88.4% | process |
| Resource use, fossils | Diesel, burned in machinery | 59.1% | 59.1% | process |
| Resource use, fossils | Commuting, passenger car | 16.5% | 75.7% | workforce |
| Resource use, fossils | Electricity, medium voltage | 10.6% | 86.3% | process |
| Particulate matter | Diesel, burned in machinery | 54.8% | 54.8% | process |
| Particulate matter | Commuting, passenger car | 21.9% | 76.7% | workforce |
| Particulate matter | Electricity, medium voltage | 11.0% | 87.7% | process |
| Water use | Electricity, medium voltage | 39.0% | 39.0% | process |
| Water use | Diesel, burned in machinery | 19.5% | 58.5% | process |
| Water use | Hazardous waste, incineration | 14.6% | 73.2% | process |
| Water use | Protective equipment | 14.6% | 87.8% | workforce |
| Ecotoxicity, freshwater | Hazardous waste, incineration | 68.8% | 68.8% | process |
| Ecotoxicity, freshwater | Diesel, burned in machinery | 13.8% | 82.6% | process |

### Most relevant life cycle stages

Following Annex I, Table 27 and section 6.3.5: for each most relevant category, the life cycle stages that together contribute more than 80%. Stages keep their sign, so credits are not turned into absolute values. When the use stage gives more than 50%, the rule is run again without it.

| Category | Stage | Share | Cumulative |
|---|---|---|---|
| Climate change | Operation | 74.7% | 74.7% |
| Climate change | Workforce | 18.1% | 92.8% |
| Resource use, fossils | Operation | 75.1% | 75.1% |
| Resource use, fossils | Workforce | 18.6% | 93.6% |
| Particulate matter | Operation | 69.6% | 69.6% |
| Particulate matter | Workforce | 24.6% | 94.2% |
| Water use | Operation | 61.5% | 61.5% |
| Water use | Workforce | 25.6% | 87.2% |
| Ecotoxicity, freshwater | Residues | 75.8% | 75.8% |
| Ecotoxicity, freshwater | Operation | 17.7% | 93.4% |

### Data quality of the most relevant processes

Following Annex I, sections 4.6.5.1 and 4.6.5.8. For each process, DQR = (TeR + GeR + TiR + P) / 4, with each criterion scored from 1 (excellent) to 5 (poor). The weight is the share of the process in the single score, among the most relevant processes, with absolute values.

| Process | Weight | TeR | GeR | TiR | P | DQR | Level |
|---|---|---|---|---|---|---|---|
| Diesel, burned in machinery | 42.5% | 2.0 | 2.0 | 1.0 | 2.0 | 1.75 | very good |
| Hazardous waste, incineration | 19.6% | 3.0 | 3.0 | 2.0 | 3.0 | 2.75 | good |
| Commuting, passenger car | 15.4% | 3.0 | 2.0 | 2.0 | 3.0 | 2.5 | good |
| Electricity, medium voltage | 12.2% | 3.0 | 1.0 | 2.0 | 2.0 | 2.0 | very good |
| Refrigerant, fugitive emission | 6.2% | 4.0 | 3.0 | 3.0 | 4.0 | 3.5 | fair |
| Protective equipment | 4.1% | 4.0 | 4.0 | 3.0 | 4.0 | 3.75 | fair |

DQR of the study: 2.28 (good), from TeR 2.68, GeR 2.22, TiR 1.68 and P 2.56, each the weighted average over the most relevant processes.

## Scenarios

Each scenario changes several contributors at the same time. Results are assumed to scale linearly with each contributor; new processes and changed background data are not modelled.

| Scenario | Contributor | Change |
|---|---|---|
| Less diesel | Diesel, burned in machinery | -30.0% |
| Electric machinery | Diesel, burned in machinery | -60.0% |
| Electric machinery | Electricity, medium voltage | 40.0% |

| Scenario | Category | Change of the result |
|---|---|---|
| Less diesel | Climate change | -13.0% |
| Less diesel | Acidification | -19.4% |
| Less diesel | Ecotoxicity, freshwater | -4.5% |
| Less diesel | Human toxicity, cancer | -5.1% |
| Less diesel | Particulate matter | -17.4% |
| Less diesel | Land use | -7.1% |
| Less diesel | Water use | -6.2% |
| Less diesel | Resource use, fossils | -19.1% |
| Electric machinery | Climate change | -22.2% |
| Electric machinery | Acidification | -33.6% |
| Electric machinery | Ecotoxicity, freshwater | -8.1% |
| Electric machinery | Human toxicity, cancer | -8.0% |
| Electric machinery | Particulate matter | -30.1% |
| Electric machinery | Land use | -7.1% |
| Electric machinery | Water use | 4.1% |
| Electric machinery | Resource use, fossils | -33.6% |

## Categories driven by the same processes

Hierarchical clustering of the contribution profiles (cosine distance, average linkage).
Mean silhouette by number of groups: 2 groups: 0.71; 3 groups: 0.61; 4 groups: 0.65; 5 groups: 0.61; 6 groups: 0.48; 7 groups: 0.23.
The smallest number of groups within 0.02 of the best score is used: 2 groups, silhouette 0.71.

| Group | Categories | Main drivers |
|---|---|---|
| 1 | Climate change; Acidification; Particulate matter; Land use; Water use; Resource use, fossils | Diesel, burned in machinery; Commuting, passenger car |
| 2 | Ecotoxicity, freshwater; Human toxicity, cancer | Hazardous waste, incineration; Diesel, burned in machinery |

## Groups of contributors

| Category | Group | Share of the total |
|---|---|---|
| Climate change | process | 81.9% |
| Climate change | workforce | 18.1% |
| Acidification | process | 81.9% |
| Acidification | workforce | 18.1% |
| Ecotoxicity, freshwater | process | 88.4% |
| Ecotoxicity, freshwater | workforce | 11.6% |
| Human toxicity, cancer | process | 86.4% |
| Human toxicity, cancer | workforce | 13.6% |
| Particulate matter | process | 75.4% |
| Particulate matter | workforce | 24.6% |
| Land use | process | 48.8% |
| Land use | workforce | 51.2% |
| Water use | process | 74.4% |
| Water use | workforce | 25.6% |
| Resource use, fossils | process | 81.4% |
| Resource use, fossils | workforce | 18.6% |

## Comparison of impact assessment methods

Share of one contributor in paired categories, against Example method B.

| Contributor | Category | Paired category | Share | Share (other method) | Difference (pp) |
|---|---|---|---|---|---|
| Hazardous waste, incineration | Climate change | Global warming | 14.5% | 14.2% | -0.3 |
| Hazardous waste, incineration | Ecotoxicity, freshwater | Freshwater ecotoxicity | 75.8% | 23.0% | -52.7 |
| Hazardous waste, incineration | Human toxicity, cancer | Human carcinogenic toxicity | 68.2% | 28.8% | -39.3 |

## Sub-indicators (in shares.csv only)

- Climate change - Fossil
- Climate change - Biogenic
- Climate change - Land use and LU change

## Provenance

- input sha256: a773f89451412023d11758004a341d4d737c3e15de0ab9b9a820681c6e475e72
- lcareport version: 0.2.0
- compare sha256: 7bd65da2da2451778bb7e84af92d5f84d3e49bc10988f0e45271000b92abd583
- weighting sha256: d260097a57d4057f756ea7864b17208732fcb76da00206b647414a4208eb597c
- stages sha256: dde76005d9619dfc5d7524b0cb8b3d02c6916dadc6ab7c6097bc0fa570d39137
- quality sha256: b048a5fe6f086d5b00fac35dd950b20bfc3a672e9e89797225624ff306616846
- scenarios sha256: 167f4d1ebdc37b5e52137a7cf66e73e6b99db24ff28c82535226c8eaf7c1e37d
