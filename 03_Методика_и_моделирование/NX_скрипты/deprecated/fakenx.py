"""Ядро фальшивого NXOpen для стенда эскизов (без реальной NX).

Здесь: точки/векторы/матрицы, журнал отмены (метки, UndoToMark/DeleteUndoMark,
«мёртвые» объекты после отмены, восстановление параметров эскизов), детали и их
коллекции, кривые, опорные объекты.  Решатель эскизов — в fakesk.py, построения —
в fakefeat.py, установка модулей NXOpen — fakefeat.install().

Флаги сценария (SC) включают разные варианты поведения настоящей NX.
"""
import math

import numpy as np

SC = {}
EVENTS = {}
SNAP_TYPES = []
CURRENT_PART = [None]


def flag(name):
    return bool(SC.get(name))


def ev(name, n=1):
    EVENTS[name] = EVENTS.get(name, 0) + n


def _snapshot(ob):
    """Состояние объекта для отката журналом: параметры эскиза, список тел операции."""
    out = []
    for tp, attr in SNAP_TYPES:
        if isinstance(ob, tp):
            val = object.__getattribute__(ob, attr)
            out.append((ob, attr, val.copy() if hasattr(val, "copy") else list(val)))
    return out


def _restored(ob):
    if type(ob).__dict__.get("_undo_restore"):
        ob._undo_restore()


class NXException(Exception):
    pass


class Any(object):
    """Объект-пустышка: любое поле/вызов/индекс даёт такую же пустышку."""

    def __init__(self, n="any"):
        self.__dict__["_n"] = n

    def __getattr__(self, name):
        if name.startswith("__") or name == "_n":
            raise AttributeError(name)
        return Any(name)

    def __setattr__(self, name, val):
        self.__dict__[name] = val

    def __call__(self, *a, **k):
        return Any("call")

    def __getitem__(self, i):
        return Any("item")

    def __iter__(self):
        return iter([])

    def __len__(self):
        return 0

    def __bool__(self):
        return True

    def __repr__(self):
        return "<%s>" % self.__dict__.get("_n", "?")


def t3(p):
    try:
        return (float(p.X), float(p.Y), float(p.Z))
    except AttributeError:
        return (float(p[0]), float(p[1]), float(p[2]))


def unit(v):
    a = np.array(t3(v), dtype=float)
    n = math.sqrt(float(a.dot(a)))
    return a / n if n > 1e-14 else a


class P3(object):
    def __init__(self, x=0.0, y=0.0, z=0.0):
        if isinstance(x, P3):
            x, y, z = x.X, x.Y, x.Z
        elif isinstance(x, (tuple, list, np.ndarray)):
            x, y, z = float(x[0]), float(x[1]), float(x[2])
        self.X, self.Y, self.Z = float(x), float(y), float(z)

    def __iter__(self):
        return iter((self.X, self.Y, self.Z))

    def __getitem__(self, i):
        return (self.X, self.Y, self.Z)[i]

    def __len__(self):
        return 3

    def __eq__(self, o):
        return isinstance(o, P3) and tuple(self) == tuple(o)

    def __ne__(self, o):
        return not self.__eq__(o)

    def __repr__(self):
        return "P3(%.6f, %.6f, %.6f)" % (self.X, self.Y, self.Z)


class V3(P3):
    pass


class M3(object):
    def __init__(self, *a):
        for nm in ("Xx", "Xy", "Xz", "Yx", "Yy", "Yz", "Zx", "Zy", "Zz"):
            setattr(self, nm, 0.0)
        if len(a) == 1 and _is_num(getattr(a[0], "Xx", None)):
            for nm in ("Xx", "Xy", "Xz", "Yx", "Yy", "Yz", "Zx", "Zy", "Zz"):
                setattr(self, nm, float(getattr(a[0], nm)))

    def rows(self):
        return ((self.Xx, self.Xy, self.Xz), (self.Yx, self.Yy, self.Yz), (self.Zx, self.Zy, self.Zz))


def _is_num(v):
    return isinstance(v, (int, float, np.floating, np.integer)) and not isinstance(v, bool)


def _rows_of_obj(ob):
    if ob is None or not _is_num(getattr(ob, "Xx", None)):
        return None
    out = []
    for nm in ("X", "Y", "Z"):
        out.append(tuple(float(getattr(ob, nm + k)) for k in ("x", "y", "z")))
    return tuple(out)


def rows_of(m):
    """Три строки матрицы ориентации (M3, система координат, плоскость, тройка строк)."""
    if isinstance(m, (tuple, list)) and len(m) == 3:
        return tuple(m)
    if isinstance(m, M3):
        return m.rows()
    out = _rows_of_obj(m)
    if out is None:
        out = _rows_of_obj(getattr(m, "Orientation", None))
    if out is not None:
        return out
    r = getattr(m, "rows", None)
    if callable(r):
        return r()
    return m


def m3_of(m):
    out = M3()
    (out.Xx, out.Xy, out.Xz), (out.Yx, out.Yy, out.Yz), (out.Zx, out.Zy, out.Zz) = \
        [tuple(float(v) for v in row) for row in rows_of(m)]
    return out


def _dir_of(d):
    return t3(d.Vector) if isinstance(d, Direction) else t3(d)


def _org_of(o):
    """Начало объекта: Point3d, Point (NXObject) или тройка."""
    return t3(getattr(o, "Coordinates", o)) if not isinstance(o, (tuple, list)) else t3(o)


class _Enum(object):
    def __init__(self, name, val):
        self._n, self._v = name, val

    def __repr__(self):
        return self._n

    def __str__(self):
        return self._n

    def __eq__(self, o):
        return isinstance(o, _Enum) and o._n == self._n and type(o) is type(self)

    def __ne__(self, o):
        return not self.__eq__(o)

    def __hash__(self):
        return hash(self._n)


def enum_type(name, *members):
    """Тип-перечисление с именованными членами; возвращает (тип, список членов)."""
    tp = type(name, (_Enum,), {"__module__": __name__})
    vals = []
    for i, m in enumerate(members):
        v = tp(m, i)
        setattr(tp, m, v)
        vals.append(v)
    return tp, vals


(PlaneOption, _po) = enum_type("PlaneOption", "Inferred", "ExistingPlane", "NewCsys", "NewPlane", "UserDefined")
(Status, _st) = enum_type("Status", "WellConstrained", "UnderConstrained", "OverConstrained",
                         "InconsistentlyConstrained", "NotEvaluated", "Unknown")
ST = dict((v._n, v) for v in _st)
(DimensionOption, _do) = enum_type("DimensionOption", "CreateAsDriving", "CreateAsAutomatic", "CreateAsReference")
(AssocType, _at) = enum_type("AssocType", "StartPoint", "EndPoint", "None", "ArcCenter")
(ConstraintPointType, _cpt) = enum_type("ConstraintPointType", "StartVertex", "EndVertex", "ArcCenter",
                                         "None", "EndVertexGrid", "StartVertexGrid", "MidVertex")
(ConstraintType, _ct) = enum_type("ConstraintType", "HorizontalDim", "VerticalDim", "ParallelDim",
                                  "PerpendicularDim", "AngularDim", "RadiusDim", "DiameterDim",
                                  "Horizontal", "Vertical", "Coincident", "PointOnCurve", "Fixed",
                                  "FullyFixed", "Concentric", "Tangent", "MidPoint", "EqualLength")
(InferConstraintsOption, _ic) = enum_type("InferConstraintsOption", "InferNoConstraints",
                                          "InferGeometricConstraints", "InferAll")
(UpdateLevel, _ul) = enum_type("UpdateLevel", "Model", "Sketch")
(HelpType, _ht) = enum_type("ConstraintGeometryHelpType", "Point", "Parameter", "Value")

CG_START, CG_END, CG_CENTER, CG_NONE = _cpt[0], _cpt[1], _cpt[2], _cpt[3]
AS_START, AS_END, AS_NONE, AS_CENTER = _at[0], _at[1], _at[2], _at[3]
DRIVING, AUTOMATIC, REFERENCE = _do[0], _do[1], _do[2]


class ConstraintGeometry(object):
    def __init__(self, *a):
        self.Geometry = a[0] if a else None
        self.PointType = CG_NONE
        self.SplineDefiningPointIndex = 0
        self.AssocType = AS_NONE
        self.AssocValue = 0
        self.HelpPoint = P3()
        self.HelpPointParam = 0.0
        self.ArcIndex = 0


class DimensionGeometry(object):
    def __init__(self, *a):
        self.Geometry = a[0] if a else None
        self.AssocType = AS_NONE
        self.AssocValue = 0
        self.HelpPoint = P3()
        self.View = None


class ConstraintGeometryHelp(object):
    def __init__(self, t=None, p=None, par=0.0):
        self.Type = t if t is not None else HelpType.Parameter
        self.Point = p if p is not None else P3()
        self.Parameter = par


class _Tags(object):
    def __init__(self):
        self.n = 100000
        self.reg = {}

    def next(self):
        self.n += 1
        return self.n

    def get(self, tag):
        if tag not in self.reg:
            raise NXException("объект с тегом %s не найден" % tag)
        return self.reg[tag]


TAGS = _Tags()

_KEEP = frozenset(("_alive", "_part", "_mk", "_tag", "_name", "_KEEP", "_kill", "_gone", "_die", "__class__",
                   "__dict__", "__init__", "__getattribute__", "__setattr__", "__getattr__", "__repr__",
                   "__weakref__"))


class Journal(object):
    marks = []
    serial = 0
    objs = []
    snaps = {}

    @classmethod
    def now(cls):
        return cls.marks[-1] if cls.marks else 0

    @classmethod
    def set(cls, name):
        cls.serial += 1
        cls.marks.append(cls.serial)
        cls.snaps[cls.serial] = snap = []
        for ob in list(cls.objs):
            if object.__getattribute__(ob, "_alive"):
                snap.extend(_snapshot(ob))
        ev("mark")
        return cls.serial

    @classmethod
    def undo(cls, mid):
        if mid not in cls.marks:
            raise NXException("метка отмены %s не существует" % mid)
        keep = []
        for ob in list(cls.objs):
            if object.__getattribute__(ob, "_mk") >= mid:
                NXObject._kill(ob)
            else:
                keep.append(ob)
        cls.objs[:] = keep
        cls.marks[:] = [m for m in cls.marks if m < mid]
        for key in [k for k in cls.snaps if k >= mid]:
            for ob, attr, val in reversed(cls.snaps.pop(key)):
                if object.__getattribute__(ob, "_alive"):
                    object.__setattr__(ob, attr, val)
                    _restored(ob)
        ev("undo")

    @classmethod
    def delete(cls, mid):
        cls.snaps.pop(mid, None)
        if mid in cls.marks:
            cls.marks.remove(mid)
            low = max([0] + [m for m in cls.marks if m < mid])
            for ob in cls.objs:
                if object.__getattribute__(ob, "_mk") == mid:
                    object.__setattr__(ob, "_mk", low)


def reset():
    Journal.marks = []
    Journal.serial = 0
    Journal.objs = []
    Journal.snaps = {}
    TAGS.__init__()
    EVENTS.clear()
    SC.clear()
    CURRENT_PART[0] = None


class NXObject(object):
    """Объект, «живущий» в журнале: после отмены обращения к нему дают NXException."""

    _KEEP = _KEEP

    def __init__(self, part=None, name=None):
        object.__setattr__(self, "_alive", True)
        object.__setattr__(self, "_part", part)
        object.__setattr__(self, "_mk", Journal.now())
        object.__setattr__(self, "_name", name)
        object.__setattr__(self, "_tag", TAGS.next())
        Journal.objs.append(self)
        TAGS.reg[object.__getattribute__(self, "_tag")] = self
        if part is not None:
            part._objs.append(self)

    def __getattribute__(self, name):
        if name not in NXObject._KEEP and object.__getattribute__(self, "_alive") is False:
            raise NXException("объект уже удалён отменой")
        return object.__getattribute__(self, name)

    def __setattr__(self, name, value):
        if name not in NXObject._KEEP and object.__getattribute__(self, "_alive") is False:
            raise NXException("объект уже удалён отменой")
        object.__setattr__(self, name, value)

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        return Any(name)

    def _kill(self):
        """Отмена журналом: объект убирается из детали; обращения к нему дальше — ошибка."""
        p = object.__getattribute__(self, "_part")
        if p is not None and self in p._objs:
            p._objs.remove(self)
        self._gone()
        object.__setattr__(self, "_alive", False)

    def _die(self):
        """Удаление вне журнала (отменой не восстанавливается): поглощено логической операцией."""
        if object.__getattribute__(self, "_alive"):
            self._gone()
            object.__setattr__(self, "_alive", False)
            p = object.__getattribute__(self, "_part")
            if p is not None and self in p._objs:
                p._objs.remove(self)
            if self in Journal.objs:
                Journal.objs.remove(self)

    def _gone(self):
        pass

    @property
    def JournalIdentifier(self):
        return self._name if self._name else "OBJ_%d" % self._tag


class Collection(object):
    def __init__(self, part, typ):
        self._part, self._typ = part, typ

    def __iter__(self):
        return iter([o for o in list(self._part._objs) if o._alive and isinstance(o, self._typ)])

    def FindObject(self, name):
        if flag("find_raises"):
            raise NXException("объект по имени не найден")
        for o in self:
            if o._name == name:
                return o
        raise NXException("объект «%s» не найден" % name)


class AnyCollection(object):
    def __init__(self, part, typ=None):
        self._part = part

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        return Any(name)


class SessionObject(object):
    def SetUndoMark(self, vis, name):
        return Journal.set(name)

    def UndoToMark(self, mid, notifies=None):
        Journal.undo(mid)
        return 0

    def DeleteUndoMark(self, mid, notifies=None):
        Journal.delete(mid)
        return 0

    @property
    def ListingWindow(self):
        return _Listing()


class _Listing(object):
    def Open(self):
        return 0

    def WriteLine(self, s):
        print("  [окно] %s" % s)
        return 0

    def Close(self):
        return 0


_SESSION = SessionObject()


class Curve(NXObject):
    def __init__(self, part):
        NXObject.__init__(self, part)
        self.geo = None

    def _gone(self):
        g = object.__getattribute__(self, "geo")
        object.__setattr__(self, "geo", None)
        if g is None or g.sk is None:
            return
        sk = g.sk
        try:
            if sk._alive:
                sk._remove_geo(g)
        except Exception:
            pass


class Line(Curve):
    def __init__(self, part, a, b):
        Curve.__init__(self, part)
        self.a = np.array(t3(a), dtype=float)
        self.b = np.array(t3(b), dtype=float)

    def _pt(self, which):
        g = self.geo
        if g is not None:
            return g.sk.pt3(g, which)
        return self.b if which == 1 else self.a

    @property
    def StartPoint(self):
        return P3(*self._pt(0))

    @property
    def EndPoint(self):
        return P3(*self._pt(1))

    def GetLength(self):
        return float(np.linalg.norm(self._pt(1) - self._pt(0)))


class Arc(Curve):
    def __init__(self, part, c, vx, vy, r, a1, a2):
        Curve.__init__(self, part)
        self.c = np.array(t3(c), dtype=float)
        self.vx, self.vy = unit(vx), unit(vy)
        self.r, self.a1, self.a2 = float(r), float(a1), float(a2)
        self.full = (a2 - a1) >= 2.0 * math.pi - 1e-9

    def _at(self, ang):
        return self.c + self.r * (math.cos(ang) * self.vx + math.sin(ang) * self.vy)

    def _pt(self, which):
        g = self.geo
        if g is not None:
            return g.sk.pt3(g, which)
        if self.full:
            return self.c
        return self._at(self.a1 if which == 0 else self.a2)

    @property
    def StartPoint(self):
        return P3(*self._pt(0))

    @property
    def EndPoint(self):
        return P3(*self._pt(1))

    @property
    def CenterPoint(self):
        return P3(*self._pt(2))

    @property
    def Radius(self):
        g = self.geo
        if g is not None:
            return float(g.sk.P[g.off + 2])
        return self.r

    @property
    def StartAngle(self):
        return self.a1

    @property
    def EndAngle(self):
        return self.a2

    def GetLength(self):
        return self.r * (self.a2 - self.a1)


class Spline(Curve):
    def __init__(self, part, pts):
        Curve.__init__(self, part)
        self.pts = [np.array(t3(p), dtype=float) for p in pts]

    @property
    def StartPoint(self):
        return P3(*self.pts[0])

    @property
    def EndPoint(self):
        return P3(*self.pts[-1])


class Helix(Spline):
    pass


def samples_of(c):
    """Точки ломаной кривой в 3D (по параметрам эскиза, если кривая в эскизе)."""
    g = getattr(c, "geo", None)
    if isinstance(c, Line):
        return [c._pt(0), c._pt(1)]
    if isinstance(c, Arc):
        if g is not None and g.sk is not None:
            sk, P = g.sk, g.sk.P
            if g.kind == "C":
                cx, cy, r = P[g.off], P[g.off + 1], P[g.off + 2]
                angs = np.linspace(g.a0, g.a0 + 2.0 * math.pi, 37)
            else:
                cx, cy, r, a1, a2 = P[g.off:g.off + 5]
                angs = np.linspace(a1, a2, max(3, int((a2 - a1) / 0.15) + 2))
            return [sk.o + (cx + r * math.cos(a)) * sk.X + (cy + r * math.sin(a)) * sk.Y for a in angs]
        if c.full:
            angs = np.linspace(c.a1, c.a2, 37)
        else:
            angs = np.linspace(c.a1, c.a2, max(3, int((c.a2 - c.a1) / 0.15) + 2))
        return [c.c + c.r * (math.cos(a) * c.vx + math.sin(a) * c.vy) for a in angs]
    return list(getattr(c, "pts", []))


class CurveCollection(Collection):
    def __init__(self, part):
        Collection.__init__(self, part, Curve)

    def CreateLine(self, a, b):
        ev("line")
        return Line(self._part, a, b)

    def CreateArc(self, center, vx, vy=None, r=1.0, a1=0.0, a2=2.0 * math.pi):
        ev("arc")
        if isinstance(vy, (int, float)) and not isinstance(vy, bool):
            r, a1, a2 = vy, r, a1
            vy = None
        el = getattr(vx, "Element", None)
        if el is not None:
            vx = (el.Xx, el.Xy, el.Xz)
            vy = (el.Yx, el.Yy, el.Yz)
        elif vy is None and hasattr(vx, "Xx"):
            vx, vy = (vx.Xx, vx.Xy, vx.Xz), (vx.Yx, vx.Yy, vx.Yz)
        return Arc(self._part, center, vx, vy, r, a1, a2)


class DatumPlane(NXObject):
    def __init__(self, part, origin, m, name=None, base=False):
        NXObject.__init__(self, part, name)
        self.Origin = P3(origin)
        self.Orientation = m3_of(m)
        self._base = base
        self.Normal = V3(self.Orientation.Zx, self.Orientation.Zy, self.Orientation.Zz)


class DatumAxis(NXObject):
    def __init__(self, part, origin, direction, name=None, base=False):
        NXObject.__init__(self, part, name)
        self.Origin = P3(origin)
        self.Direction = V3(*t3(direction))
        self._base = base


class Point(NXObject):
    def __init__(self, part, p, name=None, base=False):
        NXObject.__init__(self, part, name)
        self.Coordinates = P3(p)
        self._base = base
        self.geo = None

    def _gone(self):
        g = object.__getattribute__(self, "geo")
        object.__setattr__(self, "geo", None)
        if g is None or g.sk is None:
            return
        sk = g.sk
        try:
            if sk._alive:
                sk._remove_geo(g)
        except Exception:
            pass


class Plane(NXObject):
    def __init__(self, part, origin, m):
        NXObject.__init__(self, part)
        self.Origin = P3(origin)
        self.Orientation = m3_of(m)
        self._base = False


class Axis(NXObject):
    def __init__(self, part, origin, direction):
        NXObject.__init__(self, part)
        self.Origin = P3(*_org_of(origin))
        self.Direction = direction if isinstance(direction, Direction) else V3(*t3(direction))

    def _vec(self):
        return _dir_of(self.Direction)


class Direction(NXObject):
    def __init__(self, part, origin, vector):
        NXObject.__init__(self, part)
        self.Origin = P3(*_org_of(origin))
        self.Vector = V3(*t3(vector))


class CartesianCoordinateSystem(NXObject):
    def __init__(self, part, origin, m):
        NXObject.__init__(self, part)
        self.Origin = P3(*_org_of(origin))
        self.Orientation = m3_of(m)


class DatumCollection(Collection):
    def __init__(self, part):
        Collection.__init__(self, part, (DatumPlane, DatumAxis))

    def CreateFixedDatumPlane(self, o, m):
        ev("datum_plane")
        if flag("datum_plane_fail"):
            raise NXException("опорная плоскость не создана")
        return DatumPlane(self._part, o, m)

    def CreateFixedDatumAxis(self, a, b):
        ev("datum_axis")
        if flag("datum_axis_fail"):
            raise NXException("опорная ось не создана")
        d = np.array(t3(b)) - np.array(t3(a))
        return DatumAxis(self._part, a, d)


class PlaneCollection(Collection):
    def __init__(self, part):
        Collection.__init__(self, part, Plane)

    def CreateFixedPlane(self, o, m):
        ev("fixed_plane")
        if flag("fixed_plane_fail"):
            raise NXException("фиксированная плоскость не создана")
        return Plane(self._part, o, m)


class PointCollection(Collection):
    def __init__(self, part):
        Collection.__init__(self, part, Point)

    def CreatePoint(self, p, *a):
        ev("point")
        return Point(self._part, p)

class AxisCollection(Collection):
    def __init__(self, part):
        Collection.__init__(self, part, Axis)

    def CreateAxis(self, origin, direction, option=None):
        ev("axis_obj")
        return Axis(self._part, origin, direction)


class DirectionCollection(Collection):
    def __init__(self, part):
        Collection.__init__(self, part, Direction)

    def CreateDirection(self, origin, vector, option=None):
        ev("direction")
        if flag("direction_fail"):
            raise NXException("направление не создано")
        return Direction(self._part, origin, vector)


class CoordinateSystemCollection(Collection):
    def __init__(self, part):
        Collection.__init__(self, part, CartesianCoordinateSystem)

    def CreateCoordinateSystem(self, *a):
        ev("csys")
        if flag("csys_fail"):
            raise NXException("система координат не создана")
        if a and isinstance(a[0], P3):
            return CartesianCoordinateSystem(self._part, a[0], a[1])
        if a and isinstance(a[0], Xform):
            xf = a[0]
            Z = unit(xf.Z)
            X = unit(xf.X - float(np.dot(xf.X, Z)) * Z)
            Y = np.cross(Z, X)
            return CartesianCoordinateSystem(self._part, xf.Origin, (X, Y, Z))
        return CartesianCoordinateSystem(self._part, (0.0, 0.0, 0.0), M3())


class Xform(object):
    def __init__(self, part, origin, X, Z):
        NXObject.__init__(self, part)
        self.Origin = P3(origin)
        self.X = unit(X)
        self.Z = unit(Z)


class XformCollection(object):
    def __init__(self, part):
        self._part = part

    def CreateXformByPointXDirZDir(self, p, dx, dz, option=None, scale=1.0):
        ev("xform")
        return Xform(self._part, p, _dir_of(dx), _dir_of(dz))


def rows_of_xform(xf):
    Z = xf.Z
    X = xf.X - float(xf.X.dot(Z)) * Z
    X = unit(X)
    Y = np.cross(Z, X)
    return (X, Y, Z)


class WCS(object):
    def __init__(self, part):
        self._part = part

    def SetCoordinateSystem(self, cs):
        return 0

    def SetOriginAndMatrix(self, o, m):
        return 0


class Expression(NXObject):
    def __init__(self, part, name, formula):
        NXObject.__init__(self, part, name)
        self._f = str(formula)

    @property
    def Name(self):
        return self._name

    @property
    def Formula(self):
        return self._f

    def GetFormula(self):
        return self._f

    @property
    def Value(self):
        return float(self._f)

    @property
    def RightHandSide(self):
        return self._f

    def SetFormula(self, f):
        self._f = str(f)


class ExpressionCollection(Collection):
    def __init__(self, part):
        Collection.__init__(self, part, Expression)
        self._n = 0

    def CreateSystemExpression(self, text):
        ev("expr")
        if flag("expr_fail"):
            raise NXException("выражение не создано")
        self._n += 1
        return Expression(self._part, "p%d" % self._n, text)

    def Delete(self, e):
        if e._alive:
            e._die()


class Part(NXObject):
    Units = None

    def __init__(self, path, units=None):
        NXObject.__init__(self, None, path)
        self._objs = []
        self._active_sketch = None
        self.path = path
        self.attrs = {}
        self.WCS = WCS(self)
        self.Expressions = ExpressionCollection(self)
        self.Sketches = None
        self.Curves = CurveCollection(self)
        self.Datums = DatumCollection(self)
        self.Planes = PlaneCollection(self)
        self.Points = PointCollection(self)
        self.Axes = AxisCollection(self)
        self.Directions = DirectionCollection(self)
        self.CoordinateSystems = CoordinateSystemCollection(self)
        self.Xforms = XformCollection(self)
        self.Features = None
        self.Sections = None
        self.ScRuleFactory = None
        self.ScCollectors = None
        self.Bodies = None

    @property
    def Tag(self):
        return self._tag

    def __getattr__(self, name):
        raise AttributeError("у детали нет свойства «%s»" % name)

    def Save(self, *a):
        return 0

    def SetUserAttribute(self, title, i, val, option=None):
        self.attrs[title] = val

    def _gone(self):
        pass
