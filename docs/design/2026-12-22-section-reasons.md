# Why each section is there

22 December 2026. Status: approved by Masoud Salehi on 22 December 2026 (the smaller version
below), and built.

## Intent

A reader should see why a section is in the report and which published source asks for it, so
that no section looks like a choice of the tool. Where a section has no method behind it (the
groups), its line says so.

## Approaches

- A. One line under every heading (about 20 lines in a full report). The reason is where the
  reader needs it, but readers who know LCA do not need it for the summary or the annex, the lines
  must be deleted when parts of the report are copied into another document, and PEF lines would
  mislead in a report made with another method.
- B. One table in the annex. The main text stays as it is, but a reader must look for it.
- C. Only in the guide. A reader of the report never sees it.
- **Chosen: A for the sections whose purpose is not obvious, and C for every section.** About 11
  lines in a full report. Where a section already has a note with its source, the reason takes
  its place, so that each section has one note with its source.

## Design

- One grey line under the heading of these sections, when they appear:

| Section | Line | Text read |
|---|---|---|
| PEF hotspots | Why this section: the PEF method asks to list, with their shares, the most relevant impact categories, life cycle stages, processes and elementary flows (Commission Recommendation (EU) 2021/2279, Annex I, section 6.3). The elementary flows need another export from SimaPro and are not in this report. | Annex I, p. 82 |
| Most relevant life cycle stages | Why this section: the life cycle stages step of the hotspot analysis, from the stages that the author gave to the processes (Annex I, sections 6.3.2 and 6.3.5, and Table 27). | p. 83 |
| Data quality of the most relevant processes | Why this section: the PEF method rates the data quality of a study from its most relevant processes (Annex I, sections 4.6.5.1 and 4.6.5.8). | p. 79 |
| Groups | Why this section: the author's own groups of processes. Each group is the sum of its processes; no other method is used. | none needed |
| Scenarios | Why this section: a sensitivity check, showing how much the results change when one input changes (ISO 14044:2006, 4.5.3.3; Annex I, 6.2 (b)). | p. 82 |
| Model variants | Why this section: a sensitivity check of a modelling choice, such as an allocation or a dataset (ISO 14044:2006, 4.5.3.3; Annex I, 6.2 (b)). | p. 82 |
| Comparison of impact assessment methods | Why this section: a sensitivity check of the impact assessment, with a second method (Annex I, 6.2 (b)). | p. 82: "including ... the EF impact assessment" |
| How solid the main findings are | Why this part: a sensitivity check of the main findings (ISO 14044:2006, 4.5.3.3; Annex I, 6.2 (b)). | p. 82 |
| How solid the main findings are (products) | Why this part: whether the differences between the products are larger than the limits of Humbert et al. 2009, section 2.4, and how much a result must change before the lowest product changes (Annex I, 6.2 (b)). | Humbert et al. 2009 |
| Completeness and consistency | Why this part: the completeness and consistency checks (ISO 14044:2006, 4.5.3.2 and 4.5.3.4; Annex I, 6.2 (a) and (c)). | p. 82 |
| Conclusions and limits | Why this part: conclusions, limits and recommendations (ISO 14044:2006, 4.5.4; Annex I, 6.4). | p. 87 |
| The author's interpretation | Why this part: questions that the results alone cannot answer. Each question names its source. | none needed |

- The notes that gave these sources further down are shortened: PEF hotspots keeps
  "Weighting: ...", the stages keep the sentence on the use stage, the data quality keeps the
  formula.
- The model variants text drops "It shows how much the results depend on that choice", which the
  line now says.
- The note at the start of the Interpretation becomes "The first parts are written by fixed rules
  from the results." and keeps the sentence on the test change.
- The method notes add the references: "Annex I and Annex II are the annexes of Commission
  Recommendation (EU) 2021/2279 (the PEF method)." and, when the report uses the limits, the full
  reference of Humbert et al. 2009.
- The texts are fixed; their sources are written to facts.json, so the lines pass the claim check.
- The guide gets a table of every section: why it is there, and its source.

## Guide table

| Section | Why it is there | Source |
|---|---|---|
| Summary | A report starts with a summary that can be read on its own. | Annex I, 7.1.1 |
| Goal and scope | The main report gives the goal and the scope; you write them. | Annex I, 7.1.3; ISO 14044:2006, 4.2 |
| Climate change by process | The processes that drive the result show where to act; here in amounts, credits apart. Fossil, biogenic and land use parts are given apart when each is more than 5%. | Annex I, 6.3 and 4.4.10 |
| Contributions in all impact categories | A PEF study uses all impact categories, without exclusion. | Annex I, 3.2.3 |
| PEF hotspots, stages, data quality | As in the report. | Annex I, 6.3 and 4.6.5 |
| Groups | Your own groups; a sum, no method. | none |
| Scenarios, model variants, comparison of methods | Sensitivity checks. | ISO 14044:2006, 4.5.3.3; Annex I, 6.2 (b) |
| Interpretation | Checks that the model meets the goal, and draws conclusions and recommendations. | ISO 14044:2006, 4.5; Annex I, 6 |
| Annex | Technical details: all results, the data of the checks. | Annex I, 7.1.5 |
| Method notes and limits | All limits and assumptions are reported openly. | Annex I, 3.2.5 |
| Source of the results | The files and settings behind the results, so others can check them. | Annex I, 2.2 (5) |

## Left to the builder

Where the texts live in the code and how the sources reach facts.json.
