# -*- coding: utf-8 -*-
# Лист «Размещение в кабине — вид сбоку (до и после)», ред. 24.12.2026.
# Вариант чертежа автора «имрув_размещение_вид_сбоку_до_после.cdw» с уточнённой геометрией кресла
# (сообщение автора 24.12.2026): подушка наклонена к линии пола на 12° (передний конец выше),
# спинка — 95° к подушке (17° от вертикали), точка S — 328 мм над полом.
# Координаты кресла (X — вдоль подушки, Y — перпендикулярно подушке) пересчитаны в систему пола:
#   x = X·cos 12° − Y·sin 12°;   H = 328 + Y·cos 12° + X·sin 12°.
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

NAME = "имрув_размещение_вид_сбоку_до_после_24.12"
cdw = os.path.join(DWG, NAME + ".cdw")
d = new_drawing(ko, cdw, fmt=0, horizontal=True, author="Бизяев В.А.", comment="Размещение в кабине")
set_stamp(ko, d, {2: "ИМРУВ.463131.001 Р4", 9: "Размещение в кабине",
                  10: "Вид сбоку (до и после)", 11: "1:3",
                  110: "Бизяев В.А.", 111: "Кафедра 604", 114: "24.12.26"})

HS = 328.0
TILT = math.radians(12.0)
BACK = math.radians(95.0)
n = (-math.sin(TILT), math.cos(TILT))
b = (math.cos(TILT + BACK), math.sin(TILT + BACK))
f = (math.cos(TILT + BACK - math.pi / 2), math.sin(TILT + BACK - math.pi / 2))
K = 1.0 / 3.0


def fl(X, Y):
    return (X * math.cos(TILT) - Y * math.sin(TILT), HS + Y * math.cos(TILT) + X * math.sin(TILT))


def leader(x0, y0, x1, y1, s, right=True, h=5.0):
    d.ksLineSeg(x0, y0, x1, y1, S_THIN)
    d.ksPointArraw(x0, y0, math.degrees(math.atan2(y0 - y1, x0 - x1)), 1)
    d.ksLineSeg(x1, y1, x1 + (len(s) * h * 0.56 if right else -len(s) * h * 0.56), y1, S_THIN)
    d.ksText(x1 + (1.5 if right else -len(s) * h * 0.56 - 1.5), y1 + 1.2, 0, h, 0.9, 0, s)


def dim_h(x1, x2, yd, txt, ext_from=None):
    if ext_from is not None:
        d.ksLineSeg(x1, ext_from, x1, yd + (-3 if yd < ext_from else 3), S_THIN)
        d.ksLineSeg(x2, ext_from, x2, yd + (-3 if yd < ext_from else 3), S_THIN)
    d.ksLineSeg(x1, yd, x2, yd, S_THIN)
    d.ksPointArraw(x1, yd, 180, 1); d.ksPointArraw(x2, yd, 0, 1)
    d.ksText((x1 + x2) / 2.0 - len(txt) * h5 * 0.56, yd + 2.5, 0, h5, 0.9, 0, txt)


def dim_v(y1, y2, xd, txt, ext_from=None):
    if ext_from is not None:
        d.ksLineSeg(ext_from, y1, xd + (-3 if xd < ext_from else 3), y1, S_THIN)
        d.ksLineSeg(ext_from, y2, xd + (-3 if xd < ext_from else 3), y2, S_THIN)
    d.ksLineSeg(xd, y1, xd, y2, S_THIN)
    d.ksPointArraw(xd, y1, 270, 1); d.ksPointArraw(xd, y2, 90, 1)
    d.ksText(xd + 2.5, (y1 + y2) / 2.0 - len(txt) * h5 * 0.56, 90, h5, 0.9, 0, txt)


h5 = 5.0
d.ksOpenView(0)
SY0 = 210.0


def view(SX, title, after):
    def X(x): return SX + x * K
    def Y(h): return SY0 + h * K
    def P(p): return X(p[0]), Y(p[1])

    d.ksText(X(450), Y(1500), 0, 9.0, 0.9, 0, title)
    # пол
    d.ksLineSeg(X(-260), SY0, X(1420), SY0, S_MAIN)
    d.ksText(X(-255), SY0 - 10, 0, 5.0, 0.9, 0, "пол кабины")
    # кресло
    S0 = (0.0, HS)
    C1 = (S0[0] + 530 * math.cos(TILT), S0[1] + 530 * math.sin(TILT))
    poly(d, [P(S0), P(C1), P((C1[0] - 80 * n[0], C1[1] - 80 * n[1])), P((S0[0] - 80 * n[0], S0[1] - 80 * n[1]))], S_MAIN, True)
    B1p = (S0[0] + 630 * b[0], S0[1] + 630 * b[1])
    Sf = (S0[0] + 60 * f[0], S0[1] + 60 * f[1])
    B2p = (B1p[0] + 60 * f[0], B1p[1] + 60 * f[1])
    poly(d, [P(S0), P(B1p), P(B2p), P(Sf)], S_MAIN, True)
    d.ksLineSeg(X(60), Y(S0[1] - 80 * n[1]), X(60), SY0, S_THIN)
    d.ksLineSeg(X(430), Y(295), X(430), SY0, S_THIN)
    d.ksLineSeg(X(-200), Y(HS), X(20), Y(HS), S_THIN)
    d.ksArcByAngle(X(0), Y(HS), 240 * K, 0, 12, 1, S_THIN)
    d.ksText(X(150), Y(HS - 38), 0, 6.0, 0.9, 0, "12°")
    d.ksArcByAngle(X(0), Y(HS), 150 * K, 12, 107, 1, S_THIN)
    d.ksText(X(-20), Y(HS + 190), 0, 6.0, 0.9, 0, "95°")
    d.ksCircle(X(0), Y(HS), 2.2, S_MAIN)
    leader(X(B2p[0] - 30), Y(B2p[1] - 30), X(B2p[0] + 240), Y(1010), "кресло пилота")
    leader(X(0), Y(HS), X(60), Y(HS + 230), "точка S")
    dim_v(SY0, Y(HS), X(-120), "328", ext_from=X(-150))
    dim_h(X(B2p[0]), X(0), SY0 - 22, "спинка 630", ext_from=SY0)
    dim_h(X(0), X(C1[0]), SY0 - 45, "подушка 530", ext_from=SY0)
    # консоль
    poly(d, [(X(530), SY0), (X(1330), SY0), (X(1330), Y(380)), (X(530), Y(380))], S_MAIN, True)
    d.ksText(X(620), Y(60), 0, 6.0, 0.9, 0, "центральная консоль")
    dim_v(SY0, Y(380), X(1390), "380", ext_from=X(1330))
    dim_h(X(530), X(1330), SY0 - 22, "800", ext_from=SY0)
    dim_h(X(0), X(530), SY0 - 68, "530 (от S до торца консоли)", ext_from=SY0)
    if not after:
        # ДО: ручка РППУ на существующей консоли — впереди зоны досягаемости
        d.ksLineSeg(X(900), Y(380), X(900 - 90 * math.sin(math.radians(12))), Y(380 + 90 / math.cos(math.radians(12))), S_MAIN)
        poly(d, [(X(900 - 90 * math.sin(math.radians(12)) - 11), Y(380 + 90 / math.cos(math.radians(12)))),
                 (X(900 - 90 * math.sin(math.radians(12)) + 11), Y(380 + 90 / math.cos(math.radians(12)))),
                 (X(900 - 60 * math.sin(math.radians(12)) + 11), Y(380 + 60 / math.cos(math.radians(12)))),
                 (X(900 - 60 * math.sin(math.radians(12)) - 11), Y(380 + 60 / math.cos(math.radians(12))))], S_MAIN, True)
        leader(X(880), Y(455), X(820), Y(640), "РППУ (штатная ручка)")
        dim_h(X(0), X(900), SY0 - 91, "около 900 до рукоятки РППУ", ext_from=SY0)
        d.ksText(X(150), Y(1320), 0, 6.0, 0.9, 0, "Штатная ручка РППУ на консоли - вне зоны")
        d.ksText(X(150), Y(1240), 0, 6.0, 0.9, 0, "досягаемости при опоре предплечья (около 600 мм)")
    else:
        # ПОСЛЕ: монтажная площадка на заднем торце консоли (опорная плоскость 411 над полом) и ИМРУВ
        poly(d, [(X(245), Y(403)), (X(530), Y(403)), (X(530), Y(411)), (X(245), Y(411))], S_DASHED, True)
        O = fl(340.0, 110.0)
        poly(d, [(X(O[0] - 80), Y(411)), (X(O[0] + 80), Y(411)), (X(O[0] + 80), Y(421)), (X(O[0] - 80), Y(421))], S_MAIN)
        poly(d, [(X(O[0] - 75), Y(421)), (X(O[0] + 75), Y(421)), (X(O[0] + 75), Y(568)), (X(O[0] - 75), Y(568))], S_MAIN, True)
        d.ksCircle(X(O[0]), Y(O[1]), 2.2, S_MAIN)
        hx = math.radians(12.0)
        ax, ay, px, py = -math.sin(hx), math.cos(hx), math.cos(hx), math.sin(hx)
        d.ksLineSeg(X(O[0] + ax * 62), Y(O[1] + ay * 62), X(O[0] + ax * 85.5), Y(O[1] + ay * 85.5), S_MAIN)

        def grip(z_lo, z_hi, half):
            pts = []
            for t, s in ((z_lo, -1), (z_hi, -1), (z_hi, 1), (z_lo, 1)):
                c = (O[0] + ax * (t + 411 - O[1]), O[1] + ay * (t + 411 - O[1]))
                pts.append((X(c[0] + px * half * s), Y(c[1] + py * half * s)))
            poly(d, pts, S_MAIN, True)

        grip(180.5, 276.5, 18)
        grip(276.5, 292.5, 14)
        d.ksArcByAngle(X(O[0]), Y(O[1]), 300 * K, 124, 56, -1, S_THIN)
        d.ksText(X(O[0] + 95), Y(O[1] + 235), 0, 6.0, 0.9, 0, "22°")
        leader(X(O[0] + 75), Y(O[1] + 60), X(O[0] + 290), Y(930), "ИМРУВ: тангаж, крен, рыскание, скоба общего шага")
        # размеры
        d.ksLineSeg(X(0), Y(HS), X(O[0] - 110 * n[0]), Y(O[1] - 110 * n[1]), S_THIN)
        d.ksLineSeg(X(O[0] - 110 * n[0]), Y(O[1] - 110 * n[1]), X(O[0]), Y(O[1]), S_THIN)
        d.ksPointArraw(X(0), Y(HS), 192, 1); d.ksPointArraw(X(O[0] - 110 * n[0]), Y(O[1] - 110 * n[1]), 12, 1)
        d.ksText(X(130), Y(HS + 52), 12, h5, 0.9, 0, "340 (вдоль подушки)")
        d.ksText(X(O[0] - 40), Y(O[1] - 30), 78, h5, 0.9, 0, "110")
        dim_v(SY0, Y(O[1]), X(560), "506", ext_from=X(O[0] + 18))
        dim_v(SY0, Y(411), X(215), "411", ext_from=X(245))
        dim_v(SY0, Y(704), X(470), "704", ext_from=X(O[0] + ax * 197.5))
        dim_h(X(0), X(O[0]), SY0 - 91, "310 (по горизонтали)", ext_from=SY0)
        d.ksText(X(560), Y(760), 0, 6.0, 0.9, 0, "Монтажная площадка на заднем торце консоли:")
        d.ksText(X(560), Y(680), 0, 6.0, 0.9, 0, "опорная плоскость 411 над полом (на 31 выше")
        d.ksText(X(560), Y(600), 0, 6.0, 0.9, 0, "верха консоли), 290×160, 4×М6")
        d.ksText(X(560), Y(-150), 0, 6.0, 0.9, 0, "XS - вдоль линии подушки (12° к линии пола)")


view(110.0, "до", False)
view(670.0, "после", True)

d.ksSaveDocument(cdw)
d.ksSaveDocumentEx(os.path.join(DWG, NAME + ".pdf"), 0)
d.ksCloseDocument()
print("DOPOSLE24 SAVED OK")
