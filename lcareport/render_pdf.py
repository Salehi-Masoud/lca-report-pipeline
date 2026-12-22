"""The report as a PDF file (A4), written with ReportLab. No browser and no print dialog, so
the margins, the page numbers and the fonts are the same on every computer.

The charts are the drawings of charts.py, drawn again as PDF shapes, so they stay sharp.
"""
from __future__ import annotations

import os
import re
import xml.etree.ElementTree as ET
from html import escape

from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame, KeepTogether,
                                ListFlowable, ListItem, PageTemplate, Paragraph, Spacer, Table)

from . import __version__
from . import document as doc
from .charts import minus_signs, signed, svg, text_width
from .render_docx import PAGE as TWIPS, widths
from .render_html import largest_shade, shade_colour

MARGIN, TOP, BOTTOM = 20 * mm, 18 * mm, 20 * mm
WIDTH, HEIGHT = A4[0] - 2 * MARGIN, A4[1] - TOP - BOTTOM
INK, SOFT, LINE, ACCENT = map(HexColor, ("#191919", "#5a5a5a", "#d9d9d9", "#257de0"))
PLAIN, BOLD = "NotoSans", "NotoSans-Bold"
REPLACED = {"≥": ">=", "≤": "<=", "→": "->", "\u00a0": " ", "\u2011": "-", "\t": " "}


def _fonts() -> None:
    if PLAIN in pdfmetrics.getRegisteredFontNames():
        return
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
    for name, file in ((PLAIN, "NotoSans-Regular.ttf"), (BOLD, "NotoSans-Bold.ttf")):
        pdfmetrics.registerFont(TTFont(name, os.path.join(folder, file)))
    pdfmetrics.registerFontFamily(PLAIN, normal=PLAIN, bold=BOLD, italic=PLAIN, boldItalic=BOLD)


def _unknown(text: str) -> set:
    """The characters of a text that the font does not have."""
    known = pdfmetrics.getFont(PLAIN).face.charToGlyph
    return {c for c in text if ord(c) not in known and c not in REPLACED and c != "\n"}


def _clean(text) -> str:
    text = "".join(REPLACED.get(c, c) for c in str(text))
    for c in _unknown(text):
        text = text.replace(c, "□" if not _unknown("□") else "?")
    return text


def _style(name, size, lead, before=0, after=0, font=PLAIN, colour=INK, **more) -> ParagraphStyle:
    return ParagraphStyle(name, fontName=font, fontSize=size, leading=lead, spaceBefore=before,
                          spaceAfter=after, textColor=colour, splitLongWords=1, **more)


BODY = _style("Body", 9.6, 14, after=6)
TITLE = _style("Title", 21, 26, after=9, font=BOLD)
H2 = _style("Heading 2", 13.5, 17, before=15, after=6, font=BOLD)
H3 = _style("Heading 3", 10.6, 14, before=10, after=4, font=BOLD)
NOTE = _style("Note", 8.4, 12, before=3, after=6, colour=SOFT)
QUESTION = _style("Question", 9.6, 14, before=6, after=3, font=BOLD)
CAPTION = _style("Caption", 8.4, 11.5, before=4, after=9, colour=SOFT)
ABOVE = _style("Table caption", 8.4, 11.5, before=8, after=3, colour=SOFT)
CELL = _style("Cell", 8, 10.6)
CELL_RIGHT = _style("Cell right", 8, 10.6, alignment=TA_RIGHT)
KEY = _style("Key", 9, 12.6, colour=SOFT)
VALUE = _style("Value", 9, 12.6)
WARNING = _style("Warning", 9, 12.6, before=2, after=8, backColor=HexColor("#fff4e0"), borderPadding=6,
                 leftIndent=6, rightIndent=6)
TILE_NOTE = _style("Tile note", 8.2, 11, colour=SOFT)
TILE = _style("Tile", 14.5, 18, font=BOLD)


# ------------------------------------------------------------------ parts of a page

class Section(Paragraph):
    """A heading that is also in the outline (the bookmarks) of the PDF."""
    level = 0

    def draw(self):
        super().draw()
        key = f"section-{id(self)}"
        self.canv.bookmarkHorizontal(key, 0, self.height)
        self.canv.addOutlineEntry(self.getPlainText(), key, level=self.level, closed=False)


def _section(text: str, level: int) -> Section:
    out = Section(escape(_clean(text)), H2 if level == 2 else H3)
    out.level = level - 2
    return out


class Drawing(Flowable):
    """One chart: the SVG of charts.py, which has only text, line, rect and path (M, H, V, Q, Z)."""

    def __init__(self, chart):
        super().__init__()
        self.root = ET.fromstring(svg(chart))
        self.box = [float(x) for x in self.root.get("viewBox").split()[2:]]

    def wrap(self, width, height):
        self.scale = min(WIDTH / self.box[0], (HEIGHT - 60) / self.box[1])
        return self.box[0] * self.scale, self.box[1] * self.scale

    def draw(self):
        c, height = self.canv, self.box[1]
        c.scale(self.scale, self.scale)
        for e in self.root:
            n = {k: float(v) for k, v in e.attrib.items()
                 if k in ("x", "y", "x1", "x2", "y1", "y2", "width", "height", "rx", "font-size")}
            if e.tag == "line":
                c.setStrokeColor(HexColor(e.get("stroke")))
                c.setLineWidth(1)
                c.setDash(*([4, 3],) if e.get("stroke-dasharray") else ())
                c.line(n["x1"], height - n["y1"], n["x2"], height - n["y2"])
                c.setDash()
                continue
            c.setFillColor(HexColor(e.get("fill")))
            if e.tag == "rect":
                c.roundRect(n["x"], height - n["y"] - n["height"], n["width"], n["height"], n["rx"],
                            stroke=0, fill=1)
            elif e.tag == "path":
                self._path(c, e.get("d"), height)
            elif e.tag == "text":
                self._text(c, e, n, height)

    @staticmethod
    def _path(c, d: str, height: float):
        p, x, y = c.beginPath(), 0.0, 0.0
        for command, numbers in re.findall(r"([MHVQZ])([^MHVQZ]*)", d):
            v = [float(t) for t in numbers.split()]
            if command == "M":
                x, y = v
                p.moveTo(x, height - y)
            elif command in "HV":
                x, y = (v[0], y) if command == "H" else (x, v[0])
                p.lineTo(x, height - y)
            elif command == "Q":                       # PDF has cubic curves only
                qx, qy, x1, y1 = v
                p.curveTo(x + 2 / 3 * (qx - x), height - (y + 2 / 3 * (qy - y)),
                          x1 + 2 / 3 * (qx - x1), height - (y1 + 2 / 3 * (qy - y1)), x1, height - y1)
                x, y = x1, y1
            else:
                p.close()
        c.drawPath(p, stroke=0, fill=1)

    @staticmethod
    def _text(c, e, n, height):
        text, font, size = _clean(e.text or ""), BOLD if e.get("font-weight") else PLAIN, n["font-size"]
        width = pdfmetrics.stringWidth(text, font, size)
        narrower = min(1.0, text_width(text, size) * 1.04 / width) if width else 1.0  # the layout of charts.py
        shift = {"middle": 0.5, "end": 1.0}.get(e.get("text-anchor"), 0.0) * width * narrower
        t = c.beginText(n["x"] - shift, height - n["y"])
        t.setFont(font, size)
        t.setHorizScale(100 * narrower)
        t.textOut(text)
        c.drawText(t)


def _keys(rows: list) -> Table:
    width = min(max([pdfmetrics.stringWidth(_clean(k), PLAIN, 9) for k, _ in rows] + [60]) + 16, WIDTH * 0.34)
    return Table([[Paragraph(escape(_clean(k)), KEY), Paragraph(escape(_clean(v)), VALUE)] for k, v in rows],
                 colWidths=[width, WIDTH - width], spaceAfter=6, splitInRow=1, style=[
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (0, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 1.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2)])


def _tiles(items: list) -> Table:
    cells = [[Paragraph(escape(_clean(label)), TILE_NOTE), Paragraph(escape(_clean(minus_signs(str(value)))), TILE),
              Paragraph(escape(_clean(note)), TILE_NOTE)] for label, value, note in items]
    return Table([cells], colWidths=[WIDTH / len(items)] * len(items), spaceAfter=9, style=[
        ("BACKGROUND", (0, 0), (-1, -1), HexColor("#f1f5fa")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBEFORE", (1, 0), (-1, -1), 8, white), ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)])


def _table(t: doc.Table) -> Table:
    largest = largest_shade(t)
    style = [("VALIGN", (0, 0), (-1, 0), "BOTTOM"), ("VALIGN", (0, 1), (-1, -1), "TOP"),
             ("LINEBELOW", (0, 0), (-1, 0), 0.9, HexColor("#8a8a8a")),
             ("LEFTPADDING", (0, 0), (0, -1), 0), ("LEFTPADDING", (1, 0), (-1, -1), 4),
             ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (-1, 0), (-1, -1), 0),
             ("TOPPADDING", (0, 0), (-1, -1), 2.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.6)]

    def cell(i, text, bold=False):
        shown = escape(_clean(signed(str(text)) if i in t.right else text))
        return Paragraph(f"<b>{shown}</b>" if bold else shown, CELL_RIGHT if i in t.right else CELL)

    rows = [[cell(i, h, True) for i, h in enumerate(t.head)]]
    for part in doc.groups(t):
        first = len(rows)
        for k, r in enumerate(part):
            for i in t.shade:
                colour = shade_colour(r[i], largest)
                if colour:
                    style.append(("BACKGROUND", (i, len(rows)), (i, len(rows)), HexColor(colour)))
            rows.append([cell(i, "" if t.merge and k and not i else c) for i, c in enumerate(r)])
        last = len(rows) - 1
        if t.merge:                                     # a group is not divided over two pages
            style += [("LINEBELOW", (0, last), (-1, last), 0.4, LINE), ("NOSPLIT", (0, first), (-1, last))]
        else:
            style.append(("LINEBELOW", (0, first), (-1, last), 0.4, LINE))
    return Table(rows, repeatRows=1, style=style, spaceAfter=10,
                 colWidths=[w * WIDTH / TWIPS for w in widths(t)])


class Numbered(Canvas):
    """Writes "Page 2 of 7", so it keeps the pages until the number of pages is known."""
    title = ""

    def __init__(self, *args, **options):
        super().__init__(*args, **options)
        self.pages = []

    def showPage(self):
        self.pages.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        for state in self.pages:
            self.__dict__.update(state)
            self.setFont(PLAIN, 8)
            self.setFillColor(SOFT)
            self.drawRightString(A4[0] - MARGIN, 11 * mm, f"Page {self._pageNumber} of {len(self.pages)}")
            title = self.title
            while pdfmetrics.stringWidth(title, PLAIN, 8) > WIDTH - 80:
                title = title[:-2].rstrip("…") + "…"
            self.drawString(MARGIN, 11 * mm, title)
            super().showPage()
        super().save()


# ------------------------------------------------------------------ the report

def unknown_characters(facts: dict) -> str:
    """Characters that the PDF cannot show, for example of Chinese names. Word can show them."""
    _fonts()
    found = set()

    def look(x):
        if isinstance(x, str):
            found.update(_unknown(x))
        elif isinstance(x, dict):
            for k, v in x.items():
                look(k)
                look(v)
        elif isinstance(x, (list, tuple)):
            for v in x:
                look(v)

    look(facts)
    return "".join(sorted(found))


def write_pdf(facts: dict, path) -> None:
    """Write the report to `path` (a file name or a binary file object)."""
    _fonts()
    story, held, title = [], [], "LCA results report"
    figures = tables = 0

    def add(*parts, together=False, room=45):
        """Headings wait in `held`, so that they stay with the block that follows."""
        nonlocal held
        if together:
            story.append(KeepTogether(held + list(parts)))
        else:
            if held:
                story.append(CondPageBreak(room + 24 * len(held)))
            story.extend(held + list(parts))
        held = []

    blocks = doc.build(facts)
    for b, following in zip(blocks, blocks[1:] + [None]):
        if isinstance(b, doc.Heading):
            if b.level == 1:
                title = b.text
                story.append(Paragraph(escape(_clean(b.text)), TITLE))
            else:
                held.append(_section(b.text, b.level))
        elif isinstance(b, doc.Paragraph):
            if b.style == "warning":
                add(Paragraph("<b>Check:</b> " + escape(_clean(b.text)), WARNING))
            elif b.style == "question":
                held.append(Paragraph(escape(_clean(b.text)), QUESTION))
            elif b.style == "reason":
                held.append(Paragraph(escape(_clean(b.text)), NOTE))
            else:
                text = Paragraph(escape(_clean(b.text)), NOTE if b.style == "note" else BODY)
                if isinstance(following, (doc.Chart, doc.Table)) and not b.style:
                    held.append(text)
                else:
                    add(text)
        elif isinstance(b, doc.Bullets):
            add(ListFlowable([ListItem(Paragraph(escape(_clean(minus_signs(i))), BODY), leftIndent=13)
                              for i in b.items], bulletType="bullet", start="•", bulletFontName=PLAIN,
                             bulletFontSize=9.6, bulletColor=INK, leftIndent=13, spaceAfter=4))
        elif isinstance(b, doc.Tiles):
            add(_tiles(b.items), together=True)
        elif isinstance(b, doc.KeyValues):
            add(_keys(b.rows))
        elif isinstance(b, doc.Table):
            above = []
            if b.caption:
                tables += 1
                above = [Paragraph(f"<b>Table {tables}.</b> {escape(_clean(b.caption))}", ABOVE)]
            if len(b.rows) <= 10:
                add(*above, _table(b), together=True)
            else:
                held += above
                add(_table(b), room=90)
        elif isinstance(b, doc.Chart):
            figures += 1
            add(Drawing(b), Paragraph(f"<b>Figure {figures}.</b> {escape(_clean(b.caption))}", CAPTION),
                together=True)
    story += held + [Spacer(1, 1)]

    def on_page(canvas, pages):
        if pages.page == 1:
            canvas.setStrokeColor(ACCENT)
            canvas.setLineWidth(2.2)
            canvas.line(MARGIN, A4[1] - TOP + 8, MARGIN + 42, A4[1] - TOP + 8)

    frame = Frame(MARGIN, BOTTOM, WIDTH, HEIGHT, 0, 0, 0, 0)
    pages = BaseDocTemplate(path, pagesize=A4, title=title, author=facts["report"].get("author", ""),
                            subject="LCA results", creator=f"lcareport {__version__}", invariant=1,
                            lang="en-GB", pageTemplates=[PageTemplate(frames=[frame], onPage=on_page)])
    pages.build(story, canvasmaker=type("Pages", (Numbered,), {"title": _clean(title)}))
