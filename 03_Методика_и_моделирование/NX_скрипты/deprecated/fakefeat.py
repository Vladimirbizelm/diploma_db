"""Построения фальшивой NX: выдавки, тела вращения, логические операции, пружины, опорная система
координат и установка модулей NXOpen (install()).

Тело — список «твёрдых» узлов; узел — призма (контур сечения, выдавленный на
отрезок вдоль направления), тело вращения, труба по ломаной либо результат
логической операции.  Для любого узла можно проверить принадлежность набора
точек и получить габаритную коробку — этого хватает стенду, чтобы сравнить
геометриию деталей между сценариями.
"""
import math
import sys
import types

import numpy as np

import fakenx as F
import fakesk
from fakenx import (NXException, NXObject, P3, V3, M3, Any, Collection, t3, unit, rows_of, rows_of_xform,
                    flag, ev, enum_type, Curve, Helix, Spline, samples_of, DatumPlane, DatumAxis, Point,
                    CartesianCoordinateSystem, Xform)
from fakesk import in_poly, Sketch, SketchCollection

(BooleanType, _bt) = enum_type("BooleanType", "Create", "Unite", "Subtract", "Intersect")
B_CREATE, B_UNITE, B_SUBTRACT, B_INTERSECT = _bt
(BodyStyle, _bs) = enum_type("BodyStyle", "Solid", "Sheet", "SolidBody")
(FeatureBoolType, _fb) = enum_type("BooleanType", "Unite", "Subtract", "Intersect")
(LengthMethods, _lm) = enum_type("LengthMethods", "Limits", "Turns")
(TurnDirections, _td) = enum_type("TurnDirections", "RightHand", "LeftHand")
(SizeOptions, _so) = enum_type("SizeOptions", "Radius", "Diameter")
(MarkVisibility, _mv) = enum_type("MarkVisibility", "Invisible", "Visible")
(UpdateOption, _uo) = enum_type("UpdateOption", "WithinModeling", "WithinTeam")
(Units, _un) = enum_type("Units", "Millimeters", "Inches")
(SaveComponents, _sc) = enum_type("SaveComponents", "TrueValue", "FalseValue")
(CloseAfterSave, _ca) = enum_type("CloseAfterSave", "TrueValue", "FalseValue")
(CloseWholeTree, _cw) = enum_type("CloseWholeTree", "TrueValue", "FalseValue")
(CloseModified, _cm) = enum_type("CloseModified", "CloseModified", "UseResponses", "DoNotClose")
(SketchViewReorient, _sr) = enum_type("SketchViewReorient", "FalseValue", "TrueValue")
(SectionMode, _sm) = enum_type("Mode", "Create", "Edit")
(UpdateOption2, _up) = enum_type("Option", "Now", "WhenDisplayed", "Unspecified")
(ConstraintTypePos, _ctp) = enum_type("Type", "Fix", "Fit", "TouchAlign", "Distance", "Angle", "Bond",
                                     "Center", "InferAlign", "Parallel", "Perpendicular")
(SolverStatus, _ss) = enum_type("SolverStatus", "Solved", "OutOfDate", "OverConstrained", "Rejected")


class Exp(object):
    """Выражение построителя (Value — число, SetFormula — задание формулы)."""

    def __init__(self, v=0.0):
        self._v = float(v)
        self.Name = ""

    @property
    def Value(self):
        return self._v

    @Value.setter
    def Value(self, v):
        self._v = float(v)

    def SetFormula(self, f):
        self._v = float(f)

    @property
    def Formula(self):
        return repr(self._v)

    def SetRightHandSide(self, f):
        self._v = float(f)

    @property
    def RightHandSide(self):
        return repr(self._v)


def _dir_of(d):
    if d is None:
        raise NXException("направление не задано")
    return unit(d.Vector if isinstance(d, F.Direction) else d)


def _near(a, b):
    return abs(a[0] - b[0]) < 1e-5 and abs(a[1] - b[1]) < 1e-5


def loops_of(curves, o, X, Y):
    """Замкнутые контуры сечения в координатах плоскости (чётно-нечётная заливка)."""
    polys = []
    for c in curves:
        polys.append([(float((p - o).dot(X)), float((p - o).dot(Y))) for p in samples_of(c)])
    loops, openp = [], []
    for pts in polys:
        if len(pts) > 2 and _near(pts[0], pts[-1]):
            loops.append(pts[:-1])
        elif len(pts) >= 2:
            openp.append(pts)
    used = [False] * len(openp)
    for i in range(len(openp)):
        if used[i]:
            continue
        used[i] = True
        chain = list(openp[i])
        for _ in range(len(openp) + 1):
            if _near(chain[0], chain[-1]):
                break
            found = False
            for j in range(len(openp)):
                if used[j]:
                    continue
                q = openp[j]
                if _near(chain[-1], q[0]):
                    chain += q[1:]
                elif _near(chain[-1], q[-1]):
                    chain += list(reversed(q))[1:]
                else:
                    continue
                used[j] = True
                found = True
                break
            if not found:
                break
        if _near(chain[0], chain[-1]) and len(chain) >= 3:
            loops.append(chain[:-1])
        else:
            raise NXException("контур сечения не замкнут")
    return loops


class Prism(object):
    def __init__(self, loops, o, X, Y, n, lo, hi):
        self.loops = [np.array(l, dtype=float) for l in loops if len(l) >= 3]
        self.o, self.X, self.Y, self.n = o, X, Y, unit(n)
        self.lo, self.hi = min(lo, hi), max(lo, hi)
        if not self.loops:
            raise NXException("контур сечения пуст")

    def inside(self, P):
        d = P - self.o
        h = d.dot(self.n)
        res = (h >= self.lo - 1e-7) & (h <= self.hi + 1e-7)
        idx = np.nonzero(res)[0]
        if len(idx) == 0:
            return res
        d = d[idx]
        u = d.dot(self.X)
        v = d.dot(self.Y)
        reg = np.zeros(len(idx), dtype=bool)
        for lp in self.loops:
            reg ^= in_poly(u, v, lp)
        res[idx] = reg
        return res

    def box(self):
        pts = np.array([self.o + a * self.X + b * self.Y + h * self.n
                        for lp in self.loops for (a, b) in lp for h in (self.lo, self.hi)])
        return tuple(pts.min(axis=0)) + tuple(pts.max(axis=0))


def _perp(ad):
    a = np.array([1.0, 0.0, 0.0]) if abs(ad[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    e1 = unit(a - float(a.dot(ad)) * ad)
    return e1, np.cross(ad, e1)


class Revolve(object):
    """Профиль в координатах (вдоль оси, радиус), повернутый на полный оборот."""

    def __init__(self, loops, ao, ad):
        self.loops = [np.array(l, dtype=float) for l in loops if len(l) >= 3]
        self.ao, self.ad = ao, unit(ad)
        if not self.loops:
            raise NXException("контур сечения пуст")

    def inside(self, P):
        d = P - self.ao
        t = d.dot(self.ad)
        q = d - t[:, None] * self.ad
        r = np.sqrt((q * q).sum(axis=1))
        res = np.zeros(len(P), dtype=bool)
        for lp in self.loops:
            res ^= in_poly(t, r, lp)
        return res

    def box(self):
        e1, e2 = _perp(self.ad)
        pts = []
        for k in range(72):
            a = 2.0 * math.pi * k / 72.0
            rad = math.cos(a) * e1 + math.sin(a) * e2
            pts += [self.ao + t * self.ad + r * rad for lp in self.loops for (t, r) in lp]
        pts = np.array(pts)
        return tuple(pts.min(axis=0)) + tuple(pts.max(axis=0))


class Tube(object):
    def __init__(self, pts, r):
        self.pts = np.array([t3(p) for p in pts], dtype=float)
        self.r = float(r)
        if len(self.pts) < 2:
            raise NXException("путь трубы пуст")

    def box(self):
        return tuple(self.pts.min(axis=0) - self.r) + tuple(self.pts.max(axis=0) + self.r)

    def inside(self, P):
        res = np.zeros(len(P), dtype=bool)
        b = self.box()
        idx = np.nonzero(np.all((P >= np.array(b[:3]) - 1e-6) & (P <= np.array(b[3:]) + 1e-6), axis=1))[0]
        if len(idx) == 0:
            return res
        Q = P[idx]
        a = self.pts[:-1]
        d = self.pts[1:] - a
        dd = (d * d).sum(axis=1)
        dd[dd < 1e-18] = 1e-18
        d2 = np.full(len(idx), 1e30)
        for i in range(len(a)):
            t = ((Q - a[i]).dot(d[i])) / dd[i]
            t = np.clip(t, 0.0, 1.0)
            diff = Q - (a[i] + t[:, None] * d[i])
            d2 = np.minimum(d2, (diff * diff).sum(axis=1))
        res[idx] = d2 <= self.r * self.r
        return res


class Ref(object):
    """Набор узлов-инструментов логической операции (объединение)."""

    def __init__(self, nodes):
        self.nodes = list(nodes)

    def inside(self, P):
        res = np.zeros(len(P), dtype=bool)
        for n in self.nodes:
            idx = np.nonzero(~res)[0]
            if len(idx) == 0:
                break
            res[idx] = n.inside(P[idx])
        return res

    def box(self):
        bs = [n.box() for n in self.nodes if self.nodes]
        if not bs:
            return (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        lo = np.min([b[:3] for b in bs], axis=0)
        hi = np.max([b[3:] for b in bs], axis=0)
        return tuple(lo) + tuple(hi)


class Node(object):
    def __init__(self, kind, a=None, b=None):
        self.kind, self.a, self.b = kind, a, list(b or [])

    def inside(self, P):
        if self.kind == "prim":
            return self.a.inside(P)
        m = self.a.inside(P)
        if self.kind == "sub":
            for t in self.b:
                idx = np.nonzero(m)[0]
                if len(idx):
                    m[idx] &= ~t.inside(P[idx])
            return m
        for t in self.b:
            idx = np.nonzero(m)[0]
            if len(idx) == 0:
                return m
            keep = t.inside(P[idx])
            m = np.zeros(len(P), dtype=bool)
            m[idx[keep]] = True
        return m

    def box(self):
        if self.kind == "prim":
            return self.a.box()
        if self.kind == "sub":
            return self.a.box()
        b = self.a.box()
        lo, hi = list(b[:3]), list(b[3:])
        for t in self.b:
            tb = t.box()
            lo = [max(lo[k], tb[k]) for k in range(3)]
            hi = [min(hi[k], tb[k + 3]) for k in range(3)]
        return tuple(lo) + tuple(hi)


def solid_box(body):
    bs = [n.box() for n in body.solids]
    if not bs:
        return (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    lo = np.min([b[:3] for b in bs], axis=0)
    hi = np.max([b[3:] for b in bs], axis=0)
    return tuple(lo) + tuple(hi)


class Body(NXObject):
    Null = None

    def __init__(self, part, nodes=None):
        NXObject.__init__(self, part)
        self.solids = list(nodes or [])
        self.Density = 0.0

    def GetBoundingBox(self):
        if flag("bbox_raises"):
            raise NXException("габариты тела не прочитаны")
        return solid_box(self)

    def GetFaces(self):
        return []

    def _unite(self, node):
        self.solids.append(node)

    def _subtract(self, tools):
        self.solids = [Node("sub", s, [Ref(tools)]) for s in self.solids]

    def _intersect(self, tools):
        self.solids = [Node("int", s, [Ref(tools)]) for s in self.solids]


F.SNAP_TYPES.append((Body, "solids"))


class BodyCollection(Collection):
    def __init__(self, part):
        Collection.__init__(self, part, Body)


class Feature(NXObject):
    Null = None
    BooleanType = FeatureBoolType

    def __init__(self, part, bodies=None, ents=None, name=None):
        NXObject.__init__(self, part, name)
        self._bodies = list(bodies or [])
        self._ents = list(ents or [])

    def GetBodies(self):
        return [b for b in self._bodies if b._alive]

    def GetEntities(self):
        return list(self._ents)


class BooleanFeature(Feature):
    pass


class DatumCsysFeature(Feature):
    pass


class HelixFeature(Feature):
    pass


class Limit(object):
    """Предел выдавки/вращения: Value — выражение (Value, SetFormula, Formula)."""

    def __init__(self, v=0.0):
        self.Value = Exp(v)
        self.Option = None


class Limits(object):
    def __init__(self):
        self.StartExtend = Limit(0.0)
        self.EndExtend = Limit(0.0)


class BoolOp(object):
    def __init__(self):
        self.Type = B_CREATE
        self.targets = []

    def SetTargetBodies(self, bodies):
        self.targets = list(bodies)


class FeatureOptions(object):
    def __init__(self):
        self.BodyStyle = _bs[0]


class Section(object):
    def __init__(self):
        self.curves = []
        self.help = (0.0, 0.0, 0.0)

    def AddToSection(self, rules, seed, n1, n2, pt, mode, *a):
        for r in rules:
            self.curves += list(r.curves)
        self.help = t3(pt)


class ScRule(object):
    def __init__(self, curves=None, bodies=None):
        self.curves = list(curves or [])
        self.bodies = list(bodies or [])


class ScRuleFactory(object):
    def CreateRuleCurveDumb(self, curves, *a):
        return ScRule(curves=curves)

    def CreateRuleBodyDumb(self, bodies, *a):
        return ScRule(bodies=bodies)


class ScCollector(object):
    def __init__(self):
        self.rules = []

    def AddRules(self, rules):
        self.rules += list(rules)

    def bodies(self):
        out = []
        for r in self.rules:
            out += [b for b in r.bodies if b._alive]
        return out


def _apply(part, node, op):
    """Результат построения по типу логической операции; тела-инструменты поглощаются.

    Тип операции сравнивается по имени: в NX это разные перечисления с одинаковыми членами."""
    kind = getattr(op.Type, "_n", None)
    if kind == "Create":
        if op.targets:
            raise NXException("для операции «создать» тело-цель не задаётся")
        b = Body(part, [node])
        return Feature(part, [b])
    tg = op.targets
    if not tg:
        raise NXException("не задано тело-цель")
    for t in tg:
        if not t._alive:
            raise NXException("тело-цель удалено")
    if kind == "Unite":
        for t in tg:
            t._unite(node)
    elif kind == "Subtract":
        for t in tg:
            t._subtract([node])
    elif kind == "Intersect":
        for t in tg:
            t._intersect([node])
    else:
        raise NXException("неизвестный тип логической операции")
    return Feature(part, list(tg))


class ExtrudeBuilder(object):
    def __init__(self, part):
        self._part = part
        self._destroyed = False
        self.Section = None
        self.Direction = None
        self.Limits = Limits()
        self.BooleanOperation = BoolOp()
        self.FeatureOptions = FeatureOptions()

    def Destroy(self):
        self._destroyed = True

    def CommitFeature(self):
        if self._destroyed:
            raise NXException("построитель уничтожен")
        curves = list(self.Section.curves)
        sk = curves[0].geo.sk
        loops = loops_of(curves, sk.o, sk.X, sk.Y)
        lo = self.Limits.StartExtend.Value.Value
        hi = self.Limits.EndExtend.Value.Value
        if flag("limits_clamped"):
            lo, hi = min(0.0, lo), max(0.0, hi)
        prim = Prism(loops, sk.o, sk.X, sk.Y, _dir_of(self.Direction), lo, hi)
        ev("extrude")
        return _apply(self._part, Node("prim", prim), self.BooleanOperation)


class RevolveBuilder(object):
    def __init__(self, part):
        self._part = part
        self._destroyed = False
        self.Section = None
        self.Axis = None
        self.Limits = Limits()
        self.Tolerance = 0.0
        self.BooleanOperation = BoolOp()

    def Destroy(self):
        self._destroyed = True

    def CommitFeature(self):
        if self._destroyed:
            raise NXException("построитель уничтожен")
        curves = list(self.Section.curves)
        sk = curves[0].geo.sk
        loops2 = loops_of(curves, sk.o, sk.X, sk.Y)
        ao = np.array(t3(self.Axis.Origin), dtype=float)
        ad = _dir_of(self.Axis._vec())
        loops = []
        for lp in loops2:
            poly = []
            for (u, v) in lp:
                p = sk.o + u * sk.X + v * sk.Y
                d = p - ao
                t = float(d.dot(ad))
                poly.append((t, float(np.linalg.norm(d - t * ad))))
            loops.append(poly)
        prim = Revolve(loops, ao, ad)
        ev("revolve")
        return _apply(self._part, Node("prim", prim), self.BooleanOperation)


class BooleanBuilder(object):
    def __init__(self, part):
        self._part = part
        self.Operation = None
        self.TargetBodyCollector = None
        self.ToolBodyCollector = None

    def Destroy(self):
        pass

    def CommitFeature(self):
        tg = self.TargetBodyCollector.bodies()
        tools = self.ToolBodyCollector.bodies()
        if not tg:
            raise NXException("не задано тело-цель")
        op = BoolOp()
        op.Type = self.Operation
        op.targets = tg
        if self.Operation is B_UNITE:
            for t in tg:
                for tool in tools:
                    t.solids.extend(tool.solids)
            feat = Feature(self._part, list(tg))
        else:
            nodes = [Node("prim", Ref([n for tool in tools for n in tool.solids]))]
            feat = _apply(self._part, nodes[0], op)
        for tool in tools:
            tool._die()
        ev("boolean")
        return feat


class _Law(object):
    def __init__(self):
        self.Value = Exp(0.0)


class HelixBuilder(object):
    def __init__(self, part):
        self._part = part
        self.StartAngle = Exp(0.0)
        self.SizeOption = _so[0]
        self.SizeLaw = _Law()
        self.PitchLaw = _Law()
        self.LengthMethod = _lm[1]
        self.Turns = Exp(0.0)
        self.TurnDirection = _td[0]
        self.CoordinateSystem = None

    def Destroy(self):
        pass

    def CommitFeature(self):
        if flag("helix_fail"):
            raise NXException("спираль не построена")
        cs = self.CoordinateSystem
        o = np.array(t3(cs.Origin), dtype=float)
        X, Y, Z = rows_of(cs)
        n = self.Turns.Value
        r = self.SizeLaw.Value.Value
        pitch = self.PitchLaw.Value.Value
        pts = []
        for i in range(int(round(n * 36)) + 1):
            t = i / 36.0
            a = 2.0 * math.pi * t
            pts.append(o + r * math.cos(a) * X + r * math.sin(a) * Y + pitch * t * Z)
        sp = Helix(self._part, pts)
        return Feature(self._part, [], [sp])


class SweepBuilder(object):
    def __init__(self, part):
        self._part = part
        self.Section = Section()
        self.Guide = Section()
        self.BooleanOperation = BoolOp()
        self.FeatureOptions = FeatureOptions()

    def Destroy(self):
        pass

    def CommitFeature(self):
        if flag("sweep_fail"):
            raise NXException("тело по траектории не построено")
        c = self.Section.curves[0]
        g = c.geo
        sk = g.sk
        r = float(sk.P[g.off + 2])
        guide = self.Guide.curves[0]
        return _apply(self._part, Node("prim", Tube(guide.pts, r)), self.BooleanOperation)


class TubeBuilder(object):
    def __init__(self, part):
        self._part = part
        self.PathSection = Section()
        self.OuterDiameter = Exp(0.0)
        self.InnerDiameter = Exp(0.0)
        self.Tolerance = 0.0
        self.BooleanOption = BoolOp()

    def Destroy(self):
        pass

    def CommitFeature(self):
        if flag("tube_fail"):
            raise NXException("труба не построена")
        sp = self.PathSection.curves[0]
        return _apply(self._part, Node("prim", Tube(sp.pts, self.OuterDiameter.Value / 2.0)),
                      self.BooleanOption)


_DATUM_PLANES = (("XY", ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))),
                  ("XZ", ((-1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0))),
                  ("YZ", ((0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0))))
_DATUM_AXES = (("X", (1.0, 0.0, 0.0)), ("Y", (0.0, 1.0, 0.0)), ("Z", (0.0, 0.0, 1.0)))


class DatumCsysBuilder(object):
    def __init__(self, part):
        self._part = part
        self._objs = []

    def Destroy(self):
        pass

    def Commit(self):
        if flag("csys_commit_fail"):
            raise NXException("базовая система координат не создана")
        p = self._part
        objs = []
        for nm, rows in _DATUM_PLANES:
            objs.append(DatumPlane(p, (0.0, 0.0, 0.0), rows, "DATUM_CSYS(0) %s plane" % nm, True))
        for nm, d in _DATUM_AXES:
            objs.append(DatumAxis(p, (0.0, 0.0, 0.0), d, "DATUM_CSYS(0) %s axis" % nm, True))
        objs.append(Point(p, (0.0, 0.0, 0.0), "DATUM_CSYS(0)", True))
        self._objs = objs
        ev("datum_csys")
        return DatumCsysFeature(p)

    def GetCommittedObjects(self):
        if flag("csys_no_objects"):
            return []
        return list(self._objs)


class FeatureCollection(Collection):
    def __init__(self, part):
        Collection.__init__(self, part, Feature)

    def CreateExtrudeBuilder(self, *a):
        return ExtrudeBuilder(self._part)

    def CreateRevolveBuilder(self, *a):
        return RevolveBuilder(self._part)

    def CreateBooleanBuilderUsingCollector(self, *a):
        return BooleanBuilder(self._part)

    def CreateHelixBuilder(self, *a):
        return HelixBuilder(self._part)

    def CreateSweepAlongGuideBuilder(self, *a):
        return SweepBuilder(self._part)

    def CreateTubeBuilder(self, *a):
        return TubeBuilder(self._part)

    def CreateDatumCsysBuilder(self, *a):
        if flag("csys_fail"):
            raise NXException("построитель базовой системы координат недоступен")
        return DatumCsysBuilder(self._part)


class SectionCollection(object):
    def __init__(self, part):
        self._part = part

    def CreateSection(self, *a):
        return Section()


class ScCollectorCollection(object):
    def __init__(self, part):
        self._part = part

    def CreateCollector(self, *a):
        return ScCollector()


class _PtSlope(object):
    def __init__(self):
        self.Point = [0.0, 0.0, 0.0]
        self.Slope = [0.0, 0.0, 1.0]
        self.Crvatr = [0.0, 0.0, 0.0]
        self.SlopeType = 0
        self.CrvatrType = 0


class _UFCurve(object):
    def PtSlopeCrvatr(self, *a):
        return _PtSlope()

    def CreateSplineThruPts(self, *a):
        arr = [x for x in a if isinstance(x, (list, tuple)) and x and hasattr(x[0], "Point")]
        if not arr:
            raise NXException("точки сплайна не заданы")
        sp = Spline(F.CURRENT_PART[0], [p.Point for p in arr[0]])
        return sp._tag


class UFSession(object):
    _inst = None

    def __init__(self):
        self.Curve = _UFCurve()

    @staticmethod
    def GetUFSession():
        if UFSession._inst is None:
            UFSession._inst = UFSession()
        return UFSession._inst

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        return Any(name)


class _Tagged(object):
    @staticmethod
    def GetTaggedObject(tag):
        return F.TAGS.get(tag)


class Session(object):
    @staticmethod
    def GetSession():
        return F._SESSION

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        return Any(name)


class _Parts(object):
    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        return Any(name)

    def NewDisplay(self, path, units=None):
        part = F.Part(path, units)
        part.Sketches = SketchCollection(part)
        part.Features = FeatureCollection(part)
        part.Sections = SectionCollection(part)
        part.ScRuleFactory = ScRuleFactory()
        part.ScCollectors = ScCollectorCollection(part)
        part.Bodies = BodyCollection(part)
        F.CURRENT_PART[0] = part
        return part


class _GeometricUtilities(object):
    BooleanOperation = type("BooleanOperation", (), {"BooleanType": BooleanType})
    FeatureOptions = type("FeatureOptions", (), {"BodyStyle": BodyStyle})


class _Positioning(object):
    Constraint = type("Constraint", (), {"Type": ConstraintTypePos, "SolverStatus": SolverStatus})


class _HelixNS(object):
    LengthMethods = LengthMethods
    TurnDirections = TurnDirections
    SizeOptions = SizeOptions


def install():
    """Подменяет модули NXOpen фальшивыми и очищает состояние."""
    F.reset()
    fakesk.Sketch._n = 0
    nx = types.ModuleType("NXOpen")
    nx.Point3d, nx.Vector3d, nx.Matrix3x3 = P3, V3, M3
    nx.NXObject = NXObject
    NXObject.Null = None
    nx.Curve = Curve
    nx.Session = Session
    Session.MarkVisibility = MarkVisibility
    nx.Sketch = Sketch
    nx.SketchViewReorient = SketchViewReorient
    nx.SmartObject = type("SmartObject", (), {"UpdateOption": UpdateOption})
    nx.Update = type("Update", (), {"Option": UpdateOption2})
    nx.Section = type("Section", (), {"Mode": SectionMode})
    nx.Part = type("Part", (), {"Units": Units})
    nx.BasePart = type("BasePart", (), {"SaveComponents": SaveComponents, "CloseAfterSave": CloseAfterSave,
                                         "CloseWholeTree": CloseWholeTree, "CloseModified": CloseModified})
    nx.TaggedObjectManager = _Tagged
    for name in ("Features", "GeometricUtilities", "Positioning", "UF"):
        mod = types.ModuleType("NXOpen." + name)
        setattr(nx, name, mod)
        sys.modules["NXOpen." + name] = mod
    nx.Features.Feature = Feature
    nx.Features.BooleanFeature = BooleanFeature
    nx.Features.Helix = Helix
    nx.Features.HelixBuilder = _HelixNS
    nx.Features.HelixBuilderTurnDirections = TurnDirections
    nx.Features.HelixBuilderSizeOptions = SizeOptions
    nx.GeometricUtilities.BooleanOperation = _GeometricUtilities.BooleanOperation
    nx.GeometricUtilities.FeatureOptions = _GeometricUtilities.FeatureOptions
    nx.Positioning.Constraint = _Positioning.Constraint
    nx.UF.UFSession = UFSession
    nx._Parts = _Parts
    sys.modules["NXOpen"] = nx
    F._SESSION = F.SessionObject()
    F._SESSION.Parts = _Parts()
    return nx
