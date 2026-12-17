# -*- coding: utf-8 -*-
# Изометрическая кинематическая схема ИМРУВ в КОМПАС-3D (лист А3, API5), ред. 2 — крупные
# элементы, только видимые рёбра, читаемые подписи. O = (0, 0, 0) — пересечение всех осей.
import os, sys, math, shutil
sys.path.insert(0, r"C:\Users\vlmbi\AppData\Local\Temp\imruv_def")
from k5lib import *

ko = kompas()
DWG = r"C:\Users\vlmbi\AppData\Local\Temp\imruv_def\drawings17"
os.makedirs(DWG, exist_ok=True)
try:
    ad = T(ko.ActiveDocument2D())
    if ad:
        ad.ksCloseDocument()
except Exception:
    pass

cdw = os.path.join(DWG, "ИМРУВ_Кинематика_изометрия.cdw")
pdf = os.path.join(DWG, "ИМРУВ_Кинематика_изометрия.pdf")
d = new_drawing(ko, cdw, fmt=3, horizontal=True, author="Бизяев В.А.", comment="Кинематическая схема (изометрия)")
set_stamp(ko, d, {
    2: "ИМРУВ.463131.001 К2.1",
    9: "Ручка управления ИМРУВ",
    10: "Кинематическая схема в изометрии",
    11: "без масштаба",
    110: "Бизяев В.А.",
    111: "Кафедра 604",
    114: "17.12.26",
})

d.ksOpenView(0)

COS30 = math.cos(math.radians(30.0))
SIN30 = 0.5
OX, OY = 292.0, 154.0
K = 0.46


def P(x, y, z):
    u = OX + K * (y - x) * COS30
    v = OY + K * (z - (x + y) * SIN30)
    return (u, v)


def seg(a, b, style=S_MAIN):
    d.ksLineSeg(a[0], a[1], b[0], b[1], style)


def iso_box(x0, x1, y0, y1, z0, z1):
    """Параллелепипед: только видимые рёбра (зритель со стороны +X,+Y)."""
    v = [
        P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0),
        P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1),
    ]
    vis = [(1, 2), (2, 3), (3, 7), (7, 4), (4, 5), (5, 6), (6, 7), (1, 5), (2, 6)]
    for i, j in vis:
        seg(v[i], v[j], S_MAIN)


def iso_cyl_z(cx, cy, z0, z1, r, n=48):
    """Вертикальный цилиндр: силуэтные образующие + верхний эллипс + передняя половина нижнего."""
    for ang in (135.0, 315.0):
        a = math.radians(ang)
        seg(P(cx + r * math.cos(a), cy + r * math.sin(a), z0),
            P(cx + r * math.cos(a), cy + r * math.sin(a), z1), S_MAIN)

    def ellipse_pts(z):
        return [P(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z)
                for i in range(n + 1)]

    top = ellipse_pts(z1)
    for i in range(n):
        seg(top[i], top[i + 1], S_MAIN)
    bot = ellipse_pts(z0)
    front = list(range(41, n)) + list(range(0, 19))     # передняя половина (x + y > 0)
    for i in front:
        seg(bot[i], bot[i + 1], S_MAIN)


def leader(pt, dx, dy, text, right=True):
    ex, ey = pt[0] + dx, pt[1] + dy
    d.ksPointArraw(pt[0], pt[1], math.degrees(math.atan2(-dy, -dx)), 1)
    d.ksLineSeg(pt[0], pt[1], ex, ey, S_THIN)
    sh = max(16.0, len(text) * 2.3)
    if right:
        d.ksLineSeg(ex, ey, ex + sh, ey, S_THIN)
        d.ksText(ex + 1.5, ey + 1.2, 0, 4.6, 0.9, 0, text)
    else:
        d.ksLineSeg(ex, ey, ex - sh, ey, S_THIN)
        d.ksText(ex - sh + 1.5, ey + 1.2, 0, 4.6, 0.9, 0, text)


# ================= 1. Корпус (основание): плита + две опоры =================
iso_box(-64, 64, -64, 64, -104, -78)
iso_box(-13, 13, -70, -58, -78, -34)
iso_box(-13, 13, 58, 70, -78, -34)

# ================= 2. Внешняя рама (тангаж, ось Y) =================
iso_box(-46, 46, -56, -46, -46, 40)      # левая щека
iso_box(-46, 46, 46, 56, -46, 40)        # правая щека
iso_box(-20, 20, -46, 46, -56, -46)      # нижняя перемычка (под точкой O)

# ================= 3. Внутренняя рама (крен, ось X) =================
iso_box(-38, -30, -34, 34, -32, 30)      # задняя щека
iso_box(30, 38, -34, 34, -32, 30)        # передняя щека
iso_box(-30, 30, -15, 15, 30, 40)        # верхняя перемычка

# ================= 4. Вал с рукояткой (рыскание, ось Z) =================
iso_cyl_z(0, 0, -28, 138, 9)
iso_cyl_z(0, 0, 114, 184, 12)

# ================= 5. Скоба общего шага =================
iso_box(-12, 12, -28, -8, 160, 174)

# ================= Оси координат (осевые через O) =================
L_AX = 118.0
seg(P(-L_AX, 0, 0), P(L_AX, 0, 0), S_AXIS)
seg(P(0, -L_AX, 0), P(0, L_AX, 0), S_AXIS)
seg(P(0, 0, -70), P(0, 0, 200), S_AXIS)

px_end = P(L_AX + 14, 0, 0)
py_end = P(0, L_AX + 14, 0)
pz_end = P(0, 0, 208)
px_st = P(L_AX - 14, 0, 0)
py_st = P(0, L_AX - 14, 0)
pz_st = P(0, 0, 196)
for st, en in ((px_st, px_end), (py_st, py_end), (pz_st, pz_end)):
    seg(st, en, S_THIN)
    d.ksPointArraw(en[0], en[1], math.degrees(math.atan2(en[1] - st[1], en[0] - st[0])), 1)

d.ksText(px_end[0] - 42, px_end[1] - 9, 0, 4.6, 0.9, 0, "X (крен ±20°)")
d.ksText(py_end[0] + 3, py_end[1] - 3, 0, 4.6, 0.9, 0, "Y (тангаж ±22°)")
d.ksText(pz_end[0] + 3, pz_end[1] - 2, 0, 4.6, 0.9, 0, "Z (рыскание ±15°)")

# ================= Дуги вращения =================
pts_y = [P(104 * math.cos(math.radians(a)), 0, 104 * math.sin(math.radians(a))) for a in range(48, 104, 4)]
for i in range(len(pts_y) - 1):
    seg(pts_y[i], pts_y[i + 1], S_MAIN)
d.ksPointArraw(pts_y[-1][0], pts_y[-1][1],
               math.degrees(math.atan2(pts_y[-1][1] - pts_y[-2][1], pts_y[-1][0] - pts_y[-2][0])), 1)

pts_x = [P(0, 90 * math.cos(math.radians(a)), 90 * math.sin(math.radians(a))) for a in range(120, 176, 4)]
for i in range(len(pts_x) - 1):
    seg(pts_x[i], pts_x[i + 1], S_MAIN)
d.ksPointArraw(pts_x[-1][0], pts_x[-1][1],
               math.degrees(math.atan2(pts_x[-1][1] - pts_x[-2][1], pts_x[-1][0] - pts_x[-2][0])), 1)

pts_z = [P(56 * math.cos(math.radians(a)), 56 * math.sin(math.radians(a)), 96) for a in range(205, 300, 5)]
for i in range(len(pts_z) - 1):
    seg(pts_z[i], pts_z[i + 1], S_MAIN)
d.ksPointArraw(pts_z[-1][0], pts_z[-1][1],
               math.degrees(math.atan2(pts_z[-1][1] - pts_z[-2][1], pts_z[-1][0] - pts_z[-2][0])), 1)

# ================= Точка O =================
po = P(0, 0, 0)
d.ksCircle(po[0], po[1], 2.6, S_MAIN)
d.ksCircle(po[0], po[1], 1.2, S_MAIN)
d.ksText(po[0] + 4.5, po[1] - 7.0, 0, 5.2, 0.9, 0, "O")

# ================= Позиционные выноски 1–5 =================
leader(P(44, 40, -78), -36, 10, "1", right=False)
leader(P(-40, 51, 24), -36, 14, "2", right=False)
leader(P(34, -24, 4), 38, 16, "3", right=True)
leader(P(9, 0, 128), 36, 10, "4", right=True)
leader(P(-11, -18, 170), -32, 12, "5", right=False)

# ================= Заголовок и легенда (левая колонка) =================
TX, TY = 28.0, 238.0
d.ksText(TX, TY, 0, 5.5, 0.9, 0, "КИНЕМАТИЧЕСКАЯ СХЕМА ИМРУВ")
d.ksText(TX, TY - 9, 0, 4.2, 0.9, 0, "(наглядное изображение в изометрии)")
d.ksLineSeg(TX, TY - 14, TX + 118, TY - 14, S_THIN)
legend = [
    "1 - корпус (основание)",
    "2 - внешняя рама (тангаж, ось Y, ±22°)",
    "3 - внутренняя рама (крен, ось X, ±20°)",
    "4 - вал с рукояткой (рыскание, ось Z, ±15°)",
    "5 - скоба общего шага (±12 мм)",
    "O - точка пересечения всех осей;",
    "    паразитных смещений рукоятки нет",
    "",
    "Степень подвижности по Чебышеву:",
    "W = 6n - 5p5 = 24 - 20 = 4",
]
for i, ln in enumerate(legend):
    if ln:
        d.ksText(TX, TY - 24 - i * 9.5, 0, 4.2, 0.9, 0, ln)

d.ksSaveDocument(cdw)
d.ksSaveDocumentEx(pdf, 0)
ad = T(ko.ActiveDocument2D())
if ad:
    ad.ksCloseDocument()
print("SAVED", cdw, pdf)

DST = r"C:\диплом\github\diploma_db\02_Документы_ВКР\чертежи_КОМПАС"
shutil.copyfile(cdw, os.path.join(DST, "ИМРУВ_Кинематика_изометрия.cdw"))
shutil.copyfile(pdf, os.path.join(DST, "ИМРУВ_Кинематика_изометрия.pdf"))
print("COPIED TO", DST)
