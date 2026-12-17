# -*- coding: utf-8 -*-
# Текст защиты и вопросы/ответы в docx + txt — редакция 17.12.2026
import os, sys, re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content17 import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "предзащита")


def setup(doc):
    st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(14)
    st.element.rPr.rFonts.set("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}eastAsia", "Times New Roman")
    pf = st.paragraph_format; pf.space_after = Pt(6); pf.line_spacing = 1.15
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(2.0); s.top_margin = s.bottom_margin = Cm(2.0)


def heading(doc, text, size=16):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = True; r.font.size = Pt(size); p.paragraph_format.space_before = Pt(12)
    return p


words = sum(len(re.findall(r"[А-Яа-яЁёA-Za-z0-9]+", t)) for _, _, t in SPEECH)
secs = 6 * 60 + 20
print("words", words, "=> at 115 wpm:", round(words / 115 * 60), "s; target", secs, "s")

# ---------- Текст защиты ----------
doc = Document(); setup(doc)
h = doc.add_paragraph(); h.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = h.add_run("Текст доклада к защите специальной части (ред. 17.12.2026)"); r.bold = True; r.font.size = Pt(16)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run(TITLE); r.italic = True; r.font.size = Pt(13)
doc.add_paragraph("Расчётная длительность — 6 мин 20 с (12 слайдов). Текст каждого слайда продублирован в заметках докладчика в файле презентации. "
                  "Слов в докладе: %d — при темпе около 110–115 слов в минуту." % words)

heading(doc, "1. Текст по слайдам (с хронометражем)")
for i, (title, tm, text) in enumerate(SPEECH, 1):
    p = doc.add_paragraph()
    r = p.add_run("Слайд %d. %s  [%s]" % (i, title, tm)); r.bold = True; r.font.size = Pt(12); r.font.color.rgb = RGBColor(0x1F, 0x3B, 0x63)
    doc.add_paragraph(text)

heading(doc, "2. Сплошной текст для чтения")
doc.add_paragraph(" ".join(t for _, _, t in SPEECH))

heading(doc, "3. Подсказки")
for t in [
    "Слайды 3–4 и 6–9 — чертежи, выполненные в КОМПАС-3D по модели NX; при вопросе «где чертежи?» показывать листы ИМРУВ.463131.001 СБ, К2, РЧ (ред. 17.12).",
    "Если время поджимают — сократить слайд 10 (прочность/надёжность) до одной фразы: «Прочность, вибрации и надёжность проверены с запасом: 13,7; 4,8; 0,99995».",
    "Цифры, которые нужно помнить: S = 328, O = 438, площадка 343 (275–363), 439 мм и 401–522 мм (досягаемость); 3 / 13,3 / 34,9 Н (загрузка); 0,42 Н·м и 27,9 Н·мм/° (рыскание); W = 4; 35 деталей / 86 компонентов; 3,36 кг (+11 %); 0,022°; 20 мс; 0,99995.",
]:
    doc.add_paragraph(t, style="List Bullet")
doc.save(os.path.join(OUT, "ИМРУВ_Текст_защиты_спецчасть.docx"))

# ---------- Вопросы и ответы ----------
doc = Document(); setup(doc)
h = doc.add_paragraph(); h.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = h.add_run("Возможные вопросы и ответы к защите специальной части (ред. 17.12.2026)"); r.bold = True; r.font.size = Pt(16)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run(TITLE); r.italic = True; r.font.size = Pt(13)
doc.add_paragraph("Вопросы сгруппированы по темам: размещение и площадка, параметры, механизм, прочность, электроника, общие. "
                  "Ответы — краткие, на 3–5 фраз; в скобках — цифры, к которым могут придраться.")
for i, (q, a) in enumerate(QA, 1):
    p = doc.add_paragraph(); r = p.add_run("%d. %s" % (i, q)); r.bold = True
    doc.add_paragraph(a)
doc.save(os.path.join(OUT, "ИМРУВ_Вопросы_и_ответы_спецчасть.docx"))

with open(os.path.join(OUT, "ИМРУВ_Текст_защиты_спецчасть.txt"), "w", encoding="utf-8") as f:
    for i, (title, tm, text) in enumerate(SPEECH, 1):
        f.write("Слайд %d [%s] %s\n%s\n\n" % (i, tm, title, text))
with open(os.path.join(OUT, "ИМРУВ_Вопросы_и_ответы_спецчасть.txt"), "w", encoding="utf-8") as f:
    for i, (q, a) in enumerate(QA, 1):
        f.write("%d. %s\n%s\n\n" % (i, q, a))
print("docs saved to", OUT)
