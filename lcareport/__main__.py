"""Command line.

    python -m lcareport run export.xlsx --out output

More than one file: parts of one system are added together; with --products the files
are alternatives and are compared. A "Compare" export is recognised.

    python -m lcareport run part_1.xlsx part_2.xlsx
    python -m lcareport run product_A.xlsx product_B.xlsx --products

Options that add a part to the report:

    --title "..." --author "..." --scope goal_and_scope.txt
    --groups groups.csv  --scenarios scenarios.csv
    --compare other_method.xlsx [--mapping mapping.csv] [--contributor "Process name"]
    --weighting weighting_export.xlsx  --stages stages.csv  --quality quality.csv
    --settings settings.json          (the file saved on the web page)
    --variant other_choice.xlsx       (the same model with another modelling choice; repeat for more)
    --answers questions.csv           (the author's answers to the questions of the interpretation)
    --change 0.10  --top 3  --sheet "Sheet name"  --force

Check a text against the results of a run:

    python -m lcareport check draft.md output/facts.json [--strict] [--claims]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from .facts import unsupported_claims, unsupported_numbers
from .wording import unsupported_wording


def _run(args) -> int:
    from .pipeline import DoubtfulInput, run          # loaded only here, so "check" starts fast
    try:
        scope = None
        if args.scope:
            with open(args.scope, encoding="utf-8-sig") as f:
                scope = f.read()
        facts = run(args.export, args.out, compare=args.compare, mapping=args.mapping,
                    contributor=args.contributor, groups=args.groups, change=args.change,
                    top=args.top, weighting=args.weighting, scenarios=args.scenarios,
                    sheet=args.sheet, stages=args.stages, quality=args.quality,
                    products=args.products, force=args.force, settings=args.settings,
                    variants=args.variant, answers=args.answers,
                    report={"title": args.title, "author": args.author, "scope": scope})
    except ModuleNotFoundError as e:
        print(f"Error: the Python package {e.name} is missing. In the folder of lca-report-pipeline, "
              "run: pip install .")
        return 2
    except DoubtfulInput as e:
        print("Error:", e, "To write the report anyway, use --force.")
        return 2
    except PermissionError as e:
        print(f"Error: cannot open or write {e.filename}. Close it if it is open in Word or Excel, "
              "and run the command again.")
        return 2
    except (OSError, ValueError, KeyError) as e:
        print("Error:", e.args[0] if isinstance(e, KeyError) and e.args else e)
        return 2
    for w in facts["warnings"] + facts.get("pef", {}).get("warnings", []):
        print("Warning:", w)
    for note in facts["provenance"].get("settings_changes", []) + facts["notes"]:
        print("Note:", note)
    from .document import missing_scope
    from .interpretation import answer_notes
    from .render_pdf import unknown_characters
    notes = answer_notes(facts) if facts["report"].get("answers") else [
        "No question of the interpretation is answered. The questions are in questions.csv: write your answers "
        "in its column 'answer' and run again with --answers questions.csv."]
    for note in notes:
        print("Note:", note)
    if missing_scope(facts):
        print("Note:", missing_scope(facts), "Use --scope.")
    if unknown_characters(facts):
        print("Note: report.pdf shows a box for characters that its font does not have "
              f"({unknown_characters(facts)[:20]}). Use report.docx for these.")
    print(f"Done: {facts['categories']} impact categories. In the folder {args.out}: report.pdf, "
          "report.docx, report.html, the tables (CSV) and facts.json.")
    return 0


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):           # a Windows console cannot print every sign
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(prog="lcareport")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("run", help="analyse an LCA software export")
    p.add_argument("export", nargs="+", help="Excel export(s)")
    p.add_argument("--out", default="output", help="folder for the results (default: output)")
    p.add_argument("--products", action="store_true",
                   help="the files are alternative products: compare them, do not add them")
    p.add_argument("--title", help="title of the report")
    p.add_argument("--author", help="author of the report")
    p.add_argument("--scope", help="text file with lines such as 'Goal: ...', 'Functional unit: ...', "
                                   "'System boundary: ...' and 'Data sources: ...'")
    p.add_argument("--groups", help="CSV: contributor,group")
    p.add_argument("--scenarios", help="CSV: scenario,contributor,change_pct")
    p.add_argument("--compare", help="export of the same model with another method")
    p.add_argument("--mapping", help="CSV: category_a,category_b (default: the same names, or known "
                                     "pairs of EF 3.1 and ReCiPe 2016)")
    p.add_argument("--contributor", help="contributor to compare between methods (default: the one "
                                         "that differs most)")
    p.add_argument("--weighting", help="export with weighted results, for the PEF hotspots. Not "
                                       "needed for EF 3.1: the tool has the factors")
    p.add_argument("--stages", help="CSV: contributor,stage (most relevant life cycle stages)")
    p.add_argument("--quality", help="CSV: contributor,TeR,GeR,TiR,P (data quality rating)")
    p.add_argument("--settings", help="settings file saved on the web page: texts, groups, stages, scores "
                                      "and scenarios. The other options have priority")
    p.add_argument("--variant", action="append", help="export of the same model with another modelling "
                                                      "choice, such as another allocation. Repeat for more")
    p.add_argument("--answers", help="CSV: question,answer (the number of the question and your answer). "
                                     "questions.csv in the output folder has the questions")
    p.add_argument("--change", type=float, default=0.10, help="one-at-a-time change (0.10 = +10%%)")
    p.add_argument("--top", type=int, default=3, help="contributors listed per category")
    p.add_argument("--sheet", help="worksheet to read (default: the first)")
    p.add_argument("--force", action="store_true",
                   help="write the report even if the contributions do not add up to the total, or "
                        "if files to add are results of the same product")
    c = sub.add_parser("check", help="list numbers in a text that are not in facts.json")
    c.add_argument("text")
    c.add_argument("facts")
    c.add_argument("--strict", action="store_true", help="numbers must match the facts exactly")
    c.add_argument("--claims", action="store_true",
                   help="each number must belong to the category or process named in its sentence, "
                        "and words such as 'main contributor' or 'increases' must match the facts")
    args = parser.parse_args(argv)

    if args.command == "run":
        return _run(args)

    with open(args.text, encoding="utf-8") as f:
        text = f.read()
    with open(args.facts, encoding="utf-8") as f:
        facts = json.load(f)
    if args.claims:
        bad = unsupported_claims(text, facts, strict=args.strict)
        for number, sentence in bad:
            print(f"Not supported: {number}  in: {sentence}")
        words = unsupported_wording(text, facts)
        for phrase, sentence, reason in words:
            print(f"Wording not supported: '{phrase}' ({reason})  in: {sentence}")
        bad = bad + words
    else:
        bad = unsupported_numbers(text, facts, strict=args.strict)
        if bad:
            print("Not in the facts: " + ", ".join(bad))
    if bad:
        return 1
    print("OK: every number and date is in the facts." if not args.claims else
          "OK: every number belongs to what its sentence names, and the checked words match "
          "the facts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
