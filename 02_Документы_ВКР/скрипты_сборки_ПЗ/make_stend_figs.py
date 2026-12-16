# -*- coding: utf-8 -*-
"""Рисунки технологической части: STL-рендер стенда, схема стенда, схема измерений."""
import os
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ST = r"C:\диплом\github\diploma_db\04_3D_модели\ИМРУВ_стенд_испытаний"
FIGS = os.path.join(HERE, "figs")
if not os.path.isdir(FIGS):
    os.makedirs(FIGS)


def read_stl_bin(path, max_tris=120000):
    with open(path, "rb") as fh:
        data = fh.read()
    n = int(np.frombuffer(data[80:84], dtype=np.uint32)[0])
    body = np.frombuffer(data[84:84 + n * 50], dtype=np.uint8).reshape(n, 50)
    tris = body[:, 12:48].copy().view("<f4").reshape(n, 3, 3)
    if n > max_tris:
        idx = np.linspace(0, n - 1, max_tris).astype(int)
        tris = tris[idx]
    return tris


def render_stl():
    """Схематический 3D-вид стенда по габаритам деталей (matplotlib)."""
    fig = plt.figure(figsize=(7.2, 5.4), dpi=200)
    ax = fig.add_subplot(111, projection="3d")
    boxes = [
        (-400, 400, -380, 380, -16, 0, "#c8d6e2", "плита стола"),
        (-360, 360, -270, 270, -800, -16, "#b9c9d8", "станина"),
        (-220, 220, -210, 210, -400, -392, "#b9c9d8", "полка"),
        (-200, 200, -170, 80, -392, -92, "#8fa8bd", "шкаф"),
        (-290, 290, -230, 230, 0, 12, "#b9c9d8", "плиты стоек"),
        (-330, 330, -230, 230, 540, 620, "#b9c9d8", "верхние балки"),
        (-290, 290, -270, 270, 620, 642, "#a7bccf", "направляющие X"),
        (-40, 40, -310, 310, 682, 782, "#a7bccf", "балка портала"),
        (-77, -65, -130, 130, 660, 820, "#9cb2c6", "каретка Y"),
        (-30, 30, -30, 30, 500, 780, "#9cb2c6", "модуль Z"),
        (-60, 60, -40, 40, 450, 500, "#9cb2c6", "каретка Z"),
        (-65, 65, -65, 65, 440, 450, "#d9a066", "кронштейн головки"),
        (-16, 16, -16, 16, 407, 440, "#d9a066", "кардан"),
        (-28, 28, -28, 28, 301, 377, "#d9a066", "двигатель рыскания"),
        (-20, 20, -20, 20, 277, 299, "#7fa87f", "датчик момента"),
        (-40, 40, -40, 40, 255, 277, "#7fa87f", "датчик силы"),
        (-30, 30, -30, 30, 215, 249, "#c56a6a", "захват"),
        (-18, 18, 24, 190, 170, 268, "#c56a6a", "привод скобы"),
        (-80, 80, -75, 75, 0, 269, "#e4b7b7", "ИМРУВ"),
    ]
    for (x0, x1, y0, y1, z0, z1, c, lbl) in boxes:
        xs, ys, zs = [x0, x1], [y0, y1], [z0, z1]
        for xi in xs:
            for yi in ys:
                ax.plot([xi, xi], [yi, yi], [z0, z1], color="#33506b", lw=0.5)
        for xi in xs:
            for zi in zs:
                ax.plot([xi, xi], [y0, y1], [zi, zi], color="#33506b", lw=0.5)
        for yi in ys:
            for zi in zs:
                ax.plot([x0, x1], [yi, yi], [zi, zi], color="#33506b", lw=0.5)
        ax.text(x1 + 5, y1, (z0 + z1) / 2, lbl, fontsize=5.5, color="#22394f")
    ax.set_xlim(-460, 560); ax.set_ylim(-460, 460); ax.set_zlim(-850, 900)
    ax.set_box_aspect((1.15, 1.04, 1.96))
    ax.view_init(elev=14, azim=-55)
    ax.set_axis_off()
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "stend_3d.png"), bbox_inches="tight")
    plt.close(fig)
    print("render ok")


def scheme():
    """Функциональная схема стенда ( matplotlib-схема)."""
    fig, ax = plt.subplots(figsize=(7.6, 4.4), dpi=200)
    ax.axis("off")
    ax.set_xlim(0, 100); ax.set_ylim(0, 58)

    def box(x, y, w, h, label, fc="#eef3f8"):
        ax.add_patch(plt.Rectangle((x, y), w, h, fc=fc, ec="k", lw=1.0))
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=7.2, wrap=True)

    def arrow(x0, y0, x1, y1, ls="-"):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="->", lw=1.0, ls=ls))

    box(2, 40, 16, 12, "Портал XY\n(ШВП 1605,\n57STH76 ×3)")
    box(22, 40, 16, 12, "Модуль Z\n(ШВП 1204,\nкомпенсация\nопускания)")
    box(42, 40, 18, 12, "Головка: кардан,\nдвигатель рыскания,\nдатчики F/M")
    box(64, 44, 14, 8, "Захват Ø36,2\n+ привод скобы")
    box(42, 20, 18, 10, "ИМРУВ\n(на плите стола)")
    box(2, 12, 24, 14, "Шкаф управления:\nПЛК S7-1200,\nдрайверы шаговых\nдвигателей")
    box(64, 12, 30, 14, "ПК оператора:\nрегистрация F, M,\nуглов, задание\nпрограммы испытаний")
    arrow(18, 46, 22, 46)
    arrow(38, 46, 42, 46)
    arrow(60, 46, 64, 48)
    arrow(51, 40, 51, 30)                       # датчики ↔ ИМРУВ (усилие/момент)
    arrow(14, 26, 14, 40)                       # шкаф → портал
    arrow(26, 22, 42, 24)                       # шкаф → ИМРУВ питание/CAN
    arrow(64, 17, 26, 17)                       # ПК ↔ шкаф
    ax.text(52, 33, "F, M, координаты", fontsize=6.5, ha="center", color="#333333")
    ax.text(20, 30.5, "управление", fontsize=6.5, ha="center", color="#333333")
    ax.text(45, 28.5, "CAN FD", fontsize=6.5, ha="center", color="#333333")
    ax.set_title("Функциональная схема стенда испытаний ИМРУВ", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "stend_scheme.png"), bbox_inches="tight")
    plt.close(fig)
    print("scheme ok")


def mounting():
    """План установки ИМРУВ на плите стола (размеры в мм)."""
    fig, ax = plt.subplots(figsize=(4.4, 4.6), dpi=200)
    ax.axis("off"); ax.set_aspect("equal")
    ax.add_patch(plt.Rectangle((-400, -380), 800, 760, fc="#f4f6f8", ec="k", lw=1.2))
    ax.add_patch(plt.Rectangle((-80, -75), 160, 150, fc="#dde7f0", ec="k", lw=1.0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            ax.plot([sx * 70], [sy * 65], "o", ms=4, mfc="w", mec="k")
            ax.add_patch(plt.Rectangle((sx * 290 - 70, sy * 270 - 70), 140, 140, fc="none", ec="#888888", lw=0.8))
    ax.add_patch(plt.Rectangle((-220, -170), 400, 250, fc="none", ec="#888888", lw=0.8, ls="--"))
    ax.plot([0], [0], "+", ms=10, color="k")
    ax.annotate("ИМРУВ 160×150\n4×М6 на 140×130", (0, 95), fontsize=7, ha="center")
    ax.annotate("стойки (4×М8)", (290, 350), fontsize=7, ha="center", color="#555555")
    ax.annotate("шкаф (полка)", (0, -185), fontsize=7, ha="center", color="#555555")
    ax.annotate("", xy=(400, -410), xytext=(-400, -410), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text(0, -425, "800", fontsize=8, ha="center")
    ax.annotate("", xy=(430, -380), xytext=(430, 380), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text(442, 0, "760", fontsize=8, va="center", rotation=90)
    ax.set_xlim(-470, 470); ax.set_ylim(-450, 420)
    ax.set_title("Установка ИМРУВ на плите стола (план)", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "stend_mount.png"), bbox_inches="tight")
    plt.close(fig)
    print("mount ok")


def head_scheme():
    """Схема головки стенда (разрез по оси, размеры по высоте)."""
    fig, ax = plt.subplots(figsize=(4.8, 5.2), dpi=200)
    ax.axis("off"); ax.set_aspect("equal")
    items = [
        (440, 450, "каретка Z / кронштейн"),
        (411, 430, "вилка наружная"),
        (407, 423, "крестовина"),
        (377, 385, "плита внутренняя"),
        (301, 377, "двигатель рыскания 57STH76"),
        (277, 299, "датчик момента (1 Н·м)"),
        (255, 277, "датчик силы Fx, Fy, Fz (50 Н)"),
        (215, 249, "захват Ø36,2 (рукоятка)"),
        (205, 213, "зона скобы (привод ОШ)"),
    ]
    for i, (z0, z1, lbl) in enumerate(reversed(items)):
        ax.add_patch(plt.Rectangle((6, z0), 12, z1 - z0, fc="#dbe6f0", ec="k", lw=0.9))
        ax.text(21, (z0 + z1) / 2, "%s  (z = %d…%d)" % (lbl, z0, z1), fontsize=6.8, va="center")
    ax.annotate("", xy=(4, -5), xytext=(4, 460), arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.set_xlim(-5, 92); ax.set_ylim(-15, 465)
    ax.set_xlabel("z, мм", fontsize=7)
    ax.set_title("Головка стенда (состав по высоте)", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "stend_head.png"), bbox_inches="tight")
    plt.close(fig)
    print("head ok")


render_stl()
scheme()
mounting()
head_scheme()
print("FIGS DONE")
