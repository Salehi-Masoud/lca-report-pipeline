"""One full run: read an export, analyse it and write traceable outputs."""
from __future__ import annotations

import csv
import hashlib
import json
import os

from . import __version__
from .contrib import abs_shares, group_shares, shares, top_contributors
from .facts import build_facts
from .ml import cluster_categories
from .pef import (check_inputs, climate_change_split, most_relevant_categories,
                  most_relevant_processes, most_relevant_stages)
from .quality import read_quality, study_quality
from .reader import read_export
from .report import write_llm_brief, write_markdown
from .scenarios import read_scenarios, scenario_results
from .sensitivity import compare_methods, one_at_a_time


def _sha256(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _two_columns(path: str) -> dict:
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    return {r[0].strip(): r[1].strip() for r in rows[1:] if len(r) >= 2 and r[0].strip()}


def run(export: str, out_dir: str, compare: str | None = None, mapping: str | None = None,
        contributor: str | None = None, groups: str | None = None, change: float = 0.10,
        top: int = 3, weighting: str | None = None, scenarios: str | None = None,
        sheet: str | None = None, stages: str | None = None, quality: str | None = None) -> dict:
    """Analyse one export. Optional: a second method (compare + mapping + contributor),
    contributor groups, a weighting export for the PEF hotspots (with life cycle
    stages and data quality scores), and a scenario file.
    Writes CSV tables, facts.json, report.md and llm_brief.md; returns the facts."""
    full = read_export(export, sheet=sheet)
    exp = full.main()                        # sub-indicators are kept only in shares.csv
    sh, sh_abs = shares(exp), abs_shares(exp)
    top_table = top_contributors(sh, n=top, sh_abs=sh_abs)
    sens = one_at_a_time(exp, change=change)
    clusters = cluster_categories(sh)
    provenance = {"input_sha256": _sha256(export), "lcareport_version": __version__}
    group_map = _two_columns(groups) if groups else None
    if (stages or quality) and not weighting:
        raise ValueError("--stages and --quality need --weighting (the PEF hotspots)")
    climate = climate_change_split(full)

    comparison = method_b = None
    if compare:
        if not (mapping and contributor):
            raise ValueError("A comparison needs --mapping and --contributor")
        other = read_export(compare, sheet=sheet)
        comparison = compare_methods(full, other, _two_columns(mapping), contributor)
        method_b = other.meta.get("Method", "")
        provenance["compare_sha256"] = _sha256(compare)

    pef = None
    if weighting:
        weighted = read_export(weighting, sheet=sheet).main()
        pef_cats = most_relevant_categories(weighted)
        relevant = list(pef_cats[pef_cats["most_relevant"]]["category"])
        pef_procs = most_relevant_processes(exp, relevant)
        pef = {"categories": pef_cats, "processes": pef_procs, "weighted": weighted,
               "warnings": check_inputs(weighted, exp) + weighted.warnings, "groups": group_map,
               "stages": None, "quality": None}
        provenance["weighting_sha256"] = _sha256(weighting)
        if stages:
            pef["stages"] = most_relevant_stages(exp, relevant, _two_columns(stages))
            provenance["stages_sha256"] = _sha256(stages)
        if quality:
            scores = read_quality(quality, exp)
            processes = list(dict.fromkeys(pef_procs["contributor"]))
            pef["quality"] = study_quality(scores, weighted, processes)
            provenance["quality_sha256"] = _sha256(quality)

    scen = scen_table = None
    if scenarios:
        definitions = read_scenarios(scenarios, exp)
        scen_table = scenario_results(exp, definitions)
        scen = (definitions, scen_table)
        provenance["scenarios_sha256"] = _sha256(scenarios)

    group_table = group_shares(exp, group_map) if group_map else None

    facts = build_facts(exp, top_table, clusters, change,
                        subindicators=list(full.sub_of), credits=bool((exp.contrib < 0).any().any()),
                        comparison=comparison, contributor=contributor, method_b=method_b,
                        group_table=group_table, pef=pef, scenarios=scen, climate=climate,
                        provenance=provenance)

    os.makedirs(out_dir, exist_ok=True)
    shares(full).to_csv(os.path.join(out_dir, "shares.csv"))
    top_table.to_csv(os.path.join(out_dir, "top_contributors.csv"), index=False)
    sens.to_csv(os.path.join(out_dir, "sensitivity.csv"), index=False)
    clusters.labels.to_csv(os.path.join(out_dir, "clusters.csv"))
    if comparison is not None:
        comparison.to_csv(os.path.join(out_dir, "comparison.csv"), index=False)
    if group_table is not None:
        group_table.to_csv(os.path.join(out_dir, "group_shares.csv"))
    if pef is not None:
        pef["categories"].to_csv(os.path.join(out_dir, "pef_categories.csv"), index=False)
        pef["processes"].to_csv(os.path.join(out_dir, "pef_hotspots.csv"), index=False)
        if pef["stages"] is not None:
            pef["stages"].to_csv(os.path.join(out_dir, "pef_stages.csv"), index=False)
        if pef["quality"] is not None:
            pef["quality"][0].to_csv(os.path.join(out_dir, "data_quality.csv"), index=False)
    if climate is not None:
        climate.to_csv(os.path.join(out_dir, "climate_change_split.csv"), index=False)
    if scen_table is not None:
        scen_table.to_csv(os.path.join(out_dir, "scenarios.csv"), index=False)
    with open(os.path.join(out_dir, "facts.json"), "w", encoding="utf-8") as f:
        json.dump(facts, f, indent=2, ensure_ascii=False)
    with open(os.path.join(out_dir, "report.md"), "w", encoding="utf-8") as f:
        f.write(write_markdown(facts))
    with open(os.path.join(out_dir, "llm_brief.md"), "w", encoding="utf-8") as f:
        f.write(write_llm_brief(facts))
    return facts
