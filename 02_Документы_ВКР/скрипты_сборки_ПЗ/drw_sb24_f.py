# -*- coding: utf-8 -*-
# sb_f.py: виды на место, габаритные размеры и технические требования на сборочном чертеже ИМРУВ.463131.001 СБ.
import os, sys
sys.path.insert(0, r"C:\Users\vlmbi\AppData\Local\Temp\imruv_def")
from k5lib import *

ko = kompas()
OUT = r"C:\Users\vlmbi\AppData\Local\Temp\pz24\dwg"
cdw = os.path.join(OUT, "ИМРУВ_463131_001_СБ_24.12.cdw")
d = T(ko.Document2D()); d.ksOpenDocument(cdw, True)
vs = views(ko, d)
for v in vs:
    print("view", v["name"], v["x"], v["y"])
    pos = None
    if "Главный" in v["name"]:
        pos = (110.0, 135.0)
    elif v["name"].startswith("Сверху") and v["scale"] == 0.5:
        pos = (110.0, 60.0)
    if pos:
        vp = struct(ko, 8)
        d.ksGetObjParam(v["ref"], vp, ALLPARAM)
        vp.x, vp.y = pos
        d.ksSetObjParam(v["ref"], vp, ALLPARAM)

d.ksOpenView(0)
it = T(ko.GetIterator()); it.ksCreateIterator(ALL_OBJ, 0)
ref = it.ksMoveIterator("F")
while ref:
    nxt = it.ksMoveIterator("N")
    t = d.ksGetObjParam(ref, None, -1)
    if t in (1, 4):
        d.ksDeleteObj(ref)
    ref = nxt
it.ksDeleteIterator()
h5 = 5.0
T_ = lambda x, y, s, a=0, h=h5: d.ksText(x, y, a, h, 0.9, 0, s)


def dim_h(x1, x2, yd, txt):
    d.ksLineSeg(x1, yd, x2, yd, S_MAIN)
    d.ksPointArraw(x1, yd, 180, 1); d.ksPointArraw(x2, yd, 0, 1)
    T_((x1 + x2) / 2.0 - len(txt) * h5 * 0.27, yd + 1.5, txt)


def dim_v(y1, y2, xd, txt):
    d.ksLineSeg(xd, y1, xd, y2, S_MAIN)
    d.ksPointArraw(xd, y1, 270, 1); d.ksPointArraw(xd, y2, 90, 1)
    d.ksText(xd + 1.5, (y1 + y2) / 2.0 - len(txt) * h5 * 0.27, 90, h5, 0.9, 0, txt)


# главный вид: опорная плоскость y = 135, ось x = 110, М 1:2
FY = 135.0
d.ksLineSeg(70, FY, 150, FY, S_MAIN)          # опорная плоскость
d.ksLineSeg(70, FY + 146.25, 155, FY + 146.25, S_MAIN)  # уровень верха рукоятки
d.ksLineSeg(150, FY, 158, FY, S_MAIN)
dim_v(FY, FY + 146.25, 155, "292,5")
d.ksLineSeg(110 - 40, FY - 4, 110 - 40, FY - 12, S_MAIN)
d.ksLineSeg(110 + 40, FY - 4, 110 + 40, FY - 12, S_MAIN)
dim_h(110 - 40, 110 + 40, FY - 10, "160")
T_(112, FY + 75, "А", h=7.0)
# вид сверху: центр (110, 60), плита 160 x 150
TX, TY = 110.0, 60.0
d.ksLineSeg(TX - 40, TY - 80, TX - 40, TY - 82 + 2, S_MAIN)
d.ksLineSeg(TX - 40, TY - 75, TX - 40, TY - 80, S_MAIN)
d.ksLineSeg(TX + 40, TY - 75, TX + 40, TY - 80, S_MAIN)
dim_h(TX - 40, TX + 40, TY - 77, "160")
d.ksLineSeg(TX - 40, TY - 75, TX - 47, TY - 75, S_MAIN)
d.ksLineSeg(TX - 40, TY + 75, TX - 47, TY + 75, S_MAIN)
dim_v(TY - 75, TY + 75, TX - 44, "150")
d.ksLineSeg(TX - 40, TY - 75, TX - 40, TY - 80, S_MAIN)

TT = ["Технические требования",
      "1. Углы отклонения рукоятки от нейтрали: тангаж и крен - плюс-минус 22 и 20 град.,",
      "   одновременно; рыскание - плюс-минус 15 град.; скоба общего шага - плюс-минус 12 мм.",
      "2. Усилия управления на рукоятке: 3 Н (тангаж, крен), не более 15 Н (рыскание), 35 Н (скоба).",
      "3. Монтаж: 4 отверстия М6, расположение 140 x 130 мм.",
      "4. * Размеры для справок."]
for i, s in enumerate(TT):
    T_(215, 275 - i * 8, s, h=5.0 if i else 6.0)
d.ksSaveDocument(cdw)
d.ksSaveDocumentEx(os.path.join(OUT, "sb25.pdf"), 0)
d.ksCloseDocument()
print("SB24 FINAL OK")
