# -*- coding: utf-8 -*-
# Лист 3. Схема размещения ИМРУВ в кабине Ка-226Т по ОСТ 1 00396-86 (А3)
from k5lib import *
import os, math
ko = kompas()
DWG = r"C:\Users\vlmbi\AppData\Local\Temp\imruv_def\drawings"

try:
    ad = T(ko.ActiveDocument2D())
    if ad: ad.ksCloseDocument()
except Exception: pass

cdw = os.path.join(DWG, "ИМРУВ_Размещение_ОСТ_2.cdw")
d = new_drawing(ko, cdw, fmt=3, horizontal=True, author="Бизяев В.А.", comment="Схема размещения")
set_stamp(ko, d, {
    2: "ИМРУВ.463131.001 РЧ",
    9: "Ручка управления ИМРУВ",
    10: "Схема размещения в кабине (ОСТ 1 00396-86)",
    11: "без масштаба",
    110: "Бизяев В.А.",
    111: "Кафедра 604",
    114: "15.12.26",
})

def dim_h(d, x1, x2, yd, txt, ext_from=None):
    if ext_from is not None:
        d.ksLineSeg(x1, ext_from, x1, yd + (-2 if yd < ext_from else 2), S_THIN)
        d.ksLineSeg(x2, ext_from, x2, yd + (-2 if yd < ext_from else 2), S_THIN)
    d.ksLineSeg(x1, yd, x2, yd, S_THIN)
    d.ksPointArraw(x1, yd, 180, 1); d.ksPointArraw(x2, yd, 0, 1)
    d.ksText((x1+x2)/2.0 - len(txt)*1.1, yd + 1.3, 0, 3.4, 0.9, 0, txt)

def dim_v(d, y1, y2, xd, txt, ext_from=None):
    if ext_from is not None:
        d.ksLineSeg(ext_from, y1, xd + (-2 if xd < ext_from else 2), y1, S_THIN)
        d.ksLineSeg(ext_from, y2, xd + (-2 if xd < ext_from else 2), y2, S_THIN)
    d.ksLineSeg(xd, y1, xd, y2, S_THIN)
    d.ksPointArraw(xd, y1, 270, 1); d.ksPointArraw(xd, y2, 90, 1)
    d.ksText(xd + 1.6, (y1+y2)/2.0 - len(txt)*1.1, 90, 3.4, 0.9, 0, txt)

d.ksOpenView(0)
# ================= ВИД СБОКУ (X-Y): слева, оси через точку S =================
K = 0.28          # мм листа на мм натуры
SX, SY = 80.0, 100.0
def X(x): return SX + x*K
def Y(y): return SY + y*K

# Оси X_S (вперёд) и Y_S (вверх) через точку S
d.ksLineSeg(X(-80), SY, X(720), SY, S_AXIS)
d.ksLineSeg(SX, Y(-40), SX, Y(640), S_AXIS)
d.ksText(X(-76), SY + 3, 0, 3.5, 0.9, 0, "X")
d.ksText(SX + 2, Y(630), 0, 3.5, 0.9, 0, "Y")
d.ksCircle(SX, SY, 1.6, S_MAIN)
d.ksText(SX - 7, SY - 7, 0, 4.2, 0.9, 0, "S")
# отметки уровней подушки и пола
d.ksLineSeg(X(-40), Y(480), X(640), Y(480), S_THIN)
d.ksText(X(-38), Y(500), 0, 3.0, 0.9, 0, "подушка кресла (Hs = 480)")

# ИМРУВ: O — 340 вперёд от S, 110 над S (590 над полом)
OX, OY = 340, 110
d.ksCircle(X(OX), Y(OY), 1.8, S_MAIN)
hdeg = 12
top_len = 174.0
tx = OX + top_len*math.sin(math.radians(hdeg))
ty = OY + top_len*math.cos(math.radians(hdeg))
hx = math.radians(hdeg)
w2 = 18.0
perp = (math.cos(hx), -math.sin(hx))
p_ox, p_oy = X(OX), Y(OY)
p_tx, p_ty = X(tx), Y(ty)
poly(d, [
    (p_ox + perp[0]*w2*K, p_oy + perp[1]*w2*K),
    (p_tx + perp[0]*w2*K, p_ty + perp[1]*w2*K),
    (p_tx - perp[0]*w2*K, p_ty - perp[1]*w2*K),
    (p_ox - perp[0]*w2*K, p_oy - perp[1]*w2*K)], S_MAIN, True)
# Основание 150 мм (штриховое) и консоль (495 над полом)
poly(d, [(X(OX-75), Y(OY-95)), (X(OX+75), Y(OY-95)), (X(OX+75), Y(OY)), (X(OX-75), Y(OY))], S_DASHED)
d.ksLineSeg(X(OX-110), Y(15), X(OX+130), Y(15), S_MAIN)
d.ksText(X(OX-100), Y(32), 0, 3.0, 0.9, 0, "консоль (монт. плоскость 495 над полом)")
# Дуги полного хода ±22° от вертикали
d.ksLineSeg(X(OX), Y(OY), X(OX), Y(OY + top_len + 55), S_DASHED)
for a in (-22, 22):
    ar = math.radians(90 + hdeg + a)
    d.ksLineSeg(X(OX), Y(OY), X(OX + top_len*math.cos(ar)), Y(OY + top_len*math.sin(ar)), S_DASHED)
d.ksArcByAngle(X(OX), Y(OY), top_len*K, 90+hdeg-22, 90+hdeg+22, 1, S_THIN)
d.ksText(X(OX) + 12, Y(OY + 135), 0, 3.4, 0.9, 0, "α = 12°")
d.ksText(X(OX) - 60, Y(OY + 95), 0, 3.4, 0.9, 0, "±22°")
d.ksText(X(OX) - 30, Y(OY + 55), 0, 4.0, 0.9, 0, "ИМРУВ")
d.ksText(X(600), Y(-30), 0, 4.0, 0.9, 0, "Вид сбоку (X-Y)")

# Размеры по ОСТ 1 00396-86
dim_v(d, SY, Y(OY), X(OX) - 60, "H1 = 110", ext_from=X(OX) - 45)
dim_v(d, Y(480), Y(OY + top_len*math.cos(math.radians(hdeg))), X(660), "590 над полом (O)", ext_from=None)
dim_h(d, SX, X(OX), Y(-28), "L = 340 (номинал)", ext_from=SY)
for L in (276, 358):
    d.ksLineSeg(X(L), Y(-6), X(L), Y(24), S_THIN)
dim_h(d, X(276), X(358), Y(-44), "82")
dim_h(d, SX, X(276), Y(-58), "L1 = 276")
dim_h(d, SX, X(358), Y(-72), "L2 = 358")
# Приборная доска: зона 700..1100 над полом, ~700 от S
d.ksLineSeg(X(700), Y(300), X(700), Y(660), S_MAIN)
d.ksText(X(690), Y(680), 0, 3.0, 0.9, 0, "приборная доска")

# ================= ВИД СВЕРХУ (X-Z): справа, К = 0.22 =================
K2 = 0.16
SX2, SY2 = 292.0, 190.0
def X2(x): return SX2 + x*K2
def Z2(z): return SY2 + z*K2
d.ksLineSeg(X2(-80), SY2, X2(520), SY2, S_AXIS)
d.ksLineSeg(SX2, Z2(-420), SX2, Z2(240), S_AXIS)
d.ksText(X2(-76), SY2 + 3, 0, 3.5, 0.9, 0, "X")
d.ksText(SX2 + 2, Z2(235), 0, 3.5, 0.9, 0, "Z")
d.ksCircle(SX2, SY2, 1.6, S_MAIN)
d.ksText(SX2 - 7, SY2 - 7, 0, 4.2, 0.9, 0, "S")
# Ось симметрии кабины
d.ksLineSeg(X2(-60), Z2(-300), X2(520), Z2(-300), S_THIN)
d.ksText(X2(150), Z2(-285), 0, 3.0, 0.9, 0, "ось симметрии кабины")
# Кресло (ширина бёдер 360)
d.ksLineSeg(X2(-10), Z2(-180), X2(420), Z2(-180), S_MAIN)
d.ksLineSeg(X2(-10), Z2(180), X2(420), Z2(180), S_MAIN)
d.ksLineSeg(X2(420), Z2(-180), X2(420), Z2(180), S_MAIN)
d.ksText(X2(170), Z2(192), 0, 3.0, 0.9, 0, "кресло (360)")
# Консоль: ширина 280, центр B1 = 260 влево от S
CZ = -260
d.ksLineSeg(X2(240), Z2(CZ-140), X2(240), Z2(CZ+140), S_MAIN)
d.ksLineSeg(X2(390), Z2(CZ-140), X2(390), Z2(CZ+140), S_MAIN)
d.ksLineSeg(X2(240), Z2(CZ-140), X2(390), Z2(CZ-140), S_MAIN)
d.ksLineSeg(X2(240), Z2(CZ+140), X2(390), Z2(CZ+140), S_MAIN)
d.ksText(X2(250), Z2(CZ - 158), 0, 3.0, 0.9, 0, "консоль (280)")
# ИМРУВ основание 150х150, дуга рыскания ±15 (радиус 110)
d.ksCircle(X2(340), Z2(CZ), 1.8, S_MAIN)
poly(d, [(X2(340-75), Z2(CZ-75)), (X2(340+75), Z2(CZ-75)), (X2(340+75), Z2(CZ+75)), (X2(340-75), Z2(CZ+75))], S_MAIN, True)
d.ksLineSeg(X2(340), Z2(CZ), X2(340), Z2(CZ - 110 - 30), S_DASHED)
for a in (-15, 15):
    ar = math.radians(a)
    d.ksLineSeg(X2(340), Z2(CZ), X2(340 - 110*math.sin(ar)), Z2(CZ - 110*math.cos(ar)), S_DASHED)
d.ksArcByAngle(X2(340), Z2(CZ), 110*K2, 75, 105, 1, S_THIN)
d.ksText(X2(340) - 34, Z2(CZ + 80), 0, 3.4, 0.9, 0, "±15°")
dim_v(d, Z2(0), Z2(-260), X2(340) + 48, "B1 = 260", ext_from=X2(340))
d.ksText(X2(430), Z2(-345), 0, 4.0, 0.9, 0, "Вид сверху (X-Z)")

# Таблица параметров размещения по ОСТ 1 00396-86 (низ листа)
TX, TY = 25.0, 42.0
rect(d, TX, TY - 28, 372, 28, S_MAIN)
d.ksLineSeg(TX, TY - 10, TX + 372, TY - 10, S_MAIN)
d.ksLineSeg(TX, TY - 19, TX + 372, TY - 19, S_MAIN)
text(d, TX + 4, TY - 7,  "L1 = 276 мм   L2 = 358 мм   H1 = 110 мм   Hs = 480 мм   B1 = +260 мм   PS = ±100 мм", 3.2, 0, 0)
text(d, TX + 4, TY - 15, "α1 = α2 = ±22° (тангаж), рыскание ±15°, наклон оси рукоятки α = 12° назад", 3.2, 0, 0)
text(d, TX + 4, TY - 24, "Досягаемость (50-й перц.): L = 439 мм — в кольце 401…522 мм; угол в локте 102° (ГОСТ 21753-76)", 3.2, 0, 0)

d.ksSaveDocument(cdw)
d.ksSaveDocumentEx(os.path.join(DWG, "ИМРУВ_Размещение_ОСТ_2.pdf"), 0)
raster(d, os.path.join(DWG, "ost.png"))
print("DRW3 SAVED OK")
