# Библиотека-обёртка над API5 КОМПАС для построения чертежей
from k5 import *
import os
VIEW_FRONT, VIEW_REAR, VIEW_UP, VIEW_DOWN, VIEW_LEFT, VIEW_RIGHT, VIEW_ISO = 1, 2, 4, 8, 16, 32, 64
VIEW_OBJ, DOCUMENT_OBJ, ALL_OBJ = 123, 124, 0
ALLPARAM = -1
stACTIVE, stREADONLY, stINVISIBLE, stCURRENT = 0, 1, 2, 3
lt_DocSheetStandart = 1

def new_drawing(ko, path, fmt=3, horizontal=True, author="", comment=""):
    """Чертёж со стандартным листом. fmt — индекс формата (0 — A4 ... 4 — A0)."""
    d = T(ko.Document2D())
    par = T(ko.GetParamStruct(35)); par.Init(); par.author = author; par.comment = comment; par.regime = 0; par.type = 1
    sh = T(par.GetLayoutParam()); sh.shtType = 1
    st = T(sh.GetSheetParam()); st.format = fmt; st.multiply = 1; st.direct = bool(horizontal)
    par.fileName = path
    ok = d.ksCreateDocument(par)
    assert ok, "ksCreateDocument failed"
    return d

def views(ko, d):
    it = T(ko.GetIterator()); it.ksCreateIterator(VIEW_OBJ, 0)
    res = []
    ref = it.ksMoveIterator("F")
    while ref:
        vp = T(ko.GetParamStruct(8)); vp.Init()
        d.ksGetObjParam(ref, vp, ALLPARAM)
        res.append(dict(ref=ref, x=vp.x, y=vp.y, scale=vp.scale_, angle=vp.angle, name=vp.name, state=vp.state, nobj=d.ksGetViewObjCount(ref)))
        ref = it.ksMoveIterator("N")
    it.ksDeleteIterator()
    return res

def assoc_par(ko, model, x=100, y=100, scale=1.0, name="", hidden=False, tangent=False, proj=""):
    ap = T(ko.GetParamStruct(122)); ap.Init()
    ap.fileName = model; ap.projectionName = proj
    ap.projBodies = True; ap.hiddenLinesShow = hidden; ap.tangentEdgesShow = tangent
    vp = T(ap.GetViewParam()); vp.Init(); vp.scale_ = scale; vp.x = x; vp.y = y; vp.name = name; vp.state = stCURRENT
    return ap

def raster(d, path, scale=1.0):
    rp = T(d.RasterFormatParam()); rp.Init()
    try: rp.extScale = scale
    except Exception: pass
    ok = d.SaveAsToRasterFormat(path, rp)
    return ok

# ---------- примитивы (в текущем виде) ----------
LINESEG_OBJ, CIRCLE_OBJ, ARC_OBJ, TEXT_OBJ, LDIM_OBJ, POSLEADER_OBJ, CUT_OBJ = 1, 2, 3, 4, 9, 21, 19
S_MAIN, S_THIN, S_AXIS, S_DASHED, S_THICK = 1, 4, 9, 2, 3   # базовые стили: основная, тонкая, осевая, штриховая, утолщённая

def line(d, x1, y1, x2, y2, style=S_MAIN): return d.ksLineSeg(x1, y1, x2, y2, style)
def circle(d, xc, yc, r, style=S_MAIN): return d.ksCircle(xc, yc, r, style)
def arc(d, xc, yc, r, f1, f2, direction=1, style=S_MAIN): return d.ksArcByAngle(xc, yc, r, f1, f2, direction, style)
def poly(d, pts, style=S_MAIN, closed=False):
    n = len(pts); last = n if closed else n - 1
    for i in range(last):
        a = pts[i]; b = pts[(i + 1) % n]
        line(d, a[0], a[1], b[0], b[1], style)
def rect(d, x, y, w, h, style=S_MAIN): poly(d, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], style, True)
def text(d, x, y, s, h=5.0, ang=0.0, align=0, wscale=1.0): return d.ksText(x, y, ang, h, wscale, align, s)
def hatch(d, style=0, angle=45, step=3, width=0, x0=0, y0=0): return d.ksHatch(style, angle, step, width, x0, y0)
def endobj(d): return d.ksEndObj()

def struct(ko, kind):
    p = T(ko.GetParamStruct(kind))
    try: p.Init()
    except Exception:
        try: p.Init(False)
        except Exception: pass
    return p

def ldim(ko, d, x1, y1, x2, y2, dx, dy, ps=1, text=None, ang=0.0, shelf=0):
    """Линейный размер между точками; (dx,dy) — положение размерной линии относительно первой точки."""
    kind = 45; p = struct(ko, kind)
    s = T(p.GetSPar()); s.Init(); s.x1, s.y1, s.x2, s.y2, s.dx, s.dy, s.ps = x1, y1, x2, y2, dx, dy, ps; p.SetSPar(s)
    dr = T(p.GetDPar()); dr.Init(); dr.ang = ang; dr.shelfDir = shelf; p.SetDPar(dr)
    t = T(p.GetTPar()); t.Init(False)
    if text is not None:
        t.stringFlag = True
        arr = T(t.GetTextArr() or ko.GetDynamicArray()); arr.ksClearArray(); item = T(ko.GetParamStruct(31)); item.Init(); item.s = text; arr.ksAddArrayItem(-1, item); t.SetTextArr(arr)
    p.SetTPar(t)
    return d.ksLinDimension(p)

def posleader(ko, d, pts, sx, sy, s, arrow=1, dirx=-1, h=5.0):
    """Позиция (линия выноски с полкой): pts — точки от стрелки к полке, (sx,sy) — начало полки."""
    p = struct(ko, 61)
    tl = struct(ko, 29)
    items = T(tl.GetTextItemArr()); items.ksClearArray()
    it = struct(ko, 31)
    f = T(it.GetItemFont()); f.Init(); f.height = h; it.SetItemFont(f)
    it.s = str(s); it.type = 0
    items.ksAddArrayItem(-1, it)
    tl.SetTextItemArr(items)
    tl.style = 0
    lines = T(p.GetpTextline()); lines.ksClearArray()
    lines.ksAddArrayItem(-1, tl)
    p.SetpTextline(lines)
    pl = T(p.GetpPolyline()); pl.ksClearArray()
    pa = T(ko.GetDynamicArray(2)); pa.ksClearArray()
    pt = struct(ko, 14)
    for (px, py) in pts:
        pt.x, pt.y = px, py; pa.ksAddArrayItem(-1, pt)
    pl.ksAddArrayItem(-1, pa)
    p.SetpPolyline(pl)
    p.x, p.y = sx, sy; p.arrowType = arrow; p.dirX = dirx; p.style = 1
    return d.ksPositionLeader(p)

def set_stamp(ko, d, fields):
    """Заполнение основной надписи по номерам колонок ГОСТ 2.104 (API5):
    1=Разраб, 2=Обозначение, 5=Разраб(подпись/фио? проверим), 9=Наименование, 10=Доп.графа, 11=Масштаб, 12=Масса, 110=Разраб, 111=Пров, 114=Дата."""
    st = T(d.GetStamp()); st.ksOpenStamp()
    for col, val in fields.items():
        st.ksColumnNumber(col)
        for line in str(val).splitlines():
            it = struct(ko, 31); it.s = line
            st.ksTextLine(it)
    st.ksCloseStamp()
