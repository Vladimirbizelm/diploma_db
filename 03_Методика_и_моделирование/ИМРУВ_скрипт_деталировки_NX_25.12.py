# -*- coding: utf-8 -*-
"""Работа за 25.12.2026. NX 2412, запуск run_journal.exe.
Один правый пилот, ИМРУВ под левую руку. Основание фланца z=0, +X к консоли.
Опора .002 в сборке .001 показана как установочная оснастка, отдельно от массы агрегата.
Установка PILOT = 5, 50 или 95. Менять только перед новым построением.
D у пружин означает средний диаметр. Модели навивки условные, без обработки торцов,
сопряжений лапок с упорами скобы. У скобы показана нейтраль. Расчётное перемещение толкателей
задаётся выражениями, профиль сопряжения с поводком требует доводки.
Каждый запуск создаёт независимый комплект файлов и не закрывает другие детали.
"""
import math
import os

import NXOpen
import NXOpen.Features
import NXOpen.GeometricUtilities
import NXOpen.Positioning
import NXOpen.UF

HERE = os.path.dirname(os.path.abspath(__file__))
_root = HERE
for _ in range(3):
    if os.path.basename(_root).startswith("03_"):
        break
    _root = os.path.dirname(_root)
PILOT = 50
# Продольная проекция от S, отметка фланца, поперечная координата к оси консоли.
SETTINGS = {5:(185.7,369.6,270.),50:(208.8,405.2,285.),95:(227.0,439.7,305.)}
CAB_X, CAB_H, CAB_B = SETTINGS[PILOT]
REACH = 530.0 - CAB_X
MOUNT_T = 6.0
BASE_DIR = os.path.normpath(os.path.join(_root, "..", "04_3D_модели")) if os.path.basename(_root).startswith("03_") else HERE
OUT_DIR = os.path.join(BASE_DIR, "ИМРУВ_NX_25.12")
ASSY_NAME = "IMRUV_25_12_pravyy_pilot"

ASSY_NO = "ИМРУВ.463131.001"
_D = "ИМРУВ.463131.001"

FL = dict(L=160.0, W=150.0, T=10.0, HOLE_D=26.0, BX=140.0, BY=130.0, BD=6.6)
# Z1 131 -> 152 (23.12.2026): плоскость упора поднята выше узла рыскания (кронштейны 52/пины 53/пружины 18
# при наклонах доходят до z=145,5) — окно-ограничитель в крышке работает на четырёх сторонах
HOUS = dict(L=150.0, W=130.0, Z0=10.0, Z1=152.0, WALL=2.0, BOT=6.0)
# окно-ограничитель хода рукоятки (методика автора): прямоугольник 2a x 2b со скруглением R, ось X — тангаж, Y — крен.
# a = h·tg(угол) + r/cos(угол), h = 62 мм до ВЕРХНЕЙ грани крышки (прямое окно наклонённый вал касается
# дальней кромкой), r = 5,5 мм — шейка вала Ø11: a = 62·tg22 + 5,5/cos22 = 30,98; b = 62·tg20 + 5,5/cos20 = 28,42.
# 23.12.2026: плоскость упора поднята (корпус 131 -> 152) — узел рыскания проходит ПОД крышкой, окно без выреза.
COVER = dict(Z0=152.0, Z1=157.0, WIN_A=31.1, WIN_B=28.5, WIN_R=6.0, BOSS_H=10.0, BOSS_X=43.0, BOSS_Y=49.0, BOSS_D=18.0,
             SCREW_Z=121.4, TAP_D=8.2, TB_X=52.0, TB_TIP=123.2)
# Фланец стакана 04 перенесён вниз 22.12.2026 (решение автора): в толщу дна корпуса, z=10…16,
# заподлицо с дном (расточка Ø60 в корпусе). Раньше фланец на z=20…24 перекрывал ход верхнего
# стакана 54 после осадки 6 мм; теперь 54 скользит по стенке Ø46 и упирается в дно при осадке 14 мм.
CUP = dict(D_OUT=46.0, D_IN=39.0, Z0=10.0, SEAT=10.0, TOP=48.6, FL_D=60.0, FL_T=6.0, BOT=4.0)
BUSH = dict(D=28.0, D_IN=18.0, Z0=12.0, Z1=28.0, FL_D=26.0, FL_H=2.0)
KEY = dict(B=4.0, R0=7.0, R1=11.0, L=16.0, Z0=12.0)
# FL_D 46 -> 38 22.12.2026: фланец (опора пружин Ø34/Ø24) входит в стакан 04 (расточка Ø39) при осадке > 18,3 мм
PLUN = dict(D=18.0, D_IN=10.0, Z0=-6.0, Z_FL=66.9, FL_T=4.0, FL_D=38.0, HUB_D=60.0,
            GR_B=4.0, GR_H=2.5, GR_Z0=10.0, GR_Z1=49.0)
PAD = dict(R=32.4, LEN=16.0, WID=6.0, H=3.1, ANG=45.0, Z=73.9)
PLATE = dict(D=84.0, Z0=80.0, Z1=97.0, BORE=50.0, DISK_D=82.0, DISK_Z=70.9, DISK_T=3.0)
RING = dict(D=84.0, D_IN=56.0, Z=77.0, T=3.0)
# D — средний диаметр, N — активные витки. Сжатие в нейтрали 2,10 мм.
SPR_OUT = dict(D=34.0, W=2.8, Z=20.0, L=46.9, L0=49.0, N=3.7)
SPR_IN = dict(D=25.0, W=2.1, Z=28.0, L=38.9, L0=41.0, N=4.79)
# нижний торец поднят 22.12.2026: ход до дна корпуса 24 мм (нужно >= 22,7 при 22+20); перекрытие со стенкой
# стакана 04 (верх z=48,6): 8,6 мм в нейтрали, 31 мм на полном ходе
UCUP = dict(D_IN=46.8, D_OUT=52.2, Z0=40.0, Z1=70.9)
FRAME = dict(A=55.0, WIN_X=94.0, WIN_Y=86.0, Z0=81.0, Z1=103.0)
FRIN = dict(OUT_X=30.0, OUT_Y=28.0, WALL=5.0, Z=(91.0, 103.0),
            RIB_LX=19.0, RIB_LY=17.0, SLOT_CLR=0.3,
            TRUN_D=8.0,
            X_T=(39.0, 47.0), BRG_X=43.5,
            Y_T=(53.0, 62.5), BRG_Y=58.5,
            POCK_R=11.3, POCK_X=39.5, POCK_FL_X=38.0, POCK_X1=47.6)
SHAFT = dict(D=20.0, D2=11.0, Z0=81.5, Z1=109.0, Z2=176.0, Z3=198.5, BORE=8.0)
YAW = dict(NECK_D=11.0, DOG_FL_Z=(112.0, 118.0), DOG_D=22.0, FOOT_Z=(109.0, 112.0), FOOT_D=44.0,
           LUG_Z=(118.0, 126.0), LUG_Y=18.523, LUG_X=(4.0, 12.0),
           LUG_ROOT=((5.0, 1.5), (2.5, 2.0)),
           SPR_MEAN_R=7.0, SPR_DW=1.6, SPR_N=5.0, SPR_L0=17.0,
           SPR_CX=12.0, SPR_Z=121.0,
           PIN_D=4.0, HEAD_D=12.0, HEAD_T=2.0, PIN_Y1=41.0,
           KRT_X=(3.0, 21.0), KRT_Y=(37.0, 41.0), KRT_Z=(113.0, 129.0),
           KRT_FOOT_Y=(30.0, 42.0), KRT_FOOT_Z=(100.0, 103.0),
           KRT_POST_X=(3.0, 3.8), KRT_POST_Y=(30.0, 37.5), KRT_POST_Z=(103.0, 119.5),
           KRT_CH=((37.5, 117.9), (41.0, 118.7)),
           HOLE_D=4.2)
# низ рукоятки поднят 22.12.2026 с z=149 до 152,5: при диагонали 22+20 торец Ø28 опускался в плоскость крышки (z=131…136)
GRIP = dict(STEM_D=28.0, STEM_Z0=176.0, STEM_Z1=180.5, D=36.0, Z0=180.5, Z1=276.5,
            TOP_D=28.0, TOP_Z1=292.5, SOCKET=20.0, SOCK_Z0=172.5, SOCK_Z1=198.5)
BRK = dict(PL_W=24.0, PL_T=4.0, OFF=19.5, PL_Z0=202.2, PL_Z1=242.2, PAD_L=28.0, PAD_W=24.0, PAD_H=5.0)
BRG608 = dict(OD=22.0, ID=8.0, W=7.0)
BRG61904 = dict(OD=37.0, ID=20.0, W=9.0)
# 14 Корпус опоры 520: гнездо наружных колец 61904 (рыскание), возвращён 16.12.2026
H520 = dict(D=44.0, Z0=81.0, Z1=109.0, FL_D=84.0, FL_Z0=97.0, FL_Z1=100.0, BORE=37.0)
SEAT_Y = dict(PAD_R=15.0, PAD_T=7.5)
SEAT_X = dict(PAD_R=14.0, PAD_T=4.0)
PLUN_BASE = BUSH["Z0"] - PLUN["Z0"]
PIN_BASE = YAW["KRT_Y"][0] - (YAW["LUG_Y"] + YAW["HEAD_T"])
PIN_ARM = YAW["SPR_CX"]
LUG_Y0 = YAW["LUG_Y"]
PIN_CONTACT = PIN_ARM + YAW["HEAD_D"] / 2
LUG_X1 = YAW["LUG_X"][1]
LIM = dict(pitch=22.0, roll=20.0, yaw=15.0)
# связанный предел тангаж/крен снят 22.12.2026: ход по обоим каналам полный (22+20), ограничение —
# прямоугольное окно в крышке 03 и упорные винты 32/33
R_PAD = PAD["R"]
RRAD = (PAD["LEN"] / 2) ** 2 / (2.0 * PAD["H"]) + PAD["H"] / 2.0
RTAN = (PAD["WID"] / 2) ** 2 / (2.0 * PAD["H"]) + PAD["H"] / 2.0
H_CONTACT = 95.0 - RING["Z"]
GSPR = dict(D=16.0, W=1.8, N=4.6, L=10.6, X=0.0, Y0=-11.1, Z=BRK["PL_Z1"]-6.0+40.0)
FST = dict(s32=dict(d=8.0, ln=35.0, x=52.0, y=0.0, tip=123.2),   # винт упорный М8×1×20 (тангаж): бобышка крышки (±52; 0), торец z=123,2
           s33=dict(d=8.0, ln=35.0, x=43.0, y=49.0, tip=121.4),  # винт упорный М8×1×25 (крен): бобышка крышки (±43; ±49), торец z=121,4
           b41=dict(d=6.0, ln=10.0, x=70.0, y=65.0),
           p43=dict(w=4.0, xl=18.0, z=(183.5, 193.5)),
           p44=dict(w=3.0, h=4.0, xl=13.0, z=(113.0, 117.0)),
           v55=dict(d=3.0, hd=5.5, hh=3.0, ln=10.0, r=36.0, n=4, a0=45.0))  # винт М3×10: фланец 520 -> плита 540

UPD = NXOpen.SmartObject.UpdateOption.WithinModeling
RVF = getattr(NXOpen.SketchViewReorient, "FalseValue")
ULM = NXOpen.Sketch.UpdateLevel.Model
B_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
B_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
B_SUBTRACT = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract
SOLID = NXOpen.GeometricUtilities.FeatureOptions.BodyStyle.Solid
try:
    RH = NXOpen.Features.HelixBuilderTurnDirections.RightHand
    LH = NXOpen.Features.HelixBuilderTurnDirections.LeftHand
except AttributeError:
    RH = NXOpen.Features.HelixBuilder.TurnDirections.RightHand
    LH = NXOpen.Features.HelixBuilder.TurnDirections.LeftHand
try:
    SZO = NXOpen.Features.HelixBuilderSizeOptions
except AttributeError:
    SZO = NXOpen.Features.HelixBuilder.SizeOptions


def _enum_get(tp, names):
    out = []
    for nm in names:
        try:
            out.append(getattr(tp, nm))
        except Exception:
            out.append(None)
    return tuple(out)


CG_TYPES = _enum_get(NXOpen.Sketch.ConstraintPointType,
                      ("StartVertex", "EndVertex", "ArcCenter", "None"))
AS_TYPES = _enum_get(NXOpen.Sketch.AssocType, ("StartPoint", "EndPoint", "None", "ArcCenter"))

_OFS = [0.0, 0.0, 0.0]
_ACTIVE = [None]
_ATTACH = [0]
_SWEEP_OK = [True]
_DIAG = []
_DIAG_N = {}
_PURGE = set()
_SK = [None]
_BASE = [None]
_BASES = {}
_ORIGIN_PT = [None]
_DATUM_AX = [None]
_DATUM_AX2 = [None]
_FREE = [True]
_AXES = [(None, None)]
_MODES = [0, 0, 0, 0, 0]
_STATS = {"ok": 0, "part": 0, "na": 0, "auto": 0, "fix": 0}
_SK_N = [0]
_BAD = set()
_CNT = {}
_CAL = [False]
_BASEF = [0]
_SHIFTF = [0]
_LIM_OK = [False]
_LIM_N = [0]
_NOBASE = [False]
_PART = [""]
ATTACH_NAMES = ("эскизы на базовых плоскостях детали (XY, XZ, YZ)",
                "своя плоскость и ось (datum, современная фабрика)",
                "своя плоскость и ось (datum, классическая фабрика)",
                "новая система координат (эскизы НЕ редактируются)",
                "фиксированная аналитическая плоскость")


def body_of(feat):
    return feat.GetBodies()[0]


def loc(p):
    return (float(p[0]) - _OFS[0], float(p[1]) - _OFS[1], float(p[2]) - _OFS[2])


def P3(p):
    try:
        if isinstance(p, NXOpen.Point3d):
            p = (p.X, p.Y, p.Z)
    except Exception:
        pass
    q = loc(p)
    b = _BASE[0]
    if b is not None and b[1]:
        n, c0 = b[0], b[1]
        q = (q[0] - c0 * n[0], q[1] - c0 * n[1], q[2] - c0 * n[2])
    return NXOpen.Point3d(q[0], q[1], q[2])


def frame_of(zdir):
    zz = tuple(float(v) for v in zdir)
    ax = (1.0, 0.0, 0.0)
    if abs(zz[0]) > 0.9:
        ax = (0.0, 1.0, 0.0)
    d = sum(a * b for a, b in zip(ax, zz))
    xx = tuple(a - d * b for a, b in zip(ax, zz))
    ln = math.sqrt(sum(a * a for a in xx))
    xx = tuple(a / ln for a in xx)
    yy = (zz[1] * xx[2] - zz[2] * xx[1], zz[2] * xx[0] - zz[0] * xx[2], zz[0] * xx[1] - zz[1] * xx[0])
    return xx, yy, zz


def matrix_of(xx, yy, zz):
    m = NXOpen.Matrix3x3()
    m.Xx, m.Xy, m.Xz = xx[0], xx[1], xx[2]
    m.Yx, m.Yy, m.Yz = yy[0], yy[1], yy[2]
    m.Zx, m.Zy, m.Zz = zz[0], zz[1], zz[2]
    return m


def _vsub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _unit(a):
    ln = math.sqrt(_dot(a, a))
    return (a[0] / ln, a[1] / ln, a[2] / ln) if ln > 1e-12 else (0.0, 0.0, 0.0)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _t3(p):
    return (p.X, p.Y, p.Z)


def _pt_on(c):
    try:
        return _t3(c.StartPoint)
    except Exception:
        pass
    try:
        return _t3(c.CenterPoint)
    except Exception:
        pass
    return None


def _arc_ends(c):
    try:
        return (_t3(c.StartPoint), _t3(c.EndPoint))
    except Exception:
        return (None, None)


def _dom(v):
    a = [abs(float(x)) for x in v]
    k = a.index(max(a))
    return "XYZ"[k] if a[k] > 0.999 else None


def _numv(v):
    if abs(v) < 1e-12:
        v = 0.0
    s = "%.10g" % v
    if "e" in s:
        s = "%.12f" % v
    return s


def _sk_diag(msg, key=None):
    if key is not None:
        n = _DIAG_N.get(key, 0) + 1
        _DIAG_N[key] = n
        if n > 2:
            return
    if len(_DIAG) < 400 and msg not in _DIAG:
        _DIAG.append(msg)


def _expr_names(wp):
    out = set()
    try:
        for e in wp.Expressions:
            out.add(e.Name)
    except Exception:
        pass
    return out


class _Watch(object):
    def __init__(self, wp):
        self.wp = wp
        self.before = set()

    def __enter__(self):
        self.before = _expr_names(self.wp)

    def __exit__(self, *exc):
        _PURGE.update(_expr_names(self.wp) - self.before)
        return False


def _base_scan(wp):
    out = {}
    feat = None
    try:
        for f in wp.Features:
            if type(f).__name__ in ("DatumCsys", "DatumCsysFeature"):
                feat = f
                break
    except Exception as e:
        _sk_diag("базовая система координат: %s: %s" % (e.__class__.__name__, e))
    if feat is not None:
        out["csys"] = feat
        db = None
        objs = []
        try:
            db = wp.Features.CreateDatumCsysBuilder(feat)
            objs = list(db.GetCommittedObjects())
        except Exception as e:
            _sk_diag("объекты базовой системы координат: %s: %s" % (e.__class__.__name__, e))
        if db is not None:
            try:
                db.Destroy()
            except Exception:
                pass
        for ob in objs:
            tn = type(ob).__name__
            try:
                if tn == "DatumPlane":
                    nm = _dom(_t3(ob.Normal))
                    if nm is not None:
                        out.setdefault(("pl", nm), ob)
                elif tn == "DatumAxis":
                    nm = _dom(_t3(ob.Direction))
                    if nm is not None:
                        out.setdefault(("ax", nm), ob)
                elif tn == "Point" and "pt" not in out:
                    out["pt"] = ob
            except Exception:
                pass
    for nm, ax in (("XY", "Z"), ("XZ", "Y"), ("YZ", "X")):
        if ("pl", ax) not in out:
            try:
                ob = wp.Datums.FindObject("DATUM_CSYS(0) %s plane" % nm)
                if type(ob).__name__ == "DatumPlane":
                    out[("pl", ax)] = ob
                    out.setdefault("csys", ob)
            except Exception:
                pass
    for nm in ("X", "Y", "Z"):
        if ("ax", nm) not in out:
            try:
                ob = wp.Datums.FindObject("DATUM_CSYS(0) %s axis" % nm)
                if type(ob).__name__ == "DatumAxis":
                    out[("ax", nm)] = ob
                    out.setdefault("csys", ob)
            except Exception:
                pass
    if "pt" not in out:
        try:
            ob = wp.Points.FindObject("DATUM_CSYS(0)")
            if type(ob).__name__ == "Point":
                out["pt"] = ob
        except Exception:
            pass
    return out


def _base(wp):
    try:
        key = wp.Tag
    except Exception:
        key = id(wp)
    if key not in _BASES:
        _BASES[key] = _base_scan(wp)
    return _BASES[key]


def _make_base(wp):
    s = NXOpen.Session.GetSession()
    mark = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "base_csys")
    db = None
    try:
        db = wp.Features.CreateDatumCsysBuilder(NXOpen.Features.Feature.Null)
        feat = db.Commit()
        db.Destroy()
        db = None
        s.DeleteUndoMark(mark, None)
        return feat
    except Exception as e:
        _sk_diag("базовая система координат детали не создана: %s: %s" % (e.__class__.__name__, e))
        if db is not None:
            try:
                db.Destroy()
            except Exception:
                pass
        try:
            s.UndoToMark(mark, None)
            s.DeleteUndoMark(mark, None)
        except Exception:
            pass
    return None


def ensure_base(wp):
    b = _base(wp)
    if (b.get(("pl", "Z")) is not None and b.get(("ax", "X")) is not None
            and b.get("pt") is not None):
        return b
    if b.get("csys") is not None or b.get("no_make"):
        return b
    if _make_base(wp) is None:
        b["no_make"] = True
        return b
    try:
        key = wp.Tag
    except Exception:
        key = id(wp)
    _BASES[key] = _base_scan(wp)
    return _BASES[key]


def _axis_along(wp, vec, cands=None):
    for ob in (cands if cands is not None else []):
        try:
            d = _unit(_t3(ob.Direction))
        except Exception:
            continue
        if abs(_dot(d, vec)) > 0.99:
            return ob
    return None


def _sk_frame(s, wp, sk, o, xx, yy, zn, strict):
    o3 = (o.X, o.Y, o.Z)
    pm = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "sketch_probe")
    try:
        probe = wp.Curves.CreateLine(o, NXOpen.Point3d(o.X + xx[0], o.Y + xx[1], o.Z + xx[2]))
        sk.AddGeometry(probe, NXOpen.Sketch.InferConstraintsOption.InferNoConstraints)
    except Exception as e:
        _sk_diag("проба эскиза: %s: %s" % (e.__class__.__name__, e))
    finally:
        s.UndoToMark(pm, None)
        s.DeleteUndoMark(pm, None)
    N = X = Y = None
    try:
        m = sk.Orientation.Element
        rows = [_unit((m.Xx, m.Xy, m.Xz)), _unit((m.Yx, m.Yy, m.Yz)), _unit((m.Zx, m.Zy, m.Zz))]
        for c in (rows[2], _unit((m.Xx, m.Yx, m.Zx)), _cross(rows[0], rows[1])):
            if abs(_dot(c, zn)) > 0.9999:
                N = c
                break
        if abs(_dot(rows[0], zn)) < 1e-6 and abs(_dot(rows[1], zn)) < 1e-6 and abs(_dot(rows[0], rows[1])) < 1e-6:
            X, Y = rows[0], rows[1]
    except Exception as e:
        _sk_diag("ориентация эскиза не прочитана: %s: %s" % (e.__class__.__name__, e))
    if X is None:
        pm = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "sketch_probe")
        try:
            a = wp.Curves.CreateArc(o, sk.Orientation, 1.0, 0.0, math.pi / 2)
            s1, e1 = _arc_ends(a)
            if s1 is not None:
                dx = _vsub(s1, o3)
                dy = _vsub(e1, o3)
                if abs(math.sqrt(_dot(dx, dx)) - 1.0) < 1e-6 and abs(math.sqrt(_dot(dy, dy)) - 1.0) < 1e-6 \
                        and abs(_dot(dx, zn)) < 1e-6 and abs(_dot(dy, zn)) < 1e-6 \
                        and abs(_dot(dx, dy)) < 1e-6:
                    X, Y = _unit(dx), _unit(dy)
        except Exception as e:
            _sk_diag("проба системы координат эскиза (дуга): %s: %s" % (e.__class__.__name__, e))
        finally:
            s.UndoToMark(pm, None)
            s.DeleteUndoMark(pm, None)
    org = o3
    try:
        org = _t3(sk.Origin)
    except Exception as e:
        _sk_diag("начало эскиза не прочитано: %s: %s" % (e.__class__.__name__, e))
    inplane = abs(_dot(zn, _vsub(org, o3))) < 1e-6
    if strict and not (inplane and N is not None and X is not None):
        raise RuntimeError("плоскость или система координат эскиза не подтверждены")
    if not inplane or N is None:
        _sk_diag("не подтверждена плоскость эскиза: %s" % ("начало вне плоскости" if not inplane else "нормаль"))
    if X is None:
        X, Y = xx, yy
    return org, X, Y


def _sk_onbase(s, wp, o, xx, yy, zn, var):
    b = _base(wp)
    pl = b.get(("pl", _dom(zn)))
    if pl is None:
        return None
    mark = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "sketch_base")
    skb = None
    step = "фабрика эскиза"
    try:
        skb = (wp.Sketches.CreateSketchInPlaceBuilder2(NXOpen.Sketch.Null) if var != 3
               else wp.Sketches.CreateNewSketchInPlaceBuilder(NXOpen.Sketch.Null))
        if var == 2:
            step = "PlaneReference"
            skb.PlaneReference = pl
        else:
            step = "PlaneOrFace"
            skb.PlaneOrFace.Value = pl
        if var == 1:
            step = "Axis"
            cands = [b[("ax", nm)] for nm in ("X", "Y", "Z") if ("ax", nm) in b]
            skb.Axis.Value = _axis_along(wp, xx, cands)
        step = "SketchOrigin"
        org = b.get("pt")
        if org is None:
            try:
                ob = _t3(pl.Origin)
            except Exception as e:
                _sk_diag("начало базовой плоскости не прочитано: %s: %s" % (e.__class__.__name__, e))
                ob = o
            org = wp.Points.CreatePoint(NXOpen.Point3d(ob[0], ob[1], ob[2]))
        skb.SketchOrigin = org
        step = "PlaneOption"
        skb.PlaneOption = (NXOpen.Sketch.PlaneOption.ExistingPlane if var == 2
                           else NXOpen.Sketch.PlaneOption.Inferred)
        step = "Commit"
        sk = skb.Commit()
        skb.Destroy()
        skb = None
        step = "Activate"
        sk.Activate(RVF)
        step = "проверка плоскости"
        fr = _sk_frame(s, wp, sk, o, xx, yy, zn, True)
        step = "проверка начала"
        obase = _t3(pl.Origin)
        try:
            sob = _t3(sk.Origin)
        except Exception:
            sob = None
        if sob is not None and _moved(sob, obase) > 1e-5:
            raise RuntimeError("начало эскиза не совпадает с началом системы координат детали")
        s.DeleteUndoMark(mark, None)
        _ORIGIN_PT[0] = org
        return (sk, obase) + fr[1:]
    except Exception as e:
        _sk_diag("эскиз на базовой плоскости (вариант %d), шаг «%s»: %s: %s"
                % (var, step, e.__class__.__name__, e), "base%d" % var)
        if skb is not None:
            try:
                skb.Destroy()
            except Exception:
                pass
        _ORIGIN_PT[0] = None
        s.UndoToMark(mark, None)
        s.DeleteUndoMark(mark, None)
        return None


def _sk_datum(s, wp, o, xx, yy, zz, modern):
    mark = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "sketch_datum")
    skb = None
    step = "фабрика эскиза"
    try:
        skb = (wp.Sketches.CreateSketchInPlaceBuilder2(NXOpen.Sketch.Null) if modern
               else wp.Sketches.CreateNewSketchInPlaceBuilder(NXOpen.Sketch.Null))
        step = "базовая плоскость"
        pl = wp.Datums.CreateFixedDatumPlane(o, matrix_of(xx, yy, zz))
        step = "базовая ось"
        ax = wp.Datums.CreateFixedDatumAxis(o, NXOpen.Point3d(o.X + xx[0], o.Y + xx[1], o.Z + xx[2]))
        if not _FREE[0]:
            try:
                _DATUM_AX2[0] = wp.Datums.CreateFixedDatumAxis(
                    o, NXOpen.Point3d(o.X + yy[0], o.Y + yy[1], o.Z + yy[2]))
            except Exception as e:
                _sk_diag("вторая базовая ось (не критично): %s: %s" % (e.__class__.__name__, e))
        step = "PlaneOrFace"
        try:
            skb.PlaneOrFace.Value = pl
        except Exception as e:
            _sk_diag("шаг PlaneOrFace (не критично): %s: %s" % (e.__class__.__name__, e))
            step = "PlaneReference"
            skb.PlaneReference = pl
        try:
            skb.Axis.Value = ax
        except Exception as e:
            _sk_diag("шаг Axis (не критично): %s: %s" % (e.__class__.__name__, e))
        step = "SketchOrigin"
        org = wp.Points.CreatePoint(o)
        skb.SketchOrigin = org
        step = "PlaneOption"
        try:
            skb.PlaneOption = NXOpen.Sketch.PlaneOption.Inferred
        except Exception:
            skb.PlaneOption = NXOpen.Sketch.PlaneOption.ExistingPlane
        step = "Commit"
        sk = skb.Commit()
        skb.Destroy()
        skb = None
        step = "Activate"
        sk.Activate(RVF)
        step = "проверка плоскости"
        fr = _sk_frame(s, wp, sk, o, xx, yy, _unit(zz), False)
        s.DeleteUndoMark(mark, None)
        _ORIGIN_PT[0] = org
        _DATUM_AX[0] = ax
        return (sk,) + fr
    except Exception as e:
        _sk_diag("привязка к базовой плоскости (%s), шаг «%s»: %s: %s"
                % ("современная фабрика" if modern else "классическая фабрика", step,
                   e.__class__.__name__, e))
        if skb is not None:
            try:
                skb.Destroy()
            except Exception:
                pass
        _ORIGIN_PT[0] = None
        _DATUM_AX[0] = None
        _DATUM_AX2[0] = None
        s.UndoToMark(mark, None)
        s.DeleteUndoMark(mark, None)
        return None


def _sk_newcsys(s, wp, o, xx, yy, zz):
    skb = wp.Sketches.CreateSketchInPlaceBuilder2(NXOpen.Sketch.Null)
    try:
        skb.PlaneOption = NXOpen.Sketch.PlaneOption.NewCsys
        skb.Csystem = wp.CoordinateSystems.CreateCoordinateSystem(o, matrix_of(xx, yy, zz), False)
        sk = skb.Commit()
        skb.Destroy()
        sk.Activate(RVF)
        return (sk,) + _sk_frame(s, wp, sk, o, xx, yy, _unit(zz), False)
    except Exception:
        try:
            skb.Destroy()
        except Exception:
            pass
        return None


def _sk_legacy(s, wp, o, xx, yy, zz):
    try:
        cs = wp.CoordinateSystems.CreateCoordinateSystem(o, matrix_of(xx, yy, zz), False)
        wp.WCS.SetCoordinateSystem(cs)
    except Exception:
        pass
    skb = wp.Sketches.CreateSketchInPlaceBuilder2(NXOpen.Sketch.Null)
    try:
        org = wp.Points.CreatePoint(o)
        skb.SketchOrigin = org
        skb.PlaneOption = NXOpen.Sketch.PlaneOption.ExistingPlane
        skb.PlaneReference = wp.Planes.CreateFixedPlane(o, matrix_of(xx, yy, zz))
        sk = skb.Commit()
        skb.Destroy()
        sk.Activate(RVF)
        fr = _sk_frame(s, wp, sk, o, xx, yy, _unit(zz), False)
        _ORIGIN_PT[0] = org
        return (sk,) + fr
    except Exception:
        _ORIGIN_PT[0] = None
        try:
            skb.Destroy()
        except Exception:
            pass
        return None


def new_sketch(wp, origin, zdir, level=False):
    xx, yy, zz = frame_of(zdir)
    s = NXOpen.Session.GetSession()
    zn = _unit(zz)
    dom = _dom(zn)
    _ATTACH[0] = 1 if (dom is None or _BASEF[0] >= 3) else 0
    _SK_N[0] += 1
    while _ATTACH[0] < 5:
        m = _ATTACH[0]
        _BASE[0] = None
        _ORIGIN_PT[0] = None
        _DATUM_AX[0] = None
        _DATUM_AX2[0] = None
        o = P3(origin)
        res = None
        sk = None
        how = ""
        if m == 0:
            c0 = _dot(zn, _t3(o))
            shifted = abs(c0) > 1e-6
            if (not _NOBASE[0] and not (shifted and (level or "base_shift" in _BAD))
                    and ensure_base(wp).get(("pl", dom)) is not None):
                _BASE[0] = (zn, c0)
                oq = P3(origin)
                for var in (0, 2, 1, 3):
                    res = _sk_onbase(s, wp, oq, xx, yy, zn, var)
                    if res is not None:
                        _MODES[0] += 1
                        _BASEF[0] = 0
                        sk, o = res[0], res[1]
                        how = "базовая плоскость"
                        break
                if sk is None:
                    _BASE[0] = None
                    _BASEF[0] += 1
        elif m in (1, 2):
            res = _sk_datum(s, wp, o, xx, yy, zz, m == 1)
            how = "своя плоскость"
        elif m == 3:
            res = _sk_newcsys(s, wp, o, xx, yy, zz)
            how = "новая система координат"
        else:
            res = _sk_legacy(s, wp, o, xx, yy, zz)
            how = "фиксированная плоскость"
        if m > 0 and res is not None:
            _MODES[m] += 1
            sk, o = res[0], res[1]
        if sk is not None:
            return (sk,) + tuple(res[1:]) + (how,)
        _ATTACH[0] = m + 1
    raise RuntimeError("не удалось создать эскиз: ни один способ привязки не сработал")


def sk_reset():
    _BASE[0] = None
    _BASES.clear()
    _ORIGIN_PT[0] = None
    _DATUM_AX[0] = None
    _DATUM_AX2[0] = None
    _AXES[0] = (None, None)
    _SK[0] = None


def sk_add(curve):
    _ACTIVE[0].AddGeometry(curve, NXOpen.Sketch.InferConstraintsOption.InferNoConstraints)


def _sk_axes(wp, X, Y):
    cands = []
    if _BASE[0] is not None:
        b = _base(wp)
        cands = [b[("ax", nm)] for nm in ("X", "Y", "Z") if ("ax", nm) in b]
    elif _DATUM_AX[0] is not None:
        cands = [_DATUM_AX[0]] + ([_DATUM_AX2[0]] if _DATUM_AX2[0] is not None else [])
    _AXES[0] = (_axis_along(wp, X, cands), _axis_along(wp, Y, cands))


def sk_begin(wp, origin, zdir, level=False):
    xx, yy, zz = frame_of(zdir)
    sk, o, X, Y, how = new_sketch(wp, origin, zdir, level)
    _SK[0] = {"sk": sk, "wp": wp, "o": o, "X": X, "Y": Y, "zn": _unit(zz), "figs": [],
              "n": _SK_N[0], "made": 0, "off": 8.0, "base": _BASE[0],
              "how": how}
    _sk_axes(wp, X, Y)
    _ACTIVE[0] = sk
    return sk


def _fig_new():
    rec = _SK[0]
    fig = []
    if rec is not None:
        rec["figs"].append(fig)
    return fig


def _fig_add(fig, kind, c, a, b, ctr=None, r=0.0, span=0.0):
    if fig is not None:
        fig.append({"k": kind, "c": c, "p1": _t3(a), "p2": _t3(b), "ctr": ctr, "r": r, "span": span})


def curve_poly(wp, pts):
    cs = []
    n = len(pts)
    fig = _fig_new()
    pp = [P3(pts[i]) for i in range(n)]
    for i in range(n):
        a, b = pp[i], pp[(i + 1) % n]
        d = _vsub(_t3(b), _t3(a))
        if math.sqrt(_dot(d, d)) < 1e-9:
            continue
        c = wp.Curves.CreateLine(a, b)
        cs.append(c)
        _fig_add(fig, "L", c, a, b)
    for c in cs:
        sk_add(c)
    return cs


def curve_circle(wp, center, radius, zdir):
    xx, yy, zz = frame_of(zdir)
    c0 = P3(center)
    c = wp.Curves.CreateArc(c0, NXOpen.Vector3d(*xx), NXOpen.Vector3d(*yy),
                            radius, 0.0, 2.0 * math.pi)
    _fig_add(_fig_new(), "A", c, c0, c0, _t3(c0), radius, 2.0 * math.pi)
    sk_add(c)
    return c


def _arc_ok(c, p0, p1, want):
    try:
        cc = _t3(c.CenterPoint)
        r = float(c.Radius)
    except Exception:
        cc = r = None
    if cc is not None:
        for p in (p0, p1):
            d = (p[0] - cc[0], p[1] - cc[1], p[2] - cc[2])
            if abs(math.sqrt(_dot(d, d)) - r) > 1e-5 * max(1.0, r):
                return False
    try:
        s, e = _t3(c.StartPoint), _t3(c.EndPoint)
        if _moved(s + e, list(p0) + list(p1)) >= 1e-5:
            return False
    except Exception:
        pass
    try:
        ln = float(c.GetLength())
        return abs(ln - want) <= 1e-4 * max(1.0, want)
    except Exception:
        pass
    try:
        sw = float(c.EndAngle) - float(c.StartAngle)
        return abs(sw * r - want) <= 1e-4 * max(1.0, want) or \
            abs((sw + 2.0 * math.pi) * r - want) <= 1e-4 * max(1.0, want)
    except Exception:
        return True


def curve_arc_seg(wp, a, b, ctr, r, zdir, up):
    xx, yy, zz = frame_of(zdir)
    ca, cb, cc = P3(a), P3(b), P3(ctr)
    c3 = _t3(cc)

    def ang(p):
        return math.atan2(_dot(_vsub(_t3(p), c3), yy), _dot(_vsub(_t3(p), c3), xx))

    def sweep(p, q):
        s, e = ang(p), ang(q)
        if e <= s + 1e-9:
            e += 2.0 * math.pi
        return s, e

    s0, e0 = sweep(ca, cb)
    m = (s0 + e0) / 2.0
    mid = (cc.X + r * math.cos(m) * xx[0] + r * math.sin(m) * yy[0],
           cc.Y + r * math.cos(m) * xx[1] + r * math.sin(m) * yy[1],
           cc.Z + r * math.cos(m) * xx[2] + r * math.sin(m) * yy[2])
    if _dot(_vsub(mid, c3), up) >= 0.0:
        p, q, (s, e) = ca, cb, (s0, e0)
    else:
        p, q, (s, e) = cb, ca, sweep(cb, ca)
    want = r * (e - s)
    for (st, en) in ((s, e), (s + 2.0 * math.pi, e + 2.0 * math.pi), (s - 2.0 * math.pi, e - 2.0 * math.pi)):
        c = wp.Curves.CreateArc(cc, NXOpen.Vector3d(*xx), NXOpen.Vector3d(*yy), r, st, en)
        if _arc_ok(c, _t3(p), _t3(q), want):
            return c, p, q
    raise RuntimeError("дуга не создана в заданном направлении")


def make_section(wp, curves, help_pt):
    sec = wp.Sections.CreateSection(0.0005, 0.0005, 0.05)
    rule = wp.ScRuleFactory.CreateRuleCurveDumb(list(curves))
    sec.AddToSection([rule], curves[0], NXOpen.NXObject.Null, NXOpen.NXObject.Null,
                     help_pt, NXOpen.Section.Mode.Create, False)
    return sec


class _Shift(Exception):
    def __init__(self):
        Exception.__init__(self, "выдавка от базовой плоскости не подтверждена")


def _bbox_of(body):
    try:
        return list(body.GetBoundingBox())
    except Exception:
        pass
    try:
        uf = NXOpen.UF.UFSession.GetUFSession()
        return list(uf.Modeling.AskBoundingBox(body.Tag))
    except Exception:
        pass
    try:
        uf = NXOpen.UF.UFSession.GetUFSession()
        mn = list(uf.Modeling.AskBoundingBoxExact(body.Tag, None))
        return mn
    except Exception:
        return None


def _limits_ok(feat, n, lo, hi):
    k = max(range(3), key=lambda i: abs(n[i]))
    try:
        bb = _bbox_of(feat.GetBodies()[0])
        if bb is None:
            raise RuntimeError("габариты не возвращены")
        low, high = (bb[k], bb[k + 3]) if n[k] >= 0.0 else (-bb[k + 3], -bb[k])
    except Exception as e:
        _sk_diag("габариты выдавки не прочитаны: %s: %s" % (e.__class__.__name__, e), "limits")
        return None
    return (abs(low - min(0.0, lo, hi)) <= 0.25 and abs(high - max(0.0, lo, hi)) <= 0.25)


def do_extrude(wp, curves, zdir, dist, mode, targets=None):
    s = NXOpen.Session.GetSession()
    rec = _SK[0]
    b = rec["base"] if rec is not None else None
    help_pt = None
    if rec is not None:
        figs = rec.get("figs") or []
        if figs and figs[0]:
            sg = figs[0][0]
            if sg["k"] == "A" and sg["span"] >= 2.0 * math.pi - 1e-9:
                x0 = rec["X"]
                help_pt = tuple(sg["ctr"][i] + sg["r"] * x0[i] for i in range(3))
            else:
                help_pt = sg["p1"]
    if help_pt is None:
        help_pt = _pt_on(curves[0])
    if help_pt is None:
        raise RuntimeError("опорную точку сечения не прочитать")
    ref = NXOpen.Point3d(*help_pt)
    zv = [float(v) for v in zdir]
    shifted = False
    verifiable = mode == B_CREATE and targets is None
    if b is not None:
        shifted = abs(b[1]) > 1e-6
        if shifted and not verifiable and not _LIM_OK[0]:
            probe = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "extrude_probe")
            try:
                do_extrude(wp, curves, zdir, dist, B_CREATE, None)
            finally:
                s.UndoToMark(probe, None)
                s.DeleteUndoMark(probe, None)
    sec = make_section(wp, curves, NXOpen.Point3d(*help_pt))
    ext = wp.Features.CreateExtrudeBuilder(None)
    ext.Section = sec
    lo = hi = 0.0
    if b is not None:
        n = b[0]
        lo = b[1]
        hi = lo + (1.0 if _dot(n, zv) >= 0.0 else -1.0) * dist
        if hi < lo:
            lo, hi = hi, lo
        ext.Direction = wp.Directions.CreateDirection(ref, NXOpen.Vector3d(*n), UPD)
        ext.Limits.StartExtend.Value.SetFormula("%.6g" % lo)
        ext.Limits.EndExtend.Value.SetFormula("%.6g" % hi)
    else:
        ext.Direction = wp.Directions.CreateDirection(ref, NXOpen.Vector3d(*zv), UPD)
        ext.Limits.StartExtend.Value.SetFormula("0")
        ext.Limits.EndExtend.Value.SetFormula("%.6f" % dist)
    ext.BooleanOperation.Type = mode
    if targets is not None:
        ext.BooleanOperation.SetTargetBodies(list(targets))
    ext.FeatureOptions.BodyType = SOLID
    mark = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "extrude") if b is not None else None
    try:
        with _Watch(wp):
            feat = ext.CommitFeature()
    finally:
        ext.Destroy()
    if b is not None:
        ok = _limits_ok(feat, b[0], lo, hi) if (shifted or verifiable) else None
        if shifted and not verifiable and not _LIM_OK[0]:
            _LIM_N[0] += 1
            if _LIM_N[0] >= 2:
                _LIM_OK[0] = True
        if shifted and ok is False:
            s.UndoToMark(mark, None)
            s.DeleteUndoMark(mark, None)
            raise _Shift()
        if verifiable and ok is True:
            _LIM_OK[0] = True
        s.DeleteUndoMark(mark, None)
    return feat


def _unstat(rec):
    if rec is None or "st" not in rec:
        return
    _STATS[rec["st"]] -= 1
    _STATS["auto"] -= rec.get("auto", 0)
    _STATS["fix"] -= rec.get("fix", 0)
    del rec["st"]


def extrude_sketch(wp, zdir, dist, mode, draw, arg=None, targets=None):
    s = NXOpen.Session.GetSession()
    mark = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "profile")
    try:
        try:
            return do_extrude(wp, draw(wp, arg), zdir, dist, mode, targets)
        except _Shift:
            s.UndoToMark(mark, None)
            _unstat(_SK[0])
            _BASES.clear()
            _NOBASE[0] = True
            _sk_diag("выдавка от базовой плоскости не подтверждена, профиль построен на своей плоскости "
                     "(деталь %s)" % _PART[0], "shift")
            if _SHIFTF[0] >= 2:
                _BAD.add("base_shift")
            else:
                _SHIFTF[0] += 1
            try:
                return do_extrude(wp, draw(wp, arg), zdir, dist, mode, targets)
            finally:
                _NOBASE[0] = False
    finally:
        s.DeleteUndoMark(mark, None)


def _draw_poly(wp, arg):
    pts, zdir = arg
    sk_begin(wp, pts[0], zdir)
    cs = curve_poly(wp, pts)
    sk_end()
    return cs


def poly_extrude(wp, pts, zdir, dist, mode, targets=None):
    return extrude_sketch(wp, zdir, dist, mode, _draw_poly, (pts, zdir), targets)


def _draw_circle(wp, arg):
    center, radius, zdir = arg
    sk_begin(wp, center, zdir)
    cs = [curve_circle(wp, center, radius, zdir)]
    sk_end()
    return cs


def circle_extrude(wp, center, radius, zdir, dist, mode, targets=None):
    return extrude_sketch(wp, zdir, dist, mode, _draw_circle, (center, radius, zdir), targets)


def _draw_seg(wp, arg):
    a, b, ctr, r, zdir, up = arg
    s = NXOpen.Session.GetSession()
    sk_begin(wp, a, zdir)
    mark = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "sketch_seg")
    try:
        fig = _fig_new()
        c, q0, q1 = curve_arc_seg(wp, b, a, ctr, r, zdir, up)
        _fig_add(fig, "A", c, q0, q1, _t3(P3(ctr)), r, math.pi)
        ln = wp.Curves.CreateLine(q1, q0)
        _fig_add(fig, "L", ln, q1, q0)
        sk_add(ln)
        sk_add(c)
    except Exception as e:
        if _ACTIVE[0] is not None:
            try:
                _ACTIVE[0].Deactivate(RVF, ULM)
            except Exception:
                pass
            _ACTIVE[0] = None
        _BASE[0] = None
        s.UndoToMark(mark, None)
        s.DeleteUndoMark(mark, None)
        _sk_diag("профиль «линия + дуга» не построен: %s: %s" % (e.__class__.__name__, e), "seg")
        raise
    s.DeleteUndoMark(mark, None)
    sk_end()
    return [ln, c]


def segment_extrude(wp, a, b, ctr, r, zdir, up, dist, mode, targets=None):
    return extrude_sketch(wp, zdir, dist, mode, _draw_seg, (a, b, ctr, r, zdir, up), targets)


def revolve_xz(wp, profile, z0=0.0, mode=B_CREATE, targets=None):
    pts3d = [(p[0], 0.0, p[1]) for p in profile]
    sk_begin(wp, (0.0, 0.0, 0.0), (0.0, 1.0, 0.0), True)
    curves = curve_poly(wp, pts3d)
    sk_end()
    sec = make_section(wp, curves, P3(pts3d[0]))
    ax0 = P3((0.0, 0.0, z0))
    with _Watch(wp):
        rev = wp.Features.CreateRevolveBuilder(NXOpen.Features.Feature.Null)
        rev.Axis = wp.Axes.CreateAxis(wp.Points.CreatePoint(ax0),
                                     wp.Directions.CreateDirection(ax0, NXOpen.Vector3d(0.0, 0.0, 1.0), UPD), UPD)
        rev.Section = sec
        rev.Limits.StartExtend.Value.SetFormula("0")
        rev.Limits.EndExtend.Value.SetFormula("360")
        rev.Tolerance = 0.0005
        rev.BooleanOperation.Type = mode
        if targets is not None:
            rev.BooleanOperation.SetTargetBodies(list(targets))
        feat = rev.CommitFeature()
        rev.Destroy()
    return feat


def revolve_gen(wp, profile, plane_origin, plane_zdir, axis_origin, axis_dir,
                mode=B_CREATE, targets=None):
    po = tuple(float(v) for v in plane_origin)
    xx, yy, zz = frame_of(plane_zdir)
    pts3d = [tuple(po[k] + p[0] * xx[k] + p[1] * yy[k] for k in range(3)) for p in profile]
    sk_begin(wp, plane_origin, plane_zdir, True)
    curves = curve_poly(wp, pts3d)
    sk_end()
    sec = make_section(wp, curves, P3(pts3d[0]))
    ao = P3(axis_origin)
    with _Watch(wp):
        rev = wp.Features.CreateRevolveBuilder(NXOpen.Features.Feature.Null)
        rev.Axis = wp.Axes.CreateAxis(wp.Points.CreatePoint(ao),
                                     wp.Directions.CreateDirection(ao, NXOpen.Vector3d(*[float(v) for v in axis_dir]),
                                                                   UPD), UPD)
        rev.Section = sec
        rev.Limits.StartExtend.Value.SetFormula("0")
        rev.Limits.EndExtend.Value.SetFormula("360")
        rev.Tolerance = 0.0005
        rev.BooleanOperation.Type = mode
        if targets is not None:
            rev.BooleanOperation.SetTargetBodies(list(targets))
        feat = rev.CommitFeature()
        rev.Destroy()
    return feat


def boolean_bodies(wp, target, tool, op):
    bb = wp.Features.CreateBooleanBuilderUsingCollector(NXOpen.Features.BooleanFeature.Null)
    try:
        bb.Operation = op
        ct = wp.ScCollectors.CreateCollector()
        ct.AddRules([wp.ScRuleFactory.CreateRuleBodyDumb([target], False)])
        bb.TargetBodyCollector = ct
        cl = wp.ScCollectors.CreateCollector()
        cl.AddRules([wp.ScRuleFactory.CreateRuleBodyDumb([tool], False)])
        bb.ToolBodyCollector = cl
        with _Watch(wp):
            feat = bb.CommitFeature()
        bb.Destroy()
        return feat
    except Exception:
        try:
            bb.Destroy()
        except Exception:
            pass
        raise


def intersect_bodies(wp, b1, b2):
    return boolean_bodies(wp, b1, b2, NXOpen.Features.Feature.BooleanType.Intersect)


def unite_bodies(wp, target, tool):
    return boolean_bodies(wp, target, tool, NXOpen.Features.Feature.BooleanType.Unite)


def _hide_guide(*feats):
    """Направляющая спираль пружины остаётся в модели отдельной кривой; на чертежах её показывать
    не нужно — все кривые признака уходят на слой 250 (в видах чертежа слои > 61 не отображаются)."""
    for hf in feats:
        try:
            for e in hf.GetEntities():
                if isinstance(e, NXOpen.Curve):
                    e.Layer = 250
        except Exception:
            pass


def spring_sweep(wp, ox, oy, oz, xx, yy, zz, mean_r, wire, n, pitch, left=False):
    o = loc((ox, oy, oz))
    po = wp.Points.CreatePoint(NXOpen.Point3d(*o))
    dx = wp.Directions.CreateDirection(NXOpen.Point3d(*o), NXOpen.Vector3d(*xx), UPD)
    dz = wp.Directions.CreateDirection(NXOpen.Point3d(*o), NXOpen.Vector3d(*zz), UPD)
    xf = wp.Xforms.CreateXformByPointXDirZDir(po, dx, dz, UPD, 1.0)
    cs = wp.CoordinateSystems.CreateCoordinateSystem(xf, UPD)
    with _Watch(wp):
        hb = wp.Features.CreateHelixBuilder(NXOpen.Features.Helix.Null)
        hb.StartAngle.Value = 0.0
        hb.SizeOption = SZO.Radius
        hb.SizeLaw.Value.Value = mean_r
        hb.PitchLaw.Value.Value = pitch
        hb.LengthMethod = NXOpen.Features.HelixBuilder.LengthMethods.Turns
        hb.Turns.SetFormula("%.4f" % n)
        hb.TurnDirection = LH if left else RH
        hb.CoordinateSystem = cs
        hf = hb.CommitFeature()
        hb.Destroy()
    guide = None
    for e in hf.GetEntities():
        if isinstance(e, NXOpen.Curve):
            guide = e
            break
    c0 = (ox + mean_r * xx[0], oy + mean_r * xx[1], oz + mean_r * xx[2])
    if left:
        yy = tuple(-v for v in yy)
    tv = (2.0 * math.pi * mean_r * yy[0] + pitch * zz[0],
          2.0 * math.pi * mean_r * yy[1] + pitch * zz[1],
          2.0 * math.pi * mean_r * yy[2] + pitch * zz[2])
    ln = math.sqrt(sum(v * v for v in tv))
    tv = (tv[0] / ln, tv[1] / ln, tv[2] / ln)
    sk_begin(wp, c0, tv)
    c = curve_circle(wp, c0, wire / 2.0, tv)
    sk_end()
    hp = NXOpen.Point3d(*loc(c0))
    with _Watch(wp):
        sw = wp.Features.CreateSweepAlongGuideBuilder(None)
        sr = wp.ScRuleFactory.CreateRuleCurveDumb([c])
        sw.Section.AddToSection([sr], c, NXOpen.NXObject.Null, NXOpen.NXObject.Null,
                                hp, NXOpen.Section.Mode.Create, False)
        gr = wp.ScRuleFactory.CreateRuleCurveDumb([guide])
        sw.Guide.AddToSection([gr], guide, NXOpen.NXObject.Null, NXOpen.NXObject.Null,
                              hp, NXOpen.Section.Mode.Create, False)
        sw.BooleanOperation.Type = B_CREATE
        sw.FeatureOptions.BodyType = SOLID
        feat = sw.CommitFeature()
        sw.Destroy()
    _hide_guide(hf)
    try:
        c.Layer = 250          # окружность-сечение свипа — тоже служебная кривая
    except Exception:
        pass
    return feat


def spring_tube(wp, ox, oy, oz, xx, yy, zz, mean_r, wire, n, pitch, left=False, leg=0.):
    o = loc((ox, oy, oz))
    pts = []
    samples = int(math.ceil(n * 36))
    if left:
        yy = tuple(-v for v in yy)
    for i in range(samples + 1):
        t = i*n / samples
        a = 2.0 * math.pi * t
        pts.append(tuple(o[k] + mean_r * math.cos(a) * xx[k] + mean_r * math.sin(a) * yy[k]
                         + pitch * t * zz[k] for k in range(3)))
    if leg:
        for idx,a,sign in [(0,0.,-1),(-1,2*math.pi*n,1)]:
            v=[sign*(-math.sin(a)*xx[k]+math.cos(a)*yy[k]) for k in range(3)]
            ext=[tuple(pts[idx][k]+leg*h*v[k]/4 for k in range(3)) for h in range(1,5)]
            pts=ext[::-1]+pts if idx==0 else pts+ext
    uf = NXOpen.UF.UFSession.GetUFSession()
    arr = []
    params = []
    total = 0.0
    m = len(pts)
    for i in range(m):
        dv = [pts[i + 1][k] - pts[i][k] for k in range(3)] if i < m - 1 else \
             [pts[i][k] - pts[i - 1][k] for k in range(3)]
        p = uf.Curve.PtSlopeCrvatr()
        p.Point = list(pts[i])
        p.Slope = dv
        p.Crvatr = [0.0, 0.0, 0.0]
        p.SlopeType = 1
        p.CrvatrType = 1
        arr.append(p)
        if i > 0:
            total += math.sqrt(sum((pts[i][k]-pts[i-1][k])**2 for k in range(3)))
        params.append(total)
    res = uf.Curve.CreateSplineThruPts(3, 0, m, arr, params, m)
    tag = res[0] if isinstance(res, (tuple, list)) else res
    sp = NXOpen.TaggedObjectManager.GetTaggedObject(tag)
    with _Watch(wp):
        tb = wp.Features.CreateTubeBuilder(NXOpen.Features.Feature.Null)
        sec = tb.PathSection
        rule = wp.ScRuleFactory.CreateRuleCurveDumb([sp])
        sec.AddToSection([rule], sp, NXOpen.NXObject.Null, NXOpen.NXObject.Null,
                         NXOpen.Point3d(*pts[0]), NXOpen.Section.Mode.Create, False)
        tb.OuterDiameter.Value = wire
        tb.InnerDiameter.Value = 0.0
        tb.Tolerance = 0.001
        tb.BooleanOption.Type = B_CREATE
        feat = tb.CommitFeature()
        tb.Destroy()
    _hide_guide(sp)
    return feat


def spring(wp, ox, oy, oz, xx, yy, zz, mean_r, wire, n, pitch, left=False):
    if _SWEEP_OK[0]:
        try:
            return spring_sweep(wp, ox, oy, oz, xx, yy, zz, mean_r, wire, n, pitch, left)
        except Exception:
            _SWEEP_OK[0] = False
    return spring_tube(wp, ox, oy, oz, xx, yy, zz, mean_r, wire, n, pitch, left)


def pack_spring(wp, spec):
    w = spec["W"]
    return spring(wp, 0.0, 0.0, spec["Z"] + w / 2.0, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0),
                  spec["D"] / 2.0, w, spec["N"], (spec["L"] - w) / spec["N"], spec is SPR_IN)


def reset_wcs(wp):
    m = NXOpen.Matrix3x3()
    m.Xx, m.Xy, m.Xz = 1.0, 0.0, 0.0
    m.Yx, m.Yy, m.Yz = 0.0, 1.0, 0.0
    m.Zx, m.Zy, m.Zz = 0.0, 0.0, 1.0
    wp.WCS.SetOriginAndMatrix(NXOpen.Point3d(0.0, 0.0, 0.0), m)
def _snap(rec):
    out = []
    for fig in rec["figs"]:
        for sg in fig:
            c = sg["c"]
            if sg["k"] != "A":
                try:
                    a, b = c.StartPoint, c.EndPoint
                    out += [a.X, a.Y, a.Z, b.X, b.Y, b.Z]
                except Exception:
                    pass
            else:
                try:
                    q = c.CenterPoint
                    out += [q.X, q.Y, q.Z, float(c.Radius)]
                except Exception:
                    pass
                try:
                    out += [float(c.StartAngle), float(c.EndAngle)]
                except Exception:
                    pass
    return out


def _moved(a, b):
    if len(a) != len(b):
        return 1e9
    d = 0.0
    for i in range(len(a)):
        d = max(d, abs(a[i] - b[i]))
    return d


def _enum_name(en, st):
    try:
        for nm in dir(en):
            if nm[:1].isupper() and st == getattr(en, nm):
                return nm
    except Exception:
        pass
    s = str(st).rsplit(".", 1)[-1].split(" ")[0]
    return s if s in ("WellConstrained", "UnderConstrained", "OverConstrained",
                      "InconsistentlyConstrained", "NotEvaluated", "Unknown") else None


def _sk_status(sk):
    ST = NXOpen.Sketch.Status
    try:
        sk.CalculateStatus()
    except Exception:
        pass
    best = (None, -1)
    for call in (lambda: sk.GetStatus(), lambda: sk.GetStatus(0)):
        try:
            r = call()
        except Exception:
            continue
        if r is None:
            continue
        nm, dof = best
        for it in (list(r) if isinstance(r, (tuple, list)) else [r]):
            try:
                if isinstance(it, ST):
                    nm = _enum_name(ST, it) or "Unknown"
                elif _enum_name(ST, it) is not None:
                    nm = _enum_name(ST, it)
                else:
                    dof = int(it)
            except Exception:
                pass
        best = (nm, dof)
        if nm is not None and dof >= 0:
            break
    return best


def _sk_upd(sk):
    try:
        sk.Update()
    except Exception:
        pass


def _undo(s, mark):
    try:
        s.UndoToMark(mark, None)
    except Exception:
        pass
    try:
        s.DeleteUndoMark(mark, None)
    except Exception:
        pass


def _cg(spec):
    T = CG_TYPES
    g = NXOpen.Sketch.ConstraintGeometry()
    g.Geometry = spec[1]
    if spec[0] == "V":
        g.PointType = T[0] if spec[2] == "S" else T[1]
    elif spec[0] == "C":
        g.PointType = T[2]
    else:
        g.PointType = T[3]
    g.SplineDefiningPointIndex = 0
    return g


def _abs_pt(rec, u, v):
    o, X, Y = rec["o"], rec["X"], rec["Y"]
    return (o[0] + u * X[0] + v * Y[0], o[1] + u * X[1] + v * Y[1], o[2] + u * X[2] + v * Y[2])


def _dg(rec, spec):
    A = AS_TYPES
    g = NXOpen.Sketch.DimensionGeometry()
    if spec[0] == "F":
        g.Geometry = None
        g.AssocType = A[2]
        g.HelpPoint = NXOpen.Point3d(*_abs_pt(rec, spec[3], spec[4]))
    else:
        g.Geometry = spec[1]
        if spec[0] == "V":
            g.AssocType = A[0] if spec[2] == "S" else A[1]
        elif spec[0] == "C":
            g.AssocType = A[3]
        else:
            g.AssocType = A[2]
        g.HelpPoint = NXOpen.Point3d(0.0, 0.0, 0.0)
    g.AssocValue = 0
    g.View = None
    return g


def _dimpt(rec, a, b, kind, cen, r=0.0):
    ua, va = a[3], a[4]
    ub, vb = (b[3], b[4]) if b is not None else (ua, va)
    mu, mv = (ua + ub) / 2.0, (va + vb) / 2.0
    if kind == "h":
        nu, nv = 0.0, 1.0
    elif kind == "v":
        nu, nv = 1.0, 0.0
    elif kind == "d":
        mu, mv, nu, nv = ua + r * 0.7, va + r * 0.7, 0.7071, 0.7071
    elif kind == "p":
        du, dv = ua - ub, va - vb
        ln = math.sqrt(du * du + dv * dv)
        nu, nv = (-dv / ln, du / ln) if ln > 1e-9 else (0.0, 1.0)
    else:
        nu, nv = 0.0, 1.0
    if (mu - cen[0]) * nu + (mv - cen[1]) * nv < 0.0:
        nu, nv = -nu, -nv
    off = rec["off"]
    return NXOpen.Point3d(*_abs_pt(rec, mu + off * nu, mv + off * nv))


def _sk_dim(rec, kind, ga, gb, pos, val):
    sk, wp = rec["sk"], rec["wp"]
    T = NXOpen.Sketch.ConstraintType
    O = NXOpen.Sketch.DimensionOption
    ex = None
    try:
        ex = wp.Expressions.CreateSystemExpression(_numv(val))
        rec["ex"].append(ex)
    except Exception as e:
        _sk_diag("выражение размера не создано: %s: %s" % (e.__class__.__name__, e), "expr")
    variants = []
    if ex is not None:
        variants += [("с выражением", ex, O.CreateAsDriving), ("с выражением, без опции", ex, None)]
    variants += [("без выражения", None, O.CreateAsDriving), ("автоматический", None, O.CreateAsAutomatic)]
    for name, e, opt in variants:
        try:
            if kind == "D":
                return sk.CreateDiameterDimension(ga, pos, e, opt) if opt is not None \
                    else sk.CreateDiameterDimension(ga, pos, e)
            if kind == "R":
                return sk.CreateRadialDimension(ga, pos, e, opt) if opt is not None \
                    else sk.CreateRadialDimension(ga, pos, e)
            tp = getattr(T, kind)
            return sk.CreateDimension(tp, ga, gb, pos, e, opt) if opt is not None \
                else sk.CreateDimension(tp, ga, gb, pos, e)
        except Exception as e2:
            _sk_diag("размер %s (%s) не создан: %s: %s" % (kind, name, e2.__class__.__name__, e2), "dim")
    if ex is not None:
        try:
            _PURGE.add(ex.Name)
        except Exception:
            pass
    raise RuntimeError("размер %s не создан ни одним способом" % kind)


def _reject(rec, name, mark, e):
    s = NXOpen.Session.GetSession()
    _undo(s, mark)
    names = _expr_names(rec["wp"])
    for ex in rec["ex"]:
        try:
            if ex.Name in names:
                _PURGE.add(ex.Name)
        except Exception:
            pass
    c = _CNT.get(name)
    c = [c[0] + 1, c[1]] if c else [1, 0]
    _CNT[name] = c
    if c[0] >= 3 and c[1] == 0 and name not in ("fix", "auto", "fixv"):
        _BAD.add(name)
    _sk_diag("шаг «%s» отменён (эскиз %d, деталь %s, %s): %s"
             % (name, rec["n"], _PART[0], rec["how"], e), name)


def _sk_step(rec, name, fn, need=1):
    if name in _BAD:
        return None
    s = NXOpen.Session.GetSession()
    sk = rec["sk"]
    st0, dof0 = _sk_status(sk)
    before = _snap(rec)
    rec["ex"] = []
    mark = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "sketch_con")
    try:
        fn()
        _sk_upd(sk)
        st, dof = _sk_status(sk)
        if _moved(before, _snap(rec)) > 1e-4:
            raise ValueError("геометрия сместилась при добавлении ограничения")
        if st in ("OverConstrained", "InconsistentlyConstrained"):
            raise ValueError("статус эскиза: %s" % st)
        seen = dof >= 0 and dof0 >= 0
        hit = (dof < dof0 if name in ("fix", "fixv", "auto") else dof0 - dof == need) if seen else False
        if hit:
            _CAL[0] = True
        elif seen and rec["cal"]:
            want = ("полное определение" if name == "auto" else
                    "уменьшение" if name == "fix" else "снижение на %d" % need)
            raise ValueError("степеней свободы %d -> %d, ожидалось %s" % (dof0, dof, want))
    except ValueError as e:
        _reject(rec, name, mark, e)
    except Exception as e:
        if type(e).__name__ == "NXException":
            _reject(rec, name, mark, e)
        else:
            _undo(s, mark)
            _BAD.add(name)
            _sk_diag("шаг «%s» не выполнен (эскиз %d, деталь %s, %s): %s: %s"
                     % (name, rec["n"], _PART[0], rec["how"], e.__class__.__name__, e), name)
    else:
        s.DeleteUndoMark(mark, None)
        rec["made"] += 1
        if name in ("fix", "fixv"):
            rec["fix"] = rec.get("fix", 0) + 1
        if name == "auto":
            rec["auto"] = 1
        c = _CNT.get(name)
        _CNT[name] = [c[0], c[1] + 1] if c else [0, 1]
        return True
    return None


def _sk_plan(rec):
    o, X, Y = rec["o"], rec["X"], rec["Y"]
    eps = 1e-6

    def lc(p):
        d = (p[0] - o[0], p[1] - o[1], p[2] - o[2])
        return (_dot(d, X), _dot(d, Y))

    def find(f, i):
        while f[i] != i:
            f[i] = f[f[i]]
            i = f[i]
        return i

    def union(f, a, b):
        ra, rb = find(f, a), find(f, b)
        if ra == rb:
            return False
        f[rb] = ra
        return True

    plan = {"coin": [], "hor": [], "ver": [], "h": [], "v": [], "dia": [], "rad": [],
            "cc": [], "pos": [], "zero": []}
    ext = 0.0
    circles = {}
    for fig in rec["figs"]:
        m = len(fig)
        if m == 0:
            continue
        pts = [lc(sg["p1"]) for sg in fig]
        for (u, v) in pts:
            ext = max(ext, abs(u), abs(v))
        if m == 1 and fig[0]["k"] == "A":
            sg = fig[0]
            cu, cv = lc(sg["ctr"])
            spec = ("C", sg["c"], None, cu, cv)
            plan["dia"].append((sg["c"], spec, 2.0 * sg["r"]))
            key = (round(cu, 6), round(cv, 6))
            if key in circles:
                plan["cc"].append((sg["c"], circles[key]))
            else:
                circles[key] = sg["c"]
                for ax, val in ((0, cu), (1, cv)):
                    plan["zero" if abs(val) < eps else "pos"].append((spec, ax, val))
            continue
        n = m
        if m == 1:
            n = 2
            pts.append(lc(fig[0]["p2"]))
        links = [[list(range(n)), [], []], [list(range(n)), [], []]]
        for i, sg in enumerate(fig):
            j = i + 1
            if m > 1:
                j = j % m
                plan["coin"].append((sg["c"], "E", fig[j]["c"], "S"))
            if sg["k"] == "A":
                cu, cv = lc(sg["ctr"])
                cspec = ("C", sg["c"], None, cu, cv)
                if sg["span"] >= 2.0 * math.pi - 1e-9:
                    plan["dia"].append((sg["c"], cspec, 2.0 * sg["r"]))
                else:
                    plan["rad"].append((sg["c"], cspec, sg["r"]))
                continue
            (u1, v1), (u2, v2) = pts[i], pts[j]
            du, dv = abs(u2 - u1), abs(v2 - v1)
            c = sg["c"]
            s1 = ("V", c, "S", u1, v1)
            s2 = ("V", c, "E", u2, v2)
            links[0][2].append((i, j, s1, s2, du))
            links[1][2].append((i, j, s1, s2, dv))
            if dv < eps and du >= eps:
                links[1][1].append((i, j, c, s1, s2))
            elif du < eps and dv >= eps:
                links[0][1].append((i, j, c, s1, s2))
        for ax, (dsu, cons, dims) in enumerate(links):
            cname, dname = ("ver", "h") if ax == 0 else ("hor", "v")
            for (i, j, c, s1, s2) in cons:
                if union(dsu, i, j):
                    plan[cname].append((c, s1, s2))
            dims.sort(key=lambda e: -e[4])
            for (i, j, s1, s2, val) in dims:
                if union(dsu, i, j):
                    if pts[j][ax] < pts[i][ax]:
                        s1, s2 = s2, s1
                    plan[dname].append((s1, s2, val))
            comps = {}
            for i in range(n):
                comps.setdefault(find(dsu, i), []).append(i)
            for members in comps.values():
                best = max(members, key=lambda i: (abs(pts[i][ax]), -abs(pts[i][1 - ax]), -i))
                u, v = pts[best]
                spec = ("V", fig[best % m]["c"], "S" if best < m else "E", u, v)
                val = u if ax == 0 else v
                plan["zero" if abs(val) < eps else "pos"].append((spec, ax, val))
    rec["off"] = min(20.0, max(6.0, 0.12 * ext))
    return plan


def _sk_hv(rec, kind, a, b, val, cen):
    return _sk_dim(rec, "HorizontalDim" if kind == "h" else "VerticalDim", _dg(rec, a), _dg(rec, b),
                   _dimpt(rec, a, b, kind, cen), val)


def _sk_poc_fn(sk, spec, axis_ob, pt):
    T = NXOpen.Sketch.ConstraintGeometryHelpType
    helps = []
    for ctor in (lambda: NXOpen.Sketch.ConstraintGeometryHelp(T.Point, pt, 0.0),
                 lambda: NXOpen.Sketch.ConstraintGeometryHelp(T.Parameter, pt, 0.0)):
        try:
            helps.append(ctor())
        except Exception:
            pass
    try:
        h = NXOpen.Sketch.ConstraintGeometryHelp()
        h.Type = T.Parameter
        h.Point = pt
        h.Parameter = 0.0
        helps.append(h)
    except Exception:
        pass
    ga = _cg(spec)
    gb = _cg(("X", axis_ob, None, 0.0, 0.0))
    err = None
    for h in helps:
        try:
            return sk.CreatePointOnCurveConstraint(ga, gb, h)
        except Exception as e:
            err = e
    raise RuntimeError("точка на кривой не создана: %s" % (err.__class__.__name__ if err is not None else "?"))


def _sk_foot(rec, spec, ax):
    if ax == 0:
        return NXOpen.Point3d(*_abs_pt(rec, 0.0, spec[4]))
    return NXOpen.Point3d(*_abs_pt(rec, spec[3], 0.0))


def _sk_orig(rec, spec):
    sk = rec["sk"]
    org = _ORIGIN_PT[0]
    for name, pre in (("ptcoin", None), ("ptcoin_add", org)):
        def fn(pre=pre, org=org, spec=spec):
            if pre is not None:
                sk.AddGeometry(pre, NXOpen.Sketch.InferConstraintsOption.InferNoConstraints)
            return sk.CreateCoincidentConstraint(_cg(spec), _cg(("N", org, None, 0.0, 0.0)))
        if _sk_step(rec, name, fn, 2) is not None:
            return True
    return False


def _sk_fix(sk, c):
    try:
        return sk.CreateFixedConstraint(_cg(("N", c, None, 0.0, 0.0)))
    except Exception:
        return sk.CreateFullyFixedConstraints(_cg(("N", c, None, 0.0, 0.0)))


def _sk_pos(rec, spec, ax, val):
    val = abs(val)
    kind = "HorizontalDim" if ax == 0 else "VerticalDim"
    dim = "h" if ax == 0 else "v"
    u, v = spec[3], spec[4]
    free = ("F", None, None, 0.0 if ax == 0 else u, v if ax == 0 else 0.0)
    cen = (0.0, 0.0)
    hi = (u if ax == 0 else v) > 0.0
    vspec, fspec = _dg(rec, spec), _dg(rec, free)
    if hi:
        vspec, fspec = fspec, vspec
    axis_ob = _AXES[0][1 if ax == 0 else 0]
    if axis_ob is not None:
        aspec = _dg(rec, ("X", axis_ob, None, 0.0, 0.0))
        ga, gb = (aspec, _dg(rec, spec)) if hi else (_dg(rec, spec), aspec)
        pos = _dimpt(rec, spec, free, dim, cen)
        if _sk_step(rec, "pos_ax", lambda a=ga, b=gb, p=pos: _sk_dim(rec, kind, a, b, p, val)) is not None:
            return True
        if _sk_step(rec, "pos_perp", lambda a=ga, b=gb, p=pos:
                    _sk_dim(rec, "PerpendicularDim", a, b, p, val)) is not None:
            return True
    if _sk_step(rec, "pos_free", lambda: _sk_dim(rec, kind, vspec, fspec,
                                                 _dimpt(rec, spec, free, dim, cen), val)) is not None:
        return True
    _FREE[0] = False
    return False


def _sk_zdims(rec, items):
    spec = items[0][0]

    def zf(items=items, spec=spec):
        for it in items:
            ax = it[1]
            free = ("F", None, None, 0.0 if ax == 0 else spec[3], spec[4] if ax == 0 else 0.0)
            _sk_dim(rec, "HorizontalDim" if ax == 0 else "VerticalDim", _dg(rec, spec), _dg(rec, free),
                    _dimpt(rec, spec, free, "p", (spec[3] - 1.0, spec[4] - 1.0)), 0.0)
    ok = _sk_step(rec, "zerodim", zf, len(items)) is not None
    if not ok:
        _FREE[0] = False
    return ok


def _sk_zero(rec, items):
    sk = rec["sk"]
    by = {}
    for it in items:
        by.setdefault((id(it[0][1]), it[0][2]), []).append(it)
    for grp in by.values():
        spec = grp[0][0]
        both = len(grp) == 2 and grp[0][1] != grp[1][1]
        if both and _ORIGIN_PT[0] is not None and _sk_orig(rec, spec):
            continue
        if both:
            a1, a2 = _AXES[0][1], _AXES[0][0]
            if a1 is not None and a2 is not None:
                if _sk_step(rec, "poc2", lambda a=a1, b=a2, s=spec:
                            [_sk_poc_fn(sk, s, a, _sk_foot(rec, s, 0)),
                             _sk_poc_fn(sk, s, b, _sk_foot(rec, s, 1))], 2) is not None:
                    continue
        still = []
        for it in grp:
            axis_ob = _AXES[0][1] if it[1] == 0 else _AXES[0][0]
            if axis_ob is None or _sk_step(rec, "poc", lambda a=axis_ob, s=spec, ax=it[1]:
                                           _sk_poc_fn(sk, s, a, _sk_foot(rec, s, ax))) is None:
                still.append(it)
        if not still:
            continue
        if _sk_zdims(rec, still):
            continue
        for it in still:
            _sk_step(rec, "fixv", lambda s=spec: _sk_fix(sk, s[1]))


def _sk_apply(rec, plan):
    sk = rec["sk"]
    for (a, ta, b, tb) in plan["coin"]:
        _sk_step(rec, "coin", lambda a=a, ta=ta, b=b, tb=tb:
                 sk.CreateCoincidentConstraint(_cg(("V", a, ta, 0.0, 0.0)), _cg(("V", b, tb, 0.0, 0.0))), 2)
    for kind, cname, dname in (("hor", "Horizontal", "v"), ("ver", "Vertical", "h")):
        for (c, s1, s2) in plan[kind]:
            if _sk_step(rec, kind, lambda c=c, cname=cname:
                        getattr(sk, "Create%sConstraint" % cname)(_cg(("N", c, None, 0.0, 0.0)))) is None:
                _sk_step(rec, kind + "0", lambda s1=s1, s2=s2, dname=dname:
                         _sk_hv(rec, dname, s1, s2, 0.0, ((s1[3] + s2[3]) / 2.0, (s1[4] + s2[4]) / 2.0)))
    for (c, spec, val) in plan["dia"]:
        _sk_step(rec, "dia", lambda c=c, spec=spec, val=val:
                 _sk_dim(rec, "D", _dg(rec, spec), None, _dimpt(rec, spec, None, "d", (spec[3], spec[4]), val / 2.0), val))
    for (c, spec, val) in plan["rad"]:
        _sk_step(rec, "rad", lambda c=c, spec=spec, val=val:
                 _sk_dim(rec, "R", _dg(rec, spec), None, _dimpt(rec, spec, None, "d", (spec[3], spec[4]), val), val))
    for (c, c0) in plan["cc"]:
        _sk_step(rec, "cc", lambda c=c, c0=c0:
                 sk.CreateCoincidentConstraint(_cg(("C", c, None, 0.0, 0.0)), _cg(("C", c0, None, 0.0, 0.0))), 2)
    for kind in ("h", "v"):
        for (s1, s2, val) in plan[kind]:
            _sk_step(rec, kind + "dim", lambda s1=s1, s2=s2, val=val, kind=kind:
                     _sk_hv(rec, kind, s1, s2, val, ((s1[3] + s2[3]) / 2.0, (s1[4] + s2[4]) / 2.0)))
    left = []
    for (spec, ax, val) in plan["pos"]:
        if not _sk_pos(rec, spec, ax, val):
            left.append(spec)
    _sk_zero(rec, plan["zero"])
    for spec in left:
        _sk_step(rec, "fixv", lambda s=spec: _sk_fix(sk, s[1]))


def _sk_constrain(rec):
    if not rec["figs"]:
        return
    sk = rec["sk"]
    s = NXOpen.Session.GetSession()
    rec["cal"] = _CAL[0]
    mark = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "sketch_all")
    st, dof = (None, -1)
    try:
        _sk_apply(rec, _sk_plan(rec))
        st, dof = _sk_status(sk)
        if rec["made"] == 0 or dof > 0:
            _sk_step(rec, "auto", lambda: sk.RunAutoDimension())
            st, dof = _sk_status(sk)
        if rec["made"] == 0 or (dof != 0 and st != "WellConstrained"):
            for fig in rec["figs"]:
                for sg in fig:
                    if dof == 0 or st == "WellConstrained":
                        break
                    _sk_step(rec, "fix", lambda c=sg["c"]: _sk_fix(sk, c))
                    st, dof = _sk_status(sk)
                if dof == 0 or st == "WellConstrained":
                    break
    except Exception as e:
        _undo(s, mark)
        raise e
    s.DeleteUndoMark(mark, None)
    try:
        sk.Update()
    except Exception:
        pass
    ok = dof == 0 if dof >= 0 else st == "WellConstrained"
    if ok:
        _STATS["ok"] += 1
        rec["st"] = "ok"
    elif st is None:
        _STATS["na"] += 1
        rec["st"] = "na"
        _sk_diag("статус эскиза %d (деталь %s, %s) не прочитан, ограничений создано %d"
                 % (rec["n"], _PART[0], rec["how"], rec["made"]), "na")
    else:
        _STATS["part"] += 1
        rec["st"] = "part"
        _sk_diag("эскиз %d (деталь %s, %s) определён не полностью: %s, степеней свободы %d, ограничений создано %d"
                 % (rec["n"], _PART[0], rec["how"], st, dof, rec["made"]))


def sk_end():
    if _ACTIVE[0] is None:
        _BASE[0] = None
        return
    rec = _SK[0]
    try:
        if rec is not None:
            _sk_constrain(rec)
    except Exception as e:
        _STATS["na"] += 1
        _sk_diag("ограничения эскиза %d (деталь %s) не созданы: %s: %s"
                 % (rec["n"], _PART[0], e.__class__.__name__, e))
    finally:
        _BASE[0] = None
    try:
        _ACTIVE[0].Deactivate(RVF, ULM)
    finally:
        _ACTIVE[0] = None


def report_sketches():
    s = NXOpen.Session.GetSession()
    try:
        lw = s.ListingWindow
        lw.Open()
        lw.WriteLine("Эскизы: полностью определено %d, недоопределено %d, статус нечитаем %d; всего %d."
                     % (_STATS["ok"], _STATS["part"], _STATS["na"], _SK_N[0]))
        lw.WriteLine("С автоматическим нанесением размеров %d; кривых закреплено вместо размеров %d."
                     % (_STATS["auto"], _STATS["fix"]))
        lw.WriteLine("Способ привязки эскизов: %s." % "; ".join(
            "%s — %d" % (ATTACH_NAMES[i], _MODES[i]) for i in range(5) if _MODES[i]))
        lw.WriteLine("Подробности — файл IMRUV_диагностика_эскизов.txt в папке деталей.")
        lw.Close()
    except Exception:
        pass

def _draw_flange(wp, arg):
    pts = [(-FL["L"] / 2, -FL["W"] / 2, 0.0), (FL["L"] / 2, -FL["W"] / 2, 0.0),
           (FL["L"] / 2, FL["W"] / 2, 0.0), (-FL["L"] / 2, FL["W"] / 2, 0.0)]
    sk_begin(wp, pts[0], (0, 0, 1))
    cs = curve_poly(wp, pts)
    cs.append(curve_circle(wp, (0.0, 0.0, 0.0), FL["HOLE_D"] / 2, (0, 0, 1)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            cs.append(curve_circle(wp, (sx * FL["BX"] / 2, sy * FL["BY"] / 2, 0.0),
                                   FL["BD"] / 2, (0, 0, 1)))
    sk_end()
    return cs


def build_flange(wp):
    extrude_sketch(wp, (0, 0, 1), FL["T"], B_CREATE, _draw_flange)


def build_housing(wp):
    L, W, z0, z1, t, bot = HOUS["L"], HOUS["W"], HOUS["Z0"], HOUS["Z1"], HOUS["WALL"], HOUS["BOT"]
    a, b = L / 2, W / 2
    f = poly_extrude(wp, [(-a, -b, z0), (a, -b, z0), (a, b, z0), (-a, b, z0)],
                     (0, 0, 1), z1 - z0, B_CREATE)
    body = body_of(f)
    poly_extrude(wp, [(-(a - t), -(b - t), z0 + bot), (a - t, -(b - t), z0 + bot),
                      (a - t, b - t, z0 + bot), (-(a - t), b - t, z0 + bot)],
                 (0, 0, 1), z1 - z0 - bot, B_SUBTRACT, [body])
    circle_extrude(wp, (0.0, 0.0, z0), CUP["FL_D"] / 2, (0, 0, 1), bot, B_SUBTRACT, [body])   # расточка Ø60 под фланец стакана 04
    poly_extrude(wp, [(-a - 1, -12.0, z0 + 20.0), (-a + 2.5, -12.0, z0 + 20.0),
                      (-a + 2.5, 12.0, z0 + 20.0), (-a - 1, 12.0, z0 + 20.0)],
                 (0, 0, 1), 40.0, B_SUBTRACT, [body])
    for sy in (1, -1):
        c0 = (0.0, sy * (b - t), 95.0)
        d = (0.0, -float(sy), 0.0)
        circle_extrude(wp, c0, SEAT_Y["PAD_R"], d, SEAT_Y["PAD_T"], B_UNITE, [body])
        circle_extrude(wp, c0, BRG608["OD"] / 2, d, SEAT_Y["PAD_T"], B_SUBTRACT, [body])


def build_cover(wp):
    """Крышка корпуса с бобышками упоров крена (±43; ±49) и тангажа (±52; 0).
    Отверстия Ø8,2 под установочные винты М8×1 (глубина до торца винта).
    Окно-ограничитель хода рукоятки: прямоугольник 62,2×57,0 со скруглением R6 (вал упирается
    шейкой Ø11 в кромку при 22°/20°, в том числе одновременно). Бобышки упоров — вниз от крышки
    на 10 мм (резьба М8×1). Крышка на z=152…157 (23.12.2026 — плоскость упора поднята)."""
    L, W = HOUS["L"], HOUS["W"]
    z0, z1 = COVER["Z0"], COVER["Z1"]
    h = z1 - z0
    f = poly_extrude(wp, [(-L / 2, -W / 2, z0), (L / 2, -W / 2, z0), (L / 2, W / 2, z0),
                          (-L / 2, W / 2, z0)], (0, 0, 1), h, B_CREATE)
    body = body_of(f)
    # окно-ограничитель: прямоугольник со скруглением = два прямоугольника + 4 цилиндра в углах
    a, b, rc = COVER["WIN_A"], COVER["WIN_B"], COVER["WIN_R"]
    zc = z0 - 0.5
    hc = h + 1.0
    poly_extrude(wp, [(-(a - rc), -b, zc), (a - rc, -b, zc), (a - rc, b, zc), (-(a - rc), b, zc)],
                 (0, 0, 1), hc, B_SUBTRACT, [body])
    poly_extrude(wp, [(-a, -(b - rc), zc), (a, -(b - rc), zc), (a, b - rc, zc), (-a, b - rc, zc)],
                 (0, 0, 1), hc, B_SUBTRACT, [body])
    for sx in (-1, 1):
        for sy in (-1, 1):
            circle_extrude(wp, (sx * (a - rc), sy * (b - rc), zc), rc, (0, 0, 1), hc, B_SUBTRACT, [body])
    for sx in (-1, 1):
        for sy in (-1, 1):                      # упоры крена
            bx, by = sx * COVER["BOSS_X"], sy * COVER["BOSS_Y"]
            circle_extrude(wp, (bx, by, z0 - COVER["BOSS_H"]), COVER["BOSS_D"] / 2, (0, 0, 1), h + COVER["BOSS_H"],
                           B_UNITE, [body])
            circle_extrude(wp, (bx, by, z1), COVER["TAP_D"] / 2, (0.0, 0.0, -1.0),
                           z1 - COVER["SCREW_Z"], B_SUBTRACT, [body])
    for sx in (-1, 1):                          # упоры тангажа
        circle_extrude(wp, (sx * COVER["TB_X"], 0.0, z0 - COVER["BOSS_H"]), COVER["BOSS_D"] / 2, (0, 0, 1),
                       h + COVER["BOSS_H"], B_UNITE, [body])
        circle_extrude(wp, (sx * COVER["TB_X"], 0.0, z1), COVER["TAP_D"] / 2, (0.0, 0.0, -1.0),
                       z1 - COVER["TB_TIP"], B_SUBTRACT, [body])


def build_cup(wp):
    r, ri = CUP["D_OUT"] / 2, CUP["D_IN"] / 2
    z0 = CUP["Z0"]
    prof = [(0.0, z0), (r, z0), (r, CUP["SEAT"]), (CUP["FL_D"] / 2, CUP["SEAT"]),
            (CUP["FL_D"] / 2, CUP["SEAT"] + CUP["FL_T"]), (r, CUP["SEAT"] + CUP["FL_T"]),
            (r, CUP["TOP"]), (ri, CUP["TOP"]), (ri, z0 + CUP["BOT"]), (0.0, z0 + CUP["BOT"])]
    f = revolve_xz(wp, prof)
    body = body_of(f)
    # 22.12.2026 (было Ø13 и Ø9,5): шток плунжера Ø18 при полном ходе (осадка 22,7) опускается до z=-8,
    # поэтому в днище сквозное отверстие Ø18,6; зенковка Ø26,6 x 2,5 - гнездо фланца втулки 05 (z=12…14)
    circle_extrude(wp, (0.0, 0.0, z0 - 0.5), BUSH["D_IN"] / 2 + 0.3, (0, 0, 1), CUP["BOT"] + 1.0, B_SUBTRACT, [body])
    circle_extrude(wp, (0.0, 0.0, BUSH["Z0"]), BUSH["FL_D"] / 2 + 0.3, (0, 0, 1), BUSH["FL_H"] + 0.5, B_SUBTRACT, [body])


def build_bush(wp):
    r, ri = BUSH["D"] / 2, BUSH["D_IN"] / 2
    prof = [(ri, BUSH["Z0"]), (BUSH["FL_D"] / 2, BUSH["Z0"]),
            (BUSH["FL_D"] / 2, BUSH["Z0"] + BUSH["FL_H"]), (r, BUSH["Z0"] + BUSH["FL_H"]),
            (r, BUSH["Z1"]), (ri, BUSH["Z1"]), (ri, BUSH["Z0"])]
    f = revolve_xz(wp, prof)
    body = body_of(f)
    revolve_xz(wp, [(13.5, 20.0), (15.0, 20.0), (15.0, BUSH["Z1"] + 1.0),
                    (13.5, BUSH["Z1"] + 1.0), (13.5, 20.0)],
               mode=B_SUBTRACT, targets=[body])
    for sy in (-1, 1):
        d = (0.0, -float(sy), 0.0)
        yp = sy * (ri + 2.0)
        poly_extrude(wp, [(-2.0, yp, BUSH["Z0"] - 1), (2.0, yp, BUSH["Z0"] - 1),
                          (2.0, yp, BUSH["Z1"] + 1), (-2.0, yp, BUSH["Z1"] + 1)],
                     d, 2.5, B_SUBTRACT, [body])


def build_key(wp):
    b, r0, r1, z0 = KEY["B"], KEY["R0"], KEY["R1"], KEY["Z0"]
    poly_extrude(wp, [(-b / 2, r0, z0), (b / 2, r0, z0), (b / 2, r1, z0), (-b / 2, r1, z0)],
                 (0.0, 0.0, 1.0), KEY["L"], B_CREATE)


def build_plunger(wp):
    r, ri = PLUN["D"] / 2, PLUN["D_IN"] / 2
    ztop = PLATE["DISK_Z"] + PLATE["DISK_T"]
    prof = [(0.0, PLUN["Z0"]), (r, PLUN["Z0"]), (r, PLUN["Z_FL"]),
            (PLUN["FL_D"] / 2, PLUN["Z_FL"]), (PLUN["FL_D"] / 2, PLUN["Z_FL"] + PLUN["FL_T"]),
            (PLUN["HUB_D"] / 2, PLUN["Z_FL"] + PLUN["FL_T"]),
            (PLUN["HUB_D"] / 2, ztop), (0.0, ztop), (0.0, PLUN["Z0"])]
    f = revolve_xz(wp, prof)
    body = body_of(f)
    circle_extrude(wp, (0.0, 0.0, PLUN["Z0"]), ri, (0, 0, 1), PLUN["Z_FL"] - PLUN["Z0"],
                   B_SUBTRACT, [body])
    for sy in (-1, 1):
        d = (0.0, -float(sy), 0.0)
        yp = sy * (PLUN["D"] / 2 + 0.5)
        poly_extrude(wp, [(-PLUN["GR_B"] / 2, yp, PLUN["GR_Z0"]),
                          (PLUN["GR_B"] / 2, yp, PLUN["GR_Z0"]),
                          (PLUN["GR_B"] / 2, yp, PLUN["GR_Z1"]),
                          (-PLUN["GR_B"] / 2, yp, PLUN["GR_Z1"])],
                     d, PLUN["GR_H"] + 0.5, B_SUBTRACT, [body])
    circle_extrude(wp, (0.0, 0.0, PLATE["DISK_Z"]), PLATE["DISK_D"] / 2, (0, 0, 1),
                   PLATE["DISK_T"], B_UNITE, [body])
    h = PAD["H"]
    r_rad = (PAD["LEN"] / 2) ** 2 / (2.0 * h) + h / 2.0
    r_tan = (PAD["WID"] / 2) ** 2 / (2.0 * h) + h / 2.0
    half_l, half_w, n = PAD["LEN"] / 2, PAD["WID"] / 2, 24
    s = NXOpen.Session.GetSession()
    for k in range(4):
        a = math.radians(PAD["ANG"] + 90.0 * k)
        ca, sa = math.cos(a), math.sin(a)
        cx, cy = PAD["R"] * ca, PAD["R"] * sa
        nx, ny = -sa, ca
        mark = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "pad")
        try:
            f1 = segment_extrude(wp, (cx - ca * half_l + nx * half_w, cy - sa * half_l + ny * half_w, PAD["Z"]),
                                (cx + ca * half_l + nx * half_w, cy + sa * half_l + ny * half_w, PAD["Z"]),
                                (cx + nx * half_w, cy + ny * half_w, PAD["Z"] + h - r_rad), r_rad,
                                (-nx, -ny, 0.0), (0.0, 0.0, 1.0),
                                PAD["WID"], B_CREATE)
            f2 = segment_extrude(wp, (cx - ca * half_l - nx * half_w, cy - sa * half_l - ny * half_w, PAD["Z"]),
                                (cx - ca * half_l + nx * half_w, cy - sa * half_l + ny * half_w, PAD["Z"]),
                                (cx - ca * half_l, cy - sa * half_l, PAD["Z"] + h - r_tan), r_tan,
                                (ca, sa, 0.0), (0.0, 0.0, 1.0), PAD["LEN"], B_CREATE)
        except Exception:
            s.UndoToMark(mark, None)
            s.DeleteUndoMark(mark, None)
            pts_r = [(cx + ca * (-half_l) + nx * half_w, cy + sa * (-half_l) + ny * half_w, PAD["Z"])]
            for i in range(n + 1):
                t = -half_l + PAD["LEN"] * i / n
                zt = h - (r_rad - math.sqrt(max(r_rad ** 2 - t ** 2, 0.0)))
                pts_r.append((cx + ca * t + nx * half_w, cy + sa * t + ny * half_w, PAD["Z"] + zt))
            pts_r.append((cx + ca * half_l + nx * half_w, cy + sa * half_l + ny * half_w, PAD["Z"]))
            f1 = poly_extrude(wp, pts_r, (-nx, -ny, 0.0), PAD["WID"], B_CREATE)
            pts_t = [(cx - ca * half_l + nx * (-half_w), cy - sa * half_l + ny * (-half_w), PAD["Z"])]
            for i in range(n + 1):
                t = -half_w + PAD["WID"] * i / n
                zt = h - (r_tan - math.sqrt(max(r_tan ** 2 - t ** 2, 0.0)))
                pts_t.append((cx - ca * half_l + nx * t, cy - sa * half_l + ny * t, PAD["Z"] + zt))
            pts_t.append((cx - ca * half_l + nx * half_w, cy - sa * half_l + ny * half_w, PAD["Z"]))
            f2 = poly_extrude(wp, pts_t, (ca, sa, 0.0), PAD["LEN"], B_CREATE)
        else:
            s.DeleteUndoMark(mark, None)
        it = intersect_bodies(wp, body_of(f1), body_of(f2))
        unite_bodies(wp, body, body_of(it))


def build_plate540(wp):
    prof = [(PLATE["BORE"] / 2, PLATE["Z0"]), (PLATE["D"] / 2, PLATE["Z0"]),
            (PLATE["D"] / 2, PLATE["Z1"]), (PLATE["BORE"] / 2, PLATE["Z1"]),
            (PLATE["BORE"] / 2, PLATE["Z0"])]
    f = revolve_xz(wp, prof)
    plate = body_of(f)
    z0, z1 = FRIN["Z"]
    # рёбра внутренней рамки на плите убраны 22.12.2026 (решение автора: «вытягивания не имеют
    # смысла»); корпус опоры 520 крепится к плите винтами М3×10 (поз. 55) — отверстия Ø2,5 на 7 мм
    for i in range(FST["v55"]["n"]):
        a = math.radians(FST["v55"]["a0"] + 360.0 * i / FST["v55"]["n"])
        circle_extrude(wp, (FST["v55"]["r"] * math.cos(a), FST["v55"]["r"] * math.sin(a), PLATE["Z1"] - 7.0),
                       1.25, (0.0, 0.0, 1.0), 7.0, B_SUBTRACT, [plate])
    for sx in (1, -1):
        circle_extrude(wp, (sx * FRIN["POCK_X"], 0.0, 95.0), FRIN["POCK_R"], (float(sx), 0.0, 0.0),
                       FRIN["POCK_X1"] - FRIN["POCK_X"], B_SUBTRACT, [plate])
    for sx in (1, -1):
        d = (float(sx), 0.0, 0.0)
        c0 = (sx * FRIN["X_T"][0], 0.0, 95.0)
        circle_extrude(wp, c0, FRIN["TRUN_D"] / 2, d, FRIN["X_T"][1] - FRIN["X_T"][0], B_UNITE, [plate])


def build_ring(wp):
    prof = [(RING["D_IN"] / 2, RING["Z"]), (RING["D"] / 2, RING["Z"]),
            (RING["D"] / 2, RING["Z"] + RING["T"]), (RING["D_IN"] / 2, RING["Z"] + RING["T"]),
            (RING["D_IN"] / 2, RING["Z"])]
    revolve_xz(wp, prof)


def build_upper_cup(wp):
    prof = [(UCUP["D_IN"] / 2, UCUP["Z0"]), (UCUP["D_OUT"] / 2, UCUP["Z0"]),
            (UCUP["D_OUT"] / 2, UCUP["Z1"]), (UCUP["D_IN"] / 2, UCUP["Z1"]),
            (UCUP["D_IN"] / 2, UCUP["Z0"])]
    revolve_xz(wp, prof)


def build_frame(wp):
    A = FRAME["A"]
    z0, z1 = FRAME["Z0"], FRAME["Z1"]
    f = poly_extrude(wp, [(-A, -A, z0), (A, -A, z0), (A, A, z0), (-A, A, z0)],
                     (0, 0, 1), z1 - z0, B_CREATE)
    body = body_of(f)
    wx, wy = FRAME["WIN_X"] / 2, FRAME["WIN_Y"] / 2
    poly_extrude(wp, [(-wx, -wy, z0), (wx, -wy, z0), (wx, wy, z0), (-wx, wy, z0)],
                 (0, 0, 1), z1 - z0, B_SUBTRACT, [body])
    for sy in (1, -1):
        c0 = (0.0, sy * FRIN["Y_T"][0], 95.0)
        d = (0.0, float(sy), 0.0)
        circle_extrude(wp, c0, FRIN["TRUN_D"] / 2, d, FRIN["Y_T"][1] - FRIN["Y_T"][0], B_UNITE, [body])
    for sx in (1, -1):
        c0 = (sx * wx, 0.0, 95.0)
        d = (-float(sx), 0.0, 0.0)
        circle_extrude(wp, c0, SEAT_X["PAD_R"], d, SEAT_X["PAD_T"], B_UNITE, [body])
        circle_extrude(wp, (sx * (wx + 1.0), 0.0, 95.0), BRG608["OD"] / 2, d, SEAT_X["PAD_T"] + 1.0,
                       B_SUBTRACT, [body])


def build_shaft(wp):
    prof = [(SHAFT["BORE"] / 2, SHAFT["Z0"]), (SHAFT["D"] / 2, SHAFT["Z0"]),
            (SHAFT["D"] / 2, SHAFT["Z1"]), (SHAFT["D2"] / 2, SHAFT["Z1"]),
            (SHAFT["D2"] / 2, SHAFT["Z2"]), (SHAFT["D"] / 2, SHAFT["Z2"]),
            (SHAFT["D"] / 2, SHAFT["Z3"]), (SHAFT["BORE"] / 2, SHAFT["Z3"]),
            (SHAFT["BORE"] / 2, SHAFT["Z0"])]
    f = revolve_xz(wp, prof)
    body = body_of(f)
    z0, z1 = YAW["LUG_Z"]
    extrude_sketch(wp, (0.0, 0.0, 1.0), z1 - z0, B_UNITE, _draw_lugs, z0, [body])


def _draw_lugs(wp, z0):
    fy = YAW["LUG_Y"]
    ax0, ax1 = YAW["LUG_X"]
    (cx, cy), (dx, dy) = YAW["LUG_ROOT"]
    sk_begin(wp, (0.0, 0.0, z0), (0.0, 0.0, 1.0))
    cs = []
    for sx in (-1, 1):
        cs += curve_poly(wp, [(sx * ax0, fy, z0), (sx * ax1, fy, z0),
                              (sx * cx, cy, z0), (sx * dx, dy, z0)])
    sk_end()
    return cs


def build_dog(wp):
    prof = [(YAW["NECK_D"] / 2, YAW["DOG_FL_Z"][0]), (YAW["DOG_D"] / 2, YAW["DOG_FL_Z"][0]),
            (YAW["DOG_D"] / 2, YAW["DOG_FL_Z"][1]), (YAW["NECK_D"] / 2, YAW["DOG_FL_Z"][1]),
            (YAW["NECK_D"] / 2, YAW["DOG_FL_Z"][0])]
    revolve_xz(wp, prof)


def build_stoyka(wp):
    prof = [(YAW["NECK_D"] / 2, YAW["FOOT_Z"][0]), (YAW["FOOT_D"] / 2, YAW["FOOT_Z"][0]),
            (YAW["FOOT_D"] / 2, YAW["FOOT_Z"][1]), (YAW["NECK_D"] / 2, YAW["FOOT_Z"][1]),
            (YAW["NECK_D"] / 2, YAW["FOOT_Z"][0])]
    revolve_xz(wp, prof)


def build_pin_bracket(wp):
    kx0, kx1 = YAW["KRT_X"]
    ky0, ky1 = YAW["KRT_Y"]
    kz0, kz1 = YAW["KRT_Z"]
    fy0, fy1 = YAW["KRT_FOOT_Y"]
    fz0, fz1 = YAW["KRT_FOOT_Z"]
    f = poly_extrude(wp, [(kx0, fy0, fz0), (kx1, fy0, fz0), (kx1, fy1, fz0), (kx0, fy1, fz0)],
                     (0.0, 0.0, 1.0), fz1 - fz0, B_CREATE)
    body = body_of(f)
    px0, px1 = YAW["KRT_POST_X"]
    py0, py1 = YAW["KRT_POST_Y"]
    pz0, pz1 = YAW["KRT_POST_Z"]
    cx = 2.0 * YAW["SPR_CX"]
    for ax0, ax1 in ((px0, px1), (cx - px1, cx - px0)):
        poly_extrude(wp, [(ax0, py0, pz0), (ax1, py0, pz0), (ax1, py1, pz0), (ax0, py1, pz0)],
                     (0.0, 0.0, 1.0), pz1 - pz0, B_UNITE, [body])
    (cy0, cz0), (cy1, cz1) = YAW["KRT_CH"]
    sec = [(ky0, kz0), (cy0, kz0), (cy0, cz0), (cy1, cz1), (ky1, kz1), (ky0, kz1)]
    poly_extrude(wp, [(kx0, y, z) for (y, z) in sec], (1.0, 0.0, 0.0), kx1 - kx0, B_UNITE, [body])
    c0 = (YAW["SPR_CX"], ky0 - 0.5, YAW["SPR_Z"])
    circle_extrude(wp, c0, YAW["HOLE_D"] / 2, (0.0, 1.0, 0.0), (ky1 - ky0) + 1.0, B_SUBTRACT, [body])


def build_pin(wp):
    fy = YAW["LUG_Y"]
    d = (0.0, 1.0, 0.0)
    c0 = (YAW["SPR_CX"], fy, YAW["SPR_Z"])
    fp = circle_extrude(wp, c0, YAW["PIN_D"] / 2, d, YAW["PIN_Y1"] - fy, B_CREATE)
    circle_extrude(wp, c0, YAW["HEAD_D"] / 2, d, YAW["HEAD_T"], B_UNITE, [body_of(fp)])


def build_yaw_spring(wp):
    return spring(wp, YAW["SPR_CX"], YAW["LUG_Y"] + YAW["HEAD_T"] + YAW["SPR_DW"] / 2.0,
                  YAW["SPR_Z"], (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0),
                  YAW["SPR_MEAN_R"], YAW["SPR_DW"], YAW["SPR_N"],
                  (PIN_BASE - YAW["SPR_DW"]) / YAW["SPR_N"])


def build_grip(wp):
    prof = [(GRIP["SOCKET"] / 2, GRIP["STEM_Z0"]), (GRIP["STEM_D"] / 2, GRIP["STEM_Z0"]),
            (GRIP["STEM_D"] / 2, GRIP["STEM_Z1"]), (GRIP["D"] / 2, GRIP["Z0"]),
            (GRIP["D"] / 2, GRIP["Z1"]), (GRIP["TOP_D"] / 2, GRIP["TOP_Z1"]),
            (0.0, GRIP["TOP_Z1"]), (0.0, GRIP["STEM_Z0"])]
    f = revolve_xz(wp, prof)
    body = body_of(f)
    circle_extrude(wp, (0.0, 0.0, GRIP["STEM_Z0"]), GRIP["SOCKET"] / 2, (0, 0, 1),
                   GRIP["SOCK_Z1"] - GRIP["SOCK_Z0"], B_SUBTRACT, [body])
    for zz in FST["p43"]["z"]:
        circle_extrude(wp, (-19.0, 0.0, zz), FST["p43"]["w"] / 2, (1.0, 0.0, 0.0), 38.0,
                       B_SUBTRACT, [body])


    # Карман под две встречные пружины и опорная поверхность оси.
    circle_extrude(wp, (0., -12., GSPR["Z"]), 9.6, (0.,1.,0.), 32., B_SUBTRACT,[body])


def build_skoba(wp):
    poly_extrude(wp, [(BRK["PL_W"] / 2, BRK["OFF"], BRK["PL_Z0"]),
                      (-BRK["PL_W"] / 2, BRK["OFF"], BRK["PL_Z0"]),
                      (-BRK["PL_W"] / 2, BRK["OFF"], GSPR["Z"] + 5.0),
                      (BRK["PL_W"] / 2, BRK["OFF"], GSPR["Z"] + 5.0)],
                 (0, 1, 0), BRK["PL_T"], B_CREATE)


def build_pad(wp):
    off = BRK["OFF"] + BRK["PL_T"]
    zc = BRK["PL_Z1"] - 6.0
    poly_extrude(wp, [(BRK["PAD_W"] / 2, off, zc - BRK["PAD_L"] / 2),
                      (-BRK["PAD_W"] / 2, off, zc - BRK["PAD_L"] / 2),
                      (-BRK["PAD_W"] / 2, off, zc + BRK["PAD_L"] / 2),
                      (BRK["PAD_W"] / 2, off, zc + BRK["PAD_L"] / 2)],
                 (0, 1, 0), BRK["PAD_H"], B_CREATE)


def build_grip_spring(wp, left=False):
    spec = GSPR
    y0 = 0.5 if left else spec["Y0"]
    # Лапки по 2,8 мм вдоль касательных. Поправка податливости прямых концов.
    leg=2.8
    n=spec["N"]-2*leg/(3*math.pi*spec["D"])
    r=spec["D"]/2.
    w=spec["W"]
    hand=-1 if left else 1
    spring_tube(wp, 0., y0+w/2., spec["Z"], (1.,0.,0.), (0.,0.,-1.), (0.,1.,0.),
           r,w,n,(spec["L"]-w)/n,left,leg)


def build_grip_axis(wp):
    circle_extrude(wp,(0.,-12.,GSPR["Z"]),4.,(0.,1.,0.),12.+BRK["OFF"],B_CREATE)


def build_bearing608(wp):
    c = (FRIN["BRG_X"], 0.0, 95.0)
    ax = (1.0, 0.0, 0.0)
    mid = (BRG608["OD"] / 2 + BRG608["ID"] / 2) / 2.0
    a0 = -BRG608["W"] / 2

    def prof(r0, r1):
        return [(a0, r0), (a0, r1), (a0 + BRG608["W"], r1), (a0 + BRG608["W"], r0), (a0, r0)]

    revolve_gen(wp, prof(mid + 1.0, BRG608["OD"] / 2), c, (0.0, 1.0, 0.0), c, ax)
    revolve_gen(wp, prof(BRG608["ID"] / 2, mid - 1.0), c, (0.0, 1.0, 0.0), c, ax)


def build_korpus_opory(wp):
    """Поз. 14 Корпус опоры 520: Ø44/Ø37×28 (z=81..109) + фланец Ø84×3 (z=97..100)
    с выборками Ø22,6 под подшипники 608 и отверстиями под винты крепления к плите 540.
    Пазы под рёбра внутренней рамки убраны 22.12.2026 (решение автора).
    Возвращён 16.12.2026: гнездо наружных колец 61904 (узел рыскания)."""
    prof = [(H520["BORE"] / 2, H520["Z0"]), (H520["D"] / 2, H520["Z0"]),
            (H520["D"] / 2, H520["FL_Z0"]), (H520["FL_D"] / 2, H520["FL_Z0"]),
            (H520["FL_D"] / 2, H520["FL_Z1"]), (H520["D"] / 2, H520["FL_Z1"]),
            (H520["D"] / 2, H520["Z1"]), (H520["BORE"] / 2, H520["Z1"]),
            (H520["BORE"] / 2, H520["Z0"])]
    f = revolve_xz(wp, prof)
    body = body_of(f)
    for sx in (1, -1):
        circle_extrude(wp, (sx * FRIN["POCK_FL_X"], 0.0, 95.0), FRIN["POCK_R"],
                       (float(sx), 0.0, 0.0), FRIN["POCK_X1"] - FRIN["POCK_FL_X"],
                       B_SUBTRACT, [body])
    # крепление корпуса опоры к плите 540: 4 отверстия Ø3,4 во фланце (винты М3×10, поз. 55)
    for i in range(FST["v55"]["n"]):
        a = math.radians(FST["v55"]["a0"] + 360.0 * i / FST["v55"]["n"])
        circle_extrude(wp, (FST["v55"]["r"] * math.cos(a), FST["v55"]["r"] * math.sin(a), H520["FL_Z0"] - 0.5),
                       FST["v55"]["d"] / 2 + 0.2, (0.0, 0.0, 1.0), H520["FL_Z1"] - H520["FL_Z0"] + 1.0,
                       B_SUBTRACT, [body])


def build_screw32(wp):
    """Поз. 32 Винт М8×1×20 упорный (тангаж): цилиндр Ø8, ввёрнут в бобышку крышки на (±52; 0),
    торец на z=123,2 — упор в верхнюю перекладину рамы 610 при ±22°."""
    s = FST["s32"]
    circle_extrude(wp, (s["x"], s["y"], s["tip"]), s["d"] / 2, (0.0, 0.0, 1.0), s["ln"], B_CREATE)


def build_bearing61904(wp):
    z0 = SHAFT["Z0"]
    mid = (BRG61904["OD"] / 2 + BRG61904["ID"] / 2) / 2.0
    w = BRG61904["W"]
    revolve_xz(wp, [(mid + 1.0, z0), (BRG61904["OD"] / 2, z0), (BRG61904["OD"] / 2, z0 + w),
                    (mid + 1.0, z0 + w), (mid + 1.0, z0)])
    revolve_xz(wp, [(BRG61904["ID"] / 2, z0), (mid - 1.0, z0), (mid - 1.0, z0 + w),
                    (BRG61904["ID"] / 2, z0 + w), (BRG61904["ID"] / 2, z0)])


def build_screw33(wp):
    """Поз. 33 Винт М8×1×25 упорный (крен): ввёрнут в бобышку крышки на (±43; ±49),
    торец на z=121,4 — упор в верхнюю полосу рамы 610 при ±20°."""
    s = FST["s33"]
    circle_extrude(wp, (s["x"], s["y"], s["tip"]), s["d"] / 2, (0.0, 0.0, 1.0), s["ln"], B_CREATE)


def _vz(wp, c, d, ln):
    circle_extrude(wp, c, d / 2, (0, 0, 1), ln, B_CREATE)


def build_v55(wp):
    """Поз. 55 Винт М3×10 (ГОСТ 11738-84): крепление фланца корпуса опоры 520 (z=97…100)
    к плите 540 — 4 шт. на R36 (45/135/225/315°). Стержень Ø3×10 (7 мм в плите),
    головка Ø5,5×3 на фланце (z=100…103)."""
    s = FST["v55"]
    x, y = s["r"] * math.cos(math.radians(s["a0"])), s["r"] * math.sin(math.radians(s["a0"]))
    zt = H520["FL_Z1"]
    f = circle_extrude(wp, (x, y, zt - s["ln"]), s["d"] / 2, (0.0, 0.0, 1.0), s["ln"], B_CREATE)
    circle_extrude(wp, (x, y, zt), s["hd"] / 2, (0.0, 0.0, 1.0), s["hh"], B_UNITE, [body_of(f)])


def build_b41(wp):
    s = FST["b41"]
    base = (s["x"],s["y"],-MOUNT_T)
    shank = circle_extrude(wp,base,s["d"]/2,(0,0,1),s["ln"]+MOUNT_T,B_CREATE)
    circle_extrude(wp,(s["x"],s["y"],-MOUNT_T-6.),5.,(0,0,1),6.,B_UNITE,[body_of(shank)])


def build_p43(wp):
    s = FST["p43"]
    z = s["z"][0]
    poly_extrude(wp, [(-s["xl"], -s["w"] / 2, z - s["w"] / 2), (s["xl"], -s["w"] / 2, z - s["w"] / 2),
                      (s["xl"], -s["w"] / 2, z + s["w"] / 2), (-s["xl"], -s["w"] / 2, z + s["w"] / 2)],
                 (0.0, 1.0, 0.0), s["w"], B_CREATE)


def build_p44(wp):
    s = FST["p44"]
    z0, z1 = s["z"]
    poly_extrude(wp, [(-s["xl"], -s["w"] / 2, z0), (s["xl"], -s["w"] / 2, z0),
                      (s["xl"], -s["w"] / 2, z1), (-s["xl"], -s["w"] / 2, z1)],
                 (0.0, 1.0, 0.0), s["w"], B_CREATE)


def _rz(deg):
    a = math.radians(deg)
    return ((math.cos(a), -math.sin(a), 0.0), (math.sin(a), math.cos(a), 0.0), (0.0, 0.0, 1.0))


I = _rz(0.0)
RZ90 = _rz(90.0)
RZ180 = _rz(180.0)
RZ270 = _rz(270.0)


def _circle_pts(r, z, n, a0=0.0):
    return [(r * math.cos(math.radians(a0 + 360.0 * i / n)), r * math.sin(math.radians(a0 + 360.0 * i / n)), z)
            for i in range(n)]


def _ellipse_pts(ax, ay, z, n):
    return [(ax * math.cos(2.0 * math.pi * i / n), ay * math.sin(2.0 * math.pi * i / n), z) for i in range(n)]


def _num(name, i, n):
    return name if n == 1 else "%s (%02d)" % (name, i + 1)


class Det(object):
    def __init__(self, pos, key, name, designation, material, rho, origin, builder, places, uid=None):
        self.pos = pos
        self.uid = uid or pos
        self.key = key
        self.name = name
        self.designation = designation
        self.material = material
        self.rho = rho
        self.origin = origin
        self.builder = builder
        self.places = places
        self.fname = "IMRUV_p%s_%s.prt" % (pos, key)
        self.nxpart = None


def _pl(name, targets, R=I):
    n = len(targets)
    return [(R, t, _num(name, i, n)) for i, t in enumerate(targets)]


_M_AK6 = "АК6 Т1 ГОСТ 4784-97"
_M_AMG6 = "АМг6М-2,0 ГОСТ 21631-2019"
_M_30 = "30ХГСА ГОСТ 4543-71"
_M_SPR = "60С2А-3-ХН ГОСТ 14963-78"
_M_ST45 = "Сталь 45 ГОСТ 1050-2013"
_M_BR = "БрАЖ9-4 ГОСТ 18175-78"
_M_SHH = "ШХ15 ГОСТ 5950-2000"
_R_AL, _R_STEEL, _R_BR, _R_SPR, _R_TPE = 2750.0, 7800.0, 7700.0, 7850.0, 1200.0

_YSPR = YAW["LUG_Y"] + YAW["HEAD_T"]

DETS = [
    Det("01", "Korpus", "Корпус 330", _D + ".001", _M_AMG6, 2640.0,
        (0.0, 0.0, HOUS["Z0"]), build_housing, _pl("Корпус 330", [(0.0, 0.0, HOUS["Z0"])])),
    Det("02", "Flanets", "Фланец", _D + ".002", _M_AK6, _R_AL,
        (0.0, 0.0, 0.0), build_flange, _pl("Фланец", [(0.0, 0.0, 0.0)])),
    Det("03", "Kryshka", "Крышка корпуса с бобышками упоров крена и тангажа", _D + ".003", _M_AK6, _R_AL,
        (0.0, 0.0, COVER["Z0"]), build_cover, _pl("Крышка корпуса", [(0.0, 0.0, COVER["Z0"])])),
    Det("04", "Stakan", "Стакан пружин опорный", _D + ".004", _M_AK6, _R_AL,
        (0.0, 0.0, CUP["Z0"]), build_cup, _pl("Стакан пружин опорный", [(0.0, 0.0, CUP["Z0"])])),
    Det("05", "Vtulka", "Втулка направляющая плунжера", _D + ".005", _M_BR, _R_BR,
        (0.0, 0.0, BUSH["Z0"]), build_bush, _pl("Втулка направляющая", [(0.0, 0.0, BUSH["Z0"])])),
    Det("06", "Shponka", "Шпонка 4×4×16 ГОСТ 24071-97", _D + ".006", _M_ST45, 7820.0,
        (0.0, (KEY["R0"] + KEY["R1"]) / 2.0, KEY["Z0"]), build_key,
        _pl("Шпонка", [(0.0, (KEY["R0"] + KEY["R1"]) / 2.0, KEY["Z0"]),
                       (0.0, -(KEY["R0"] + KEY["R1"]) / 2.0, KEY["Z0"])])),
    Det("07", "Plunzher", "Плунжер 562 с пластиной 570 и площадками 1200", _D + ".007", _M_30, _R_STEEL,
        (0.0, 0.0, PLUN["Z0"]), build_plunger,
        _pl("Плунжер с пластиной и площадками", [(0.0, 0.0, PLUN["Z0"])])),
    Det("08", "Plita_540", "Плита приведения в действие 540", _D + ".008", _M_AK6, _R_AL,
        (0.0, 0.0, PLATE["Z0"]), build_plate540, _pl("Плита 540", [(0.0, 0.0, PLATE["Z0"])])),
    Det("09", "Koltso", "Кольцо беговое плиты 540", _D + ".009", _M_SHH, 7810.0,
        (0.0, 0.0, RING["Z"]), build_ring, _pl("Кольцо беговое", [(0.0, 0.0, RING["Z"])])),
    Det("10", "Pruzhina_paketa_osnovnaya", "Пружина пакета основная", _D + ".010", _M_SPR, _R_SPR,
        (0.0, 0.0, SPR_OUT["Z"]), lambda wp: pack_spring(wp, SPR_OUT),
        _pl("Пружина пакета основная", [(0.0, 0.0, SPR_OUT["Z"])])),
    Det("11", "Pruzhina_paketa_rezervnaya", "Пружина пакета резервная", _D + ".011", _M_SPR, _R_SPR,
        (0.0, 0.0, SPR_IN["Z"]), lambda wp: pack_spring(wp, SPR_IN),
        _pl("Пружина пакета резервная", [(0.0, 0.0, SPR_IN["Z"])])),
    Det("12", "Rama_kardana", "Рама кардана 610", _D + ".012", _M_AK6, _R_AL,
        (0.0, 0.0, FRAME["Z0"]), build_frame, _pl("Рама кардана 610", [(0.0, 0.0, FRAME["Z0"])])),
    Det("14", "Korpus_opory", "Корпус опоры 520 (гнездо 61904, рыскание)", _D + ".014", _M_30, _R_STEEL,
        (0.0, 0.0, H520["Z0"]), build_korpus_opory, _pl("Корпус опоры 520", [(0.0, 0.0, H520["Z0"])])),
    Det("15", "Val_320", "Вал 320 с упорами рыскания", _D + ".015", _M_30, _R_STEEL,
        (0.0, 0.0, SHAFT["Z0"]), build_shaft, _pl("Вал 320", [(0.0, 0.0, SHAFT["Z0"])])),
    Det("16", "Povodok", "Поводок рыскания", _D + ".016", _M_30, _R_STEEL,
        (0.0, 0.0, YAW["DOG_FL_Z"][0]), build_dog,
        _pl("Поводок", [(0.0, 0.0, YAW["DOG_FL_Z"][0])])),
    Det("17", "Stoyka", "Стойка пружин рыскания", _D + ".017", _M_AK6, _R_AL,
        (0.0, 0.0, YAW["FOOT_Z"][0]), build_stoyka,
        _pl("Стойка пружин", [(0.0, 0.0, YAW["FOOT_Z"][0])])),
    Det("18", "Pruzhina_ryskaniya", "Пружина рыскания (сжатия) 14×1,6, n=5, L0=17", _D + ".018", _M_SPR, _R_SPR,
        (YAW["SPR_CX"], _YSPR, YAW["SPR_Z"]), build_yaw_spring,
        [(I, (YAW["SPR_CX"], _YSPR, YAW["SPR_Z"]), "Пружина рыскания против часовой (X плюс)"),
         (I, (-YAW["SPR_CX"], _YSPR, YAW["SPR_Z"]), "Пружина рыскания по часовой (X минус)")]),
    Det("24", "Rukoyatka", "Рукоятка 310 со стволом", _D + ".024", _M_AK6, _R_AL,
        (0.0, 0.0, GRIP["STEM_Z0"]), build_grip, _pl("Рукоятка", [(0.0, 0.0, GRIP["STEM_Z0"])])),
    Det("25", "Skoba", "Скоба общего шага (рычаг)", _D + ".025", _M_30, _R_STEEL,
        (0.0, BRK["OFF"], BRK["PL_Z0"]), build_skoba,
        _pl("Скоба общего шага", [(0.0, BRK["OFF"], BRK["PL_Z0"])])),
    Det("28", "Pruzhina_skoby", "Пружина скобы", _D + ".028", _M_SPR, _R_SPR,
        (GSPR["X"], GSPR["Y0"], GSPR["Z"]), build_grip_spring,
        _pl("Пружина скобы", [(GSPR["X"], GSPR["Y0"], GSPR["Z"])])),
    Det("28L", "Pruzhina_skoby_L", "Пружина скобы левая", _D+".028-01", _M_SPR, _R_SPR,
        (0.,0.5,GSPR["Z"]),lambda wp: build_grip_spring(wp,True),
        _pl("Пружина скобы левая",[(0.,0.5,GSPR["Z"])])),
    Det("26","Os_skoby","Ось скобы",_D+".026",_M_30,_R_STEEL,
        (0.,-12.,GSPR["Z"]),build_grip_axis,_pl("Ось скобы",[(0.,-12.,GSPR["Z"])])),
    Det("29", "Podushechka", "Подушечка скобы", _D + ".029", "ТПЭ, 50 ед. Шор А", _R_TPE,
        (0.0, BRK["OFF"] + BRK["PL_T"], BRK["PL_Z1"] - BRK["PAD_L"] / 2 - 6.0), build_pad,
        _pl("Подушечка скобы",
            [(0.0, BRK["OFF"] + BRK["PL_T"], BRK["PL_Z1"] - BRK["PAD_L"] / 2 - 6.0)])),
    Det("30", "Podshipnik_608", "Подшипник 608 ГОСТ 8338-75", "", "", 7810.0,
        (FRIN["BRG_X"], 0.0, 95.0), build_bearing608,
        [(I, (FRIN["BRG_X"], 0.0, 95.0), "Подшипник 608 крен (X плюс)"),
         (RZ180, (-FRIN["BRG_X"], 0.0, 95.0), "Подшипник 608 крен (X минус)"),
         (RZ90, (0.0, FRIN["BRG_Y"], 95.0), "Подшипник 608 тангаж (Y плюс)"),
         (RZ270, (0.0, -FRIN["BRG_Y"], 95.0), "Подшипник 608 тангаж (Y минус)")]),
    Det("31", "Podshipnik_61904", "Подшипник 61904 ГОСТ 8338-75", "", "", 7810.0,
        (0.0, 0.0, SHAFT["Z0"]), build_bearing61904,
        [(I, (0.0, 0.0, SHAFT["Z0"]), "Подшипник 61904 нижний"),
         (I, (0.0, 0.0, 99.5), "Подшипник 61904 верхний")]),
    Det("32", "Vint_M8x1x35_upornyy", "Винт М8×1×35.45Н.ГОСТ 11074-93 (упорный, тангаж)", "", "", _R_SPR,
        (FST["s32"]["x"], FST["s32"]["y"], FST["s32"]["tip"]), build_screw32,
        _pl("Винт упорный М8х1х20 тангаж",
            [(sx * FST["s32"]["x"], 0.0, FST["s32"]["tip"]) for sx in (1, -1)])),
    Det("33", "Vint_M8x1x35_upornyy", "Винт М8×1×35.45Н.ГОСТ 11074-93 (упорный, крен)", "", "", _R_SPR,
        (FST["s33"]["x"], FST["s33"]["y"], FST["s33"]["tip"]), build_screw33,
        _pl("Винт упорный М8х1х25 крен",
            [(sx * FST["s33"]["x"], sy * FST["s33"]["y"], FST["s33"]["tip"])
             for sx in (1, -1) for sy in (1, -1)])),
    Det("41", "Bolt_M6x16", "Болт М6×16.ГОСТ 7805-70", "", "", _R_SPR,
        (FST["b41"]["x"], FST["b41"]["y"], 0.0), build_b41,
        _pl("Болт М6х16", [(sx * FST["b41"]["x"], sy * FST["b41"]["y"], 0.0)
                           for sx in (1, -1) for sy in (1, -1)])),
    Det("43", "Shtift_4x36", "Штифт 4m6×36.ГОСТ 3128-70", "", "", _R_SPR,
        (0.0, 0.0, FST["p43"]["z"][0]), build_p43,
        _pl("Штифт 4х36", [(0.0, 0.0, z) for z in FST["p43"]["z"]])),
    Det("44", "Shtift_3x26", "Штифт 3m6×26.ГОСТ 3128-70", "", "", _R_SPR,
        (0.0, 0.0, FST["p44"]["z"][0]), build_p44,
        _pl("Штифт 3х26", [(0.0, 0.0, FST["p44"]["z"][0])])),
    Det("52", "Kronshteyn_pina", "Кронштейн пина рыскания (на корпусе опоры 520)", "", _M_AK6, _R_AL,
        (YAW["SPR_CX"], YAW["KRT_Y"][0], YAW["SPR_Z"]), build_pin_bracket,
        _pl("Кронштейн пина", [(sx * YAW["SPR_CX"], YAW["KRT_Y"][0], YAW["SPR_Z"]) for sx in (1, -1)])),
    Det("53", "Pin_plunzher", "Пин-плунжер рыскания с головкой", "", _M_30, _R_STEEL,
        (YAW["SPR_CX"], YAW["LUG_Y"], YAW["SPR_Z"]), build_pin,
        _pl("Пин-плунжер", [(sx * YAW["SPR_CX"], YAW["LUG_Y"], YAW["SPR_Z"]) for sx in (1, -1)])),
    Det("54", "Stakan_verkhnij", "Стакан верхний телескопический", "", _M_AK6, _R_AL,
        (0.0, 0.0, UCUP["Z0"]), build_upper_cup,
        _pl("Стакан верхний", [(0.0, 0.0, UCUP["Z0"])])),
    Det("55", "Vint_M3x10", "Винт М3×10.ГОСТ 11738-84 (крепление корпуса опоры 520)", "", "", _R_SPR,
        (FST["v55"]["r"] * math.cos(math.radians(FST["v55"]["a0"])),
         FST["v55"]["r"] * math.sin(math.radians(FST["v55"]["a0"])), H520["FL_Z1"]), build_v55,
        _pl("Винт М3х10 крепления 520", _circle_pts(FST["v55"]["r"], H520["FL_Z1"], FST["v55"]["n"], FST["v55"]["a0"]))),
]


def prism(wp,x0,x1,y0,y1,z0,z1):
    return body_of(poly_extrude(wp,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],
                                (0.,0.,1.),z1-z0,B_CREATE))


def build_shelf(wp):
    base = prism(wp,-145.,145.,-80.,80.,-MOUNT_T,0.)
    holes = [(0.,0.,FL["HOLE_D"])]
    holes += [(i*FL["BX"]/2.,j*FL["BY"]/2.,FL["BD"]) for i in (-1,1) for j in (-1,1)]
    for x,y,dia in holes:
        circle_extrude(wp,(x,y,-MOUNT_T-1.),dia/2.,(0.,0.,1.),MOUNT_T+2.,B_SUBTRACT,[base])


def build_beam(wp):
    # Прямоугольная труба 22×30×2, ось по X.
    end = REACH-16.
    base = prism(wp,-125.,end,34.,56.,-36.,-6.)
    poly_extrude(wp,[(-126.,36.,-34.),(-126.,54.,-34.),(-126.,54.,-8.),(-126.,36.,-8.)],
                 (1.,0.,0.),end+127.,B_SUBTRACT,[base])


def build_gusset(wp):
    x=REACH-16.
    poly_extrude(wp,[(x-125.,43.,-36.),(x,43.,-36.),(x,43.,-116.)],
                 (0.,1.,0.),4.,B_CREATE)


def build_adapter(wp):
    plate=prism(wp,REACH-16.,REACH,-80.,80.,-126.,-6.)
    # Эскизный интерфейс макета, отверстия в каркасе не моделируются.
    for y in (-66.,66.):
        for z in (-106.,-26.):
            circle_extrude(wp,(REACH-17.,y,z),4.5,(1.,0.,0.),18.,B_SUBTRACT,[plate])


def build_cross(wp):
    prism(wp,-118.,-110.,-34.,34.,-36.,-6.)


# Точки привязки в системе фланца. Сверление каркаса не назначается до обмера.
MP = "ИМРУВ.463131.002."
for key,fn,title,builder,pts in [
    ("60","Plita","Опорная пластина",build_shelf,[(0.,0.,0.)]),
    ("61","Balka","Балка",build_beam,[(0.,45.,-6.),(0.,-45.,-6.)]),
    ("62","Kosynka","Косынка",build_gusset,[(REACH-16.,45.,-36.),(REACH-16.,-45.,-36.)]),
    ("63","Adapter","Торцевой адаптер",build_adapter,[(REACH,0.,-6.)]),
    ("64","Poperechina","Поперечина",build_cross,[(-114.,0.,-6.),(110.,0.,-6.)])]:
    DETS.append(Det(key,fn,title,MP+"0"+key,_M_AK6,_R_AL,pts[0],builder,_pl(title,pts)))


def set_part_attrs(part, designation, name, material):
    for title, val in (("DB_PART_NO", designation), ("DB_PART_NAME", name), ("Материал", material)):
        if val:
            part.SetUserAttribute(title, -1, val, NXOpen.Update.Option.Now)


def set_density(wp, rho):
    try:
        for b in wp.Bodies:
            b.Density = rho
    except Exception:
        pass


def mat_of(R):
    m = NXOpen.Matrix3x3()
    m.Xx, m.Xy, m.Xz = R[0][0], R[1][0], R[2][0]
    m.Yx, m.Yy, m.Yz = R[0][1], R[1][1], R[2][1]
    m.Zx, m.Zy, m.Zz = R[0][2], R[1][2], R[2][2]
    return m


def face_type(f):
    v = f.SolidFaceType
    try:
        return int(getattr(v, "value", v))
    except Exception:
        return int(v)


def face_data(uf, f):
    res = uf.Modeling.AskFaceProps(f.Tag, [0.5, 0.5])
    p = res[0]
    n = res[5]
    ln = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) or 1.0
    return (p[0], p[1], p[2]), (n[0] / ln, n[1] / ln, n[2] / ln)


def solve_constraints(s, pos, cons):
    net = pos.EstablishNetwork()
    for c in cons:
        net.AddConstraint(c)
    net.Solve()
    net.ApplyToModel()
    pos.ClearNetwork()
    mark = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "kin")
    s.UpdateManager.DoUpdate(mark)


class FaceLookup(object):
    def __init__(self, uf, comp, R, target):
        self.uf, self.comp, self.R, self.t = uf, comp, R, target
        if not comp.Prototype.IsFullyLoaded:
            comp.Prototype.LoadFully()
        self.bodies = list(comp.Prototype.Bodies)

    def _pt(self, p):
        q = [p[k] - self.t[k] for k in range(3)]
        return tuple(sum(self.R[i][k] * q[i] for i in range(3)) for k in range(3))

    def _vec(self, v):
        return tuple(sum(self.R[i][k] * v[i] for i in range(3)) for k in range(3))

    def _faces(self):
        for b in self.bodies:
            for f in b.GetFaces():
                yield f

    def _box(self, f):
        try:
            b = self.uf.ModlGeneral.AskBoundingBox(f.Tag)
            pts = [(b[0], b[1], b[2]), (b[3], b[1], b[2]), (b[0], b[4], b[2]), (b[0], b[1], b[5]),
                   (b[3], b[4], b[2]), (b[3], b[1], b[5]), (b[0], b[4], b[5]), (b[3], b[4], b[5])]
        except Exception:
            pts = [(v.X, v.Y, v.Z) for e in f.GetEdges() for v in e.GetVertices()]
        if not pts:
            return None
        ap = [tuple(sum(self.R[k][j] * p[j] for j in range(3)) + self.t[k] for k in range(3)) for p in pts]
        return (tuple(min(p[k] for p in ap) for k in range(3)), tuple(max(p[k] for p in ap) for k in range(3)))

    def cyl(self, radius, axis, pt, half):
        ax, p0 = self._vec(axis), self._pt(pt)
        k = [i for i in range(3) if abs(axis[i]) > 0.5][0]
        best, best_len = None, 0.0
        for f in self._faces():
            if face_type(f) != 2:
                continue
            p, _n = face_data(self.uf, f)
            d = [p[i] - p0[i] for i in range(3)]
            dn = sum(d[i] * ax[i] for i in range(3))
            q = [d[i] - dn * ax[i] for i in range(3)]
            if abs(math.sqrt(sum(x * x for x in q)) - radius) >= 0.05:
                continue
            box = self._box(f)
            if box is None:
                continue
            ov = min(pt[k] + half, box[1][k]) - max(pt[k] - half, box[0][k])
            if ov > 0.01 and ov > best_len:
                best, best_len = f, ov
        return best

    def plane(self, normal, pt, tol=0.05):
        n0, p0 = self._vec(normal), self._pt(pt)
        for f in self._faces():
            if face_type(f) != 1:
                continue
            p, n = face_data(self.uf, f)
            if sum(n[i] * n0[i] for i in range(3)) < 1.0 - 1e-3:
                continue
            if abs(sum(n[i] * (p[i] - p0[i]) for i in range(3))) < tol:
                return f
        return None

    def occ(self, f):
        return self.comp.FindOccurrence(f) if f is not None else None

    def occ_any(self):
        for f in self._faces():
            try:
                occ = self.comp.FindOccurrence(f)
            except Exception:
                occ = None
            if occ is not None:
                return occ
        return None

# ================================================================ кинематика сборки
# Углы звеньев ведутся СОБСТВЕННЫМИ выражениями угловых ограничений «Угол» (ugol_tangazh /
# ugol_kren / ugol_ryskanie, град, пределы ±22/±20/±15) в режиме перетаскивания: при движении
# рукоятки мышью решатель сам записывает углы в выражения. Ведомые звенья идут «Расстоянием»,
# выражение которого считается от углов (осадка плунжера — по геометрии площадок, ход пина — по
# контакту головки с упором вала). Все выражения — на уровне сборки. Тела пружин не параметричны
# и не сжимаются — их длина при текущих углах видна в dlina_pruzhiny_*.
EXPR_ANG = dict(pitch="ugol_tangazh", roll="ugol_kren", yaw="ugol_ryskanie")
EXPR_LEN = dict(out="dlina_pruzhiny_paketa_osn", inn="dlina_pruzhiny_paketa_rez",
                yplus="dlina_pruzhiny_ryskaniya_X_plus", yminus="dlina_pruzhiny_ryskaniya_X_minus")


def mx2(a, b):
    """max(a, b) в синтаксисе выражений NX (функции max там нет)."""
    return "((%s)+(%s)+abs((%s)-(%s)))/2" % (a, b, a, b)


def pad_ridge_points(n=12):
    """Точки линии пересечения профилей площадки (первая четверть): (t — вдоль радиуса, s — поперёк,
    g — глубина от вершины). Опора наклонённой плоскости кольца на площадку с уклонами (p, q)
    достигается на этой линии: d = max(p*t + q*s - g)."""
    out = []
    th_max = math.asin(PAD["LEN"] / 2 / RRAD)
    for i in range(1, n + 1):
        th = th_max * i / n
        g = RRAD * (1.0 - math.cos(th))
        out.append((RRAD * math.sin(th), math.sqrt(max(g * (2.0 * RTAN - g), 0.0)), g))
    return out


class Sborka(object):
    def __init__(self, s, asm, comps):
        self.s, self.asm, self.comps = s, asm, comps
        self.uf = NXOpen.UF.UFSession.GetUFSession()
        self.pos = asm.ComponentAssembly.Positioner
        self.CT = NXOpen.Positioning.Constraint.Type
        self.cons = []
        self._lk = {}

    def lk(self, uid, i=0):
        if (uid, i) not in self._lk:
            comp, R, target = self.comps[(uid, i)]
            self._lk[(uid, i)] = FaceLookup(self.uf, comp, R, target)
        return self._lk[(uid, i)]

    def count(self, uid):
        return sum(1 for (u, _i) in self.comps if u == uid)

    def group(self, *uids):
        return [self.lk(u, i) for u in uids for i in range(self.count(u))]

    def _start(self, ctype):
        c = self.pos.CreateConstraint(True)
        c.ConstraintType = ctype
        self.cons.append(c)
        return c

    def add(self, ctype, refs, value=None):
        found = [(r[0], r[1], r[2] if len(r) > 2 else None) for r in refs if r[1] is not None]
        if len(found) < 2:
            _sk_diag("ограничение сборки не создано: годных ссылок %d из %d" % (len(found), len(refs)))
            return None
        c = self._start(ctype)
        for (l, g, ax) in found:
            c.CreateConstraintReference(l.comp, l.occ(g), bool(ax), False)
        if value is not None:
            c.Expression.SetFormula("%.6g" % value)
        return c

    def fix(self, l):
        g = l.occ_any()
        if g is None:
            _sk_diag("фиксация компонента пропущена: не найдено тело")
            return None
        c = self._start(self.CT.Fix)
        c.CreateConstraintReference(l.comp, g, False, False)
        return c

    def bond(self, lks):
        refs = [(l.comp, l.occ_any()) for l in lks]
        refs = [(comp, g) for (comp, g) in refs if g is not None]
        if len(refs) < 2:
            _sk_diag("соединение «клей» не создано: годных ссылок %d" % len(refs))
            return None
        c = self._start(self.CT.Bond)
        for (comp, g) in refs:
            c.CreateConstraintReference(comp, g, False, False)
        return c

    def solve(self):
        solve_constraints(self.s, self.pos, list(self.cons))

    def _status(self, c):
        SS = NXOpen.Positioning.Constraint.SolverStatus
        try:
            st = c.GetConstraintStatus()
        except Exception:
            return "?"
        for nm in dir(SS):
            if nm[:1].isupper() and st == getattr(SS, nm):
                return nm
        return str(st)

    def try_each(self, items):
        for ctype, refs, value in items:
            mark = self.s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "kin_extra")
            n0 = len(self.cons)
            self.add(ctype, refs, value)
            self.solve()
            if [c for c in self.cons[n0:] if self._status(c) != "Solved"]:
                self.s.UndoToMark(mark, None)
                self.s.DeleteUndoMark(mark, None)
                del self.cons[n0:]
            else:
                self.s.DeleteUndoMark(mark, None)

    def build(self):
        CT = self.CT
        Y, X, Z = (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)
        housing, frame, plate, shaft = self.lk("01"), self.lk("12"), self.lk("08"), self.lk("15")
        opor = self.lk("14")
        bush, plunger = self.lk("05"), self.lk("07")
        brg = {"Y+": self.lk("30", 2), "Y-": self.lk("30", 3), "X+": self.lk("30", 0), "X-": self.lk("30", 1)}
        brg6 = (self.lk("31", 0), self.lk("31", 1))

        for uid in ("01", "02", "03", "04", "05", "06", "32", "33", "41", "60", "61", "62", "63", "64"):
            for i in range(self.count(uid)):
                self.fix(self.lk(uid, i))

        # Корпус опоры 520 (14) НЕ базовый: он качается вместе с внутренней рамкой
        # (тангаж/крен), вал 320 вращается в его подшипниках 61904 (рыскание).
        # Кронштейны пинов 52 — на фланце 520, тоже в этой связи.
        self.bond(self.group("08", "09", "14", "17", "52", "55"))
        self.bond(self.group("15", "16", "24", "25", "28", "28L", "26", "29", "43", "44"))
        self.bond(self.group("07", "54"))

        y_wall = HOUS["W"] / 2 - HOUS["WALL"]
        y_out = FRIN["BRG_Y"] + BRG608["W"] / 2

        def pitch_side(sg, b):
            return [
                (CT.Fit, [(b, b.cyl(BRG608["OD"] / 2, Y, (0.0, sg * (y_wall - 4.0), 95.0), 4.0)),
                          (housing, housing.cyl(BRG608["OD"] / 2, Y, (0.0, sg * (y_wall - 4.0), 95.0), 4.0))], None),
                (CT.Distance, [(b, b.plane((0.0, sg, 0.0), (0.0, sg * y_out, 95.0))),
                               (housing, housing.plane((0.0, -sg, 0.0), (0.0, sg * y_wall, 95.0)))], y_wall - y_out),
                (CT.Fit, [(frame, frame.cyl(FRIN["TRUN_D"] / 2, Y, (0.0, sg * 58.0, 95.0), 5.0)),
                          (b, b.cyl(BRG608["ID"] / 2, Y, (0.0, sg * 58.5, 95.0), 3.5))], None),
                (CT.Touch, [(frame, frame.plane((0.0, sg, 0.0), (0.0, sg * FRAME["A"], 95.0))),
                            (b, b.plane((0.0, -sg, 0.0), (0.0, sg * (y_out - BRG608["W"]), 95.0)))], None)]

        x_bot = FRAME["WIN_X"] / 2 + 1.0
        x_out = FRIN["BRG_X"] + BRG608["W"] / 2
        x_in = x_out - BRG608["W"]

        def roll_side(sg, b):
            return [
                (CT.Fit, [(b, b.cyl(BRG608["OD"] / 2, X, (sg * FRIN["BRG_X"], 0.0, 95.0), 3.5)),
                          (frame, frame.cyl(BRG608["OD"] / 2, X, (sg * (x_bot - 2.5), 0.0, 95.0), 2.5))], None),
                (CT.Distance, [(b, b.plane((sg, 0.0, 0.0), (sg * x_out, 0.0, 95.0))),
                               (frame, frame.plane((-sg, 0.0, 0.0), (sg * x_bot, 0.0, 95.0)))], x_bot - x_out),
                (CT.Fit, [(plate, plate.cyl(FRIN["TRUN_D"] / 2, X, (sg * 43.0, 0.0, 95.0), 4.0)),
                          (b, b.cyl(BRG608["ID"] / 2, X, (sg * FRIN["BRG_X"], 0.0, 95.0), 3.5))], None),
                (CT.Distance, [(b, b.plane((-sg, 0.0, 0.0), (sg * x_in, 0.0, 95.0))),
                               (plate, plate.plane((sg, 0.0, 0.0), (sg * FRIN["POCK_X"], 0.0, 95.0)))],
                 x_in - FRIN["POCK_X"])]

        def yaw_seat(b, zb):
            return [
                (CT.Fit, [(shaft, shaft.cyl(SHAFT["D"] / 2, Z, (0.0, 0.0, zb), 4.5), None),
                          (b, b.cyl(BRG61904["ID"] / 2, Z, (0.0, 0.0, zb), 4.5), None)], None),
                (CT.Fit, [(opor, opor.cyl(BRG61904["OD"] / 2, Z, (0.0, 0.0, zb), 4.5), None),
                          (b, b.cyl(BRG61904["OD"] / 2, Z, (0.0, 0.0, zb), 4.5), None)], None)]

        zb0 = SHAFT["Z0"] + BRG61904["W"] / 2
        zb1 = 99.5 + BRG61904["W"] / 2
        first = (pitch_side(1.0, brg["Y+"]) + roll_side(1.0, brg["X+"])
                 + yaw_seat(brg6[0], zb0))
        for item in first:
            self.add(*item)
        ang_pitch = self.add(CT.Angle, [(housing, housing.plane(Z, (0.0, 0.0, HOUS["Z1"]))),
                                        (frame, frame.plane(Z, (0.0, 0.0, FRAME["Z1"])))])
        ang_roll = self.add(CT.Angle, [(frame, frame.plane(Z, (0.0, 0.0, FRAME["Z1"]))),
                                       (plate, plate.plane(Z, (0.0, 0.0, PLATE["Z1"])))])
        # Рыскание: угол между наружной гранью кронштейна пина 52 (y = 41, нормаль +Y, качается
        # с плитой) и гранью упора вала (нормаль +Y в нейтрали, вращается с валом вокруг Z).
        # Первая ссылка — деталь группы плиты, НЕ рама: при наклоне плиты (крен) вал наклоняется
        # вместе с ней, и угол «рама–вал» конфликтовал бы с креном. Раньше опорой была стенка паза
        # фланца 520 (y = 22,7) — пазы убраны 22.12.2026.
        ang_yaw = self.add(CT.Angle, [(self.lk("52", 0), self.lk("52", 0).plane(Y, (YAW["SPR_CX"], YAW["KRT_Y"][1],
                                                                                YAW["SPR_Z"]))),
                                      (shaft, shaft.plane(Y, (0.0, YAW["LUG_Y"], YAW["LUG_Z"][0])))])

        self.add(CT.Fit, [(plunger, plunger.cyl(PLUN["D"] / 2, Z, (0.0, 0.0, (PLUN["Z0"] + PLUN["Z_FL"]) / 2),
                                               (PLUN["Z_FL"] - PLUN["Z0"]) / 2)),
                          (bush, bush.cyl(BUSH["D_IN"] / 2, Z, (0.0, 0.0, (BUSH["Z0"] + BUSH["Z1"]) / 2),
                                          (BUSH["Z1"] - BUSH["Z0"]) / 2))])
        dist_plunger = self.add(CT.Distance, [(plunger, plunger.plane((0.0, 0.0, -1.0), (0.0, 0.0, PLUN["Z0"]))),
                                              (bush, bush.plane((0.0, 0.0, -1.0), (0.0, 0.0, BUSH["Z0"])))],
                                PLUN_BASE)

        dist_pin = {}
        for i, sg in ((0, 1.0), (1, -1.0)):
            pin, kre = self.lk("53", i), self.lk("52", i)
            px = sg * YAW["SPR_CX"]
            self.add(CT.Touch, [(pin, pin.cyl(YAW["PIN_D"] / 2, Y, (px, (YAW["LUG_Y"] + YAW["PIN_Y1"]) / 2,
                                                                      YAW["SPR_Z"]),
                                             (YAW["PIN_Y1"] - YAW["LUG_Y"]) / 2), True),
                                (kre, kre.cyl(YAW["HOLE_D"] / 2, Y, (px, sum(YAW["KRT_Y"]) / 2, YAW["SPR_Z"]),
                                              (YAW["KRT_Y"][1] - YAW["KRT_Y"][0]) / 2), True)])
            dist_pin[sg] = self.add(CT.Distance, [(pin, pin.plane(Y, (px, YAW["LUG_Y"] + YAW["HEAD_T"],
                                                                      YAW["SPR_Z"]))),
                                                  (kre, kre.plane((0.0, -1.0, 0.0), (px, YAW["KRT_Y"][0],
                                                                                    YAW["SPR_Z"])))],
                                    PIN_BASE)

        # Положение корпуса опоры 520 задаётся связью «клей» с плитой 540 (см. выше);
        # отдельные Touch/Fit избыточны — решитель помечает их как конфликт.
        # Осевая фиксация вала 320 в корпусе опоры: без неё узел рукоятки скользит вдоль Z
        # («ручка ходит только вверх-вниз»), и перетаскивание не выводит на наклоны/рыскание.
        self.add(CT.Distance, [(shaft, shaft.plane((0.0, 0.0, -1.0), (0.0, 0.0, SHAFT["Z0"])), None),
                               (opor, opor.plane((0.0, 0.0, -1.0), (0.0, 0.0, H520["Z0"])), None)],
                 SHAFT["Z0"] - H520["Z0"])
        self.solve()

        self.try_each(pitch_side(-1.0, brg["Y-"]) + roll_side(-1.0, brg["X-"]) + yaw_seat(brg6[1], zb1))
        self.solve()
        # Кинематика: углы с пределами в режиме перетаскивания, осадка плунжера и ход пинов —
        # формулами от углов (без этого вал вращается свободно, пины не связаны с упорами).
        self.make_movable(ang_pitch, ang_roll, ang_yaw, dist_plunger, dist_pin)
        self.unname()

    # ------------------------------------------------------------ кинематика
    def ex(self, name, formula):
        return self.asm.Expressions.CreateExpression("Number", "%s = %s" % (name, formula))

    def named_angle(self, con, name):
        """Собственное выражение ограничения «Угол» получает осмысленное имя (значение — в градусах).
        Привязывать ограничение к отдельному выражению нельзя: размер становится «по формуле»,
        и перетаскивание перестаёт поворачивать деталь."""
        if con is None:
            raise RuntimeError("угловое ограничение %s не создано — сборка без кинематики" % name)
        try:
            self.asm.Expressions.Rename(con.Expression, name)
        except Exception as e:
            _sk_diag("угловое выражение осталось под именем %s: %s" % (con.Expression.Name, str(e)[:90]))
        return con.Expression.Name

    def set_angles(self, **vals):
        """Задать углы (град): на время ограничения выходят из режима перетаскивания."""
        for key, v in vals.items():
            con = self.angle[key][1]
            con.ExpressionDriven = False
            con.Expression.Value = float(v)
        self.solve()

    def drag_mode(self, on=True):
        """Режим перетаскивания: решатель пишет углы в выражения при движении детали мышью."""
        for key in ("pitch", "roll", "yaw"):
            self.angle[key][1].ExpressionDriven = on
        self.solve()

    def calibrate(self):
        """Знаки: какой пин поджимается при положительном угле рыскания."""
        shaft = self.lk("15").comp
        for key in ("yaw", "pitch", "roll"):
            con = self.angle[key][1]
            con.ExpressionDriven = False
            con.Expression.Value = 5.0
            self.solve()
            _o, m = shaft.GetPosition()
            if key == "yaw":
                y_c = YAW["SPR_CX"] * m.Xy + LUG_Y0 * m.Yy
                self.signs["yaw_pin_plus"] = y_c > LUG_Y0 + 1e-6
            con.Expression.Value = 0.0
        self.solve()

    def make_movable(self, ang_pitch, ang_roll, ang_yaw, dist_plunger, dist_pin):
        """Слой кинематики на уровне сборки: именованные угловые выражения с пределами,
        осадка плунжера и ход пинов формулами от углов, режим перетаскивания, контрольные пробы."""
        self.signs = {}
        A = self.named_angle(ang_pitch, EXPR_ANG["pitch"])
        B = self.named_angle(ang_roll, EXPR_ANG["roll"])
        T = self.named_angle(ang_yaw, EXPR_ANG["yaw"])
        self.angle = dict(pitch=(A, ang_pitch), roll=(B, ang_roll), yaw=(T, ang_yaw))

        # ---- осадка плунжера: опора наклонённого кольца на площадку-купол (по точкам линии
        # пересечения профилей площадки)
        k45 = 1.0 / math.sqrt(2.0)
        self.ex("naklon_u", "cos(%s)*sin(%s)" % (B, A))
        self.ex("naklon_v", "sin(%s)" % B)
        self.ex("naklon_nz", "cos(%s)*cos(%s)" % (B, A))
        self.ex("uklon_radial", "%.10f*(abs(naklon_u)+abs(naklon_v))/naklon_nz" % k45)
        self.ex("uklon_poperech", "%.10f*abs(abs(naklon_u)-abs(naklon_v))/naklon_nz" % k45)
        pts = pad_ridge_points(12)
        for k in range(0, len(pts), 4):
            js = ["%.4f*uklon_radial%+.4f*uklon_poperech%+.4f" % (t, s, -g) for (t, s, g) in pts[k:k + 4]]
            self.ex("opora_%d" % (k // 4 + 1), mx2(mx2(js[0], js[1]), mx2(js[2], js[3])))
        a_rad = "%.4f*(sqrt(1+uklon_radial^2)-1)" % RRAD
        a_tan = "%.4f*(sqrt(1+uklon_poperech^2)-1)" % RTAN
        self.ex("opora_ploshchadki", mx2(mx2("opora_1", "opora_2"), mx2("opora_3", mx2(a_rad, a_tan))))
        self.ex("osadka_plunzhera", "%.4f*(1/naklon_nz-1)+%.4f*uklon_radial+opora_ploshchadki"
                % (H_CONTACT, R_PAD))
        self.ex("rasstoyanie_plunzhera", "%.4f+osadka_plunzhera" % PLUN_BASE)
        dist_plunger.SetExpression("rasstoyanie_plunzhera")

        # ---- ход пинов: упор вала давит на торец головки Ø12; контакт кромочный — берётся
        # Два толкателя работают совместно. Углы NX задаются в градусах.
        self.calibrate()
        self.ex("khod_pina", "%.10f*abs(%s)" % (math.pi*PIN_ARM/180., T))
        self.ex("khod_pin_X_plus", "khod_pina")
        self.ex("khod_pin_X_minus", "khod_pina")
        self.ex("rasstoyanie_pin_X_plus", "%.4f-khod_pin_X_plus" % PIN_BASE)
        self.ex("rasstoyanie_pin_X_minus", "%.4f-khod_pin_X_minus" % PIN_BASE)
        dist_pin[1.0].SetExpression("rasstoyanie_pin_X_plus")
        dist_pin[-1.0].SetExpression("rasstoyanie_pin_X_minus")
        self.ex(EXPR_LEN["out"], "%.4f-osadka_plunzhera" % SPR_OUT["L"])
        self.ex(EXPR_LEN["inn"], "%.4f-osadka_plunzhera" % SPR_IN["L"])
        self.ex(EXPR_LEN["yplus"], "%.4f-khod_pin_X_plus" % PIN_BASE)
        self.ex(EXPR_LEN["yminus"], "%.4f-khod_pin_X_minus" % PIN_BASE)

        # ---- пределы отклонений (тангаж ±22°, крен ±20°, рыскание ±15°)
        for key, lim in (("pitch", LIM["pitch"]), ("roll", LIM["roll"]), ("yaw", LIM["yaw"])):
            con = self.angle[key][1]
            con.LowerLimitRightHandSide = "%g" % (-lim)
            con.UpperLimitRightHandSide = "%g" % lim
            con.LowerLimitEnabled = True
            con.UpperLimitEnabled = True
        self.asm_springs()
        self.kin_probe()
        self.collision_grid()
        self.drag_mode(True)
        _sk_diag("кинематика: углы %s / %s / %s с независимыми пределами ±%g/±%g/±%g°, осадка плунжера и ход "
                 "пинов — формулами от углов; режим перетаскивания включён"
                 % (A, B, T, LIM["pitch"], LIM["roll"], LIM["yaw"]))

    def asm_springs(self):
        """Тела пружин — в файле сборки: шаг витка читает dlina_pruzhiny_* (пружины сжимаются
        при наклоне и рыскании). Тела пружин в компонентах убираются пустым набор ссылок
        (детали остаются в сборке для спецификации и чертежей)."""
        UPD = NXOpen.SmartObject.UpdateOption.WithinModeling
        HX = NXOpen.Features.HelixBuilder
        rho = {d.uid: d.rho for d in DETS if d.uid in ("10", "18")}

        def make(name, o, mean_r, wire, n, formula, rd):
            po = self.asm.Points.CreatePoint(NXOpen.Point3d(*o))
            dx = self.asm.Directions.CreateDirection(NXOpen.Point3d(*o), NXOpen.Vector3d(1.0, 0.0, 0.0), UPD)
            dz = self.asm.Directions.CreateDirection(NXOpen.Point3d(*o), NXOpen.Vector3d(*rd), UPD)
            xf = self.asm.Xforms.CreateXformByPointXDirZDir(po, dx, dz, UPD, 1.0)
            cs = self.asm.CoordinateSystems.CreateCoordinateSystem(xf, UPD)
            hb = self.asm.Features.CreateHelixBuilder(NXOpen.Features.Helix.Null)
            hb.StartAngle.Value = 0.0
            hb.SizeOption = SZO.Radius
            hb.SizeLaw.Value.Value = mean_r
            hb.LengthMethod = HX.LengthMethods.Turns
            hb.TurnDirection = LH if name.endswith("_rezervnaya") else RH
            hb.Turns.SetFormula("%.4g" % n)
            hb.CoordinateSystem = cs
            hb.PitchLaw.Value.SetFormula(formula)
            hf = hb.CommitFeature()
            hb.Destroy()
            guide = None
            for e in hf.GetEntities():
                if isinstance(e, NXOpen.Curve):
                    guide = e
                    break
            tb = self.asm.Features.CreateTubeBuilder(NXOpen.Features.Feature.Null)
            rule = self.asm.ScRuleFactory.CreateRuleCurveDumb([guide])
            tb.PathSection.AddToSection([rule], guide, NXOpen.NXObject.Null, NXOpen.NXObject.Null,
                                        NXOpen.Point3d(*o), NXOpen.Section.Mode.Create, False)
            tb.OuterDiameter.Value = wire
            tb.InnerDiameter.Value = 0.0
            tb.Tolerance = 0.001
            tb.BooleanOption.Type = B_CREATE
            tf = tb.CommitFeature()
            tb.Destroy()
            _hide_guide(hf)
            try:
                hf.SetName(name + "_spiral")
                tf.SetName(name)
            except Exception:
                pass
            body = body_of(tf)
            body.Density = rho["10" if name.startswith("Pruzhina_paketa") else "18"]
            return body

        # пакет загрузки: нижний торец на стакане (неподвижен), верх сжимается кольцом
        for nm, spec, ex in (("Pruzhina_paketa_osnovnaya", SPR_OUT, EXPR_LEN["out"]),
                             ("Pruzhina_paketa_rezervnaya", SPR_IN, EXPR_LEN["inn"])):
            w = spec["W"]
            make(nm, (0.0, 0.0, spec["Z"] + w / 2.0), spec["D"] / 2.0, w, spec["N"],
                 "(%s-%.4g)/%.4g" % (ex, w, spec["N"]), (0.0, 0.0, 1.0))
        # рыскание: неподвижный торец в кронштейне (y = 37), подвижный — на головке пина.
        # Кронштейны 52 движутся при тангаже/крене вместе с плитой — точки привязки пружины
        # умные (координаты — выражения от углов): кронштейн поворачивается сначала креном
        # вокруг X через O(z=95), затем тангажом вокруг Y от повёрнутого положения (калибровка
        # по факту 22.12: ошибка < 0,01 мм на позах 10/8). Спираль и труба в этой СК следуют
        # за кронштейном; сжатие при рыскании — прежним шагом витка от dlina_pruzhiny_ryskaniya_*.
        w = YAW["SPR_DW"]
        DL = NXOpen.ScalarDimensionalityType.Length

        def rot_expr(qx, qy, qz):
            # крен B — вокруг X через O(z=95), затем тангаж A — вокруг Y от повёрнутого
            ry = "(%.10g*cos(ugol_kren))" % qy, "((%s-95)*sin(ugol_kren))" % qz
            rz1 = "(95+(%.10g*sin(ugol_kren))+((%s-95)*cos(ugol_kren)))" % (qy, qz)
            rx = "(%.10g*cos(ugol_tangazh))-((%s)-95)*sin(ugol_tangazh)" % (qx, rz1)
            rz = "(95+(%.10g*sin(ugol_tangazh))+((%s)-95)*cos(ugol_tangazh))" % (qx, rz1)
            return rx, "(%s-%s)" % ry, rz

        def make_yaw(name, sx, ex):
            q0 = (sx * YAW["SPR_CX"], YAW["KRT_Y"][0] - w / 2.0, YAW["SPR_Z"])

            def smart(nm, qx, qy, qz):
                scs = []
                for ax, f in zip("xyz", rot_expr(qx, qy, qz)):
                    e = self.ex("%s_%s" % (nm, ax), f)
                    scs.append(self.asm.Scalars.CreateScalarExpression(e, DL, UPD))
                return self.asm.Points.CreatePoint(scs[0], scs[1], scs[2], UPD)

            p1 = smart(name + "_p1", q0[0], q0[1], q0[2])
            pa = smart(name + "_pa", q0[0], q0[1] - 1.0, q0[2])
            px = smart(name + "_px", q0[0] + 1.0, q0[1], q0[2])
            dx = self.asm.Directions.CreateDirection(p1, px, UPD)
            dz = self.asm.Directions.CreateDirection(p1, pa, UPD)
            xf = self.asm.Xforms.CreateXformByPointXDirZDir(p1, dx, dz, UPD, 1.0)
            cs = self.asm.CoordinateSystems.CreateCoordinateSystem(xf, UPD)
            hb = self.asm.Features.CreateHelixBuilder(NXOpen.Features.Helix.Null)
            hb.StartAngle.Value = 0.0
            hb.SizeOption = SZO.Radius
            hb.SizeLaw.Value.Value = YAW["SPR_MEAN_R"]
            hb.LengthMethod = HX.LengthMethods.Turns
            hb.Turns.SetFormula("%.4g" % YAW["SPR_N"])
            hb.CoordinateSystem = cs
            hb.PitchLaw.Value.SetFormula("(%s-%.4g)/%.4g" % (ex, w, YAW["SPR_N"]))
            hf = hb.CommitFeature()
            hb.Destroy()
            guide = None
            for e2 in hf.GetEntities():
                if isinstance(e2, NXOpen.Curve):
                    guide = e2
                    break
            tb = self.asm.Features.CreateTubeBuilder(NXOpen.Features.Feature.Null)
            rule = self.asm.ScRuleFactory.CreateRuleCurveDumb([guide])
            tb.PathSection.AddToSection([rule], guide, NXOpen.NXObject.Null, NXOpen.NXObject.Null,
                                        NXOpen.Point3d(q0[0], q0[1], q0[2]), NXOpen.Section.Mode.Create, False)
            tb.OuterDiameter.Value = w
            tb.InnerDiameter.Value = 0.0
            tb.Tolerance = 0.001
            tb.BooleanOption.Type = B_CREATE
            tf = tb.CommitFeature()
            tb.Destroy()
            _hide_guide(hf)
            try:
                hf.SetName(name + "_spiral")
                tf.SetName(name)
            except Exception:
                pass
            body_of(tf).Density = rho["18"]

        for sx, ex in ((1.0, EXPR_LEN["yplus"]), (-1.0, EXPR_LEN["yminus"])):
            make_yaw("Pruzhina_ryskaniya_%s" % ("X_plus" if sx > 0 else "X_minus"), sx, ex)

        # тела пружин в компонентах — убрать пустым набором ссылок
        rs = "KINEMATIKA_BEZ_TELA"
        for uid, idx in (("10", 0), ("11", 0), ("18", 0), ("18", 1)):
            comp, _R, _t = self.comps[(uid, idx)]
            proto = comp.Prototype
            if not proto.IsFullyLoaded:
                proto.LoadFully()
            try:
                if rs not in [r.Name for r in proto.GetAllReferenceSets()]:
                    proto.CreateReferenceSet().SetName(rs)
                self.asm.ComponentAssembly.ReplaceReferenceSet(comp, rs)
            except Exception as e:
                try:
                    comp.Blank()
                    _sk_diag("тело пружины %s: набор ссылок не применён, тело погашено: %s" % (uid, e.__class__.__name__))
                except Exception as e2:
                    _sk_diag("тело пружины %s не скрыто: %s / %s" % (uid, e.__class__.__name__, e2.__class__.__name__))

    def collision_grid(self):
        # Только вычисленные тела, исключить исходные копии деформируемых пружин.
        with open(os.path.join(OUT_DIR,"Проверка_углов.txt"),"w",encoding="utf-8-sig") as f:
            try:
                for pitch,roll,yaw in [(0,0,0)]+[(i*p,j*r,k*15) for p,r in [(11,10),(22,20)]
                        for i in (-1,1) for j in (-1,1) for k in (-1,1)]:
                    self.set_angles(pitch=pitch,roll=roll,yaw=yaw)
                    items=[]
                    def add(key,b):
                        items.append((key,b.Tag,self.uf.ModlGeneral.AskBoundingBox(b.Tag)))
                    for (uid,idx),(comp,_,_) in self.comps.items():
                        if uid in ("10","11","18"):continue
                        for b in comp.Prototype.Bodies:
                            if b.IsSolidBody:add("%s.%d"%(uid,idx),comp.FindOccurrence(b))
                    for b in self.asm.Bodies:
                        if b.IsSolidBody:add(b.Name or ("spring%d"%len(items)),b)
                    hits=[];count=0
                    for i,(key,tag,box) in enumerate(items):
                        cand=[(n,t) for n,t,q in items[i+1:] if all(min(box[h+3],q[h+3])-max(box[h],q[h])>0.001 for h in range(3))]
                        if not cand:continue
                        res=self.uf.Modeling.CheckInterference(tag,len(cand),[t for n,t in cand])
                        count+=len(res)
                        hits.extend(key+"/"+n for (n,t),v in zip(cand,res) if v==1)
                    print(pitch,roll,yaw,"sag=%.3f"%self.asm.Expressions.FindObject("osadka_plunzhera").Value,
                          "bodies",len(items),"pairs",count,"hits",len(hits),*hits,file=f,flush=True)
            except Exception:
                import traceback
                traceback.print_exc(file=f)
            finally:
                self.set_angles(pitch=0.,roll=0.,yaw=0.)

    def kin_probe(self):
        """Контрольные пробы: по каждому каналу 10° — поворот звена вокруг оси через O (z = 95),
        осадка плунжера, ход пинов; возврат в нейтраль."""
        exf = self.asm.Expressions.FindObject
        plunger = self.lk("07").comp
        pin = (self.lk("53", 0).comp, self.lk("53", 1).comp)

        def org(c):
            return c.GetPosition()[0]

        def pin_loc(i):
            """Начало пина в координатах корпуса опоры 520 (пины идут только вдоль своей оси)."""
            o, m = self.lk("14").comp.GetPosition()
            p = org(pin[i])
            d = (p.X - o.X, p.Y - o.Y, p.Z - o.Z)
            return (m.Xx * d[0] + m.Xy * d[1] + m.Xz * d[2],
                    m.Yx * d[0] + m.Yy * d[1] + m.Yz * d[2],
                    m.Zx * d[0] + m.Zy * d[1] + m.Zz * d[2])

        z0 = org(plunger).Z
        p0 = (pin_loc(0), pin_loc(1))

        def rot_chk(uid, axis):
            o, m = self.lk(uid).comp.GetPosition()
            o0 = self.comps[(uid, 0)][2]
            v = (o0[0], o0[1], o0[2] - 95.0)
            if axis == 1:
                a = math.atan2(-m.Xz, m.Zz)
                r = (math.cos(a) * v[0] + math.sin(a) * v[2], v[1],
                     -math.sin(a) * v[0] + math.cos(a) * v[2])
            elif axis == 0:
                a = math.atan2(m.Yz, m.Yy)
                r = (v[0], math.cos(a) * v[1] - math.sin(a) * v[2],
                     math.sin(a) * v[1] + math.cos(a) * v[2])
            else:
                a = math.atan2(m.Xy, m.Xx)
                r = (math.cos(a) * v[0] - math.sin(a) * v[1], math.sin(a) * v[0] + math.cos(a) * v[1], v[2])
            dev = math.sqrt((o.X - r[0]) ** 2 + (o.Y - r[1]) ** 2 + (o.Z - (95.0 + r[2])) ** 2)
            return math.degrees(a), dev

        names = dict(pitch="тангаж", roll="крен", yaw="рыскание")
        for key, uid, axis in (("pitch", "12", 1), ("roll", "08", 0), ("yaw", "15", 2)):
            self.set_angles(**{key: 10.0})
            rot, dev = rot_chk(uid, axis)
            sag = exf("osadka_plunzhera").Value
            dz = z0 - org(plunger).Z
            kh = (exf("khod_pin_X_plus").Value, exf("khod_pin_X_minus").Value)
            dl = (tuple(x - y for x, y in zip(pin_loc(0), p0[0])),
                  tuple(x - y for x, y in zip(pin_loc(1), p0[1])))
            bad = []
            if abs(abs(rot) - 10.0) > 0.05 or dev > 0.05:
                bad.append("поворот звена")
            if key in ("pitch", "roll") and abs(dz - sag) > 0.05:
                bad.append("ход плунжера")
            if key == "yaw" and (abs(dl[0][0]) > 1e-3 or abs(dl[0][2]) > 1e-3 or abs(dl[0][1] - kh[0]) > 0.05
                                 or abs(dl[1][0]) > 1e-3 or abs(dl[1][2]) > 1e-3 or abs(dl[1][1] - kh[1]) > 0.05):
                bad.append("ход пинов")
            _sk_diag("проба: %s 10° — поворот %.2f° (ось через O: отклонение %.3f мм); плунжер %.3f "
                     "(формула %.3f); пины (в координатах корпуса опоры) %+.3f/%+.3f (формула %.3f/%.3f)%s"
                     % (names[key], rot, dev, dz, sag, dl[0][1], dl[1][1], kh[0], kh[1],
                        (" — НЕ СХОДИТСЯ: " + ", ".join(bad)) if bad else ""))
            self.set_angles(**{key: 0.0})

    def unname(self):
        gone = 0
        for c in list(self.cons):
            try:
                was = c.Name
                st0 = self._status(c)
            except Exception:
                continue
            try:
                c.SetName("")
            except Exception as e:
                _sk_diag("имя ограничения сборки не удалено (%s): %s: %s"
                         % (was, e.__class__.__name__, e))
                continue
            if self._status(c) != st0:
                try:
                    c.SetName(was)
                except Exception:
                    pass
                _sk_diag("имя ограничения сборки оставлено (статус изменился): %s" % was)
            else:
                gone += 1
        _sk_diag("ограничения сборки: имён удалено %d из %d" % (gone, len(self.cons)))


def purge_expressions(wp):
    n = 0
    for e in list(wp.Expressions):
        try:
            nm = e.Name
        except Exception:
            continue
        if nm not in _PURGE:
            continue
        try:
            wp.Expressions.Delete(e)
            n += 1
        except Exception:
            pass
    _PURGE.clear()
    return n


def write_sketch_diag():
    try:
        p = os.path.join(OUT_DIR, "IMRUV_диагностика_эскизов.txt")
        with open(p, "w", encoding="utf-8") as f:
            f.write("ИМРУВ.463131.001 — диагностика эскизов при построении скриптом\n\n")
            f.write("Эскизы: полностью определено %d, недоопределено %d, статус нечитаем %d; всего %d.\n"
                    % (_STATS["ok"], _STATS["part"], _STATS["na"], _SK_N[0]))
            for i in range(len(ATTACH_NAMES)):
                if _MODES[i]:
                    f.write("  %s — эскизов: %d\n" % (ATTACH_NAMES[i], _MODES[i]))
            f.write("Способ привязки последнего эскиза: %s\n\n"
                    % (ATTACH_NAMES[_ATTACH[0]] if _ATTACH[0] < len(ATTACH_NAMES) else "не определён"))
            f.write("С автоматическим нанесением размеров %d; кривых закреплено вместо размеров %d.\n\n"
                    % (_STATS["auto"], _STATS["fix"]))
            if not _DIAG:
                f.write("Сбоев не зафиксировано.\n")
            else:
                f.write("Зафиксированные сбои (создание объекта отменено, построение продолжено):\n\n")
                for line in _DIAG:
                    f.write(line + "\n")
            rep = sorted((k, v) for k, v in _DIAG_N.items() if v > 2)
            if rep:
                f.write("\nПовторяющиеся сообщения (показаны первые два):\n")
                for k, v in rep:
                    f.write("  %s — всего %d раз\n" % (k, v))
    except Exception:
        pass


def mount_check():
    """Оценка интерфейса при заданных допущениях, Н и мм."""
    x,y,z=675.,450.,1.5*(450.+6.2*6*9.81)
    mx,my,mz=y*371+z*80,x*371+z*500,x*80+y*500
    n=x/4+my/160+mz/264
    q=math.hypot(y,z)/4+mx/(4*math.hypot(66,40))
    with open(os.path.join(OUT_DIR,"Расчёт_стыка.txt"),"w",encoding="utf-8-sig") as f:
        print("Условная огибающая 6,2 кг, 6g, коэффициент 1,5. Каркас не моделируется.",file=f)
        print("F Н",x,y,z,"M Н мм",mx,my,mz,file=f)
        print("M8 N Q (Н)",n,q,"экв. МПа",math.hypot(n,math.sqrt(3)*q)/36.6,file=f)
        for t in (6.,16.):
            print("t мм",t,"изгиб, смятие, срез кромки, МПа",6*n*21/(23*t*t),q/(8*t),q/(19*t),file=f)
        print("Рабочий чертёж силового набора, податливость и затяжка не учтены.",file=f)

def main():
    global OUT_DIR
    import tempfile
    s = NXOpen.Session.GetSession()
    os.makedirs(OUT_DIR,exist_ok=True)
    OUT_DIR=tempfile.mkdtemp(prefix="pilot_%s_" % PILOT,dir=OUT_DIR)
    ap=os.path.join(OUT_DIR,ASSY_NAME+".prt")
    if len(set(d.uid for d in DETS)) != len(DETS):
        raise ValueError("Повтор позиции")
    assert abs(YAW["SPR_L0"]-PIN_BASE-0.523)<0.001
    assert (SPR_OUT["D"]-SPR_OUT["W"]) > (SPR_IN["D"]+SPR_IN["W"])
    assert GSPR["L"] > (GSPR["N"]+1)*GSPR["W"]
    for spec in (SPR_IN,SPR_OUT):
        assert spec["L"]-22.68 > (spec["N"]+2)*spec["W"]
    print("IMRUV output:",OUT_DIR)
    for d in DETS:
        p = os.path.join(OUT_DIR, d.fname)
        _OFS[0], _OFS[1], _OFS[2] = d.origin
        _ACTIVE[0] = None
        _PART[0] = d.uid
        _PURGE.clear()
        sk_reset()
        print("IMRUV part:",d.uid)
        wp = s.Parts.NewDisplay(p, NXOpen.Part.Units.Millimeters)
        d.nxpart = wp
        ensure_base(wp)
        d.builder(wp)
        purge_expressions(wp)
        reset_wcs(wp)
        set_density(wp, d.rho)
        set_part_attrs(wp, d.designation, d.name, d.material)
        wp.Save(NXOpen.BasePart.SaveComponents.TrueValue, NXOpen.BasePart.CloseAfterSave.FalseValue)

    print("IMRUV assembly:",ap)
    asm = s.Parts.NewDisplay(ap, NXOpen.Part.Units.Millimeters)
    comps = {}
    for d in DETS:
        for i, (R, target, iname) in enumerate(d.places):
            res = asm.ComponentAssembly.AddComponent(d.nxpart, "MODEL", iname,
                                                     NXOpen.Point3d(*target), mat_of(R), -1)
            comp = res[0] if isinstance(res, (tuple, list)) else res
            comps[(d.uid, i)] = (comp, R, target)
    set_part_attrs(asm, ASSY_NO, "ИМРУВ. Правый пилот. С опорой. 25.12", "")
    reset_wcs(asm)
    _PURGE.clear()
    mount_check()
    Sborka(s, asm, comps).build()
    for title,value in [("PILOT","RIGHT"),("PERCENTILE",PILOT),("H_MM",CAB_H),
                        ("B1_MM",CAB_B),("X_FLOOR_MM",CAB_X),("REACH_MM",REACH)]:
        asm.SetUserAttribute(title,-1,str(value),NXOpen.Update.Option.Now)
    purge_expressions(asm)
    asm.Save(NXOpen.BasePart.SaveComponents.TrueValue, NXOpen.BasePart.CloseAfterSave.FalseValue)
    with open(os.path.join(OUT_DIR,"Состав_25.12.txt"),"w",encoding="utf-8-sig") as log:
        log.write("Один пилот справа, левая рука. Перцентиль %s. H %.1f, B1 %.1f, вылет %.1f мм.\n" % (PILOT,CAB_H,CAB_B,REACH))
        for d in DETS:
            log.write("%s | %s | %d | %s\n" % (d.uid,d.name,len(d.places),d.fname))


if __name__ == "__main__":
    try:
        main()
    finally:
        write_sketch_diag()
        report_sketches()
