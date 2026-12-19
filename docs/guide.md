# Guide: from a SimaPro export to a finished report

For people who calculate LCA models in SimaPro and want the results as a report. You do not
need Python for the web page.

## 1. Export from SimaPro

1. Select your process or product stage and calculate with **Analyze**.
2. Open the impact assessment results and show **Characterisation** as a table, with one
   column for each process. These columns become the bars of the report, so choose the level
   of detail that you want to discuss.
3. Export the table to Excel and save it as `.xlsx`. Do not delete rows or columns.

With the method **Environmental Footprint 3.1**, this one file is enough for the PEF hotspots.
With another method, such as ReCiPe, you get the same report without the PEF part.

## 2. Make the report

Open **https://salehi-masoud.github.io/lca-report-pipeline/** and choose the file. It appears in the
box, with the name of the product and the method, so you can see that it is the right one. Then
click **Create the report**. The file stays on your computer: the page reads it inside your browser.

| You have | Do this | The report shows |
|---|---|---|
| one export | choose it | contributions, climate change by process, PEF hotspots |
| parts of one system, such as production and transport | choose all files, "parts of one system" | the sum, and the share of each file |
| two or more alternatives | one export made with **Compare**, or one file for each, "alternatives" | the products side by side |
| the same model with a second method | choose both files | where the main contributor depends on the method |

Optional, on the same page:

- **Goal, functional unit, system boundary, data sources, assumptions and limits**, each in its own
  field. The export does not have them, and a complete LCA report needs them. A field that you leave
  empty does not appear in the report.
- **Groups**, for example Energy, Transport and Packaging.
- **Life cycle stages**, such as Raw materials, Manufacturing or Use. Choose one for every process, or
  type your own name. The report then shows the most relevant stages.
- **Data quality**, with scores from 1 (excellent) to 5 (poor) for technology, geography, time and
  precision. Only the most relevant processes need scores. The report gives the rating of the study.
- **Scenarios**, for example "30% less diesel". Each one changes one or more processes.

The stages and the data quality are parts of the PEF hotspots, so they need a result of EF 3.1, or a
second file with the weighted results.

Then click **Save as PDF**, or **Save as Word** to edit the report. The charts in the Word file are
Word charts: right-click a chart and choose Edit Data. The ZIP file has all tables
as CSV, so you do not need to calculate them again.

**When the model changes**, you do not have to fill in everything again. Click **Save settings** before
you close the page. Next time, choose the new export, click **Open saved settings** and choose that
file. The page tells you which processes are new and which are no longer there. The file holds your
texts and choices and the names of the processes, but no result values.

## 3. Read the report

- **Summary:** total climate change, the single score, and the main findings in sentences.
- **Goal and scope:** what you wrote in the fields.
- **Climate change by process:** each process with its amount. Credits are red.
- **Contributions in all impact categories:** one bar for each category, divided by process.
- **PEF hotspots:** the categories that together reach 80% of the single score, and the
  processes behind them.
- **Annex:** all numbers, the full process names, the method notes and the limits.

Fixed rules write all sentences from your results; no language model is used. The report
describes the results. The interpretation for your decision is still yours.

## 4. Check a text

Paste a text about the results, written by you or by an AI tool, under **Check a text against
these results**. The check lists sentences with a number that is not in the results, a number that
belongs to another process or category, or words such as "main contributor" that the results do
not support. It reads English only, and it does not find every mistake, so read the text yourself
too.

## 5. If something does not work

| Message | Reason and solution |
|---|---|
| "the contributions do not add up to the total" | A column was removed, or the table is not a contribution analysis. Export it again. You can also write the report anyway, with a warning inside. |
| "No 'Impact category' ... table found" | The file is not an export of impact assessment results. |
| "... are results of the same product" | You chose two versions of one model, so adding them would count it twice. Remove one, or choose "alternatives" to compare them. |
| "The files cannot be added" | The files use different methods, categories or units. Calculate them with the same method. |
| "PEF hotspots are not included" | The method is not EF 3.1, or categories are missing. The rest of the report is complete. |
| "The PDF shows □ in place of these characters" | The fonts of the PDF have Latin, Greek and Cyrillic letters. For other names, such as Chinese ones, use the Word file. |
| "This is not a settings file" | Choose the file that **Save settings** made. Its name ends with "settings.json". |
| "Choose a life cycle stage for every process" | The rule needs all processes. Choose the missing stages, or empty all of them. |
| "The program could not be loaded" | Your network may block `cdn.jsdelivr.net`. Try another network or use the Python command. |

## 6. For Python users

```
pip install .
lcareport run export.xlsx --out my_report
lcareport run production.xlsx transport.xlsx --out my_report
lcareport run product_A.xlsx product_B.xlsx --products --out my_report
lcareport run --help
```

The command gives the same report as the web page. With `--settings` it uses a file that you saved
there. The README describes all options and files.

**Questions or a file that does not work?** Open an issue on GitHub. Do not attach confidential
results: describe the problem, or send a file with invented numbers.
