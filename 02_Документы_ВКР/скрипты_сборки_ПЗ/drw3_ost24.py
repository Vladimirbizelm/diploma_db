# -*- coding: utf-8 -*-
# Лист «ИМРУВ.463131.001 РЧ — Схема размещения в кабине (ОСТ 1 00396-86)», ред. 24.12.2026.
# Исходные данные — чертёж автора «размещение в кабине» и сообщение автора 24.12.2026:
#   подушка наклонена к линии пола на 12° (передний конец выше), спинка — 95° к подушке (17° от вертикали);
#   точка S — 328 мм над полом; консоль 530×800, верх 380 над полом, торец в 530 мм впереди S.
# Геометрия листа — в системе ПОЛА (по горизонтали от S, по вертикали — высота над полом);
# координаты рабочего места (X — вдоль подушки, Y — перпендикулярно подушке) пересчитываются:
#   x_гор = X·cos 12° − Y·sin 12°;   H = 328 + Y·cos 12° + X·sin 12°.
import os, sys, math
sys.path.insert(0, r"C:\Users\vlmbi\AppData\Local\Temp\imruv_def")
from k5lib import *

ko = kompas()
DWG = r"C:\Users\vlmbi\AppData\Local\Temp\pz24\dwg"
if not os.path.isdir(DWG):
    os.makedirs(DWG)
try:
    ad = T(ko.ActiveDocument2D())
    if ad: ad.ksCloseDocument()
except Exception:
    pass

NAME = "ИМРУВ_Размещение_ОСТ_24.12"
cdw = os.path.join(DWG, NAME + ".cdw")
d = new_drawing(ko, cdw, fmt=3, horizontal=True, author="Бизяев В.А.", comment="Схема размещения")
set_stamp(ko, d, {2: "ИМРУВ.463131.001 РЧ", 9: "Ручка управления ИМРУВ",
                  10: "Схема размещения в кабине (ОСТ 1 00396-86)", 11: "без масштаба",
                  110: "Бизяев В.А.", 111: "Кафедра 604", 114: "24.12.26"})

HS = 328.0                 # S над полом
TILT = math.radians(12.0)  # наклон подушки к линии пола
BACK = math.radians(95.0)  # угол спинки к подушке
OX, OY = 340.0, 110.0      # точка O в системе кресла
PL_Z = 411.0               # опорная плоскость площадки над полом (506 − 95)
TOP_FLOOR = 380.0          # верх консоли над полом
CON_X0, CON_LEN = 530.0, 800.0
CON_W, CON_AXIS = 530.0, 417.0
B1 = 260.0
HDEG, RG = 12.0, 110.0
TOP_LEN = 292.5 - 95.0     # верх рукоятки над точкой O


def fl(X, Y):
    """Система кресла -> система пола (горизонталь от S, высота над полом)."""
    return (X * math.cos(TILT) - Y * math.sin(TILT), HS + Y * math.cos(TILT) + X * math.sin(TILT))


def dim_h(x1, x2, yd, txt, ext_from=None):
    if ext_from is not None:
        d.ksLineSeg(x1, ext_from, x1, yd + (-2 if yd < ext_from else 2), S_THIN)
        d.ksLineSeg(x2, ext_from, x2, yd + (-2 if yd < ext_from else 2), S_THIN)
    d.ksLineSeg(x1, yd, x2, yd, S_THIN)
    d.ksPointArraw(x1, yd, 180, 1); d.ksPointArraw(x2, yd, 0, 1)
    d.ksText((x1 + x2) / 2.0 - len(txt) * 1.1, yd + 1.3, 0, 3.4, 0.9, 0, txt)


def dim_v(y1, y2, xd, txt, ext_from=None):
    if ext_from is not None:
        d.ksLineSeg(ext_from, y1, xd + (-2 if xd < ext_from else 2), y1, S_THIN)
        d.ksLineSeg(ext_from, y2, xd + (-2 if xd < ext_from else 2), y2, S_THIN)
    d.ksLineSeg(xd, y1, xd, y2, S_THIN)
    d.ksPointArraw(xd, y1, 270, 1); d.ksPointArraw(xd, y2, 90, 1)
    d.ksText(xd + 1.6, (y1 + y2) / 2.0 - len(txt) * 1.1, 90, 3.4, 0.9, 0, txt)


d.ksOpenView(0)
# ================= ВИД СБОКУ: слева, координаты пола =================
K = 0.145
SX, SY0 = 62.0, 68.0           # S по горизонтали; SY0 — линия пола


def X(x): return SX + x * K
def Y(h): return SY0 + h * K
def P(p): return X(p[0]), Y(p[1])


n = (-math.sin(TILT), math.cos(TILT))                  # нормаль к подушке (вверх)
b = (math.cos(TILT + BACK), math.sin(TILT + BACK))     # направление спинки
f = (math.cos(TILT + BACK - math.pi / 2), math.sin(TILT + BACK - math.pi / 2))  # вперёд, перпендикулярно спинке
S0 = (0.0, HS)

# оси рабочего места через S: X — вдоль подушки, Y — перпендикулярно подушке
d.ksLineSeg(X(-110 * math.cos(TILT)), Y(HS - 110 * math.sin(TILT)), X(640 * math.cos(TILT)), Y(HS + 640 * math.sin(TILT)), S_AXIS)
d.ksLineSeg(X(-330 * n[0]), Y(HS - 330 * n[1]), X(620 * n[0]), Y(HS + 620 * n[1]), S_AXIS)
d.ksText(X(650 * math.cos(TILT)) - 8, Y(HS + 640 * math.sin(TILT)) + 7, 12, 3.5, 0.9, 0, "X")
d.ksText(X(620 * n[0]) + 2, Y(HS + 620 * n[1]) - 5, 12, 3.5, 0.9, 0, "Y")
d.ksCircle(SX, Y(HS), 1.6, S_MAIN)
d.ksText(X(-2), Y(HS) - 13, 0, 4.2, 0.9, 0, "S")

# пол
d.ksLineSeg(X(-150), SY0, X(1400), SY0, S_MAIN)
d.ksText(X(-146), SY0 - 7, 0, 3.0, 0.9, 0, "пол кабины")

# кресло: подушка 530 (12° к полу, передний конец выше), спинка 630 (95° к подушке)
C1 = (S0[0] + 530 * math.cos(TILT), S0[1] + 530 * math.sin(TILT))
poly(d, [P(S0), P(C1), P((C1[0] - 80 * n[0], C1[1] - 80 * n[1])), P((S0[0] - 80 * n[0], S0[1] - 80 * n[1]))], S_MAIN, True)
d.ksText(X(-40), Y(170), 0, 3.2, 0.9, 0, "подушка кресла (530)")
B1p = (S0[0] + 630 * b[0], S0[1] + 630 * b[1])
Sf = (S0[0] + 60 * f[0], S0[1] + 60 * f[1])
B2p = (B1p[0] + 60 * f[0], B1p[1] + 60 * f[1])
poly(d, [P(S0), P(B1p), P(B2p), P(Sf)], S_MAIN, True)
d.ksText(X(S0[0] + 300 * b[0]) + 5, Y(S0[1] + 300 * b[1]), 73, 3.2, 0.9, 0, "спинка (630)")
# опора кресла (условно)
d.ksLineSeg(X(40), Y(S0[1] - 80 * n[1]), X(40), SY0, S_THIN)
d.ksLineSeg(X(330), Y(255), X(330), SY0, S_THIN)
# углы: 12° между подушкой и линией пола, 95° между подушкой и спинкой
d.ksLineSeg(X(-190), Y(HS), X(30), Y(HS), S_THIN)
d.ksArcByAngle(SX, Y(HS), 150 * K, 0, 12, 1, S_THIN)
d.ksText(X(-52), Y(HS + 7), 0, 3.6, 0.9, 0, "12°")
d.ksArcByAngle(SX, Y(HS), 95 * K, 12, 107, 1, S_THIN)
d.ksText(X(50), Y(HS + 100), 0, 3.6, 0.9, 0, "95°")

# консоль: 530…1330 по горизонтали, верх 380 над полом
poly(d, [(X(CON_X0), SY0), (X(CON_X0 + CON_LEN), SY0), (X(CON_X0 + CON_LEN), Y(TOP_FLOOR)),
         (X(CON_X0), Y(TOP_FLOOR))], S_MAIN, True)
d.ksLineSeg(X(CON_X0 + CON_LEN), Y(TOP_FLOOR), X(CON_X0 + CON_LEN), Y(860), S_MAIN)
d.ksLineSeg(X(CON_X0 + CON_LEN) - 14, Y(700), X(CON_X0 + CON_LEN), Y(700), S_THIN)
d.ksText(X(545), Y(215), 0, 4.0, 0.9, 0, "Вид сбоку (X — вдоль подушки; высоты — над полом)")
d.ksText(X(545), Y(196), 0, 3.0, 0.9, 0, "приборная доска: нижний срез 700 над полом")
d.ksText(X(545), Y(150), 0, 3.2, 0.9, 0, "центральная консоль (800×530, верх 380 над полом)")
d.ksText(X(545), Y(122), 0, 3.0, 0.9, 0, "монтажная площадка 290×160: опорная плоскость 411 над полом")
d.ksText(X(545), Y(106), 0, 3.0, 0.9, 0, "(на 31 выше верха консоли; регулировка 341…439)")
d.ksText(X(545), Y(60), 0, 3.0, 0.9, 0, "основание ИМРУВ 160×150 (4×М6)")

# монтажная площадка: от X = 250 (вдоль подушки) до торца консоли, опорная плоскость 411 над полом
PLX0 = 250 * math.cos(TILT)
poly(d, [(X(PLX0), Y(PL_Z - 8)), (X(CON_X0), Y(PL_Z - 8)), (X(CON_X0), Y(PL_Z)), (X(PLX0), Y(PL_Z))], S_DASHED, True)

# ИМРУВ: O = кресло (340; 110) -> 506 над полом; габарит по высоте 292,5 от опорной плоскости
O = fl(OX, OY)
poly(d, [(X(O[0] - 80), Y(PL_Z)), (X(O[0] + 80), Y(PL_Z)), (X(O[0] + 80), Y(PL_Z + 10)), (X(O[0] - 80), Y(PL_Z + 10))], S_MAIN)
poly(d, [(X(O[0] - 75), Y(PL_Z + 10)), (X(O[0] + 75), Y(PL_Z + 10)), (X(O[0] + 75), Y(PL_Z + 157)), (X(O[0] - 75), Y(PL_Z + 157))], S_MAIN)
d.ksCircle(X(O[0]), Y(O[1]), 1.8, S_MAIN)
d.ksText(X(O[0]) + 4, Y(O[1]) - 3, 0, 3.6, 0.9, 0, "O")
hx = math.radians(HDEG)
ax, ay = -math.sin(hx), math.cos(hx)          # ось рукоятки (12° назад от вертикали)
px, py = math.cos(hx), math.sin(hx)           # перпендикуляр к оси рукоятки


def grip(z_lo, z_hi, half):
    pts = []
    for t, s in ((z_lo, -1), (z_hi, -1), (z_hi, 1), (z_lo, 1)):
        c = (O[0] + ax * (t + PL_Z - O[1]), O[1] + ay * (t + PL_Z - O[1]))
        pts.append((X(c[0] + px * half * s), Y(c[1] + py * half * s)))
    poly(d, pts, S_MAIN, True)


grip(157, 180.5, 5.5)
grip(180.5, 276.5, 18)
grip(276.5, 292.5, 14)
d.ksLineSeg(X(O[0]), Y(O[1]), X(O[0] + ax * (TOP_LEN + 40)), Y(O[1] + ay * (TOP_LEN + 40)), S_DASHED)
for a in (-22, 22):
    ar = math.radians(90 + HDEG + a)
    d.ksLineSeg(X(O[0]), Y(O[1]), X(O[0] + TOP_LEN * math.cos(ar)), Y(O[1] + TOP_LEN * math.sin(ar)), S_DASHED)
d.ksArcByAngle(X(O[0]), Y(O[1]), (TOP_LEN + 30) * K, 90 + HDEG + 22, 90 + HDEG - 22, -1, S_THIN)
d.ksText(X(O[0] + 40), Y(O[1] + 205), 0, 3.4, 0.9, 0, "±22°")
d.ksText(X(O[0] + 62), Y(O[1] + 150), 0, 3.4, 0.9, 0, "α = 12°")
d.ksText(X(O[0] + 86), Y(PL_Z + 125), 0, 4.0, 0.9, 0, "ИМРУВ")
grip_c = (O[0] + ax * RG, O[1] + ay * RG)
d.ksCircle(X(grip_c[0]), Y(grip_c[1]), 1.6, S_MAIN)

# пилот (50-й перцентиль): плечевой сустав (−2; 561) в системе кресла, кисть (340; 220), локоть (86; 245)
SH = fl(-2.0, 561.0)
EL = fl(86.0, 245.0)
HA = fl(340.0, 220.0)
poly(d, [P(SH), P(EL), P(HA)], S_THIN)
for q in (SH, EL, HA):
    d.ksCircle(X(q[0]), Y(q[1]), 1.2, S_MAIN)
d.ksText(X(SH[0]) + 12, Y(SH[1]) + 12, 0, 3.0, 0.9, 0, "плечевой сустав")
d.ksText(X(EL[0]) + 8, Y(EL[1] + 14), 0, 3.0, 0.9, 0, "локоть")
for R in (401, 522):                                   # кольцо досягаемости 401…522
    d.ksArcByAngle(X(SH[0]), Y(SH[1]), R * K, -55, 5, 1, S_DASHED)
d.ksText(X(SH[0]) + 150, Y(SH[1] - 10), 0, 3.0, 0.9, 0, "зона досягаемости, R = 401…522")
d.ksLineSeg(X(EL[0] - 90), Y(535), X(EL[0] + 80), Y(535), S_MAIN)
d.ksText(X(EL[0] + 12), Y(500), 0, 3.0, 0.9, 0, "подлокотник 521…550")
EYE = fl(50 - 780 * math.sin(math.radians(17)), 780 * math.cos(math.radians(17)))
d.ksCircle(X(EYE[0]), Y(EYE[1]), 1.6, S_MAIN)
d.ksText(X(EYE[0]) + 12, Y(EYE[1] + 24), 0, 3.2, 0.9, 0, "глаз (≈1020 над полом)")
d.ksLineSeg(X(EYE[0]), Y(EYE[1]), X(CON_X0 + CON_LEN), Y(700), S_DASHED)

# размеры по ОСТ 1 00396-86
F = (O[0] - 110 * n[0], O[1] - 110 * n[1])       # основание перпендикуляра из O на ось подушки
d.ksLineSeg(X(F[0]), Y(F[1]), X(O[0]), Y(O[1]), S_THIN)
d.ksPointArraw(X(F[0]), Y(F[1]), 282, 1); d.ksPointArraw(X(O[0]), Y(O[1]), 102, 1)
d.ksText(X(F[0]) - 16, Y(F[1] + 22), 78, 3.4, 0.9, 0, "H1 = 110")
L0 = (S0[0] - 110 * n[0], S0[1] - 110 * n[1])
L1p = (F[0] - 110 * n[0], F[1] - 110 * n[1])
d.ksLineSeg(X(S0[0]), Y(S0[1]), X(L0[0]), Y(L0[1]), S_THIN)
d.ksLineSeg(X(F[0]), Y(F[1]), X(L1p[0]) + 4, Y(L1p[1]) - 1, S_THIN)
d.ksLineSeg(X(L0[0]), Y(L0[1]), X(L1p[0]), Y(L1p[1]), S_THIN)
d.ksPointArraw(X(L0[0]), Y(L0[1]), 192, 1); d.ksPointArraw(X(L1p[0]), Y(L1p[1]), 12, 1)
d.ksText(X(L0[0] + 60 * math.cos(TILT)), Y(L0[1] + 60 * math.sin(TILT)) + 5, 12, 3.4, 0.9, 0, "L = 340 (номинал)")
dim_v(SY0, Y(HS), X(-90), "Hs = 328", ext_from=SX)
dim_v(SY0, Y(O[1]), X(100), "506 над полом (O)", ext_from=X(O[0] - 80))
dim_v(SY0, Y(PL_Z), X(172), "411", ext_from=X(PLX0))
dim_v(SY0, Y(TOP_FLOOR), X(470), "380", ext_from=X(CON_X0))
dim_v(SY0, Y(PL_Z + 292.5), X(-150), "704 (верх рукоятки)", ext_from=X(O[0] + ax * TOP_LEN))
dim_h(SX, X(CON_X0), SY0 - 14, "530 (до торца консоли)", ext_from=SY0)

# ================= ВИД СВЕРХУ (X-Z): справа =================
K2 = 0.062
SX2, SY2 = 292.0, 150.0
def X2(x): return SX2 + x * K2
def Z2(z): return SY2 + z * K2
d.ksLineSeg(X2(-110), SY2, X2(1420), SY2, S_AXIS)
d.ksLineSeg(SX2, Z2(-760), SX2, Z2(260), S_AXIS)
d.ksText(X2(-104), SY2 + 3, 0, 3.5, 0.9, 0, "X")
d.ksText(SX2 + 2, Z2(245), 0, 3.5, 0.9, 0, "Z")
d.ksCircle(SX2, SY2, 1.6, S_MAIN)
d.ksText(SX2 - 9, SY2 - 7, 0, 4.2, 0.9, 0, "S")
poly(d, [(X2(-190), Z2(-180)), (X2(530), Z2(-180)), (X2(530), Z2(180)), (X2(-190), Z2(180))], S_MAIN, True)
d.ksText(X2(120), Z2(140), 0, 3.0, 0.9, 0, "кресло правого пилота (360)")
CZ0, CZ1 = -(CON_AXIS + CON_W / 2.0), -(CON_AXIS - CON_W / 2.0)
poly(d, [(X2(CON_X0), Z2(CZ0)), (X2(CON_X0 + CON_LEN), Z2(CZ0)), (X2(CON_X0 + CON_LEN), Z2(CZ1)),
         (X2(CON_X0), Z2(CZ1))], S_MAIN, True)
d.ksLineSeg(X2(CON_X0), Z2(-CON_AXIS), X2(CON_X0 + CON_LEN), Z2(-CON_AXIS), S_AXIS)
d.ksText(X2(CON_X0 + 250), Z2(CZ0 + 22), 0, 3.0, 0.9, 0, "консоль (530)")
CZ = -B1
poly(d, [(X2(PLX0), Z2(CZ - 80)), (X2(CON_X0), Z2(CZ - 80)), (X2(CON_X0), Z2(CZ + 80)), (X2(PLX0), Z2(CZ + 80))], S_DASHED, True)
for cz, nm in ((CZ, "ИМРУВ-1"), (-(2 * CON_AXIS - B1), "ИМРУВ-2 (зеркально)")):
    poly(d, [(X2(OX - 80), Z2(cz - 75)), (X2(OX + 80), Z2(cz - 75)), (X2(OX + 80), Z2(cz + 75)),
             (X2(OX - 80), Z2(cz + 75))], S_MAIN, True)
    d.ksCircle(X2(OX), Z2(cz), 1.8, S_MAIN)
    d.ksText(X2(OX - 22), Z2(cz + 82), 0, 3.2, 0.9, 0, nm)
for a in (-15, 15):
    ar = math.radians(a)
    d.ksLineSeg(X2(OX), Z2(CZ), X2(OX - RG * math.sin(ar)), Z2(CZ - RG * math.cos(ar)), S_DASHED)
d.ksText(X2(OX - 22), Z2(CZ - 45), 0, 3.2, 0.9, 0, "±15°")
dim_v(Z2(0), Z2(-B1), X2(OX) + 100, "B1 = 260", ext_from=X2(OX + 82))
dim_v(Z2(0), Z2(-CON_AXIS), X2(CON_X0 + CON_LEN) + 22, "417 (ось консоли)", ext_from=X2(CON_X0 + CON_LEN))
d.ksText(X2(700), Z2(-620), 0, 4.0, 0.9, 0, "Вид сверху (X-Z)")

# таблица параметров
TX, TY = 25.0, 46.0
rect(d, TX, TY - 42, 200, 42, S_MAIN)
d.ksLineSeg(TX, TY - 10, TX + 200, TY - 10, S_MAIN)
d.ksLineSeg(TX, TY - 21, TX + 200, TY - 21, S_MAIN)
d.ksLineSeg(TX, TY - 32, TX + 200, TY - 32, S_MAIN)
text(d, TX + 3, TY - 7, "L1 = 299 мм   L2 = 381 мм   L = 340 мм (вдоль подушки)   H1 = 110 мм   Hs = 328 мм   B1 = +260 мм   PS = ±100 мм", 3.0, 0, 0)
text(d, TX + 3, TY - 15, "Подушка наклонена к линии пола на 12° (передний конец выше); спинка - 95° к подушке (17° от вертикали)", 3.0, 0, 0)
text(d, TX + 3, TY - 25, "Точка O: 506 мм над полом; опорная плоскость площадки 411 мм над полом (на 31 мм выше верха консоли);", 3.0, 0, 0)
text(d, TX + 3, TY - 30, "верх рукоятки 704 мм над полом; подлокотник 521…550 мм над полом; глаз - около 1020 мм над полом", 3.0, 0, 0)
text(d, TX + 3, TY - 39, "Досягаемость: плечо-хват 489 мм (кольцо 401…522), угол в локте 120° (ГОСТ 21753-76); 5…95-й перц.: 469…518 мм", 3.0, 0, 0)

d.ksSaveDocument(cdw)
d.ksSaveDocumentEx(os.path.join(DWG, NAME + ".pdf"), 0)
d.ksCloseDocument()
print("OST24 SAVED OK")
