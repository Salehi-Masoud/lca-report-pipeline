# Contributing

Questions, problems and ideas are welcome as GitHub issues, also from people who do not write code.

**Never upload confidential results.** If a file does not work, describe what happens, copy the
message, and give the version of SimaPro and the method. If a file is needed, replace the numbers and
the process names with invented ones first, and check that the problem is still there.

## Changing the code

```
pip install -e .
python -m unittest discover -s tests -t .       # all tests
python examples/make_example.py                 # example exports and report
python evaluation/make_data.py                  # data of the evaluation
python evaluation/evaluate.py                   # what the text checks find
python web/build.py --serve                     # the web page on this computer
```

- Write a test first. Expected values are worked out by hand, not copied from the output.
- Every sentence of the report comes from `lcareport/findings.py`, `interpretation.py`, `variants.py`
  or `document.py`, and the tests check that each one passes the claim check of the tool. The only
  exception is the author's answers to the questions of the interpretation.
- A rule from a standard or a method needs its source: document, section and page or table.
- Use invented data only, in the tests and in the examples.
- Keep the dependencies few: the web page downloads them.

## How the code is organised

| Files in `lcareport/` | Task |
|---|---|
| `reader.py`, `products.py`, `combine.py` | read the exports, compare products, add the parts of a system |
| `contrib.py`, `sensitivity.py`, `scenarios.py` | shares, effects, scenarios |
| `significance.py` | the published limits for a difference between two results |
| `sections.py` | the line under a heading: why the section is in the report, with its source |
| `ef31.py`, `pef.py`, `quality.py` | EF 3.1 weighting, PEF hotspots, data quality rating |
| `facts.py`, `wording.py` | the fact sheet, and the checks of a text against it |
| `interpretation.py`, `variants.py` | the Interpretation section, its questions and answers; model variants |
| `findings.py`, `document.py` | the sentences and the content of the report |
| `report.py`, `render_html.py`, `render_docx.py`, `render_pdf.py`, `charts.py` | the report as Markdown, HTML, Word and PDF |
| `settings.py` | the settings saved on the web page, and what still fits a new export |
| `pipeline.py`, `__main__.py`, `webapi.py` | one full run, the command line, the web page |
