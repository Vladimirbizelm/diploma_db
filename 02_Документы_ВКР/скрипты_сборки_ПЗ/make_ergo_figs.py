# -*- coding: utf-8 -*-
"""Рисунки для варианта «эргономический стенд ручка–кресло» (matplotlib)."""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.join(HERE, "figs")
if not os.path.isdir(FIGS):
    os.makedirs(FIGS)


def rig():
    """Схема макета «кресло–ручка–консоль» (вид сбоку, размеры в мм по ПЗ)."""
    fig, ax = plt.subplots(figsize=(7.4, 4.6), dpi=200)
    ax.axis("off")
    ax.set_aspect("equal")
    ax.set_xlim(-340, 560)
    ax.set_ylim(740, 1420)

    def rect(x0, y0, w, h, fc="#e8eef4", ec="k", lw=1.0, lbl=None, fs=6.8, ang=0):
        ax.add_patch(plt.Rectangle((x0, y0), w, h, fc=fc, ec=ec, lw=lw))
        if lbl:
            ax.text(x0 + w / 2, y0 + h / 2, lbl, ha="center", va="center", fontsize=fs, rotation=ang)

    # профиль сиденья (спинка + подушка), ~точка S
    rect(-260, 1100, 90, 240, fc="#d7e3ee", lbl="спинка\n(120°)")     # спинка наклонная условно
    rect(-260, 1060, 260, 60, fc="#d7e3ee")
    ax.text(-130, 1042, "подушка сиденья", fontsize=6.5, ha="center", color="#334455")
    rect(-230, 1300, 130, 70, fc="#d7e3ee", lbl="подголовник")
    rect(-190, 1075, 70, 40, fc="#c9d9e8")
    ax.annotate("подлокотник", xy=(-155, 1095), xytext=(-350, 1000), fontsize=6.5,
                color="#334455", arrowprops=dict(arrowstyle="->", lw=0.6))
    # пилот-антропометр (упрощённо): бедро/торс/рука/голова
    ax.plot([-180, -80], [1130, 1130], color="#555555", lw=5)            # бедро
    ax.plot([-250, -195], [1180, 1330], color="#555555", lw=8)           # торс
    ax.plot([-285, -250], [1345, 1345], color="#555555", lw=6)           # голова
    ax.plot([-175, -110, -95], [1110, 1055, 1015], color="#555555", lw=4)  # рука к ручке
    ax.text(-338, 1380, "пилот 50 перц.\n(рука — к ручке)", fontsize=6.5, color="#555555")
    # имитатор консоли с ручкой ИМРУВ
    rect(-60, 900, 300, 60, fc="#eef3f8", lbl="имитатор центральной консоли")
    rect(80, 960, 70, 10, fc="#c9d9e8")
    ax.annotate("фланец (4×М6)", xy=(115, 965), xytext=(180, 935), fontsize=6.5,
                color="#334455", arrowprops=dict(arrowstyle="->", lw=0.6))
    rect(108, 970, 12, 269, fc="#c56a6a")
    ax.annotate("ИМРУВ", xy=(120, 1180), xytext=(190, 1180), fontsize=7,
                color="#773333", arrowprops=dict(arrowstyle="->", lw=0.6))
    ax.plot([114, 114], [970, 1239], color="#a44", lw=1)
    ax.annotate("ось хвата z = 205", xy=(114, 1105), xytext=(175, 1105),
                fontsize=6.5, va="center", color="#334455",
                arrowprops=dict(arrowstyle="->", lw=0.6))
    ax.plot([114], [1240], "o", ms=4, color="k")
    ax.text(126, 1250, "верх 269 (276 с кнопкой)", fontsize=6)
    # точка O и размеры (по ПЗ)
    ax.plot([114], [1045], "x", ms=6, color="k")
    ax.text(126, 1052, "O (95 над фланцем)", fontsize=6.5, va="center")
    ax.annotate("", xy=(-320, 930), xytext=(-60, 930), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text(-190, 905, "B1 = +260 (левый пилот, ОСТ 1 00396-86)", fontsize=6.5, ha="center")
    ax.annotate("", xy=(-320, 790), xytext=(114, 790), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text(-100, 760, "точка S — ручка: +339,5 мм по Х (по ПЗ гл. 4)", fontsize=6.5, ha="center")
    ax.annotate("", xy=(240, 900), xytext=(240, 1239), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text(250, 1070, "590 над полом", fontsize=6.5, rotation=90, va="center")
    # пол/стрелка
    ax.plot([-340, 560], [860, 860], color="k", lw=1.2)
    ax.text(520, 870, "пол кабины (имитатор)", fontsize=6.5, ha="right")
    ax.set_title("Макет «кресло–ручка–консоль» (вид сбоку, размеры по ПЗ ВКР)", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "ergo_rig.png"), bbox_inches="tight")
    plt.close(fig)
    print("rig ok")


def electronics():
    """Структурная схема электронных блоков оценки сигналов."""
    fig, ax = plt.subplots(figsize=(7.8, 4.6), dpi=200)
    ax.axis("off")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 58)

    def box(x, y, w, h, label, fc="#eef3f8"):
        ax.add_patch(plt.Rectangle((x, y), w, h, fc=fc, ec="k", lw=1.0))
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=7.0)

    def arrow(x0, y0, x1, y1, ls="-", lbl=None, dx=0.5, dy=1.2):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="->", lw=1.0, ls=ls))
        if lbl:
            ax.text((x0 + x1) / 2, (y0 + y1) / 2 + dy, lbl, fontsize=6.3, ha="center", color="#333333")

    box(2, 40, 18, 12, "ИМРУВ (4 канала,\nдатчики A1335/AS5048A,\nCAN FD 100 Гц)")
    box(26, 40, 20, 12, "Блок сопряжения ЭРБ-1:\nCAN-анализатор,OTS,\nдублирование/отказы,\nзамеры задержки")
    box(52, 40, 20, 12, "Блок модели ЭРБ-2:\nимитатор КАУ-165М,\nмодель динамики\nКа-226Т (SIL, 200 Гц)")
    box(78, 40, 20, 12, "Индикация: МФИ-имитатор,\nзвук, отказные\nситуации")
    box(26, 14, 20, 12, "Блок регистрации ЭРБ-3:\nАЦП усилий/моментов\n(200 Гц), СКО, гистерезис")
    box(52, 14, 20, 12, "Тензодатчики силовой\nзагрузки (в макете:\nрукоятка/скоба/педали)")
    box(78, 14, 20, 12, "Физиологический канал:\nЧСС (ЭКГ), время\nвзгляда (видео), NASA-TLX")
    box(2, 14, 18, 12, "Пульт эксперимента:\nсценарии (взлёт, висение,\nвираж 15/30°, посадка),\nжурнал")
    arrow(20, 46, 26, 46, lbl="CAN FD", dy=1.0)
    arrow(46, 46, 52, 46, lbl="команды", dy=1.0)
    arrow(72, 46, 78, 46, lbl="индикация", dy=1.0)
    arrow(62, 40, 62, 26, ls="--", lbl="углы/моменты")
    arrow(46, 26, 46, 20)
    arrow(52, 20, 78, 20, lbl="метрики")
    arrow(78, 14, 78, 40, ls="--", lbl="обратная связь сценария")
    arrow(20, 20, 26, 20, lbl="запуск")
    arrow(36, 26, 36, 40, ls="--", lbl="усилия")
    ax.set_title("Электронные блоки оценки сигналов ИМРУВ (ЭРБ-1…3) на эргономическом стенде", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "ergo_electronics.png"), bbox_inches="tight")
    plt.close(fig)
    print("electronics ok")


def placement():
    """Зоны досягаемости и ходы рукоятки в системе «кресло–ручка» (вид сверху)."""
    fig, ax = plt.subplots(figsize=(4.8, 4.4), dpi=200)
    ax.axis("off")
    ax.set_aspect("equal")
    # кресло в начале координат, ручка впереди на 339,5 мм, боковое B1 = 260
    ax.add_patch(plt.Rectangle((-120, -200), 240, 320, fc="#eef3f8", ec="k", lw=1.0))
    ax.text(0, 60, "кресло", fontsize=7, ha="center")
    ax.add_patch(plt.Rectangle((60, 260), 160, 130, fc="#e4b7b7", ec="k", lw=1.0))
    ax.text(140, 325, "ИМРУВ\n160×150", fontsize=6.5, ha="center")
    for r, st, lbl in ((520, "-", "5 перц."), (560, "--", "50 перц."), (600, ":", "95 перц.")):
        ax.add_patch(plt.Circle((0, 60), r, fill=False, ec="#7a94ac", lw=0.9, ls=st))
        ax.text(8, 60 + r, lbl, fontsize=6, color="#555555")
    ax.plot([114], [325], "+", ms=9, color="k")
    ax.annotate("", xy=(114, 325), xytext=(0, 60), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text(28, 200, "339,5 мм", fontsize=6.5, rotation=90, va="center")
    ax.text(114, 380, "B1 = +260 мм", fontsize=6.5, ha="center")
    ax.annotate("", xy=(60, 480), xytext=(220, 480), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.set_xlim(-620, 640)
    ax.set_ylim(-260, 520)
    ax.set_title("Досягаемость ручки из кресла (вид сверху, по ОСТ/ПЗ)", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "ergo_reach.png"), bbox_inches="tight")
    plt.close(fig)
    print("reach ok")


rig()
electronics()
placement()
print("ERGO FIGS DONE")
