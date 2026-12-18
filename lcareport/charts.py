"""Bar charts as SVG, in plain Python, so the report needs no plotting library and
stays sharp when it is printed. One chart is one document.Chart block.

Every bar has its value next to it. In stacked bars a segment has its value inside when
it is 5 or more; the exact value of every segment is in its tooltip and in the CSV tables.
"""
from __future__ import annotations

import math
import re
from html import escape

from .facts import number_text

WIDTH, LABELS, PLOT, SIDE = 720, 205, 213, 575       # x positions: label end, plot start, side text
INK, SECOND, GRID, AXIS = "#191919", "#5f5f5f", "#e7e7e7", "#b5b5b5"
SMALLEST_LABEL = 5                                    # % in a stacked bar
NARROW, WIDE = set("iljtfrI.,:;|!'()[]{}/ -"), set("mwMW%@")


def text_width(text: str, size: float = 12) -> float:
    """Approximate width in px of a text in a sans-serif font."""
    return size * sum(0.31 if c in NARROW else 0.87 if c in WIDE else 0.67 if c.isupper() else 0.55
                      for c in text)


def wrap(text: str, width: float, size: float = 12, lines: int = 2) -> list:
    """Break a label into at most `lines` lines; a longer one ends with "…"."""
    out, words = [""], text.split()
    for i, word in enumerate(words):
        trial = (out[-1] + " " + word).strip()
        if text_width(trial, size) <= width or not out[-1]:
            out[-1] = trial
        elif len(out) < lines:
            out.append(word)
        else:
            out[-1] = trial
            break
    if text_width(out[-1], size) > width:
        while len(out[-1]) > 1 and text_width(out[-1] + "…", size) > width:
            out[-1] = out[-1][:-1]
        out[-1] = out[-1].rstrip(" ,;") + "…"
    return out


def _luminance(colour: str) -> float:
    parts = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    parts = [p / 12.92 if p <= 0.04045 else ((p + 0.055) / 1.055) ** 2.4 for p in parts]
    return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]


def ink_on(colour: str) -> str:
    """White on the dark colours, black on the light ones."""
    return "#ffffff" if 1.05 / (_luminance(colour) + 0.05) >= 3.9 else "#0b0b0b"


def signed(text) -> str:
    """A real minus sign in front of a negative number."""
    text = str(text)
    return "−" + text[1:] if text.startswith("-") else text


def minus_signs(text: str) -> str:
    """The same for the negative numbers of a sentence ("16-32 t" stays as it is)."""
    return re.sub(r"(?<![\w.)\-])-(?=\d)", "−", text)


def value_text(value: float, unit: str) -> str:
    return signed(f"{value:.1f}%" if unit == "%" else number_text(value))


def value_texts(values: list, unit: str) -> list:
    """The values of one chart, with the same number of decimals when they are of normal size."""
    top = max(map(abs, values), default=0)
    if unit == "%" or not 0.01 <= top < 1e5:
        return [value_text(v, unit) for v in values]
    decimals = next(d for limit, d in ((1000, 0), (100, 1), (1, 2), (0.1, 3), (0, 4)) if top >= limit)
    return [signed(f"{v:.{decimals}f}") if not v or abs(v) >= 0.5 * 10 ** -decimals
            else value_text(v, unit) for v in values]


def _text(x, y, text, size=12, anchor="start", fill=INK, weight="") -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}"'
            + (f' font-weight="{weight}"' if weight else "") + f">{escape(str(text))}</text>")


def _bar(x0, x1, y, height, colour, tip, rounded=True) -> str:
    """A bar from x0 (the base) to x1 (the data end), with 4 px corners at the data end."""
    r = min(4, abs(x1 - x0), height / 2) if rounded else 0
    s = 1 if x1 >= x0 else -1
    path = (f"M{x0:.1f} {y:.1f}H{x1 - s * r:.1f}Q{x1:.1f} {y:.1f} {x1:.1f} {y + r:.1f}"
            f"V{y + height - r:.1f}Q{x1:.1f} {y + height:.1f} {x1 - s * r:.1f} {y + height:.1f}"
            f"H{x0:.1f}Z")
    return f'<path d="{path}" fill="{colour}"><title>{escape(tip)}</title></path>'


def _legend(series, top: float) -> tuple[list, float]:
    """(elements, height)."""
    out, x, y = [], 0.0, top
    for s in series:
        name = s.name if len(s.name) <= 52 else s.name[:51].rstrip() + "…"
        width = 16 + text_width(name, 11.5) + 18
        if x and x + width > WIDTH:
            x, y = 0.0, y + 18
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="10" height="10" rx="2" fill="{s.colour}"/>')
        out.append(_text(x + 16, y + 9, name, 11.5))
        x += width
    return out, y - top + 26


def _row_label(text: str, middle: float) -> list:
    lines = wrap(text, LABELS - 2)
    y = middle + 4 - 7 * (len(lines) - 1)
    return [_text(LABELS, y + 14 * i, line, 12, "end") for i, line in enumerate(lines)]


def svg(chart) -> str:
    draw = {"stacked": _stacked, "bars": _bars, "grouped": _grouped}[chart.kind]
    body, top = [], 0.0
    if len(chart.series) > 1:
        body, top = _legend(chart.series, 2)
    if chart.side_title:
        body.append(_text(SIDE, top + 8, chart.side_title, 11, fill=SECOND))
        top += 18
    stacked = chart.kind == "stacked"
    end = SIDE - (10 if stacked else 26) if chart.side else WIDTH - (18 if stacked else 4)
    parts, height = draw(chart, top, end)
    return (f'<svg viewBox="0 0 {WIDTH} {height:.0f}" role="img" aria-label="{escape(chart.title)}" '
            f'font-family="inherit">' + "".join(body + parts) + "</svg>")


def _side(chart, i: int, middle: float) -> list:
    if not chart.side or not chart.side[i]:
        return []
    return [_text(SIDE, middle + 4, signed(chart.side[i]), 12)]


def _ticks(low: float, high: float) -> list:
    raw = (high - low) / 6 or 1
    size = 10 ** math.floor(math.log10(raw))
    step = next(m * size for m in (1, 2, 2.5, 5, 10) if m * size >= raw * 0.999)
    first = math.ceil(low / step - 1e-9)
    return [round(step * k, 10) for k in range(first, math.floor(high / step + 1e-9) + 1)]


def _stacked(chart, top, end):
    n = len(chart.rows)
    plus = [sum(max(s.values[i], 0) for s in chart.series) for i in range(n)]
    minus = [sum(min(s.values[i], 0) for s in chart.series) for i in range(n)]
    # shares are rounded to one decimal, so a full bar can be 99.9 or 100.1
    low = min(0, *minus) if min(minus, default=0) < -0.2 else 0
    high = max(plus, default=0) if max(plus, default=0) > 100.5 or low else 100
    scale = (end - PLOT) / ((high - low) or 1)

    def x(v):
        return PLOT + (min(max(v, low), high) - low) * scale

    out = []
    pitch, height = (32, 22) if n <= 10 else (28, 19)
    bottom = top + n * pitch
    for t in _ticks(low, high):
        out.append(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{top:.1f}" y2="{bottom:.1f}" '
                   f'stroke="{AXIS if t == 0 else GRID}"/>')
        out.append(_text(x(t), bottom + 14, signed(f"{t:g}%"), 11, "middle", SECOND))
    for i, row in enumerate(chart.rows):
        y = top + i * pitch + (pitch - height) / 2
        out += _row_label(row, y + height / 2)
        for positive in (True, False):
            at = 0.0
            part = [s for s in chart.series if (s.values[i] > 0 if positive else s.values[i] < 0)]
            for k, s in enumerate(part):
                v = s.values[i]
                a, b, last = x(at), x(at + v), k == len(part) - 1
                at += v
                gap = 0 if last else (2 if abs(b - a) > 4 else 0.5) * (1 if positive else -1)
                if abs(b - a) < 0.2:
                    continue
                out.append(_bar(a, b - gap, y, height, s.colour,
                                f"{row}: {s.name}, {value_text(v, chart.unit)}", rounded=last))
                label = signed(int(math.copysign(math.floor(abs(v) + 0.5), v)))
                if abs(v) >= SMALLEST_LABEL and abs(b - a) >= text_width(label, 11) + 1:
                    out.append(_text((a + b - gap) / 2, y + height / 2 + 4, label, 11, "middle",
                                     ink_on(s.colour)))
        out += _side(chart, i, y + height / 2)
    return out, bottom + 22


def _scale(values, labels, end, size=12):
    """x(value) for bars with their value written after the data end."""
    low, high = min(0, *values), max(0, *values)
    left = max([text_width(t, size) + 8 for v, t in zip(values, labels) if v < 0], default=0)
    right = max([text_width(t, size) + 8 for v, t in zip(values, labels) if v >= 0], default=0)
    room = max(end - PLOT - left - right, 60)
    scale = room / ((high - low) or 1)
    return lambda v: PLOT + left + (v - low) * scale


def _one(out, x, value, text, y, height, colour, tip, size=12):
    """A bar with its value at the data end."""
    base, tip_x = x(0), x(value)
    if value:
        out.append(_bar(base, tip_x if abs(tip_x - base) >= 1 else base + (1 if value > 0 else -1),
                        y, height, colour, tip))
    if value < 0:
        out.append(_text(tip_x - 5, y + height / 2 + 4, text, size, "end"))
    else:
        out.append(_text(tip_x + 5, y + height / 2 + 4, text, size))


def _bars(chart, top, end):
    values = chart.series[0].values
    labels = value_texts(values, chart.unit)
    x = _scale(values, labels, end)
    out, y = [], top
    pitch, height = (30, 20) if len(values) <= 10 else (26, 17)
    axis_parts, start = [], top
    for i, (row, v) in enumerate(zip(chart.rows, values)):
        middle = y + pitch / 2
        out += _row_label(row, middle)
        colour = chart.colours[i] if chart.colours else chart.series[0].colour
        _one(out, x, v, labels[i], middle - height / 2, height, colour,
             f"{row}: {labels[i]}" + ("" if chart.unit == "%" else f" {chart.unit}"))
        out += _side(chart, i, middle)
        y += pitch
        if chart.rule_after and chart.rule_after[0] == i and i < len(values) - 1:
            axis_parts.append((start, y))
            text = chart.rule_after[1]
            out.append(f'<line x1="0" x2="{WIDTH - text_width(text, 11) - 10:.1f}" y1="{y + 10:.1f}" '
                       f'y2="{y + 10:.1f}" stroke="{SECOND}" stroke-dasharray="4 3"/>')
            out.append(_text(WIDTH, y + 14, text, 11, "end", SECOND))
            y += 20
            start = y
    axis_parts.append((start, y))
    axis = [f'<line x1="{x(0):.1f}" x2="{x(0):.1f}" y1="{a:.1f}" y2="{b:.1f}" stroke="{AXIS}"/>'
            for a, b in axis_parts]
    return axis + out, y + 4


def _grouped(chart, top, end):
    n = len(chart.series)
    flat = [v for s in chart.series for v in s.values]
    x = _scale(flat, [value_text(v, chart.unit) for v in flat], end, 11)
    height = 13 if n <= 2 else 11
    pitch = max(n * (height + 2) + 10, 34)
    out = []
    for i, row in enumerate(chart.rows):
        y = top + i * pitch
        out += _row_label(row, y + pitch / 2)
        first = y + (pitch - n * (height + 2) + 2) / 2
        for k, s in enumerate(chart.series):
            label = value_text(s.values[i], chart.unit)
            _one(out, x, s.values[i], label, first + k * (height + 2), height, s.colour,
                 f"{row}: {s.name}, {label}", 11)
        out += _side(chart, i, y + pitch / 2)
    bottom = top + len(chart.rows) * pitch
    axis = f'<line x1="{x(0):.1f}" x2="{x(0):.1f}" y1="{top:.1f}" y2="{bottom:.1f}" stroke="{AXIS}"/>'
    return [axis] + out, bottom + 4
