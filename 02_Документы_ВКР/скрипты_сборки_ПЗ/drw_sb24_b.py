# -*- coding: utf-8 -*-
# Сборочный чертёж ИМРУВ.463131.001 СБ по модели ред. 23.12.2026 (А3, М 1:2):
# главный вид, вид сверху, разрез А–А, изометрия, позиции, размеры, технические требования.
# Модель — Parasolid-экспорт сборки NX (IMRUV_uzel_sborka.prt), импортированный в КОМПАС (sb24.a3d).
# Пользовательская проекция «Главный_ИМРУВ» в a3d не сохраняется — добавляется в этом же сеансе.
import os, sys, math, time
sys.path.insert(0, r"C:\Users\vlmbi\AppData\Local\Temp\imruv_def")
from k5lib import *

ko = kompas()
W = r"C:\Users\vlmbi\AppData\Local\Temp\pz24\sb"
A3D = os.path.join(W, "sb24.a3d")
OUT = r"C:\Users\vlmbi\AppData\Local\Temp\pz24\dwg"
PROJ = "Главный_ИМРУВ"
try:
    ad = T(ko.ActiveDocument2D())
    if ad:
        ad.ksCloseDocument()
except Exception:
    pass

# --- модель и проекция (тот же сеанс) ---
d3 = None
try:
    d3 = T(ko.ActiveDocument3D())
    print("active3d", d3 is not None)
except Exception as e:
    print("active3d err", str(e)[:80])
if d3 is None:
    d3 = T(ko.Document3D())
    ok = d3.Open(A3D, False)
    print("model open", ok)
col = d3.GetViewProjectionCollection()
pr = col.NewViewProjection()
pr.name = PROJ
pr.GetPlacement().SetAxes(0, 1, 0, 0, 0, 1)
col.Add(pr)
print("proj added")

cdw = os.path.join(OUT, "ИМРУВ_463131_001_СБ_24.12.cdw")
d = new_drawing(ko, cdw, fmt=3, horizontal=True, author="Бизяев В.А.", comment="Сборочный чертёж")
set_stamp(ko, d, {2: "ИМРУВ.463131.001 СБ", 9: "Ручка управления ИМРУВ", 10: "Сборочный чертёж", 11: "1:2",
                  12: "3,44", 110: "Бизяев В.А.", 111: "Кафедра 604", 114: "24.12.26"})

SC = 0.5
FX, FY = 110.0, 138.0        # главный вид: ось x, опорная плоскость (z = 0)
TX, TY = 110.0, 85.0         # вид сверху: центр фланца
SX, SY = 250.0, 138.0        # разрез А–А


def fx(x, z): return FX + x * SC, FY + z * SC
def sx(x, z): return SX + x * SC, SY + z * SC
def tx(x, y): return TX + x * SC, TY - y * SC


t0 = time.time()
ap = assoc_par(ko, A3D, x=FX, y=FY + 146.25, scale=SC, name="Главный", proj=PROJ)
d.ksCreateSheetStandartViews(ap, VIEW_FRONT | VIEW_UP, 60, 20)
print("front+top", round(time.time() - t0, 1))
vs = views(ko, d)
for v in vs:
    print("view", v["name"], round(v["x"], 1), round(v["y"], 1), v["scale"], v["nobj"])
front = [v for v in vs if PROJ in v["name"] or v["name"].startswith("Главный")][0]
top = [v for v in vs if v is not front][0]
vp = struct(ko, 8); vp.x = TX; vp.y = TY; vp.scale_ = SC; vp.angle = 0; vp.name = "Сверху"; vp.state = stACTIVE
d.ksSetObjParam(top["ref"], vp, ALLPARAM)

# разрез А–А по оси
d.ksOpenView(d.ksGetViewNumber(front["ref"]))
cl = struct(ko, 65)
cl.type = 0; cl.right = 1; cl.str = "А"
mp = T(cl.GetpMathPoint()); mp.ksClearArray()
pt = struct(ko, 14)
for (px, py) in ((0, -10), (0, 154)):
    pt.x, pt.y = px, py; mp.ksAddArrayItem(-1, pt)
cut_ref = d.ksCutLine(cl)
d.ksCloseView()
num = d.ksNewViewNumber()
ap_sec = assoc_par(ko, A3D, x=SX, y=SY + 146.25, scale=SC, name="А-А", proj=PROJ)
sec_ref = d.ksCreateSheetSectionView(ap_sec, num, cut_ref)
print("section", round(time.time() - t0, 1))

n_iso = d.ksNewViewNumber()
ap_iso = assoc_par(ko, A3D, x=352, y=118, scale=0.33, name="Изометрия", proj="#Изометрия")
d.ksCreateSheetArbitraryView(ap_iso, n_iso)
print("iso", round(time.time() - t0, 1))

d.ksSaveDocument(cdw)
d.ksSaveDocumentEx(os.path.join(OUT, "ИМРУВ_463131_001_СБ_24.12.pdf"), 0)
d.ksCloseDocument()
print("SB24 VIEWS SAVED OK")
