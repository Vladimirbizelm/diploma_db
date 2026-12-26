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
if os.path.basename(_root).startswith("03_"):
    OUT_DIR = os.path.normpath(os.path.join(_root, "..", "04_3D_модели", "ИМРУВ_NX_детали_и_сборка"))
    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)
else:
    OUT_DIR = HERE
ASSY_NAME = "IMRUV_uzel_sborka"
ASSY_NO = "ИМРУВ.463131.001"
_D = "ИМРУВ.463131.001"

FL = dict(L=160.0, W=150.0, T=10.0, HOLE_D=26.0, BX=140.0, BY=130.0, BD=6.6)
HOUS = dict(L=150.0, W=130.0, Z0=10.0, Z1=131.0, WALL=2.0, BOT=6.0)
COVER = dict(Z0=131.0, Z1=136.0, OPEN_D=90.0, BOSS_XY=43.0, BOSS_D=18.0, SCREW_Z=121.0, TAP_D=3.5)
CUP = dict(D_OUT=46.0, D_IN=39.0, Z0=10.0, SEAT=20.0, TOP=48.6, FL_D=60.0, FL_T=4.0, BOT=4.0)
BUSH = dict(D=28.0, D_IN=18.0, Z0=12.0, Z1=28.0, FL_D=26.0, FL_H=2.0)
KEY = dict(B=4.0, R0=7.0, R1=11.0, L=16.0, Z0=12.0)
PLUN = dict(D=18.0, D_IN=10.0, Z0=-6.0, Z_FL=66.9, FL_T=4.0, FL_D=46.0, HUB_D=60.0,
            GR_B=4.0, GR_H=2.5, GR_Z0=10.0, GR_Z1=49.0)
PAD = dict(R=32.4, LEN=16.0, WID=6.0, H=3.1, ANG=45.0, Z=73.9)
PLATE = dict(D=84.0, Z0=80.0, Z1=97.0, BORE=50.0, DISK_D=82.0, DISK_Z=70.9, DISK_T=3.0)
RING = dict(D=84.0, D_IN=56.0, Z=77.0, T=3.0)
SPR_OUT = dict(D=34.0, W=3.2, Z=20.0, L=46.9, L0=49.0, N=6.3)
SPR_IN = dict(D=24.0, W=2.2, Z=28.0, L=38.9, L0=41.0, N=6.5)
UCUP = dict(D_IN=46.8, D_OUT=52.2, Z0=30.0, Z1=70.9)
FRAME = dict(A=55.0, WIN_X=94.0, WIN_Y=86.0, Z0=81.0, Z1=103.0)
FRIN = dict(OUT_X=30.0, OUT_Y=28.0, WALL=5.0, Z=(91.0, 103.0),
            RIB_LX=19.0, RIB_LY=17.0, SLOT_CLR=0.3,
            TRUN_D=8.0,
            X_T=(39.0, 47.0), BRG_X=43.5,
            Y_T=(53.0, 62.5), BRG_Y=58.5,
            POCK_R=11.3, POCK_X=39.5, POCK_FL_X=38.0, POCK_X1=47.6)
H520 = dict(D=44.0, Z0=81.0, Z1=109.0, FL_D=84.0, FL_Z0=97.0, FL_Z1=100.0, BORE=37.0)
SHAFT = dict(D=20.0, D2=11.0, Z0=81.5, Z1=109.0, Z2=149.0, Z3=175.0, BORE=8.0)
YAW = dict(NECK_D=11.0, DOG_FL_Z=(112.0, 118.0), DOG_D=22.0, FOOT_Z=(109.0, 112.0), FOOT_D=44.0,
           LUG_Z=(118.0, 126.0), LUG_Y=21.0, LUG_X=(4.0, 20.5),
           LUG_ROOT=((5.0, 1.5), (2.5, 2.0)),
           SPR_MEAN_R=6.2, SPR_DW=1.6, SPR_N=3.9, SPR_L0=14.0,
           SPR_CX=12.0, SPR_Z=121.0,
           PIN_D=4.0, HEAD_D=12.0, HEAD_T=2.0, PIN_Y1=36.5,
           KRT_X=(3.0, 21.0), KRT_Y=(37.0, 41.0), KRT_Z=(113.0, 129.0),
           KRT_FOOT_Y=(30.0, 42.0), KRT_FOOT_Z=(100.0, 103.0),
           KRT_POST_X=(3.0, 4.5), KRT_POST_Y=(30.0, 37.5), KRT_POST_Z=(103.0, 119.5),
           KRT_CH=((37.5, 117.9), (41.0, 118.7)),
           HOLE_D=4.2)
GRIP = dict(STEM_D=28.0, STEM_Z0=149.0, STEM_Z1=157.0, D=36.0, Z0=157.0, Z1=253.0,
            TOP_D=28.0, TOP_Z1=269.0, SOCKET=20.0, SOCK_Z0=149.0, SOCK_Z1=175.0)
BRK = dict(PL_W=24.0, PL_T=4.0, OFF=19.5, PL_Z0=178.7, PL_Z1=218.7, PAD_L=28.0, PAD_W=24.0, PAD_H=5.0)
BRG608 = dict(OD=22.0, ID=8.0, W=7.0)
BRG61904 = dict(OD=37.0, ID=20.0, W=9.0)
SEAT_Y = dict(PAD_R=15.0, PAD_T=7.5)
SEAT_X = dict(PAD_R=14.0, PAD_T=4.0)
PLUN_BASE = BUSH["Z0"] - PLUN["Z0"]
PIN_BASE = YAW["KRT_Y"][0] - (YAW["LUG_Y"] + YAW["HEAD_T"])
PIN_ARM = YAW["SPR_CX"]
LUG_Y0 = YAW["LUG_Y"]
PIN_CONTACT = PIN_ARM + YAW["HEAD_D"] / 2
LUG_X1 = YAW["LUG_X"][1]
LIM = dict(pitch=22.0, roll=20.0, yaw=15.0)
R_PAD = PAD["R"]
RRAD = (PAD["LEN"] / 2) ** 2 / (2.0 * PAD["H"]) + PAD["H"] / 2.0
RTAN = (PAD["WID"] / 2) ** 2 / (2.0 * PAD["H"]) + PAD["H"] / 2.0
H_CONTACT = 95.0 - RING["Z"]
GSPR = dict(D=16.0, W=2.8, N=5.1, L=14.3, X=7.0, Y0=-7.15, Z=230.0)
FST = dict(s33=dict(d=8.0, ln=15.0, xy=43.0, z=121.0),
           v36=dict(d=4.0, ln=5.0, z=131.0, ax=67.0, ay=57.0, n=12),
           v37=dict(d=3.0, ln=8.0, z=94.0, r=38.0, n=16, a0=11.25),
           v38=dict(d=2.5, ln=8.0, z=92.0, r=34.0, n=6, a0=0.0),
           b41=dict(d=6.0, ln=10.0, x=70.0, y=65.0),
           p43=dict(w=4.0, xl=18.0, z=(160.0, 170.0)),
           p44=dict(w=3.0, h=4.0, xl=13.0, z=(113.0, 117.0)),
           p45=dict(d=2.0, ln=6.1, r=30.5, z=73.9, n=6, a0=30.0))

UPD = NXOpen.SmartObject.UpdateOption.WithinModeling
RVF = getattr(NXOpen.SketchViewReorient, "FalseValue")
ULM = NXOpen.Sketch.UpdateLevel.Model
B_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
B_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
B_SUBTRACT = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract
SOLID = NXOpen.GeometricUtilities.FeatureOptions.BodyStyle.Solid
try:
    RH = NXOpen.Features.HelixBuilderTurnDirections.RightHand
except AttributeError:
    RH = NXOpen.Features.HelixBuilder.TurnDirections.RightHand
try:
    SZO = NXOpen.Features.HelixBuilder.SizeOptions
except AttributeError:
    SZO = NXOpen.Features.HelixBuilderSizeOptions

_OFS = [0.0, 0.0, 0.0]
_ACTIVE = [None]
_PLANE_FALLBACK = [False]
_SWEEP_OK = [True]


def body_of(feat):
    return feat.GetBodies()[0]


def loc(p):
    return (float(p[0]) - _OFS[0], float(p[1]) - _OFS[1], float(p[2]) - _OFS[2])


def P3(p):
    if isinstance(p, NXOpen.Point3d):
        p = (p.X, p.Y, p.Z)
    q = loc(p)
    return NXOpen.Point3d(q[0], q[1], q[2])


def frame_of(zdir):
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
    xx, yy, zz = frame_of(zdir)
    o = NXOpen.Point3d(*loc(origin))
    if not _PLANE_FALLBACK[0]:
        skb = wp.Sketches.CreateSketchInPlaceBuilder2(NXOpen.Sketch.Null)
        try:
            skb.PlaneOption = NXOpen.Sketch.PlaneOption.ExistingPlane
            skb.PlaneReference = wp.Planes.CreateFixedPlane(o, matrix_of(xx, yy, zz))
            sk = skb.Commit()
            skb.Destroy()
            sk.Activate(RVF)
            return sk
        except Exception:
            try:
                skb.Destroy()
            except Exception:
                pass
            _PLANE_FALLBACK[0] = True
    cs = wp.CoordinateSystems.CreateCoordinateSystem(o, matrix_of(xx, yy, zz), False)
    wp.WCS.SetCoordinateSystem(cs)
    skb = wp.Sketches.CreateSketchInPlaceBuilder2(NXOpen.Sketch.Null)
    skb.SketchOrigin = wp.Points.CreatePoint(o)
    skb.PlaneOption = NXOpen.Sketch.PlaneOption.ExistingPlane
    skb.PlaneReference = wp.Planes.CreateFixedPlane(o, matrix_of(xx, yy, zz))
    sk = skb.Commit()
    skb.Destroy()
    sk.Activate(RVF)
    return sk


def sk_add(curve):
    _ACTIVE[0].AddGeometry(curve, NXOpen.Sketch.InferConstraintsOption.InferNoConstraints)


def sk_begin(wp, origin, zdir):
    _ACTIVE[0] = new_sketch(wp, origin, zdir)
    return _ACTIVE[0]


def sk_end():
    if _ACTIVE[0] is not None:
        _ACTIVE[0].Deactivate(RVF, ULM)
        _ACTIVE[0] = None


def curve_poly(wp, pts):
    cs = []
    n = len(pts)
    for i in range(n):
        cs.append(wp.Curves.CreateLine(P3(pts[i]), P3(pts[(i + 1) % n])))
    for c in cs:
        sk_add(c)
    return cs


def curve_circle(wp, center, radius, zdir):
    xx, yy, zz = frame_of(zdir)
    c = wp.Curves.CreateArc(P3(center), NXOpen.Vector3d(*xx), NXOpen.Vector3d(*yy),
                            radius, 0.0, 2.0 * math.pi)
    sk_add(c)
    return c


def make_section(wp, curves, help_pt):
    sec = wp.Sections.CreateSection(0.0005, 0.0005, 0.05)
    rule = wp.ScRuleFactory.CreateRuleCurveDumb(list(curves))
    sec.AddToSection([rule], curves[0], NXOpen.NXObject.Null, NXOpen.NXObject.Null,
                     help_pt, NXOpen.Section.Mode.Create, False)
    return sec


def do_extrude(wp, curves, help_pt, origin, zdir, dist, mode, targets=None):
    sec = make_section(wp, curves, P3(help_pt))
    ext = wp.Features.CreateExtrudeBuilder(None)
    ext.Section = sec
    ext.Direction = wp.Directions.CreateDirection(P3(origin),
                                                 NXOpen.Vector3d(*[float(v) for v in zdir]), UPD)
    ext.Limits.StartExtend.Value.SetFormula("0")
    ext.Limits.EndExtend.Value.SetFormula("%.6f" % dist)
    ext.BooleanOperation.Type = mode
    if targets is not None:
        ext.BooleanOperation.SetTargetBodies(list(targets))
    ext.FeatureOptions.BodyType = SOLID
    feat = ext.CommitFeature()
    ext.Destroy()
    return feat


def poly_extrude(wp, pts, zdir, dist, mode, targets=None):
    sk_begin(wp, pts[0], zdir)
    cs = curve_poly(wp, pts)
    sk_end()
    return do_extrude(wp, cs, pts[0], pts[0], zdir, dist, mode, targets)


def circle_extrude(wp, center, radius, zdir, dist, mode, targets=None):
    sk_begin(wp, center, zdir)
    cs = [curve_circle(wp, center, radius, zdir)]
    sk_end()
    return do_extrude(wp, cs, center, center, zdir, dist, mode, targets)


def revolve_xz(wp, profile, z0=0.0, mode=B_CREATE, targets=None):
    pts3d = [(p[0], 0.0, p[1]) for p in profile]
    sk_begin(wp, (0.0, 0.0, 0.0), (0.0, 1.0, 0.0))
    curves = curve_poly(wp, pts3d)
    sk_end()
    sec = make_section(wp, curves, P3(pts3d[0]))
    ax0 = P3((0.0, 0.0, z0))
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
    sk_begin(wp, plane_origin, plane_zdir)
    curves = curve_poly(wp, pts3d)
    sk_end()
    sec = make_section(wp, curves, P3(pts3d[0]))
    ao = P3(axis_origin)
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


def spring_sweep(wp, ox, oy, oz, xx, yy, zz, mean_r, wire, n, pitch):
    o = loc((ox, oy, oz))
    po = wp.Points.CreatePoint(NXOpen.Point3d(*o))
    dx = wp.Directions.CreateDirection(NXOpen.Point3d(*o), NXOpen.Vector3d(*xx), UPD)
    dz = wp.Directions.CreateDirection(NXOpen.Point3d(*o), NXOpen.Vector3d(*zz), UPD)
    xf = wp.Xforms.CreateXformByPointXDirZDir(po, dx, dz, UPD, 1.0)
    cs = wp.CoordinateSystems.CreateCoordinateSystem(xf, UPD)
    hb = wp.Features.CreateHelixBuilder(NXOpen.Features.Helix.Null)
    hb.StartAngle.Value = 0.0
    hb.SizeOption = SZO.Radius
    hb.SizeLaw.Value.Value = mean_r
    hb.PitchLaw.Value.Value = pitch
    hb.LengthMethod = NXOpen.Features.HelixBuilder.LengthMethods.Turns
    hb.Turns.SetFormula("%.4f" % n)
    hb.TurnDirection = RH
    hb.CoordinateSystem = cs
    hf = hb.CommitFeature()
    hb.Destroy()
    guide = None
    for e in hf.GetEntities():
        if isinstance(e, NXOpen.Curve):
            guide = e
            break
    c0 = (ox + mean_r * xx[0], oy + mean_r * xx[1], oz + mean_r * xx[2])
    tv = (2.0 * math.pi * mean_r * yy[0] + pitch * zz[0],
          2.0 * math.pi * mean_r * yy[1] + pitch * zz[1],
          2.0 * math.pi * mean_r * yy[2] + pitch * zz[2])
    ln = math.sqrt(sum(v * v for v in tv))
    tv = (tv[0] / ln, tv[1] / ln, tv[2] / ln)
    sk_begin(wp, c0, tv)
    c = curve_circle(wp, c0, wire / 2.0, tv)
    sk_end()
    hp = NXOpen.Point3d(*loc(c0))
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
    return feat


def spring_tube(wp, ox, oy, oz, xx, yy, zz, mean_r, wire, n, pitch):
    o = loc((ox, oy, oz))
    pts = []
    for i in range(int(round(n * 36)) + 1):
        t = i / 36.0
        a = 2.0 * math.pi * t
        pts.append(tuple(o[k] + mean_r * math.cos(a) * xx[k] + mean_r * math.sin(a) * yy[k]
                         + pitch * t * zz[k] for k in range(3)))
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
    tb.OuterDiameter.Value = wire
    tb.InnerDiameter.Value = 0.0
    tb.Tolerance = 0.001
    tb.BooleanOption.Type = B_CREATE
    feat = tb.CommitFeature()
    tb.Destroy()
    return feat


def spring(wp, ox, oy, oz, xx, yy, zz, mean_r, wire, n, pitch):
    if _SWEEP_OK[0]:
        try:
            return spring_sweep(wp, ox, oy, oz, xx, yy, zz, mean_r, wire, n, pitch)
        except Exception:
            _SWEEP_OK[0] = False
    return spring_tube(wp, ox, oy, oz, xx, yy, zz, mean_r, wire, n, pitch)


def pack_spring(wp, spec):
    w = spec["W"]
    return spring(wp, 0.0, 0.0, spec["Z"] + w / 2.0, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0),
                  (spec["D"] - w) / 2.0, w, spec["N"], (spec["L"] - w) / spec["N"])


def reset_wcs(wp):
    m = NXOpen.Matrix3x3()
    m.Xx, m.Xy, m.Xz = 1.0, 0.0, 0.0
    m.Yx, m.Yy, m.Yz = 0.0, 1.0, 0.0
    m.Zx, m.Zy, m.Zz = 0.0, 0.0, 1.0
    wp.WCS.SetOriginAndMatrix(NXOpen.Point3d(0.0, 0.0, 0.0), m)

def build_flange(wp):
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
    do_extrude(wp, cs, pts[0], pts[0], (0, 0, 1), FL["T"], B_CREATE)


def build_housing(wp):
    L, W, z0, z1, t, bot = HOUS["L"], HOUS["W"], HOUS["Z0"], HOUS["Z1"], HOUS["WALL"], HOUS["BOT"]
    a, b = L / 2, W / 2
    f = poly_extrude(wp, [(-a, -b, z0), (a, -b, z0), (a, b, z0), (-a, b, z0)],
                     (0, 0, 1), z1 - z0, B_CREATE)
    body = body_of(f)
    poly_extrude(wp, [(-(a - t), -(b - t), z0 + bot), (a - t, -(b - t), z0 + bot),
                      (a - t, b - t, z0 + bot), (-(a - t), b - t, z0 + bot)],
                 (0, 0, 1), z1 - z0 - bot, B_SUBTRACT, [body])
    circle_extrude(wp, (0.0, 0.0, z0), CUP["D_OUT"] / 2, (0, 0, 1), bot, B_SUBTRACT, [body])
    poly_extrude(wp, [(-a - 1, -12.0, z0 + 20.0), (-a + 2.5, -12.0, z0 + 20.0),
                      (-a + 2.5, 12.0, z0 + 20.0), (-a - 1, 12.0, z0 + 20.0)],
                 (0, 0, 1), 40.0, B_SUBTRACT, [body])
    for sy in (1, -1):
        c0 = (0.0, sy * (b - t), 95.0)
        d = (0.0, -float(sy), 0.0)
        circle_extrude(wp, c0, SEAT_Y["PAD_R"], d, SEAT_Y["PAD_T"], B_UNITE, [body])
        circle_extrude(wp, c0, BRG608["OD"] / 2, d, SEAT_Y["PAD_T"], B_SUBTRACT, [body])


def build_cover(wp):
    L, W = HOUS["L"], HOUS["W"]
    z0, z1 = COVER["Z0"], COVER["Z1"]
    h = z1 - z0
    f = poly_extrude(wp, [(-L / 2, -W / 2, z0), (L / 2, -W / 2, z0), (L / 2, W / 2, z0),
                          (-L / 2, W / 2, z0)], (0, 0, 1), h, B_CREATE)
    body = body_of(f)
    circle_extrude(wp, (0.0, 0.0, z0), COVER["OPEN_D"] / 2, (0, 0, 1), h, B_SUBTRACT, [body])
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx, by = sx * COVER["BOSS_XY"], sy * COVER["BOSS_XY"]
            circle_extrude(wp, (bx, by, z0), COVER["BOSS_D"] / 2, (0, 0, 1), h, B_UNITE, [body])
            circle_extrude(wp, (bx, by, z1), COVER["TAP_D"] / 2, (0.0, 0.0, -1.0),
                           z1 - COVER["SCREW_Z"], B_SUBTRACT, [body])


def build_cup(wp):
    r, ri = CUP["D_OUT"] / 2, CUP["D_IN"] / 2
    z0 = CUP["Z0"]
    prof = [(0.0, z0), (r, z0), (r, CUP["SEAT"]), (CUP["FL_D"] / 2, CUP["SEAT"]),
            (CUP["FL_D"] / 2, CUP["SEAT"] + CUP["FL_T"]), (r, CUP["SEAT"] + CUP["FL_T"]),
            (r, CUP["TOP"]), (ri, CUP["TOP"]), (ri, z0 + CUP["BOT"]), (0.0, z0 + CUP["BOT"])]
    f = revolve_xz(wp, prof)
    body = body_of(f)
    circle_extrude(wp, (0.0, 0.0, 12.0), 13.0, (0, 0, 1), 2.5, B_SUBTRACT, [body])
    circle_extrude(wp, (0.0, 0.0, 9.5), 9.5, (0, 0, 1), 3.0, B_SUBTRACT, [body])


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
    for k in range(4):
        a = math.radians(PAD["ANG"] + 90.0 * k)
        ca, sa = math.cos(a), math.sin(a)
        cx, cy = PAD["R"] * ca, PAD["R"] * sa
        nx, ny = -sa, ca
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
        it = intersect_bodies(wp, body_of(f1), body_of(f2))
        unite_bodies(wp, body, body_of(it))


def build_plate540(wp):
    prof = [(PLATE["BORE"] / 2, PLATE["Z0"]), (PLATE["D"] / 2, PLATE["Z0"]),
            (PLATE["D"] / 2, PLATE["Z1"]), (PLATE["BORE"] / 2, PLATE["Z1"]),
            (PLATE["BORE"] / 2, PLATE["Z0"])]
    f = revolve_xz(wp, prof)
    plate = body_of(f)
    ox, oy, t = FRIN["OUT_X"], FRIN["OUT_Y"], FRIN["WALL"]
    lx, ly = FRIN["RIB_LX"], FRIN["RIB_LY"]
    z0, z1 = FRIN["Z"]
    sk_begin(wp, (0.0, 0.0, z0), (0.0, 0.0, 1.0))
    cs = []
    for sy in (-1, 1):
        ya, yb = sorted((sy * (oy - t), sy * oy))
        cs += curve_poly(wp, [(-lx, ya, z0), (lx, ya, z0), (lx, yb, z0), (-lx, yb, z0)])
    for sx in (-1, 1):
        xa, xb = sorted((sx * (ox - t), sx * ox))
        cs += curve_poly(wp, [(xa, -ly, z0), (xb, -ly, z0), (xb, ly, z0), (xa, ly, z0)])
    sk_end()
    do_extrude(wp, cs, (-lx, -oy, z0), (0.0, 0.0, z0), (0.0, 0.0, 1.0), z1 - z0, B_UNITE, [plate])
    for sx in (1, -1):
        circle_extrude(wp, (sx * FRIN["POCK_X"], 0.0, 95.0), FRIN["POCK_R"], (float(sx), 0.0, 0.0),
                       FRIN["POCK_X1"] - FRIN["POCK_X"], B_SUBTRACT, [plate])
    for sx in (1, -1):
        d = (float(sx), 0.0, 0.0)
        c0 = (sx * FRIN["X_T"][0], 0.0, 95.0)
        sk_begin(wp, c0, d)
        c = curve_circle(wp, c0, FRIN["TRUN_D"] / 2, d)
        sk_end()
        do_extrude(wp, [c], c0, c0, d, FRIN["X_T"][1] - FRIN["X_T"][0], B_UNITE, [plate])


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
        sk_begin(wp, c0, d)
        c = curve_circle(wp, c0, FRIN["TRUN_D"] / 2, d)
        sk_end()
        do_extrude(wp, [c], c0, c0, d, FRIN["Y_T"][1] - FRIN["Y_T"][0], B_UNITE, [body])
    for sx in (1, -1):
        c0 = (sx * wx, 0.0, 95.0)
        d = (-float(sx), 0.0, 0.0)
        circle_extrude(wp, c0, SEAT_X["PAD_R"], d, SEAT_X["PAD_T"], B_UNITE, [body])
        circle_extrude(wp, (sx * (wx + 1.0), 0.0, 95.0), BRG608["OD"] / 2, d, SEAT_X["PAD_T"] + 1.0,
                       B_SUBTRACT, [body])


def build_h520(wp):
    prof = [(H520["BORE"] / 2, H520["Z0"]), (H520["D"] / 2, H520["Z0"]),
            (H520["D"] / 2, H520["FL_Z0"]), (H520["FL_D"] / 2, H520["FL_Z0"]),
            (H520["FL_D"] / 2, H520["FL_Z1"]), (H520["D"] / 2, H520["FL_Z1"]),
            (H520["D"] / 2, H520["Z1"]), (H520["BORE"] / 2, H520["Z1"]),
            (H520["BORE"] / 2, H520["Z0"])]
    f = revolve_xz(wp, prof)
    body = body_of(f)
    ox, oy, t, c = FRIN["OUT_X"], FRIN["OUT_Y"], FRIN["WALL"], FRIN["SLOT_CLR"]
    lx, ly = FRIN["RIB_LX"] + c, FRIN["RIB_LY"] + c
    zf = H520["FL_Z0"]
    sk_begin(wp, (0.0, 0.0, zf), (0.0, 0.0, 1.0))
    cs = []
    for sy in (-1, 1):
        ya, yb = sorted((sy * (oy - t - c), sy * (oy + c)))
        cs += curve_poly(wp, [(-lx, ya, zf), (lx, ya, zf), (lx, yb, zf), (-lx, yb, zf)])
    for sx in (-1, 1):
        xa, xb = sorted((sx * (ox - t - c), sx * (ox + c)))
        cs += curve_poly(wp, [(xa, -ly, zf), (xb, -ly, zf), (xb, ly, zf), (xa, ly, zf)])
    sk_end()
    do_extrude(wp, cs, (-lx, -oy, zf), (0.0, 0.0, zf), (0.0, 0.0, 1.0),
               H520["FL_Z1"] - H520["FL_Z0"], B_SUBTRACT, [body])
    for sx in (1, -1):
        circle_extrude(wp, (sx * FRIN["POCK_FL_X"], 0.0, 95.0), FRIN["POCK_R"],
                       (float(sx), 0.0, 0.0), FRIN["POCK_X1"] - FRIN["POCK_FL_X"],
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
    fy = YAW["LUG_Y"]
    ax0, ax1 = YAW["LUG_X"]
    (cx, cy), (dx, dy) = YAW["LUG_ROOT"]
    sk_begin(wp, (0.0, 0.0, z0), (0.0, 0.0, 1.0))
    cs = []
    for sx in (-1, 1):
        cs += curve_poly(wp, [(sx * ax0, fy, z0), (sx * ax1, fy, z0),
                              (sx * cx, cy, z0), (sx * dx, dy, z0)])
    sk_end()
    do_extrude(wp, cs, (ax0, fy, z0), (0.0, 0.0, z0), (0.0, 0.0, 1.0), z1 - z0, B_UNITE, [body])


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
    sk_begin(wp, c0, (0.0, 1.0, 0.0))
    c = curve_circle(wp, c0, YAW["HOLE_D"] / 2, (0.0, 1.0, 0.0))
    sk_end()
    do_extrude(wp, [c], c0, c0, (0.0, 1.0, 0.0), (ky1 - ky0) + 1.0, B_SUBTRACT, [body])


def build_pin(wp):
    fy = YAW["LUG_Y"]
    d = (0.0, 1.0, 0.0)
    c0 = (YAW["SPR_CX"], fy, YAW["SPR_Z"])
    sk_begin(wp, c0, d)
    c = curve_circle(wp, c0, YAW["PIN_D"] / 2, d)
    sk_end()
    fp = do_extrude(wp, [c], c0, c0, d, YAW["PIN_Y1"] - fy, B_CREATE)
    sk_begin(wp, c0, d)
    c = curve_circle(wp, c0, YAW["HEAD_D"] / 2, d)
    sk_end()
    do_extrude(wp, [c], c0, c0, d, YAW["HEAD_T"], B_UNITE, [body_of(fp)])


def build_yaw_spring(wp):
    return spring(wp, YAW["SPR_CX"], YAW["LUG_Y"] + YAW["HEAD_T"] + YAW["SPR_DW"] / 2.0,
                  YAW["SPR_Z"], (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0),
                  YAW["SPR_MEAN_R"], YAW["SPR_DW"], YAW["SPR_N"],
                  (YAW["SPR_L0"] - YAW["SPR_DW"]) / YAW["SPR_N"])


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
        sk_begin(wp, (-19.0, 0.0, zz), (1.0, 0.0, 0.0))
        c = curve_circle(wp, (-19.0, 0.0, zz), FST["p43"]["w"] / 2, (1.0, 0.0, 0.0))
        sk_end()
        do_extrude(wp, [c], (-19.0, 0.0, zz), (-19.0, 0.0, zz), (1.0, 0.0, 0.0), 38.0,
                   B_SUBTRACT, [body])


def build_skoba(wp):
    poly_extrude(wp, [(BRK["PL_W"] / 2, BRK["OFF"], BRK["PL_Z0"]),
                      (-BRK["PL_W"] / 2, BRK["OFF"], BRK["PL_Z0"]),
                      (-BRK["PL_W"] / 2, BRK["OFF"], BRK["PL_Z1"]),
                      (BRK["PL_W"] / 2, BRK["OFF"], BRK["PL_Z1"])],
                 (0, 1, 0), BRK["PL_T"], B_CREATE)


def build_pad(wp):
    off = BRK["OFF"] + BRK["PL_T"]
    zc = BRK["PL_Z1"] - 6.0
    poly_extrude(wp, [(BRK["PAD_W"] / 2, off, zc - BRK["PAD_L"] / 2),
                      (-BRK["PAD_W"] / 2, off, zc - BRK["PAD_L"] / 2),
                      (-BRK["PAD_W"] / 2, off, zc + BRK["PAD_L"] / 2),
                      (BRK["PAD_W"] / 2, off, zc + BRK["PAD_L"] / 2)],
                 (0, 1, 0), BRK["PAD_H"], B_CREATE)


def build_grip_spring(wp):
    spring(wp, GSPR["X"], GSPR["Y0"], GSPR["Z"], (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0),
           (GSPR["D"] - GSPR["W"]) / 2.0, GSPR["W"], GSPR["N"], GSPR["L"] / GSPR["N"])


def build_bearing608(wp):
    c = (FRIN["BRG_X"], 0.0, 95.0)
    ax = (1.0, 0.0, 0.0)
    mid = (BRG608["OD"] / 2 + BRG608["ID"] / 2) / 2.0
    a0 = -BRG608["W"] / 2

    def prof(r0, r1):
        return [(a0, r0), (a0, r1), (a0 + BRG608["W"], r1), (a0 + BRG608["W"], r0), (a0, r0)]

    revolve_gen(wp, prof(mid + 1.0, BRG608["OD"] / 2), c, (0.0, 1.0, 0.0), c, ax)
    revolve_gen(wp, prof(BRG608["ID"] / 2, mid - 1.0), c, (0.0, 1.0, 0.0), c, ax)


def build_bearing61904(wp):
    z0 = SHAFT["Z0"]
    mid = (BRG61904["OD"] / 2 + BRG61904["ID"] / 2) / 2.0
    w = BRG61904["W"]
    revolve_xz(wp, [(mid + 1.0, z0), (BRG61904["OD"] / 2, z0), (BRG61904["OD"] / 2, z0 + w),
                    (mid + 1.0, z0 + w), (mid + 1.0, z0)])
    revolve_xz(wp, [(BRG61904["ID"] / 2, z0), (mid - 1.0, z0), (mid - 1.0, z0 + w),
                    (BRG61904["ID"] / 2, z0 + w), (BRG61904["ID"] / 2, z0)])


def build_screw33(wp):
    s = FST["s33"]
    circle_extrude(wp, (s["xy"], s["xy"], s["z"]), s["d"] / 2, (0.0, 0.0, -1.0), s["ln"],
                   B_CREATE)


def _vz(wp, c, d, ln):
    circle_extrude(wp, c, d / 2, (0, 0, 1), ln, B_CREATE)


def build_v36(wp):
    s = FST["v36"]
    _vz(wp, (s["ax"], 0.0, s["z"]), s["d"], s["ln"])


def build_v37(wp):
    s = FST["v37"]
    a = math.radians(s["a0"])
    _vz(wp, (s["r"] * math.cos(a), s["r"] * math.sin(a), s["z"]), s["d"], s["ln"])


def build_v38(wp):
    s = FST["v38"]
    _vz(wp, (s["r"], 0.0, s["z"]), s["d"], s["ln"])


def build_b41(wp):
    s = FST["b41"]
    _vz(wp, (s["x"], s["y"], 0.0), s["d"], s["ln"])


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


def build_p45(wp):
    s = FST["p45"]
    a = math.radians(s["a0"])
    _vz(wp, (s["r"] * math.cos(a), s["r"] * math.sin(a), s["z"]), s["d"], s["ln"])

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
    Det("03", "Kryshka", "Крышка корпуса с бобышками упоров крена", _D + ".003", _M_AK6, _R_AL,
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
    Det("12", "Rama_kardana", "Рама кардана 610 с кронштейнами упоров тангажа", _D + ".012", _M_AK6, _R_AL,
        (0.0, 0.0, FRAME["Z0"]), build_frame, _pl("Рама кардана 610", [(0.0, 0.0, FRAME["Z0"])])),
    Det("14", "Korpus_opory", "Корпус опоры 520", _D + ".014", _M_30, _R_STEEL,
        (0.0, 0.0, H520["Z0"]), build_h520, _pl("Корпус опоры 520", [(0.0, 0.0, H520["Z0"])])),
    Det("15", "Val_320", "Вал 320 с упорами рыскания", _D + ".015", _M_30, _R_STEEL,
        (0.0, 0.0, SHAFT["Z0"]), build_shaft, _pl("Вал 320", [(0.0, 0.0, SHAFT["Z0"])])),
    Det("16", "Povodok", "Поводок рыскания", _D + ".016", _M_30, _R_STEEL,
        (0.0, 0.0, YAW["DOG_FL_Z"][0]), build_dog,
        _pl("Поводок", [(0.0, 0.0, YAW["DOG_FL_Z"][0])])),
    Det("17", "Stoyka", "Стойка пружин рыскания", _D + ".017", _M_AK6, _R_AL,
        (0.0, 0.0, YAW["FOOT_Z"][0]), build_stoyka,
        _pl("Стойка пружин", [(0.0, 0.0, YAW["FOOT_Z"][0])])),
    Det("18", "Pruzhina_ryskaniya", "Пружина рыскания (сжатия) 14×1,6, n=3,9, L=14", _D + ".018", _M_SPR, _R_SPR,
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
    Det("33", "Vint_M8x1x25_upornyy", "Винт М8×1×25.45Н.ГОСТ 11074-93 (упорный, крен)", "", "", _R_SPR,
        (FST["s33"]["xy"], FST["s33"]["xy"], FST["s33"]["z"]), build_screw33,
        _pl("Винт упорный М8х1х25 крен",
            [(sx * FST["s33"]["xy"], sy * FST["s33"]["xy"], FST["s33"]["z"])
             for sx in (1, -1) for sy in (1, -1)])),
    Det("36", "Vint_M4x10", "Винт М4×10.ГОСТ 11738-84", "", "", _R_SPR,
        (FST["v36"]["ax"], 0.0, FST["v36"]["z"]), build_v36,
        _pl("Винт М4х10", _ellipse_pts(FST["v36"]["ax"], FST["v36"]["ay"], FST["v36"]["z"], FST["v36"]["n"]))),
    Det("37", "Vint_M3x8", "Винт М3×8.ГОСТ 11738-84", "", "", _R_SPR,
        (FST["v37"]["r"] * math.cos(math.radians(FST["v37"]["a0"])),
         FST["v37"]["r"] * math.sin(math.radians(FST["v37"]["a0"])), FST["v37"]["z"]), build_v37,
        _pl("Винт М3х8", _circle_pts(FST["v37"]["r"], FST["v37"]["z"], FST["v37"]["n"], FST["v37"]["a0"]))),
    Det("38", "Vint_M2_5x8", "Винт М2,5×8.ГОСТ 11738-84", "", "", _R_SPR,
        (FST["v38"]["r"], 0.0, FST["v38"]["z"]), build_v38,
        _pl("Винт М2,5х8", _circle_pts(FST["v38"]["r"], FST["v38"]["z"], FST["v38"]["n"], FST["v38"]["a0"]))),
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
    Det("45", "Shtift_2x10", "Штифт 2m6×10.ГОСТ 3128-70", "", "", _R_SPR,
        (FST["p45"]["r"] * math.cos(math.radians(FST["p45"]["a0"])),
         FST["p45"]["r"] * math.sin(math.radians(FST["p45"]["a0"])), FST["p45"]["z"]), build_p45,
        _pl("Штифт 2х10", _circle_pts(FST["p45"]["r"], FST["p45"]["z"], FST["p45"]["n"], FST["p45"]["a0"]))),
    Det("52", "Kronshteyn_pina", "Кронштейн пина рыскания (на корпусе опоры 520)", "", _M_AK6, _R_AL,
        (YAW["SPR_CX"], YAW["KRT_Y"][0], YAW["SPR_Z"]), build_pin_bracket,
        _pl("Кронштейн пина", [(sx * YAW["SPR_CX"], YAW["KRT_Y"][0], YAW["SPR_Z"]) for sx in (1, -1)])),
    Det("53", "Pin_plunzher", "Пин-плунжер рыскания с головкой", "", _M_30, _R_STEEL,
        (YAW["SPR_CX"], YAW["LUG_Y"], YAW["SPR_Z"]), build_pin,
        _pl("Пин-плунжер", [(sx * YAW["SPR_CX"], YAW["LUG_Y"], YAW["SPR_Z"]) for sx in (1, -1)])),
    Det("54", "Stakan_verkhnij", "Стакан верхний телескопический", "", _M_AK6, _R_AL,
        (0.0, 0.0, UCUP["Z0"]), build_upper_cup,
        _pl("Стакан верхний", [(0.0, 0.0, UCUP["Z0"])])),
]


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

EXPR_ANG = dict(pitch="ugol_tangazh", roll="ugol_kren", yaw="ugol_ryskanie")
EXPR_LEN = dict(out="dlina_pruzhiny_paketa_osn", inn="dlina_pruzhiny_paketa_rez",
                yplus="dlina_pruzhiny_ryskaniya_X_plus", yminus="dlina_pruzhiny_ryskaniya_X_minus")


def mx2(a, b):
    return "((%s)+(%s)+abs((%s)-(%s)))/2" % (a, b, a, b)


def pad_ridge_points(n=12):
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
        self.angle = {}
        self.signs = {}

    def ex(self, name, formula):
        return self.asm.Expressions.CreateExpression("Number", "%s = %s" % (name, formula))

    def named_angle(self, con, name):
        try:
            self.asm.Expressions.Rename(con.Expression, name)
        except Exception:
            pass
        return con.Expression.Name

    def set_angles(self, **vals):
        for key, v in vals.items():
            con = self.angle[key][1]
            con.ExpressionDriven = False
            con.Expression.Value = float(v)
        self.solve()

    def drag_mode(self, on=True):
        for key in ("pitch", "roll", "yaw"):
            self.angle[key][1].ExpressionDriven = on
        self.solve()

    def calibrate(self):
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
            elif key == "pitch":
                self.signs["pitch_tip_x"] = m.Zx > 0
            else:
                self.signs["roll_tip_y"] = m.Zy > 0
            con.Expression.Value = 0.0
        self.solve()

    def make_movable(self, ang_pitch, ang_roll, ang_yaw, dist_plunger, dist_pin):
        A = self.named_angle(ang_pitch, EXPR_ANG["pitch"])
        B = self.named_angle(ang_roll, EXPR_ANG["roll"])
        T = self.named_angle(ang_yaw, EXPR_ANG["yaw"])
        self.angle = dict(pitch=(A, ang_pitch), roll=(B, ang_roll), yaw=(T, ang_yaw))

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

        t = "abs(%s)" % T
        self.ex("khod_kromka_golovki", "%.4f*tan(%s)+%.4f*(1/cos(%s)-1)" % (PIN_CONTACT, t, LUG_Y0, t))
        self.ex("khod_rebro_upora", "%.4f*sin(%s)+%.4f*(cos(%s)-1)" % (LUG_X1, t, LUG_Y0, t))
        self.ex("khod_pina", mx2("khod_kromka_golovki", "khod_rebro_upora"))
        self.calibrate()
        cp, cm = (">", "<") if self.signs.get("yaw_pin_plus", True) else ("<", ">")
        self.ex("khod_pin_X_plus", "if (%s %s 0) (khod_pina) else (0)" % (T, cp))
        self.ex("khod_pin_X_minus", "if (%s %s 0) (khod_pina) else (0)" % (T, cm))
        self.ex("rasstoyanie_pin_X_plus", "%.4f-khod_pin_X_plus" % PIN_BASE)
        self.ex("rasstoyanie_pin_X_minus", "%.4f-khod_pin_X_minus" % PIN_BASE)
        dist_pin[1.0].SetExpression("rasstoyanie_pin_X_plus")
        dist_pin[-1.0].SetExpression("rasstoyanie_pin_X_minus")
        self.ex(EXPR_LEN["out"], "%.4f-osadka_plunzhera" % SPR_OUT["L"])
        self.ex(EXPR_LEN["inn"], "%.4f-osadka_plunzhera" % SPR_IN["L"])
        self.ex(EXPR_LEN["yplus"], "%.4f-khod_pin_X_plus" % YAW["SPR_L0"])
        self.ex(EXPR_LEN["yminus"], "%.4f-khod_pin_X_minus" % YAW["SPR_L0"])

        for key, lim in (("pitch", LIM["pitch"]), ("roll", LIM["roll"]), ("yaw", LIM["yaw"])):
            con = self.angle[key][1]
            con.LowerLimitRightHandSide = "%g" % (-lim)
            con.UpperLimitRightHandSide = "%g" % lim
            con.LowerLimitEnabled = True
            con.UpperLimitEnabled = True

        self.drag_mode(True)
        return self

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
        c = self._start(ctype)
        for (l, g, ax) in found:
            c.CreateConstraintReference(l.comp, l.occ(g), bool(ax), False)
        if value is not None:
            c.Expression.SetFormula("%.6g" % value)
        return c

    def fix(self, l):
        c = self._start(self.CT.Fix)
        c.CreateConstraintReference(l.comp, l.occ_any(), False, False)
        return c

    def bond(self, lks):
        c = self._start(self.CT.Bond)
        for l in lks:
            c.CreateConstraintReference(l.comp, l.occ_any(), False, False)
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
        housing, frame, plate, h520, shaft = self.lk("01"), self.lk("12"), self.lk("08"), self.lk("14"), self.lk("15")
        bush, plunger = self.lk("05"), self.lk("07")
        brg = {"Y+": self.lk("30", 2), "Y-": self.lk("30", 3), "X+": self.lk("30", 0), "X-": self.lk("30", 1)}
        brg6 = (self.lk("31", 0), self.lk("31", 1))

        for uid in ("01", "02", "03", "04", "05", "06", "10", "11", "33", "36", "41"):
            for i in range(self.count(uid)):
                self.fix(self.lk(uid, i))

        self.bond(self.group("12"))
        self.bond(self.group("08", "09", "14", "17", "37", "38", "45"))
        self.bond([self.lk("52", 0), self.lk("52", 1), self.lk("14")])
        self.bond(self.group("15", "16", "24", "25", "28", "29", "43", "44"))
        self.bond(self.group("07", "54"))
        self.bond([self.lk("53", 0), self.lk("18", 0)])
        self.bond([self.lk("53", 1), self.lk("18", 1)])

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
                (CT.Fit, [(b, b.cyl(BRG61904["OD"] / 2, Z, (0.0, 0.0, zb), 4.5), None),
                          (h520, h520.cyl(H520["BORE"] / 2, Z, (0.0, 0.0, zb), 4.5), None)], None),
                (CT.Fit, [(shaft, shaft.cyl(SHAFT["D"] / 2, Z, (0.0, 0.0, zb), 4.5), None),
                          (b, b.cyl(BRG61904["ID"] / 2, Z, (0.0, 0.0, zb), 4.5), None)], None)]

        zb0 = SHAFT["Z0"] + BRG61904["W"] / 2
        zb1 = 99.5 + BRG61904["W"] / 2
        first = (pitch_side(1.0, brg["Y+"]) + roll_side(1.0, brg["X+"])
                 + yaw_seat(brg6[0], zb0)
                 + [(CT.Distance, [(brg6[0], brg6[0].plane((0.0, 0.0, -1.0), (0.0, 0.0, SHAFT["Z0"])), None),
                                   (h520, h520.plane((0.0, 0.0, -1.0), (0.0, 0.0, H520["Z0"])), None)],
                    SHAFT["Z0"] - H520["Z0"]),
                    (CT.Touch, [(shaft, shaft.plane(Z, (0.0, 0.0, SHAFT["Z1"])), None),
                                (h520, h520.plane(Z, (0.0, 0.0, H520["Z1"])), None)], None)])
        for item in first:
            self.add(*item)
        ang_pitch = self.add(CT.Angle, [(housing, housing.plane(Z, (0.0, 0.0, HOUS["Z1"]))),
                                        (frame, frame.plane(Z, (0.0, 0.0, FRAME["Z1"])))])
        ang_roll = self.add(CT.Angle, [(frame, frame.plane(Z, (0.0, 0.0, FRAME["Z1"]))),
                                       (plate, plate.plane(Z, (0.0, 0.0, PLATE["Z1"])))])
        ang_yaw = self.add(CT.Angle, [(h520, h520.plane(Y, (0.0, FRIN["OUT_Y"] - FRIN["WALL"] - FRIN["SLOT_CLR"],
                                                            H520["FL_Z0"]))),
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
        self.solve()

        self.try_each(pitch_side(-1.0, brg["Y-"]) + roll_side(-1.0, brg["X-"]) + yaw_seat(brg6[1], zb1))

        z_want = zb1 - BRG61904["W"] / 2

        def bearing_z():
            return self.comps[("31", 1)][0].GetPosition()[0].Z

        mark = self.s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "kin_axial")
        n0 = len(self.cons)
        c_ax = self.add(CT.Distance, [(brg6[1], brg6[1].plane(Z, (0.0, 0.0, zb1 + BRG61904["W"] / 2))),
                                      (h520, h520.plane(Z, (0.0, 0.0, H520["Z1"])))], -0.5)
        self.solve()
        if abs(bearing_z() - z_want) > 0.05:
            c_ax.Expression.SetFormula("0.5")
            self.solve()
        if abs(bearing_z() - z_want) > 0.05:
            self.s.UndoToMark(mark, None)
            self.s.DeleteUndoMark(mark, None)
            del self.cons[n0:]
            self.solve()
        else:
            self.s.DeleteUndoMark(mark, None)
        return self.make_movable(ang_pitch, ang_roll, ang_yaw, dist_plunger, dist_pin)


def main():
    s = NXOpen.Session.GetSession()
    ap = os.path.join(OUT_DIR, ASSY_NAME + ".prt")
    names = [d.fname for d in DETS] + [ASSY_NAME + ".prt"]

    def locked():
        out = []
        for fn in names:
            p = os.path.join(OUT_DIR, fn)
            if not os.path.exists(p):
                continue
            try:
                fd = os.open(p, os.O_RDWR)
                os.close(fd)
            except OSError:
                out.append(fn)
        return out

    if locked():
        try:
            s.Parts.CloseAll(NXOpen.BasePart.CloseWholeTree.FalseValue,
                             NXOpen.BasePart.CloseModified.CloseModified, None)
        except Exception:
            pass
        rest = locked()
        if rest:
            raise RuntimeError("файлы заняты, закройте их в NX: %s" % ", ".join(rest))
    for fn in ("IMRUV_p18_Pruzhina_ryskaniya_2.prt",):
        p = os.path.join(OUT_DIR, fn)
        if os.path.exists(p):
            try:
                os.remove(p)
            except OSError as e:
                raise RuntimeError("не удалось удалить %s (закройте его в NX): %s" % (fn, e))

    def replace(p, what):
        if os.path.exists(p):
            try:
                os.remove(p)
            except OSError as e:
                raise RuntimeError("не удалось заменить %s (закройте его в NX): %s" % (what, e))

    for d in DETS:
        p = os.path.join(OUT_DIR, d.fname)
        _OFS[0], _OFS[1], _OFS[2] = d.origin
        _ACTIVE[0] = None
        replace(p, d.fname)
        wp = s.Parts.NewDisplay(p, NXOpen.Part.Units.Millimeters)
        d.nxpart = wp
        d.builder(wp)
        reset_wcs(wp)
        set_density(wp, d.rho)
        set_part_attrs(wp, d.designation, d.name, d.material)
        wp.Save(NXOpen.BasePart.SaveComponents.TrueValue, NXOpen.BasePart.CloseAfterSave.FalseValue)

    replace(ap, ASSY_NAME + ".prt")
    asm = s.Parts.NewDisplay(ap, NXOpen.Part.Units.Millimeters)
    comps = {}
    for d in DETS:
        for i, (R, target, iname) in enumerate(d.places):
            res = asm.ComponentAssembly.AddComponent(d.nxpart, "MODEL", iname,
                                                     NXOpen.Point3d(*target), mat_of(R), -1)
            comp = res[0] if isinstance(res, (tuple, list)) else res
            comps[(d.uid, i)] = (comp, R, target)
    set_part_attrs(asm, ASSY_NO, "ИМРУВ. Узел механический. Сборка", "")
    reset_wcs(asm)
    Sborka(s, asm, comps).build()
    asm.Save(NXOpen.BasePart.SaveComponents.TrueValue, NXOpen.BasePart.CloseAfterSave.FalseValue)


if __name__ == "__main__":
    main()
