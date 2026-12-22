"""The report as one HTML file: charts inside, no links to other files."""
from __future__ import annotations

import re
from html import escape

from . import __version__
from . import document as doc
from .charts import minus_signs, signed, svg

STYLE = """
:root{color-scheme:light}
*{box-sizing:border-box}
body{margin:0;background:#fff;color:#191919;font:15px/1.55 system-ui,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
main{max-width:820px;margin:0 auto;padding:32px 28px 64px}
h1{font-size:30px;line-height:1.2;margin:0 0 14px;font-weight:650}
h2{font-size:21px;line-height:1.3;margin:40px 0 10px;font-weight:650}
h3{font-size:16px;margin:26px 0 8px;font-weight:650}
p{margin:0 0 12px;max-width:72ch}
ul{margin:0 0 14px;padding-left:20px;max-width:74ch}li{margin-bottom:6px}
a{color:#1c63b7}
.keys{display:grid;grid-template-columns:max-content 1fr;gap:3px 18px;margin:0 0 18px}
.keys dt{color:#5f5f5f;max-width:210px}.keys dd{margin:0;overflow-wrap:anywhere}
.contents{border-top:1px solid #dcdcdc;border-bottom:1px solid #dcdcdc;padding:9px 0;font-size:14px;margin:0;max-width:none}
.contents a{text-decoration:none;margin-right:16px;display:inline-block}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:0 0 18px}
.tile{background:#f3f6fa;border-radius:8px;padding:12px 16px}
.tile span{display:block;color:#4f4f4f;font-size:13px}
.tile b{display:block;font-size:24px;line-height:1.25;font-weight:650;overflow-wrap:anywhere}
.note{color:#5f5f5f;font-size:13.5px}
.question{font-weight:600;margin-bottom:4px}
.warning{background:#fff4e0;border:1px solid #efcf95;border-radius:8px;padding:10px 14px;max-width:none}
figure{margin:18px 0 24px}figure svg{width:100%;height:auto;display:block}
figcaption,caption{font-size:13.5px;color:#4f4f4f;text-align:left}
figcaption{margin-top:8px}caption{margin-bottom:6px;padding-bottom:6px}
.scroll{overflow-x:auto;margin:14px 0 22px}
table{border-collapse:collapse;width:100%;font-size:13.5px;line-height:1.4}
th{text-align:left;font-weight:600;border-bottom:1.5px solid #8a8a8a;padding:5px 10px 5px 0;vertical-align:bottom}
td{border-bottom:1px solid #e3e3e3;padding:5px 10px 5px 0;vertical-align:top;overflow-wrap:anywhere}
.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap;padding-left:8px}
th.n{white-space:normal}td:last-child:not(.n){min-width:150px}
td.s{padding-right:8px}
tbody.g td{border-bottom:0;padding-bottom:2px}tbody.g tr:last-child td,tbody.g td[rowspan]{border-bottom:1px solid #d5d5d5;padding-bottom:5px}
footer{margin-top:36px;border-top:1px solid #dcdcdc;padding-top:10px;color:#5f5f5f;font-size:13px}
@media (max-width:560px){main{padding:20px 16px 48px}figure{overflow-x:auto}figure svg{min-width:560px}}
@page{size:A4;margin:18mm 16mm;@bottom-center{content:"Page " counter(page) " of " counter(pages);font:8.5pt sans-serif;color:#5f5f5f}}
@media print{
 body{font-size:10.5pt;-webkit-print-color-adjust:exact;print-color-adjust:exact}
 main{max-width:none;padding:0}.contents{display:none}
 h1{font-size:21pt}h2{font-size:14.5pt;margin-top:20pt}h3{font-size:11.5pt}
 h2,h3,caption,.lead,.question,.reason{break-after:avoid}figure,.tiles,.warning,tr,li,tbody.g{break-inside:avoid}
 .scroll{overflow:visible}table{font-size:8.8pt}thead{display:table-header-group}
 figcaption,caption,.note{font-size:9pt}p,ul{max-width:none}.tile b{font-size:15pt}
}
"""


def _number(text: str) -> float | None:
    found = re.match(r"^[+\-−]?\d+(?:\.\d+)?", str(text))
    return float(found[0].replace("−", "-")) if found else None


def shade_colour(text: str, largest: float) -> str | None:
    """A light blue for a decrease and a light red for an increase, stronger when larger."""
    value = _number(text)
    if not value or not largest:
        return None
    strength = 0.12 + 0.43 * min(abs(value) / largest, 1)
    pole = (0x25, 0x7D, 0xE0) if value < 0 else (0xEC, 0x46, 0x47)
    return "#" + "".join(f"{round(255 + (c - 255) * strength):02x}" for c in pole)


def largest_shade(t: doc.Table) -> float:
    return max((abs(_number(r[i]) or 0) for r in t.rows for i in t.shade), default=0)


def _table(t: doc.Table, number: int) -> str:
    largest = largest_shade(t)

    def cell(i, text, tag, span=1):
        css, style = "n" if i in t.right else "", f' rowspan="{span}"' if span > 1 else ""
        if tag == "td" and i in t.shade:
            css, colour = css + " s", shade_colour(text, largest)
            style += f' style="background:{colour}"' if colour else ""
        shown = signed(text) if i in t.right else text
        return f"<{tag}" + (f' class="{css.strip()}"' if css else "") + style \
            + (' scope="col"' if tag == "th" else "") + f">{escape(str(shown))}</{tag}>"

    caption = f"<caption><b>Table {number}.</b> {escape(t.caption)}</caption>" if t.caption else ""
    head = "".join(cell(i, h, "th") for i, h in enumerate(t.head))
    body = []
    for part in doc.groups(t):
        rows = "".join("<tr>" + "".join(cell(i, c, "td", len(part) if t.merge and not i else 1)
                                        for i, c in enumerate(r) if i or not k or not t.merge) + "</tr>"
                       for k, r in enumerate(part))
        body.append(("<tbody class=\"g\">" if t.merge else "<tbody>") + rows + "</tbody>")
    return (f'<div class="scroll"><table>{caption}<thead><tr>{head}</tr></thead>'
            f"{''.join(body)}</table></div>")


def write_html(facts: dict) -> str:
    blocks, out, contents = doc.build(facts), [], []
    figures = tables = sections = 0
    title = "LCA results report"
    for b, following in zip(blocks, blocks[1:] + [None]):
        if isinstance(b, doc.Heading):
            if b.level == 1:
                title = b.text
                out.append(f"<h1>{escape(b.text)}</h1>")
            elif b.level == 2:
                sections += 1
                contents.append(f'<a href="#s{sections}">{escape(b.text)}</a>')
                out.append(f'<h2 id="s{sections}">{escape(b.text)}</h2>')
            else:
                out.append(f"<h{b.level}>{escape(b.text)}</h{b.level}>")
        elif isinstance(b, doc.Paragraph):
            # on paper, the text before a chart stays on the page of the chart
            name = {"reason": "note reason"}.get(b.style, b.style) or (
                "lead" if isinstance(following, doc.Chart) else "")
            css = f' class="{name}"' if name else ""
            start = "<b>Check:</b> " if b.style == "warning" else ""
            out.append(f"<p{css}>{start}{escape(b.text)}</p>")
        elif isinstance(b, doc.Bullets):
            out.append("<ul>" + "".join(f"<li>{escape(minus_signs(i))}</li>" for i in b.items) + "</ul>")
        elif isinstance(b, doc.Tiles):
            out.append('<div class="tiles">' + "".join(
                f'<div class="tile"><span>{escape(label)}</span><b>{escape(minus_signs(str(value)))}</b>'
                f"<span>{escape(str(note))}</span></div>" for label, value, note in b.items) + "</div>")
        elif isinstance(b, doc.KeyValues):
            out.append('<dl class="keys">' + "".join(
                f"<dt>{escape(k)}</dt><dd>{escape(str(v))}</dd>" for k, v in b.rows)
                + "</dl>" + ("" if sections else "<!--contents-->"))
        elif isinstance(b, doc.Table):
            tables += bool(b.caption)
            out.append(_table(b, tables))
        elif isinstance(b, doc.Chart):
            figures += 1
            out.append(f"<figure>{svg(b)}<figcaption><b>Figure {figures}.</b> {escape(b.caption)}"
                       "</figcaption></figure>")
    links = '<nav class="contents" aria-label="Contents">' + "".join(contents) + "</nav>"
    body = "\n".join(out).replace("<!--contents-->", links, 1)
    return (f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<title>{escape(title)}</title><style>{STYLE}</style></head><body><main>\n{body}\n"
            f"<footer>Written with lcareport {__version__} from the results exported from the LCA "
            "software.</footer></main></body></html>\n")
