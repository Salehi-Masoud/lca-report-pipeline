"""Test the checks on a fixed set of sentences about the example data.

    python evaluation/evaluate.py

sentences.csv has correct sentences and sentences with one planted mistake
each, all about examples/output/facts.json (invented data). The script runs
the two commands of the tool on every sentence:

- "check": numbers and dates that are not in the facts;
- "check --claims": also numbers given to the wrong category, process, stage
  or scenario, and words such as "main contributor" or "increases" that the
  facts do not support.

It writes results.md. The sentences were written to test the checks; they are
not a sample of language-model output, so the results show what each check
can and cannot find, not how often a model makes each mistake.
"""
from __future__ import annotations

import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from lcareport.facts import unsupported_claims, unsupported_numbers  # noqa: E402
from lcareport.wording import unsupported_wording  # noqa: E402

FACTS = os.path.join(ROOT, "examples", "output", "facts.json")
SENTENCES = os.path.join(HERE, "sentences.csv")
RESULTS = os.path.join(HERE, "results.md")


def evaluate(facts: dict, rows: list) -> list:
    out = []
    for r in rows:
        s = r["sentence"]
        numbers = bool(unsupported_numbers(s, facts))
        claims = bool(unsupported_claims(s, facts)) or bool(unsupported_wording(s, facts))
        out.append({**r, "check": numbers, "claims": claims})
    return out


def summary(results: list) -> str:
    errors = [r for r in results if r["kind"] == "error"]
    correct = [r for r in results if r["kind"] == "correct"]
    kinds = list(dict.fromkeys(r["mistake"] for r in errors))
    lines = ["# Evaluation of the checks", "",
             "Sentences about the invented example data (`examples/output/facts.json`), each with "
             "one planted mistake, or correct. Written to test the checks, so the table shows what "
             "each check can and cannot find; it is not a measure of how often a language model "
             "makes these mistakes. Run `python evaluation/evaluate.py` to repeat it.", "",
             "| Planted mistake | Sentences | Found by `check` | Found by `check --claims` |",
             "|---|---|---|---|"]
    for k in kinds:
        group = [r for r in errors if r["mistake"] == k]
        lines.append(f"| {k} | {len(group)} | {sum(r['check'] for r in group)} "
                     f"| {sum(r['claims'] for r in group)} |")
    lines.append(f"| **all mistakes** | {len(errors)} | {sum(r['check'] for r in errors)} "
                 f"| {sum(r['claims'] for r in errors)} |")
    lines += ["", f"Correct sentences: {len(correct)}. Listed by `check`: "
                  f"{sum(r['check'] for r in correct)}. Listed by `check --claims`: "
                  f"{sum(r['claims'] for r in correct)}.", ""]
    listed = [r["sentence"] for r in correct if r["check"] or r["claims"]]
    if listed:
        lines += ["Correct sentences that were listed:", ""] + [f"- {s}" for s in listed] + [
            "", "A sentence that gives a number without naming its process is listed on purpose, "
                "so that a person checks what it refers to.", ""]
    missed = [r["sentence"] for r in errors if not r["claims"]]
    if missed:
        lines += ["Mistakes that `check --claims` does not find:", ""] + [f"- {s}" for s in missed] + [
            "", "Vague words such as \"a small part\" and sentences that do not name the process "
                "are not checked. A person still reads the text.", ""]
    return "\n".join(lines)


def main() -> int:
    with open(FACTS, encoding="utf-8") as f:
        facts = json.load(f)
    with open(SENTENCES, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    text = summary(evaluate(facts, rows))
    with open(RESULTS, "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
