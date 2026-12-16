# -*- coding: utf-8 -*-
"""Сборка пояснительной записки ВКР по ГОСТ 7.32-2017: общий docx и docx по разделам.
Источники: pdf_blocks.json (старая ПЗ: гл. 1–6, 8, заключение, источники, прил. А–Г, Д, Ж–К),
07_гл7_агрегат_новый.md (гл. 7), БЖД (гл. 9) и экономика (гл. 10) — импорт из docx,
прил. Е — состав сборки и сверка модели (репозиторий)."""
import copy
import io
import json
import os
import re
import sys

from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pzlib as L

sys.stdout.reconfigure(encoding="utf-8")
REPO = r"C:\диплом\github\diploma_db"
DOCS = REPO + r"\02_Документы_ВКР"
SRC_BZHD = DOCS + r"\Актуальные_документы\БЖД_раздел_пилота_Ка-226Т_финал.docx"
SRC_ECON = DOCS + r"\экономика\Отчёт_экономика_ДП_Ка-226Т_Бизяев_финал_updated_v4.docx"
MD_CH7 = os.path.join(HERE, "07_гл7_агрегат_новый.md")
MD_SOSTAV = REPO + r"\04_3D_модели\ИМРУВ_NX_детали_и_сборка\IMRUV_sostav_sborki.md"
MD_SBORKA = REPO + r"\04_3D_модели\ИМРУВ_NX_детали_и_сборка\Отчёт_сверки_модели_16.12.md"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
MATH = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"

BZHD_SUM = ("В разделе безопасности жизнедеятельности выполнена оценка условий труда пилота по Методике "
            "Приказа Минтруда России № 817н: итоговый класс — 3.3, определяющие факторы — вибрация общая "
            "(подкласс 3.3), шум (3.1) и напряжённость трудового процесса (3.1), остальные факторы — класс 2. "
            "Рассчитаны мероприятия: звукопоглощающая облицовка кабины снижает эквивалентный уровень звука "
            "с 83,5 до 79,0 дБА, виброизоляция кресла с динамическим гасителем лопастной гармоники — "
            "корректированный уровень виброускорения по оси Z со 131,8 до 112,0 дБ, что переводит условия "
            "труда по этим факторам в класс 2 (допустимый).")

B = json.load(open(os.path.join(HERE, "pdf_blocks.json"), encoding="utf-8"))
AUDIT = []


def h(lvl, text):
    return dict(k="h", lvl=lvl, text=text)


def p(text):
    return dict(k="p", text=text)


# ───────────────────────── текстовые правки старых глав ─────────────────────────
GLOBAL = [
    (r"(\d)-й\s?(перц\.)", r"\1-й \2"),
    (r"патентупрототип", "патенту-прототип"),
    (r"плунжернопрофильн", "плунжерно-профильн"),
    (r"tкритери", "t-критери"),
    (r"5координатн", "5-координатн"),
    (r"C¹-\s?непрерывн", "C¹-непрерывн"),
    (r"ЧПУ-\sобработк", "ЧПУ-обработк"),
    (r"кусочнолинейн", "кусочно-линейн"),
    (r"AS504\s?8A", "AS5048A"),
    (r"Общийшаг", "Общий шаг"),
    (r"Факторсреды", "Фактор среды"),
    (r"(\d)–\s(\d)", r"\1–\2"),
    (r" {3,}", " "),
    (r"([A-Za-zα-ωΑ-ΩσδλτΔ])(_)([A-Za-zа-яёΣ0-9][A-Za-zа-яёΣ0-9,]*)(?=[\s,;:.)=·−+/]|$)", r"\1_{\3}"),
    ("ОСТ 1 0034587-87", "ОСТ 1 00345-87"), ("ОСТ 1 0039686-86", "ОСТ 1 00396-86"),
    ("ОСТ 1 0257386-86", "ОСТ 1 02573-86"), ("ОСТ 1 02655-88", "ОСТ 1 0265-88"),
    (r"(\d)\.(ССБТ)", r"\1. \2"),
]

EXACT = {
    "referat": [
        ("усилия 3/14/35 Н по тангажу, 3/14/30 Н по крену", "усилия 3/13,3/34,9 Н по тангажу, 3/13,3/29,7 Н по крену"),
        ("с эллиптическим профилем опорной плиты", "с профильными площадками плунжера и беговым кольцом плиты"),
        ("массе 2,8 кг", "массе 3,36 кг по детализированной 3D-модели (норма ТЗ 3,0 кг)"),
    ],
    "zakl": [
        ("усилие 2–20 Н", "усилие 2–20 Н"),
        ("плунжерно-профильный   механизм   загрузки   с эллиптическим профилем опорной плиты:",
         "плунжерно-профильный механизм загрузки (в детализированной конструкции — площадки плунжера и беговое кольцо плиты):"),
        ("(cΣ = 6,83 Н/мм, преднатяг 11,8 Н, ход 20,1 мм); суммарное усилие пакета на полном ходе составляет 137,5 Н по тангажу и 117,8 Н по крену.",
         "(cΣ = 6,83 Н/мм, преднатяг 11,8 Н); в детализированной модели осадки плунжера на полном ходе составляют 11,73 мм по тангажу и 10,36 мм по крену, усилия 3 → 13,3 → 34,9 Н (тангаж) и 29,7 Н (крен)"),
        ("276×160×150 мм, 2,8 кг)", "276×160×150 мм, 3,36 кг по детализированной модели)"),
        ("ресурс подшипников 608 и 61804 не лимитирует", "ресурс подшипников 608 и 61904 не лимитирует"),
        ("бронза БрОФ-10-1", "бронза БрАЖ9-4"),
    ],
    "ch3": [
        ("приведены в таблице 4.1;", "приведены в таблице 3.2;"),
        ("использованную в разделе 5;", "использованную в главе 4;"),
        ("использованы в разделе 5.", "использованы в главе 4."),
    ],
    "ch4": [
        ("(таблица 5.1)", "(таблица 4.1)"),
        ("(раздел 14)", "(раздел 8.1)"),
    ],
    "ch5": [
        ("(раздел 11)", "(раздел 6)"),
        ("(таблица 9.1)", "(таблица 5.4)"),
        ("(выполнено в 5.6)", "(выполнено в подразделе 4.6)"),
    ],
    "ch6": [
        ("(таблица 11.1, рисунок 8.1а)", "(таблица 6.1, рисунок 6.1, а)"),
        ("(рисунок 11.1)", "(рисунок 6.1)"),
    ],
    "ch8": [
        ("(таблица 17.1)", "(таблица 8.1)"),
        ("(раздел 5.7)", "(раздел 5.1)"),
        ("(таблица 18.1)", "(таблица 8.2)"),
        ("(разделы 13, 16)", "(разделы 7 и 8.3)"),
        ("(таблица 19.1)", "(таблица 8.3)"),
        ("в программе раздела 20", "в программе раздела 8.5"),
    ],
    "appAD": [
        ("им соответствуют главы 1–9 (раздел 11 — глава 6, разделы 10 и 12–16 — глава 7, разделы 15 и 17–21 — глава 8). Ссылки на таблицы записки даны в исходной нумерации.",
         "им соответствуют главы 1–8 (раздел 11 — глава 6, разделы 10, 12–14 и 16 — глава 7, разделы 15 и 17–21 — глава 8). Ссылки на разделы и таблицы записки даны в нумерации настоящей пояснительной записки."),
        ("на вычислительной машине (раздел 11)", "на вычислительной машине (раздел Д.11)"),
        ("(раздел 20 записки)", "(раздел 8.5)"),
        ("Пример из записки (раздел 6)", "Пример из записки (раздел 5.2)"),
        ("по записке (раздел 9)", "по записке (раздел 5.4)"),
        ("в разделе 5.6 записки", "в подразделе 4.6"),
        ("приведена на рисунке 1.", "приведена на рисунке Д.1."),
        ("сведены в таблицу 1 с", "сведены в таблицу Д.1 с"),
        ("табл. 4.1 записки", "табл. 3.2"),
        ("(раздел 10 записки)", "(раздел 7)"),
        ("(раздел 11 записки)", "(раздел 6)"),
        ("раздел 12.1 записки", "раздел 7.5"),
        ("(раздел 16.2 записки)", "(раздел 7.13)"),
        ("размещения (раздел 3) опираются", "размещения (раздел Д.3) опираются"),
        ("раздел 5.5 записки", "подраздел 4.5"),
        ("(разделы 3 и 4) переводят", "(разделы Д.3 и Д.4) переводят"),
        ("(раздел 5.1 записки)", "(раздел 4.1)"),
        ("в разделе 5.2 записки", "в разделе 4.2"),
        ("раздел 10.3 записки", "раздел 7.3"),
        ("по разделу 5.3 записки", "по разделу 4.3"),
        ("(раздел 21 записки)", "(раздел 8.5)"),
        ("загрузки (раздел 7) реализует", "загрузки (раздел Д.7) реализует"),
        ("см. раздел 11)", "см. раздел Д.11)"),
        ("табл. 11.1 записки", "табл. 6.1"),
        ("из требований раздела 6,", "из требований раздела Д.6,"),
        ("сведены в таблицу 2.", "сведены в таблицу Д.2."),
        ("пересчётом (раздел 11)", "пересчётом (раздел Д.11)"),
        ("(по разделу 19 записки)", "(по разделу 8.4)"),
        ("таблица 19.1 записки", "таблица 8.3"),
        ("таблицы 19.1 записки", "таблицы 8.3"),
        ("таблицы 18.1 записки", "таблицы 8.2"),
        ("(раздел 7.3)", "(раздел Д.7.3)"),
        ("масса (2,8 кг)", "масса (2,8 кг)"),
        ("сведены в таблицу 4.", "сведены в таблицу Д.4."),
        ("(таблица 19.1)", "(таблица 8.3)"),
        ("(уравнение записки (11.1))", "(уравнение (6.1))"),
        ("(раздел 13.1)", "(раздел 7.8.1)"),
        ("6,5·10⁷ ч (61804)", "6,5·10⁷ ч (61904)"),
        ("итого 2,8 кг при требовании ТЗ не более 3,0 кг — запас 0,2 кг.",
         "итого 2,8 кг при требовании ТЗ не более 3,0 кг — запас 0,2 кг. По детализированной 3D-модели "
         "(раздел 7.12, приложение Е) масса механической части составила 3,36 кг: превышение нормы на 11 % "
         "фиксируется как факт модели, норма не пересматривается."),
        ("масса 2,8 кг при норме 3,0 кг. Вывод: электронная архитектура и конструкция агрегата удовлетворяют всем количественным требованиям ТЗ с запасами.",
         "оценочная масса 2,8 кг при норме 3,0 кг (по детализированной модели — 3,36 кг, раздел 7.12). Вывод: "
         "электронная архитектура агрегата удовлетворяет всем количественным требованиям ТЗ с запасами."),
        ("(раздел 11.4)", "(раздел 6.4)"),
        ("(раздел 5.2)", "(раздел Д.3.2)"),
        ("(раздел 12.2)", "(раздел 7.5.2)"),
        ("(раздел 16.2)", "(раздел 7.13)"),
        ("(раздел 12.3)", "(раздел 7.6)"),
        ("по таблице 5 (", "по таблице Д.5 ("),
        ("приведена в таблице 6.", "приведена в таблице Д.6."),
        ("Установленные в разделе 11 расхождения", "Установленные в разделе Д.11 расхождения"),
        ("от формулы (1)", "от формулы (Д.1)"),
        ("Уравнение (18)", "Уравнение (Д.18)"),
        ("Уравнение (16)", "Уравнение (Д.16)"),
        ("(16) — геометрическое", "(Д.16) — геометрическое"),
        ("(15) — вертикальное", "(Д.15) — вертикальное"),
        ("По формуле (19)", "По формуле (Д.19)"),
        ("по модели (15)–(18)", "по модели (Д.15)–(Д.18)"),
        ("по формулам (24)–(31)", "по формулам (Д.24)–(Д.31)"),
        ("P = 0,99995; 2,8 кг", "P = 0,99995; 3,36 кг"),
        ("Требования ТЗ выполнены с запасами (0,985; 3,0 кг)",
         "Требование по надёжности выполнено с запасом (0,985); масса детализированной модели превышает норму ТЗ (3,0 кг) на 11 % (раздел 7.12)"),
    ],
}

FORMULA_FIX = {   # формулы приложения Д: явные индексы и показатели степени
    1: "L^{2} = l_{пл}^{2} + l_{пр}^{2} − 2·l_{пл}·l_{пр}·cos α_{л}",
    2: "L_{min} = √(310^{2} + 255^{2}) = √(96 100 + 65 025) = √161 125 = 401,4 мм",
    3: "L_{max} = √(161 125 + 2·310·255·0,707) = √(161 125 + 111 846) = √272 971 = 522,4 мм",
    4: "L = √(ΔX^{2} + ΔY^{2} + ΔZ^{2})",
    5: "ΔX = −R_{г}·sin 12° = −110·0,208 = −23 мм;",
    6: "ΔY = R_{г}·cos 12° = 110·0,978 = +108 мм.",
    7: "L = √((317 − 80)^{2} + (580 − 218)^{2} + 75^{2}) = √(237^{2} + 362^{2} + 75^{2}) = √192 838 = 439,1 мм",
    8: "cos α_{л} = (l_{пл}^{2} + l_{пр}^{2} − L^{2})/(2·l_{пл}·l_{пр}) = (96 100 + 65 025 − 192 838)/158 100 = −0,20;  α_{л} = 102°.",
    9: "B_{1} = 280 − 20 = +260 мм (влево, к оси кабины).",
    10: "s = R_{г}·sin 22° = 110·0,375 = 41 мм;",
    11: "s = 19·(π·15/180) = 19·0,262 = 4,97 ≈ 5 мм",
    12: "α = arctg(12/40) = 16,7° ≈ ±17°",
    13: "F_{ст} = F_{0}·r_{р}/R_{г} = 11,8·28/110 = 3,0 Н.",
    14: "F(11°) = 3 + 1,45·11 = 19 Н > 15 Н",
    15: "δ(α) = −h − s(r_{р}) + x_{п}·sin α + (h + s(x_{п}))·cos α",
    16: "x_{п}·cos α − (h + s(x_{п}))·sin α = r_{р}.",
    17: "F_{пр}(α) = F_{0} + c_{Σ}·δ(α);",
    18: "F(α) = F_{пр}(α)·r_{р}/R_{г}",
    19: "s(x) = Δ·(1 − √(1 − ((x − b)/a)^{2})),  x > b",
    20: "M_{изг} = F·R_{г} = 35·0,110 = 3,85 Н·м;  M_{расч} = 2,4·3,85 = 9,24 Н·м.",
    21: "W = π·d^{3}/32 = π·8000/32 = 785 мм^{3};",
    22: "σ_{экв} = M_{расч}/W = 9240/785 = 11,8 МПа;  n = 830/11,8 = 70.",
    23: "L_{10} = 10^{6}·(C/P)^{3}/(60·n) = 10^{6}·(3350/83)^{3}/1800 ≈ 3,7·10^{7} ч.",
    24: "c = G·d^{4}/(8·D^{3}·n)",
    25: "c_{1} = 80 000·3,2^{4}/(8·34^{3}·6,3) = 80 000·104,9/(8·39 304·6,3) = 4,24 Н/мм;",
    26: "c_{2} = 80 000·2,2^{4}/(8·24^{3}·6,5) = 80 000·23,4/(8·13 824·6,5) = 2,61 Н/мм.",
    27: "τ = 8·F·D/(π·d^{3}).",
    28: "σ_{и} = 32·M/(π·d^{3}).",
    29: "Δα = 360/2^{14} = 360/16 384 = 0,022°",
    30: "P(t) = exp(−λ_{Σ}·t) = exp(−5,0·10^{−5}) = 0,99995.",
    31: "RPN = S·O·D.",
}

CHAPTERS = {1: "Объект исследования и постановка задачи", 2: "Анализ существующих решений и патентный поиск",
            3: "Нормативная база, антропометрия и геометрия кабины", 4: "Исследование размещения ИМРУВ в кабине",
            5: "Эргономические параметры и методика их выбора",
            6: "Механизм загрузки и выбор профиля опорной плиты",
            8: "Алгоритмическое обеспечение и оценка эффективности"}


def gfix(s):
    for pat, rep in GLOBAL:
        s = re.sub(pat, rep, s)
    return s


def apply_runs(runs, fn):
    joined = "".join(t for t, _ in runs)
    new = fn(joined)
    if new == joined:
        return runs
    per = [(fn(t), f) for t, f in runs]
    if "".join(t for t, _ in per) == new:
        return per
    return [(new, "")]


FOUND = set()


def exact(unit, s):
    for old, new in EXACT.get(unit, []):
        if old in s:
            FOUND.add((unit, old))
            s = s.replace(old, new)
    return s


def exact_audit():
    for unit, lst in EXACT.items():
        for old, _ in lst:
            if (unit, old) not in FOUND:
                AUDIT.append("НЕ НАЙДЕНО %s: %s" % (unit, old[:80]))


def fix(unit, s):
    return gfix(exact(unit, s))


def pdf_unit(name):
    out = []
    chapter = int(name[2:]) if re.fullmatch(r"ch\d", name) else None
    for x in B[name]:
        t = x["t"]
        if t == "h":
            num, text = x["num"], fix(name, x["text"])
            if num:
                lvl = len(num.split("."))
                out.append(h(lvl, "%s %s" % (num, text)))
            else:
                out.append(h(1, fix(name, text)))
        elif t in ("p", "center"):
            text = fix(name, x["text"])
            if chapter and not out:
                out.append(h(1, re.sub(r"^(\d+)\.\s*", r"\1 ", text)))
            elif t == "center" and name == "sources":
                out.append(p(text))
            elif t == "center":
                out.append(p(text))
            else:
                out.append(p(text))
        elif t == "tcap":
            out.append(dict(k="tcap", text=fix(name, x["text"])))
        elif t == "fcap":
            out.append(dict(k="fcap", text=fix(name, x["text"])))
        elif t == "table":
            rows = [[fix(name, c).replace("61804", "61904") if name == "appAD" else fix(name, c) for c in r] for r in x["rows"]]
            if name == "ch8":     # масса: детализированная модель 3,36 кг (решение автора от 16.12.2026)
                for r in rows:
                    for ci, c in enumerate(r):
                        if c == "2,8 кг":
                            r[ci] = "3,36 кг (детализированная модель)"
                            if ci + 1 < len(r) and r[ci + 1] == "Соответствует":
                                r[ci + 1] = "Превышение 11 %; норма по решению автора не пересматривается"
            out.append(dict(k="table", rows=rows))
        elif t == "img":
            out.append(dict(k="img", path=x["path"], w=x["w"], h=x["h"]))
        elif t == "formula":
            num, text = x["num"], x["text"]
            if name == "appAD":
                n = int(num)
                num = "Д.%d" % n
                text = FORMULA_FIX[n]
                if n == 7:
                    out.append(dict(k="formula", text=text, num=num))
                    out.append(p("Расстояние 439,1 мм находится внутри кольца 401–522 мм."))
                    continue
            elif name == "ch4":
                num, text = "4.1", "L^{2} = l_{пл}^{2} + l_{пр}^{2} − 2·l_{пл}·l_{пр}·cos α_{л}"
            elif name == "ch6":
                num = {"11.1": "6.1", "11.2": "6.2"}[num]
                text = {"6.1": "δ(α) = −h − s(r_{р}) + x_{п}·sin α + (h + s(x_{п}))·cos α",
                        "6.2": "F(α) = F_{пр}(α)·r_{р}/R_{г}"}[num]
            out.append(dict(k="formula", text=text, num=num))
    return out


def sources_pdf():
    return [p(fix("sources", x["text"])) for x in B["sources"][1:] if x["t"] in ("p", "center")]


# ───────────────────────── глава 7 из markdown ─────────────────────────
CH7_FIX = [
    ("(по модели 16.12, IMRUV_masses.log)", "(по модели 16.12.2026)"),
    ("Кинематическая схема — чертёж ИМРУВ.463131.001.04 (комплект).",
     "Кинематическая схема агрегата приведена на рисунке 7.2 (чертёж ИМРУВ.463131.001.02).\n\n"
     "Рисунок 7.2 — Кинематическая схема ИМРУВ (чертёж ИМРУВ.463131.001.02)"),
    ("пины-плунжеры (поз. 53) с пружинами сжатия 14×1,6 (поз. 18) прижаты к упорам-лапкам на валу; при повороте вала (рыскании) пружины сжимаются, создавая нагрузочное усилие канала; поводок (поз. 16) и стойка (поз. 17) образуют группу плиты. Кинематическая схема агрегата",
     "пины-плунжеры (поз. 53) с пружинами сжатия 14×1,6 (поз. 18) прижаты к упорам-лапкам на валу; при повороте вала (рыскании) пружины сжимаются, создавая нагрузочное усилие канала. Разрез агрегата А–А приведён на рисунке 7.1.\n\n"
     "Рисунок 7.1 — Разрез А–А агрегата ИМРУВ.463131.001 (пакет пружин, плунжер, узел рыскания)\n\n"
     "Кинематическая схема агрегата"),
    ("Рисунок 7.1 — 3D-модель агрегата (сборка IMRUV_uzel_sborka, STEP в комплекте)",
     "Рисунок 7.3 — 3D-модель агрегата (изометрия)"),
    ("Характеристика: 3 Н (страгивание) → 14 Н (±11°) → 35 Н (±22° тангаж) / 30 Н (±20° крен)",
     "Характеристика: 3 Н (страгивание) → 13,3 Н (±11°) → 34,9 Н (±22° тангаж) / 29,7 Н (±20° крен)"),
    ("Рисунок 7.2 — Площадки плунжера и беговое кольцо (сечения по каналам)\n\n", ""),
    ("Значения настоящей редакции — 11,73/10,36 мм; пересчёт усилий приведён в приложении Д.",
     "Значения настоящей редакции — 11,73/10,36 мм, усилия 3,0 → 13,3 → 34,9 Н (тангаж) и 29,7 Н (крен); "
     "методика расчёта характеристики изложена в главе 6 и приложении Д (теоретическая модель профиля плиты даёт осадки 18,4/15,5 мм). "
     "Согласование теоретической модели с детализированной конструкцией (площадки 1200, плечо 22,91→40,6 мм/рад) — на стадии рабочих чертежей."),
    ("осадки 11,73/10,36 мм, характеристика 3 → 14 → 35 Н", "осадки 11,73/10,36 мм, характеристика 3 → 13,3 → 34,9 Н"),
    ("заодно с рамой и плитой (поз. 13), датчики A1335/AS5048A с магнитами и платами (19–23)",
     "заодно с рамой и плитой (поз. 13), датчики A1335/AS5048A с магнитами и платами (поз. 19–23, сборка «ИМРУВ_NX_датчики_и_платы», 96 компонентов)"),
]
CH7_FIGS = {1: "figs/ch7_3.png", 2: "figs/ch7_1.png", 3: "figs/ch7_2.png"}


def md_tables(text):
    """Строки '| a | b |' -> список строк; заголовок — первая строка."""
    rows = []
    for ln in text.split("\n"):
        ln = ln.strip()
        if ln.startswith("|"):
            cells = [c.strip() for c in ln.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                continue
            rows.append([c.replace("`", "") for c in cells])
    return rows


def md_blocks(text, prefix, figs=None, fix_pairs=()):
    for old, new in fix_pairs:
        if old not in text:
            AUDIT.append("НЕ НАЙДЕНО %s: %s" % (prefix, old[:70]))
        text = text.replace(old, new)
    text = re.sub(r"[ ]{2,}\n", "\n", text)
    out, buf, tn, fn = [], [], 0, 0
    c2 = c3 = 0

    def flush():
        nonlocal buf
        if buf:
            out.append(p(" ".join(s.strip() for s in buf)))
            buf = []

    for ln in text.split("\n"):
        s = ln.strip()
        if not s:
            flush()
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", s)
        if m:
            flush()
            lvl = len(m.group(1))
            t = re.sub(r"^(\d+(?:\.\d+)*)\.?\s+", "", m.group(2))
            if lvl == 1:
                c2 = c3 = 0
                out.append(h(1, "%s %s" % (prefix, t)))
            elif lvl == 2:
                c2 += 1
                c3 = 0
                out.append(h(2, "%s.%d %s" % (prefix, c2, t)))
            else:
                c3 += 1
                out.append(h(3, "%s.%d.%d %s" % (prefix, c2, c3, t)))
            continue
        m = re.match(r"^Таблица\s+\S+\s*[—–-]\s*(.*)$", s)
        if m:
            flush()
            tn += 1
            out.append(dict(k="tcap", text="Таблица %s.%d — %s" % (prefix, tn, gfix(m.group(1)))))
            continue
        m = re.match(r"^Рисунок\s+\S+\s*[—–-]\s*(.*)$", s)
        if m:
            flush()
            fn += 1
            if figs and fn in figs:
                out.append(dict(k="img", path=os.path.join(HERE, figs[fn]), w=14.0, h=10.0,
                                cap="Рисунок %s.%d — %s" % (prefix, fn, gfix(m.group(1)))))
            continue
        if s.startswith("|"):
            flush()
            continue      # таблицы собираются отдельным проходом
        m = re.match(r"^(.*?)\s*\((\d+\.\d+)\)$", s)
        if m:
            flush()
            out.append(dict(k="formula", text=m.group(1), num="%s.%s" % (prefix, m.group(2).split(".")[1])))
            continue
        buf.append(s)
    flush()
    # таблицы: отдельный проход по исходнику, вставка после подписей
    lines = text.split("\n")
    tables, cur = [], []
    for ln in lines + [""]:
        if ln.strip().startswith("|"):
            cur.append(ln)
        elif cur:
            tables.append(md_tables("\n".join(cur)))
            cur = []
    res, ti = [], 0
    for b in out:
        res.append(b)
        if b["k"] == "tcap":
            res.append(dict(k="table", rows=tables[ti]))
            ti += 1
    assert ti == len(tables), (ti, len(tables))
    return res


def ch7_blocks():
    text = open(MD_CH7, encoding="utf-8-sig").read().replace("\r\n", "\n")
    return md_blocks(text, 7, CH7_FIGS, CH7_FIX)


# ───────────────────────── импорт docx (БЖД, экономика) ─────────────────────────
def merge(runs):
    out = []
    for t, f in runs:
        if out and out[-1][1] == f and out[-1][1] != "mix":
            out[-1] = (out[-1][0] + t, f)
        else:
            out.append((t, f))
    return out


def runs_of(p_el):
    out = []
    for r in p_el.findall(W + "r"):
        txt = "".join(t.text or "" for t in r.findall(W + "t"))
        if not txt:
            continue
        rpr = r.find(W + "rPr")
        flags = ""
        if rpr is not None:
            b = rpr.find(W + "b")
            if b is not None and b.get(W + "val") not in ("0", "false"):
                flags += "b"
            i = rpr.find(W + "i")
            if i is not None and i.get(W + "val") not in ("0", "false"):
                flags += "i"
            va = rpr.find(W + "vertAlign")
            if va is not None:
                flags += "sub" if va.get(W + "val") == "subscript" else "sup"
        out.append((txt, flags))
    return merge(out)


def norm_table(el, default_pt=12):
    el = copy.deepcopy(el)
    tblPr = el.find(W + "tblPr")
    for tag in ("w:tblStyle", "w:tblW", "w:tblBorders", "w:tblLayout", "w:jc", "w:tblCellMar", "w:tblLook"):
        for e in tblPr.findall(W + tag):
            tblPr.remove(e)
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    def sub(parent, tag, **at):
        e = OxmlElement(tag)
        for k, v in at.items():
            e.set(qn(k), v)
        parent.append(e)
        return e
    sub(tblPr, "w:tblStyle", **{"w:val": "TableGrid"})
    sub(tblPr, "w:tblW", **{"w:type": "auto", "w:w": "0"})
    sub(tblPr, "w:jc", **{"w:val": "center"})
    bd = sub(tblPr, "w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        sub(bd, "w:" + side, **{"w:val": "single", "w:sz": "4", "w:space": "0", "w:color": "000000"})
    sub(tblPr, "w:tblLayout", **{"w:type": "fixed"})
    cm = sub(tblPr, "w:tblCellMar")
    sub(cm, "w:left", **{"w:w": "57", "w:type": "dxa"})
    sub(cm, "w:right", **{"w:w": "57", "w:type": "dxa"})
    grid = [int(g.get(W + "w")) for g in el.find(W + "tblGrid").findall(W + "gridCol")]
    trs = el.findall(W + "tr")
    for ri, tr in enumerate(trs):
        trPr = tr.find(W + "trPr")
        if trPr is None:
            trPr = OxmlElement("w:trPr")
            tr.insert(0, trPr)
        for e in list(trPr):
            trPr.remove(e)
        sub(trPr, "w:cantSplit")
        if ri == 0:
            sub(trPr, "w:tblHeader")
        ci = 0
        for tc in tr.findall(W + "tc"):
            tcPr = tc.find(W + "tcPr")
            span = 1
            if tcPr is not None:
                gs = tcPr.find(W + "gridSpan")
                span = int(gs.get(W + "val")) if gs is not None else 1
                for e in tcPr.findall(W + "tcW"):
                    tcPr.remove(e)
                w = sum(grid[ci:ci + span]) if ci < len(grid) else grid[-1] * span
                tcPr.insert(0, OxmlElement("w:tcW"))
                tcPr[0].set(qn("w:type"), "dxa")
                tcPr[0].set(qn("w:w"), str(w))
            narrow = any(g < 700 for g in grid[ci:ci + span])
            ci += span
            txt = "".join(t.text or "" for t in tc.iter(W + "t")).strip()
            is_num = bool(L.RE_NUM_CELL.match(txt)) and len(txt) <= 14
            for pe in tc.findall(W + "p"):
                pPr = pe.find(W + "pPr")
                if pPr is None:
                    pPr = OxmlElement("w:pPr")
                    pe.insert(0, pPr)
                for e in list(pPr):
                    pPr.remove(e)
                if ri == 0 and len(trs) > 1:
                    sub(pPr, "w:keepNext")
                sub(pPr, "w:spacing", **{"w:before": "0", "w:after": "0", "w:line": "240", "w:lineRule": "auto"})
                sub(pPr, "w:ind", **{"w:firstLine": "0", "w:left": "0", "w:right": "0"})
                sub(pPr, "w:jc", **{"w:val": "center" if (ri == 0 or is_num) else "left"})
            for r in tc.iter(W + "r"):
                rpr = r.find(W + "rPr")
                if rpr is None:
                    rpr = OxmlElement("w:rPr")
                    r.insert(0, rpr)
                keep = {}
                for tag in ("w:b", "w:i", "w:vertAlign"):
                    e = rpr.find(W + tag)
                    if e is not None:
                        keep[tag] = dict(e.attrib)
                for e in list(rpr):
                    rpr.remove(e)
                rf = OxmlElement("w:rFonts")
                for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
                    rf.set(qn(a), L.FONT)
                rpr.append(rf)
                if ri == 0 and "w:b" not in keep:
                    keep["w:b"] = {}
                va = keep.pop("w:vertAlign", None)
                for tag, at in keep.items():
                    sub(rpr, tag, **at)
                sub(rpr, "w:sz", **{"w:val": "20" if narrow else str(default_pt * 2)})
                if va is not None:
                    sub(rpr, "w:vertAlign", **va)
    return el


def src_key(s):
    s = re.sub(r"^\d+\.\s*", "", s)
    m = re.search(r"(ГОСТ\s?R?\s?[\d.]+(?:-?\d{2,4})?|ОСТ\s?\d\s[\d.]+-?\d+|СП\s?[\d.]+|СНиП\s?[\d.-]+|"
                  r"СН\s?[\d./-]+|СанПиН\s?[\d.]+|НПБ\s?[\d-]+|ГН\s?[\d.-]+|№\s?[\w]+|АП-\d+|"
                  r"ISO\s?\d+|MIL-STD-[\dA-Z]+|DO-\d+[A-Z]?|ICAO|FAA)", s[:110])
    if "Авиационные правила" in s[:40] and "Часть 29" in s[:60]:
        return "АП-29"
    if m:
        k = re.sub(r"\s", "", m.group(1)).rstrip(".")
        return re.sub(r"-(\d{2,4})$", "", k) if k[:2] != "№" else k
    return re.sub(r"[^A-Za-zА-Яа-яЁё]", "", s[:70])[:20].lower()


def docx_blocks(path, chapter, kind):
    src = Document(path)
    body = src.element.body
    out, extra = [], []
    c2 = c3 = c4 = 0
    tno = fno = 0
    mode = "body"
    fig_map = {}

    def refs(s):
        if kind == "bzhd":
            s = re.sub(r"(рисун[а-яё]*\s+)1(?=[^\d])", r"\g<1>%d.1" % chapter, s)
            def tab_rep(m):
                pre = m.string[max(0, m.start() - 40):m.start()]
                if re.search(r"(?:СП|СН|ГОСТ|СанПиН|НПБ)\s?[\d./-]*\s*\($", pre):   # таблица чужого документа
                    return m.group(0)
                return m.group(1) + str(chapter) + "." + m.group(2)
            s = re.sub(r"(таблиц[а-яё]*\s+)(\d{1,2})(?![\d.])(?!\s+(?:приложения|СН|СП)\b)", tab_rep, s)
            s = re.sub(r"((?:формул|систем|уравнен)[а-яё]*\s+)\((\d{1,2})\)", lambda m: "%s(%d.%s)" % (m.group(1), chapter, m.group(2)), s)
            s = re.sub(r"(подраздел[а-яё]*\s+)(\d)\.(\d)", lambda m: m.group(1) + "%d.%s.%s" % (chapter, m.group(2), m.group(3)), s)
            s = s.replace(" - ", " — ")
            s = re.sub(r"(?<![A-Za-zА-Яа-яЁё.\d])(?<!НПБ )(?<!СНиП )(\d+)-(\d)", r"\1–\2", s)
        else:
            s = re.sub(r"\(8\.(\d+)\)", lambda m: "(%d.%s)" % (chapter, m.group(1)), s)

            def fig_rep(m):
                return re.sub(r"8\.(\d+)", lambda mm: "%d.%s" % (chapter, fig_map.get(mm.group(1), mm.group(1))), m.group(0))
            s = re.sub(r"рисун[а-яё]*\s+8\.\d+(\s+и\s+8\.\d+)?", fig_rep, s)
            s = re.sub(r"(?<![\d.])8\.(\d+)", lambda m: "%d.%s" % (chapter, m.group(1)), s)
        return s

    for ch in body.iterchildren():      # заранее: старые номера рисунков -> новые (по порядку подписей)
        if ch.tag == W + "p":
            m = re.match(r"^\s*Рисунок\s+(\d+)\.(\d+)", "".join(t.text or "" for t in ch.iter(W + "t")))
            if m:
                fig_map[m.group(2)] = str(len(fig_map) + 1)
        tag = ch.tag
        if tag == W + "p":
            text = "".join(t.text or "" for t in ch.iter(W + "t")).strip()
            pPr = ch.find(W + "pPr")
            sty = ""
            if pPr is not None and pPr.find(W + "pStyle") is not None:
                sty = pPr.find(W + "pStyle").get(W + "val")
            if sty in ("1", "21", "31"):
                if "Список использованных источников" in text:
                    mode = "sources"
                    continue
                m = re.match(r"^(?:(\d+(?:\.\d+)*)\.?\s+)?(.*)$", text)
                num, title = m.group(1), m.group(2)
                if kind == "bzhd":
                    if sty == "1":
                        c2 += 1
                        c3 = 0
                        out.append(h(2, "%d.%d %s" % (chapter, c2, title)))
                    else:
                        c3 += 1
                        out.append(h(3, "%d.%d.%d %s" % (chapter, c2, c3, title)))
                else:
                    if sty == "1":
                        title = re.sub(r"^ГЛАВА\s+\d+\.?\s*", "", title)
                        out.append(h(1, "%d %s" % (chapter, title)))
                    elif sty == "21":
                        c2 += 1
                        c3 = c4 = 0
                        out.append(h(2, "%d.%d %s" % (chapter, c2, title)))
                    elif num:
                        c3 += 1
                        c4 = 0
                        out.append(h(3, "%d.%d.%d %s" % (chapter, c2, c3, title)))
                    else:
                        c4 += 1
                        out.append(h(3, "%d.%d.%d.%d %s" % (chapter, c2, c3, c4, title)))
                continue
            if mode == "sources":
                if text:
                    if extra and not re.match(r"^\d+\.", text):
                        extra[-1] += " " + text
                    else:
                        extra.append(text)
                continue
            blips = list(ch.iter(A + "blip"))
            if blips and not text:
                rid = blips[0].get(R + "embed")
                WPD = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
                ext = ch.find(".//" + WPD + "extent")
                if ext is None:
                    ext = ch.find(".//" + A + "ext")
                blob = src.part.related_parts[rid].blob
                w_cm = min(16.5, int(ext.get("cx")) / 360000.0)
                out.append(dict(k="img", blob=blob, w=w_cm, h=0, cap=None))
                continue
            if not text:
                continue
            if kind == "bzhd" and text == "БЕЗОПАСНОСТЬ ЖИЗНЕДЕЯТЕЛЬНОСТИ":
                continue
            runs = runs_of(ch)
            new_runs = apply_runs(runs, refs)
            plain = "".join(t for t, _ in new_runs)
            if new_runs and new_runs[0][0].startswith("-") and plain.startswith("- "):
                new_runs[0] = ("–" + new_runs[0][0][1:], new_runs[0][1])
                plain = "".join(t for t, _ in new_runs)
            m = re.match(r"^(Таблица|Рисунок)\s+(\S+)\s*[–—-]\s*(.*)$", plain)
            if m:
                if m.group(1) == "Таблица":
                    tno += 1
                    out.append(dict(k="tcap", text="Таблица %d.%d — %s" % (chapter, tno, m.group(3))))
                else:
                    fno += 1
                    fig_map[m.group(2).split(".")[-1]] = str(fno)
                    cap = "Рисунок %d.%d — %s" % (chapter, fno, m.group(3))
                    if out and out[-1]["k"] == "img" and out[-1].get("cap") is None:
                        out[-1]["cap"] = cap
                    else:
                        AUDIT.append("Подпись рисунка без рисунка: " + cap)
                continue
            if all(f == "" for _, f in new_runs):
                out.append(p(plain))
            else:
                out.append(dict(k="p", runs=new_runs))
        elif tag == W + "tbl":
            grid = [int(g.get(W + "w")) for g in ch.find(W + "tblGrid").findall(W + "gridCol")] \
                if ch.find(W + "tblGrid") is not None else []
            rows = ch.findall(W + "tr")
            if len(grid) == 3 and grid[0] < 1000 and grid[2] < 1000:
                for tr in rows:
                    tcs = tr.findall(W + "tc")
                    om = list(tcs[1].iter(MATH + "oMath"))
                    num = "".join(t.text or "" for t in tcs[2].iter(W + "t")).strip()
                    num = re.sub(r"[()]", "", num)
                    if om:
                        out.append(dict(k="formula", num="%d.%s" % (chapter, num), omml=om[-1]))
                continue
            if len(grid) == 2 and grid[0] > 5 * grid[1]:
                for tr in rows:
                    tcs = tr.findall(W + "tc")
                    if len(tcs) < 2:
                        continue
                    rr = merge([x for pe in tcs[0].findall(W + "p") for x in runs_of(pe)] + [(" ", "")])
                    num = "".join(t.text or "" for t in tcs[1].iter(W + "t")).strip()
                    num = re.sub(r"[()]", "", num).replace("8.", "")
                    if "".join(t for t, _ in rr).strip():
                        out.append(dict(k="formula", num="%d.%s" % (chapter, num), runs=[(t, "i" if f == "" else f + "i") for t, f in rr]))
                continue
            el = norm_table(ch)
            # перенумерация ссылок вида «8.x» уже сделана в тексте; подпись — предыдущий блок
            for t in el.iter(W + "t"):
                if t.text:
                    t.text = refs(t.text)
            if not (out and out[-1]["k"] == "tcap"):
                tno += 1
                out.append(dict(k="tcap", text="Таблица %d.%d" % (chapter, tno)))
                AUDIT.append("%s: таблица без подписи -> %d.%d" % (kind, chapter, tno))
            out.append(dict(k="table", el=el))
    return out, extra


# ───────────────────────── приложение Е ─────────────────────────
def appendix_e():
    out = [h(1, "ПРИЛОЖЕНИЕ Е"),
           dict(k="center", text="Состав сборки, сверка 3D-модели с расчётами и результаты проверки"),
           dict(k="pleft", text="В приложении приведены состав детализированной сборки ИМРУВ.463131.001 по модели Siemens NX "
             "(редакция 16.12.2026), результаты сверки модели с расчётами и проверки сборки (массы, пересечения). "
             "Модель построена скриптом «ИМРУВ_скрипт_деталировки_NX_кандидат.py» в NX 2412; сборка с датчиками "
             "и платами — скриптом «ИМРУВ_датчики_и_платы_NX.py» (96 компонентов, пересечений нет).")]
    md = open(MD_SOSTAV, encoding="utf-8-sig").read().replace("\r\n", "\n")
    rows = md_tables(md)
    rows = [[r[0], r[1], r[2], r[3], r[5]] for r in rows]
    rows[0] = ["Поз.", "Обозначение", "Наименование", "Кол-во", "Материал"]
    out.append(h(2, "Е.1 Состав сборки"))
    out.append(p("Сборка содержит 35 оригинальных деталей и 86 компонентов (таблица Е.1). Положение деталей "
                 "совпадает со сводной моделью агрегата; сборка статическая, в нейтральном положении; наружные "
                 "кольца подшипников 61904 посажены в гнездо корпуса опоры 520 (поз. 14)."))
    out.append(dict(k="tcap", text="Таблица Е.1 — Состав сборки ИМРУВ.463131.001 (редакция 16.12.2026)"))
    out.append(dict(k="table", rows=rows, widths=[1.0, 4.0, 6.6, 1.2, 3.7]))
    out.append(h(2, "Е.2 Сверка модели с расчётами"))
    out.append(p("Эталоны сверки: «Контрольный пересчёт и единые данные» (06.12.2026), отчёт «Детальная проработка "
                 "узла» (07.12.2026), пояснительная записка (06.12.2026). Результаты — в таблице Е.2."))
    out.append(dict(k="tcap", text="Таблица Е.2 — Кинематика и упругие элементы: расчёт и модель"))
    out.append(dict(k="table", rows=[["Величина", "Расчёт", "Модель NX", "Вывод"]] + [
        ["Осадка пакета при тангаже 22°, мм", "11,73 (отчёт 07.12) / 18,4 (ед. данные 06.12)", "11,68", "отчёт — сходится; единые данные устарели (плоская плита)"],
        ["Осадка пакета при крене 20°, мм", "10,36 / 15,5", "10,32", "отчёт — сходится"],
        ["Пружина пакета основная", "34×3,2; n = 6,3; L₀ = 49 мм; c₁ = 4,23 Н/мм", "34×3,2; n = 6,3; L₀ = 49 мм; установочная 46,9 мм", "сходится"],
        ["Пружина пакета резервная", "24×2,2; n = 6,5; L₀ = 41 мм; c₂ = 2,61 Н/мм", "24×2,2; n = 6,5; L₀ = 41 мм; установочная 38,9 мм", "сходится"],
        ["Жёсткость пакета c_Σ, Н/мм", "6,83", "4,23 + 2,61 = 6,84", "сходится"],
        ["Пружина рыскания", "кручения Ø14×Ø2,0 (отчёт 07.12)", "сжатия 14×1,6; n = 3,9; L = 14 мм; на пинах (поз. 18, 52, 53)", "схема переделана; момент 0,42 Н·м сохранён (раздел 7.8.2)"],
        ["Площадки плунжера 1200", "R = 32,4 мм; 45/135/225/315°", "R = 32,4 мм; z = 73,9 мм; Ø18×Ø10", "сходится"],
        ["Подшипники", "608 (4 шт.), 61904 (2 шт.)", "Ø8×Ø22×7 и Ø20×Ø37×9", "сходится"],
    ]))
    out.append(p("По модели выполнен расчёт масс тел по плотностям материалов (таблица Е.3). Масса детализированной "
                 "механики составила 3,36 кг при норме технического задания не более 3,0 кг; по решению автора норма "
                 "не пересматривается, превышение фиксируется как факт модели (подшипники и крепёж смоделированы "
                 "сплошными телами, что даёт около +0,10 кг к каталожным массам)."))
    out.append(dict(k="tcap", text="Таблица Е.3 — Масса агрегата по источникам"))
    out.append(dict(k="table", rows=[["Источник", "Масса, кг", "Примечание"],
                                     ["Единые данные (06.12.2026)", "2,80", "плоская плита, без корпуса опоры 520"],
                                     ["Отчёт «Детальная проработка узла» (07.12.2026)", "2,87", "полный альбом из 51 позиции"],
                                     ["Норма ТЗ", "3,00", "не более"],
                                     ["Модель NX, редакция 16.12.2026 (35 деталей, 86 компонентов, бобышки упоров)", "3,36", "+12 % к норме"]]))
    out.append(h(2, "Е.3 Проверка сборки"))
    out.append(p("Проверка пересечений выполнена для 256 пар тел с перекрывающимися габаритными параллелепипедами: "
                 "пересечений нет (порог 0,01 мм). Крепёж (поз. 36–45) и узел скобы (поз. 24, 25, 28) в проверке "
                 "исключены. В сборке с датчиками и платами (96 компонентов) пересечений также нет. Замечания "
                 "предыдущей проверки кинематики (зазоры пин — упор 0,26…1,83 мм, зазор площадка — кольцо 16,8 мм "
                 "в комбинированном положении) к новой схеме узла рыскания не адаптированы и подлежат перепроверке "
                 "при следующей итерации модели."))
    out.append(p("Открытые вопросы: переоформление альбома чертежей ЕСКД под редакцию 16.12.2026 (действующий альбом "
                 "от 07.12.2026 — старая схема); адаптация зазорных проверок кинематики под пиновую схему узла рыскания."))
    return out


# ───────────────────────── сборка модели документа ─────────────────────────
def build_model():
    U = {}
    U["referat"] = pdf_unit("referat")
    U["referat"] = [h(1, "РЕФЕРАТ")] + U["referat"][1:]
    for x in U["referat"]:
        if x["k"] == "p" and "В разделе безопасности жизнедеятельности" in x["text"]:
            x["text"] = BZHD_SUM
    for name in ("vvedenie", "ch1", "ch2", "ch3", "ch4", "ch5", "ch6", "ch8"):
        U[name] = pdf_unit(name)
    U["zakl"] = pdf_unit("zakl")
    for x in U["zakl"]:
        if x["k"] == "p" and "В разделе безопасности жизнедеятельности" in x["text"]:
            x["text"] = BZHD_SUM
    U["sources"] = sources_pdf()
    ad = pdf_unit("appAD")
    fixed = []
    for x in ad:
        if x["k"] == "h" and x["text"][:2] == "Д.":
            x["lvl"] = len(x["text"].split()[0].split("."))
        fixed.append(x)
    # разрезка А–Г / Д
    cut = next(i for i, b in enumerate(fixed) if b["k"] == "h" and b["text"] == "ПРИЛОЖЕНИЕ Д")
    U["appAD1"] = fixed[:cut]
    U["appD"] = fixed[cut:]
    U["appZHIK"] = pdf_unit("appZHIK")
    for key in ("appAD1", "appD", "appZHIK"):
        out, title_pending = [], None
        for b in U[key]:
            if b["k"] == "h" and b["lvl"] == 1:
                out.append(b)
                title_pending = True
                continue
            if title_pending and b["k"] == "p" and len(b["text"]) < 150 and not b["text"].startswith("В настоящем"):
                out.append(dict(k="center", text=b["text"]))
            else:
                out.append(b)
            title_pending = False
        U[key] = out
    # пояснение в 6.5 о переходе к площадкам плунжера
    ch6 = U["ch6"]
    note = p("В детализированной конструкции (раздел 7.4) тот же принцип реализован иначе: рабочая поверхность "
             "плиты выполнена в виде бегового кольца, а профильные площадки 1200 вынесены на плунжер "
             "(R = 32,4 мм), что сохраняет трёхучастковый характерный вид характеристики при меньшей "
             "осадке пакета (11,73 мм по тангажу и 10,36 мм по крену на полном ходе) и усилиях 3 → 13,3 → 34,9 Н "
             "по тангажу и 29,7 Н по крену. Значения главы 6 и приложения Д относятся к теоретической модели "
             "профиля плиты, значения раздела 7 — к детализированной модели.")
    U["ch6"] = ch6 + [note]
    U["ch7"] = ch7_blocks()
    # новые разделы 16.12 (проработка вопросов управления): 2.3 и 8.7–8.9, дополнение 8.5
    add_new_sections(U)
    bz, bz_src = docx_blocks(SRC_BZHD, 9, "bzhd")
    U["ch9"] = [h(1, "9 БЕЗОПАСНОСТЬ ЖИЗНЕДЕЯТЕЛЬНОСТИ")] + bz
    ec, ec_src = docx_blocks(SRC_ECON, 10, "econ")
    U["ch10"] = ec
    U["appE"] = appendix_e()
    # единый список источников
    allsrc = [x["text"] for x in U["sources"]]
    seen, merged = set(), []
    for s in allsrc + bz_src + ec_src:
        k = src_key(s)
        if k in seen:
            AUDIT.append("Дубль источника: %s" % s[:60])
            continue
        seen.add(k)
        merged.append(s)
    merged = merged + [
        "Таратонов, И. А. Эргономическая экспертиза многоканальных и штатных органов управления "
        "вертолётом на стенде полунатурного моделирования // Известия ТулГУ. Технические науки. "
        "2019. Вып. 2. С. 193–202.",
        "Вайнпресс, Я. И. Вертолётные системы управления (объединённые и боковые органы "
        "управления; полунатурная отработка). МВЗ им. М. Л. Миля — по открытым публикациям.",
    ]
    U["sources"] = [p("%d. %s" % (i + 1, re.sub(r"^\d+\.\s*", "", s))) for i, s in enumerate(merged)]
    exact_audit()
    return U


# ───────────────────────── новые разделы 16.12.2026 ─────────────────────────
def add_new_sections(U):
    """2.3 — отечественные работы и аналоги; 8.7–8.9 — ОШ/газ, триммирование,
    кнопки и маршруты сигналов; дополнение 8.5 — методика Таратонова."""
    ch2_ins = [
        h(2, "2.3 Отечественные работы и реализованные аналоги"),
        p("Отечественная база по многоканальным органам управления существует: на стенде "
          "полунатурного моделирования АО «Национальный центр вертолётостроения» (НЦВ) "
          "выполнена эргономическая экспертиза многоканального органа управления (МОУ) "
          "с интеграцией четырёх осей в одну рукоятку — 174 эксперимента (64 со штатными "
          "органами, 110 с МОУ) по режимам взлёта, зависания, горизонтального полёта, "
          "виражей с кренами 15° и 30°, посадки [И.А. Таратонов, Известия ТулГУ, 2019]. "
          "Исследования объединённых и боковых органов управления и систем управления "
          "вертолётов велись также Я.И. Вайнпрессом (МВЗ им. М.Л. Миля) на полунатурных "
          "стендах и летающих лабораториях (по открытым публикациям)."),
        p("Мировой опыт: серийные вертолёты с полностью ЭДСУ и боковыми ручками — NH90 "
          "(боковая циклическая ручка на консоли), Bell 525 Relentless (рукоятки с "
          "активными загрузками и интегрированными панелями), Airbus H160 (ручка с "
          "джойстиком); AW139/AW169/AW189 — опция боковой ручки. Ближайший аналог — "
          "Skyryse One (модификация Sikorsky S-76): единая многоосевая ручка со скобой "
          "общего шага под большим пальцем в полностью ЭДСУ, серийная лётная эксплуатация. "
          "Таким образом, конструкция ИМРУВ продолжает проверенное направление, а не "
          "предлагает непроверенную схему."),
    ]
    ch2 = U["ch2"]
    i23 = max(i for i, b in enumerate(ch2) if b["k"] == "h" and b["text"].startswith("2.2"))
    j = i23 + 1
    while j < len(ch2) and ch2[j]["k"] in ("p", "center", "table", "tcap"):
        j += 1
    U["ch2"] = ch2[:j] + ch2_ins + ch2[j:]

    ch8_ins = [
        h(2, "8.7 Логика канала общего шага и электронная коррекция газа"),
        p("Общий шаг реализован скобой под большим пальцем (ход ±12 мм, усилие 2–20 Н, "
          "фрикционный фиксатор). В ЭДСУ механическая связь с несущим винтом отсутствует, "
          "поэтому скоба — командный орган скорости изменения шага: датчик AS5048A измеряет "
          "положение скобы с частотой 2 кГц, вычислитель ИМРУВ преобразует отклонение скобы "
          "в командную скорость dφ/dt = k·δ, интегратор КАУ-165М накапливает целевое значение "
          "шага. При снятии пальца скоба возвращается пружиной в нейтраль, скорость обнуляется, "
          "накопленное значение сохраняется (электронная память; механический фиксатор — "
          "резервный способ удержания). Увеличение шага — толчок скобы вперёд (от пилота), "
          "уменьшение — на себя; полный ход винта — за 3–4 с."),
        p("Классическая механическая «подкрутка газа» (коррекционная муфта РОШ) не нужна: "
          "двигатели ВК-650В с электронным регулятором удерживают обороты несущего винта "
          "(governor), а упреждающую топливную добавку при быстром движении шага выполняет "
          "электронный сопрягающий контур (correlator) КАУ-165М по производной сигнала скобы. "
          "Ручная коррекция газа — аварийный резерв кнопками «газ ±» на пульте консоли, "
          "не на органе постоянного управления. Электронные лимиты шага («земля/полёт») "
          "заменяют механический стоппер РОШ."),
        h(2, "8.8 Триммирование каналов"),
        p("Каналы делятся на два типа. Каналы «с нейтралью» (тангаж, крен — пружинный пакет; "
          "рыскание — пины-пружины) всегда возвращаются в физический нуль, поэтому "
          "классическое механическое триммирование заменено электронным: нулевые положения "
          "датчиков перезапоминаются в КАУ (аналог I-канала автопилота выполняет постоянные "
          "компенсации), ручная подстройка — четырёхпозиционным переключателем на рукоятке "
          "(«подруливание» нулём) и кнопкой сброса нулей в геометрическую нейтраль. "
          "Канал «с памятью» (общий шаг) триммируется механическим фиксатором скобы и "
          "электронной памятью значения в КАУ. При отказе электроники триммирования "
          "пружинная центровка физически возвращает рукоятку в нейтраль — управление не "
          "«залипает», что соответствует АП-29 §29.143(c)."),
        h(2, "8.9 Размещение органов на рукоятке и маршруты сигналов"),
        p("На рукоятку переносятся только функции постоянного использования; большой палец "
          "занят скобой. Раскладка: триггер радиосвязи (PTT) — передняя грань под указательным "
          "пальцем; четырёхпозиционный переключатель триммирования — правая боковая грань; "
          "кнопка сброса нулей — левая боковая грань (под мизинец); две программируемые кнопки "
          "(режимы автопилота, обзор МФИ) — задняя грань. Коррекция газа и переключатель "
          "«земля/полёт» — пульт на консоли рядом с основанием. Все органы различаются "
          "гранью и формой (слепое опознание), критичные — с тактильным кодированием."),
        dict(k="tcap", text="Таблица 8.5 — Маршруты сигналов ИМРУВ"),
        dict(k="table", rows=[
            ["Сигнал", "Путь", "Потребитель", "Назначение"],
            ["Углы тангажа, крена", "A1335 → SPI → STM32 → CAN FD", "КАУ-165М", "команды циклического управления"],
            ["Угол рыскания", "AS5048A → STM32 → CAN FD", "КАУ-165М", "путевое управление"],
            ["Положение скобы (ОШ)", "AS5048A → STM32 → CAN FD", "КАУ-165М, EEC двигателей", "скорость общего шага; correlator газа"],
            ["Обороты и параметры двигателей", "EEC ВК-650В → CAN/ARINC → КАУ", "МФИ, автозащита", "контроль режима Nр"],
            ["Режимы КАУ/АП, нули триммирования", "КАУ-165М → CAN FD", "ИМРУВ, МФИ", "индикация, приоритеты"],
            ["Сигнал отказа датчиков", "STM32 (самодиагностика) → CAN FD", "КАУ, EEC, МФИ", "последнее достоверное значение, резерв"],
            ["Приоритет двух ИМРУВ", "вычислители → CAN FD", "КАУ", "суммирование, конфликт (АП-29 §29.395)"],
            ["Питание 28 В (2 шины)", "бортсеть → DC/DC 5/3,3 В", "ИМРУВ", "резервированное питание"],
        ]),
    ]
    ch8 = U["ch8"]
    i86 = max(i for i, b in enumerate(ch8) if b["k"] == "h" and b["text"].startswith("8.6"))
    j = i86 + 1
    while j < len(ch8) and ch8[j]["k"] in ("p", "center", "table", "tcap"):
        j += 1
    U["ch8"] = ch8[:j] + ch8_ins + ch8[j:]
    # дополнение 8.5 — методика Таратонова
    t_pp = p("Методическая база проверки — отечественная полунатурная эргономическая "
             "экспертиза (И.А. Таратонов, Известия ТулГУ, 2019): на стенде полунатурного "
             "моделирования выполнено 174 эксперимента (64 со штатными органами, 110 с "
             "многоканальной ручкой) по режимам взлёта, зависания, горизонтального полёта, "
             "виражей с кренами 15° и 30° и посадки. Метрики: СКО удержания крена, тангажа, "
             "курса, скорости и высоты; загрузка внимания методом дополнительной задачи "
             "(аппаратура «Физиолог») и по направлению взгляда; нервно-эмоциональное "
             "напряжение — прирост ЧСС по суточной ЭКГ («АННА ФЛЭШ 2000»); экспертная "
             "анкета лётного состава. Результат: точность и загрузка внимания с "
             "многоканальной ручкой не хуже штатных органов (напр., вираж 30°: тангаж "
             "0,58–0,97° против 1,36–1,72°), прирост ЧСС ниже во всех режимах (посадка "
             "6,6 % против 15,5 %); замечания летчиков относились к механике стенда и "
             "учтены в конструкции ИМРУВ (ходы и упоры каналов, зона страгивания 3 Н, "
             "демпфер). Настоящая программа проверки повторяет методику на макете ИМРУВ.")
    ch8 = U["ch8"]
    i85 = max(i for i, b in enumerate(ch8) if b["k"] == "h" and b["text"].startswith("8.5"))
    j = i85 + 1
    while j < len(ch8) and ch8[j]["k"] in ("p", "center"):
        j += 1
    U["ch8"] = ch8[:j] + [t_pp] + ch8[j:]
    # сборка снова в порядок номеров таблиц: таблица 8.5 вставлена после существующих 8.1–8.4
    for b in U["ch8"]:
        if b["k"] == "table" and "rows" in b and b["rows"] and b["rows"][0][:3] == ["Сигнал", "Путь", "Потребитель", "Назначение"]:
            pass
    AUDIT.append("вставлены разделы: 2.3, 8.7–8.9, таблица 8.5, дополнение 8.5 (Таратонов)")


# ───────────────────────── отрисовка ─────────────────────────
THEME = ("«Исследование и обоснование эргономических параметров и конструкции интегральной "
         "многоосевой ручки управления вертолётом ИМРУВ для Ка-226Т»")


def title_page(doc, subtitle=None):
    def line(text, bold=False, before=0, after=0, size=14):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        r = p.add_run(text)
        r.font.name = L.FONT
        r.font.size = Pt(size)
        r.bold = bold
        return p
    line("МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РОССИЙСКОЙ ФЕДЕРАЦИИ", size=12)
    line("МОСКОВСКИЙ АВИАЦИОННЫЙ ИНСТИТУТ", size=12)
    line("(НАЦИОНАЛЬНЫЙ ИССЛЕДОВАТЕЛЬСКИЙ УНИВЕРСИТЕТ)", size=12)
    line("Факультет аэрокосмических систем", size=12)
    line("Кафедра проектирования авиационных систем", size=12)
    for _ in range(4):
        line("")
    line("ПОЯСНИТЕЛЬНАЯ ЗАПИСКА", bold=True, before=12, after=6)
    line("к выпускной квалификационной работе")
    line("на тему:")
    line(THEME, bold=True, before=6, after=6)
    if subtitle:
        line(subtitle, before=12)
    for _ in range(3):
        line("")
    line("Выполнил: студент группы ____________ Бизяев В.А.")
    line("")
    line("Руководитель: ______________________________")
    for _ in range(3):
        line("")
    line("Москва, 2026", before=12)


def render(doc, blocks):
    for b in blocks:
        k = b["k"]
        if k == "h":
            L.heading(doc, b["text"], b["lvl"])
        elif k == "p":
            if b.get("runs"):
                pp = doc.add_paragraph()
                for t, f in b["runs"]:
                    r = pp.add_run(t)
                    L._fonts(r, None, True if "b" in f else None, True if "i" in f else None)
                    if "sub" in f:
                        r.font.subscript = True
                    if "sup" in f:
                        r.font.superscript = True
            else:
                L.para(doc, b["text"])
        elif k in ("center", "pleft"):
            L.para(doc, b["text"], align=WD_ALIGN_PARAGRAPH.CENTER if k == "center" else WD_ALIGN_PARAGRAPH.LEFT,
                   first=0 if k == "center" else None)
        elif k == "tcap":
            L.table_caption(doc, b["text"])
        elif k == "fcap":
            L.para(doc, b["text"], style="Caption", align=WD_ALIGN_PARAGRAPH.CENTER)
        if k == "table":
            if "el" in b:
                doc.element.body.insert_element_before(copy.deepcopy(b["el"]), "w:sectPr")
            else:
                L.add_table(doc, b["rows"], widths=b.get("widths"))
            L.blank(doc)
        elif k == "img":
            if "blob" in b:
                path = io.BytesIO(b["blob"])
                width = b["w"]
                pp = doc.add_paragraph()
                pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pp.paragraph_format.first_line_indent = Cm(0)
                pp.paragraph_format.line_spacing = 1.0
                pp.paragraph_format.keep_with_next = True
                pp.add_run().add_picture(path, width=Cm(width))
                if b.get("cap"):
                    L.para(doc, b["cap"], style="Caption", align=WD_ALIGN_PARAGRAPH.CENTER)
            else:
                cap = b.get("cap")
                fig_p = L.add_figure(doc, b["path"], width_cm=min(b["w"], 16.5))
                fig_p.paragraph_format.keep_with_next = True
                if cap:
                    L.para(doc, cap, style="Caption", align=WD_ALIGN_PARAGRAPH.CENTER)
        elif k == "formula":
            L.formula(doc, b.get("text"), b.get("num"), runs=b.get("runs"), omml=b.get("omml"))
    return doc


SPLIT = [
    ("00_Реферат_Введение", "РЕФЕРАТ, ВВЕДЕНИЕ", ["referat", "vvedenie"]),
    ("01_Глава_1_Объект_исследования", "1 Объект исследования и постановка задачи", ["ch1"]),
    ("02_Глава_2_Анализ_решений", "2 Анализ существующих решений и патентный поиск", ["ch2"]),
    ("03_Глава_3_Нормативная_база", "3 Нормативная база, антропометрия и геометрия кабины", ["ch3"]),
    ("04_Глава_4_Размещение", "4 Исследование размещения ИМРУВ в кабине", ["ch4"]),
    ("05_Глава_5_Эргономические_параметры", "5 Эргономические параметры и методика их выбора", ["ch5"]),
    ("06_Глава_6_Механизм_загрузки", "6 Механизм загрузки и выбор профиля опорной плиты", ["ch6"]),
    ("07_Глава_7_Агрегат", "7 Конструкторская проработка агрегата", ["ch7"]),
    ("08_Глава_8_Алгоритмы", "8 Алгоритмическое обеспечение и оценка эффективности", ["ch8"]),
    ("09_Глава_9_БЖД", "9 Безопасность жизнедеятельности", ["ch9"]),
    ("10_Глава_10_Экономика", "10 Экономические характеристики вертолёта", ["ch10"]),
    ("11_Заключение", "ЗАКЛЮЧЕНИЕ", ["zakl"]),
    ("12_Список_источников", "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ", ["sources"]),
    ("13_Приложения_А_Б_В_Г", "ПРИЛОЖЕНИЯ А, Б, В, Г", ["appAD1"]),
    ("14_Приложение_Д", "ПРИЛОЖЕНИЕ Д", ["appD"]),
    ("15_Приложение_Е", "ПРИЛОЖЕНИЕ Е", ["appE"]),
    ("16_Приложения_Ж_И_К", "ПРИЛОЖЕНИЯ Ж, И, К", ["appZHIK"]),
]
ORDER = ["referat", "toc", "vvedenie", "ch1", "ch2", "ch3", "ch4", "ch5", "ch6", "ch7", "ch8", "ch9", "ch10",
         "zakl", "sources", "appAD1", "appD", "appE", "appZHIK"]


def main():
    U = build_model()
    only = sys.argv[1] if len(sys.argv) > 1 else None
    out_all = os.path.join(HERE, "out")
    os.makedirs(out_all, exist_ok=True)
    rep = []
    for name, sub, keys in SPLIT:
        if only and only not in name:
            continue
        doc = L.new_doc(title="Пояснительная записка ВКР ИМРУВ")
        title_page(doc, "Выписка: " + (sub[0] + sub[1:].lower() if sub.isupper() else sub))
        for key in keys:
            render(doc, U[key])
        path = os.path.join(out_all, "ВКР_ИМРУВ_" + name + ".docx")
        doc.save(path)
        rep.append("%s: %d блоков" % (name, sum(len(U[k]) for k in keys)))
    if not only:
        doc = L.new_doc(title="Пояснительная записка ВКР ИМРУВ")
        title_page(doc)
        for key in ORDER:
            if key == "toc":
                L.toc(doc)
                continue
            render(doc, U[key])
        path = os.path.join(out_all, "ВКР_ИМРУВ_Ка-226Т_ПЗ.docx")
        doc.save(path)
        rep.append("ИТОГО: %d блоков" % sum(len(U[k]) for k in ORDER if k in U))
    # аудит подписей и ссылок
    caps, nums = [], []
    for key in ORDER:
        if key not in U:
            continue
        for b in U[key]:
            t = b.get("text", "")
            if b["k"] == "tcap":
                caps.append(t)
            if b["k"] == "formula":
                nums.append(b.get("num"))
    open(os.path.join(HERE, "build_audit.txt"), "w", encoding="utf-8").write(
        "\n".join(rep + ["== AUDIT"] + AUDIT + ["== CAPTIONS"] + caps + ["== FORMULAS"] + [str(n) for n in nums]))
    print("\n".join(rep))


if __name__ == "__main__":
    main()
