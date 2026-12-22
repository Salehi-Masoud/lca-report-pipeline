# lca-report-pipeline

**From a SimaPro export to a finished LCA results report: charts, hotspots, scenarios, an
interpretation and tables, as a PDF and as a Word file.**

- **Web page, nothing to install: https://salehi-masoud.github.io/lca-report-pipeline/**
  Choose the Excel file, click, and save the report. The file stays on your computer.
  Add life cycle stages, data quality scores, scenarios and model variants if you need them, answer
  the questions of the interpretation, and save your settings for the next version of the model.
- **Python command** for advanced users: `lcareport run export.xlsx`

New here? Read the [two-page guide](docs/guide.md).

![Three pages of the example report: the summary, the contributions in all impact categories, and the interpretation](docs/report_example.png)

*The example: an invented wooden chair. Open [the report](examples/output/report.md) or make it
yourself from [chair.xlsx](examples/chair.xlsx).*

## Why

In my LCA work I repeated the same steps by hand for every model and method: read the contribution
table in Excel, find the hotspots, make the charts, test how much each process matters, compare
methods, and write it up. This tool does those steps from the export in one run. Every number in
the report can be traced back to the export.

## What the report contains

1. **Summary:** total climate change, the single score, and the main findings in sentences. Fixed
   rules write the sentences from the results; no language model is used.
2. **Goal and scope:** the goal, functional unit, system boundary and data sources that you write.
3. **Climate change by process:** the amount of each process, with credits apart, and the fossil,
   biogenic and land use parts.
4. **Contributions in all impact categories:** one bar for each category, divided by process, with
   the total result.
5. **PEF hotspots:** the most relevant impact categories and processes, following Commission
   Recommendation (EU) 2021/2279, Annex I, section 6.3. For the method EF 3.1 one export is enough,
   because the tool applies the published normalisation and weighting factors itself.
6. **Life cycle stages, data quality, groups, scenarios, a second method, model variants**, when you
   give them. A model variant is the same model with another modelling choice, such as another
   allocation.
7. **Interpretation:** how solid the main findings are, completeness and consistency checks, and the
   conclusions and limits, written by fixed rules (ISO 14044:2006, 4.5.3 and 4.5.4; Annex I of the
   Recommendation, sections 6.2 and 6.4). Every rule has a published source. It ends with five
   questions that only the author can answer, such as why a process matters and what to recommend.
   Your answers become your own part of the report.
8. **Annex:** all results with units, the main contributors, the full process names, the method
   notes, the limits, and the SHA256 of the input files.

Sections whose purpose is not obvious, such as the scenarios or the data quality, say why they are
there in a grey line under their heading, with the published source. The
[guide](docs/guide.md#why-each-section-is-there) has a table for every section.

It also compares alternatives (a "Compare" export, or one file for each product), and adds several
exports as the parts of one system. What you fill in on the web page can be saved and used again when
the model changes.

## The Python command

Python 3.11 or newer. In the folder of the repository:

```
pip install .
lcareport run examples/chair.xlsx --out my_report
```

More examples:

```
lcareport run examples/chair.xlsx examples/chair_delivery.xlsx
lcareport run examples/chairs_compared.xlsx
lcareport run new_export.xlsx --settings "My study settings.json"
lcareport run examples/chair.xlsx --variant examples/without_wood_credit.xlsx --answers examples/answers.csv
lcareport run examples/chair.xlsx --groups examples/groups.csv --scenarios examples/scenarios.csv --compare examples/chair_ReCiPe2016.xlsx --stages examples/stages.csv --quality examples/data_quality.csv --scope examples/goal_and_scope.txt --title "A wooden chair"
```

| Option | Effect |
|---|---|
| `--out` | folder for the results (default: `output`) |
| `--products` | the files are alternatives: compare them, do not add them |
| `--title`, `--author`, `--scope` | texts for the report; `--scope` is a text file with lines such as `Goal: ...` and `Functional unit: ...` ([example](examples/goal_and_scope.txt)) |
| `--groups` | CSV `contributor,group` |
| `--scenarios` | CSV `scenario,contributor,change_pct`, one row per change |
| `--compare` | export of the same model with another method |
| `--mapping`, `--contributor` | pairs of categories (`category_a,category_b`) and the process to compare; needed only for methods other than EF 3.1 and ReCiPe 2016 midpoint, or for another choice |
| `--weighting` | export with weighted results, for the PEF hotspots of a method other than EF 3.1 |
| `--stages` | CSV `contributor,stage`: the most relevant life cycle stages |
| `--quality` | CSV `contributor,TeR,GeR,TiR,P`: the data quality rating (DQR) |
| `--variant` | export of the same model with another modelling choice; repeat it for more variants |
| `--answers` | CSV `question,answer`: your answers to the questions of the interpretation, by number. `questions.csv` in the output folder has the questions; fill in its column `answer` and give it back |
| `--settings` | the file that "Save settings" makes on the web page: texts, groups, stages, scores, scenarios and answers; the other options have priority |
| `--change`, `--top` | the change in the effect column (0.10), and the contributors listed per category (3) |
| `--sheet`, `--force` | another worksheet; write the report although the totals do not add up, or although the same product is added twice |

| Output | Content |
|---|---|
| `report.pdf`, `report.docx`, `report.html`, `report.md` | the same report as PDF, Word, web page and plain text |
| `facts.json` | every number of the report, with units |
| `shares.csv`, `top_contributors.csv`, `sensitivity.csv` | contributions and the effect of a change |
| `pef_*.csv`, `data_quality.csv`, `climate_change_split.csv`, `group_shares.csv`, `scenarios.csv`, `variants.csv`, `comparison.csv`, `products.csv` | the tables of the optional parts |
| `questions.csv` | the questions of the interpretation, with your answers so far |
| `llm_brief.md` | instructions and facts, if you want a language model to draft a text |

Names of processes in the CSV files are the names in the export, as they appear in `shares.csv`.
When the same process is in two columns, the second one is named `<name> (2)`.

## Check a text against the results

```
lcareport check draft.md my_report/facts.json
lcareport check draft.md my_report/facts.json --claims
```

The first command lists every number that is not in the results. The unit counts: "43.4 kg" is listed
when only 43.4% is a result. Rounding is accepted (43.9 supports "44"), and `--strict` turns it off.

With `--claims`, a number must also belong to the process and category named in its sentence, and
words such as "main contributor", "more than half", "increases" or "most relevant" must match the
results. It reads English only. It follows names inside one sentence, so a sentence with "it" instead
of a name is listed for a person to check.

## How it is calculated

- **Reading:** the tool needs the header `Impact category | Unit | Total | process 1 | ...`. The
  contributions must add up to each total (1%), or the run stops. Sub-indicators, such as "Climate
  change - Fossil", are kept apart, so each impact counts once.
- **Shares:** contribution divided by the size of the total. With credits, the share with absolute
  values is also given, as the PEF method asks.
- **EF 3.1 single score:** normalisation factors of JRC130796 (2023, Table 10) and weighting factors
  of Sala et al. (2018, Table 31). They are used only if the method, the 16 categories and their
  units are those of EF 3.1.
- **PEF hotspots:** the most relevant categories together reach at least 80% of the single score, and
  there are at least three. The most relevant processes together contribute more than 80% of each of
  these categories, and so do the most relevant life cycle stages (Annex I, 6.3.2, 6.3.5 and Table 27;
  when the use stage is above 50%, the rule is run again without it, and the use stage is added to
  that list).
- **Data quality rating:** Annex I, sections 4.6.5.1 and 4.6.5.8, weighted by the share of each process
  in the single score. The scores are your own judgment.
- **Scenarios and effect of a change:** results scale linearly with each process.
- **Interpretation:** a difference between two products, or between a model variant and the model,
  counts when it is more than the limit of Humbert et al. (2009, section 2.4): 10% for climate change
  and fossil resources, 30% for particulate matter, acidification and eutrophication, and a factor of
  10 for toxicity. Categories without a limit in that paper are not judged. The processes where the
  impact is are those that give more than 80% of the main category (Annex I, 6.3.3). The sources of
  every step are listed in [docs/design/2026-12-22-sources-review.md](docs/design/2026-12-22-sources-review.md).

## Validation

- 259 tests with expected values worked out by hand. GitHub runs them on Windows and Linux after every
  change. They include the limits of the PEF rules and the examples of the Recommendation itself.
- The sentences of every report pass the claim check of the tool; the tests prove this for each kind
  of study.
- For a real model of mine, the single score that the tool calculates from the characterised EF 3.1
  export is equal to the weighted export of SimaPro, in every category, to better than 0.001%. The
  shares of the groups and the scenario results are equal to my separate spreadsheet calculation.
- Version 0.3.0 ran on 31 exports of real models (EF 3.1 and ReCiPe 2016, not included here), one by one
  and in every pair: added, compared as products, and compared as methods. Versions 0.4.0 and 0.5.0
  give the same results for each of them. From 0.5.0 on, the sentences of the interpretation pass
  the claim check for every one of these runs, and for 150 runs where one export is a model variant
  of another.
- The text checks were tested on 50 sentences about invented data, 27 of them with one planted mistake
  (see [evaluation/](evaluation/results.md)). `check` found 8 and `check --claims` found 25. The second
  one also listed one of the 23 correct sentences. All sentences were written to test the checks, so
  this does not show how often a language model makes each mistake.
- The life cycle stages, the data quality rating and the product comparison are tested on invented
  data only.

## Limits

- The export has results only. The goal, functional unit, system boundary and data sources must come
  from you.
- Scenarios do not model new processes or changed background data. There is no uncertainty analysis,
  so small differences should not be read as meaningful.
- The PEF part does not cover the most relevant elementary flows or the Data Needs Matrix, which need
  information that the export does not have.
- The export of SimaPro 10 was used for the tests. Exports of other versions or languages may need
  changes; please open an issue.
- The interpretation judges differences with published limits for each impact category, not with
  the uncertainty of the data of your study. Your answers to its questions are yours: the tool lists
  numbers in them that are not in the results, and checks nothing else.
- The text checks do not find every mistake. A person still reads the text.
- Not affiliated with SimaPro or any other software vendor. The example data are invented.

## More

[Guide](docs/guide.md) · [Changes](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) ·
[How the report and the web page were designed](docs/design/2026-12-18-report-and-web-page.md) ·
[How the interpretation was designed](docs/design/2026-12-22-interpretation.md)

Masoud Salehi. MIT licence, see `LICENSE`. The PDF uses the fonts Noto Sans, under the
[SIL Open Font License](lcareport/fonts/OFL.txt). To cite it, see `CITATION.cff`.
