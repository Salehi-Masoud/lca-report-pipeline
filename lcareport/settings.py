"""Settings saved on the web page, to use them again when the model has changed.

The file (JSON) holds what the user filled in: the texts, groups, life cycle stages, data
quality scores and scenarios, with the names of the processes. It holds no result values.

The processes of a new export can be different, so match() keeps what still fits and says
what changed. Nothing is left out without a message.
"""
from __future__ import annotations

import json
import math

from .names import DIRECT, analysed_processes, short_names

KEY, FORMAT = "lcareport_settings", 1
LISTED = 5                 # names in a message, before "and 3 more"


def _is_text(value) -> bool:
    return isinstance(value, str)


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _table(check):
    return lambda value: isinstance(value, dict) and all(check(v) for v in value.values())


def _texts(value) -> bool:
    return isinstance(value, list) and all(_is_text(v) for v in value)


PARTS = {"title": (str, _is_text), "author": (str, _is_text), "scope": (dict, _table(_is_text)),
         "groups": (dict, _table(_is_text)), "stages": (dict, _table(_is_text)),
         "quality": (dict, _table(_table(_is_number))), "scenarios": (dict, _table(_table(_is_number))),
         "processes": (list, _texts), "analysed": (list, _texts),
         "answers": (dict, _table(_table(_is_text)))}


def read_settings(text: str) -> dict:
    """The content of a settings file, with every part. A part that is not in the file is empty."""
    try:
        found = json.loads(text)
    except ValueError:
        found = None
    if not isinstance(found, dict) or KEY not in found:
        raise ValueError("This is not a settings file of lca-report-pipeline. It is the file that "
                         "'Save settings' makes on the web page.")
    if found[KEY] != FORMAT:
        raise ValueError("This settings file was made with a newer version of lca-report-pipeline.")
    out = {KEY: FORMAT}
    for part, (empty, check) in PARTS.items():
        out[part] = found.get(part, empty())
        if not check(out[part]):
            raise ValueError(f"This settings file is damaged: the part '{part}' cannot be read.")
    return out


def _list(names: list) -> str:
    more = len(names) - LISTED
    return ", ".join(names[:LISTED]) + (f" and {more} more" if more > 0 else "")


def match(settings: dict, names: list, product: str) -> tuple[dict, list]:
    """(the settings that fit the processes `names` of an export, messages about the rest).

    SimaPro names the column of the analysed process after the model. When the model has a new
    name, this column is the same process, so its settings stay."""
    analysed = analysed_processes(names, product)
    before, now = set(settings["processes"]), set(names)
    old = [n for n in settings["analysed"] if n not in now]
    new = [n for n in analysed if n not in before]
    renamed = {old[0]: new[0]} if len(old) == len(new) == 1 else {}

    def kept(table: dict) -> dict:
        return {renamed.get(n, n): v for n, v in table.items() if renamed.get(n, n) in now}

    out = {**settings, "processes": list(names), "analysed": analysed, "scenarios": {}}
    for part in ("groups", "stages", "quality"):
        out[part] = kept(settings[part])
    left_out = []
    for scenario, changes in settings["scenarios"].items():
        if len(kept(changes)) == len(changes):
            out["scenarios"][scenario] = kept(changes)
        else:              # with only some of its changes it would be another scenario
            left_out.append(scenario)

    used = [n for part in ("groups", "stages", "quality") for n in settings[part]]
    used += [n for changes in settings["scenarios"].values() for n in changes]
    missing = [n for n in dict.fromkeys(used) if renamed.get(n, n) not in now]
    labels = {**short_names(list(dict.fromkeys([*settings["processes"], *used])), ""),
              **{n: DIRECT for n in settings["analysed"]}}
    messages = []
    if missing:
        messages.append(f"No longer in the results: {_list([labels[n] for n in missing])}.")
    if settings["groups"] or settings["stages"] or settings["quality"]:
        labels = short_names(list(names), product)
        added = [labels[n] for n in names if n not in before and n not in renamed.values()]
        if added:
            messages.append(f"New in the results: {_list(added)}. The settings have no group, stage or "
                            "score for new processes.")
    if left_out:
        scenarios = _list([f"scenario '{s}'" for s in left_out])
        messages.append(f"Left out, because a process that they change is no longer in the results: {scenarios}.")
    return out, messages
