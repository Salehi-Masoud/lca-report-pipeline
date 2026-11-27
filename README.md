# lca-report-pipeline

Contribution analysis, PEF hotspot analysis, scenario analysis and checked
reporting from the exports of LCA software, in Python.

In my LCA work I repeated the same steps by hand for every model and method:
read the contribution table, find the hotspots, test how much each process
matters, compare impact assessment methods, and write it up. This tool does
those steps from the Excel export in one run, and it writes a report in which
every number can be traced back.

It also supports a language-model workflow. It writes a brief with the verified
numbers for a model to draft the text, and then checks the draft. The basic
check lists every number that is not in the fact sheet. The claim check goes
further: each number must belong to the impact category and process named in
its own sentence, and words such as "main contributor", "more than half" or
"increases" must match the results.

## What it does

1. It reads the contribution table of an export ("Impact category" or "Damage
   category" rows, one column per process) and checks that the contributions
   add up to each total. Sub-indicators, such as "Climate change - Fossil" next
   to "Climate change" in EF 3.1, are kept apart, so each impact counts once.
2. It ranks the main contributors of every category with their share of the
   total. When there are credits, it also gives the share with absolute values,
   as the PEF method asks. For each contributor it gives the effect of a +10%
   change on the result.
3. With a second export of normalised and weighted results, it finds the PEF
   hotspots, following Commission Recommendation (EU) 2021/2279, Annex I,
   section 6.3. The most relevant impact categories are those that together
   reach at least 80% of the single score (at least three). For each of them,
   the most relevant processes are those that together contribute more than
   80%, with credits counted by their absolute value. With a stage file, it
   also finds the most relevant life cycle stages (more than 80%). Stages keep
   their sign, and the rule is run again without the use stage when that stage
   is above 50%.
4. With data quality scores for the processes (TeR, GeR, TiR and P, from 1 to
   5), it gives the data quality rating (DQR) of each most relevant process and
   of the study, as in Annex I, sections 4.6.5.1 and 4.6.5.8. The DQR of the
   study is weighted by the share of each process in the single score, so the
   table shows where better primary data would improve the rating most.
5. It splits climate change into its fossil, biogenic and land use
   sub-indicators and says which ones must be reported separately (more than
   5% each, Annex I, section 4.4.10). ISO 14067 also asks for these parts to be
   given separately.
6. With a scenario file, it changes several contributors at the same time (for
   example 30% less diesel) and gives the new result of every category.
7. It groups impact categories that are driven by the same processes, using
   hierarchical clustering of their contribution profiles (cosine distance,
   average linkage). It gives the silhouette score for every number of groups,
   uses the smallest number within 0.02 of the best score, and says when the
   grouping is not clear-cut.
8. With an export of the same model in another method, it compares the share of
   one process in paired categories, to show where a hotspot depends on the
   impact assessment method.
9. With a list of contributor groups (for example process and workforce), it
   reports the share of each group in every category.
10. It writes `facts.json`, `report.md` built only from it, and `llm_brief.md`.

## Install and run

Python 3.11 or newer. In the folder of the repository, `pip install .` installs
the tool with pandas, numpy, scipy and openpyxl, and adds the command
`lcareport` (the same as `python -m lcareport`).

```
pip install .
python examples/make_example.py
lcareport run examples/example_method_A.xlsx --out examples/output --weighting examples/example_method_A_weighting.xlsx --stages examples/stages.csv --quality examples/data_quality.csv --scenarios examples/scenarios.csv --compare examples/example_method_B.xlsx --mapping examples/mapping_A_to_B.csv --contributor "Hazardous waste, incineration" --groups examples/groups.csv
```

Only the first file and `--out` are needed. Every other option adds a part of
the analysis, and the options for stages and data quality need `--weighting`.
Use `--change 0.20` for the change in the effect column, `--top 5` for five
contributors per category, and `--sheet` for another worksheet.

| Output | Content |
|---|---|
| `shares.csv` | share of every contributor in every category and sub-indicator |
| `top_contributors.csv` | main contributors per category, with the absolute-value share |
| `sensitivity.csv` | effect of the change of every contributor on every category |
| `pef_categories.csv` | weighted results, shares and the most relevant categories (with `--weighting`) |
| `pef_hotspots.csv` | most relevant processes per most relevant category (with `--weighting`) |
| `pef_stages.csv` | most relevant life cycle stages per most relevant category (with `--stages`) |
| `data_quality.csv` | weight, scores and DQR of the most relevant processes (with `--quality`) |
| `climate_change_split.csv` | fossil, biogenic and land use parts of climate change, when the export has them |
| `scenarios.csv` | baseline and new result per scenario and category (with `--scenarios`) |
| `clusters.csv` | group of every category |
| `comparison.csv` | method comparison (with `--compare`) |
| `group_shares.csv` | shares of contributor groups (with `--groups`) |
| `facts.json` | every number of the run, with SHA256 of the inputs |
| `report.md` | readable report built only from `facts.json` |
| `llm_brief.md` | instructions and facts for a language-model interpretation |

## Check a text against the facts

```
python -m lcareport check draft.md examples/output/facts.json
python -m lcareport check draft.md examples/output/facts.json --strict
python -m lcareport check draft.md examples/output/facts.json --claims
```

The first check lists every number or date that is not in the facts. Rounding
is accepted (43.9 supports "44"), and numbers inside names, such as "lorry
16-32 t" or "kBq U-235 eq", never count as support. With `--strict`, a number
must be written exactly as in the facts.

With `--claims`, a number must also belong to what its sentence names. "Diesel
gives 42.4% of acidification" is listed if 42.4% is the diesel share of climate
change. Names can be written in full or as the part before the first comma, so
"Diesel" stands for "Diesel, burned in building machine {GLO}| market for ...".
Counts, thresholds and clustering scores are numbers about the whole run and
are accepted in any sentence. The generated report passes this check.

The claim check also reads some words. "Diesel is the main contributor to water
use" is listed when another process is the largest. The same goes for "second
largest", "one of the main contributors", "more than half" and "less than
half", for the direction of a scenario result ("reduces", "increases"), and for
"most relevant" categories and processes. When the largest contribution is a
credit, "main contributor" can mean either the credit or the largest positive
contribution, and both are accepted. Sentences with "not" or "no" are not
checked, and the word rules are for English only.

## Input files

- **Export:** the Excel export of a contribution analysis, as produced by LCA
  software such as SimaPro ("Analyze", impact assessment). A few setting lines
  (`Method:`, `Indicator:`, `Product:`), then a header row
  `Impact category | Unit | Total | process 1 | process 2 | ...`. The processes in
  the columns are the ones that get ranked, so export at the level of detail
  you want to study.
- **Weighting export:** the same model and method, exported with the indicator
  "Weighting" (normalised and weighted results). The tool warns if the method
  or the indicator does not match.
- **Scenario file:** a CSV with the columns `scenario,contributor,change_pct`,
  one row per change. A scenario can have several rows.
- **Stage file:** a CSV with the columns `contributor,stage`. Every process
  needs a stage. A stage named "Use", "Use stage" or "Use phase" is treated as
  the use stage.
- **Data quality file:** a CSV with the columns `contributor,TeR,GeR,TiR,P`,
  each score from 1 (excellent) to 5 (poor). The scores are your own judgment
  of the data, as the PEF method asks; the tool only combines them. The DQR of
  the study is given only when every most relevant process is rated.
- **Process names** are kept as exported. When the same process is a column
  twice (because it is used at two places in the model), the second one is
  named `<name> (2)`. Use the names as they appear in `shares.csv`.
- **Mapping and groups:** two-column CSV files (see `examples/`).

## Validation

The tests (89) use expected values worked out by hand. They include the PEF
rules at their limits: exactly 80%, fewer than three categories, credits, and a
use stage above 50%. They also use the examples given in the Recommendation
itself: the weights of 37.5% and 62.5% in 4.6.5.2, and the 7% and 3% of
footnote 42.

The checks were also tested on a fixed set of 43 sentences about the example
data, 23 of them with one planted mistake (see `evaluation/`). The basic check
found 4 of the 23 mistakes, those with invented numbers or dates. The claim
check found 21. The two it missed are of kinds it does not check: a vague word,
and a sentence that does not name the process. It listed one of the 20 correct
sentences, which gives a number without naming its process. The sentences were
written to test the checks, so this shows what they can find, not how often a
language model makes each mistake.

I also ran the tool on nine exports of a real model of mine (EF 3.1, not
included). In version 0.1.0, the process shares in the toxicity and climate
change categories matched an independent spreadsheet calculation to one decimal
place. Version 0.2.0 gives the same shares on the same files, and its scenario
results matched a separate calculation.

For the PEF step I also exported the same model with the indicator "Weighting".
The single score is equal to the total row of the export, and the most relevant
categories and processes matched a separate calculation from the raw file. The
process shares in the weighted export and in the characterised export differ by
less than 0.001 percentage points, as they should, because weighting scales a
whole category. The life cycle stage and data quality steps are tested on
invented data only.

## Limits

- The effect column and the scenarios assume that results scale linearly with
  each contributor, as in process LCA. They do not model new processes or
  changed background data, and they do not replace an uncertainty analysis.
- The PEF step covers the most relevant impact categories, life cycle stages
  and processes, and the data quality rating. It does not cover the most
  relevant elementary flows or the Data Needs Matrix, which need information
  that the export does not have.
- The climate change split shows the sub-indicators as the method gives them;
  the tool does not recalculate biogenic carbon.
- Clustering describes the structure of one model; it does not explain causes.
- The claim check follows names inside one sentence only, and its word rules
  are simple patterns. A sentence that says "it" instead of the name is listed
  for a person to check. A person still reads the text.
- Not affiliated with any LCA software vendor. The example data are invented.

## Changes

See `CHANGELOG.md`.

## Author and licence

Masoud Salehi. MIT licence, see `LICENSE`. To cite it, see `CITATION.cff`.
