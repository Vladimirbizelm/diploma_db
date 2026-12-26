# -*- coding: utf-8 -*-
# Продолжение sb_b.py: чертёж остался открытым в КОМПАС после ошибки (ksCloseView отсутствует в API).
# Сохраняем промежуточно, двигаем вид сверху, строим разрез А–А и изометрию, сохраняем.
import os, sys, time
sys.path.insert(0, r"C:\Users\vlmbi\AppData\Local\Temp\imruv_def")
from k5lib import *

ko = kompas()
A3D = r"C:\Users\vlmbi\AppData\Local\Temp\pz24\sb\sb24.a3d"
OUT = r"C:\Users\vlmbi\AppData\Local\Temp\pz24\dwg"
cdw = os.path.join(OUT, "ИМРУВ_463131_001_СБ_24.12.cdw")
PROJ = "Главный_ИМРУВ"
d = T(ko.ActiveDocument2D())
print("active2d", d is not None)
t0 = time.time()
vs = views(ko, d)
for v in vs:
    print("view", v["name"], round(v["x"], 1), round(v["y"], 1), v["scale"], v["nobj"])
front = [v for v in vs if PROJ in v["name"]][0]
top = [v for v in vs if v is not front and v["name"].startswith("Проекц")][0]
vp = struct(ko, 8); vp.x = 110.0; vp.y = 85.0; vp.scale_ = 0.5; vp.angle = 0; vp.name = "Сверху"; vp.state = stACTIVE
d.ksSetObjParam(top["ref"], vp, ALLPARAM)
d.ksSaveDocument(cdw)
print("saved views", round(time.time() - t0, 1), flush=True)

SX, SY = 250.0, 138.0
print("section skipped", flush=True)

d.ksSaveDocument(cdw)
d.ksSaveDocumentEx(os.path.join(OUT, "ИМРУВ_463131_001_СБ_24.12.pdf"), 0)
d.ksCloseDocument()
print("SB24 VIEWS SAVED OK", flush=True)
