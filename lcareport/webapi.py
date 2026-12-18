"""The functions behind the web page. Each takes and returns JSON text, so the browser
(Pyodide) and the tests use them in the same way. They write no file outside `folder`.

Answers are {"ok": true, ...} or {"ok": false, "error": "a message for the user"}.
"""
from __future__ import annotations

import functools
import io
import json
import os
import zipfile

from .combine import combine
from .contrib import abs_shares, shares
from .document import missing_scope
from .facts import _r, unsupported_claims, unsupported_numbers
from .names import analysed_amount, clean_product, short_names
from .pipeline import DoubtfulInput, run
from .reader import inspect_export, read_export
from .wording import unsupported_wording


def _answer(function):
    @functools.wraps(function)
    def wrapped(*args):
        try:
            return json.dumps({"ok": True, **function(*args)}, ensure_ascii=False)
        except DoubtfulInput as e:
            return json.dumps({"ok": False, "error": str(e), "can_force": True}, ensure_ascii=False)
        except (ValueError, KeyError) as e:
            text = str(e.args[0]) if e.args else str(e)
            return json.dumps({"ok": False, "error": text}, ensure_ascii=False)
        except Exception as e:                       # a fault of this tool: show it, do not hide it
            return json.dumps({"ok": False, "error": f"The tool failed on this input "
                                                     f"({type(e).__name__}: {e})."}, ensure_ascii=False)
    return wrapped


@_answer
def describe(paths: str) -> dict:
    """What each file is, and a proposal for its role: "results", "weighting" (weighted results
    of the same model) or "method" (the same model with another method)."""
    files, first = [], None
    for path in json.loads(paths):
        item = {"path": path, "name": os.path.basename(path)}
        try:
            found = inspect_export(path, None)
        except (ValueError, KeyError) as e:
            files.append({**item, "error": str(e.args[0] if e.args else e).replace(path, item["name"])})
            continue
        except Exception:                            # not an Excel file, or a damaged one
            files.append({**item, "error": "This is not a readable Excel file (.xlsx). Files of the "
                                           "old type .xls must be saved as .xlsx first."})
            continue
        meta = found["meta"]
        product = meta.get("Product", "") or meta.get("Product 1", "")
        item.update(kind=found["kind"], method=meta.get("Method", ""), indicator=meta.get("Indicator", ""),
                    product=clean_product(product), amount=analysed_amount(product),
                    categories=len(found["categories"]), columns=len(found["columns"]), role="results")
        if found["kind"] != "weighting":
            if first is None:
                first = item
            elif item["method"] != first["method"]:
                item["role"] = "method"
        files.append(item)
    if first is not None:
        for item in files:
            if item.get("kind") == "weighting":
                item["role"] = "weighting"
    products = [f.get("product") for f in files if f.get("role") == "results"]
    return {"files": files,
            # the same product twice cannot be two parts, so it is a comparison of two versions
            "mode": "products" if len(products) > len(set(products)) else "add"}


@_answer
def processes(paths: str) -> dict:
    """The processes of the results files with their share, for the group and scenario lists."""
    exports = [read_export(p) for p in json.loads(paths)]
    full, groups = combine(exports) if len(exports) > 1 else (exports[0], {})
    exp = full.main()
    labels = short_names(list(exp.contrib.columns), exp.meta.get("Product", ""))
    category = next((c for c in exp.contrib.index
                     if c.lower().startswith(("climate change", "global warming"))), exp.contrib.index[0])
    row = exp.contrib.loc[category]
    share = 100 * shares(exp).loc[category]
    if share.isna().any() or share.abs().max() > 100:          # as in the report: large credits
        share = 100 * abs_shares(exp).loc[category]
    order = sorted(exp.contrib.columns, key=lambda c: -abs(row[c]))
    return {"category": category, "processes": [
        {"name": c, "label": labels[c], "group": groups.get(c, ""), "share": _r(share[c]) or 0.0}
        for c in order]}


@_answer
def create(options: str, folder: str) -> dict:
    """Write the report into `folder`. options: results [paths], weighting, method (paths or
    null), mode "add" or "products", title, author, scope {label: text}, groups {process: group},
    scenarios {name: {process: change in %}}, force."""
    o = json.loads(options)
    facts = run(o["results"], folder, weighting=o.get("weighting"), compare=o.get("method"),
                products=o.get("mode") == "products", groups=o.get("groups") or None,
                scenarios=o.get("scenarios") or None, force=bool(o.get("force")),
                report={k: o.get(k) for k in ("title", "author", "scope", "created")}, pdf=False)
    with open(os.path.join(folder, "report.html"), encoding="utf-8") as f:
        page = f.read()
    hint = missing_scope(facts)
    return {"html": page, "kind": facts["kind"], "notes": facts["notes"] + ([hint] if hint else []),
            "warnings": facts["warnings"] + facts.get("pef", {}).get("warnings", [])}


@_answer
def pdf(folder: str) -> dict:
    """Write report.pdf from the facts of the last report."""
    from .render_pdf import unknown_characters, write_pdf      # needs ReportLab, loaded when it is used
    with open(os.path.join(folder, "facts.json"), encoding="utf-8") as f:
        facts = json.load(f)
    write_pdf(facts, os.path.join(folder, "report.pdf"))
    return {"unknown": unknown_characters(facts)}


def tables_zip(folder: str) -> bytes:
    """Everything except the HTML and Word report: tables, facts.json, Markdown and the brief."""
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(os.listdir(folder)):
            if name.endswith((".csv", ".json", ".md")):
                z.write(os.path.join(folder, name), name)
    return out.getvalue()


@_answer
def check(text: str, folder: str) -> dict:
    """Sentences of a text that the results of the last report do not support."""
    with open(os.path.join(folder, "facts.json"), encoding="utf-8") as f:
        facts = json.load(f)
    missing = list(dict.fromkeys(unsupported_numbers(text, facts)))
    found = {}
    for number, sentence in unsupported_claims(text, facts):
        reason = (f"{number} is not in the results." if number in missing else
                  f"{number} is in the results, but not for what this sentence names.")
        found.setdefault(sentence, []).append(reason)
    for phrase, sentence, reason in unsupported_wording(text, facts):
        found.setdefault(sentence, []).append(f"“{phrase}”: {reason}.")
    return {"found": [{"sentence": s, "reasons": list(dict.fromkeys(r))} for s, r in found.items()]}
