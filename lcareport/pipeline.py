"""One full run: read the exports, analyse them and write traceable outputs."""
from __future__ import annotations

import csv
import datetime
import hashlib
import json
import os
import re

from . import __version__, ef31
from . import interpretation as interp
from . import sections
from . import variants as model_variants
from .combine import combine
from .contrib import abs_shares, group_shares, shares, top_contributors
from .facts import build_facts
from .findings import listed
from .names import clean_product, short_names
from .pef import (check_inputs, climate_change_split, most_relevant_categories,
                  most_relevant_processes, most_relevant_stages)
from .products import product_facts, products_from_exports, read_products
from .quality import read_quality, study_quality
from .reader import inspect_export, read_export
from .render_docx import write_docx
from .render_html import write_html
from .report import write_llm_brief, write_markdown
from .scenarios import check_scenarios, read_scenarios, scenario_results
from .settings import match, read_settings
from .sensitivity import compare_methods, default_mapping, one_at_a_time, widest_difference


def _sha256(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _two_columns(source) -> dict:
    """A two-column CSV file, or the same content as a dictionary."""
    if isinstance(source, dict):
        return {str(k): str(v).strip() for k, v in source.items() if str(v).strip()}
    with open(source, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    return {r[0].strip(): r[1].strip() for r in rows[1:] if len(r) >= 2 and r[0].strip()}


def _report_details(report: dict | None) -> dict:
    r = {k: v for k, v in (report or {}).items() if v}
    scope = r.pop("scope", None) or {}
    if isinstance(scope, dict):            # {"Functional unit": "1 ton ..."}; a text can have lines
        rows = [(k, v) for k, text in scope.items() for k, v in zip(
            [k] + [""] * text.count("\n"), text.strip().splitlines())]
    else:                                  # a text: "Functional unit: 1 ton ..." on a line
        found = [re.match(r"([^:]{2,40}):\s+(.*)", line.strip()) or ("", "", line) for line in scope.splitlines()]
        rows = [(m[1], m[2]) for m in found]
    rows = [[k.strip(), v.strip()] for k, v in rows if v.strip()]
    if rows:
        r["scope"] = rows
    r.setdefault("created", datetime.date.today().isoformat())
    return r


class DoubtfulInput(ValueError):
    """The report would probably be wrong. force=True writes it, with a warning inside."""


class TotalsError(DoubtfulInput):
    """The contributions of an export do not add up to its totals."""


class SameProductError(DoubtfulInput):
    """Files to add are results of the same product, so it would count twice."""


def _checked(path: str, sheet, force: bool):
    """Read a contribution export, and stop when its contributions do not add up."""
    exp = read_export(path, sheet=sheet)
    if exp.warnings and not force:
        more = len(exp.warnings) - 3
        raise TotalsError(
            f"{os.path.basename(path)}: the contributions do not add up to the total, so the shares "
            "would be wrong. Was a column removed, or is the file not a contribution analysis? "
            + " ".join(w + "." for w in exp.warnings[:3])
            + (f" The same for {more} more categories." if more > 0 else ""))
    return exp


def _names(exports: list, paths: list, short: bool = False) -> tuple[list, dict]:
    """(a name for each file, {product: its files} for products that are in several files).
    The name is the product, or the file name for a product that is in several files."""
    files = {}
    products = [clean_product(e.meta.get("Product", "")) for e in exports]
    for product, path in zip(products, paths):
        files.setdefault(product, []).append(os.path.basename(path))
    repeated = {p: f for p, f in files.items() if p and len(f) > 1}
    label = short_names([p for p in files if p], "") if short else {p: p for p in files}
    return [os.path.splitext(os.path.basename(path))[0] if product in repeated or not product
            else label[product] for product, path in zip(products, paths)], repeated


def _add(exports: list, paths: list, force: bool):
    """The sum of the parts of a system. The same product twice is probably a wrong file."""
    names, repeated = _names(exports, paths, short=True)
    same = [f"{' and '.join(files)} are results of the same product, '{product}'"
            for product, files in repeated.items()]
    if same and not force:
        raise SameProductError(
            f"{'; '.join(same)}. Adding them would count it twice. Give the files of different parts, "
            "or compare the files as alternatives.")
    full, groups = combine(exports, names)
    full.warnings += [f"{s}. They are added, so it counts twice." for s in same]
    return full, groups


def pef_hotspots(exp, weighting: str | None = None, sheet: str | None = None) -> tuple[dict | None, str | None]:
    """(the most relevant impact categories and processes, with the weighted results behind them,
    None), or (None, the reason why the export cannot give them)."""
    if weighting:
        weighted, source = read_export(weighting, sheet=sheet).main(), "the weighting export"
        warnings = check_inputs(weighted, exp) + weighted.warnings
    else:
        (weighted, reason), source, warnings = ef31.weight(exp), ef31.SOURCE, []
        if weighted is None:
            return None, reason
        if float(weighted.total.sum()) <= 0:
            return None, "the single score is not positive"
    categories = most_relevant_categories(weighted)
    relevant = list(categories[categories["most_relevant"]]["category"])
    return {"categories": categories, "processes": most_relevant_processes(exp, relevant),
            "weighted": weighted, "warnings": warnings, "weighting_source": source}, None


def _interpret(facts: dict, change: float, answers, saved, changes: list, used) -> None:
    """The Interpretation section: its numbers, and the answers of the author to its questions."""
    facts["interpretation"] = interp.build(facts, 100 * change)
    facts["sections"] = dict(sections.SOURCES)
    asked = interp.questions_of(facts)
    stored = (saved or {}).get("answers") or {}
    given = interp.read_answers(answers)
    if stored:
        changes += interp.changed_questions({k: v for k, v in stored.items() if str(k) not in map(str, given)}, asked)
    merged = {**interp.read_answers(stored), **given}
    facts["report"]["answers"] = [{**q, "answer": merged[q["number"]]} for q in asked if q["number"] in merged]
    if answers and not isinstance(answers, dict):
        used("Answers to the questions", answers)


def _variant_table(facts: dict):
    import pandas as pd
    rows = [{"variant": v["variant"], "category": r["category"], "unit": r["unit"], "result": r["result_value"],
             "change_pct": r["change_pct"]} for v in facts.get("variants", []) for r in v["results"]]
    return pd.DataFrame(rows) if rows else None


def _question_table(facts: dict):
    """The questions of the interpretation, with the answers so far: the author fills in the
    column answer and gives the file back with --answers."""
    import pandas as pd
    answered = {a["number"]: a["answer"] for a in facts["report"].get("answers") or []}
    return pd.DataFrame([{"question": q["number"], "text": q["question"], "answer": answered.get(q["number"], "")}
                         for q in interp.questions_of(facts)])


def _write(out_dir: str, facts: dict, tables: dict, pdf: bool) -> None:
    os.makedirs(out_dir, exist_ok=True)
    if "interpretation" in facts:
        tables = {**tables, "questions.csv": (_question_table(facts), False)}
    for name, (table, index) in tables.items():
        if table is not None:
            table.to_csv(os.path.join(out_dir, name), index=index)
    with open(os.path.join(out_dir, "facts.json"), "w", encoding="utf-8") as f:
        json.dump(facts, f, indent=2, ensure_ascii=False)
    for name, text in (("report.md", write_markdown(facts)), ("report.html", write_html(facts)),
                       ("llm_brief.md", write_llm_brief(facts))):
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
            f.write(text)
    write_docx(facts, os.path.join(out_dir, "report.docx"))
    if pdf:
        from .render_pdf import write_pdf          # loaded only here: the web page makes the PDF later
        write_pdf(facts, os.path.join(out_dir, "report.pdf"))


def run(export, out_dir: str, compare: str | None = None, mapping=None,
        contributor: str | None = None, groups=None, change: float = 0.10,
        top: int = 3, weighting: str | None = None, scenarios=None,
        sheet: str | None = None, stages=None, quality=None,
        products: bool = False, force: bool = False, report: dict | None = None,
        settings: str | None = None, variants=None, answers=None, pdf: bool = True) -> dict:
    """Analyse one or more exports and write the report. Returns the facts.

    export: a path, or a list of paths. Several contribution exports are added together
    (parts of one system), or compared if products=True. A "Compare" export is recognised,
    and so is a weighting export in the list.
    groups, stages and mapping: a CSV path or a dictionary. scenarios: a CSV path or
    {scenario: {contributor: change in %}}. quality: a CSV path or {contributor: {"TeR": score, ...}}.
    report: title, author, created, scope (a text, or {"Goal": text, "Functional unit": text, ...}).
    settings: the file saved on the web page. The other arguments have priority over it, and
    facts["provenance"]["settings_changes"] says what of it does not fit the export.
    variants: paths of the same model with another modelling choice (a sensitivity check).
    answers: the author's answers to the questions of the interpretation, {number: text} or a CSV
    path with the columns question,answer.
    """
    paths = [export] if isinstance(export, (str, os.PathLike)) else list(export)
    kinds = {p: inspect_export(p, sheet)["kind"] for p in paths}
    if len(paths) > 1 and weighting is None:
        weighted_files = [p for p in paths if kinds[p] == "weighting"]
        if len(weighted_files) == 1:
            weighting = weighted_files[0]
            paths = [p for p in paths if p != weighting]
    files = []
    provenance = {"lcareport_version": __version__, "files": files}
    saved, changes = None, []
    variants = [variants] if isinstance(variants, (str, os.PathLike)) else list(variants or [])
    if settings:
        with open(settings, encoding="utf-8-sig", errors="replace") as f:
            saved = read_settings(f.read())
        changes = provenance["settings_changes"] = []
        texts = {k: saved[k] for k in ("title", "author", "scope")}
        report = {**texts, **{k: v for k, v in (report or {}).items() if v}}
    details = _report_details(report)

    def used(use, path):
        files.append({"use": use, "name": os.path.basename(path), "sha256": _sha256(path)})

    for p in paths:
        used("Results file", p)
    if settings:
        used("Settings", settings)
    if products or any(kinds[p] == "products" for p in paths):
        if variants:
            raise ValueError("Model variants need a contribution analysis of one product, not a comparison of "
                             "products.")
        if saved and any(saved[part] for part in ("groups", "stages", "quality", "scenarios")):
            changes.append("Only the texts of the settings are used, because this is a comparison of products.")
        return _run_products(paths, kinds, out_dir, sheet, force, details, provenance, pdf,
                             lambda facts: _interpret(facts, change, answers, saved, changes, used))
    if variants and len(paths) > 1:
        raise ValueError("Model variants can be used with one results file only: export the whole model as one "
                         "file, and each variant as one file.")

    exports = [_checked(p, sheet, force) for p in paths]
    full, file_groups = _add(exports, paths, force) if len(exports) > 1 else (exports[0], None)
    exp = full.main()                        # sub-indicators are kept only in shares.csv
    if not (exp.contrib != 0).any().any():
        raise ValueError("All results in the export are zero, so there is nothing to report")
    if saved:
        saved, messages = match(saved, list(exp.contrib.columns), exp.meta.get("Product", ""))
        changes += messages
        groups, scenarios = groups or saved["groups"], scenarios or saved["scenarios"]
    sh, sh_abs = shares(exp), abs_shares(exp)
    top_table = top_contributors(sh, n=top, sh_abs=sh_abs)
    group_map = _two_columns(groups) if groups else file_groups
    if groups and not isinstance(groups, dict):
        used("Groups", groups)
    notes = []

    comparison = method_b = None
    if compare:
        other = read_export(compare, sheet=sheet)
        pairs = _two_columns(mapping) if mapping else default_mapping(full, other)
        contributor = contributor or widest_difference(full, other, pairs)
        comparison = compare_methods(full, other, pairs, contributor)
        method_b = other.meta.get("Method", "")
        used("File of the other method", compare)
        if mapping and not isinstance(mapping, dict):
            used("Category pairs", mapping)
        if mapping:
            given = "" if isinstance(mapping, dict) else f" in {os.path.basename(mapping)}"
            notes.append(f"The impact categories of the two methods are paired as given{given}.")
        else:
            notes.append("The impact categories of the two methods are paired by name, not by a published table: "
                         + listed(a if a == b else f"{a} with {b}" for a, b in pairs.items())
                         + ". Other pairs can be given in a CSV file with the columns category_a, category_b "
                           "(--mapping).")

    if weighting:
        used("Weighted results", weighting)
    pef, reason = pef_hotspots(exp, weighting, sheet)
    if pef is None:
        if stages or quality:
            raise ValueError(f"--stages and --quality need the PEF hotspots, but {reason}. "
                             "Give a weighting export with --weighting.")
        if saved and (saved["stages"] or saved["quality"]):
            changes.append(f"The life cycle stages and data quality scores are not used: {reason}.")
        notes.append(f"PEF hotspots are not included: {reason}.")
    else:
        if saved:
            no_stage = [c for c in exp.contrib.columns if c not in saved["stages"]]
            if saved["stages"] and no_stage and not stages:
                changes.append("The life cycle stages are not used, because every process needs one. "
                               f"Without a stage: {', '.join(no_stage)}.")
            stages = stages or (None if no_stage else saved["stages"])
            quality = quality or saved["quality"]
        relevant = list(pef["categories"][pef["categories"]["most_relevant"]]["category"])
        pef.update(groups=group_map, stages=None, quality=None)
        if stages:
            pef["stages"] = most_relevant_stages(exp, relevant, _two_columns(stages))
        if quality:
            processes = list(dict.fromkeys(pef["processes"]["contributor"]))
            pef["quality"] = study_quality(read_quality(quality, exp), pef["weighted"], processes)
        for use, path in (("Life cycle stages", stages), ("Data quality scores", quality)):
            if path and not isinstance(path, dict):
                used(use, path)

    scen = scen_table = None
    if scenarios:
        if isinstance(scenarios, dict):
            definitions = check_scenarios(scenarios, exp)
        else:
            definitions = read_scenarios(scenarios, exp)
            used("Scenarios", scenarios)
        scen_table = scenario_results(exp, definitions)
        scen = (definitions, scen_table)

    group_table = group_shares(exp, group_map) if group_map else None
    climate = climate_change_split(full)
    facts = build_facts(exp, top_table, change,
                        subindicators=list(full.sub_of), credits=bool((exp.contrib < 0).any().any()),
                        comparison=comparison, contributor=contributor, method_b=method_b,
                        group_table=group_table, pef=pef, scenarios=scen, climate=climate,
                        provenance=provenance, report=details, notes=notes)
    if variants:
        facts["variants"] = []
        for p in variants:
            other = _checked(p, sheet, force).main()
            used("Model variant", p)
            relevant = None
            if pef is not None:
                found, why = pef_hotspots(other, None, sheet)
                relevant = (list(found["categories"][found["categories"]["most_relevant"]]["category"]), None) \
                    if found else (None, why)
            facts["variants"].append(model_variants.compare(facts, exp, other, model_variants.name_of(p),
                                                            relevant))
    _interpret(facts, change, answers, saved, changes, used)
    _write(out_dir, facts, {
        "shares.csv": (shares(full), True),
        "top_contributors.csv": (top_table, False),
        "sensitivity.csv": (one_at_a_time(exp, change=change), False),
        "comparison.csv": (comparison, False),
        "group_shares.csv": (group_table, True),
        "pef_categories.csv": (pef["categories"] if pef else None, False),
        "pef_hotspots.csv": (pef["processes"] if pef else None, False),
        "pef_stages.csv": (pef["stages"] if pef else None, False),
        "data_quality.csv": (pef["quality"][0] if pef and pef["quality"] else None, False),
        "climate_change_split.csv": (climate, False),
        "scenarios.csv": (scen_table, False),
        "variants.csv": (_variant_table(facts), False)}, pdf)
    return facts


def _run_products(paths, kinds, out_dir, sheet, force, details, provenance, pdf, interpret) -> dict:
    if len(paths) == 1 and kinds[paths[0]] == "products":
        full = read_products(paths[0], sheet)
    elif any(kinds[p] == "products" for p in paths):
        raise ValueError("Give one comparison export, or one contribution export per product, "
                         "not both")
    elif len(paths) < 2:
        raise ValueError("A comparison of products needs at least two exports")
    else:
        exports = [_checked(p, sheet, force) for p in paths]
        full = products_from_exports(exports, _names(exports, paths)[0])
    if not (full.results != 0).any().any():
        raise ValueError("All results in the export are zero, so there is nothing to compare")
    facts = product_facts(full, report=details, provenance=provenance)
    interpret(facts)
    table = full.results.copy()
    table.insert(0, "unit", full.unit)
    _write(out_dir, facts, {"products.csv": (table.rename_axis("category"), True)}, pdf)
    return facts
