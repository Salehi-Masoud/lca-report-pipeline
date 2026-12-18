# Evaluation of the checks

Sentences about the invented example data (`evaluation/data/facts.json`), each with one planted mistake, or correct. Written to test the checks, so the table shows what each check can and cannot find; it is not a measure of how often a language model makes these mistakes. Run `python evaluation/evaluate.py` to repeat it.

| Planted mistake | Sentences | Found by `check` | Found by `check --claims` |
|---|---|---|---|
| invented number | 2 | 2 | 2 |
| invented date | 1 | 1 | 1 |
| number of another category | 2 | 0 | 2 |
| number of another process | 2 | 0 | 2 |
| number of another scenario or category | 2 | 0 | 2 |
| number of another stage | 1 | 0 | 1 |
| wrong rounding | 1 | 1 | 1 |
| wrong rank | 3 | 0 | 3 |
| wrong share word | 2 | 0 | 2 |
| wrong direction | 2 | 0 | 2 |
| wrong most relevant category | 2 | 0 | 2 |
| wrong most relevant process | 1 | 0 | 1 |
| vague word (not checked) | 1 | 0 | 0 |
| process not named (not checked) | 1 | 0 | 0 |
| share written as an amount | 2 | 2 | 2 |
| wrong unit | 2 | 2 | 2 |
| **all mistakes** | 27 | 8 | 25 |

Correct sentences: 23. Listed by `check`: 0. Listed by `check --claims`: 1.

Correct sentences that were listed:

- It gives 58.0% of particulate matter.

A sentence that gives a number without naming its process is listed on purpose, so that a person checks what it refers to.

Mistakes that `check --claims` does not find:

- Diesel gives only a small part of particulate matter.
- It is the main contributor to land use.

Vague words such as "a small part" and sentences that do not name the process are not checked. A person still reads the text.
