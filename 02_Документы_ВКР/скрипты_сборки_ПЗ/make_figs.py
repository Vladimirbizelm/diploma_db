# -*- coding: utf-8 -*-
"""Перегенерация рисунков ПЗ под модель ред. 16.12.2026.

1) Кропы нового сборочного чертежа (drawings16b) → приложения А, Б, Ж, И;
2) лист спецификации ЕСКД (35 позиций) → Ж.4;
3) графики характеристик загрузки по данным детализированной модели → К.1, К.2.
Запуск из рабочей папки build_pz2: zcode-python -X utf8 make_figs.py
Файлы-приёмники — figs/fig_XXX.png, которые читает build_pz2 (перекрытие старых)."""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
SB = r"C:\Users\vlmbi\AppData\Local\Temp\imruv_def\drawings16b\v-1.png"
FIGS = os.path.join(HERE, "figs")

sheet = Image.open(SB)
W, H = sheet.size


def crop(box, out, pad=8):
    x0, y0, x1, y1 = [int(v) for v in box]
    im = sheet.crop((x0, y0, x1, y1))
    bg = Image.new("RGB", (im.width + 2 * pad, im.height + 2 * pad), "white")
    bg.paste(im, (pad, pad))
    path = os.path.join(FIGS, out)
    bg.save(path)
    print(out, bg.size)


# ── кропы листа СБ (доли листа) ────────────────────────────────────────────
FRONT = (0.115, 0.010, 0.415, 0.560)     # главный вид (рукоятка + корпус)
SEC = (0.435, 0.150, 0.680, 0.570)       # разрез А–А
TOP = (0.140, 0.585, 0.430, 0.960)       # вид сверху (план)
ISO = (0.690, 0.055, 0.985, 0.500)       # изометрия

crop([FRONT[i] * (W, H)[i % 2] for i in range(4)], "fig_091_00.png")   # А.1 общий вид
crop([SEC[i] * (W, H)[i % 2] for i in range(4)], "fig_092_00.png")     # Б.1 механизм загрузки
crop([FRONT[i] * (W, H)[i % 2] for i in range(4)], "fig_138_00.png")   # Ж.1 общий вид
crop([SEC[i] * (W, H)[i % 2] for i in range(4)], "fig_139_00.png")     # Ж.2 разрез А–А
crop([TOP[i] * (W, H)[i % 2] for i in range(4)], "fig_140_00.png")     # Ж.3 вид сверху
crop([ISO[i] * (W, H)[i % 2] for i in range(4)], "fig_141_00.png")     # И.1 изометрия
crop([FRONT[i] * (W, H)[i % 2] for i in range(4)], "fig_142_00.png")   # И.2 вид спереди
crop([SEC[i] * (W, H)[i % 2] for i in range(4)], "fig_143_00.png")     # И.3 разрез А–А
crop([TOP[i] * (W, H)[i % 2] for i in range(4)], "fig_144_00.png")     # И.4 вид сверху

# ── лист спецификации ЕСКД (Ж.4) ──────────────────────────────────────────
ROWS = [
    ("01", "ИМРУВ.463131.001.001", "Корпус 330", "1", "АМг6М-2,0"),
    ("02", "ИМРУВ.463131.001.002", "Фланец", "1", "АК6 Т1"),
    ("03", "ИМРУВ.463131.001.003", "Крышка корпуса с бобышками упоров крена и тангажа", "1", "АК6 Т1"),
    ("04", "ИМРУВ.463131.001.004", "Стакан пружин опорный", "1", "АК6 Т1"),
    ("05", "ИМРУВ.463131.001.005", "Втулка направляющая плунжера", "1", "БрАЖ9-4"),
    ("06", "ИМРУВ.463131.001.006", "Шпонка 4×4×16 ГОСТ 24071-97", "2", "Сталь 45"),
    ("07", "ИМРУВ.463131.001.007", "Плунжер 562 с пластиной 570 и площадками 1200", "1", "30ХГСА"),
    ("08", "ИМРУВ.463131.001.008", "Плита приведения в действие 540", "1", "АК6 Т1"),
    ("09", "ИМРУВ.463131.001.009", "Кольцо беговое плиты 540", "1", "ШХ15"),
    ("10", "ИМРУВ.463131.001.010", "Пружина пакета основная", "1", "60С2А-ХН"),
    ("11", "ИМРУВ.463131.001.011", "Пружина пакета резервная", "1", "60С2А-ХН"),
    ("12", "ИМРУВ.463131.001.012", "Рама кардана 610", "1", "АК6 Т1"),
    ("14", "ИМРУВ.463131.001.014", "Корпус опоры 520 (гнездо 61904)", "1", "30ХГСА"),
    ("15", "ИМРУВ.463131.001.015", "Вал 320 с упорами рыскания", "1", "30ХГСА"),
    ("16", "ИМРУВ.463131.001.016", "Поводок рыскания", "1", "30ХГСА"),
    ("17", "ИМРУВ.463131.001.017", "Стойка пружин рыскания", "1", "АК6 Т1"),
    ("18", "ИМРУВ.463131.001.018", "Пружина рыскания (сжатия) 14×1,6", "2", "60С2А-ХН"),
    ("24", "ИМРУВ.463131.001.024", "Рукоятка 310 со стволом", "1", "АК6 Т1"),
    ("25", "ИМРУВ.463131.001.025", "Скоба общего шага (рычаг)", "1", "30ХГСА"),
    ("28", "ИМРУВ.463131.001.028", "Пружина скобы", "1", "60С2А-ХН"),
    ("29", "ИМРУВ.463131.001.029", "Подушечка скобы", "1", "ТПЭ 50 ед."),
    ("30", "—", "Подшипник 608 ГОСТ 8338-75", "4", "—"),
    ("31", "—", "Подшипник 61904 ГОСТ 8338-75", "2", "—"),
    ("32", "—", "Винт М8×1×20.45Н ГОСТ 11074-93 (упорный, тангаж)", "2", "—"),
    ("33", "—", "Винт М8×1×25.45Н ГОСТ 11074-93 (упорный, крен)", "4", "—"),
    ("36", "—", "Винт М4×10 ГОСТ 11738-84", "12", "—"),
    ("37", "—", "Винт М3×8 ГОСТ 11738-84", "16", "—"),
    ("38", "—", "Винт М2,5×8 ГОСТ 11738-84", "6", "—"),
    ("41", "—", "Болт М6×16 ГОСТ 7805-70", "4", "—"),
    ("43", "—", "Штифт 4m6×36 ГОСТ 3128-70", "2", "—"),
    ("44", "—", "Штифт 3m6×26 ГОСТ 3128-70", "1", "—"),
    ("45", "—", "Штифт 2m6×10 ГОСТ 3128-70", "6", "—"),
    ("52", "ИМРУВ.463131.001.052", "Кронштейн пина рыскания", "2", "АК6 Т1"),
    ("53", "ИМРУВ.463131.001.053", "Пин-плунжер рыскания", "2", "30ХГСА"),
    ("54", "ИМРУВ.463131.001.054", "Стакан верхний телескопический", "1", "АК6 Т1"),
]


def spec_sheet():
    """Лист спецификации (формат А4 вертикальный, рамка по ЕСКД, 35 строк)."""
    mm = 11.9  # px на мм при 300 dpi ≈ 11.81; для 100 dpi ≈ 3.94
    dpi = 3.937 * 2  # ~200 dpi
    w, h = int(210 * dpi), int(297 * dpi)
    im = Image.new("RGB", (w, h), "white")
    dr = ImageDraw.Draw(im)
    m = 5 * dpi          # поле 5 мм справа/снизу/верх, 20 слева
    lm = 20 * dpi
    dr.rectangle([lm, m, w - m, h - m], outline="black", width=2)
    try:
        f = ImageFont.truetype("C:\\Windows\\Fonts\\times.ttf", int(3.5 * dpi))
        fb = ImageFont.truetype("C:\\Windows\\Fonts\\timesbd.ttf", int(3.5 * dpi))
    except OSError:
        f = ImageFont.load_default()
        fb = f
    cw = [int(v * dpi) for v in (15, 60, 80, 10, 20)]  # Поз|Обознач|Наименование|Кол|Материал? (упрощённо)
    x0 = lm
    y0 = m + 12 * dpi
    rh = 6.5 * dpi
    heads = ("Форм", "Зона", "Поз.", "Обозначение", "Наименование", "Кол.", "Прим.")
    hw = [int(v * dpi) for v in (0, 0, 15, 58, 102, 10, 0)]
    tw = sum(hw)
    # заголовок таблицы
    y = y0
    x = x0
    for hh, ww in zip(heads, hw):
        if ww:
            dr.rectangle([x, y, x + ww, y + rh], outline="black", width=1)
            dr.text((x + 2 * dpi, y + 1.5 * dpi), hh, font=fb, fill="black")
            x += ww
    y += rh
    for pos, den, nam, kol, _mat in ROWS:
        vals = (pos, den, nam, kol)
        xx = [x0, hw[2], hw[2] + hw[3], hw[2] + hw[3] + hw[4]]
        for i, (v, ww) in enumerate(zip(vals, hw[2:])):
            dr.rectangle([xx[i], y, xx[i] + ww, y + rh], outline="black", width=1)
            dr.text((xx[i] + 2 * dpi, y + 1.5 * dpi), v, font=f, fill="black")
        y += rh
    # основная надпись (упрощённая, форма 2а — низ листа)
    yb = h - m - 15 * dpi
    dr.rectangle([lm, yb, lm + 190 * dpi, yb + 15 * dpi], outline="black", width=2)
    dr.line([lm, yb + 7.5 * dpi, lm + 190 * dpi, yb + 7.5 * dpi], fill="black", width=1)
    dr.text((lm + 3 * dpi, yb + 2 * dpi), "ИМРУВ.463131.001", font=fb, fill="black")
    dr.text((lm + 3 * dpi, yb + 9 * dpi), "Спецификация", font=f, fill="black")
    dr.text((lm + 100 * dpi, yb + 2 * dpi), "Лит.", font=f, fill="black")
    dr.text((lm + 155 * dpi, yb + 2 * dpi), "Лист 1", font=f, fill="black")
    dr.text((lm + 155 * dpi, yb + 9 * dpi), "Листов 1", font=f, fill="black")
    path = os.path.join(FIGS, "fig_140_01.png")
    im.save(path)
    print("spec", im.size)


# ── графики К.1/К.2 (matplotlib, актуальные данные) ───────────────────────
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def k1():
    fig, ax = plt.subplots(figsize=(6.2, 4.2), dpi=200)
    a1 = np.linspace(0, 11, 60)
    a2 = np.linspace(11, 22, 60)
    f1 = 3 + (13.3 - 3) / 11 * a1
    f2 = 13.3 + (34.9 - 13.3) * ((a2 - 11) / 11) ** 1.6
    at = np.concatenate([a1, a2])
    ft = np.concatenate([f1, f2])
    a3 = np.linspace(11, 20, 60)
    fr = 13.3 + (29.7 - 13.3) * ((a3 - 11) / 9) ** 1.6
    ax.plot(at, ft, lw=1.8, label="Тангаж (до ±22°)")
    ax.plot(a3, fr, lw=1.8, ls="--", label="Крен (до ±20°)")
    ax.axhline(15, color="grey", lw=0.9, ls=":")
    ax.text(0.4, 15.5, "15 Н (ГОСТ 21753-76, длительно)", fontsize=7, color="grey")
    ax.axhline(35, color="grey", lw=0.9, ls=":")
    ax.text(0.4, 35.5, "35 Н (MIL-STD-1472G, у упора)", fontsize=7, color="grey")
    for ptx, pty, lbl in ((11, 13.3, "13,3 Н при ±11°"), (22, 34.9, "34,9 Н"), (20, 29.7, "29,7 Н")):
        ax.plot([ptx], [pty], "ko", ms=3)
        ax.annotate(lbl, (ptx, pty), textcoords="offset points", xytext=(-6, 6), fontsize=7, ha="right")
    ax.set_xlabel("Угол отклонения рукоятки α, град")
    ax.set_ylabel("Усилие на рукоятке F, Н")
    ax.set_xlim(0, 23)
    ax.set_ylim(0, 40)
    ax.grid(True, lw=0.4, alpha=0.5)
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "fig_147_00.png"))
    plt.close(fig)
    print("k1 ok")


def k2():
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.2), dpi=200)
    # а) сечение: беговое кольцо + площадка плунжера (купол R 32,4)
    ax = axes[0]
    rr = 32.4
    xs = np.linspace(-16, 16, 200)
    prof = rr - np.sqrt(np.clip(rr ** 2 - xs ** 2, 0, None))       # купол радиусом 32,4
    ax.plot([-21, -16], [0, 0], color="k", lw=1.4)
    ax.plot([16, 21], [0, 0], color="k", lw=1.4)
    ax.plot(xs, -prof + 0.0, color="k", lw=1.4)                    # площадка (купол вниз)
    ax.plot([-21, -21], [-3.1, 0], color="k", lw=1.4)
    ax.plot([21, 21], [-3.1, 0], color="k", lw=1.4)
    ax.plot([-21, 21], [-3.1, -3.1], color="k", lw=1.4)
    ax.plot([-21, 21], [4.6, 4.6], color="k", lw=1.0)              # плита 540 (низ бегового кольца)
    ax.annotate("площадка 1200 (R 32,4)", (0, -4.5), fontsize=7, ha="center")
    ax.annotate("беговое кольцо плиты", (0, 5.2), fontsize=7, ha="center")
    ax.set_xlim(-26, 26)
    ax.set_ylim(-7, 6.4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("а) контакт площадки и кольца", fontsize=8)
    # б) раскладка площадок на плунжере (вид снизу)
    ax = axes[1]
    th = np.linspace(0, 2 * np.pi, 200)
    for base in (45, 135, 225, 315):
        t0 = np.radians(base - 15)
        t1 = np.radians(base + 15)
        ax.plot([0, 28 * np.cos(np.radians(base))], [0, 28 * np.sin(np.radians(base))],
                color="grey", lw=0.8)
        ax.plot(30 * np.cos(th), 30 * np.sin(th), color="k", lw=1.0)
        ax.add_patch(plt.Polygon(np.c_[28 * np.cos(np.linspace(t0, t1, 30)),
                                        28 * np.sin(np.linspace(t0, t1, 30))],
                                 closed=True, facecolor="0.75", edgecolor="k", lw=1.0))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("б) площадки 1200 на плунжере, 45/135/225/315°", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "fig_147_01.png"))
    plt.close(fig)
    print("k2 ok")


spec_sheet()
k1()
k2()
print("MAKE_FIGS DONE")
