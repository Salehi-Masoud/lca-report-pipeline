"""The report as a Word file (.docx), written with the standard library and openpyxl.

The charts are Word charts, not pictures: in Word, "Edit Data" opens their numbers and
the colours and labels can be changed. Each chart carries its own small workbook.
"""
from __future__ import annotations

import io
import re
import zipfile
from html import escape

import openpyxl

from . import __version__
from . import document as doc
from .charts import ink_on, minus_signs, signed, text_width
from .render_html import largest_shade, shade_colour

PAGE = 9638                              # text width in twips: A4 with 20 mm margins
EMU = 360000                             # per cm
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
C = "http://schemas.openxmlformats.org/drawingml/2006/chart"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
PACKAGE = "http://schemas.openxmlformats.org/package/2006"
XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")


def _e(text) -> str:
    return escape(CONTROL.sub("", str(text)))


# ------------------------------------------------------------------ text and tables

def _run(text, props="") -> str:
    return (f"<w:r>{f'<w:rPr>{props}</w:rPr>' if props else ''}"
            f'<w:t xml:space="preserve">{_e(text)}</w:t></w:r>')


def _p(content: str, style="", props="") -> str:
    inner = (f'<w:pStyle w:val="{style}"/>' if style else "") + props
    return f"<w:p>{f'<w:pPr>{inner}</w:pPr>' if inner else ''}{content}</w:p>"


def _field(code: str) -> str:
    return (f'<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> '
            f'{code} </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r>'
            f'<w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>')


def widths(t: doc.Table) -> list:
    """Column widths in twips: a column with numbers gets what it needs, the others share the rest.
    Also right for the PDF, where the text is smaller but the font is wider."""
    size, space = 8.5, 170
    n = len(t.head)
    need, least = [], []
    for i in range(n):
        cells = [str(r[i]) for r in t.rows]
        longest = max([text_width(c, size) for c in cells] + [0])
        title = text_width(str(t.head[i]), size + 0.5)
        word = max([text_width(w, size + 0.5) for c in cells + [str(t.head[i])] for w in c.split()] + [10])
        need.append(20 * max(longest, word, title if title < 60 else title / 2 + 8) + space)
        least.append(min(20 * word + space, PAGE * 0.5))
    if sum(need) <= PAGE:
        return [round(w * PAGE / sum(need)) for w in need]
    fixed = [need[i] if i in t.right else least[i] for i in range(n)]
    if sum(fixed) >= PAGE:
        return [round(w * PAGE / sum(fixed)) for w in fixed]
    short = sum(need) - PAGE < 0.25 * PAGE                  # nearly enough room: all lose the same part
    extra = [max(need[i] - fixed[i], 0) ** (1 if short else 0.5) for i in range(n)]
    room = (PAGE - sum(fixed)) / (sum(extra) or 1)
    return [round(f + room * e) for f, e in zip(fixed, extra)]


def _cell(content: str, width: int, *, fill="", border="", merge="") -> str:
    return (f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/>'
            + (f'<w:vMerge w:val="{merge}"/>' if merge else "")
            + (f"<w:tcBorders>{border}</w:tcBorders>" if border else "")
            + (f'<w:shd w:val="clear" w:color="auto" w:fill="{fill.lstrip("#").upper()}"/>' if fill else "")
            + f"</w:tcPr>{content}</w:tc>")


def _grid(widths: list, rows: list, margins=(40, 100)) -> str:
    up, side = margins
    return (f'<w:tbl><w:tblPr><w:tblW w:w="{sum(widths)}" w:type="dxa"/><w:tblLayout w:type="fixed"/>'
            f'<w:tblCellMar><w:top w:w="{up}" w:type="dxa"/><w:left w:w="{side // 2}" w:type="dxa"/>'
            f'<w:bottom w:w="{up}" w:type="dxa"/><w:right w:w="{side}" w:type="dxa"/></w:tblCellMar>'
            "</w:tblPr><w:tblGrid>" + "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
            + "</w:tblGrid>" + "".join(rows) + "</w:tbl>")


def _table(t: doc.Table) -> str:
    columns, largest = widths(t), largest_shade(t)
    right = '<w:jc w:val="right"/>'
    head = "".join(_cell(_p(_run(h, "<w:b/>"), "TableText", "<w:keepNext/>" + (right if i in t.right else "")),
                         columns[i],
                         border='<w:bottom w:val="single" w:sz="10" w:space="0" w:color="8A8A8A"/>')
                   for i, h in enumerate(t.head))
    rows = [f'<w:tr><w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>{head}</w:tr>']
    line = '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="DDDDDD"/>'
    for part in doc.groups(t):
        for k, r in enumerate(part):
            inside = t.merge and k < len(part) - 1
            # a group stays on one page, and so does a small table
            stay = inside or (len(t.rows) <= 10 and r is not t.rows[-1])
            cells = "".join(
                _cell(_p(_run("" if t.merge and k and not i else signed(c) if i in t.right else c), "TableText",
                         ("<w:keepNext/>" if stay else "") + (right if i in t.right else "")), columns[i],
                      border="" if inside else line,
                      merge=("continue" if k else "restart") if t.merge and not i and len(part) > 1 else "",
                      fill=(shade_colour(c, largest) or "") if i in t.shade else "")
                for i, c in enumerate(r))
            rows.append(f"<w:tr><w:trPr><w:cantSplit/></w:trPr>{cells}</w:tr>")
    return _grid(columns, rows) + _p("", "Spacer")


def _tiles(items: list) -> str:
    width = PAGE // len(items)
    edge = "".join(f'<w:{s} w:val="single" w:sz="36" w:space="0" w:color="FFFFFF"/>' for s in ("left", "right"))
    cells = "".join(_cell(_p(_run(label), "TileNote") + _p(_run(minus_signs(str(value))), "TileValue")
                          + _p(_run(note), "TileNote"), width, fill="#f3f6fa", border=edge)
                    for label, value, note in items)
    return _grid([width] * len(items), [f"<w:tr><w:trPr><w:cantSplit/></w:trPr>{cells}</w:tr>"],
                 (100, 240)) + _p("", "Spacer")


def _keys(rows: list) -> str:
    widths = [2300, PAGE - 2300]
    return _grid(widths, ["<w:tr>" + _cell(_p(_run(k, '<w:color w:val="5F5F5F"/>'), "TableText"), widths[0])
                          + _cell(_p(_run(v), "TableText"), widths[1]) + "</w:tr>" for k, v in rows],
                 (20, 100)) + _p("", "Spacer")


# ------------------------------------------------------------------ charts

def _column(i: int) -> str:
    return openpyxl.utils.get_column_letter(i + 1)


def _labels_of(chart) -> list:
    """Word charts have no text at the right of a bar, so it goes in brackets after the name."""
    return [f"{row} ({signed(chart.side[i])})" if chart.side and chart.side[i] else row
            for i, row in enumerate(chart.rows)]


def _workbook(chart, labels) -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Data"
    ws.append(["", *(_safe(s.name) for s in chart.series)])
    for i, label in enumerate(labels):
        ws.append([_safe(label), *(s.values[i] for s in chart.series)])
    ws.column_dimensions["A"].width = 45
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


def _safe(text: str) -> str:
    """A name that starts with "=" must not become a formula."""
    text = CONTROL.sub("", text)
    return "'" + text if text[:1] in "=+-@" and text else text


def _number_format(chart) -> str:
    if chart.kind == "stacked":
        return "[&gt;=5]0;[&lt;=-5]\\-0;"
    if chart.unit == "%":
        return "0.0&quot;%&quot;"
    top = max((abs(v) for s in chart.series for v in s.values), default=0)
    for limit, code in ((1e6, "0.00E+00"), (1000, "0"), (100, "0.0"), (1, "0.00"), (0.1, "0.000"),
                        (0.001, "0.00000")):
        if top >= limit:
            return code
    return "0.00E+00" if top else "0"


def _font(size: int, colour="191919") -> str:
    return (f'<c:txPr><a:bodyPr/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="{size}"><a:solidFill>'
            f'<a:srgbClr val="{colour}"/></a:solidFill></a:defRPr></a:pPr><a:endParaRPr lang="en-GB"/>'
            "</a:p></c:txPr>")


def _fill(colour: str) -> str:
    return (f'<c:spPr><a:solidFill><a:srgbClr val="{colour.lstrip("#").upper()}"/></a:solidFill>'
            '<a:ln w="9525"><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill></a:ln></c:spPr>')


def _chart_xml(chart) -> str:
    labels, n = _labels_of(chart), len(chart.rows)
    stacked = chart.kind == "stacked"
    code = _number_format(chart)
    series = []
    for k, s in enumerate(chart.series):
        col = _column(k + 1)
        points = ""
        if chart.colours:
            points = "".join(f'<c:dPt><c:idx val="{i}"/><c:invertIfNegative val="0"/><c:bubble3D val="0"/>'
                             f"{_fill(colour)}</c:dPt>" for i, colour in enumerate(chart.colours))
        ink = ink_on(s.colour).lstrip("#") if stacked else "191919"
        series.append(
            f'<c:ser><c:idx val="{k}"/><c:order val="{k}"/><c:tx><c:strRef><c:f>Data!${col}$1</c:f>'
            f'<c:strCache><c:ptCount val="1"/><c:pt idx="0"><c:v>{_e(_safe(s.name))}</c:v></c:pt></c:strCache>'
            f'</c:strRef></c:tx>{_fill(s.colour)}<c:invertIfNegative val="0"/>{points}'
            f'<c:dLbls><c:numFmt formatCode="{code}" sourceLinked="0"/><c:spPr><a:noFill/><a:ln><a:noFill/>'
            f"</a:ln></c:spPr>{_font(800, ink)}"
            f'<c:dLblPos val="{"ctr" if stacked else "outEnd"}"/><c:showLegendKey val="0"/>'
            '<c:showVal val="1"/><c:showCatName val="0"/><c:showSerName val="0"/><c:showPercent val="0"/>'
            '<c:showBubbleSize val="0"/></c:dLbls>'
            f'<c:cat><c:strRef><c:f>Data!$A$2:$A${n + 1}</c:f><c:strCache><c:ptCount val="{n}"/>'
            + "".join(f'<c:pt idx="{i}"><c:v>{_e(_safe(x))}</c:v></c:pt>' for i, x in enumerate(labels))
            + f"</c:strCache></c:strRef></c:cat><c:val><c:numRef><c:f>Data!${col}$2:${col}${n + 1}</c:f>"
            f'<c:numCache><c:formatCode>General</c:formatCode><c:ptCount val="{n}"/>'
            + "".join(f'<c:pt idx="{i}"><c:v>{v!r}</c:v></c:pt>' for i, v in enumerate(map(float, s.values)))
            + "</c:numCache></c:numRef></c:val></c:ser>")
    limits = ""
    if stacked:
        lowest = min(sum(min(s.values[i], 0) for s in chart.series) for i in range(n))
        highest = max(sum(max(s.values[i], 0) for s in chart.series) for i in range(n))
        if highest <= 100.5:
            limits = '<c:max val="100"/>' + ('<c:min val="0"/>' if lowest > -0.2 else "")
    grid = ('<c:majorGridlines><c:spPr><a:ln w="6350"><a:solidFill><a:srgbClr val="E7E7E7"/></a:solidFill>'
            "</a:ln></c:spPr></c:majorGridlines>") if stacked else ""
    legend = (f'<c:legend><c:legendPos val="t"/><c:overlay val="0"/>{_font(800)}</c:legend>'
              if len(chart.series) > 1 else "")
    gap = 45 if stacked else 50
    return (
        f'{XML}<c:chartSpace xmlns:c="{C}" xmlns:a="{A}" xmlns:r="{R}"><c:roundedCorners val="0"/><c:chart>'
        '<c:autoTitleDeleted val="1"/><c:plotArea><c:layout/><c:barChart><c:barDir val="bar"/>'
        f'<c:grouping val="{"stacked" if stacked else "clustered"}"/><c:varyColors val="0"/>'
        + "".join(series) + f'<c:gapWidth val="{gap}"/>'
        + ('<c:overlap val="100"/>' if stacked else "")
        + '<c:axId val="111111111"/><c:axId val="222222222"/></c:barChart>'
        '<c:catAx><c:axId val="111111111"/><c:scaling><c:orientation val="maxMin"/></c:scaling>'
        '<c:delete val="0"/><c:axPos val="l"/><c:numFmt formatCode="General" sourceLinked="0"/>'
        '<c:majorTickMark val="none"/><c:minorTickMark val="none"/><c:tickLblPos val="low"/>'
        '<c:spPr><a:ln w="9525"><a:solidFill><a:srgbClr val="B5B5B5"/></a:solidFill></a:ln></c:spPr>'
        f'{_font(800)}<c:crossAx val="222222222"/><c:crosses val="autoZero"/><c:auto val="1"/>'
        '<c:lblAlgn val="ctr"/><c:lblOffset val="100"/><c:tickLblSkip val="1"/><c:noMultiLvlLbl val="0"/></c:catAx>'
        f'<c:valAx><c:axId val="222222222"/><c:scaling><c:orientation val="minMax"/>{limits}</c:scaling>'
        f'<c:delete val="{0 if stacked else 1}"/><c:axPos val="b"/>{grid}'
        '<c:numFmt formatCode="0&quot;%&quot;" sourceLinked="0"/><c:majorTickMark val="none"/>'
        '<c:minorTickMark val="none"/><c:tickLblPos val="nextTo"/><c:spPr><a:ln><a:noFill/></a:ln></c:spPr>'
        f'{_font(800, "5F5F5F")}<c:crossAx val="111111111"/><c:crosses val="max"/>'
        '<c:crossBetween val="between"/></c:valAx><c:spPr><a:noFill/></c:spPr></c:plotArea>'
        f'{legend}<c:plotVisOnly val="1"/><c:dispBlanksAs val="gap"/></c:chart>'
        "<c:spPr><a:solidFill><a:srgbClr val=\"FFFFFF\"/></a:solidFill><a:ln><a:noFill/></a:ln></c:spPr>"
        '<c:txPr><a:bodyPr/><a:lstStyle/><a:p><a:pPr><a:defRPr/></a:pPr><a:endParaRPr lang="en-GB"/></a:p>'
        '</c:txPr><c:externalData r:id="rId1"><c:autoUpdate val="0"/></c:externalData></c:chartSpace>')


def _height(chart) -> float:
    """In cm."""
    if chart.kind == "grouped":
        row = 0.36 * len(chart.series) + 0.25
    else:
        row = 0.72 if len(chart.rows) <= 10 else 0.6
    legend = 0.5 * (1 + len(chart.series) // 4) if len(chart.series) > 1 else 0
    return min(max(1.0 + legend + row * len(chart.rows), 3.2), 22.5)


def _drawing(chart, number: int, rel: str) -> str:
    cx, cy = round(17.0 * EMU), round(_height(chart) * EMU)
    return _p(
        f'<w:r><w:drawing><wp:inline xmlns:wp="{WP}" distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{number}" name="Chart {number}" '
        f'descr="{_e(chart.title + ". " + chart.caption)}"/><wp:cNvGraphicFramePr/>'
        f'<a:graphic xmlns:a="{A}"><a:graphicData uri="{C}"><c:chart xmlns:c="{C}" xmlns:r="{R}" '
        f'r:id="{rel}"/></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>',
        props="<w:keepNext/>")


# ------------------------------------------------------------------ fixed parts

def _style(name, label, base="Normal", p="", r="", following="Normal", extra="") -> str:
    return (f'<w:style w:type="paragraph" w:styleId="{name}"><w:name w:val="{label}"/>'
            + (f'<w:basedOn w:val="{base}"/>' if base else "")
            + f'<w:next w:val="{following}"/>{extra}<w:pPr>{p}</w:pPr><w:rPr>{r}</w:rPr></w:style>')


def _styles() -> str:
    def space(before, after, line=259):
        return f'<w:spacing w:before="{before}" w:after="{after}" w:line="{line}" w:lineRule="auto"/>'

    def heading(level):
        return f'<w:keepNext/><w:keepLines/>{{}}<w:outlineLvl w:val="{level}"/>'

    quick = "<w:qFormat/>"
    return (
        f'{XML}<w:styles xmlns:w="{W}"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" '
        'w:hAnsi="Calibri" w:eastAsia="Calibri" w:cs="Calibri"/><w:sz w:val="21"/><w:szCs w:val="21"/>'
        '<w:lang w:val="en-GB"/></w:rPr></w:rPrDefault><w:pPrDefault/></w:docDefaults>'
        '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/>'
        f"<w:pPr>{space(0, 120)}</w:pPr></w:style>"
        + _style("Title", "Title", p='<w:pBdr><w:top w:val="single" w:sz="18" w:space="10" w:color="257DE0"/>'
                 "</w:pBdr>" + space(0, 160, 240), r='<w:b/><w:sz w:val="40"/>', extra=quick)
        + _style("Heading1", "heading 1", p=heading(0).format(space(340, 100, 240)),
                 r='<w:b/><w:sz w:val="28"/>', extra=quick)
        + _style("Heading2", "heading 2", p=heading(1).format(space(220, 80, 240)),
                 r='<w:b/><w:sz w:val="23"/>', extra=quick)
        + _style("Caption", "caption", p=space(60, 160, 240), r='<w:color w:val="4F4F4F"/><w:sz w:val="18"/>',
                 extra=quick)
        + _style("TableCaption", "Table Caption", "Caption", p="<w:keepNext/>" + space(120, 60, 240))
        + _style("ListBullet", "List Bullet", p='<w:numPr><w:numId w:val="1"/></w:numPr>' + space(0, 70),
                 following="ListBullet", extra=quick)
        + _style("Note", "Note", r='<w:color w:val="5F5F5F"/><w:sz w:val="19"/>')
        + _style("Warning", "Warning", p='<w:shd w:val="clear" w:color="auto" w:fill="FFF4E0"/>' + space(0, 120))
        + _style("TableText", "Table Text", p=space(0, 0, 240), r='<w:sz w:val="18"/>', following="TableText")
        + _style("TileNote", "Tile Note", p=space(0, 0, 240), r='<w:color w:val="4F4F4F"/><w:sz w:val="18"/>')
        + _style("TileValue", "Tile Value", p=space(20, 20, 240), r='<w:b/><w:sz w:val="30"/>')
        + _style("Spacer", "Spacer", p='<w:spacing w:before="0" w:after="0" w:line="160" w:lineRule="exact"/>')
        + _style("Footer", "footer", p='<w:jc w:val="center"/>' + space(0, 0, 240),
                 r='<w:color w:val="5F5F5F"/><w:sz w:val="17"/>')
        + "</w:styles>")


NUMBERING = (
    f'{XML}<w:numbering xmlns:w="{W}"><w:abstractNum w:abstractNumId="0"><w:multiLevelType '
    'w:val="hybridMultilevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/>'
    '<w:lvlText w:val="•"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="360" w:hanging="260"/></w:pPr>'
    '</w:lvl></w:abstractNum><w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num></w:numbering>')


def _relations(items: list) -> str:
    return (f'{XML}<Relationships xmlns="{PACKAGE}/relationships">'
            + "".join(f'<Relationship Id="{i}" Type="{t}" Target="{target}"/>' for i, t, target in items)
            + "</Relationships>")


def write_docx(facts: dict, path) -> None:
    """Write the report to `path` (a file name or a binary file object)."""
    body, charts, title = [], [], "LCA results report"
    figures = tables = 0
    blocks = doc.build(facts)
    for b, following in zip(blocks, blocks[1:] + [None]):
        if isinstance(b, doc.Heading):
            if b.level == 1:
                title = b.text
            body.append(_p(_run(b.text), {1: "Title", 2: "Heading1"}.get(b.level, "Heading2")))
        elif isinstance(b, doc.Paragraph):
            if b.style == "warning":
                body.append(_p(_run("Check: ", "<w:b/>") + _run(b.text), "Warning"))
            elif b.style == "question":
                body.append(_p(_run(b.text, "<w:b/>"), "", "<w:keepNext/>"))
            else:
                body.append(_p(_run(b.text), "Note" if b.style in ("note", "reason") else "",
                               "<w:keepNext/>" if b.style == "reason" or isinstance(following, (doc.Chart, doc.Table))
                               else ""))
        elif isinstance(b, doc.Bullets):
            body += [_p(_run(minus_signs(i)), "ListBullet") for i in b.items] + [_p("", "Spacer")]
        elif isinstance(b, doc.Tiles):
            body.append(_tiles(b.items))
        elif isinstance(b, doc.KeyValues):
            body.append(_keys(b.rows))
        elif isinstance(b, doc.Table):
            if b.caption:
                tables += 1
                body.append(_p(_run(f"Table {tables}. ", "<w:b/>") + _run(b.caption), "TableCaption"))
            body.append(_table(b))
        elif isinstance(b, doc.Chart):
            figures += 1
            charts.append(b)
            body.append(_drawing(b, figures, f"rIdChart{figures}"))
            extra = f" In brackets: {b.side_title[0].lower() + b.side_title[1:]}." if b.side_title else ""
            body.append(_p(_run(f"Figure {figures}. ", "<w:b/>") + _run(b.caption + extra), "Caption"))
    body.append(
        f'<w:sectPr><w:footerReference xmlns:r="{R}" w:type="default" r:id="rIdFooter"/>'
        '<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" '
        'w:left="1134" w:header="567" w:footer="567" w:gutter="0"/></w:sectPr>')

    created = facts["report"].get("created", "")
    stamp = f"{created}T00:00:00Z" if re.fullmatch(r"\d{4}-\d\d-\d\d", created) else "2000-01-01T00:00:00Z"
    files = {
        "[Content_Types].xml":
            f'{XML}<Types xmlns="{PACKAGE}/content-types"><Default Extension="rels" '
            'ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/><Default Extension="xlsx" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"/>'
            + "".join(f'<Override PartName="/{part}" ContentType="application/vnd.openxmlformats-{kind}+xml"/>'
                      for part, kind in [
                          ("word/document.xml", "officedocument.wordprocessingml.document.main"),
                          ("word/styles.xml", "officedocument.wordprocessingml.styles"),
                          ("word/numbering.xml", "officedocument.wordprocessingml.numbering"),
                          ("word/footer1.xml", "officedocument.wordprocessingml.footer"),
                          ("docProps/core.xml", "package.core-properties"),
                          *((f"word/charts/chart{i}.xml", "officedocument.drawingml.chart")
                            for i in range(1, figures + 1))]) + "</Types>",
        "_rels/.rels": _relations([
            ("rId1", f"{R}/officeDocument", "word/document.xml"),
            ("rId2", f"{PACKAGE}/relationships/metadata/core-properties", "docProps/core.xml")]),
        "docProps/core.xml":
            f'{XML}<cp:coreProperties xmlns:cp="{PACKAGE}/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
            'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            f"<dc:title>{_e(title)}</dc:title><dc:creator>{_e(facts['report'].get('author', ''))}</dc:creator>"
            f"<dc:description>Written with lcareport {__version__}</dc:description>"
            f'<dcterms:created xsi:type="dcterms:W3CDTF">{stamp}</dcterms:created></cp:coreProperties>',
        "word/document.xml": f'{XML}<w:document xmlns:w="{W}"><w:body>{"".join(body)}</w:body></w:document>',
        "word/styles.xml": _styles(),
        "word/numbering.xml": NUMBERING,
        "word/footer1.xml": f'{XML}<w:ftr xmlns:w="{W}">' + _p(
            _run("Page ") + _field("PAGE") + _run(" of ") + _field("NUMPAGES"), "Footer") + "</w:ftr>",
        "word/_rels/document.xml.rels": _relations(
            [("rIdStyles", f"{R}/styles", "styles.xml"), ("rIdNumbering", f"{R}/numbering", "numbering.xml"),
             ("rIdFooter", f"{R}/footer", "footer1.xml")]
            + [(f"rIdChart{i}", f"{R}/chart", f"charts/chart{i}.xml") for i in range(1, figures + 1)]),
    }
    for i, chart in enumerate(charts, start=1):
        files[f"word/charts/chart{i}.xml"] = _chart_xml(chart)
        files[f"word/charts/_rels/chart{i}.xml.rels"] = _relations(
            [("rId1", f"{R}/package", f"../embeddings/chart{i}.xlsx")])
        files[f"word/embeddings/chart{i}.xlsx"] = _workbook(chart, _labels_of(chart))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in files.items():
            z.writestr(name, content)
