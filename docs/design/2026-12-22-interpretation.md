# Interpretation section (version 0.5.0)

Approved by Masoud Salehi on 22 December 2026, together with model variants and the ISO rules for
comparisons of products, and built in version 0.5.0. The text below describes what was built.
Where the build differs from the first draft, it says so.

Changed after 0.5.0: the rules that compared with the test value (S1 and S3 "close", S5, K1, K5)
and the first general question have no published source, so they were replaced. See
[2026-12-22-sources-review.md](2026-12-22-sources-review.md).

## Why

The report says what the results are. The interpretation phase of an LCA (ISO 14044:2006, 4.5;
PEF method, Annex I, section 6) also asks how solid the results are, whether the model is complete
and consistent, and what can be concluded. Today the report leaves all of this to the author.
Part of it can be calculated from the export with fixed rules. The rest needs the author's
knowledge, and the report should give it a clear place.

**Goals:** a new report section "Interpretation" with the evaluation (sensitivity, completeness
and consistency checks) and the conclusions and limits, as far as the results allow; questions
for the author, whose answers are printed under the author's name; a clear line between what the
tool calculated and what the author wrote.

**Non-goals:** explaining why a process is large; comparing with other studies; recommendations
beyond what follows from the numbers; uncertainty analysis from the contribution export (see "Not
built yet" below).

**Must not happen:** a sentence that the results do not support; an author's text that looks as
if the tool checked it; a limit presented as a standard when it is not; study data leaving the
computer.

## Approaches considered

- **Fixed rules plus questions for the author (chosen).** Every sentence of the tool passes the
  claim check. The author adds what rules cannot know.
- A language model writes the interpretation. Rejected: the check can test its numbers but not
  its reasoning, and the data would leave the computer. The brief for a language model stays as
  an option outside the report.
- Fixed rules only. Rejected: the reasons, the plausibility and the recommendations would stay
  outside the report, while ISO 14044 4.5.4 and PEF 6.4 ask for them.

## The test value

Several rules compare a result with the change the report already tests (`--change`, default
10%, the column "Effect of +10%"). The report says: "The 10% used below is the test value of this
report, not a limit from a standard." No other threshold is added.

## What the section says

The heading "Interpretation" comes after the scenarios, the model variants and the method
comparison, before the annex. Under it, a note: "The first parts are written by fixed rules from
the results (ISO 14044:2006, 4.5.3 and 4.5.4; Commission Recommendation (EU) 2021/2279, Annex I,
sections 6.2 and 6.4). The 10% used below is the test value of this report, not a limit from a
standard."

Each sentence appears only when its rule applies. The examples are the values for
`examples/chair.xlsx` and `examples/chairs_compared.xlsx`; an example marked (invented) shows a
case that these files do not have. All numbers are calculated from the
unrounded results, and all rules assume linear scaling, as the scenarios do.

### 1. How solid the main findings are

ISO 14044, 4.5.3.3 (sensitivity check); PEF, 6.2 (b).

| Rule | When | Sentence (chair example) |
|---|---|---|
| S1 Main contributor | the main category has two or more positive contributions | "Electricity stays the main contributor to climate change unless it falls by more than 24.6% or Acrylic varnish rises by more than 32.6%." From 1.175 and 0.886 kg CO2 eq: (a1 - a2) / a1 and (a1 - a2) / a2. |
| S1, close | the first value is below the test value | adds: "This is less than the 10% tested in this report, so the order of these two processes is uncertain." |
| S1, data | data quality scores are given for one of the two | adds: "The data of Electricity are rated excellent (DQR 1.25), those of Acrylic varnish fair (DQR 3.25)." |
| S1, tie | the two amounts are equal | (invented) "Direct emissions and Diesel give almost the same contribution to climate change, so either can be called the main contributor." No break-even. |
| S2 Credits | a change of 10% in one process changes a category by more than 10% (share above 100%) | "In land use, credits offset part of the burdens: a change of 10% in Sawnwood changes the result by 11.0%." One sentence per category, at most three, then "The same holds for 2 more categories: ...". |
| S2, zero | a total is zero while it has contributions | "In {category}, burdens and credits cancel out, so changes in percent cannot be given." |
| S3 End of the PEF list | PEF hotspots exist, the 80% rule (not the minimum of three) ends the list, and a next category exists | "The list of most relevant categories ends with acidification: the categories before it give 79.7% of the single score, less than 80%. Eutrophication, freshwater, the next category, would take its place if its weighted result were 13.9% higher." From the weighted results: w_last / w_next - 1. |
| S3, close | that value is below the test value | adds: "This is less than the 10% tested in this report, so the end of the list is uncertain." |
| S4 Lowest product | comparison of products; the two lowest results are positive | "Wooden chair stays the lowest for climate change unless it rises by more than 28.4% or Plywood chair falls by more than 22.1%." From 4.729 and 6.072 kg CO2 eq. |
| S5 Close categories | comparison of products | "In 3 of the 16 impact categories, the lowest product is less than 10% below the next one: particulate matter (3.9%), photochemical ozone formation (6.3%) and human toxicity, cancer (7.4%). In these categories, the order of the products is uncertain." The difference is (next - lowest) / next. Categories where the two lowest results are not both positive are left out and counted: (invented) "In 1 category, the results are zero or negative and are not compared in percent." With none close: "In every impact category, the lowest product is at least 10% below the next one." |

### 2. Completeness and consistency

ISO 14044, 4.5.3.2 (completeness check) and 4.5.3.4 (consistency check); PEF, 6.2 (a) and (c).

| Rule | When | Sentence |
|---|---|---|
| C1 Zero category | a category is zero and has no contributions | "Water consumption, terrestrial ecosystem is zero in this export: either the method has no characterisation factors for it, or the model has no data for it." On real exports, this came from ReCiPe 2016 Individualist. |
| C2 Process without results | a process is zero in every category, and it is not the analysed process | (invented) "Transport has no result in any impact category: its amount or its data may be missing." On real exports, the only all-zero column was the analysed process of a model without direct emissions, so the analysed process is never named. |
| C3 Export settings | "Exclude infrastructure processes" or "Exclude long-term emissions" is Yes | "The results leave out infrastructure processes, such as buildings and machines (export setting)." and "The results leave out long-term emissions (export setting)." |
| C4 ecoinvent system models | the process names show more than one system model (Cut-off, APOS, Consequential) | (invented) "The processes come from two ecoinvent system models: Cut-off (12 processes) and APOS (2 processes). Each system model has its own allocation rules, so they should not be mixed in one model." |
| C5 Weak data | data quality scores are given; a most relevant process is rated fair or poor | "Acrylic varnish is a most relevant process with data rated fair (DQR 3.25) and 16.2% of the weight in the data quality of the study." Heaviest first, at most three. |
| Nothing found | no rule applies | "Checked, with nothing to report: categories with a result of zero, processes without results, export settings that leave out processes or emissions, and ecoinvent system models." It names only the checks that ran. |

Settings that differ between added files are already a warning at the top of the report, so they
are not repeated. A comparison of products has no processes, so only C1 and C3 run for it.

### 3. Conclusions and limits

ISO 14044, 4.5.4; PEF, 6.4 ("The conclusions should include a summary of identified supply chain
'hotspots' and the potential improvements associated with management interventions").

| Rule | When | Sentence (chair example) |
|---|---|---|
| K1 Where a change matters most | contributions | "A change in Electricity, Acrylic varnish or Heat has the largest effect on climate change: together they give 60.1% of it." The fewest largest processes that give more than half, at most four. Otherwise (invented): "Climate change is spread over many processes: the four largest give 38.2% of it together." |
| K2 Across categories | PEF hotspots exist | "Improving Acrylic varnish, Steel or Sawnwood acts on 6 of the 7 most relevant categories each." Every process with the highest count is named. |
| K3 Best scenario | scenarios are given | "Of the scenarios, Both changes lowers climate change the most, by 23.0%." |
| K4 Trade-offs | a scenario lowers the main category and raises another one | (invented) "Scenario Less diesel lowers climate change but raises water use by 33.3%: a trade-off between categories." If there is none, as in the chair example: "No scenario lowers one impact category and raises another." |
| K5 Products | comparison of products | "Wooden chair has the lowest result in 15 of the 16 impact categories, in 12 of them by 10% or more." |
| K6 ISO rules for products | comparison of products with weighted results, or with one category | "The products are compared with weighted results. ISO 14044:2006, 4.4.5, does not allow weighting in a comparison that is disclosed to the public." / "The comparison has one impact category. A comparison that is disclosed to the public needs a sufficiently comprehensive set of impact categories (ISO 14044:2006, 4.4.5)." |
| Limits | only the ones the inputs show | "The data quality of the processes is not rated, so the report cannot say how reliable the data are." / "The hotspots are not checked with a second impact assessment method." / "No model variant is compared, so the effect of modelling choices, such as allocation or the choice of datasets, is not tested." / "The report does not state the goal, functional unit, system boundary and data sources, so the results cannot be checked against them." With none: "The rules find no further limit of this study in its inputs." |

The general limits stay at the end of the report, in "Method notes and limits". Its last bullet
becomes: "All sentences in this report are written by fixed rules from the results, except the
part 'The author's interpretation'."

### 4. The author's interpretation

The page and the command offer five questions, with the names filled in from the results.

| # | Contributions | Comparison of products |
|---|---|---|
| 1 | Why is Electricity the main contributor to climate change? | Do the products have the same functional unit and comparable system boundaries? |
| 2 | How do these results compare with other studies of similar products? | Why does Wooden chair have the lowest result for climate change? |
| 3 | Does the model include every process that the goal and scope need? What is left out, and why? | How do these results compare with other studies of similar products? |
| 4 | Which data are least certain, and could better data change the conclusions? | the same |
| 5 | What do you recommend, to whom, and is it feasible? | the same |

Each answered question is printed in bold with the answer under it, below the heading "The
author's interpretation" and the line "Written by {author}." Unanswered questions are left out of
the report; the page and the command list them as a note. With no answers, the part is left out.

The answers are checked with the existing text check. The result is shown on the page and printed
by the command, for example: "Answer 2 has numbers that are not in the results: 5.2. This is fine
for numbers from other studies; check the rest." The check never stops the report. The answers
are saved in facts.json, but the checks never use them as support, so a number copied from an
answer into a later draft is still reported.

## Where it appears

**Report:** all four formats, from the same blocks in `document.py`.

**Web page:** the questions appear in step 3, under the report, once it is made. The first draft
put them in step 2; in step 3 the author answers after reading the results, and the page needs no
separate run to find the questions.

```
Your interpretation (optional)
  1. Why is Electricity the main contributor to climate change?
     [                                                         ]
  2. How do these results compare with other studies of similar products?
     [                                                         ]
  ...
  [Update the report]  [Save settings]
```

"Save settings" keeps the answers with their questions. When a saved question no longer fits a
new export (for example, another main contributor), the answer is kept and the page says: "The
question 'Why is Electricity ...' is now 'Why is Heat ...'. Check your answer." A settings file of
version 0.4.0 opens as before, with no answers.

**Command:** every run writes `questions.csv` (question, text, answer) to the output folder. The
author fills in the column answer and runs again with `--answers questions.csv`. Answers are also
read from `--settings`.

## Model variants

ISO 14044, 4.5.3.3, and PEF, 6.2 (b), ask how much the results depend on methodological choices.
A variant is the same model with another choice, such as another allocation or another dataset,
calculated in SimaPro and exported with the same method (`--variant`, or "Same model, other
modelling choice" on the web page). For each variant the report gives the change of the main
category, whether the main contributor stays, the categories that change by more than the test
value, and for EF 3.1 whether the list of most relevant categories changes. A table gives the
change of every category. The file name, with "_" read as a space, is the name of the variant.
A variant needs the method, indicator, categories and units of the model, and one results file.

## Not built yet

Two parts of the interpretation need exports that are not available for testing:

- **Uncertainty (Monte Carlo):** the result of SimaPro's uncertainty analysis, exported to Excel.
- **Most relevant elementary flows (PEF, Annex I, 6.3.4):** the inventory or the contribution of
  the elementary flows, exported to Excel.

Each needs one real export to learn its layout before a reader is written.

## How it passes the claim check

- The numbers of parts 1 to 3 go into facts.json under `interpretation`, each tied to the names in
  its sentence (for S1: the category and both processes). `unsupported_claims` learns these pairs,
  and the test value counts as a number about the whole run.
- Rank and direction words are the ones the wording check tests ("main contributor", "lowers",
  "raises", "most relevant"), so these sentences are checked as well.
- The Markdown report without the author's part passes the number, claim and wording checks for
  every example and every real export, as the tests do today.

## Plan

Each task: a failing test with values worked out by hand, then the code, then all tests pass.

| # | Task | Files | Proved by |
|---|---|---|---|
| 1 | Numbers of parts 1 to 3, calculated from facts.json | new `interpretation.py`; `pipeline.py`, `products.py` | chair: 24.6 and 32.6; 11.0 for land use; 79.7 and 13.9; 60.1; products: 28.4, 22.1 and the 3 close categories; small invented exports for a tie, one positive process, a total of zero, a zero category, an all-zero analysed process (no sentence) and another all-zero process (sentence), Yes settings, two system models |
| 2 | Claim check knows the new numbers; answers are never support | `facts.py` | each new sentence passes; 24.6% given to another category fails; a number copied from an answer is reported |
| 3 | Sentences and report section | `interpretation.py`, `document.py` | order of the sections; Markdown, HTML, Word and PDF looked at as rendered pages |
| 4 | Questions and answers in the command and the settings file | `pipeline.py`, `__main__.py`, `settings.py` | answers under the author's name; empty answers left out; old settings files open; a changed question gives the message |
| 5 | Web page | `webapi.py`, `web/` | driven in a real browser: answers in the report, saved and opened again, check notes shown, no request that carries data |
| 6 | Example, guide, README, CHANGELOG (0.5.0) | `examples/`, `docs/` | `make_example.py` output; real exports: no crash, all other facts unchanged, the interpretation passes the claim check; Python 3.11 syntax check before any push |

## Inputs most likely to break it

- A main category where credits are larger than the burdens, so the total is negative.
- Only one process with a positive amount, or two equal amounts.
- A PEF list set by the minimum of three categories, or a list that holds every category.
- Products with a zero or negative result in a category.
- Long answers, answers with line breaks, and characters that the PDF font does not have.
