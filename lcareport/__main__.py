"""Command line.

    python -m lcareport run export.xlsx --out output
        [--weighting weighting_export.xlsx [--stages stages.csv] [--quality quality.csv]]
        [--scenarios scenarios.csv]
        [--compare other_method.xlsx --mapping mapping.csv --contributor "Process name"]
        [--groups groups.csv] [--change 0.10] [--top 3] [--sheet "Sheet name"]
    python -m lcareport check draft.md output/facts.json [--strict] [--claims]
"""
from __future__ import annotations

import argparse
import json
import sys

from .facts import unsupported_claims, unsupported_numbers
from .wording import unsupported_wording


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="lcareport")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("run", help="analyse an LCA software export")
    p.add_argument("export")
    p.add_argument("--out", default="output")
    p.add_argument("--weighting", help="export of the same model with normalised and weighted "
                                       "results, for the PEF hotspots")
    p.add_argument("--stages", help="CSV: contributor,stage (most relevant life cycle stages; "
                                    "needs --weighting)")
    p.add_argument("--quality", help="CSV: contributor,TeR,GeR,TiR,P (data quality rating; "
                                     "needs --weighting)")
    p.add_argument("--scenarios", help="CSV: scenario,contributor,change_pct")
    p.add_argument("--compare", help="export of the same model with another method")
    p.add_argument("--mapping", help="CSV: category_a,category_b")
    p.add_argument("--contributor", help="contributor to compare between methods")
    p.add_argument("--groups", help="CSV: contributor,group")
    p.add_argument("--change", type=float, default=0.10, help="one-at-a-time change (0.10 = +10%%)")
    p.add_argument("--top", type=int, default=3, help="contributors listed per category")
    p.add_argument("--sheet", help="worksheet to read (default: the first)")
    c = sub.add_parser("check", help="list numbers in a text that are not in facts.json")
    c.add_argument("text")
    c.add_argument("facts")
    c.add_argument("--strict", action="store_true", help="numbers must match the facts exactly")
    c.add_argument("--claims", action="store_true",
                   help="each number must belong to the category or process named in its sentence, "
                        "and words such as 'main contributor' or 'increases' must match the facts")
    args = parser.parse_args(argv)

    if args.command == "run":
        from .pipeline import run          # loaded only here, so "check" starts fast
        try:
            facts = run(args.export, args.out, args.compare, args.mapping, args.contributor,
                        args.groups, args.change, args.top, args.weighting, args.scenarios,
                        args.sheet, args.stages, args.quality)
        except (OSError, ValueError, KeyError) as e:
            print("Error:", e.args[0] if isinstance(e, KeyError) and e.args else e)
            return 2
        print(f"Done: {facts['categories']} categories, report in {args.out}")
        for w in facts["warnings"] + facts.get("pef", {}).get("warnings", []):
            print("Warning:", w)
        return 0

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
