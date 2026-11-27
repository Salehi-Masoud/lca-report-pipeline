# Changes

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
