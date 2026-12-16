# -*- coding: utf-8 -*-
# Лист 1. Сборочный чертёж ИМРУВ (А3, М 1:2)
from k5lib import *
import os, math
ko = kompas()
OUT = r"C:\Users\vlmbi\AppData\Local\Temp\imruv_def\t"
DWG = r"C:\Users\vlmbi\AppData\Local\Temp\imruv_def\drawings"
os.makedirs(DWG, exist_ok=True)

try:
    ad = T(ko.ActiveDocument2D())
    if ad: ad.ksCloseDocument()
except Exception: pass

cdw = os.path.join(DWG, "ИМРУВ_463131_001_СБ.cdw")
d = new_drawing(ko, cdw, fmt=3, horizontal=True, author="Бизяев В.А.", comment="Сборочный чертёж")
set_stamp(ko, d, {
    2: "ИМРУВ.463131.001 СБ",
    9: "Ручка управления ИМРУВ",
    10: "Сборочный чертёж",
    11: "1:2",
    12: "3,38",
    110: "Бизяев В.А.",
    111: "Кафедра 604",
    114: "15.12.26",
})

A3D = os.path.join(OUT, "asm3.a3d")
SC = 0.5
# Главный вид (x=115, y=148) и Вид сверху (x=115, y=58)
ap = assoc_par(ko, A3D, x=115, y=148, scale=SC, name="Спереди", proj="Главный_ИМРУВ")
d.ksCreateSheetStandartViews(ap, VIEW_FRONT | VIEW_UP, 55, 65)
vs = views(ko, d)
front = [v for v in vs if "Главный_ИМРУВ" in v["name"]][0]
top   = [v for v in vs if "Проекционный" in v["name"]][0]

vp = struct(ko, 8); vp.x = 115; vp.y = 58; vp.scale_ = SC; vp.angle = 0; vp.name = "Сверху"; vp.state = stACTIVE
d.ksSetObjParam(top["ref"], vp, ALLPARAM)

# Разрез А-А (x=240, y=148)
d.ksOpenView(d.ksGetViewNumber(front["ref"]))
cl = struct(ko, 65)
cl.type = 0; cl.right = 1; cl.str = "А"
mp = T(cl.GetpMathPoint()); mp.ksClearArray()
pt = struct(ko, 14)
for (px, py) in ((0, -8), (0, 136)):
    pt.x, pt.y = px, py; mp.ksAddArrayItem(-1, pt)
cut_ref = d.ksCutLine(cl)
num = d.ksNewViewNumber()
ap_sec = assoc_par(ko, A3D, x=240, y=148, scale=SC, name="А-А", proj="Главный_ИМРУВ")
sec_ref = d.ksCreateSheetSectionView(ap_sec, num, cut_ref)

# Изометрия (x=355, y=220, scale=0.35)
n_iso = d.ksNewViewNumber()
ap_iso = assoc_par(ko, A3D, x=355, y=220, scale=0.35, name="Изометрия", proj="#Изометрия")
d.ksCreateSheetArbitraryView(ap_iso, n_iso)

# Вспомогательная отрисовка аккуратной позиции-выноски (стрелка + линия + полка + текст)
def callout(d, ko, pts, shelf_x, shelf_y, label, right=True):
    # pts в координатах листа
    for i in range(len(pts)-1):
        d.ksLineSeg(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], S_THIN)
    # стрелка в pts[0] по направлению к pts[1]
    ax, ay = pts[0]; bx, by = pts[1]
    ang = math.degrees(math.atan2(by - ay, bx - ax))
    d.ksPointArraw(ax, ay, ang, 1)
    # полка длиной 10 мм
    ex = shelf_x + (10 if right else -10)
    d.ksLineSeg(shelf_x, shelf_y, ex, shelf_y, S_THIN)
    tx = (shelf_x + ex) / 2.0
    d.ksText(tx - len(label)*1.1, shelf_y + 1.0, 0, 3.8, 0.9, 0, label)

# Вспомогательная отрисовка линейного размера в координатах листа (100% предсказуемо)
def dim_h(d, x1, y1, x2, y2, yd, txt):
    d.ksLineSeg(x1, y1, x1, yd + (-2 if yd < y1 else 2), S_THIN)
    d.ksLineSeg(x2, y2, x2, yd + (-2 if yd < y2 else 2), S_THIN)
    d.ksLineSeg(x1, yd, x2, yd, S_THIN)
    d.ksPointArraw(x1, yd, 180, 1); d.ksPointArraw(x2, yd, 0, 1)
    d.ksText((x1+x2)/2.0 - len(txt)*1.1, yd + 1.2, 0, 3.8, 0.9, 0, txt)

def dim_v(d, x1, y1, x2, y2, xd, txt):
    d.ksLineSeg(x1, y1, xd + (-2 if xd < x1 else 2), y1, S_THIN)
    d.ksLineSeg(x2, y2, xd + (-2 if xd < x2 else 2), y2, S_THIN)
    d.ksLineSeg(xd, y1, xd, y2, S_THIN)
    d.ksPointArraw(xd, y1, 270, 1); d.ksPointArraw(xd, y2, 90, 1)
    d.ksText(xd - 1.5, (y1+y2)/2.0 - len(txt)*1.1, 90, 3.8, 0.9, 0, txt)

# Все размеры и позиции в системном виде 0 (координаты листа, масштаб 1:2)
d.ksOpenView(0)
# Главный вид: центр x=115, низ фланца y=148
dim_h(d, 115-40, 148, 115+40, 148, 131, "160")
dim_v(d, 115-40, 148, 115-40, 282.5, 58, "269")
dim_v(d, 115-37.5, 153, 115-37.5, 213.5, 167, "121")

# Позиции на главном виде
callout(d, ko, [(115+8, 253), (138, 262)], 138, 262, "24", True)   # Рукоятка
callout(d, ko, [(115+6, 247), (138, 248)], 138, 248, "25", True)   # Скоба ОШ
callout(d, ko, [(115-22, 215), (86, 224)],  86, 224,  "3",  False) # Крышка
callout(d, ko, [(115+19, 180), (176, 188)], 176, 188, "1",  True)  # Корпус
callout(d, ko, [(115-40, 151), (66, 142)],  66, 142,  "2",  False) # Фланец

# Размеры на виде сверху (x=115, y=58, фланец ±40 x ±37.5)
dim_h(d, 115-40, 20.5, 115+40, 20.5, 13, "160")
dim_v(d, 115+40, 20.5, 115+40, 95.5, 178, "150")
dim_h(d, 115-35, 90.5, 115+35, 90.5, 104, "140 (4 отв. М6)")

# Позиции на разрезе А-А (центр x=240, низ y=148)
callout(d, ko, [(240+12, 215), (272, 224)], 272, 224, "18", True)  # Пружины рыскания
callout(d, ko, [(240+9, 200),  (272, 208)], 272, 208, "31", True)  # Подшипник 61904
callout(d, ko, [(240+22, 195), (272, 194)], 272, 194, "12", True)  # Рама кардана 610
callout(d, ko, [(240-22, 189), (206, 198)], 206, 198, "8",  False) # Плита 540
callout(d, ko, [(240, 164),   (272, 174)],  272, 174, "7",  True)  # Плунжер 562
callout(d, ko, [(240-9, 169), (206, 178)],  206, 178, "10", False) # Пружина основная
callout(d, ko, [(240-5, 163), (206, 166)],  206, 166, "11", False) # Пружина резервная
callout(d, ko, [(240+13, 160),(272, 160)],  272, 160, "4",  True)  # Стакан пружин

# Технические требования в свободной зоне над штампом (x=176, y=108..76)
text(d, 190, 108, "Технические требования:", 3.8, 0, 0)
text(d, 190, 101, "1. Ходы: тангаж ±22°, крен ±20°, рыскание ±15°, скоба ОШ ±12 мм.", 3.2, 0, 0)
text(d, 190, 95,  "2. Усилие страгивания 3 Н, рабочее ≤15 Н (ГОСТ 21753-76), макс. 35 Н.", 3.2, 0, 0)
text(d, 190, 89,  "3. Момент рыскания при ±15° — 0,42 Н·м (пружины сжатия 14×1,6).", 3.2, 0, 0)
text(d, 190, 83,  "4. Крепление к консоли — 4×М6 (рама 140×130 мм).", 3.2, 0, 0)
text(d, 190, 77,  "5. Покрытие рукоятки и корпуса — твёрдое анодирование.", 3.2, 0, 0)

d.ksSaveDocument(cdw)
d.ksSaveDocumentEx(os.path.join(DWG, "ИМРУВ_463131_001_СБ.pdf"), 0)
raster(d, os.path.join(DWG, "sborka.png"))
print("DRW1 SAVED OK")
