# -*- coding: utf-8 -*-
# Растровый PDF сборочного чертёда (экспорт в PDF из невидимого документа даёт зеркальные знаки).
import os, sys
sys.path.insert(0, r"C:\Users\vlmbi\AppData\Local\Temp\imruv_def")
from k5lib import *
from PIL import Image
ko = kompas()
OUT = r"C:\Users\vlmbi\AppData\Local\Temp\pz24\dwg"
cdw = os.path.join(OUT, "ИМРУВ_463131_001_СБ_24.12.cdw")
d = T(ko.Document2D()); d.ksOpenDocument(cdw, True)
png = os.path.join(OUT, "sb_full.png")
print("raster", raster(d, png, 1.0))
d.ksCloseDocument()
Image.MAX_IMAGE_PIXELS = None
im = Image.open(png).convert("RGB")
w, h = im.size
side = int(w * 297 / 420)
print("size", w, h, side)
im.save(os.path.join(OUT, "sb24.pdf"), "PDF", resolution=200.0)
os.remove(png)
print("SB24 RASTER PDF OK")
