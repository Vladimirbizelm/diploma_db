# -*- coding: utf-8 -*-
"""Оформление пояснительной записки по ГОСТ 7.32-2017 (python-docx).

А4, поля 30/15/20/20 мм; Times New Roman 14, интервал 1,5, отступ 1,25 см, по ширине.
Заголовки — стили Heading 1–3 (автособираемое содержание). Таблица: «Таблица N — …»
слева над таблицей, границы, 12 пт, повтор шапки. Рисунок: по центру, подпись под ним.
Формула: невидимая таблица 2,0 | 12,5 | 2,0 см, номер в скобках у правого края.
Нумерация страниц — внизу по центру, титульный лист без номера.
В тексте поддерживается разметка индексов: X_{нижний}, X^{верхний}."""
import copy
import re

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Times New Roman"
TEXT_W_CM = 16.5          # 21,0 − 3,0 − 1,5
RE_MARK = re.compile(r"(_\{[^}]*\}|\^\{[^}]*\})")
RE_NUM_CELL = re.compile(r"^[−±\-]?\d+([.,]\d+)?([ ]?[%°]|\s?(Н|мм|кг|дБ|дБА|м|ч|с|кН|МПа|шт\.|Н·м|Н/мм|Н/°|м/с²|кг/ч|км|руб\.))?$")


def _fonts(rpr_owner, size=None, bold=None, italic=None):
    rpr_owner.font.name = FONT
    rpr = rpr_owner.element.get_or_add_rPr() if hasattr(rpr_owner.element, "get_or_add_rPr") else rpr_owner.element.rPr
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.insert(0, rf)
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), FONT)
    lang = rpr.find(qn("w:lang"))
    if lang is None:
        lang = OxmlElement("w:lang")
        rpr.append(lang)
    lang.set(qn("w:val"), "ru-RU")
    lang.set(qn("w:eastAsia"), "ru-RU")
    if size is not None:
        rpr_owner.font.size = Pt(size)
    if bold is not None:
        rpr_owner.font.bold = bold
    if italic is not None:
        rpr_owner.font.italic = italic


def _set(style, size=14, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         first=1.25, before=0, after=0, spacing=1.5, base="Normal", keep=False, caps=False):
    style.base_style = None
    style.font.hidden = False
    _fonts(style, size, bold, italic)
    pf = style.paragraph_format
    pf.alignment = align
    pf.first_line_indent = Cm(first) if first else Cm(0)
    pf.left_indent = Cm(0)
    pf.right_indent = Cm(0)
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = spacing
    pf.keep_with_next = keep
    pf.page_break_before = False
    pf.widow_control = True
    style.font.color.rgb = RGBColor(0, 0, 0)
    if caps:
        style.font.all_caps = True
    ppr = style.element.find(qn("w:pPr"))
    if ppr is not None:
        for e in ppr.findall(qn("w:numPr")) + ppr.findall(qn("w:pBdr")) + ppr.findall(qn("w:shd")):
            ppr.remove(e)


def new_doc(title=""):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(1.5)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.header_distance = Cm(1.25)
    sec.footer_distance = Cm(1.0)
    st = doc.styles
    _set(st["Normal"])
    _set(st["Heading 1"], 14, True, False, WD_ALIGN_PARAGRAPH.CENTER, 0, 0, 0, 1.5, keep=True)
    _set(st["Heading 2"], 14, True, False, WD_ALIGN_PARAGRAPH.LEFT, 1.25, 12, 6, 1.5, keep=True)
    _set(st["Heading 3"], 14, True, True, WD_ALIGN_PARAGRAPH.LEFT, 1.25, 12, 6, 1.5, keep=True)
    for name in ("Heading 4", "Heading 5", "Heading 6", "Heading 7", "Heading 8", "Heading 9",
                 "Title", "Subtitle", "Caption", "List Paragraph", "Header", "Footer", "TOC Heading"):
        try:
            s = st[name]
        except KeyError:
            continue
        s.font.color.rgb = RGBColor(0, 0, 0)
        _fonts(s, 14)
        if name == "Caption":
            _set(s, 14, False, False, WD_ALIGN_PARAGRAPH.LEFT, 0, 0, 0, 1.5, keep=True)
    # нижний колонтитул: номер страницы по центру; титульный лист — без номера
    sec.different_first_page_header_footer = True
    fp = sec.first_page_footer.paragraphs[0]
    fp.text = ""
    p = sec.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.0
    _field(p, "PAGE")
    for r in p.runs:
        _fonts(r, 14)
    if title:
        doc.core_properties.title = title
    return doc


def _field(p, instr, placeholder=""):
    r1 = p.add_run()
    b = OxmlElement("w:fldChar")
    b.set(qn("w:fldCharType"), "begin")
    r1._r.append(b)
    r2 = p.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = " %s " % instr
    r2._r.append(it)
    r3 = p.add_run()
    s = OxmlElement("w:fldChar")
    s.set(qn("w:fldCharType"), "separate")
    r3._r.append(s)
    r4 = p.add_run(placeholder)
    r5 = p.add_run()
    e = OxmlElement("w:fldChar")
    e.set(qn("w:fldCharType"), "end")
    r5._r.append(e)
    return [r1, r2, r3, r4, r5]


def add_rich(p, text, size=None, bold=None, italic=None):
    """Абзац с индексами/показателями степени: X_{a}, X^{b}."""
    for part in RE_MARK.split(text):
        if not part:
            continue
        sub = part.startswith("_{")
        sup = part.startswith("^{")
        if sub or sup:
            r = p.add_run(part[2:-1])
            r.font.subscript = sub
            r.font.superscript = sup
        else:
            r = p.add_run(part)
        _fonts(r, size, bold, italic)
    return p


def para(doc, text, style="Normal", align=None, first=None, keep=False, space_after=None):
    p = doc.add_paragraph(style=style)
    add_rich(p, text)
    if align is not None:
        p.alignment = align
    if first is not None:
        p.paragraph_format.first_line_indent = Cm(first)
    if keep:
        p.paragraph_format.keep_with_next = True
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    return p


def heading(doc, text, level, new_page=True, center=None):
    p = doc.add_paragraph(style="Heading %d" % level)
    r = p.add_run(text)
    _fonts(r, 14, True, level >= 3)
    if new_page and level == 1:
        p.paragraph_format.page_break_before = True
    if center is not None:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    if not text[:1].isdigit():
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def page_break(doc):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.add_run().add_break(WD_BREAK.PAGE)


def toc(doc, levels="1-2"):
    from docx.enum.style import WD_STYLE_TYPE
    for i in (1, 2, 3):
        name = "toc %d" % i
        try:
            st = doc.styles[name]
        except KeyError:
            st = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        _set(st, 14, False, False, WD_ALIGN_PARAGRAPH.LEFT, 0, 0, 0, 1.0)
        st.paragraph_format.left_indent = Cm(0.75 * (i - 1))
    p = doc.add_paragraph(style="Heading 1")
    r = p.add_run("СОДЕРЖАНИЕ")
    _fonts(r, 14, True)
    p.paragraph_format.page_break_before = True
    body = doc.add_paragraph()
    body.paragraph_format.first_line_indent = Cm(0)
    body.paragraph_format.line_spacing = 1.5
    runs = _field(body, 'TOC \\o "%s" \\h \\z \\u' % levels, "СОДЕРЖАНИЕ")
    for r in runs:
        _fonts(r, 14)


def _borderless(tbl):
    tblPr = tbl._tbl.tblPr
    for e in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(e)
    b = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement("w:" + side)
        e.set(qn("w:val"), "nil")
        b.append(e)
    tblPr.append(b)


def formula(doc, text, num=None, runs=None, omml=None):
    """Формула по центру, номер (N) у правого краевого поля; runs — [(text, flags)] с
    флагами 'i', 'b', 'sub', 'sup'; omml — готовый элемент m:oMath для вставки."""
    tbl = doc.add_table(rows=1, cols=3)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    for cell, w in zip(tbl.rows[0].cells, (2.0, 12.5, 2.0)):
        cell.width = Cm(w)
    _borderless(tbl)
    _fixed_layout(tbl, [2.0, 12.5, 2.0])
    cells = tbl.rows[0].cells
    for c in cells:
        c.paragraphs[0].text = ""
    mid = cells[1].paragraphs[0]
    mid.alignment = WD_ALIGN_PARAGRAPH.CENTER
    mid.paragraph_format.first_line_indent = Cm(0)
    mid.paragraph_format.line_spacing = 1.0
    mid.paragraph_format.space_before = Pt(3)
    mid.paragraph_format.space_after = Pt(3)
    if omml is not None:
        mid._p.append(copy.deepcopy(omml))
    elif runs:
        for txt, flags in runs:
            r = mid.add_run(txt)
            _fonts(r, 14, "b" in flags, "i" in flags)
            if "sub" in flags:
                r.font.subscript = True
            if "sup" in flags:
                r.font.superscript = True
    else:
        add_rich(mid, text, 14)
    if num:
        right = cells[2].paragraphs[0]
        right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        right.paragraph_format.first_line_indent = Cm(0)
        right.paragraph_format.line_spacing = 1.0
        add_rich(right, "(%s)" % num, 14)
    _no_split(tbl)
    return tbl


def _fixed_layout(tbl, widths_cm):
    tblPr = tbl._tbl.tblPr
    for e in tblPr.findall(qn("w:tblLayout")):
        tblPr.remove(e)
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblPr.append(lay)
    for gc, w in zip(tbl._tbl.tblGrid.findall(qn("w:gridCol")), widths_cm):
        gc.set(qn("w:w"), str(int(w * 567)))
    for row in tbl.rows:
        for cell, w in zip(row.cells, widths_cm):
            cell.width = Cm(w)
    for e in tblPr.findall(qn("w:tblW")):
        tblPr.remove(e)
    tw = OxmlElement("w:tblW")
    tw.set(qn("w:type"), "dxa")
    tw.set(qn("w:w"), str(int(sum(widths_cm) * 567)))
    tblPr.append(tw)


def _no_split(tbl):
    for row in tbl.rows:
        trPr = row._tr.get_or_add_trPr()
        if trPr.find(qn("w:cantSplit")) is None:
            trPr.append(OxmlElement("w:cantSplit"))


def table_caption(doc, text):
    return para(doc, text, style="Caption", align=WD_ALIGN_PARAGRAPH.LEFT, keep=True)


def _pct_width(tbl):
    tblPr = tbl._tbl.tblPr
    for e in tblPr.findall(qn("w:tblW")) + tblPr.findall(qn("w:tblLayout")):
        tblPr.remove(e)
    tw = OxmlElement("w:tblW")
    tw.set(qn("w:type"), "pct")
    tw.set(qn("w:w"), "5000")
    tblPr.append(tw)


def add_table(doc, rows, font_pt=12, header=True, widths=None, numeric=True):
    ncols = max(len(r) for r in rows)
    tbl = doc.add_table(rows=0, cols=ncols)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for ri, row in enumerate(rows):
        cells = tbl.add_row().cells
        for ci in range(ncols):
            txt = row[ci] if ci < len(row) else ""
            cell = cells[ci]
            p = cell.paragraphs[0]
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            if header and ri == 0 and len(rows) > 1:
                p.paragraph_format.keep_with_next = True
            add_rich(p, txt, font_pt, True if (header and ri == 0) else None)
            is_num = numeric and len(txt) <= 14 and bool(RE_NUM_CELL.match(txt.strip()))
            if (header and ri == 0) or is_num:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if header and len(tbl.rows):
        trPr = tbl.rows[0]._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:tblHeader"))
    _no_split(tbl)
    if widths:
        _fixed_layout(tbl, widths)
    else:
        _pct_width(tbl)
    return tbl


def add_figure(doc, path, width_cm=None, caption=None):
    from PIL import Image
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.keep_with_next = bool(caption)
    max_w = TEXT_W_CM
    max_h = 19.0
    w, h = Image.open(path).size
    k = 1.0
    if width_cm:
        k = min(k, width_cm / (w / 37.8))
    if w / 37.8 * k > max_w:
        k *= max_w / (w / 37.8 * k)
    if h / 37.8 * k > max_h:
        k *= max_h / (h / 37.8 * k)
    p.add_run().add_picture(path, width=Cm(w / 37.8 * k))
    if caption:
        para(doc, caption, style="Caption", align=WD_ALIGN_PARAGRAPH.CENTER)
    return p


def blank(doc):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    return p
