# -*- coding: utf-8 -*-
"""
ИМРУВ — построение 3D-модели узла в Siemens NX (NX Open 2412, Python-журнал).

Запуск:
  интерактивно: Файл -> Выполнить -> Выполнить журнал... (выбрать этот файл)
  в пакете:     "C:\\Program Files\\Siemens\\NX2412\\NXBIN\\run_journal.exe" IMRUV_build_nx.py

Результат: IMRUV_node.prt (та же папка) — все детали телами в одной детали,
у каждой — имя признака вида «NN_Название»; журнал построения — IMRUV_build.log.

Геометрия — по данным отчёта «Детальная проработка узла» (07.12.2026):
оси: X — тангаж (вперёд), Y — крен (вправо), Z — вверх; z=0 — низ фланца,
центр кардана O на z=95, чаша пружин z=10..48,6, плита 540 z=80..97.

Принципы (по ТЗ):
  - построение только эскизами (Sketch) и Extrude/Revolve;
  - никаких привязок к именам граней («FACE 12») — грани ищутся по типу
    поверхности, нормали и положению плоскости (find_planar_face/find_cyl_face,
    чтение геометрии через UF Model.AskFaceProps);
  - пружины — витые: гладкая винтовая направляющая (сплайн через точки,
    UF CreateSplineThruPts) + трубчатая вытяжка (Tube), навивка рыскающих
    пружин в разные стороны (аналог 710/720 патента); подшипники — два
    кольца; крепёж (BUILD_FASTENERS=True) и датчики упрощённо;
  - площадки 1200: PAD_MODE='vault' — пересечение двух выдавливаний (точные
    профили R6/R20 в осевых сечениях), 'flat' — плоские 16x6x3,1.
"""

import math
import os

import NXOpen
import NXOpen.UF
import NXOpen.Features
import NXOpen.GeometricUtilities

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PART_NAME = "IMRUV_node.prt"
PAD_MODE = "vault"          # 'vault' | 'flat'
BUILD_FASTENERS = True

# ---------------------------------------------------------------- размеры (geom.py)
FL = dict(L=160.0, W=150.0, T=10.0, HOLE_D=26.0, BX=140.0, BY=130.0, BD=6.6)
HOUS = dict(L=150.0, W=130.0, Z0=10.0, Z1=131.0, WALL=2.0, BOT=6.0)
COVER = dict(Z0=131.0, Z1=136.0, OPEN_D=90.0, BOSS_XY=43.0, BOSS_D=18.0, SCREW_Z=121.0, TAP_D=3.5)
CUP = dict(D_OUT=46.0, D_IN=39.0, Z0=10.0, SEAT=20.0, TOP=48.6, FL_D=60.0, FL_T=4.0, BOT=4.0)
BUSH = dict(D=28.0, D_IN=18.0, Z0=12.0, Z1=28.0, FL_D=26.0, FL_H=2.0)
PLUN = dict(D=18.0, D_IN=10.0, Z0=-6.0, Z_FL=66.9, FL_T=4.0, FL_D=46.0, HUB_D=60.0,
            ARM_R0=28.0, ARM_R1=36.2, ARM_W=12.0, Z_PAD=77.0,
            GR_B=4.0, GR_H=2.5, GR_Z0=10.0, GR_Z1=49.0, SOCKET_D=20.0, SOCKET_Z=74.0)
PAD = dict(R=32.4, LEN=16.0, WID=6.0, H=3.1, RR=6.0, RT=20.0, ANG=45.0, Z=73.9)
PLATE = dict(D=84.0, Z0=80.0, Z1=97.0, BORE=50.0)
RING = dict(D=84.0, D_IN=56.0, Z=77.0, T=3.0)
SPR_OUT = dict(D=34.0, W=3.2, Z=20.0, L=49.0, N=6.3)
SPR_IN = dict(D=24.0, W=2.2, Z=20.0, L=41.0, N=6.5)
FRAME = dict(A=55.0, WIN_X=94.0, WIN_Y=86.0, Z0=81.0, Z1=103.0, ST_X=8.0, ST_Y=12.0)
TRUNN = dict(D=8.0, L=19.5)
H520 = dict(D=44.0, Z0=81.0, Z1=109.0, FL_D=84.0, FL_Z0=97.0, FL_Z1=100.0, BORE=37.0)
SHAFT = dict(D=20.0, D2=11.0, Z0=81.5, Z1=109.0, Z2=149.0, Z3=175.0, BORE=8.0)
YAW = dict(NECK_D=11.0, DOG_FL_Z=(112.0, 118.0), DOG_D=22.0, FOOT_Z=(109.0, 112.0),
           FOOT_D=44.0, CHEEK_Y=(8.5, 11.5), CHEEK_Z=(112.0, 120.0), CHEEK_X=11.0,
           # горизонтальные пружины кручения СБОКУ от корпуса (вид сверху FIG. 7):
           # оси пружин вдоль Y, пружины между корпусом опоры и рамой (y = 30..42)
           SPR_MEAN_R=6.0, SPR_DW=2.0, SPR_N=4.6, SPR_LEN=12.0,
           SPR_X=22.5, SPR_Y0=30.0, PIN_D=4.0, PIN_Y0=22.0, PIN_Y1=46.0,
           PIN_Z_A=123.0, PIN_Z_B=135.5,                    # «по часовой» / «против»
           COL_D=12.0, COL_Z=(100.0, 145.0),                # консоль-колонна на фланце 520
           KRK_X=(15.0, 29.5), KRK_Y=(43.0, 47.0), KRK_Z=(103.0, 150.0),  # кронштейн рамы
           LEV_R=2.5, LEV_Y=36.0, LEV_X1=17.0,              # рычаги поводка (стержни Ø5)
           WALL_Y=(6.0, 8.4), WALL_Z=(112.0, 142.0),        # стенка поводка
           STOP_Z=115.0, STOP_AX=10.0, STOP_Y0=16.0, STOP_LEN=4.5)
BRKP = dict(PL_X=(47.0, 55.0), PL_Y=12.0, PL_Z=(103.0, 118.0),
            BAR_X=(28.0, 55.0), BAR_Z=(118.0, 124.0), SCREW_X_TIP=35.4, SCREW_X0=28.0,
            SCREW_Z=121.0, SCREW_D=8.0)
GRIP = dict(STEM_D=28.0, STEM_Z0=149.0, STEM_Z1=157.0, D=36.0, Z0=157.0, Z1=253.0,
            TOP_D=28.0, TOP_Z1=269.0, SOCKET=20.0, SOCK_Z0=149.0, SOCK_Z1=175.0, WALL=3.0)
BRK = dict(PL_W=24.0, PL_T=4.0, OFF=19.5, PL_Z0=178.7, PL_Z1=218.7,
           PAD_L=28.0, PAD_W=24.0, PAD_H=5.0)
BRG608 = dict(OD=22.0, ID=8.0, W=7.0)
BRG61904 = dict(OD=37.0, ID=20.0, W=9.0)

UPD = NXOpen.SmartObject.UpdateOption.WithinModeling
RVF = getattr(NXOpen.SketchViewReorient, "FalseValue")
ULM = NXOpen.Sketch.UpdateLevel.Model
B_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
B_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
B_SUBTRACT = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract
B_INTERSECT = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Intersect
SOLID = NXOpen.GeometricUtilities.FeatureOptions.BodyStyle.Solid

LOG = []


def log(msg):
    LOG.append(str(msg))


def save_log():
    try:
        with open(os.path.join(OUT_DIR, "IMRUV_build.log"), "w", encoding="utf-8") as f:
            f.write("\n".join(LOG) + "\n")
    except Exception:
        pass


def name_feat(feat, name):
    try:
        feat.SetName(name)
    except Exception as e:
        log("  ! имя '%s': %s" % (name, str(e)[:60]))


# ================================================================ низкоуровневые примитивы
def frame_of(zdir):
    """Ортонормированный базис с Z = zdir."""
    zz = tuple(zdir)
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


def new_sketch(wp, origin, zdir):
    """Эскиз на плоскости через начало в origin и нормаль zdir (WCS + фиксированная плоскость)."""
    xx, yy, zz = frame_of(zdir)
    cs = wp.CoordinateSystems.CreateCoordinateSystem(NXOpen.Point3d(*origin),
                                                     matrix_of(xx, yy, zz), False)
    wp.WCS.SetCoordinateSystem(cs)
    skb = wp.Sketches.CreateSketchInPlaceBuilder2(NXOpen.Sketch.Null)
    skb.SketchOrigin = wp.Points.CreatePoint(NXOpen.Point3d(*origin))
    skb.PlaneOption = NXOpen.Sketch.PlaneOption.ExistingPlane
    skb.PlaneReference = wp.Planes.CreateFixedPlane(NXOpen.Point3d(*origin), matrix_of(xx, yy, zz))
    sk = skb.Commit()
    skb.Destroy()
    sk.Activate(RVF)
    return sk


def close_sketch(sk):
    sk.Deactivate(RVF, ULM)


def curve_poly(wp, pts):
    """Ломаная (замкнутая) по 3D-точкам, добавленная в активный эскиз; возвращает кривые."""
    cs = []
    n = len(pts)
    for i in range(n):
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        cs.append(wp.Curves.CreateLine(NXOpen.Point3d(*p1), NXOpen.Point3d(*p2)))
    for c in cs:
        sk_add(c)
    return cs


def sk_add(curve):
    _active_sketch().AddGeometry(curve, NXOpen.Sketch.InferConstraintsOption.InferNoConstraints)


_ACTIVE = [None]


def sk_begin(wp, origin, zdir):
    _ACTIVE[0] = new_sketch(wp, origin, zdir)
    return _ACTIVE[0]


def sk_end():
    if _ACTIVE[0] is not None:
        close_sketch(_ACTIVE[0])
        _ACTIVE[0] = None


def _active_sketch():
    if _ACTIVE[0] is None:
        raise RuntimeError("нет активного эскиза")
    return _ACTIVE[0]


def curve_circle(wp, center, radius, zdir):
    xx, yy, zz = frame_of(zdir)
    c = wp.Curves.CreateArc(NXOpen.Point3d(*center),
                            NXOpen.Vector3d(*xx), NXOpen.Vector3d(*yy),
                            radius, 0.0, 2.0 * math.pi)
    sk_add(c)
    return c


def make_section(wp, curves, help_pt):
    sec = wp.Sections.CreateSection(0.0005, 0.0005, 0.05)
    rule = wp.ScRuleFactory.CreateRuleCurveDumb(list(curves))
    sec.AddToSection([rule], curves[0], NXOpen.NXObject.Null, NXOpen.NXObject.Null,
                     help_pt, NXOpen.Section.Mode.Create, False)
    return sec


def do_extrude(wp, curves, help_pt, origin, zdir, dist, mode, targets=None, name=None,
               reverse=False):
    """Выдавливание готовых кривых по zdir от эскизной плоскости на dist."""
    sec = make_section(wp, curves, help_pt)
    ext = wp.Features.CreateExtrudeBuilder(None)
    ext.Section = sec
    d = tuple(float(v) for v in ((-zdir[0], -zdir[1], -zdir[2]) if reverse else zdir))
    ext.Direction = wp.Directions.CreateDirection(NXOpen.Point3d(*origin),
                                                  NXOpen.Vector3d(d[0], d[1], d[2]), UPD)
    ext.Limits.StartExtend.Value.SetFormula("0")
    ext.Limits.EndExtend.Value.SetFormula("%.6f" % dist)
    ext.BooleanOperation.Type = mode
    if targets is not None:
        ext.BooleanOperation.SetTargetBodies(list(targets))
    ext.FeatureOptions.BodyType = SOLID
    feat = ext.CommitFeature()
    ext.Destroy()
    if name:
        name_feat(feat, name)
    log("  extrude %s dist=%g" % (name or "-", dist))
    return feat


def poly_extrude(wp, pts, zdir, dist, mode, targets=None, name=None, reverse=False):
    """Многоугольник (pts — 3D-точки в плоскости) -> выдавливание."""
    sk_begin(wp, pts[0], zdir)
    cs = curve_poly(wp, pts)
    sk_end()
    return do_extrude(wp, cs, NXOpen.Point3d(*pts[0]), pts[0], zdir, dist, mode, targets,
                      name, reverse)


def circle_extrude(wp, center, radius, zdir, dist, mode, targets=None, name=None):
    sk_begin(wp, center, zdir)
    cs = [curve_circle(wp, center, radius, zdir)]
    sk_end()
    return do_extrude(wp, cs, NXOpen.Point3d(*center), center, zdir, dist, mode, targets, name)


def revolve_xz(wp, profile, z0=0.0, mode=B_CREATE, targets=None, name=None,
               ang0=0.0, ang1=360.0):
    """Тела вращения вокруг вертикальной оси (0,0,z0); profile — точки (x, z) плоскости XZ."""
    pts3d = [(p[0], 0.0, p[1]) for p in profile]
    sk_begin(wp, (0.0, 0.0, 0.0), (0.0, 1.0, 0.0))
    curves = curve_poly(wp, pts3d)
    sk_end()
    sec = make_section(wp, curves, NXOpen.Point3d(*pts3d[0]))
    rev = wp.Features.CreateRevolveBuilder(NXOpen.Features.Feature.Null)
    rev.Axis = wp.Axes.CreateAxis(wp.Points.CreatePoint(NXOpen.Point3d(0.0, 0.0, z0)),
                                  wp.Directions.CreateDirection(NXOpen.Point3d(0.0, 0.0, z0),
                                                                NXOpen.Vector3d(0.0, 0.0, 1.0), UPD), UPD)
    rev.Section = sec
    rev.Limits.StartExtend.Value.SetFormula("%.6f" % ang0)
    rev.Limits.EndExtend.Value.SetFormula("%.6f" % ang1)
    rev.Tolerance = 0.0005
    rev.BooleanOperation.Type = mode
    if targets is not None:
        rev.BooleanOperation.SetTargetBodies(list(targets))
    feat = rev.CommitFeature()
    rev.Destroy()
    if name:
        name_feat(feat, name)
    log("  revolve %s (%d тчк)" % (name or "-", len(profile)))
    return feat


def revolve_gen(wp, profile, plane_origin, plane_zdir, axis_origin, axis_dir,
                mode=B_CREATE, targets=None, name=None):
    """Вращение профиля (точки 2D в плоскости с нормалью plane_zdir) вокруг
    оси axis_dir через axis_origin. Локальные оси плоскости: X-лок — проекция
    мировой X (или Y), Y-лок — вторая ось плоскости."""
    xx, yy, zz = frame_of(plane_zdir)
    pts3d = [tuple(plane_origin[k] + p[0] * xx[k] + p[1] * yy[k] for k in range(3)) for p in profile]
    sk_begin(wp, plane_origin, plane_zdir)
    curves = curve_poly(wp, pts3d)
    sk_end()
    sec = make_section(wp, curves, NXOpen.Point3d(*pts3d[0]))
    rev = wp.Features.CreateRevolveBuilder(NXOpen.Features.Feature.Null)
    rev.Axis = wp.Axes.CreateAxis(wp.Points.CreatePoint(NXOpen.Point3d(*axis_origin)),
                                  wp.Directions.CreateDirection(NXOpen.Point3d(*axis_origin),
                                                                NXOpen.Vector3d(axis_dir[0], axis_dir[1], axis_dir[2]), UPD), UPD)
    rev.Section = sec
    rev.Limits.StartExtend.Value.SetFormula("0")
    rev.Limits.EndExtend.Value.SetFormula("360")
    rev.Tolerance = 0.0005
    rev.BooleanOperation.Type = mode
    if targets is not None:
        rev.BooleanOperation.SetTargetBodies(list(targets))
    feat = rev.CommitFeature()
    rev.Destroy()
    if name:
        name_feat(feat, name)
    log("  revolve_gen %s" % (name or "-"))
    return feat


def body_of(feat):
    return feat.GetBodies()[0]


# ================================================================ поиск граней (по геометрии)
def face_type(f):
    v = f.SolidFaceType
    try:
        return int(getattr(v, "value", v))
    except Exception:
        return int(v)


def face_data(f):
    """(тип, точка, нормаль): UF только ЧИТАЕТ геометрию поверхности."""
    uf = NXOpen.UF.UFSession.GetUFSession()
    res = uf.Modeling.AskFaceProps(f.Tag, [0.5, 0.5])
    p = res[0]
    n = res[5]
    ln = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) or 1.0
    return face_type(f), (p[0], p[1], p[2]), (n[0] / ln, n[1] / ln, n[2] / ln)


def find_planar_face(body, normal, offset, tol=0.05):
    """Плоская грань: dot(нормаль_грани, нормаль_заданная) = +-1, dot(n, точка) = offset."""
    for f in body.GetFaces():
        if face_type(f) != 1:
            continue
        _, p, n = face_data(f)
        if abs(sum(a * b for a, b in zip(n, normal))) < 1.0 - 1e-3:
            continue
        off = sum(a * b for a, b in zip(n, p))
        if abs(off - offset) < tol:
            return f
    return None


def find_cyl_face(body, radius, axis=(0.0, 0.0, 1.0), axis_pt=(0.0, 0.0, 0.0), tol=0.05):
    """Цилиндрическая грань радиуса radius с осью axis через axis_pt."""
    for f in body.GetFaces():
        if face_type(f) != 2:
            continue
        _, p, n = face_data(f)
        d = (p[0] - axis_pt[0], p[1] - axis_pt[1], p[2] - axis_pt[2])
        dn = sum(a * b for a, b in zip(d, axis))
        q = (d[0] - dn * axis[0], d[1] - dn * axis[1], d[2] - dn * axis[2])
        if abs(math.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2) - radius) < tol:
            return f
    return None


# ================================================================ детали узла
def part_flange(wp):
    """2 Фланец 160x150x10: центральное Ø26, 4 отв. Ø6,6 (140x130), z=0..10 (АК6)."""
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
    f = do_extrude(wp, cs, NXOpen.Point3d(*pts[0]), pts[0], (0, 0, 1), FL["T"], B_CREATE,
                   name="2_Flants")
    log("  фланец: грань низ найдена: %s" % (find_planar_face(body_of(f), (0, 0, -1), 0.0) is not None))
    return f


def part_housing(wp):
    """1 Корпус 330: короб 150x130, стенка 2, дно 6, z=10..131 (сварной АМг6)."""
    L, W, z0, z1, t, bot = HOUS["L"], HOUS["W"], HOUS["Z0"], HOUS["Z1"], HOUS["WALL"], HOUS["BOT"]
    a = L / 2
    b = W / 2
    f = poly_extrude(wp, [(-a, -b, z0), (a, -b, z0), (a, b, z0), (-a, b, z0)],
                     (0, 0, 1), z1 - z0, B_CREATE, name="1_Korpus_330")
    body = body_of(f)
    poly_extrude(wp, [(-(a - t), -(b - t), z0 + bot), (a - t, -(b - t), z0 + bot),
                      (a - t, b - t, z0 + bot), (-(a - t), b - t, z0 + bot)],
                 (0, 0, 1), z1 - z0 - bot, B_SUBTRACT, [body], name="1_polost")
    # окно под разъём X(-85..-75, y +-12)
    poly_extrude(wp, [(-a - 1, -12.0, z0 + 20.0), (-a + 2.5, -12.0, z0 + 20.0),
                      (-a + 2.5, 12.0, z0 + 20.0), (-a - 1, 12.0, z0 + 20.0)],
                 (0, 0, 1), 40.0, B_SUBTRACT, [body], name="1_okno_razem")
    return f


def part_cover(wp):
    """3 Крышка 150x130x5 (z=131..136): отверстие Ø90, 4 бобышки Ø18 (±43; ±43)
    с отверстиями под М8x1 (Ø3,5 сквозь до z=121)."""
    L, W = HOUS["L"], HOUS["W"]
    z0, z1 = COVER["Z0"], COVER["Z1"]
    h = z1 - z0
    f = poly_extrude(wp, [(-L / 2, -W / 2, z0), (L / 2, -W / 2, z0), (L / 2, W / 2, z0),
                          (-L / 2, W / 2, z0)], (0, 0, 1), h, B_CREATE, name="3_Kryshka")
    body = body_of(f)
    circle_extrude(wp, (0.0, 0.0, z0), COVER["OPEN_D"] / 2, (0, 0, 1), h, B_SUBTRACT, [body],
                   name="3_otv90")
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx, by = sx * COVER["BOSS_XY"], sy * COVER["BOSS_XY"]
            circle_extrude(wp, (bx, by, z0), COVER["BOSS_D"] / 2, (0, 0, 1), h, B_UNITE, [body],
                           name="3_bob_%d%d" % (sx, sy))
            # резьбовое отверстие М8x1: свёрлится сверху до z=121 (сквозь крышку и бобышку вниз)
            circle_extrude(wp, (bx, by, z1), COVER["TAP_D"] / 2, (0.0, 0.0, -1.0), z1 - COVER["SCREW_Z"],
                           B_SUBTRACT, [body], name="3_M8_%d%d" % (sx, sy))
    return f


def part_cup(wp):
    """4 Стакан пружин опорный: Ø46, сиденье z=20, фланец Ø60x4, стенка до z=48,6, дно 4."""
    r, ri = CUP["D_OUT"] / 2, CUP["D_IN"] / 2
    z0 = CUP["Z0"]
    prof = [(0.0, z0), (r, z0), (r, CUP["SEAT"]), (CUP["FL_D"] / 2, CUP["SEAT"]),
            (CUP["FL_D"] / 2, CUP["SEAT"] + CUP["FL_T"]), (r, CUP["SEAT"] + CUP["FL_T"]),
            (r, CUP["TOP"]), (ri, CUP["TOP"]), (ri, z0 + CUP["BOT"]), (0.0, z0 + CUP["BOT"])]
    return revolve_xz(wp, prof, name="4_Stakan")


def part_bush(wp):
    """5 Втулка направляющая: Ø28/Ø18H7, z=12..28, фланец Ø26x2 снизу, 2 паза 4H9x2 (ось Y)."""
    r, ri = BUSH["D"] / 2, BUSH["D_IN"] / 2
    prof = [(ri, BUSH["Z0"]), (BUSH["FL_D"] / 2, BUSH["Z0"]),
            (BUSH["FL_D"] / 2, BUSH["Z0"] + BUSH["FL_H"]), (r, BUSH["Z0"] + BUSH["FL_H"]),
            (r, BUSH["Z1"]), (ri, BUSH["Z1"]), (ri, BUSH["Z0"])]
    f = revolve_xz(wp, prof, name="5_Vtulka")
    body = body_of(f)
    for sy in (-1, 1):
        d = (0.0, -float(sy), 0.0)          # резать внутрь втулки от плоскости y = sy*14
        poly_extrude(wp, [(-2.0, sy * 14.0, BUSH["Z0"] - 1), (2.0, sy * 14.0, BUSH["Z0"] - 1),
                          (2.0, sy * 14.0, BUSH["Z1"] + 1), (-2.0, sy * 14.0, BUSH["Z1"] + 1)],
                     d, 14.0, B_SUBTRACT, [body], name="5_paz_%d" % sy)
    return f


def part_keys(wp):
    """6 Шпонки 4x4x16 ГОСТ 24071-97, 2 шт. по оси Y (во втулке z=12..28)."""
    out = []
    for sy in (-1, 1):
        d = (0.0, -float(sy), 0.0)
        out.append(poly_extrude(wp, [(-2.0, sy * 6.0, 12.0), (2.0, sy * 6.0, 12.0),
                                     (2.0, sy * 6.0, 28.0), (-2.0, sy * 6.0, 28.0)],
                                d, 16.0, B_CREATE, name="6_Shponka_%d" % sy))
    return out


def part_plunger(wp):
    """7 Плунжер 562: ствол Ø18/Ø10 (z=-6..66,9), фланец Ø46x4, ступица Ø60,
    гнездо Ø20 (z=74..77), пазы 4H9x2,5 z=10..49 (ось Y)."""
    r, ri = PLUN["D"] / 2, PLUN["D_IN"] / 2
    prof = [(0.0, PLUN["Z0"]), (r, PLUN["Z0"]), (r, PLUN["Z_FL"]),
            (PLUN["FL_D"] / 2, PLUN["Z_FL"]), (PLUN["FL_D"] / 2, PLUN["Z_FL"] + PLUN["FL_T"]),
            (PLUN["HUB_D"] / 2, PLUN["Z_FL"] + PLUN["FL_T"]),
            (PLUN["HUB_D"] / 2, 73.9), (0.0, 73.9), (0.0, PLUN["Z0"])]
    f = revolve_xz(wp, prof, name="7_Plunzher_562")
    body = body_of(f)
    circle_extrude(wp, (0.0, 0.0, PLUN["Z0"]), ri, (0, 0, 1), PLUN["Z_FL"] - PLUN["Z0"],
                   B_SUBTRACT, [body], name="7_otv10")
    for sy in (-1, 1):
        d = (0.0, -float(sy), 0.0)
        poly_extrude(wp, [(-PLUN["GR_B"] / 2, sy * 8.0, PLUN["GR_Z0"]),
                          (PLUN["GR_B"] / 2, sy * 8.0, PLUN["GR_Z0"]),
                          (PLUN["GR_B"] / 2, sy * 8.0, PLUN["GR_Z1"]),
                          (-PLUN["GR_B"] / 2, sy * 8.0, PLUN["GR_Z1"])],
                     d, PLUN["GR_H"], B_SUBTRACT, [body], name="7_paz_%d" % sy)
    return f


def part_arms_pads(wp):
    """Пластина 570 (4 плеча 12 мм) + площадки 1200.
    vault: плечо-«заглушка» + два выдавливания профиля и INTERSECT."""
    feats = []
    body_pl = body_of(_LAST_PLUNGER[0])
    # плечи пластины (z = 73,9..77): от R28 до R36,2, ширина 12
    for k in range(4):
        a = math.radians(PAD["ANG"] + 90.0 * k)
        ca, sa = math.cos(a), math.sin(a)
        nx, ny = -sa, ca
        w = PLUN["ARM_W"] / 2
        x1, y1 = PLUN["ARM_R0"] * ca, PLUN["ARM_R0"] * sa
        x2, y2 = PLUN["ARM_R1"] * ca, PLUN["ARM_R1"] * sa
        pts = [(x1 + nx * w, y1 + ny * w, PLUN["Z_PAD"] - 3.1),
               (x2 + nx * w, y2 + ny * w, PLUN["Z_PAD"] - 3.1),
               (x2 - nx * w, y2 - ny * w, PLUN["Z_PAD"] - 3.1),
               (x1 - nx * w, y1 - ny * w, PLUN["Z_PAD"] - 3.1)]
        feats.append(poly_extrude(wp, pts, (0.0, 0.0, 1.0), 3.1, B_UNITE, [body_pl],
                                  name="570_plecho_%d" % (k + 1)))
    # площадки 1200
    h = PAD["H"]
    r_rad = (PAD["LEN"] / 2) ** 2 / (2.0 * h) + h / 2.0        # радиус свода по длине 16
    r_tan = (PAD["WID"] / 2) ** 2 / (2.0 * h) + h / 2.0        # радиус свода по ширине 6
    for k in range(4):
        a = math.radians(PAD["ANG"] + 90.0 * k)
        ca, sa = math.cos(a), math.sin(a)
        cx, cy = PAD["R"] * ca, PAD["R"] * sa
        nx, ny = -sa, ca
        if PAD_MODE == "flat":
            l2, w2 = PAD["LEN"] / 2, PAD["WID"] / 2
            pts = [(cx + ca * l2 + nx * w2, cy + sa * l2 + ny * w2, PAD["Z"]),
                   (cx - ca * l2 + nx * w2, cy - sa * l2 + ny * w2, PAD["Z"]),
                   (cx - ca * l2 - nx * w2, cy - sa * l2 - ny * w2, PAD["Z"]),
                   (cx + ca * l2 - nx * w2, cy + sa * l2 - ny * w2, PAD["Z"])]
            feats.append(poly_extrude(wp, pts, (0, 0, 1), h, B_CREATE,
                                      name="1200_ploshchadka_%d" % (k + 1)))
        else:
            # свод R6 (радиальный профиль) x свод R20 (тангенциальный профиль) -> Intersect
            half_l = PAD["LEN"] / 2
            n = 24
            pts_r = [(cx + ca * (-half_l) + nx * (PAD["WID"] / 2),
                      cy + sa * (-half_l) + ny * (PAD["WID"] / 2), PAD["Z"])]
            for i in range(n + 1):
                t = -half_l + PAD["LEN"] * i / n
                ztop = h - (r_rad - math.sqrt(max(r_rad ** 2 - t ** 2, 0.0)))
                pts_r.append((cx + ca * t + nx * (PAD["WID"] / 2),
                              cy + sa * t + ny * (PAD["WID"] / 2), PAD["Z"] + ztop))
            pts_r.append((cx + ca * half_l + nx * (PAD["WID"] / 2),
                          cy + sa * half_l + ny * (PAD["WID"] / 2), PAD["Z"]))
            pts_r.append((cx + ca * (-half_l) + nx * (PAD["WID"] / 2),
                          cy + sa * (-half_l) + ny * (PAD["WID"] / 2), PAD["Z"]))
            f1 = poly_extrude(wp, pts_r, (-nx, -ny, 0.0), PAD["WID"], B_CREATE,
                              name="1200_%d_R6" % (k + 1))
            half_w = PAD["WID"] / 2
            pts_t = [(cx - ca * half_l + nx * (-half_w), cy - sa * half_l + ny * (-half_w), PAD["Z"])]
            for i in range(n + 1):
                t = -half_w + PAD["WID"] * i / n
                ztop = h - (r_tan - math.sqrt(max(r_tan ** 2 - t ** 2, 0.0)))
                pts_t.append((cx - ca * half_l + nx * t, cy - sa * half_l + ny * t, PAD["Z"] + ztop))
            pts_t.append((cx - ca * half_l + nx * half_w, cy - sa * half_l + ny * half_w, PAD["Z"]))
            pts_t.append((cx - ca * half_l + nx * (-half_w), cy - sa * half_l + ny * (-half_w), PAD["Z"]))
            f2 = poly_extrude(wp, pts_t, (ca, sa, 0.0), PAD["LEN"], B_CREATE,
                              name="1200_%d_R20" % (k + 1))
            # пересечение двух тел
            it = intersect_bodies(wp, body_of(f1), body_of(f2), "1200_ploshchadka_%d" % (k + 1))
            feats.append(it)
    return feats


def intersect_bodies(wp, b1, b2, name):
    """Intersect двух тел через BooleanBuilder (коллекторы целевого и инструментального тел)."""
    bb = wp.Features.CreateBooleanBuilderUsingCollector(NXOpen.Features.BooleanFeature.Null)
    try:
        bb.Operation = NXOpen.Features.Feature.BooleanType.Intersect
        col_t = wp.ScCollectors.CreateCollector()
        col_t.AddRules([wp.ScRuleFactory.CreateRuleBodyDumb([b1], False)])
        bb.TargetBodyCollector = col_t
        col_l = wp.ScCollectors.CreateCollector()
        col_l.AddRules([wp.ScRuleFactory.CreateRuleBodyDumb([b2], False)])
        bb.ToolBodyCollector = col_l
        feat = bb.CommitFeature()
        bb.Destroy()
        name_feat(feat, name)
        log("  intersect %s ok" % name)
        return feat
    except Exception as e:
        try:
            bb.Destroy()
        except Exception:
            pass
        log("  ! intersect %s: %s" % (name, str(e)[:90]))
        return None


_LAST_PLUNGER = [None]


def part_plate540(wp):
    """8 Плита 540: Ø84, z=80..97, отв. Ø50."""
    prof = [(PLATE["BORE"] / 2, PLATE["Z0"]), (PLATE["D"] / 2, PLATE["Z0"]),
            (PLATE["D"] / 2, PLATE["Z1"]), (PLATE["BORE"] / 2, PLATE["Z1"]),
            (PLATE["BORE"] / 2, PLATE["Z0"])]
    return revolve_xz(wp, prof, name="8_Plita_540")


def part_ring(wp):
    """9 Кольцо беговое Ø84/Ø56x3, z=77..80 (ШХ15)."""
    prof = [(RING["D_IN"] / 2, RING["Z"]), (RING["D"] / 2, RING["Z"]),
            (RING["D"] / 2, RING["Z"] + RING["T"]), (RING["D_IN"] / 2, RING["Z"] + RING["T"]),
            (RING["D_IN"] / 2, RING["Z"])]
    return revolve_xz(wp, prof, name="9_Koltso")


def helix_spline_tube(wp, name, ox, oy, oz, xx, yy, zz, mean_r, wire_d, n_coils,
                      pitch=None, hand=1, seg=36, length=None):
    """Витая пружина: гладкая винтовая направляющая (сплайн через точки, UF
    CreateSplineThruPts) + трубчатая вытяжка wire_d (Tube). Ось = zz с началом
    в (ox, oy, oz); радиальный базис - xx/yy. Задаётся шагом pitch или длиной length."""
    if not pitch:
        pitch = length / float(n_coils)
    pts = []
    n = int(round(n_coils * seg))
    for i in range(n + 1):
        t = i / float(seg)
        a = 2.0 * math.pi * t * hand
        rv = (mean_r * math.cos(a), mean_r * math.sin(a))
        h = pitch * t
        o = (ox, oy, oz)
        pts.append(tuple(o[k] + rv[0] * xx[k] + rv[1] * yy[k] + h * zz[k] for k in range(3)))
    uf = NXOpen.UF.UFSession.GetUFSession()
    arr = []
    params = []
    total = 0.0
    m = len(pts)
    for i in range(m):
        if i < m - 1:
            dv = [pts[i + 1][k] - pts[i][k] for k in range(3)]
        else:
            dv = [pts[i][k] - pts[i - 1][k] for k in range(3)]
        p = uf.Curve.PtSlopeCrvatr()
        p.Point = list(pts[i])
        p.Slope = dv
        p.Crvatr = [0.0, 0.0, 0.0]
        p.SlopeType = 1
        p.CrvatrType = 1
        arr.append(p)
        if i > 0:
            total += math.sqrt(dv[0] ** 2 + dv[1] ** 2 + dv[2] ** 2)
        params.append(total)
    res = uf.Curve.CreateSplineThruPts(3, 0, m, arr, params, m)
    tag = res[0] if isinstance(res, (tuple, list)) else res
    sp = NXOpen.TaggedObjectManager.GetTaggedObject(tag)
    tb = wp.Features.CreateTubeBuilder(NXOpen.Features.Feature.Null)
    sec = tb.PathSection
    rule = wp.ScRuleFactory.CreateRuleCurveDumb([sp])
    sec.AddToSection([rule], sp, NXOpen.NXObject.Null, NXOpen.NXObject.Null,
                     NXOpen.Point3d(*pts[0]), NXOpen.Section.Mode.Create, False)
    tb.OuterDiameter.Value = wire_d
    tb.InnerDiameter.Value = 0.0
    tb.Tolerance = 0.001
    tb.BooleanOption.Type = B_CREATE
    feat = tb.CommitFeature()
    tb.Destroy()
    name_feat(feat, name)
    log("  spring %s: D=%.1f wire=%.1f, %.1f витка, %d сегм." %
        (name, 2.0 * mean_r + wire_d, wire_d, n_coils, n))
    return feat


def part_spring(wp, spec, name):
    """Пружина сжатия пакета под плунжером: витая (геликоида + Tube)."""
    return helix_spline_tube(wp, name, 0.0, 0.0, spec["Z"], (1.0, 0.0, 0.0), (0.0, 1.0, 0.0),
                             (0.0, 0.0, 1.0), (spec["D"] - spec["W"]) / 2.0, spec["W"],
                             spec["N"], length=spec["L"])


def part_frame(wp):
    """12 Рама кардана 610: 110x110x22, окно 94x86, стойки под цапфы по X и Y."""
    A = FRAME["A"]
    z0, z1 = FRAME["Z0"], FRAME["Z1"]
    f = poly_extrude(wp, [(-A, -A, z0), (A, -A, z0), (A, A, z0), (-A, A, z0)],
                     (0, 0, 1), z1 - z0, B_CREATE, name="12_Rama_610")
    body = body_of(f)
    wx, wy = FRAME["WIN_X"] / 2, FRAME["WIN_Y"] / 2
    poly_extrude(wp, [(-wx, -wy, z0), (wx, -wy, z0), (wx, wy, z0), (-wx, wy, z0)],
                 (0, 0, 1), z1 - z0, B_SUBTRACT, [body], name="12_okno")
    return f


def part_trunnions(wp):
    """13 Цапфы Ø8k6x19,5 (4 шт.): вдоль осей X и Y от боковин рамы к корпусу опоры."""
    out = []
    ends = [((FRAME["WIN_X"] / 2 + FRAME["ST_X"] / 2), 0.0, (1.0, 0.0, 0.0)),
            (-(FRAME["WIN_X"] / 2 + FRAME["ST_X"] / 2), 0.0, (-1.0, 0.0, 0.0)),
            (0.0, (FRAME["WIN_Y"] / 2 + FRAME["ST_Y"] / 2), (0.0, 1.0, 0.0)),
            (0.0, -(FRAME["WIN_Y"] / 2 + FRAME["ST_Y"] / 2), (0.0, -1.0, 0.0))]
    for (x, y, d) in ends:
        zc = 95.0                      # ось кардана (геом.: центр z=95)
        sk_begin(wp, (x, y, zc), d)
        c = curve_circle(wp, (x, y, zc), TRUNN["D"] / 2, d)
        sk_end()
        out.append(do_extrude(wp, [c], NXOpen.Point3d(x, y, zc), (x, y, zc), d,
                              TRUNN["L"], B_CREATE, name="13_Tsapfa"))
    return out


def part_h520(wp):
    """14 Корпус опоры 520: Ø44/Ø37x28 (z=81..109) + фланец Ø84x3 (z=97..100)."""
    prof = [(H520["BORE"] / 2, H520["Z0"]), (H520["D"] / 2, H520["Z0"]),
            (H520["D"] / 2, H520["FL_Z0"]), (H520["FL_D"] / 2, H520["FL_Z0"]),
            (H520["FL_D"] / 2, H520["FL_Z1"]), (H520["D"] / 2, H520["FL_Z1"]),
            (H520["D"] / 2, H520["Z1"]), (H520["BORE"] / 2, H520["Z1"]),
            (H520["BORE"] / 2, H520["Z0"])]
    return revolve_xz(wp, prof, name="14_Korpus_opory_520")


def part_shaft(wp):
    """15 Вал 320: Ø20k6 (81,5..109), Ø11h9 (109..149), Ø20k6 (149..175), канал Ø8."""
    prof = [(SHAFT["BORE"] / 2, SHAFT["Z0"]), (SHAFT["D"] / 2, SHAFT["Z0"]),
            (SHAFT["D"] / 2, SHAFT["Z1"]), (SHAFT["D2"] / 2, SHAFT["Z1"]),
            (SHAFT["D2"] / 2, SHAFT["Z2"]), (SHAFT["D"] / 2, SHAFT["Z2"]),
            (SHAFT["D"] / 2, SHAFT["Z3"]), (SHAFT["BORE"] / 2, SHAFT["Z3"]),
            (SHAFT["BORE"] / 2, SHAFT["Z0"])]
    return revolve_xz(wp, prof, name="15_Val_320")


def part_grip(wp):
    """24 Рукоятка со стволом (упрощённо без наклона 12°): ствол Ø28 (149..157),
    тело Ø36 (157..253), торец Ø28 (253..269), гнездо Ø20 (149..175)."""
    prof = [(GRIP["SOCKET"] / 2, GRIP["STEM_Z0"]), (GRIP["STEM_D"] / 2, GRIP["STEM_Z0"]),
            (GRIP["STEM_D"] / 2, GRIP["STEM_Z1"]), (GRIP["D"] / 2, GRIP["Z0"]),
            (GRIP["D"] / 2, GRIP["Z1"]), (GRIP["TOP_D"] / 2, GRIP["TOP_Z1"]),
            (0.0, GRIP["TOP_Z1"]), (0.0, GRIP["STEM_Z0"])]
    f = revolve_xz(wp, prof, name="24_Rukoyatka")
    body = body_of(f)
    circle_extrude(wp, (0.0, 0.0, GRIP["STEM_Z0"]), GRIP["SOCKET"] / 2, (0, 0, 1),
                   GRIP["SOCK_Z1"] - GRIP["SOCK_Z0"], B_SUBTRACT, [body], name="24_gnezdo20")
    return f


def part_bracket(wp):
    """25 Скоба общего шага: пластина 24x40x4 (y = 19,5..23,5, z = 178,7..218,7),
    подушечка 24x28x5 сверху."""
    off = BRK["OFF"]
    f = poly_extrude(wp, [(BRK["PL_W"] / 2, off, BRK["PL_Z0"]),
                          (-BRK["PL_W"] / 2, off, BRK["PL_Z0"]),
                          (-BRK["PL_W"] / 2, off, BRK["PL_Z1"]),
                          (BRK["PL_W"] / 2, off, BRK["PL_Z1"])],
                     (0, 1, 0), BRK["PL_T"], B_CREATE, name="25_Skoba")
    poly_extrude(wp, [(BRK["PAD_W"] / 2, off + BRK["PL_T"], BRK["PL_Z1"] - BRK["PAD_L"] / 2 - 6.0),
                      (-BRK["PAD_W"] / 2, off + BRK["PL_T"], BRK["PL_Z1"] - BRK["PAD_L"] / 2 - 6.0),
                      (-BRK["PAD_W"] / 2, off + BRK["PL_T"], BRK["PL_Z1"] + BRK["PAD_L"] / 2 - 6.0),
                      (BRK["PAD_W"] / 2, off + BRK["PL_T"], BRK["PL_Z1"] + BRK["PAD_L"] / 2 - 6.0)],
                 (0, 1, 0), BRK["PAD_H"], B_CREATE, name="29_Podushechka")
    return f


def part_bearing(wp, z0, spec, name):
    """Подшипник 61904 на валу (вертикальная ось Z, посадка z0..z0+W)."""
    mid = (spec["OD"] / 2 + spec["ID"] / 2) / 2.0
    prof_o = [(mid + 1.0, z0), (spec["OD"] / 2, z0), (spec["OD"] / 2, z0 + spec["W"]),
              (mid + 1.0, z0 + spec["W"]), (mid + 1.0, z0)]
    prof_i = [(spec["ID"] / 2, z0), (mid - 1.0, z0), (mid - 1.0, z0 + spec["W"]),
              (spec["ID"] / 2, z0 + spec["W"]), (spec["ID"] / 2, z0)]
    f1 = revolve_xz(wp, prof_o, name=name + "_naruzh")
    f2 = revolve_xz(wp, prof_i, name=name + "_vnutr")
    return f1, f2


def part_bearing_h(wp, center, axis_dir, spec, name):
    """Подшипник 608 на горизонтальной цапфе (ось axis_dir через center)."""
    mid = (spec["OD"] / 2 + spec["ID"] / 2) / 2.0
    a0 = -spec["W"] / 2

    # локальные координаты профиля: (вдоль оси цапфы, радиально) — плоскости
    # XZ и YZ отображают локальный X на ось цапфы (мировые X/Y), локальный Y — на радиальное Z
    def prof(r0, r1):
        return [(a0, r0), (a0, r1), (a0 + spec["W"], r1), (a0 + spec["W"], r0), (a0, r0)]

    if abs(axis_dir[0]) > 0.5:
        plane_zdir = (0.0, 1.0, 0.0)      # плоскость XZ
    else:
        plane_zdir = (1.0, 0.0, 0.0)      # плоскость YZ
    plane_origin = (center[0], center[1], center[2])
    f1 = revolve_gen(wp, prof(mid + 1.0, spec["OD"] / 2), plane_origin, plane_zdir,
                     center, axis_dir, name=name + "_naruzh")
    f2 = revolve_gen(wp, prof(spec["ID"] / 2, mid - 1.0), plane_origin, plane_zdir,
                     center, axis_dir, name=name + "_vnutr")
    return f1, f2


def part_yaw_unit(wp):
    """Узел рыскания (FIG. 7 патента, вид сверху): две ГОРИЗОНТАЛЬНЫЕ пружины
    кручения СБОКУ от корпуса опоры 520 (y = 30..42, между корпусом и рамой 610),
    оси пружин вдоль поперечной оси Y:
      - нижняя (z = 123) - «по часовой стрелке»,
      - верхняя (z = 135,5) - «против часовой» (навивка в противоположную сторону).
    Пины Ø4 опёрты: изнутри - консоль-колонна Ø12 на фланце корпуса опоры,
    снаружи - кронштейн на стенке рамы 610. Поводок 16 (фланец Ø22x6 на шейке
    вала Ø11) несёт стенку и два рычага-стержня Ø5 вдоль X до пружин; ноги
    пружин: одна - в кронштейн рамы (неподвижное звено), другая - к торцу
    рычага (вращающееся звено). Ход ±15 град ограничен упорными винтами 34
    М4x0,5 в коротких щеках у фланца (торцы y = ±11,5)."""
    feats = []
    # ---- поводок 16: фланец Ø22x6 + стенка + два рычага-стержня Ø5 (вдоль X)
    prof = [(YAW["NECK_D"] / 2, YAW["DOG_FL_Z"][0]), (YAW["DOG_D"] / 2, YAW["DOG_FL_Z"][0]),
            (YAW["DOG_D"] / 2, YAW["DOG_FL_Z"][1]), (YAW["NECK_D"] / 2, YAW["DOG_FL_Z"][1]),
            (YAW["NECK_D"] / 2, YAW["DOG_FL_Z"][0])]
    feats.append(revolve_xz(wp, prof, name="16_Povodok_flanets"))
    b = body_of(feats[-1])
    feats.append(poly_extrude(wp, [(-1.5, YAW["WALL_Y"][0], YAW["WALL_Z"][0]),
                                   (1.5, YAW["WALL_Y"][0], YAW["WALL_Z"][0]),
                                   (1.5, YAW["WALL_Y"][0], YAW["WALL_Z"][1]),
                                   (-1.5, YAW["WALL_Y"][0], YAW["WALL_Z"][1])],
                              (0.0, 1.0, 0.0), YAW["WALL_Y"][1] - YAW["WALL_Y"][0],
                              B_UNITE, [b], name="16_stenka"))
    for (zp, nm) in ((YAW["PIN_Z_A"], "16_rychag_A_nizh"), (YAW["PIN_Z_B"], "16_rychag_B_verkh")):
        sk_begin(wp, (0.0, YAW["LEV_Y"], zp), (1.0, 0.0, 0.0))
        c = curve_circle(wp, (0.0, YAW["LEV_Y"], zp), YAW["LEV_R"], (1.0, 0.0, 0.0))
        sk_end()
        feats.append(do_extrude(wp, [c], NXOpen.Point3d(0.0, YAW["LEV_Y"], zp),
                                (0.0, YAW["LEV_Y"], zp), (1.0, 0.0, 0.0), YAW["LEV_X1"],
                                B_UNITE, [b], name=nm))
    # ---- стойка 17: основание Ø44x3 + короткие щёки под упорные винты
    prof = [(YAW["NECK_D"] / 2, YAW["FOOT_Z"][0]), (YAW["FOOT_D"] / 2, YAW["FOOT_Z"][0]),
            (YAW["FOOT_D"] / 2, YAW["FOOT_Z"][1]), (YAW["NECK_D"] / 2, YAW["FOOT_Z"][1]),
            (YAW["NECK_D"] / 2, YAW["FOOT_Z"][0])]
    feats.append(revolve_xz(wp, prof, name="17_Stoyka_osnovanie"))
    b2 = body_of(feats[-1])
    for sy in (-1, 1):
        d = (0.0, -float(sy), 0.0)
        pts = [(-YAW["CHEEK_X"], sy * YAW["CHEEK_Y"][0], YAW["CHEEK_Z"][0]),
               (YAW["CHEEK_X"], sy * YAW["CHEEK_Y"][0], YAW["CHEEK_Z"][0]),
               (YAW["CHEEK_X"], sy * YAW["CHEEK_Y"][0], YAW["CHEEK_Z"][1]),
               (-YAW["CHEEK_X"], sy * YAW["CHEEK_Y"][0], YAW["CHEEK_Z"][1])]
        feats.append(poly_extrude(wp, pts, d, YAW["CHEEK_Y"][1] - YAW["CHEEK_Y"][0],
                                  B_UNITE, [b2], name="17_scheka_%d" % sy))
    # ---- консоль-колонна Ø12 на фланце корпуса опоры 520 (внутренняя опора пинов)
    sk_begin(wp, (YAW["SPR_X"], 25.0, YAW["COL_Z"][0]), (0.0, 0.0, 1.0))
    cc = curve_circle(wp, (YAW["SPR_X"], 25.0, YAW["COL_Z"][0]), YAW["COL_D"] / 2, (0.0, 0.0, 1.0))
    sk_end()
    feats.append(do_extrude(wp, [cc], NXOpen.Point3d(YAW["SPR_X"], 25.0, YAW["COL_Z"][0]),
                            (YAW["SPR_X"], 25.0, YAW["COL_Z"][0]), (0.0, 0.0, 1.0),
                            YAW["COL_Z"][1] - YAW["COL_Z"][0], B_CREATE, name="17_konsol"))
    # ---- кронштейн на стенке рамы 610 (наружная опора пинов и анкор ног)
    feats.append(poly_extrude(wp, [(YAW["KRK_X"][0], YAW["KRK_Y"][0], YAW["KRK_Z"][0]),
                                   (YAW["KRK_X"][1], YAW["KRK_Y"][0], YAW["KRK_Z"][0]),
                                   (YAW["KRK_X"][1], YAW["KRK_Y"][0], YAW["KRK_Z"][1]),
                                   (YAW["KRK_X"][0], YAW["KRK_Y"][0], YAW["KRK_Z"][1])],
                              (0.0, 1.0, 0.0), YAW["KRK_Y"][1] - YAW["KRK_Y"][0],
                              B_CREATE, name="12_kronshteyn_ram"))
    # ---- пины Ø4 вдоль Y: от консоли до кронштейна, на осях пружин
    for (zp, nm) in ((YAW["PIN_Z_A"], "17_pin_A_nizh"), (YAW["PIN_Z_B"], "17_pin_B_verkh")):
        sk_begin(wp, (YAW["SPR_X"], YAW["PIN_Y0"], zp), (0.0, 1.0, 0.0))
        c = curve_circle(wp, (YAW["SPR_X"], YAW["PIN_Y0"], zp), YAW["PIN_D"] / 2, (0.0, 1.0, 0.0))
        sk_end()
        feats.append(do_extrude(wp, [c], NXOpen.Point3d(YAW["SPR_X"], YAW["PIN_Y0"], zp),
                                (YAW["SPR_X"], YAW["PIN_Y0"], zp), (0.0, 1.0, 0.0),
                                YAW["PIN_Y1"] - YAW["PIN_Y0"], B_CREATE, name=nm))
    # ---- пружины 18 (витые, ось Y, навивка в разные стороны) + ноги от концов витка
    for i, (zp, hd) in enumerate(((YAW["PIN_Z_A"], 1), (YAW["PIN_Z_B"], -1))):
        nm = "18_Pruzhina_%s" % ("po_chasovoy" if i == 0 else "protiv_chasovoy")
        pt0, pt1 = _helix_pts(YAW["SPR_X"], YAW["SPR_Y0"], zp, YAW["SPR_MEAN_R"],
                              YAW["SPR_LEN"] / YAW["SPR_N"], YAW["SPR_N"], hand=hd)
        feats.append(helix_spline_tube(wp, nm, YAW["SPR_X"], YAW["SPR_Y0"], zp,
                                       (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0),
                                       YAW["SPR_MEAN_R"], YAW["SPR_DW"], YAW["SPR_N"],
                                       length=YAW["SPR_LEN"], hand=hd))
        # нога-анкор: от начала витка вдоль +Y в кронштейн рамы
        feats.append(_box_leg_y(wp, pt0, YAW["KRK_Y"][0] + 2.5,
                                "18_noga_kronshteyn_%d" % (i + 1)))
        # нога-рычаг: от конца витка ступеньками (Y, затем Z) к торцу рычага
        feats.append(_box_leg_y(wp, pt1, YAW["LEV_Y"], "18_noga_rychag_a_%d" % (i + 1)))
        feats.append(_box_leg_z(wp, (pt1[0], YAW["LEV_Y"], pt1[2]), zp,
                                "18_noga_rychag_b_%d" % (i + 1)))
    # ---- упорные винты 34 М4x0,5 вдоль Y: торцы y = ±11,5 (в кромку фланца)
    for sy in (-1, 1):
        pts = [(sy * YAW["STOP_AX"] - 2.0, YAW["STOP_Y0"], YAW["STOP_Z"] - 2.0),
               (sy * YAW["STOP_AX"] + 2.0, YAW["STOP_Y0"], YAW["STOP_Z"] - 2.0),
               (sy * YAW["STOP_AX"] + 2.0, YAW["STOP_Y0"], YAW["STOP_Z"] + 2.0),
               (sy * YAW["STOP_AX"] - 2.0, YAW["STOP_Y0"], YAW["STOP_Z"] + 2.0)]
        d = (0.0, -float(sy), 0.0)
        feats.append(poly_extrude(wp, pts, d, YAW["STOP_LEN"], B_CREATE,
                                  name="34_Upor_M4_%d" % sy))
    log("  узел рыскания v3 ok (%d признаков)" % len(feats))
    return feats


def _helix_pts(ox, oy, oz, mean_r, pitch, n_coils, hand=1, seg=36):
    """Первая и последняя точки винтовой линии (формулы helix_spline_tube,
    ось Y: x = ox + r*cos, y = oy + h, z = oz + r*sin)."""
    n = int(round(n_coils * seg))
    pts = []
    for i in (0, n):
        t = i / float(seg)
        a = 2.0 * math.pi * t * hand
        pts.append((ox + mean_r * math.cos(a), oy + pitch * t, oz + mean_r * math.sin(a)))
    return pts[0], pts[1]


def _box_leg_y(wp, p, y1, nm):
    """Стержень 2x2 вдоль Y от точки p до y1 (сечение в плоскости XZ на y=p.y)."""
    ya, yb = (p[1], y1) if p[1] <= y1 else (y1, p[1])
    pts = [(p[0] - 1.0, ya, p[2] - 1.0), (p[0] + 1.0, ya, p[2] - 1.0),
           (p[0] + 1.0, ya, p[2] + 1.0), (p[0] - 1.0, ya, p[2] + 1.0)]
    return poly_extrude(wp, pts, (0.0, 1.0, 0.0), yb - ya, B_CREATE, name=nm)


def _box_leg_z(wp, p, z1, nm):
    """Стержень 2x2 вдоль Z от точки p до z1 (сечение 2 по Y)."""
    za, zb = (p[2], z1) if p[2] <= z1 else (z1, p[2])
    pts = [(p[0] - 1.0, p[1] - 1.0, za), (p[0] + 1.0, p[1] - 1.0, za),
           (p[0] + 1.0, p[1] - 1.0, zb), (p[0] - 1.0, p[1] - 1.0, zb)]
    return poly_extrude(wp, pts, (0.0, 1.0, 0.0), 2.0, B_CREATE, name=nm)


def part_pitch_brackets(wp):
    """Кронштейны упоров тангажа на раме 610: стойка 8x24 (x = 47..55),
    планка 27x24x6 (z = 118..124) с отв. М8х1, упорные винты 32 М8х1х20 (торцы x = ±35,4)."""
    feats = []
    for sx in (-1, 1):
        x0, x1 = BRKP["PL_X"][0] * sx, BRKP["PL_X"][1] * sx
        feats.append(poly_extrude(wp, [(x0, -BRKP["PL_Y"], BRKP["PL_Z"][0]),
                                       (x1, -BRKP["PL_Y"], BRKP["PL_Z"][0]),
                                       (x1, BRKP["PL_Y"], BRKP["PL_Z"][0]),
                                       (x0, BRKP["PL_Y"], BRKP["PL_Z"][0])],
                                  (0.0, 0.0, 1.0), BRKP["PL_Z"][1] - BRKP["PL_Z"][0], B_CREATE,
                                  name="12_kronsht_%d" % sx))
        bx0, bx1 = BRKP["BAR_X"][0] * sx, BRKP["BAR_X"][1] * sx
        fbar = poly_extrude(wp, [(bx0, -BRKP["PL_Y"], BRKP["BAR_Z"][0]),
                                 (bx1, -BRKP["PL_Y"], BRKP["BAR_Z"][0]),
                                 (bx1, BRKP["PL_Y"], BRKP["BAR_Z"][0]),
                                 (bx0, BRKP["PL_Y"], BRKP["BAR_Z"][0])],
                            (0.0, 0.0, 1.0), BRKP["BAR_Z"][1] - BRKP["BAR_Z"][0], B_CREATE,
                            name="12_planka_%d" % sx)
        feats.append(fbar)
        b = body_of(fbar)
        circle_extrude(wp, ((BRKP["SCREW_X0"] + 2.0) * sx, 0.0, BRKP["BAR_Z"][0]),
                       3.5, (0.0, 0.0, 1.0), BRKP["BAR_Z"][1] - BRKP["BAR_Z"][0], B_SUBTRACT,
                       [b], name="12_M8_%d" % sx)
        pts = [(BRKP["SCREW_X0"] * sx, -4.0, BRKP["SCREW_Z"] - 4.0),
               (BRKP["SCREW_X_TIP"] * sx, -4.0, BRKP["SCREW_Z"] - 4.0),
               (BRKP["SCREW_X_TIP"] * sx, -4.0, BRKP["SCREW_Z"] + 4.0),
               (BRKP["SCREW_X0"] * sx, -4.0, BRKP["SCREW_Z"] + 4.0)]
        feats.append(poly_extrude(wp, pts, (0.0, 1.0, 0.0), 8.0, B_CREATE,
                                  name="32_Upor_M8_%d" % sx))
    log("  кронштейны упоров тангажа ok (%d признаков)" % len(feats))
    return feats


def part_grip_spring(wp):
    """Пружина скобы 28: витая на оси 26 (горизонтальной, вдоль Y) в щеках
    рукоятки; Ø16xØ2,8, n = 5,1, длина 14,3, центр (7,0; 0; 230) — по п. 13.3."""
    return helix_spline_tube(wp, "28_Pruzhina_skoby", 7.0, -7.15, 230.0,
                             (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0),
                             (16.0 - 2.8) / 2.0, 2.8, 5.1, length=14.3, hand=1)


def part_fasteners(wp):
    """Упрощённый крепёж (цилиндры): винты крышки М4 (12 шт.), болты М6 (4 шт.),
    упорные винты тангажа/крена, винты кольца М2,5 (6 шт. r=34)."""
    # винты крышки: окружность Ø150 — 12 шт. по контуру
    for i in range(12):
        a = 2.0 * math.pi * i / 12.0
        x, y = (HOUS["L"] / 2 - 8.0) * math.cos(a), (HOUS["W"] / 2 - 8.0) * math.sin(a)
        circle_extrude(wp, (x, y, HOUS["Z1"]), 2.0, (0, 0, 1), 5.0, B_CREATE,
                       name="36_vint_M4_%d" % (i + 1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            circle_extrude(wp, (sx * 70.0, sy * 65.0, 0.0), 3.0, (0, 0, 1), 10.0, B_CREATE,
                           name="41_bolt_M6")
    # упоры крена М8: стержни Ø8 от z=121 до z=121-15 (торцы z=121,0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            circle_extrude(wp, (sx * 43.0, sy * 43.0, 121.0), 4.0, (0.0, 0.0, -1.0), 15.0, B_CREATE,
                           name="33_upor_kren_%d%d" % (sx, sy))
    # винты 38 М2,5x8 (6 шт., r = 34): плита 540 - плунжер
    for i in range(6):
        a = math.radians(60.0 * i)
        circle_extrude(wp, (34.0 * math.cos(a), 34.0 * math.sin(a), 92.0), 1.25,
                       (0.0, 0.0, 1.0), 8.0, B_CREATE, name="38_vint_M2_%d" % (i + 1))
    # винты 37 М3x8 (16 шт., r = 38): кольцо/плита
    for i in range(16):
        a = math.radians(22.5 * i + 11.25)
        circle_extrude(wp, (38.0 * math.cos(a), 38.0 * math.sin(a), 94.0), 1.5,
                       (0.0, 0.0, 1.0), 8.0, B_CREATE, name="37_vint_M3_%d" % (i + 1))
    # штифт 45 2m6x10 (6 шт., r = 30,5): плита - плунжер, z = 74..80
    for i in range(6):
        a = math.radians(60.0 * i + 30.0)
        circle_extrude(wp, (30.5 * math.cos(a), 30.5 * math.sin(a), 73.9), 1.0,
                       (0.0, 0.0, 1.0), 6.1, B_CREATE, name="45_shtift_2_%d" % (i + 1))
    # штифт 43 4m6x36 (2 шт., z = 160/170): рукоятка - ствол, вдоль X
    for zz in (160.0, 170.0):
        poly_extrude(wp, [(-18.0, -2.0, zz - 2.0), (18.0, -2.0, zz - 2.0),
                          (18.0, -2.0, zz + 2.0), (-18.0, -2.0, zz + 2.0)],
                     (0.0, 1.0, 0.0), 4.0, B_CREATE, name="43_shtift_4_z%d" % int(zz))
    # штифт 44 3m6x26: поводок 16 - вал, вдоль X на z = 115
    poly_extrude(wp, [(-13.0, -1.5, 113.0), (13.0, -1.5, 113.0),
                      (13.0, -1.5, 117.0), (-13.0, -1.5, 117.0)],
                 (0.0, 1.0, 0.0), 3.0, B_CREATE, name="44_shtift_3")


# ================================================================ сборка
def main():
    s = NXOpen.Session.GetSession()
    ppath = os.path.join(OUT_DIR, PART_NAME)
    if os.path.exists(ppath):
        os.remove(ppath)
    wp = s.Parts.NewDisplay(ppath, NXOpen.Part.Units.Millimeters)
    s.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "IMRUV build")
    log("part: %s" % ppath)

    part_flange(wp)
    part_housing(wp)
    part_cover(wp)
    part_cup(wp)
    part_bush(wp)
    part_keys(wp)
    f_pl = part_plunger(wp)
    _LAST_PLUNGER[0] = f_pl
    part_arms_pads(wp)
    part_plate540(wp)
    part_ring(wp)
    part_spring(wp, SPR_OUT, "10_Pruzhina_paketa_vnesh")
    part_spring(wp, SPR_IN, "11_Pruzhina_paketa_vnutr")
    part_frame(wp)
    part_trunnions(wp)
    part_h520(wp)
    part_shaft(wp)
    for (cx, cy, adir) in ((57.5, 0.0, (1.0, 0.0, 0.0)), (-57.5, 0.0, (-1.0, 0.0, 0.0)),
                           (0.0, 57.5, (0.0, 1.0, 0.0)), (0.0, -57.5, (0.0, -1.0, 0.0))):
        part_bearing_h(wp, (cx, cy, 95.0), adir, BRG608, "30_Podshipnik_608_%g_%g" % (cx, cy))
    part_bearing(wp, 81.5, BRG61904, "31_Podshipnik_61904_nizh")
    part_bearing(wp, 99.5, BRG61904, "31_Podshipnik_61904_verkh")
    part_grip(wp)
    part_bracket(wp)
    part_yaw_unit(wp)
    part_pitch_brackets(wp)
    part_grip_spring(wp)
    if BUILD_FASTENERS:
        part_fasteners(wp)

    wp.Save(NXOpen.BasePart.SaveComponents.TrueValue, NXOpen.BasePart.CloseAfterSave.FalseValue)
    log("saved: %s" % ppath)
    save_log()


if __name__ == "__main__":
    try:
        main()
        log("OK")
    except Exception:
        import traceback
        log("ERROR")
        log(traceback.format_exc())
    finally:
        save_log()
