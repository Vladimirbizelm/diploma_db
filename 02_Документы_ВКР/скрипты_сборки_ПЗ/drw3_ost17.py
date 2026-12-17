# -*- coding: utf-8 -*-
# Лист «ИМРУВ.463131.001 РЧ — Схема размещения в кабине (ОСТ 1 00396-86)», ред. 17.12.2026.
# Исходные данные — чертёж автора «размещение в кабине» (кресло, консоль 530×800, верх 380 над полом,
# задний торец консоли в 530 мм впереди S, ось консоли в 417 мм от оси кресла) и сообщение автора:
# точка S (пересечение подушки и спинки) — на 328 мм над полом кабины.
from k5lib import *
import os, math
ko = kompas()
DWG = r"C:\Users\vlmbi\AppData\Local\Temp\imruv_def\drawings17"
if not os.path.isdir(DWG):
    os.makedirs(DWG)
try:
    ad = T(ko.ActiveDocument2D())
    if ad: ad.ksCloseDocument()
except Exception: pass

cdw = os.path.join(DWG, "ИМРУВ_Размещение_ОСТ_17.cdw")
d = new_drawing(ko, cdw, fmt=3, horizontal=True, author="Бизяев В.А.", comment="Схема размещения")
set_stamp(ko, d, {2: "ИМРУВ.463131.001 РЧ", 9: "Ручка управления ИМРУВ",
                  10: "Схема размещения в кабине (ОСТ 1 00396-86)", 11: "без масштаба",
                  110: "Бизяев В.А.", 111: "Кафедра 604", 114: "17.12.26"})

HS = 328.0          # S над полом
OX, OY = 340.0, 110.0   # точка O по эргономическому расчёту ПЗ (вперёд от S, над S); O = 438 над полом
PL_X0, PL_Z = 250.0, 15.0   # монтажная площадка: от S до торца консоли, опорная плоскость 343 над полом
TOP_FLOOR = 380.0   # верх консоли над полом
CON_X0, CON_LEN = 530.0, 800.0
CON_W, CON_AXIS = 530.0, 417.0
B1 = 260.0
HDEG, TOP_LEN, RG = 12.0, 174.0, 110.0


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
# ================= ВИД СБОКУ (X-Y): слева, оси через точку S =================
K = 0.115
SX, SY = 72.0, 168.0
def X(x): return SX + x * K
def Y(y): return SY + y * K

d.ksLineSeg(X(-120), SY, X(1400), SY, S_AXIS)
d.ksLineSeg(SX, Y(-380), SX, Y(360), S_AXIS)
d.ksText(X(-116), SY + 3, 0, 3.5, 0.9, 0, "X")
d.ksText(SX + 2, Y(345), 0, 3.5, 0.9, 0, "Y")
d.ksCircle(SX, SY, 1.6, S_MAIN)
d.ksText(SX - 9, SY - 6, 0, 4.2, 0.9, 0, "S")

# пол, кресло (по чертежу «размещение в кабине»: подушка 530, спинка 630 под 98°45')
d.ksLineSeg(X(-120), Y(-HS), X(1400), Y(-HS), S_MAIN)
d.ksText(X(-115), Y(-HS) - 7, 0, 3.0, 0.9, 0, "пол кабины")
poly(d, [(X(0), Y(-HS)), (X(CON_X0), Y(-HS)), (X(CON_X0), Y(-HS + 200)), (X(0), Y(-HS + 200))], S_MAIN, True)
d.ksText(X(150), Y(-HS + 95), 0, 3.2, 0.9, 0, "подушка кресла (530)")
bk = math.radians(98.75 - 90.0)     # наклон спинки назад от вертикали
d.ksLineSeg(X(0), SY, X(-630 * math.sin(bk)), SY + 630 * math.cos(bk) * K, S_MAIN)
d.ksText(X(-58), SY + 125, 0, 3.2, 0.9, 0, "спинка (630,")
d.ksText(X(-58), SY + 108, 0, 3.2, 0.9, 0, "98°45')")
# консоль: 530…1330 вперёд от S, верх 380 над полом
poly(d, [(X(CON_X0), Y(-HS)), (X(CON_X0 + CON_LEN), Y(-HS)), (X(CON_X0 + CON_LEN), Y(-HS + TOP_FLOOR)),
         (X(CON_X0), Y(-HS + TOP_FLOOR))], S_MAIN, True)
d.ksText(X(CON_X0 + 120), Y(-HS + 150), 0, 3.2, 0.9, 0, "центральная консоль (800×530, верх 380 над полом)")
d.ksLineSeg(X(CON_X0 + CON_LEN), Y(-HS + TOP_FLOOR), X(CON_X0 + CON_LEN), Y(190), S_MAIN)
d.ksText(X(CON_X0 + CON_LEN) + 3, Y(200), 0, 3.0, 0.9, 0, "приборная доска")

# ИМРУВ: O — (440; 147) от S; верх рукоятки 276 над опорной плоскостью
poly(d, [(X(PL_X0), Y(PL_Z - 8)), (X(CON_X0), Y(PL_Z - 8)), (X(CON_X0), Y(PL_Z)), (X(PL_X0), Y(PL_Z))], S_DASHED, True)
d.ksText(X(PL_X0 - 70), Y(PL_Z - 24), 0, 3.0, 0.9, 0, "монтажная площадка (построить): опорная плоскость 343 над полом")
d.ksCircle(X(OX), Y(OY), 1.8, S_MAIN)
d.ksText(X(OX) + 3, Y(OY) + 5, 0, 3.6, 0.9, 0, "O")
hx = math.radians(HDEG)
tx = OX + TOP_LEN * math.sin(hx)
ty = OY + TOP_LEN * math.cos(hx)
w2 = 20.0
perp = (math.cos(hx), -math.sin(hx))
p_ox, p_oy, p_tx, p_ty = X(OX), Y(OY), X(tx), Y(ty)
poly(d, [(p_ox + perp[0] * w2 * K, p_oy + perp[1] * w2 * K),
         (p_tx + perp[0] * w2 * K, p_ty + perp[1] * w2 * K),
         (p_tx - perp[0] * w2 * K, p_ty - perp[1] * w2 * K),
         (p_ox - perp[0] * w2 * K, p_oy - perp[1] * w2 * K)], S_MAIN, True)
poly(d, [(X(OX - 80), Y(OY - 95)), (X(OX + 80), Y(OY - 95)), (X(OX + 80), Y(OY)), (X(OX - 80), Y(OY))], S_DASHED)
d.ksLineSeg(X(OX), Y(OY), X(OX), Y(OY + TOP_LEN + 50), S_DASHED)
for a in (-22, 22):
    ar = math.radians(90 + HDEG + a)
    d.ksLineSeg(X(OX), Y(OY), X(OX + TOP_LEN * math.cos(ar)), Y(OY + TOP_LEN * math.sin(ar)), S_DASHED)
d.ksArcByAngle(X(OX), Y(OY), TOP_LEN * K, 90 + HDEG - 22, 90 + HDEG + 22, 1, S_THIN)
d.ksText(X(OX) + 22, Y(OY + 150), 0, 3.4, 0.9, 0, "α = 12°")
d.ksText(X(OX) - 120, Y(OY + 60), 0, 3.4, 0.9, 0, "±22°")
d.ksText(X(OX) - 42, Y(OY + 45), 0, 4.0, 0.9, 0, "ИМРУВ")
# вынос: центр хвата
d.ksCircle(X(tx), Y(ty - RG * 0), 1.4, S_THIN)
d.ksText(X(560), Y(330), 0, 4.0, 0.9, 0, "Вид сбоку (X-Y)")

# размеры по ОСТ 1 00396-86
dim_v(SY, Y(OY), X(OX) - 70, "H1 = 110", ext_from=X(OX) - 85)
dim_h(SX, X(OX), Y(-HS) - 14, "L = 340 (номинал)", ext_from=SY)
for L in (276, 358):                                   # центр хвата 417 ± 41
    d.ksLineSeg(X(L), Y(OY - 3), X(L), Y(-HS) + 0, S_THIN)
dim_v(Y(-HS), SY, X(-90), "Hs = 328", ext_from=X(-100))
dim_v(Y(-HS), Y(OY), X(640), "438 над полом (O)", ext_from=X(560))
dim_v(Y(-HS), Y(-HS + TOP_FLOOR), X(460), "380", ext_from=X(CON_X0))
dim_v(Y(-HS), Y(PL_Z), X(PL_X0) - 60, "343", ext_from=X(PL_X0))
dim_h(SX, X(CON_X0), Y(-HS) - 30, "530 (до торца консоли)", ext_from=Y(-HS))
d.ksText(X(OX + 20), Y(OY - 50), 0, 3.0, 0.9, 0, "основание 160×150 (4×М6)")

# ================= ВИД СВЕРХУ (X-Z): справа =================
K2 = 0.062
SX2, SY2 = 268.0, 150.0
def X2(x): return SX2 + x * K2
def Z2(z): return SY2 + z * K2
d.ksLineSeg(X2(-120), SY2, X2(1420), SY2, S_AXIS)
d.ksLineSeg(SX2, Z2(-760), SX2, Z2(260), S_AXIS)
d.ksText(X2(-116), SY2 + 3, 0, 3.5, 0.9, 0, "X")
d.ksText(SX2 + 2, Z2(245), 0, 3.5, 0.9, 0, "Z")
d.ksCircle(SX2, SY2, 1.6, S_MAIN)
d.ksText(SX2 - 9, SY2 - 7, 0, 4.2, 0.9, 0, "S")
# кресло правого пилота (спинка сзади S, подушка вперёд до 530)
poly(d, [(X2(-630 * math.sin(bk) - 60), Z2(-180)), (X2(530), Z2(-180)), (X2(530), Z2(180)),
         (X2(-630 * math.sin(bk) - 60), Z2(180))], S_MAIN, True)
d.ksText(X2(330), Z2(140), 0, 3.0, 0.9, 0, "кресло правого")
d.ksText(X2(330), Z2(110), 0, 3.0, 0.9, 0, "пилота (360)")
# консоль: ширина 530, ось на −417 от оси кресла
CZ0, CZ1 = -(CON_AXIS + CON_W / 2.0), -(CON_AXIS - CON_W / 2.0)
poly(d, [(X2(CON_X0), Z2(CZ0)), (X2(CON_X0 + CON_LEN), Z2(CZ0)), (X2(CON_X0 + CON_LEN), Z2(CZ1)),
         (X2(CON_X0), Z2(CZ1))], S_MAIN, True)
d.ksLineSeg(X2(CON_X0), Z2(-CON_AXIS), X2(CON_X0 + CON_LEN), Z2(-CON_AXIS), S_AXIS)
d.ksText(X2(CON_X0 + 250), Z2(CZ0 + 22), 0, 3.0, 0.9, 0, "консоль (530)")
# ИМРУВ правого пилота: B1 = 260; второй агрегат — зеркально для левого пилота
CZ = -B1
poly(d, [(X2(PL_X0), Z2(CZ - 75)), (X2(CON_X0), Z2(CZ - 75)), (X2(CON_X0), Z2(CZ + 75)), (X2(PL_X0), Z2(CZ + 75))], S_DASHED, True)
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
TX, TY = 25.0, 44.0
rect(d, TX, TY - 32, 372, 32, S_MAIN)
d.ksLineSeg(TX, TY - 10, TX + 372, TY - 10, S_MAIN)
d.ksLineSeg(TX, TY - 21, TX + 372, TY - 21, S_MAIN)
text(d, TX + 4, TY - 7, "L1 = 276 мм   L2 = 358 мм   L = 340 мм   H1 = 110 мм   Hs = 328 мм   B1 = +260 мм   PS = ±100 мм", 3.1, 0, 0)
text(d, TX + 4, TY - 15, "Точка O: 438 мм над полом; опорная плоскость 343 мм над полом; верх рукоятки 619 мм над полом", 3.1, 0, 0)
text(d, TX + 4, TY - 25, "Досягаемость (50-й перц.): расстояние плечо–хват 439 мм (кольцо 401…522), угол в локте 102° (ГОСТ 21753-76);", 3.1, 0, 0)
text(d, TX + 4, TY - 31, "консоль по чертежу кабины 530×800 (верх 380 над полом); торец консоли в 530 мм впереди S — площадку продлить назад до X = 250", 3.1, 0, 0)

d.ksSaveDocument(cdw)
d.ksSaveDocumentEx(os.path.join(DWG, "ИМРУВ_Размещение_ОСТ_17.pdf"), 0)
raster(d, os.path.join(DWG, "ost17.png"))
print("OST17 SAVED OK")
