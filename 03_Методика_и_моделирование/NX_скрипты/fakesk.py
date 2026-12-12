"""Эскиз фальшивой NX: геометрия, ограничения, решатель, степени свободы, построитель эскиза.

Степени свободы считаются рангом матрицы Якоби ограничений (линия — 4 параметра,
дуга — 5, окружность — 3).  Статус: InconsistentlyConstrained — ограничения не
выполняются; OverConstrained — ограничений больше, чем ранг; WellConstrained —
степеней свободы нет; иначе UnderConstrained.
"""
import math

import numpy as np

import fakenx as F
from fakenx import (NXException, NXObject, P3, V3, Any, Collection, t3, unit, rows_of, flag, ev,
                    PlaneOption, Status, ST, DimensionOption, AssocType, ConstraintPointType,
                    ConstraintType, InferConstraintsOption, UpdateLevel, HelpType, ConstraintGeometry,
                    DimensionGeometry, ConstraintGeometryHelp, CG_START, CG_END, CG_CENTER, CG_NONE,
                    AS_START, AS_END, AS_NONE, AS_CENTER, DRIVING, AUTOMATIC, REFERENCE,
                    DatumAxis, Axis, Point, Line, Arc)


def in_poly(u, v, poly):
    """Чётно-нечётный тест точки в замкнутом многоугольнике (векторизовано)."""
    poly = np.asarray(poly, dtype=float)
    x, y = poly[:, 0], poly[:, 1]
    n = len(x)
    inside = np.zeros(np.shape(u), dtype=bool)
    j = n - 1
    for i in range(n):
        xi, yi, xj, yj = x[i], y[i], x[j], y[j]
        cond = (yi > v) != (yj > v)
        xx = xi if yj == yi else (xj - xi) * (v - yi) / (yj - yi) + xi
        inside ^= cond & (u < xx)
        j = i
    return inside


class Geo(object):
    __slots__ = ("kind", "curve", "size", "off", "sk", "a0")

    def __init__(self, kind, curve, size, sk):
        self.kind, self.curve, self.size, self.sk, self.a0 = kind, curve, size, sk, 0.0


class MP(object):
    """Точка, к которой привязан размер или ограничение (в координатах эскиза)."""

    def __init__(self, kind, a=None, b=None, c=None, ang=None):
        self.kind, self.a, self.b, self.c, self.ang = kind, a, b, c, ang

    def xy(self, B):
        if self.kind == "lin":
            return B[:, self.a], B[:, self.b]
        if self.kind == "pt":
            k = B.shape[0]
            return np.full(k, self.a), np.full(k, self.b)
        r = B[:, self.c]
        th = B[:, self.ang]
        return B[:, self.a] + r * np.cos(th), B[:, self.b] + r * np.sin(th)


def _f2(pa, pb, fn):
    def fun(B):
        xa, ya = pa.xy(B)
        xb, yb = pb.xy(B)
        return np.stack(fn(xa, ya, xb, yb), axis=1)
    return fun


class Con(NXObject):
    def __init__(self, sk, kind, fun, curves, name=None):
        NXObject.__init__(self, sk._part, name)
        self.kind, self.fun = kind, fun
        self.curves = [c for c in (curves or []) if c is not None]
        self.dim = kind in ("dim", "dia", "rad")
        self.fix = kind == "fix"
        self.auto = kind == "auto"
        self.ref = False
        self.expr = None
        self._sk = sk

    def _gone(self):
        sk = self._sk
        if self in sk.cons:
            sk.cons.remove(self)
            sk._dirty = True

    def r(self, B):
        return self.fun(B)


class Sketch(NXObject):
    Null = None
    Status = Status
    PlaneOption = PlaneOption
    DimensionOption = DimensionOption
    AssocType = AssocType
    ConstraintPointType = ConstraintPointType
    ConstraintType = ConstraintType
    InferConstraintsOption = InferConstraintsOption
    UpdateLevel = UpdateLevel
    ConstraintGeometryHelpType = HelpType
    ConstraintGeometry = ConstraintGeometry
    DimensionGeometry = DimensionGeometry
    ConstraintGeometryHelp = ConstraintGeometryHelp
    _n = 0

    def __init__(self, part, origin, X, Y, Z, plane=None):
        Sketch._n += 1
        NXObject.__init__(self, part, "SKETCH_%03d" % Sketch._n)
        self.o = np.array(t3(origin), dtype=float)
        self.X, self.Y, self.Z = unit(X), unit(Y), unit(Z)
        self.plane = plane
        self.geos = []
        self._ever = []
        self.cons = []
        self.P = np.zeros(0)
        self._dirty = True
        self._st = "UnderConstrained"
        self._dof = 0

    def _gone(self):
        p = self._part
        if p._active_sketch is self:
            p._active_sketch = None
        for g in list(self.geos):
            try:
                g.curve.geo = None
            except Exception:
                pass
        self.geos = []
        self.cons = []

    @property
    def Origin(self):
        if flag("origin_raises"):
            raise NXException("начало эскиза не читается")
        return P3(*self.o)

    @property
    def Orientation(self):
        return SketchOrientation(self)

    def Activate(self, *a):
        self._part._active_sketch = self
        ev("activate")

    def Deactivate(self, *a):
        if self._part._active_sketch is self:
            self._part._active_sketch = None

    def uv(self, p):
        d = np.array(t3(p), dtype=float) - self.o
        return (float(d.dot(self.X)), float(d.dot(self.Y)))

    def offd(self, p):
        return float((np.array(t3(p), dtype=float) - self.o).dot(self.Z))

    def pt3(self, g, which):
        P = self.P
        if g.kind == "L":
            u, v = P[g.off + 2 * which], P[g.off + 2 * which + 1]
        elif g.kind == "A":
            if which == 2:
                u, v = P[g.off], P[g.off + 1]
            else:
                a = P[g.off + 3] if which == 0 else P[g.off + 4]
                u = P[g.off] + P[g.off + 2] * math.cos(a)
                v = P[g.off + 1] + P[g.off + 2] * math.sin(a)
        elif g.kind == "C":
            if which == 2:
                u, v = P[g.off], P[g.off + 1]
            else:
                u = P[g.off] + P[g.off + 2] * math.cos(g.a0)
                v = P[g.off + 1] + P[g.off + 2] * math.sin(g.a0)
        else:
            u, v = P[g.off], P[g.off + 1]
        return self.o + u * self.X + v * self.Y

    def _repack(self):
        off = 0
        for g in self.geos:
            g.off = off
            off += g.size
        self._dirty = True

    def _undo_restore(self):
        """После отмены журнал вернул список геометрии: убираем связи геометрии, которой больше нет."""
        geos = self.geos
        for g in self._ever:
            if g not in geos:
                try:
                    if object.__getattribute__(g.curve, "geo") is g:
                        object.__setattr__(g.curve, "geo", None)
                except Exception:
                    pass
        self._repack()

    def _remove_geo(self, g):
        geos = self.geos
        if g not in geos:
            return
        geos.remove(g)
        keep = []
        for c in list(self.cons):
            if g.curve in c.curves:
                c._die()
            else:
                keep.append(c)
        self.cons[:] = keep
        self._repack()

    def AddGeometry(self, curve, infer=None):
        ev("add_geom")
        if self._part._active_sketch is not self:
            raise NXException("эскиз не активен")
        if getattr(curve, "geo", None) is not None:
            raise NXException("кривая уже добавлена в эскиз")
        tol = 1e-5 * max(1.0, float(np.linalg.norm(self.o)))
        if isinstance(curve, Line):
            if abs(self.offd(curve.a)) > tol or abs(self.offd(curve.b)) > tol:
                raise NXException("кривая не лежит в плоскости эскиза")
            u1, v1 = self.uv(curve.a)
            u2, v2 = self.uv(curve.b)
            g = Geo("L", curve, 4, self)
            self.P = np.concatenate([self.P, [u1, v1, u2, v2]])
        elif isinstance(curve, Arc):
            s, e = curve._at(curve.a1), curve._at(curve.a2)
            if abs(self.offd(curve.c)) > tol or abs(self.offd(s)) > tol or abs(self.offd(e)) > tol:
                raise NXException("дуга не лежит в плоскости эскиза")
            cu, cv = self.uv(curve.c)
            u1, v1 = self.uv(s)
            if curve.full:
                g = Geo("C", curve, 3, self)
                g.a0 = math.atan2(v1 - cv, u1 - cu)
                self.P = np.concatenate([self.P, [cu, cv, curve.r]])
            else:
                u2, v2 = self.uv(e)
                g = Geo("A", curve, 5, self)
                self.P = np.concatenate([self.P, [cu, cv, curve.r, math.atan2(v1 - cv, u1 - cu),
                                                 math.atan2(v2 - cv, u2 - cu)]])
        elif isinstance(curve, Point):
            if abs(self.offd(curve.Coordinates)) > tol:
                raise NXException("точка не лежит в плоскости эскиза")
            if flag("ext_point_fail"):
                raise NXException("точка не может быть добавлена в эскиз")
            u, v = self.uv(curve.Coordinates)
            g = Geo("P", curve, 2, self)
            self.P = np.concatenate([self.P, [u, v]])
        else:
            raise NXException("тип геометрии не поддерживается эскизом")
        self.geos.append(g)
        self._ever.append(g)
        curve.geo = g
        self._repack()
        if flag("added_fixed"):
            vals = self.P[g.off:g.off + g.size].copy()
            con = Con(self._part, "fix", lambda B, o=g.off, s=g.size, vals=vals: B[:, o:o + s] - vals,
                      (curve,), "added")
            con.auto = True
            con.added = True
            self.cons.append(con)
        return 0

    def _mp(self, g, dim=False):
        """ConstraintGeometry/DimensionGeometry -> MP либо ('axis', точка, направление)."""
        geo = getattr(g, "Geometry", None)
        at = getattr(g, "AssocType", AS_NONE)
        pt = getattr(g, "PointType", CG_NONE)
        if geo is None:
            if flag("free_point_fail"):
                raise NXException("размер от свободной точки не создан")
            ev("free_point")
            u, v = self.uv(getattr(g, "HelpPoint", P3()))
            return MP("pt", u, v)
        skg = getattr(geo, "geo", None)
        if isinstance(geo, (DatumAxis, Axis)):
            if dim:
                if flag("axis_ref_fail"):
                    raise NXException("размер по опорной оси не создан")
                ev("axis_ref")
            o = self.uv(geo.Origin)
            dv = unit(geo.Direction if not isinstance(geo.Direction, F.Direction) else geo.Direction.Vector)
            return ("axis", o, (float(dv.dot(self.X)), float(dv.dot(self.Y))))
        if skg is None or skg.sk is not self:
            raise NXException("геометрия не принадлежит активному эскизу")
        k = skg.kind
        if k == "P":
            return MP("pt", float(self.P[skg.off]), float(self.P[skg.off + 1]))
        if pt == CG_CENTER or at == AS_CENTER:
            return MP("lin", skg.off, skg.off + 1)
        end = (pt == CG_END or at == AS_END)
        if k == "C":
            raise NXException("у окружности нет такой точки")
        if k == "A":
            return MP("arc", skg.off, skg.off + 1, skg.off + 2, skg.off + (4 if end else 3))
        return MP("lin", skg.off + (2 if end else 0), skg.off + (3 if end else 1))

    def _res(self, B):
        rows = []
        for c in self.cons:
            rows.append(c.r(B))
        if not rows:
            return np.zeros((B.shape[0], 0))
        return np.concatenate(rows, axis=1)

    def _jac(self, P):
        n = len(P)
        if n == 0:
            return np.zeros((0, 0))
        B = np.tile(P, (n + 1, 1))
        B[1:, :] += np.eye(n) * 1e-6
        R = self._res(B)
        return ((R[1:] - R[:1]) / 1e-6).T

    def _rank(self, J):
        if J.size == 0:
            return 0
        s = np.linalg.svd(J, compute_uv=False)
        return int(np.sum(s > max(1.0, float(s[0])) * 1e-9))

    def _solve(self):
        P = self.P.copy()
        n = len(P)
        bad = 0.0
        try:
            for _ in range(60):
                R = self._res(P[None, :])[0]
                if R.size == 0 or not np.all(np.isfinite(R)) or float(np.max(np.abs(R))) < 1e-11:
                    break
                J = self._jac(P)
                if not np.all(np.isfinite(J)):
                    break
                P = P - np.linalg.lstsq(J, R, rcond=None)[0]
            if not np.all(np.isfinite(P)):
                raise ValueError
            R = self._res(P[None, :])[0]
            bad = float(np.max(np.abs(R))) if R.size else 0.0
            J = self._jac(P)
            rank = self._rank(J)
            m = J.shape[0]
        except Exception:
            P = self.P.copy()
            rank, m, bad = 0, len(self.cons), 1e30
        self.P = P
        if bad > 1e-6 or not np.all(np.isfinite(P)):
            st = "InconsistentlyConstrained"
        elif m > rank:
            st = "OverConstrained"
        elif n - rank <= 0:
            st = "WellConstrained"
        else:
            st = "UnderConstrained"
        self._st, self._dof = st, max(n - rank, 0)
        self._dirty = False
        ev("solve")

    def CalculateStatus(self, *a):
        if self._dirty:
            self._solve()

    def GetStatus(self, *a):
        if flag("status_raises"):
            raise NXException("статус эскиза не читается")
        if self._dirty:
            self._solve()
        if flag("status_not_evaluated"):
            return ST["NotEvaluated"] if flag("dof_unreadable") else (ST["NotEvaluated"], self._dof)
        if flag("dof_unreadable"):
            return ST[self._st]
        return (ST[self._st], self._dof)

    def Update(self, *a):
        if self._dirty:
            self._solve()
        return 0

    def _fin(self, con, fail, kind):
        ev("try_" + kind)
        if fail is True or (isinstance(fail, str) and flag(fail)):
            raise NXException("ограничение не создано")
        self.cons.append(con)
        self._dirty = True
        self._solve()
        ev("made_" + kind)
        return con

    def CreateCoincidentConstraint(self, ga, gb, *a):
        pa = self._mp(ga)
        pb = self._mp(gb)
        if not isinstance(pa, MP) or not isinstance(pb, MP):
            raise NXException("для совпадения нужны две точки")
        fun = _f2(pa, pb, lambda xa, ya, xb, yb: (xa - xb, ya - yb))
        con = Con(self, "coin", fun, (getattr(ga, "Geometry", None), getattr(gb, "Geometry", None)), "coin")
        return self._fin(con, "coin_fail", "coin")

    def _hv(self, g, kind, fail, name):
        geo = getattr(g, "Geometry", None)
        skg = getattr(geo, "geo", None)
        if skg is None or skg.sk is not self or skg.kind != "L":
            raise NXException("для этого ограничения нужна линия эскиза")
        i, j = (skg.off + 1, skg.off + 3) if kind == "h" else (skg.off, skg.off + 2)
        con = Con(self, name, lambda B, i=i, j=j: (B[:, i] - B[:, j])[:, None], (geo,), name)
        return self._fin(con, fail, name)

    def CreateHorizontalConstraint(self, g, *a):
        return self._hv(g, "h", "hor_fail", "hor")

    def CreateVerticalConstraint(self, g, *a):
        return self._hv(g, "v", "ver_fail", "ver")

    def CreateFixedConstraint(self, g, *a):
        geo = getattr(g, "Geometry", None)
        skg = getattr(geo, "geo", None)
        if skg is None or skg.sk is not self:
            raise NXException("закрепляется только геометрия эскиза")
        o, s = skg.off, skg.size
        vals = self.P[o:o + s].copy()
        con = Con(self, "fix", lambda B, o=o, s=s, vals=vals: B[:, o:o + s] - vals, (geo,), "fix")
        return self._fin(con, "fix_fail", "fix")

    def CreateFullyFixedConstraints(self, g, *a):
        self.CreateFixedConstraint(g)
        return self.cons[-1]

    def CreatePointOnCurveConstraint(self, ga, gb, help=None, *a):
        pa = self._mp(ga)
        geo = getattr(gb, "Geometry", None)
        skg = getattr(geo, "geo", None)
        if not isinstance(pa, MP):
            raise NXException("нужна точка")
        if isinstance(geo, (DatumAxis, Axis)):
            if not flag("poc_axis_ok"):
                raise NXException("опорная ось не является кривой эскиза")
            ev("poc_axis")
            o = self.uv(geo.Origin)
            d = unit(geo.Direction if not isinstance(geo.Direction, F.Direction) else geo.Direction.Vector)
            dv = np.array([float(d[0] * self.X[0] + d[1] * self.X[1] + d[2] * self.X[2]),
                           float(d[0] * self.Y[0] + d[1] * self.Y[1] + d[2] * self.Y[2])])
            dv = dv / np.linalg.norm(dv)
            foot = MP("pt", o[0], o[1])
            fun = _f2(pa, foot, lambda xa, ya, xb, yb, dv=dv: ((xa - xb) * dv[1] - (ya - yb) * dv[0],))
            return self._fin(Con(self, "poc", fun, None, "poc"), "poc_fail", "poc")
        if skg is None or skg.sk is not self:
            raise NXException("кривая не принадлежит эскизу")
        if skg.kind == "L":
            def fun(B, pa=pa, skg=skg):
                x, y = pa.xy(B)
                x1, y1, x2, y2 = B[:, skg.off], B[:, skg.off + 1], B[:, skg.off + 2], B[:, skg.off + 3]
                return np.stack([(x - x1) * (y2 - y1) - (y - y1) * (x2 - x1)], axis=1)
        else:
            def fun(B, pa=pa, skg=skg):
                x, y = pa.xy(B)
                cx, cy, r = B[:, skg.off], B[:, skg.off + 1], B[:, skg.off + 2]
                return np.stack([np.sqrt((x - cx) ** 2 + (y - cy) ** 2) - r], axis=1)
        return self._fin(Con(self, "poc", fun, (geo,), "poc"), "poc_fail", "poc")

    def _axis_mp(self, ax, other, kind):
        o, dv = ax[1], ax[2]
        if kind == "h":
            if abs(dv[1]) < 0.99:
                raise NXException("ось не перпендикулярна направлению размера")
            return MP("pt", o[0], other.a if other.kind == "pt" else 0.0)
        if abs(dv[0]) < 0.99:
            raise NXException("ось не перпендикулярна направлению размера")
        return MP("pt", 0.0, o[1])

    def _mkdim(self, kind, g1, g2, ex, opt):
        ev("try_dim")
        if flag("all_dims_fail"):
            raise NXException("размер не создан")
        if ex is not None and flag("expr_dim_fail"):
            raise NXException("размер с выражением не создан")
        driving = not (opt is AUTOMATIC or opt is REFERENCE or flag("dims_reference"))
        pa = self._mp(g1, True)
        curves = (getattr(g1, "Geometry", None), getattr(g2, "Geometry", None))
        axis = None
        if kind in ("HorizontalDim", "VerticalDim", "ParallelDim"):
            pb = self._mp(g2, True)
            if isinstance(pa, tuple):
                axis = pa
                pa = self._axis_mp(pa, pb, "h" if kind == "HorizontalDim" else "v")
            if isinstance(pb, tuple):
                axis = pb
                pb = self._axis_mp(pb, pa, "h" if kind == "HorizontalDim" else "v")
            if kind == "HorizontalDim":
                fun = _f2(pa, pb, lambda xa, ya, xb, yb: (xb - xa,))
                xa, _ = pa.xy(self.P[None, :])
                xb, _ = pb.xy(self.P[None, :])
                cur = float(xb[0] - xa[0])
            elif kind == "VerticalDim":
                fun = _f2(pa, pb, lambda xa, ya, xb, yb: (yb - ya,))
                _, ya = pa.xy(self.P[None, :])
                _, yb = pb.xy(self.P[None, :])
                cur = float(yb[0] - ya[0])
            else:
                fun = _f2(pa, pb, lambda xa, ya, xb, yb: (np.sqrt((xb - xa) ** 2 + (yb - ya) ** 2),))
                cur = float(fun(self.P[None, :])[0, 0])
            return self._dimfinal("dim", fun, curves, ex, opt, driving, cur)
        if kind == "PerpendicularDim":
            pb = self._mp(g2, True)
            ax = pa if isinstance(pa, tuple) else (pb if isinstance(pb, tuple) else None)
            pt = pb if isinstance(pa, tuple) else pa
            if ax is None:
                raise NXException("для перпендикулярного размера нужна линия")
            if flag("perp_fails"):
                raise NXException("перпендикулярный размер не создан")
            o, dv = ax[1], np.array(ax[2], dtype=float)
            dv = dv / np.linalg.norm(dv)
            nx_, ny_ = -dv[1], dv[0]
            x0, y0 = pt.xy(self.P[None, :])
            s0 = 1.0 if (float(x0[0]) - o[0]) * nx_ + (float(y0[0]) - o[1]) * ny_ >= 0.0 else -1.0
            fun = _f2(pt, MP("pt", o[0], o[1]), lambda xa, ya, xb, yb, nx_=nx_, ny_=ny_, s0=s0:
                      (s0 * ((xa - xb) * nx_ + (ya - yb) * ny_),))
            return self._dimfinal("dim", fun, curves, ex, opt, driving, float(fun(self.P[None, :])[0, 0]))
        raise NXException("тип размера не поддерживается заглушкой")

    def _dimfinal(self, kind, fun, curves, ex, opt, driving, cur):
        if not driving:
            ev("ref_dim")
            con = Con(self, kind, lambda B: np.zeros((B.shape[0], 0)), curves, kind)
            con.ref = True
            self.cons.append(con)
            self._dirty = True
            self._solve()
            return con
        if ex is not None:
            val = float(ex.Value)
            ev("dim_with_expr")
        else:
            val = cur
            ev("dim_no_expr")
        con = Con(self, kind, lambda B, fun=fun, val=val: fun(B) - val, curves, kind)
        con.expr = ex
        return self._fin(con, "dim_fail", "dim")

    def CreateDimension(self, dimtype, g1, g2, pos, ex=None, opt=None):
        kind = getattr(dimtype, "_n", None)
        if kind not in ("HorizontalDim", "VerticalDim", "ParallelDim", "PerpendicularDim"):
            raise NXException("неизвестный тип размера")
        return self._mkdim(kind, g1, g2, ex, opt)

    def _single(self, g, k, opt, ex):
        geo = getattr(g, "Geometry", None)
        skg = getattr(geo, "geo", None)
        if skg is None or skg.sk is not self or skg.kind not in ("A", "C"):
            raise NXException("диаметральный размер ставится только на дугу или окружность")
        i = skg.off + 2
        fun = lambda B, i=i, k=k: np.stack([B[:, i] * k], axis=1)
        return self._dimfinal("dia" if k == 2.0 else "rad", fun, (geo,), ex, opt, True, float(self.P[i] * k))

    def CreateDiameterDimension(self, g, pos, ex=None, opt=None):
        ev("try_dia")
        return self._single(g, 2.0, opt, ex)

    def CreateRadialDimension(self, g, pos, ex=None, opt=None):
        ev("try_rad")
        return self._single(g, 1.0, opt, ex)

    def RunAutoDimension(self, *a):
        ev("try_auto")
        if flag("auto_fail"):
            raise NXException("автоматическое нанесение размеров недоступно")
        if self._dirty:
            self._solve()
        n = len(self.P)
        for _ in range(n + 1):
            J = self._jac(self.P)
            rank = self._rank(J)
            if n - rank <= 0:
                break
            _, s, vt = np.linalg.svd(J, full_matrices=True)
            v = vt[rank]
            base = self.P.copy()
            con = Con(self, "auto", lambda B, v=v, base=base: np.stack([(B - base[None, :]).dot(v)], axis=1),
                      None, "auto")
            self.cons.append(con)
            self._dirty = True
            self._solve()
        return 0


F.SNAP_TYPES.append((Sketch, "P"))
F.SNAP_TYPES.append((Sketch, "geos"))


class SketchOrientation(object):
    def __init__(self, sk):
        self._sk = sk

    @property
    def Element(self):
        if flag("orientation_raises"):
            raise NXException("ориентация эскиза не читается")
        X, Y, Z = self._sk.X, self._sk.Y, self._sk.Z
        out = F.M3()
        (out.Xx, out.Xy, out.Xz), (out.Yx, out.Yy, out.Yz), (out.Zx, out.Zy, out.Zz) = (X, Y, Z)
        return out


NEWCSYS = getattr(PlaneOption, "NewCsys")
INFERRED = getattr(PlaneOption, "Inferred")


class _Sel(object):
    def __init__(self, b, which):
        self._b, self._which, self._v = b, which, None

    @property
    def Value(self):
        return self._v

    @Value.setter
    def Value(self, v):
        if self._which == "PlaneOrFace" and flag("plane_orface_raises"):
            raise NXException("свойство PlaneOrFace недоступно")
        if self._which == "Axis" and flag("axis_prop_raises"):
            raise NXException("свойство Axis недоступно")
        self._v = v


class SketchInPlaceBuilder(object):
    classic = False

    def __init__(self, part):
        self._part = part
        self._destroyed = False
        self.PlaneOption = INFERRED
        self.PlaneReference = None
        self.Csystem = None
        self.OriginOption = None
        self.SketchOrigin = None
        self.PlaneOrFace = _Sel(self, "PlaneOrFace")
        self.Axis = _Sel(self, "Axis")
        self.AxisReference = None

    def __setattr__(self, name, value):
        if name == "PlaneReference" and flag("plane_reference_raises"):
            raise NXException("свойство PlaneReference недоступно")
        if name == "Csystem" and flag("csys_prop_raises"):
            raise NXException("свойство Csystem недоступно")
        object.__setattr__(self, name, value)

    def Destroy(self):
        self._destroyed = True

    def Commit(self):
        if self._destroyed:
            raise NXException("построитель уничтожен")
        pl = None
        if self.PlaneOption is NEWCSYS and self.Csystem is not None:
            o = np.array(t3(self.Csystem.Origin), dtype=float)
            X, Y, Z = rows_of(self.Csystem)
            if flag("csys_origin_zero"):
                o = np.zeros(3)
        else:
            pl = self.PlaneReference if self.PlaneReference is not None else self.PlaneOrFace.Value
            if pl is None:
                raise NXException("плоскость эскиза не задана")
            if getattr(pl, "_base", False):
                ev("base_attach_try")
                if flag("base_commit_fail") or (self.classic and flag("classic_base_fail")) \
                        or (not self.classic and flag("builder2_base_fail")):
                    raise NXException("эскиз не привязан к базовой плоскости")
            o = np.array(t3(pl.Origin), dtype=float)
            X, Y, Z = rows_of(pl)
            if self.PlaneOption is INFERRED and flag("inferred_wrong") and getattr(pl, "_base", False) \
                    and abs(Z[2]) < 0.9:
                o = np.zeros(3)
                X, Y, Z = unit((1.0, 0.0, 0.0)), unit((0.0, 1.0, 0.0)), unit((0.0, 0.0, 1.0))
                ev("inferred_wrong")
            if flag("mirror_y"):
                Y, Z = -Y, -Z
            if self.SketchOrigin is not None and not flag("origin_ignored"):
                q = np.array(t3(self.SketchOrigin.Coordinates), dtype=float)
                if abs(float((q - o).dot(Z))) > 1e-6:
                    raise NXException("начало эскиза не лежит в плоскости")
                if flag("origin_always_zero"):
                    q = o.copy()
                o = q
        sk = Sketch(self._part, o, X, Y, Z, pl)
        ev("sketch_made")
        return sk


class _NewSketchInPlaceBuilder(SketchInPlaceBuilder):
    classic = True


class SketchCollection(Collection):
    def __init__(self, part):
        Collection.__init__(self, part, Sketch)

    def CreateSketchInPlaceBuilder2(self, *a):
        ev("builder2")
        if flag("builder2_raises"):
            raise NXException("фабрика CreateSketchInPlaceBuilder2 недоступна")
        return SketchInPlaceBuilder(self._part)

    def CreateNewSketchInPlaceBuilder(self, *a):
        ev("builder_classic")
        if flag("classic_raises"):
            raise NXException("фабрика CreateNewSketchInPlaceBuilder недоступна")
        return _NewSketchInPlaceBuilder(self._part)
