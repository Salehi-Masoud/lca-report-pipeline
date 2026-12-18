# Full report and web page (version 0.3.0)

Approved by Masoud Salehi on 18 December 2026.

## Why

Anyone with SimaPro should be able to export the results and get a finished report with
charts, without opening Excel and without installing anything.

**Goals:** one export is enough for most studies; a report ready to print or edit; a web page
for everyone and the Python command for advanced users, with the same results.

**Non-goals:** building or calculating LCA models; uncertainty analysis; writing the goal,
system boundary or data sources, which the export does not contain (the user adds them).

**Must not happen:** study data leaves the user's computer; a sentence in the report that the
results do not support; a report written from a table that was read wrongly.

## Approaches considered

- **Web page that runs Python in the browser (chosen).** Nothing to install, data stays on the
  computer. First load is slower (Pyodide, numpy, pandas from a public CDN).
- Windows program: works offline, but unsigned programs are blocked on many university PCs.
- Python only: least work, but many SimaPro users would not use it.

## Design

1. **Input.** `Analyze` exports (contributions), `Compare` exports (products side by side),
   several exports added together (parts of one system) or compared (alternatives).
   If the contributions do not add up to the total, the run stops and says why (`--force`).
2. **PEF from one export.** For EF 3.1, normalisation and weighting factors published by the JRC
   are applied to the characterised results. A weighting export still has priority.
3. **Facts.** Totals and amounts with units next to the shares; short names for the processes.
   The text check compares values and units.
4. **One document, four formats.** `document.py` builds the report as a list of blocks from the
   facts; `report.py` (Markdown), `render_html.py`, `render_docx.py` and `render_pdf.py` write it.
   The Markdown version passes the claim check in the tests, so the others contain only checked
   sentences. Sentences come from fixed rules, not from a language model. The PDF does not come from
   the print dialog of a browser, because the settings there can remove the margins and add lines.
5. **Report content.** Summary with key findings; goal and scope; climate change by process with
   credits apart; contributions (one stacked bar per category); PEF hotspots with the 80% line;
   groups, scenarios, method comparison only when given; annex with tables, full names, method
   notes, limits and the source files.
6. **Web page.** `web/` is static. A worker loads Pyodide and the same `lcareport` package.
   A content security policy allows downloads only from the page itself and the CDN.

## Plan

Each task: failing test, code, all tests pass.

| # | Task | Files | Proved by |
|---|---|---|---|
| 1 | Product comparison exports, stop on wrong totals | `reader.py`, `products.py` | a Compare table is never read as contributions; a 10% gap stops the run |
| 2 | EF 3.1 factors | `ef31.py` | factors round to JRC Table 10; weights add up to 100; hand-calculated score |
| 3 | Short names | `names.py` | unique, readable, the analysed process becomes "Direct emissions" |
| 4 | Amounts, units and kinds in facts and checks | `facts.py`, `wording.py` | 26.6 kg is not supported by 26.6%; `kg CO2-eq`, `kg CO₂ eq` and scientific notation are read |
| 5 | Join several exports | `combine.py` | totals add up; each file becomes a group; other method is refused |
| 6 | Clustering without scipy (smaller download) | `ml.py` | same groups as scipy on random profiles |
| 7 | Findings and document | `findings.py`, `document.py`, `report.py` | report passes the claim check for every kind of study |
| 8 | Charts and HTML | `charts.py`, `render_html.py` | every bar labelled; valid XML; looked at in a browser |
| 9 | Word with editable charts | `render_docx.py` | opens in Word; looked at as rendered pages |
| 10 | Command line and PDF | `pipeline.py`, `__main__.py`, `render_pdf.py` | real commands; pages looked at |
| 11 | Web page | `webapi.py`, `web/` | driven in a real browser, with no request that carries data |
| 12 | Examples, guide, README, tests on Windows and Linux | `examples/`, `docs/`, `.github/` | commands in the guide are run as written |

**Inputs most likely to break it:** columns removed by hand; very small numbers (human toxicity,
1e-9); credits that make a total close to zero or negative; two processes with the same short
name; a method that is not EF 3.1; only one or two categories (damage exports).
