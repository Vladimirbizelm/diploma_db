# -*- coding: utf-8 -*-
# Сборка презентации предзащиты спецчасти ИМРУВ — редакция 17.12.2026: размещение по чертежу кабины
# (S = 328 над полом), слайд монтажной площадки, 35 деталей / 86 компонентов, масса по модели 3,36 кг.
import os, sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content17 import *

IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "предзащита", "slides_img")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "предзащита",
                   "ИМРУВ_Спецчасть_презентация_защита_17.12.pptx")

NAVY = RGBColor(0x1F, 0x3B, 0x63); ACC = RGBColor(0x2E, 0x74, 0xB5); GREY = RGBColor(0x59, 0x59, 0x59)
LIGHT = RGBColor(0xEA, 0xF0, 0xF8); WHITE = RGBColor(255, 255, 255); DARK = RGBColor(0x1A, 0x1A, 0x1A)
RED = RGBColor(0xC0, 0x50, 0x4D); FONT = "Segoe UI"

prs = Presentation()
prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def tx(slide, x, y, w, h, text, size=20, bold=False, color=DARK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font=FONT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame
    tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05); tf.margin_top = tf.margin_bottom = Inches(0.03)
    lines = text if isinstance(text, (list, tuple)) else [text]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run(); r.text = ln; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color; r.font.name = font
    return tb


def bullets(slide, x, y, w, h, items, size=18, color=DARK, space=8, bullet="—  "):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space)
        if isinstance(it, tuple):
            head, rest = it
            r = p.add_run(); r.text = bullet + head; r.font.bold = True; r.font.size = Pt(size); r.font.color.rgb = NAVY; r.font.name = FONT
            r = p.add_run(); r.text = rest; r.font.size = Pt(size); r.font.color.rgb = color; r.font.name = FONT
        else:
            r = p.add_run(); r.text = bullet + it; r.font.size = Pt(size); r.font.color.rgb = color; r.font.name = FONT
    return tb


def header(slide, title, num, kicker="ИМРУВ для Ка-226Т · специальная часть · предзащита 17.12.2026"):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.09)); bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()
    tx(slide, 0.45, 0.22, 9.5, 0.3, kicker, 11, False, GREY)
    tx(slide, 0.45, 0.5, 12.4, 0.75, title, 28, True, NAVY)
    ln = slide.shapes.add_connector(1, Inches(0.45), Inches(1.25), Inches(12.9), Inches(1.25)); ln.line.color.rgb = ACC; ln.line.width = Pt(1.25)
    tx(slide, 12.2, 7.05, 0.9, 0.3, str(num), 11, False, GREY, PP_ALIGN.RIGHT)


def picture(slide, name, x, y, w, h, border=True):
    path = os.path.join(IMG, name); iw, ih = Image.open(path).size
    s = min(w / iw, h / ih); pw, ph = iw * s, ih * s
    px, py = x + (w - pw) / 2, y + (h - ph) / 2
    pic = slide.shapes.add_picture(path, Inches(px), Inches(py), Inches(pw), Inches(ph))
    if border:
        pic.line.color.rgb = RGBColor(0xB8, 0xC4, 0xD4); pic.line.width = Pt(0.75)
    return pic


def caption(slide, x, y, w, text):
    tx(slide, x, y, w, 0.3, text, 11, False, GREY, PP_ALIGN.CENTER)


def table(slide, x, y, w, h, data, col_w=None, size=13, head=True, highlight=None):
    rows, cols = len(data), len(data[0])
    shp = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(h)); tbl = shp.table
    if col_w:
        for i, cw in enumerate(col_w): tbl.columns[i].width = Inches(cw)
    for r in range(rows):
        for c in range(cols):
            cell = tbl.cell(r, c); cell.text = ""
            cell.margin_left = cell.margin_right = Inches(0.07); cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid(); cell.fill.fore_color.rgb = (NAVY if (head and r == 0) else (LIGHT if r % 2 == 0 else WHITE))
            p = cell.text_frame.paragraphs[0]; run = p.add_run(); run.text = str(data[r][c])
            run.font.size = Pt(size); run.font.name = FONT; run.font.color.rgb = WHITE if (head and r == 0) else DARK; run.font.bold = (head and r == 0)
            if highlight and r in highlight and c > 0:
                run.font.color.rgb = RED; run.font.bold = True
    return tbl


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def new(title, num):
    s = prs.slides.add_slide(BLANK); header(s, title, num); return s


# ---------- 1. Титул ----------
s = prs.slides.add_slide(BLANK)
bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(2.6)); bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()
tx(s, 0.6, 0.55, 12.1, 0.9, "Интегральная многоосевая ручка управления вертолётом", 22, False, RGBColor(0xC9, 0xD8, 0xEE))
tx(s, 0.6, 1.15, 12.1, 1.2, "ИМРУВ для Ка-226Т", 54, True, WHITE)
tx(s, 0.6, 2.85, 12.1, 0.9, "Специальная часть ВКР: исследование и обоснование\nэргономических параметров и конструкции", 20, False, NAVY)
picture(s, "iso.png", 8.6, 2.75, 4.3, 4.3, border=False)
picture(s, "front.png", 0.5, 3.9, 3.9, 3.45, border=False)
tx(s, 4.9, 4.3, 3.6, 1.6, ["4 канала — одна рука", "тангаж · крен · рыскание · общий шаг", "", "NX 2412 · КОМПАС-3D v24"], 16, False, GREY)
tx(s, 4.9, 6.35, 4.0, 0.6, "Разработал: " + AUTHOR, 14, True, DARK)
notes(s, SPEECH[0][2])

# ---------- 2. Задача ----------
s = new(SPEECH[1][0], 2)
bullets(s, 0.45, 1.45, 6.1, 5.3, [
    ("Серийный Ка-226Т: ", "РППУ между коленями, рычаг общего шага слева, педали — всё через механическую проводку."),
    ("С ЭДСУ проводка исчезает — ", "четыре канала можно объединить в одном агрегате под одну руку."),
    ("Прототип: ", "интегральная ручка Skyryse, патент US 12181907 B2."),
    ("Задача — обосновать для кабины Ка-226Т:", ""),
], 16, space=14)
bullets(s, 1.0, 4.35, 5.6, 2.4, [
    "где разместить ручку;", "какие дать ходы и усилия;", "как выполнить механизм под ГОСТ и АП-29.",
], 17, bullet="•  ", space=8)
table(s, 6.9, 1.5, 5.95, 4.9, [
    ["Требование ТЗ", "Значение"],
    ["Каналы управления", "4 (тангаж, крен, рыскание, общий шаг)"],
    ["Ходы", "±22° / ±20° / ±15° / ±12 мм"],
    ["Усилия макс.", "35 Н / 30 Н / 22 Н / 20 Н"],
    ["Габариты, мм", "≤ 280 × 160 × 160"],
    ["Масса", "≤ 3,0 кг"],
    ["Интерфейс", "CAN FD, 100 Гц, задержка ≤ 25 мс"],
    ["ВБР за 1 ч", "≥ 0,985"],
], [2.0, 3.95], 13)
notes(s, SPEECH[1][2])

# ---------- 3. Размещение по чертежу кабины ----------
s = new(SPEECH[2][0], 3)
picture(s, "place17_side.png", 0.3, 1.35, 8.0, 3.75)
caption(s, 0.3, 5.1, 8.0, "Вид сбоку (X–Y). Чертёж ИМРУВ.463131.001 РЧ, ред. 17.12.2026 (КОМПАС-3D)")
picture(s, "place17_top.png", 8.5, 1.4, 4.55, 2.55, border=False)
caption(s, 8.5, 3.95, 4.55, "Вид сверху (X–Z): консоль 530, ось консоли в 417 от оси кресла, B1 = +260")
bullets(s, 0.45, 5.5, 12.4, 1.6, [
    ("По чертежу кабины: ", "точка S — 328 мм над полом; консоль 800×530, верх 380 мм; O — 438 мм над полом (340 мм вперёд от S)"),
    ("Принято: ", "боковое, слева от правого пилота, B1 = +260 мм; досягаемость 439 мм при норме 401–522 мм; локоть 102°"),
    ("Регулировки: ", "монтажная площадка 275–363 мм, подлокотник 508–538 мм над полом"),
], 13, space=4)
notes(s, SPEECH[2][2])

# ---------- 4. Монтажная площадка ----------
s = new(SPEECH[3][0], 4)
picture(s, "place17_side.png", 0.3, 1.4, 6.3, 2.95)
caption(s, 0.3, 4.35, 6.3, "Площадка (построить): продольно от X = 250 до торца консоли, плоскость 343 мм над полом")
bullets(s, 6.75, 1.4, 6.1, 5.6, [
    ("Проблема: ", "зона досягаемости O (X = 280–440 мм от S) — над подушкой и коленями, а не над консолью"),
    ("На существующей консоли ", "хват ≈ 600 мм > 522 мм — недопустимо"),
    ("Решение — площадка ИМРУВ.463131.002: ", "консольная полка 290×160 мм на заднем торце и боковине консоли"),
    ("Плоскость 343 мм над полом ", "(на 37 мм ниже верха консоли), регулировка 275–363 мм"),
    ("Присоединение 4×М6 ", "на рамке 140×130; ось агрегата в 157 мм от оси консоли"),
    ("При ЭДСУ ", "в задней части консоли освобождается объём проводки РППУ и РОШ"),
    ("Двойное управление: ", "вторая площадка зеркально, между осями 314 мм"),
    ("Зазор до бедра ", "15/0/−20 мм (5/50/95-й п.) → пазы до B1 = +300 мм: 55/40/20 мм, L = 448 мм"),
], 12, space=6)
notes(s, SPEECH[3][2])

# ---------- 5. Ходы и усилия ----------
s = new(SPEECH[4][0], 5)
table(s, 0.45, 1.5, 8.3, 3.4, [
    ["Канал", "Ось", "Рабочий ход", "Страгивание", "Максимум"],
    ["Тангаж", "Y — наклон вперёд/назад", "±22°", "3 Н", "35 Н"],
    ["Крен", "X — наклон влево/вправо", "±20°", "3 Н", "30 Н"],
    ["Рыскание", "Z — поворот рукоятки", "±15°", "0,06 Н·м", "0,42 Н·м (22 Н на ободе)"],
    ["Общий шаг", "скоба под большим пальцем", "±12 мм", "2 Н", "20 Н"],
], [1.3, 2.7, 1.4, 1.3, 1.6], 14)
tx(s, 0.45, 5.05, 8.3, 0.4, "Разрешение датчиков по всем каналам — 0,022° (требование ≤ 0,1°)", 13, False, GREY)
bullets(s, 9.0, 1.5, 3.9, 4.9, [
    ("Страгивание 3 Н ", "— выше порога реакции на вибрацию"),
    ("Рабочая зона ≤ 15 Н ", "— ГОСТ 21753-76"),
    ("35 Н ", "— только у упора, кратковременно (MIL-STD-1472G)"),
    ("Рыскание ±15° ", "— предел лучезапястного сустава"),
    ("Ходы больше самолётных ", "— сохранение «механической ощущаемости»"),
], 13, space=9)
notes(s, SPEECH[4][2])

# ---------- 6. Кинематика ----------
s = new(SPEECH[5][0], 6)
picture(s, "kin_main.png", 0.35, 1.35, 5.3, 5.4)
caption(s, 0.35, 6.75, 5.3, "Кинематическая схема, ГОСТ 2.770 (ИМРУВ.463131.001 К2)")
picture(s, "kin_yaw.png", 5.8, 1.4, 4.6, 3.5)
caption(s, 5.8, 4.85, 4.6, "Узел рыскания: плунжерная схема по патенту")
tx(s, 10.45, 1.5, 2.8, 1.3, ["W = 6n − 5p₅ =", "= 24 − 20 = 4"], 19, True, NAVY)
bullets(s, 10.5, 2.5, 2.6, 4.3, [
    "рама — тангаж", "внутренняя рама — крен", "вал — рыскание", "скоба — общий шаг", ("Оси пересекаются в точке O", " — нет паразитных смещений"),
], 13, bullet="•  ", space=7)
notes(s, SPEECH[5][2])

# ---------- 7. Конструкция ----------
s = new(SPEECH[6][0], 7)
picture(s, "front.png", 0.35, 1.3, 6.0, 5.55)
caption(s, 0.35, 6.8, 6.0, "Сборочный чертёж ИМРУВ.463131.001 СБ, М 1:2 (КОМПАС-3D, виды из модели)")
picture(s, "iso.png", 6.4, 1.3, 3.7, 5.55, border=False)
bullets(s, 10.1, 1.45, 2.85, 5.4, [
    ("35 деталей, ", "86 компонентов сборки (NX)"),
    ("Фланец 160×150, ", "4 × М6, рама 140×130"),
    ("Высота 269 мм ", "при норме 280; точка O — 95 мм над плоскостью крепления"),
    ("Кардан: ", "4 × 608 + 2 × 61904"),
    ("Упоры М8×1 ", "— регулировка 0,7°/оборот"),
], 12, space=9)
notes(s, SPEECH[6][2])

# ---------- 8. Механизм загрузки ----------
s = new(SPEECH[7][0], 8)
picture(s, "section.png", 0.35, 1.3, 4.5, 5.55)
caption(s, 0.35, 6.8, 4.5, "Разрез А–А: плита 540 → плунжер 562 → пакет пружин")
picture(s, "load_curve.png", 5.0, 1.35, 5.2, 4.4, border=False)
caption(s, 5.0, 5.75, 5.2, "Характеристика загрузки: F = Fпр · (∂δ/∂α) / Rг")
bullets(s, 10.3, 1.45, 2.65, 5.4, [
    ("Плечо загрузки = ∂δ/∂α, ", "а не постоянные 28 мм"),
    ("Эллиптическая плита дала бы ~175 Н ", "— отклонена"),
    ("Принято: кольцо + 4 площадки-купола"),
    ("3,0 Н / 13,3 Н (11°) / 34,9 Н (22°)"),
    ("Пакет из 2 пружин ", "— резервирован"),
], 12, space=9)
notes(s, SPEECH[7][2])

# ---------- 9. Узел рыскания ----------
s = new(SPEECH[8][0], 9)
picture(s, "kin_yaw.png", 0.5, 1.45, 6.2, 4.6)
caption(s, 0.5, 6.1, 6.2, "Вал с упорами, пины с пружинами сжатия 14×1,6 в кронштейнах рамы")
table(s, 7.0, 1.55, 5.85, 3.6, [
    ["Параметр", "Значение"],
    ["Пружина сжатия", "14 × 1,6 мм, n = 3,9, L = 14 мм"],
    ["Жёсткость пары", "27,9 Н·мм/°"],
    ["Момент при ±15°", "0,42 Н·м (22 Н на ободе)"],
    ["Напряжение при 17°", "338 МПа / [720] — запас 2,1"],
    ["Отказ одной пружины", "нуль не смещается, момент × 0,5"],
], [2.3, 3.55], 13)
tx(s, 7.0, 5.3, 5.85, 0.8, "Пин упирается в упор торцом — не соскакивает при вращении вала (US 12181907, FIG. 7)", 12, False, GREY)
notes(s, SPEECH[8][2])

# ---------- 10. Прочность/надёжность ----------
s = new(SPEECH[9][0], 10)
table(s, 0.45, 1.5, 12.45, 4.2, [
    ["Проверка", "Условие", "Результат"],
    ["Прочность (АП-29 §29.397, k = 2,4)", "запас ≥ 1,5", "цапфы Ø8 — 13,7; вал — десятки"],
    ["Жёсткость рукоятки", "прогиб ≤ 0,5 мм", "0,34 мм"],
    ["Собственная частота рукоятки", "≥ 1,5 × 15 Гц", "287 Гц — запас 4,8"],
    ["Усталость (ГОСТ 25.504-88)", "запас ≥ 3", "≈ 80"],
    ["Задержка канала ИМРУВ → ЭДСУ", "≤ 25 мс", "≈ 20 мс"],
    ["Вероятность безотказной работы за 1 ч", "≥ 0,985", "0,99995"],
    ["Электроника", "CAN FD, 100 Гц", "STM32H743, A1335 ×2, AS5048A ×2"],
], [5.0, 2.6, 4.85], 14)
tx(s, 0.45, 5.85, 12.4, 0.6, "Диаметры вала и цапф назначены из эргономики и компоновки, а не из прочности — типично для органов управления", 13, False, GREY)
notes(s, SPEECH[9][2])

# ---------- 11. ТЗ ----------
s = new(SPEECH[10][0], 11)
table(s, 0.9, 1.4, 11.5, 5.5, [["Параметр", "Норма ТЗ", "Получено"]] + [list(r) for r in TZ_TABLE], [5.3, 2.4, 3.8], 13,
      highlight={7})
notes(s, SPEECH[10][2])

# ---------- 12. Итоги ----------
s = prs.slides.add_slide(BLANK)
bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(1.35)); bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()
tx(s, 0.45, 0.4, 12.4, 0.7, SPEECH[11][0], 30, True, WHITE)
picture(s, "sb_full.png", 0.3, 1.55, 6.2, 4.4)
caption(s, 0.3, 5.95, 6.2, "Комплект чертежей в КОМПАС-3D: СБ · К2 · РЧ (ред. 17.12)")
bullets(s, 6.7, 1.6, 6.1, 4.6, [
    ("Размещение ", "обосновано по чертежу кабины; предложена монтажная площадка ИМРУВ.463131.002 на заднем торце консоли"),
    ("Ходы и усилия ", "назначены по 8-шаговой методике с трассировкой каждого значения"),
    ("Механизм загрузки ", "с 4 площадками — выполнение ГОСТ 21753-76 по рабочим усилиям"),
    ("Деталировка в NX ", "и комплект чертежей в КОМПАС-3D"),
    ("Далее: ", "стенд испытаний ИМРУВ.463132.001, эргостенд «ручка–кресло», макет и испытания"),
], 14, space=9)
tx(s, 6.7, 6.55, 6.1, 0.5, "Спасибо за внимание! Готов ответить на вопросы.", 16, True, NAVY)
tx(s, 12.2, 7.05, 0.9, 0.3, "12", 11, False, GREY, PP_ALIGN.RIGHT)
notes(s, SPEECH[11][2])

prs.save(OUT)
print("saved", OUT, len(prs.slides._sldIdLst), "slides")
