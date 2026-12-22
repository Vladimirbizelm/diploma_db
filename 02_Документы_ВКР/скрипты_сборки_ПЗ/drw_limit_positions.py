# -*- coding: utf-8 -*-
# Предельные положения рукоятки ИМРУВ: лист А2, три положения в изометрии (крен 20; тангаж 22;
# совместный максимум 14+14 по условию осадки плунжера <= 13,5 мм) + таблица границы.
# O = (0, 0, 0) — пересечение осей; крен B — вокруг X, затем тангаж A — вокруг Y (как в NX-сборке).
import os, sys, math, shutil
sys.path.insert(0, r"C:\Users\vlmbi\AppData\Local\Temp\imruv_def")
from k5lib import *

ko = kompas()
DWG = r"C:\Users\vlmbi\AppData\Local\Temp\imruv_def\drawings22"
os.makedirs(DWG, exist_ok=True)
try:
    ad = T(ko.ActiveDocument2D())
    if ad:
        ad.ksCloseDocument()
except Exception:
    pass

NAME = "ИМРУВ_Предельные_положения"
cdw = os.path.join(DWG, NAME + ".cdw")
pdf = os.path.join(DWG, NAME + ".pdf")
d = new_drawing(ko, cdw, fmt=2, horizontal=True, author="Бизяев В.А.", comment="Предельные положения")
set_stamp(ko, d, {
    2: "ИМРУВ.463131.001 К2.2",
    9: "Ручка управления ИМРУВ",
    10: "Предельные положения рукоятки",
    11: "без масштаба",
    110: "Бизяев В.А.",
    111: "Кафедра 604",
    114: "22.12.26",
})

d.ksOpenView(0)

COS30 = math.cos(math.radians(30.0))
SIN30 = 0.5
K = 0.62


def rot(p, A, B):
    """крен B вокруг X, затем тангаж A вокруг Y (градусы)."""
    x, y, z = p
    cb, sb = math.cos(B), math.sin(B)
    x, y, z = x, y * cb - z * sb, y * sb + z * cb
    ca, sa = math.cos(A), math.sin(A)
    return x * ca + z * sa, y, -x * sa + z * ca


class Panel(object):
    def __init__(self, ox, oy):
        self.ox, self.oy = ox, oy

    def P(self, p, A=0.0, B=0.0):
        x, y, z = rot(p, math.radians(A), math.radians(B))
        return (self.ox + K * (y - x) * COS30, self.oy + K * (z - (x + y) * SIN30))

    def seg(self, a, b, style=S_MAIN, A=0.0, B=0.0):
        pa, pb = self.P(a, A, B), self.P(b, A, B)
        d.ksLineSeg(pa[0], pa[1], pb[0], pb[1], style)

    def box(self, x0, x1, y0, y1, z0, z1, A=0.0, B=0.0, style=S_MAIN):
        """Параллелепипед — только рёбра, видимые со стороны +X,+Y (в локальной системе)."""
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        for i, j in [(1, 2), (2, 3), (3, 7), (7, 4), (4, 5), (5, 6), (6, 7), (1, 5), (2, 6)]:
            self.seg(v[i], v[j], style, A, B)

    def rod(self, a, b, r, A=0.0, B=0.0, style=S_MAIN):
        """Цилиндр a-b радиуса r — две силуэтные образущие и торцы."""
        pa, pb = self.P(a, A, B), self.P(b, A, B)
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        n = math.hypot(dx, dy) or 1.0
        ox_, oy_ = -dy / n * r * K, dx / n * r * K
        for s in ((1, 1), (-1, -1)):
            d.ksLineSeg(pa[0] + s[0] * ox_, pa[1] + s[0] * oy_, pb[0] + s[0] * ox_, pb[1] + s[0] * oy_, style)
        for p in (pa, pb):
            d.ksLineSeg(p[0] - ox_, p[1] - oy_, p[0] + ox_, p[1] + oy_, style)


def mechanism(pn, A, B, sag):
    # неподвижное основание: фланец-плита и две опоры (гнёзда подшипников тангажа на оси Y)
    pn.box(-80, 80, -75, 75, -95, -85)
    for sy in (1, -1):
        y0, y1 = sorted((sy * 55, sy * 67))
        pn.box(-13, 13, y0, y1, -85, 0)
    # внешняя рама 610 (тангаж A вокруг Y): две щеки вдоль X и две перемычки
    pn.box(-55, 55, 46, 54, -9, 9, A, 0)
    pn.box(-55, 55, -54, -46, -9, 9, A, 0)
    pn.box(-55, -46, -46, 46, -9, 9, A, 0)
    pn.box(46, 55, -46, 46, -9, 9, A, 0)
    # плита 540 (крен B вокруг X, затем тангаж A) — диск показан квадратом 84x84
    pn.box(-42, 42, -42, 42, -15, 2, A, B)
    # вал и рукоятка
    pn.rod((0, 0, 2), (0, 0, 80), 10, A, B)
    pn.rod((0, 0, 19), (0, 0, 89), 17, A, B)
    # оси через O: Y (тангаж, неподвижна), X (крен, качается с рамой), Z (вал)
    pn.seg((0, -95, 0), (0, 95, 0), S_AXIS)
    pn.seg((-95, 0, 0), (95, 0, 0), S_AXIS, A, 0)
    pn.seg((0, 0, -40), (0, 0, 112), S_AXIS, A, B)
    # нейтральное положение рукоятки и плиты — штриховая
    pn.seg((0, 0, 2), (0, 0, 89), S_DASH, 0, 0)
    pn.seg((-42, 0, -6), (42, 0, -6), S_DASH, 0, 0)
    pn.seg((0, -42, -6), (0, 42, -6), S_DASH, 0, 0)
    # дуга конца рукоятки от нейтрали до положения
    L = 89.0
    if A and not B:
        pts = [pn.P((0, 0, L), a, 0) for a in range(0, A + 1, 2)]
    elif B and not A:
        pts = [pn.P((0, 0, L), 0, b) for b in range(0, B + 1, 2)]
    else:
        pts = [pn.P((0, 0, L), a, a) for a in range(0, A + 1, 1)]
    for i in range(len(pts) - 1):
        d.ksLineSeg(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], S_THIN)
    d.ksPointArraw(pts[-1][0], pts[-1][1],
                   math.degrees(math.atan2(pts[-1][1] - pts[-2][1], pts[-1][0] - pts[-2][0])), 1)
    po = pn.P((0, 0, 0))
    d.ksCircle(po[0], po[1], 1.4, S_MAIN)
    d.ksText(po[0] + 3.0, po[1] - 7.0, 0, 5.0, 0.9, 0, "O")
    return pts


def arrow_label(pt, txt, dx, dy):
    d.ksText(pt[0] + dx, pt[1] + dy, 0, 5.0, 0.9, 0, txt)


S_DASH = 2
PANELS = [
    (108.0, 277.0, 0, 20, "Крен +20 град (тангаж 0)", "осадка плунжера 10,32 мм - предел одного канала"),
    (300.0, 277.0, 22, 0, "Тангаж +22 град (крен 0)", "осадка плунжера 11,68 мм - предел одного канала"),
    (492.0, 277.0, 14, 14, "Совместный максимум: тангаж +14, крен +14",
     "осадка 13,46 мм при границе 13,5 (ход стакана 14 мм); 22+20 недостижимо (22,7 мм)"),
]
for ox, oy, A, B, title, sub in PANELS:
    pn = Panel(ox, oy)
    pts = mechanism(pn, A, B, 0.0)
    d.ksText(ox - 84, 380.0, 0, 5.5, 0.9, 0, title)
    d.ksText(ox - 84, 371.0, 0, 4.5, 0.9, 0, sub)
    d.ksLineSeg(ox - 84, 367.5, ox + 88, 367.5, S_THIN)
    tip = pts[-1]
    ang = "14+14 град" if (A and B) else "%d град" % (A if A else B)
    arrow_label(tip, ang, 10.0, -3.0)
    # подписи осей
    px = pn.P((100, 0, 0), A, 0)
    py = pn.P((0, 100, 0))
    pz = pn.P((0, 0, 116), A, B)
    d.ksText(px[0] + 1.5, px[1] - 5.0, 0, 4.5, 0.9, 0, "X")
    d.ksText(py[0] + 1.5, py[1] - 2.0, 0, 4.5, 0.9, 0, "Y")
    d.ksText(pz[0] + 1.5, pz[1] + 1.0, 0, 4.5, 0.9, 0, "Z")

# ================= Таблица границы совместных углов =================
TX, TY = 20.0, 150.0
d.ksText(TX, TY, 0, 5.5, 0.9, 0, "Граница совместного наклона: осадка плунжера <= 13,5 мм (шаг таблицы 2 град)")
cols = ["Тангаж, град", "0", "4", "8", "10", "12", "14", "16", "18", "20", "22"]
row1 = ["Крен не более, град", "20", "20", "19,2", "17,6", "15,9", "14,1", "11,8", "9,3", "6,7", "3,8"]
cols2 = ["Крен, град", "0", "4", "6", "8", "10", "12", "14", "16", "18", "20"]
row2 = ["Тангаж не более, град", "22", "21,9", "20,5", "19,0", "17,5", "15,8", "14,1", "11,9", "9,5", "6,9"]
x0, y0, cw, ch = TX, TY - 24.0, 46.0, 10.0
d.ksLineSeg(x0, y0 + ch, x0 + cw * len(cols), y0 + ch, S_MAIN)
for k, r in enumerate((cols, row1, cols2, row2)):
    d.ksLineSeg(x0, y0 - k * ch, x0 + cw * len(cols), y0 - k * ch, S_MAIN if k in (1, 3) else S_THIN)
    for i, t in enumerate(r):
        d.ksText(x0 + cw * i + 1.5, y0 - k * ch + 2.6, 0, 4.2, 0.9, 0, t)
d.ksLineSeg(x0, y0 + ch, x0, y0 - 3 * ch, S_MAIN)
d.ksLineSeg(x0 + cw, y0 + ch, x0 + cw, y0 - 3 * ch, S_THIN)
d.ksLineSeg(x0 + cw * len(cols), y0 + ch, x0 + cw * len(cols), y0 - 3 * ch, S_MAIN)
d.ksLineSeg(x0, y0 - 3 * ch, x0 + cw * len(cols), y0 - 3 * ch, S_MAIN)

NY = y0 - 3 * ch - 12.0
notes = [
    "1. По одному каналу: тангаж +/-22 град, крен +/-20 град - механические упоры (винты М8х1 поз. 32, 33).",
    "2. При наклоне по двум каналам осадка плунжера зависит от результирующего наклона: при 22+20 она 22,7 мм,",
    "   что больше хода стакана 14 мм. Совместный максимум - по таблице (симметрично 14+14 град).",
    "3. Положение 22+20 недостижимо: в NX-сборке задан связанный предел тангаж/крен по этой границе.",
    "4. Рыскание (поворот вала вокруг Z) - +/-15 град, полного оборота нет: упоры вала и пины с пружинами.",
    "5. Штриховая линия - нейтральное положение рукоятки и плиты; X - ось крена, Y - ось тангажа, Z - вал (рыскание).",
]
for i, t in enumerate(notes):
    d.ksText(TX, NY - i * 8.0, 0, 4.2, 0.9, 0, t)

d.ksSaveDocument(cdw)
d.ksSaveDocumentEx(pdf, 0)
ad = T(ko.ActiveDocument2D())
if ad:
    ad.ksCloseDocument()
print("SAVED", cdw, pdf)

DST = r"C:\диплом\github\diploma_db\02_Документы_ВКР\чертежи_КОМПАС"
shutil.copyfile(cdw, os.path.join(DST, NAME + ".cdw"))
shutil.copyfile(pdf, os.path.join(DST, NAME + ".pdf"))
print("COPIED TO", DST)
