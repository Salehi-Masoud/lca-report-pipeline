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
| the same model with another modelling choice, such as another allocation or another dataset | choose both files; for the second one, choose "Same model, other modelling choice" | how much each result changes, and whether the main findings hold |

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

**Your interpretation.** Under the report, the page shows five questions that only you can answer,
for example "Why is Electricity the main contributor to climate change?" and "What do you recommend,
to whom, and is it feasible?". Each question names the clause of ISO 14044 or of the PEF method
that it comes from. Write your answers and click **Update the report**. They appear in
the report under "The author's interpretation", with your name. A question without an answer is
left out. If an answer has a number that is not in the results, the page lists it: this is fine for
a number from another study, but check the others.

**When the model changes**, you do not have to fill in everything again. Click **Save settings** before
you close the page. Next time, choose the new export, click **Open saved settings** and choose that
file. The page tells you which processes are new and which are no longer there. The file holds your
texts, choices and answers and the names of the processes, but no result values.

## 3. Read the report

- **Summary:** total climate change, the single score, and the main findings in sentences.
- **Goal and scope:** what you wrote in the fields.
- **Climate change by process:** each process with its amount. Credits are red.
- **Contributions in all impact categories:** one bar for each category, divided by process.
- **PEF hotspots:** the categories that together reach 80% of the single score, and the
  processes behind them.
- **Model variants:** how much each result changes with another modelling choice, and which changes
  are more than the published limit for their impact category.
- **Interpretation:** how solid the main findings are, what the completeness and consistency checks
  found, the conclusions that follow from the numbers, and the limits of the study. A difference
  between two products counts when it is more than the published limit for its impact category
  (Humbert et al. 2009), for example 10% for climate change and 30% for acidification; the report
  shows the table of limits. Categories without a limit are not judged. Then your answers, if you
  wrote them.
- **Annex:** all numbers, the full process names, the method notes and the limits.

Fixed rules write all sentences from your results, except your answers; no language model is used.
The rules cannot know why a process is large, whether the results answer the questions of your
goal, or what to recommend. The questions leave these to you.

### Why each section is there

Every section follows a published source. In the report, the sections whose purpose is not obvious
say so in a grey line under their heading.

| Section | Why it is there | Source |
|---|---|---|
| Summary | A report starts with a summary that can be read on its own. | Annex I, 7.1.1 |
| Goal and scope | The report gives the goal and the scope of the study; you write them. | ISO 14044:2006, 4.2; Annex I, 7.1.3 |
| Climate change by process | The processes behind a result show where to act. Here in amounts, with credits apart, and with the fossil, biogenic and land use parts apart when each is more than 5%. | Annex I, 6.3 and 4.4.10 |
| Contributions in all impact categories | A PEF study uses all impact categories, without exclusion. | Annex I, 3.2.3 |
| PEF hotspots | The most relevant impact categories and processes, with their shares. The most relevant elementary flows need an inventory export and are not in the report. | Annex I, 6.3 |
| Life cycle stages, data quality | Steps of the hotspot analysis, from your stages and scores. | Annex I, 6.3.2 and 4.6.5.8 |
| Groups | Your own groups of processes: a sum, with no other method. | none |
| Scenarios, model variants, comparison of methods | Sensitivity checks: how much the results change with another input, modelling choice or impact assessment method. | ISO 14044:2006, 4.5.3.3; Annex I, 6.2 (b) |
| Interpretation | Checks the model against the goal, and draws conclusions, limits and recommendations. | ISO 14044:2006, 4.5; Annex I, 6 |
| Differences between products, or between a variant and the model | A difference counts when it is more than the limit for its impact category. | Humbert et al. 2009, section 2.4 |
| Annex | Technical details: all results and the data of the checks. | Annex I, 7.1.5 |
| Method notes and limits | All limits and assumptions of the study are reported. | Annex I, 3.2.5 |
| Source of the results | The files and settings behind the results, so that others can check them. | Annex I, 2.2 (5) |

Annex I is Annex I of Commission Recommendation (EU) 2021/2279, the PEF method. The review of every
step is in [design/2026-12-22-sources-review.md](design/2026-12-22-sources-review.md).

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
| "The model variant ... does not use the same method" | Calculate the variant with the same method and export the same table as the model. |
| "A model variant is compared with one model" or "Model variants can be used with one results file only" | Give one file as the results and each variant as one file. Variants do not work with alternatives or with parts of a system. |
| "The question ... is now ..." | The results changed, so a question has new words, for example another main contributor. Check that your answer still fits. |
| "The program could not be loaded" | Your network may block `cdn.jsdelivr.net`. Try another network or use the Python command. |

## 6. For Python users

```
pip install .
lcareport run export.xlsx --out my_report
lcareport run production.xlsx transport.xlsx --out my_report
lcareport run product_A.xlsx product_B.xlsx --products --out my_report
lcareport run export.xlsx --variant mass_allocation.xlsx --out my_report
lcareport run export.xlsx --answers my_report/questions.csv --out my_report
lcareport run --help
```

The command gives the same report as the web page. Each run writes the questions of the
interpretation to `questions.csv`; write your answers in its column `answer` and give the file back
with `--answers`. With `--settings` it uses a file that you saved on the web page. The README
describes all options and files.

**Questions or a file that does not work?** Open an issue on GitHub. Do not attach confidential
results: describe the problem, or send a file with invented numbers.
