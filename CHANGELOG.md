# Changes

## 0.7.0

Added:

- Sections whose purpose is not obvious say why they are in the report, in a grey line under the
  heading, with their published source: the PEF hotspots, life cycle stages and data quality, the
  groups (a sum, with no other method), the scenarios, the model variants, the comparison of methods,
  and the parts of the interpretation. The notes further down that gave these sources are shortened,
  so each section names its source once.
- The method notes give the full names of the sources cited in short: the annexes of Commission
  Recommendation (EU) 2021/2279 and, when the limits are used, Humbert et al. 2009.
- The guide has a table of every section of the report: why it is there and its source.

## 0.6.0

Every rule of the report now has a published source. The review of each step is in
[docs/design/2026-12-22-sources-review.md](docs/design/2026-12-22-sources-review.md).

Changed:

- A difference between two products, or between a model variant and the model, counts when it is
  more than the limit of Humbert et al. 2009, section 2.4: 10% for global warming and energy, 30% for
  respiratory inorganics, acidification and eutrophication, and a factor of 10 for toxicity.
  Categories without a limit in the paper are not judged. The report shows the table of limits.
  Before, one value of 10% was used for every category.
- The order of the two main contributors and the end of the list of most relevant categories are
  given as numbers, without calling them uncertain. The end of the list now states the rule that
  categories may be added to the list but not removed (Annex I, 6.3.1).
- Where the impact is: the processes that together give more than 80% of the main category, with
  absolute values (Annex I, 6.3.3 and 6.3.5). Before, the fewest largest processes above 50%, at most
  four.
- The comparison of two methods gives the two shares of the process, without saying whether the
  share depends on the method. The method notes say how the categories of the two methods are
  paired.
- Each question for the author names its source. The first general question is now "Do the results
  answer the questions set in the goal of the study?" (Annex I, 6.4 (b)), instead of the comparison
  with other studies. Answers saved before keep their place.
- The note under the life cycle stages says that, after the run without the use stage, the use stage
  is added to the list (Annex I, 6.3.2).

Removed:

- The grouping of similar impact categories (clustering) and `clusters.csv`: no published source
  uses it for this purpose.

## 0.5.0

New:

- An Interpretation section, near the end of the report. Fixed rules write it from the results,
  following ISO 14044:2006, 4.5.3 and 4.5.4, and the PEF method, Annex I, sections 6.2 and 6.4:
  - How solid the main findings are: how much the main contributor to climate change must change to
    lose its place, credits that make a result sensitive, how close the end of the list of most
    relevant categories is, and for products, where the order of the products is uncertain. The
    rules compare with the change that the report already tests (`--change`, 10%), and the report
    says that this is not a limit from a standard.
  - Completeness and consistency: categories with a result of zero, processes without results,
    export settings that leave out processes or emissions, more than one ecoinvent system model, and
    most relevant processes with weak data.
  - Conclusions and limits: where a change acts most, which processes act on most of the most
    relevant categories, the best scenario, trade-offs between categories, and what the inputs of
    the report do not cover. For products, the ISO 14044 rules on weighting and on the set of impact
    categories in a comparison disclosed to the public.
  - Five questions for the author, such as why the main contributor is so large and what is
    recommended. The answers go into the report under "The author's interpretation", with the name
    of the author. Numbers in the answers that are not in the results are listed for the author.
- Model variants: exports of the same model with another modelling choice, such as another
  allocation. The report shows the change of every category, whether the main contributor stays,
  and for EF 3.1 whether the most relevant categories change. `--variant` on the command line,
  "Same model, other modelling choice" on the web page.
- `questions.csv` in the output folder, and `--answers` to give the answers. On the web page, the
  questions appear under the report, and "Save settings" keeps the answers.
- `variants.csv` with the change of every category in each variant.

Fixed:

- The claim check now finds a name that holds a date, such as "Plant 2026-11-24".

## 0.4.0

New:

- The web page has the life cycle stages and the data quality rating of the PEF method. Until now,
  only the Python command had them. The page asks for data quality scores only for the most relevant
  processes, because the rating uses no others.
- "Save settings" on the web page writes the texts, groups, stages, scores and scenarios to a small
  file on the computer of the user. "Open saved settings" fills them in again for a new export, and
  says which processes are new or no longer there. A model with a new name keeps the settings of its
  own column. A scenario is left out as a whole when one of its processes is missing.
- `--settings` uses the same file with the Python command.

Changed:

- The report explains TeR, GeR, TiR and P under the table of the scores.
- When the files on the web page change, the scenarios that still fit are kept.

## 0.3.0

New:

- A web page: choose the export, click, and save the report as PDF, Word or HTML. It runs the same
  Python code inside the browser, so the files stay on the computer of the user.
- A finished report with charts in `report.pdf`, `report.docx` and `report.html`: a summary with the
  main findings in sentences, goal and scope, climate change by process, contributions in all impact
  categories, PEF hotspots, groups, scenarios, the comparison of methods, and an annex. The charts in
  the Word file can be edited in Word. The tool writes the PDF itself, with ReportLab, so it looks the
  same on every computer and no browser is needed.
- One export is enough for the PEF hotspots. For EF 3.1, the tool applies the normalisation factors
  of JRC130796 (2023) and the weighting factors of Sala et al. (2018). A weighting export is used
  when it is given.
- Product comparisons, from a "Compare" export or with `--products`.
- Several exports are added together as the parts of one system, and each file becomes a group.
- Results with their units, not only shares, in the tables, in `facts.json` and in the report.
- Short process names in the charts and sentences, with the full names in the annex.
- Goal, functional unit, system boundary, data sources, and assumptions and limits: one optional
  field for each on the web page, and `--scope` on the command line. Also `--title` and `--author`.
- `--mapping` and `--contributor` are optional: the tool knows the pairs of EF 3.1 and ReCiPe 2016
  midpoint, and it chooses the process that differs most.

Changed:

- The run stops when the contributions of an export do not add up to its totals. In 0.2.0 this was
  only a warning. `--force` writes the report with the warning inside. The same holds for files to add
  that are results of the same product, which would count it twice.
- The checks of a text compare the unit too: "43.4 kg" is no longer accepted because 43.4% is in the
  results. Numbers such as 5.6 × 10⁻⁹ are read.
- scipy is no longer needed. ReportLab is new.
- `examples/` has a new example, a wooden chair. The old example is now the data of the evaluation.

Fixed:

- A "Compare" export was read as a contribution analysis, with the first product as the total.
- When the total of a category was negative, the shares and the effect of a change had the wrong
  sign. A process that adds impact now always has a positive share.
- The order of processes with the same count depended on the version of pandas.

## 0.2.0

New:

- PEF hotspots with `--weighting`: the most relevant impact categories and
  processes, following Commission Recommendation (EU) 2021/2279, Annex I,
  section 6.3.
- Scenario analysis with `--scenarios`: several contributors changed at the
  same time.
- `check --claims`: each number must belong to the category and process named
  in its sentence.
- `--sheet` chooses the worksheet of the export.
- Most relevant life cycle stages with `--stages` (Annex I, Table 27 and 6.3.5).
- Data quality rating (DQR) of the most relevant processes and of the study with
  `--quality` (Annex I, 4.6.5.1 and 4.6.5.8).
- Climate change split into fossil, biogenic and land use, with the rule that
  each part above 5% is reported separately (Annex I, 4.4.10).
- The claim check also checks words such as "main contributor", "more than
  half", "increases" and "most relevant".
- `evaluation/`: a fixed set of test sentences and what the checks find in them.
- `pip install .` and the `lcareport` command. ORCID in `CITATION.cff`.

Fixes found in a review and in a test on real exports:

- Sub-indicators, such as "Climate change - Fossil" next to "Climate change",
  were counted as categories. In the clustering they were grouped with their
  own main category. They are now kept apart and listed in the report.
- The number of groups in the clustering was set by a fixed cap. The silhouette
  score is now given for every number of groups, the smallest number within 0.02
  of the best is used, and close alternatives are reported.
- With credits, only the share of the signed total was given. The PEF share with
  absolute values is now given too.
- The separate one-at-a-time section repeated the shares. It is now one column,
  the effect of a +10% change, in the table of main contributors.
- Numbers inside names (for example "16-32 t" in a process name) counted as
  support in the number check. Names are now removed from the text first, and
  their numbers are not facts. Ranks no longer count as facts.
- A text cell in a number column, a repeated category or a "Total" row gave a
  Python error or a wrong table. They now give a clear message, or the "Total"
  row is skipped.
- A wrong name in the mapping file gave an unclear error. The message now lists
  the names that exist.
- The `check` command loaded the analysis libraries it does not need. It now
  starts in well under a second, and the tests run in about half the time.
- A missing input file now gives a one-line error instead of a Python traceback.
- Process names from SimaPro contain `|`, which broke the tables of the report.
  The bar is now escaped inside table cells, and both checks read `\|` as `|`.
- The single score had three significant digits, so 2.504 was written as 2.5.
  It now has four.

## 0.1.0

First version.
