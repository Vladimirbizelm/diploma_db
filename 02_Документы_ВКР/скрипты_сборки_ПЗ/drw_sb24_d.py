# -*- coding: utf-8 -*-
# sb_d.py: расставить виды по листу (А3 420x297), убрать линию разреза, вывести список объектов.
import os, sys
sys.path.insert(0, r"C:\Users\vlmbi\AppData\Local\Temp\imruv_def")
from k5lib import *

ko = kompas()
OUT = r"C:\Users\vlmbi\AppData\Local\Temp\pz24\dwg"
cdw = os.path.join(OUT, "ИМРУВ_463131_001_СБ_24.12.cdw")
MODE = sys.argv[1] if len(sys.argv) > 1 else "dump"
if MODE == "dump":
    d = T(ko.Document2D()); d.ksOpenDocument(cdw, False)
    for v in views(ko, d):
        it = T(ko.GetIterator()); it.ksCreateIterator(ALL_OBJ, 0)
        d.ksOpenView(d.ksGetViewNumber(v["ref"]))
        ref = it.ksMoveIterator("F"); types = {}
        while ref:
            t = d.ksGetObjParam(ref, None, -1)
            types[t] = types.get(t, 0) + 1
            if t not in (1, 2, 3, 4):
                print("  odd obj type", t, "ref", ref, "view", v["name"])
            ref = it.ksMoveIterator("N")
        it.ksDeleteIterator()
        print("view", v["name"], v["x"], v["y"], types)
else:
    d = T(ko.Document2D()); d.ksOpenDocument(cdw, False)
    vs = views(ko, d)
    POS = {"Главный_ИМРУВ": (95.0, 205.0), "Проекционный вид": (95.0, 68.0)}
    for v in vs:
        for k, (x, y) in POS.items():
            if k in v["name"]:
                vp = struct(ko, 8)
                d.ksGetObjParam(v["ref"], vp, ALLPARAM)
                vp.x = x; vp.y = y; vp.name = "Сверху" if k == "Проекционный вид" else "Главный"
                d.ksSetObjParam(v["ref"], vp, ALLPARAM)
    for v in views(ko, d):
        it = T(ko.GetIterator()); it.ksCreateIterator(ALL_OBJ, 0)
        d.ksOpenView(d.ksGetViewNumber(v["ref"]))
        ref = it.ksMoveIterator("F")
        while ref:
            nxt = it.ksMoveIterator("N")
            if d.ksGetObjParam(ref, None, -1) == 19:
                print("del cut", d.ksDeleteObj(ref))
            ref = nxt
        it.ksDeleteIterator()
    d.ksOpenView(0)
    d.ksSaveDocument(cdw)
    d.ksSaveDocumentEx(os.path.join(OUT, "ИМРУВ_463131_001_СБ_24.12.pdf"), 0)
    d.ksCloseDocument()
    print("SB24 MOVED OK")
