# Sources of every step: review

22 December 2026. Status: approved by Masoud Salehi on 22 December 2026, and applied: all six
recommendations of section 4 and the fixes of section 5.

Rule: every step of the report rests on a published source. A step without one is
removed, unless it is only arithmetic, an input check or presentation.

Each step falls in one of four groups:

1. A method with a source.
2. Arithmetic on the exported numbers, with no extra method.
3. An input check or presentation, with no claim about the product.
4. A choice made by the tool, with no source found. Each one has a recommendation.

## 1. Steps with a source

| Step | What the report does | Source |
|---|---|---|
| Contribution analysis | Share of each process in each category | ISO 14044:2006, Annex B (contribution analysis); Heijungs & Kleijn 2001 |
| Negative values | Shares in a category with credits use absolute values | PEF Annex I, 6.3.5, p. 84 |
| Most relevant impact categories | At least 80% of the single score, largest first, at least three | Annex I, 6.3.1, p. 83 |
| Most relevant life cycle stages | More than 80%; run again without the use stage when it is above 50% | Annex I, 6.3.2, p. 83; stages from 4.2 |
| Most relevant processes | More than 80% of each most relevant category | Annex I, 6.3.3, p. 83 |
| EF 3.1 normalisation and weighting | Factors | JRC130796 (2023), Table 10; Sala et al. 2018, Table 31 (as cited in `ef31.py`) |
| Data quality rating | DQR = (TeR + GeR + TiR + P) / 4, and its levels | Annex I, 4.6.5.1, Eq. 19 and Table 22, p. 74; Eq. 20, p. 75 |
| Data quality of the study | Average over the most relevant processes, weighted by their share of the single score | Annex I, 4.6.5.8, p. 79 |
| Weak data | "Fair" or "poor" data are flagged: secondary EF datasets need a DQR of 3.0 or better | Annex I, Table 25, p. 78 |
| Climate change split | Fossil, biogenic and land use reported apart when each is more than 5%, with absolute values | Annex I, 4.4.10 and footnote 42, p. 60 |
| Completeness and consistency checks | Zero results, processes without results, export settings, ecoinvent system models | ISO 14044:2006, 4.5.3.2 and 4.5.3.4; Annex I, 6.2 (a) and (c), p. 82 |
| Rules for public comparisons | No weighting; one impact category is not enough | ISO 14044:2006, 4.4.5 (rule stated in Pizzol et al. 2017) |
| Model variants | Same product, other modelling choice | ISO 14044:2006, 4.5.3.3; Annex I, 6.2 (b), p. 82 |
| Comparison of two LCIA methods | Same results with a second method | Annex I, 6.2 (b), p. 82: sensitivity checks for each phase, including the EF impact assessment |
| Scenarios and one-at-a-time changes | A result changes in proportion to a process | Linear process LCA: Heijungs & Suh 2002; perturbation analysis: Heijungs & Kleijn 2001 |
| Conclusions | Conclusions, questions of the goal, recommendations with their limits, hotspots | ISO 14044:2006, 4.5.4; Annex I, 6.4, p. 87 |

## 2. Arithmetic only

These are exact results of the exported numbers:

- shares and absolute shares;
- how much the largest contributor must fall, or the second must rise, before they swap;
- how much the next category must rise to enter the list of most relevant categories;
- the effect of a change on a result with credits (change × share);
- changes between base and scenario, base and variant, and between products.

## 3. Input checks and presentation

- The contributions add up to the total within 1%: this checks that the file is read correctly.
- Product, settings and method must match when files are joined.
- Which names a sentence mentions: the second and third contributors only from 5%, credits
  only from 1%, at most five names in a list, at most three credit sentences. Scenario changes
  above 1000% are not written as a percentage; the two results are given instead. All numbers
  stay in the tables.
- "X is the largest contributor in N of M categories" is written only when N is at least 2 and
  M at least 3. It is a count.
- The text check allows for rounding when it matches a number.
- Short process names.

## 4. Choices made by the tool, and recommendations

### 4.1 The 10% used to call results "close"

Where the report uses it:

- (a) products: "the lowest product is less than 10% below the next one, so the order is uncertain";
- (b) variants: "no impact category changes by more than 10%";
- (c) main contributor: "less than the 10% tested, so the order of these two processes is uncertain";
- (d) end of the PEF list: "less than the 10% tested, so the end of the list is uncertain".

Source found: Humbert et al. 2009, section 2.4: "For an initial discussion, any difference lower
than 10% is not considered significant for the energy and global warming scores. The difference
needs to be higher than 30% to be significant for respiratory inorganics or acidification and
eutrophication. For the toxicity categories, an order of magnitude (factor 10) difference is
typically required for a difference to be significant [...] These criteria are commonly accepted
in LCA." The authors then test these criteria with a Monte Carlo analysis (their section 3.3).

Recommendation:

- (a) and (b) compare two results in the same category, as the paper does. Use the paper's
  limit for each category instead of one 10%:

  | Limit | EF 3.1 categories | Name in the paper |
  |---|---|---|
  | 10% | Climate change; Resource use, fossils | global warming; energy |
  | 30% | Particulate matter; Acidification; Eutrophication (freshwater, marine, terrestrial) | respiratory inorganics; acidification and eutrophication |
  | Factor 10 | Human toxicity (cancer, non-cancer); Ecotoxicity, freshwater | toxicity |
  | None | Ozone depletion; Ionising radiation; Photochemical ozone formation; Land use; Water use; Resource use, minerals and metals | not covered |

  In categories without a limit, the report gives the difference and makes no judgement. The
  match between the paper's names (IMPACT 2002+) and the EF names is ours, so the report shows
  this table.
- (c) and (d) compare two processes, or two categories, within one result. The paper does not
  cover this. Keep the numbers (group 2) and remove the "uncertain" sentence. For (d), give the
  rule of Annex I, 6.3.1 (p. 83) instead: the author may add categories to the list, but may not
  remove any.
- `--change` stays as the size of the one-at-a-time change. The model is linear, so the size
  only scales the numbers (Heijungs & Suh 2002). The report already says it is not a limit
  from a standard.

### 4.2 "Where the impact is"

The report names the fewest largest processes that give more than 50% of the main category,
at most four; otherwise it says the category is "spread over many processes". No source.

Recommendation: use Annex I, 6.3.3 (more than 80%, absolute values) for the main category. The
PEF part of the report uses the same rule already. Remove "spread".

### 4.3 "Categories driven by the same processes" (annex)

Impact categories are grouped by their contribution profiles: hierarchical clustering with
average linkage and cosine distance, a tolerance of 0.02 and at most ten groups. Clustering and
the silhouette (Rousseeuw 1987) are standard statistics, but no LCA source was found that groups
impact categories this way. The closest study, Steinmann et al. 2016, uses principal component
analysis across 976 products for another purpose.

Recommendation: remove this part from the report.

### 4.4 "Hardly depends on the method"

When the shares of a process in the two LCIA methods differ by less than 10 percentage points,
the report says the share "hardly depends on the method". No source.

Recommendation: remove the judgement and give the two shares in every case.

### 4.5 Pairs of EF and ReCiPe categories

The tool pairs categories of the two methods by name (list in `sensitivity.py`). No published
table of pairs was found.

Recommendation: keep it, list the pairs in "Method notes and limits" as matched by name, and
keep the option to give your own pairs in a CSV file.

### 4.6 The first general question

"How do these results compare with other studies of similar products?" No source was found in
ISO 14044, 4.5 or in Annex I, 6.4.

Recommendation: replace it with Annex I, 6.4 (b): "Do the results answer the questions set in
the goal of the study?" The other three questions match ISO 14044, 4.5.3.2 and Annex I, 6.2 (a)
(completeness); ISO 14044, 4.5.3.3 and Annex I, 6.4 (c) (least certain data); and ISO 14044,
4.5.4 and Annex I, 6.4 (c) (recommendations). Show the clause next to each question.

## 5. Small fixes in steps that have a source

- Annex I, 6.3.2: after the run without the use stage, the list of most relevant stages is the
  result of that run plus the use stage. The report shows both runs but does not say this. Add
  the sentence.
- `STAGE_SOURCE` cites "Table 27 and section 6.3.5". Add 6.3.2.

## 6. To check in the standards

The ISO texts are not free. These clause numbers come from secondary sources or from tables of
contents:

- ISO 14044:2006, 4.4.5: the weighting rule is confirmed by Pizzol et al. 2017; the exact words,
  and the words on a "sufficiently comprehensive" set of categories, are not checked.
- ISO 14044:2006, Annex B: the clause on contribution analysis comes from a secondary source.
- ISO 14067:2018, 7.2 ("GHG values in the CFP study report"): the title is checked, the text is
  not. The fossil and biogenic split may be in 6.4.9.2.
- ISO 14044:2006, 4.2.3.7 (comparisons between systems: the same functional unit and equivalent
  system boundaries), cited by the first question of a comparison of products: the text is not
  checked. The functional unit part is also in Annex II of the Recommendation, A.3.2, p. 120.

Check these in a library copy before the next version.

## Sources

- Commission Recommendation (EU) 2021/2279, Annex I (PEF method). https://eur-lex.europa.eu/eli/reco/2021/2279/oj
- Humbert S, Rossi V, Margni M, Jolliet O, Loerincik Y (2009). Life cycle assessment of two baby
  food packaging alternatives: glass jars vs. plastic pots. Int J Life Cycle Assess 14(2):95–106,
  section 2.4. https://doi.org/10.1007/s11367-008-0052-6
- Heijungs R, Kleijn R (2001). Numerical approaches towards life cycle interpretation: five
  examples. Int J Life Cycle Assess 6(3):141–148. https://doi.org/10.1007/BF02978732
- Heijungs R, Suh S (2002). The Computational Structure of Life Cycle Assessment. Kluwer, Dordrecht.
- Pizzol M, Laurent A, Sala S, Weidema B, Verones F, Koffler C (2017). Normalisation and weighting
  in life cycle assessment: quo vadis? Int J Life Cycle Assess 22:853–866.
  https://publications.jrc.ec.europa.eu/repository/handle/JRC101299
- Rousseeuw PJ (1987). Silhouettes: a graphical aid to the interpretation and validation of
  cluster analysis. J Comput Appl Math 20:53–65.
- Steinmann ZJN, Schipper AM, Hauck M, Huijbregts MAJ (2016). How many environmental impact
  indicators are needed in the evaluation of product life cycles? Environ Sci Technol.
  https://doi.org/10.1021/acs.est.5b05179
