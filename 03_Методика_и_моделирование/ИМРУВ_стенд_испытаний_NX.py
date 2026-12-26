# -*- coding: utf-8 -*-
"""ИМРУВ — стенд испытаний (NX Open, пакетный запуск run_journal.exe). Упрощённая 3D-модель.

Создан: 16.12.2026. Обозначение стенда ИМРУВ.463132.001 (чертёж общего вида ИМРУВ.463132.001 ВО).
Строит детали стенда (STEND_pNN_<имя>.prt) и сборку STEND_sborka.prt в
04_3D_модели/ИМРУВ_стенд_испытаний; в сборку добавляется испытуемый узел
04_3D_модели/ИМРУВ_NX_детали_и_сборка/IMRUV_uzel_sborka.prt (ред. 16.12.2026).

Система координат: Z вверх; начало — точка пересечения оси рукоятки с опорной плоскостью
фланца ИМРУВ (низ фланца); детали стенда строятся сразу в рабочих координатах, вхождения —
без смещения. Головка стенда при нейтрали захватывает рукоятку на z = 157…253 (Ø36).

Состав: станина (полка под шкаф) — плита стола (окно под плунжер, 4×М6 фланца) —
направляющие X на стойках — балка портала — направляющие Y — плита каретки Y —
модуль Z — каретка Z — кронштейн головки — вилка наружная — крестовина — плита внутренняя —
двигатель рыскания — датчик момента — датчик силы — захват рукоятки — привод скобы —
шкаф управления.

Выходы: детали и сборка (*.prt), Parasolid сборки (STEND_sborka.x_t — для чертежей в
КОМПАС-3D), STL сборки (STEND_sborka.stl), журнал STEND_build.log (объёмы и массы).
Запуск: "C:\\Program Files\\Siemens\\NX2412\\NXBIN\\run_journal.exe" ИМРУВ_стенд_испытаний_NX.py"""

import math
import os

import NXOpen
import NXOpen.Features
import NXOpen.GeometricUtilities
import NXOpen.UF

HERE = os.path.dirname(os.path.abspath(__file__))
_root = HERE
for _ in range(3):
    if os.path.basename(_root).startswith("03_"):
        break
    _root = os.path.dirname(_root)
if os.path.basename(_root).startswith("03_"):
    MODELS = os.path.normpath(os.path.join(_root, "..", "04_3D_модели"))
elif os.path.isdir(r"C:\диплом\github\diploma_db\04_3D_модели"):
    MODELS = r"C:\диплом\github\diploma_db\04_3D_модели"
else:
    MODELS = os.path.join(HERE, "out")
OUT_DIR = os.path.join(MODELS, "ИМРУВ_стенд_испытаний")
IMRUV_ASM = os.path.join(MODELS, "ИМРУВ_NX_детали_и_сборка", "IMRUV_uzel_sborka.prt")
if not os.path.isdir(OUT_DIR):
    os.makedirs(OUT_DIR)

ASSY_NAME = "STEND_sborka"
ASSY_NO = "ИМРУВ.463132.001"
_D = "ИМРУВ.463132.001"

UPD = NXOpen.SmartObject.UpdateOption.WithinModeling
RVF = getattr(NXOpen.SketchViewReorient, "FalseValue")
ULM = NXOpen.Sketch.UpdateLevel.Model
INOPT = getattr(NXOpen.Sketch.InferConstraintsOption, "InferNoConstraints")
B_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
B_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
B_SUBTRACT = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract
SOLID = NXOpen.GeometricUtilities.FeatureOptions.BodyStyle.Solid

# ── основные размеры стенда (мм) ─────────────────────────────────────────────
TAB = dict(X=800.0, Y=760.0, T=16.0)             # плита стола
WALL = 3.0                                        # стенка трубы рамы
H_TAB = 800.0                                     # пол → опорная плоскость фланца ИМРУВ (z = 0)
RAIL_X = dict(L=700.0, W=23.0, H=22.0, Y=270.0, Z=620.0)
SCREW_X = dict(D=16.0, Y=240.0, Z=636.0)          # ШВП 1605
BEAM = dict(X=80.0, Y=620.0, Z=100.0, Z0=682.0)   # портал над столом
RAIL_Y = dict(Z=(707.0, 757.0))                   # на передней грани балки (x = −40…−17)
SCREW_Y = dict(D=16.0, X=-50.0, Z=732.0)          # ШВП 1605
ZMOD = dict(Z0=500.0, Z1=780.0)                   # телескопический профиль модуля Z
HEAD = dict(CLAMP=(215.0, 249.0), FSENS=(255.0, 277.0), TSENS=(277.0, 299.0),
            MOTOR=(301.0, 377.0), PLATE=(377.0, 385.0), CROSS=415.0, BRK=(440.0, 450.0))
Z_SK = 212.7                                      # ось подушечки скобы (модель ИМРУВ)

RHO_STEEL, RHO_AL, RHO_AK6 = 7850.0, 2700.0, 2810.0   # кг/м³


def _unit(a):
    n = math.sqrt(sum(v * v for v in a))
    return (a[0] / n, a[1] / n, a[2] / n)


def frame_of(zdir):
    z = _unit(zdir)
    ref = (1.0, 0.0, 0.0) if abs(z[0]) < 0.9 else (0.0, 1.0, 0.0)
    yy = _unit((z[1] * ref[2] - z[2] * ref[1], z[2] * ref[0] - z[0] * ref[2], z[0] * ref[1] - z[1] * ref[0]))
    xx = (yy[1] * z[2] - yy[2] * z[1], yy[2] * z[0] - yy[0] * z[2], yy[0] * z[1] - yy[1] * z[0])
    return xx, yy, z


def _p3(p):
    return NXOpen.Point3d(float(p[0]), float(p[1]), float(p[2]))


def _pt_on(c):
    try:
        p = c.StartPoint
        return (p.X, p.Y, p.Z)
    except Exception:
        pass
    try:
        p = c.CenterPoint
        return (p.X, p.Y, p.Z)
    except Exception:
        pass
    raise RuntimeError("опорная точка сечения не прочитана")


class Px(object):
    """Примитивы над NX Open для одной детали (эскиз по WCS + выдавливание)."""

    def __init__(self, part):
        self.wp = part
        self.n = 0
        self.zz = (0.0, 0.0, 1.0)

    def _sketch(self, origin, xx, yy):
        zz = (xx[1] * yy[2] - xx[2] * yy[1], xx[2] * yy[0] - xx[0] * yy[2], xx[0] * yy[1] - xx[1] * yy[0])
        self.zz = zz
        m = NXOpen.Matrix3x3()
        m.Xx, m.Xy, m.Xz = xx
        m.Yx, m.Yy, m.Yz = yy
        m.Zx, m.Zy, m.Zz = zz
        self.wp.WCS.SetOriginAndMatrix(_p3(origin), m)
        b = self.wp.Sketches.CreateSketchInPlaceBuilder2(NXOpen.Sketch.Null)
        f = b.Commit()
        b.Destroy()
        self.n += 1
        try:
            f.Name = "Эскиз %d" % self.n
        except Exception:
            pass
        f.Activate(RVF)
        return f

    def _extrude(self, f, curves, dist, mode, targets):
        help_pt = _p3(_pt_on(curves[0]))
        sec = self.wp.Sections.CreateSection(0.0005, 0.0005, 0.05)
        rule = self.wp.ScRuleFactory.CreateRuleCurveDumb(list(curves))
        sec.AddToSection([rule], curves[0], NXOpen.NXObject.Null, NXOpen.NXObject.Null,
                         help_pt, NXOpen.Section.Mode.Create, False)
        f.Deactivate(RVF, ULM)
        ext = self.wp.Features.CreateExtrudeBuilder(None)
        ext.Section = sec
        ext.Direction = self.wp.Directions.CreateDirection(help_pt, NXOpen.Vector3d(*self.zz), UPD)
        ext.Limits.StartExtend.Value.SetFormula("0")
        ext.Limits.EndExtend.Value.SetFormula("%.6g" % dist)
        ext.BooleanOperation.Type = mode
        if targets:
            ext.BooleanOperation.SetTargetBodies(list(targets))
        ext.FeatureOptions.BodyType = SOLID
        try:
            feat = ext.CommitFeature()
        finally:
            ext.Destroy()
        return feat

    def prism(self, origin, xx, yy, loops, dist, mode=B_CREATE, targets=None):
        """Призма: контуры (внешний + внутренние, точки в координатах эскиза) в плоскости
        origin, xx, yy; выдавливание вдоль zz на dist."""
        f = self._sketch(origin, xx, yy)

        def ap(u, v):
            return tuple(origin[i] + u * xx[i] + v * yy[i] for i in range(3))

        curves = []
        for lp in loops:
            m = len(lp)
            for i in range(m):
                a, b = ap(*lp[i]), ap(*lp[(i + 1) % m])
                c = self.wp.Curves.CreateLine(_p3(a), _p3(b))
                f.AddGeometry(c, INOPT)
                curves.append(c)
        return self._extrude(f, curves, dist, mode, targets)

    def box(self, x0, x1, y0, y1, z0, z1, mode=B_CREATE, targets=None):
        return self.prism((x0, y0, z0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0),
                          [[(0.0, 0.0), (x1 - x0, 0.0), (x1 - x0, y1 - y0), (0.0, y1 - y0)]],
                          z1 - z0, mode, targets)

    def tube(self, x0, x1, y0, y1, z0, z1, wall, mode=B_CREATE, targets=None):
        w, L, B = wall, x1 - x0, y1 - y0
        return self.prism((x0, y0, z0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0),
                          [[(0.0, 0.0), (L, 0.0), (L, B), (0.0, B)],
                           [(w, w), (L - w, w), (L - w, B - w), (w, B - w)]],
                          z1 - z0, mode, targets)

    def _circ(self, c, r, xx, yy):
        return self.wp.Curves.CreateArc(_p3(c), NXOpen.Vector3d(*xx), NXOpen.Vector3d(*yy),
                                        float(r), 0.0, 2.0 * math.pi)

    def cyl(self, c, axis, d, h, mode=B_CREATE, targets=None, bore=None):
        """Цилиндр от точки c вдоль axis; bore — диаметр отверстия (кольцо)."""
        xx, yy, _zz = frame_of(axis)
        f = self._sketch(c, xx, yy)
        curves = [self._circ(c, d / 2.0, xx, yy)]
        if bore:
            curves.append(self._circ(c, bore / 2.0, xx, yy))
        for cc in curves:
            f.AddGeometry(cc, INOPT)
        return self._extrude(f, curves, h, mode, targets)

    def holes(self, pts, z0, z1, d):
        uf = NXOpen.UF.UFSession.GetUFSession()
        for (x, y) in pts:
            tg = []
            for b in self.wp.Bodies:
                bb = uf.ModlGeneral.AskBoundingBox(b.Tag)
                if bb[0] - 1.0 <= x <= bb[3] + 1.0 and bb[1] - 1.0 <= y <= bb[4] + 1.0 \
                        and bb[2] - 1.0 <= z0 <= bb[5] + 1.0:
                    tg.append(b)
            if not tg:
                print("HOLE_SKIP %.1f %.1f" % (x, y))
                continue
            self.cyl((x, y, z0 - 1.0), (0.0, 0.0, 1.0), d, (z1 - z0) + 2.0, B_SUBTRACT, tg)


class Det(object):
    def __init__(self, num, fname, name, material, rho, builder, qty=1):
        self.num, self.fname, self.name = num, fname, name
        self.designation = "%s.%03d" % (_D, num) if material != "покупное" else "—"
        self.material, self.rho, self.builder, self.qty = material, rho, builder, qty
        self.nxpart = None


# ── детали стенда ────────────────────────────────────────────────────────────
def build_frame(px):
    """01 Станина: сварная рама + полка шкафа + боковые стойки + верхние балки (2 шт.)."""
    t, w = 60.0, WALL
    for sx in (-1, 1):                                             # ножки
        for sy in (-1, 1):
            xa, xb = sorted((sx * 340.0 - 30.0, sx * 340.0 + 30.0))
            ya, yb = sorted((sy * 240.0 - 30.0, sy * 240.0 + 30.0))
            px.tube(xa, xb, ya, yb, -H_TAB + 40.0, -TAB["T"], w)
            px.cyl((sx * 340.0, sy * 240.0, -H_TAB), (0.0, 0.0, 1.0), 80.0, 40.0)
    for z0 in (-TAB["T"] - t, -H_TAB + 40.0, -400.0):              # пояса
        for sy in (-1, 1):
            px.tube(-310.0, 310.0, sy * 240.0 - 30.0, sy * 240.0 + 30.0, z0, z0 + t, w)
        if z0 != -400.0:
            for sx in (-1, 1):
                px.tube(sx * 340.0 - 30.0, sx * 340.0 + 30.0, -210.0, 210.0, z0, z0 + t, w)
    px.box(-220.0, 220.0, -210.0, 210.0, -400.0, -392.0)           # полка под шкаф
    for sy in (-1, 1):                                             # боковые стойки (одна деталь на сторону)
        for sx in (-1, 1):
            px.box(sx * 290.0 - 70.0, sx * 290.0 + 70.0, sy * 270.0 - 70.0, sy * 270.0 + 70.0, 0.0, 12.0)
            px.tube(sx * 290.0 - 40.0, sx * 290.0 + 40.0, sy * 270.0 - 40.0, sy * 270.0 + 40.0, 12.0, 540.0, 5.0)
        px.box(-350.0, 350.0, sy * 270.0 - 40.0, sy * 270.0 + 40.0, 540.0, 620.0)   # верхняя балка
    px.holes([(sx * 290.0 + dx, sy * 270.0 + dy) for sx in (-1, 1) for sy in (-1, 1)
              for dx in (-45.0, 45.0) for dy in (-45.0, 45.0)], 0.0, 12.0, 9.0)


def build_table(px):
    """02 Плита стола: окно Ø40 под плунжер, 4×Ø6,6 (М6) на (±70; ±65), 16×Ø9 (М8) стойки."""
    x, y = TAB["X"] / 2.0, TAB["Y"] / 2.0
    px.box(-x, x, -y, y, -TAB["T"], 0.0)
    px.holes([(0.0, 0.0)], -TAB["T"], 0.0, 40.0)
    px.holes([(sx * 70.0, sy * 65.0) for sx in (-1, 1) for sy in (-1, 1)], -TAB["T"], 0.0, 6.6)
    px.holes([(sx * 290.0 + dx, sy * 270.0 + dy) for sx in (-1, 1) for sy in (-1, 1)
              for dx in (-45.0, 45.0) for dy in (-45.0, 45.0)], -TAB["T"], 0.0, 9.0)


def build_rail_x(px):
    r = RAIL_X
    for sy in (-1, 1):
        px.box(-r["L"] / 2.0, r["L"] / 2.0, sy * r["Y"] - r["W"] / 2.0, sy * r["Y"] + r["W"] / 2.0,
               r["Z"], r["Z"] + r["H"])


def build_blk_x(px):
    """04 Каретки X HGH25CA — 4 шт."""
    for sy in (-1, 1):
        for sx in (-1, 1):
            x0 = sx * 55.0 - 35.0
            px.box(x0, x0 + 70.0, sy * 270.0 - 24.0, sy * 270.0 + 24.0, 642.0, 682.0)


def build_screw_x(px):
    s = SCREW_X
    for sy in (-1, 1):
        px.cyl((-330.0, sy * s["Y"], s["Z"]), (1.0, 0.0, 0.0), s["D"], 660.0)


def build_gantry(px):
    b = BEAM
    px.box(-b["X"] / 2.0, b["X"] / 2.0, -b["Y"] / 2.0, b["Y"] / 2.0, b["Z0"], b["Z0"] + b["Z"])
    for sy in (-1, 1):                                             # корпуса гаек ШВП X
        px.box(-20.0, 20.0, sy * 240.0 - 18.0, sy * 240.0 + 18.0, 620.0, b["Z0"])


def build_rail_y(px):
    for z in RAIL_Y["Z"]:
        px.box(-40.0, -17.0, -300.0, 300.0, z - 11.5, z + 11.5)


def build_blk_y(px):
    """08 Каретки Y HGH25CA — 4 шт."""
    for z in RAIL_Y["Z"]:
        for sy in (-1, 1):
            y0 = sy * 69.0 - 34.5
            px.box(-65.0, -17.0, y0, y0 + 69.0, z - 12.5, z + 12.5)


def build_carr_y(px):
    px.box(-77.0, -65.0, -130.0, 130.0, 660.0, 820.0)              # плита каретки Y
    px.box(-65.0, -30.0, -30.0, 30.0, 640.0, 780.0)                # переходник к модулю Z
    px.box(-72.0, -40.0, -22.0, 22.0, 710.0, 754.0)                # корпус гайки ШВП Y


def build_screw_y(px):
    s = SCREW_Y
    px.cyl((s["X"], -300.0, s["Z"]), (0.0, 1.0, 0.0), s["D"], 600.0)


def build_zmod(px):
    z = ZMOD
    px.tube(-30.0, 30.0, -30.0, 30.0, z["Z0"], z["Z1"], 5.0)
    px.box(-30.0, 30.0, -30.0, 30.0, z["Z0"], z["Z0"] + 6.0)
    px.box(-30.0, 30.0, -30.0, 30.0, z["Z1"] - 6.0, z["Z1"])


def build_carr_z(px):
    px.box(-60.0, 60.0, -40.0, 40.0, HEAD["BRK"][1], 500.0)
    for sx in (-1, 1):                                             # щёки на профиле модуля Z
        px.box(sx * 30.0 - (10.0 if sx > 0 else 0.0), sx * 30.0 + (0.0 if sx > 0 else 10.0), -40.0, 40.0, 500.0, 570.0)
    px.box(-70.0, -45.0, -17.0, 17.0, 455.0, 495.0)                # корпус гайки ШВП Z


def build_screw_z(px):
    px.cyl((-52.0, 0.0, 500.0), (0.0, 0.0, 1.0), 12.0, 290.0)      # ШВП 1204


def build_motor_z(px):
    px.box(-73.0, -31.0, -21.0, 21.0, 790.0, 830.0)                # 17STH40


def build_head_bracket(px):
    z0, z1 = HEAD["BRK"]
    px.box(-65.0, 65.0, -65.0, 65.0, z0, z1)


def build_fork_out(px):
    px.cyl((0.0, 0.0, 430.0), (0.0, 0.0, 1.0), 56.0, 10.0, bore=40.0)
    for sx in (-1, 1):                                             # уши вдоль X
        px.box(sx * 20.0 - (8.0 if sx > 0 else 0.0), sx * 20.0 + (0.0 if sx > 0 else 8.0), -12.0, 12.0, 411.0, 430.0)


def build_cross(px):
    z = HEAD["CROSS"]
    px.cyl((-27.0, 0.0, z), (1.0, 0.0, 0.0), 8.0, 54.0)
    px.cyl((0.0, -27.0, z), (0.0, 1.0, 0.0), 8.0, 54.0, B_UNITE, list(px.wp.Bodies))


def build_plate_in(px):
    z0, z1 = HEAD["PLATE"]
    px.box(-55.0, 55.0, -55.0, 135.0, z0, z1)
    px.cyl((0.0, 0.0, z0 - 1.0), (0.0, 0.0, 1.0), 30.0, (z1 - z0) + 2.0, B_SUBTRACT, list(px.wp.Bodies))
    for sy in (-1, 1):                                             # уши внутренней вилки (вдоль Y)
        px.box(-12.0, 12.0, sy * 20.0 - (8.0 if sy > 0 else 0.0), sy * 20.0 + (0.0 if sy > 0 else 8.0),
               z1, HEAD["CROSS"] - 4.0)


def build_motor57(px):
    """19 Шаговый двигатель 57STH76 (вал вниз) — привод рыскания."""
    z0, z1 = HEAD["MOTOR"]
    px.box(-28.5, 28.5, -28.5, 28.5, z0, z1)
    px.cyl((0.0, 0.0, z0 - 2.0), (0.0, 0.0, 1.0), 8.0, 4.0)


def build_tsens(px):
    z0, z1 = HEAD["TSENS"]
    px.cyl((0.0, 0.0, z0), (0.0, 0.0, 1.0), 40.0, z1 - z0)
    px.cyl((0.0, 0.0, z0 - 9.0), (0.0, 0.0, 1.0), 10.0, 11.0, B_UNITE, list(px.wp.Bodies))


def build_fsens(px):
    """21 Трёхкомпонентный датчик силы кольцевой конструкции Ø80/Ø45."""
    z0, z1 = HEAD["FSENS"]
    px.cyl((0.0, 0.0, z0), (0.0, 0.0, 1.0), 80.0, z1 - z0, bore=45.0)


def build_clamp(px):
    """22 Захват рукоятки Ø36: кольцо Ø60 с отверстием Ø36,2 (посадка на рукоятку),
    фланец Ø80/Ø45 сверху (переход к датчику силы), ушки оси и стяжного винта."""
    z0, z1 = HEAD["CLAMP"]
    px.cyl((0.0, 0.0, z0), (0.0, 0.0, 1.0), 60.0, z1 - z0)
    px.cyl((0.0, 0.0, z0 - 1.0), (0.0, 0.0, 1.0), 36.2, (z1 - z0) + 2.0, B_SUBTRACT, list(px.wp.Bodies))
    px.cyl((0.0, 0.0, z1), (0.0, 0.0, 1.0), 80.0, 6.0, bore=45.0)   # фланец (отдельное тело)
    px.box(30.0, 50.0, -8.0, 8.0, z1 - 18.0, z1 - 4.0, B_UNITE, list(px.wp.Bodies)[:1])
    px.box(-50.0, -30.0, -8.0, 8.0, z1 - 18.0, z1 - 4.0, B_UNITE, list(px.wp.Bodies)[:1])


def build_sk_bracket(px):
    """23 Подвеска привода скобы (к внутренней плите, перед рукояткой)."""
    px.box(-25.0, 25.0, 125.0, 133.0, 205.0, HEAD["PLATE"][0])
    px.box(-20.0, 20.0, 55.0, 133.0, Z_SK + 12.0, Z_SK + 18.0)


def build_sk_mod(px):
    """24 Привод скобы: корпус ШВП 1204 + двигатель 17STH40 + каретка гайки."""
    px.cyl((0.0, 62.0, Z_SK), (0.0, 1.0, 0.0), 20.0, 33.0)
    px.box(-21.0, 21.0, 95.0, 137.0, Z_SK - 21.0, Z_SK + 21.0, B_UNITE, list(px.wp.Bodies))
    px.box(-14.0, 14.0, 52.0, 62.0, Z_SK - 14.0, Z_SK + 14.0, B_UNITE, list(px.wp.Bodies))


def build_sk_fsens(px):
    """25 Датчик силы канала ОШ (S-образный, 50 Н)."""
    px.box(-12.0, 12.0, 42.0, 62.0, Z_SK - 12.0, Z_SK + 12.0)


def build_sk_pusher(px):
    """26 Толкатель подушечки скобы: шток Ø8 от каретки привода."""
    px.cyl((0.0, 28.5, Z_SK), (0.0, 1.0, 0.0), 8.0, 13.5)


def build_cabinet(px):
    """27 Шкаф управления 400×250×300 на полке станины."""
    px.box(-200.0, 200.0, -170.0, 80.0, -392.0, -92.0)


def build_xmotors(px):
    """28 Двигатели X — 57STH76, 2 шт."""
    for sy in (-1, 1):
        y = sy * SCREW_X["Y"]
        px.box(330.0, 406.0, y - 28.5, y + 28.5, SCREW_X["Z"] - 28.5, SCREW_X["Z"] + 28.5)


def build_ymotor(px):
    s = SCREW_Y
    px.box(s["X"] - 28.5, s["X"] + 28.5, 300.0, 376.0, s["Z"] - 28.5, s["Z"] + 28.5)


DETS = [
    Det(1, "STEND_p01_Станина", "Станина (сварная рама с полкой, стойки, балки)", "Ст3пс5 ГОСТ 535-2005", RHO_STEEL, build_frame),
    Det(2, "STEND_p02_Плита_стола", "Плита стола", "Сталь 45 ГОСТ 1050-2013", RHO_STEEL, build_table),
    Det(3, "STEND_p03_Направляющая_X", "Направляющая HGR25R-700 (2 шт.)", "покупное", RHO_STEEL, build_rail_x, 2),
    Det(4, "STEND_p04_Каретка_X", "Каретка HGH25CA (ось X, 4 шт.)", "покупное", RHO_STEEL, build_blk_x, 4),
    Det(5, "STEND_p05_Винт_X", "Винт ШВП SFU1605-660 (ось X, 2 шт.)", "покупное", RHO_STEEL, build_screw_x, 2),
    Det(6, "STEND_p06_Балка_портала", "Балка портала с корпусами гаек ШВП X", "АД31Т1 ГОСТ 8617-2018", RHO_AL, build_gantry),
    Det(7, "STEND_p07_Направляющая_Y", "Направляющая HGR25R-600 (2 шт.)", "покупное", RHO_STEEL, build_rail_y, 2),
    Det(8, "STEND_p08_Каретка_Y", "Каретка HGH25CA (ось Y, 4 шт.)", "покупное", RHO_STEEL, build_blk_y, 4),
    Det(9, "STEND_p09_Плита_каретки_Y", "Плита каретки Y с переходником", "АК6 Т1 ГОСТ 4784-97", RHO_AK6, build_carr_y),
    Det(10, "STEND_p10_Винт_Y", "Винт ШВП SFU1605-600 (ось Y)", "покупное", RHO_STEEL, build_screw_y),
    Det(11, "STEND_p11_Модуль_Z", "Модуль Z (профиль 60×60×5, L = 280)", "АД31Т1 ГОСТ 8617-2018", RHO_AL, build_zmod),
    Det(12, "STEND_p12_Винт_Z", "Винт ШВП SFU1204-290 (ось Z)", "покупное", RHO_STEEL, build_screw_z),
    Det(13, "STEND_p13_Двигатель_Z", "Двигатель 17STH40-1504 (ось Z)", "покупное", RHO_STEEL, build_motor_z),
    Det(14, "STEND_p14_Каретка_Z", "Каретка Z", "АК6 Т1 ГОСТ 4784-97", RHO_AK6, build_carr_z),
    Det(15, "STEND_p15_Кронштейн_головки", "Кронштейн головки", "АК6 Т1 ГОСТ 4784-97", RHO_AK6, build_head_bracket),
    Det(16, "STEND_p16_Вилка_наружная", "Вилка кардана наружная", "Сталь 45 ГОСТ 1050-2013", RHO_STEEL, build_fork_out),
    Det(17, "STEND_p17_Крестовина", "Крестовина кардана", "Сталь 40Х ГОСТ 4543-71", RHO_STEEL, build_cross),
    Det(18, "STEND_p18_Плита_внутренняя", "Плита внутренняя головки (с ушами вилки)", "АК6 Т1 ГОСТ 4784-97", RHO_AK6, build_plate_in),
    Det(19, "STEND_p19_Двигатель_рыскания", "Двигатель 57STH76-2804 (рыскание)", "покупное", RHO_STEEL, build_motor57),
    Det(20, "STEND_p20_Датчик_момента", "Датчик момента (1 Н·м)", "покупное", RHO_STEEL, build_tsens),
    Det(21, "STEND_p21_Датчик_силы", "Датчик силы трёхкомпонентный (50 Н)", "покупное", RHO_STEEL, build_fsens),
    Det(22, "STEND_p22_Захват", "Захват рукоятки", "АК6 Т1 ГОСТ 4784-97", RHO_AK6, build_clamp),
    Det(23, "STEND_p23_Подвеска_скобы", "Подвеска привода скобы", "АК6 Т1 ГОСТ 4784-97", RHO_AK6, build_sk_bracket),
    Det(24, "STEND_p24_Привод_скобы", "Привод скобы (ШВП 1204 + двигатель 17STH40)", "покупное", RHO_STEEL, build_sk_mod),
    Det(25, "STEND_p25_Датчик_скобы", "Датчик силы канала ОШ (50 Н)", "покупное", RHO_STEEL, build_sk_fsens),
    Det(26, "STEND_p26_Толкатель_скобы", "Толкатель подушечки скобы", "Сталь 45 ГОСТ 1050-2013", RHO_STEEL, build_sk_pusher),
    Det(27, "STEND_p27_Шкаф", "Шкаф управления (Siemens S7-1200)", "покупное", 600.0, build_cabinet),
    Det(28, "STEND_p28_Двигатели_X", "Двигатели 57STH76 (ось X, 2 шт.)", "покупное", RHO_STEEL, build_xmotors, 2),
    Det(29, "STEND_p29_Двигатель_Y", "Двигатель 57STH76 (ось Y)", "покупное", RHO_STEEL, build_ymotor),
    Det(30, "STEND_p30_Болты_крепления", "Болт М6×20 (крепление ИМРУВ, 4 шт.)", "покупное", RHO_STEEL, None, 4),
]


def set_part_attrs(part, designation, name, material):
    for title, val in (("DB_PART_NO", designation), ("DB_PART_NAME", name), ("Материал", material)):
        if val:
            part.SetUserAttribute(title, -1, val, NXOpen.Update.Option.Now)


def reset_wcs(wp):
    m = NXOpen.Matrix3x3()
    m.Xx, m.Xy, m.Xz = 1.0, 0.0, 0.0
    m.Yx, m.Yy, m.Yz = 0.0, 1.0, 0.0
    m.Zx, m.Zy, m.Zz = 0.0, 0.0, 1.0
    wp.WCS.SetOriginAndMatrix(NXOpen.Point3d(0.0, 0.0, 0.0), m)


def main():
    s = NXOpen.Session.GetSession()
    names = [d.fname + ".prt" for d in DETS] + [ASSY_NAME + ".prt"]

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

    def replace(p, what):
        if os.path.exists(p):
            try:
                os.remove(p)
            except OSError as e:
                raise RuntimeError("не удалось заменить %s (закройте его в NX): %s" % (what, e))

    log = []
    for d in DETS:
        if d.builder is None:                                      # покупной крепёж — не строим
            continue
        p = os.path.join(OUT_DIR, d.fname + ".prt")
        print("BUILD %s" % d.fname)
        replace(p, d.fname)
        wp = s.Parts.NewDisplay(p, NXOpen.Part.Units.Millimeters)
        d.nxpart = wp
        d.builder(Px(wp))
        reset_wcs(wp)
        for b in wp.Bodies:
            b.Density = d.rho
        set_part_attrs(wp, d.designation, d.name, d.material)
        wp.Save(NXOpen.BasePart.SaveComponents.TrueValue, NXOpen.BasePart.CloseAfterSave.FalseValue)
        vol = None
        try:
            mp = wp.MeasureManager.NewMassProperties(
                [wp.UnitCollection.FindObject(n) for n in
                 ("SquareMilliMeter", "CubicMilliMeter", "Gram", "MilliMeter", "Newton")],
                0.9999, list(wp.Bodies))
            vol = mp.Volume
        except Exception as e:
            log.append("MASS_FAIL %s: %s" % (d.fname, e.__class__.__name__))
        mass = vol * d.rho * 1e-9 if vol is not None else 0.0
        log.append("%02d\t%-32s\t%9.1f\t%7.1f" % (d.num, d.fname, vol or 0.0, mass))

    replace(os.path.join(OUT_DIR, ASSY_NAME + ".prt"), ASSY_NAME)
    asm = s.Parts.NewDisplay(os.path.join(OUT_DIR, ASSY_NAME + ".prt"), NXOpen.Part.Units.Millimeters)
    im = NXOpen.Matrix3x3()
    im.Xx, im.Xy, im.Xz = 1.0, 0.0, 0.0
    im.Yx, im.Yy, im.Yz = 0.0, 1.0, 0.0
    im.Zx, im.Zy, im.Zz = 0.0, 0.0, 1.0
    for d in DETS:
        if d.nxpart is None:
            continue
        for i in range(d.qty):
            iname = d.fname if d.qty == 1 else "%s_%02d" % (d.fname, i + 1)
            res = asm.ComponentAssembly.AddComponent(d.nxpart, "Entire Part", iname,
                                                     NXOpen.Point3d(0.0, 0.0, 0.0), im, -1)
    if os.path.exists(IMRUV_ASM):
        res = asm.ComponentAssembly.AddComponent(IMRUV_ASM, "Entire Part", "IMRUV_uzel_sborka",
                                                 NXOpen.Point3d(0.0, 0.0, 0.0), im, -1)
        log.append("IMRUV_ADDED")
    else:
        log.append("IMRUV_MISSING %s" % IMRUV_ASM)
    set_part_attrs(asm, ASSY_NO, "Стенд испытаний ИМРУВ. Сборка", "")
    reset_wcs(asm)
    asm.Save(NXOpen.BasePart.SaveComponents.TrueValue, NXOpen.BasePart.CloseAfterSave.FalseValue)
    comps = []
    for c in asm.ComponentAssembly.RootComponent.GetChildren():
        comps.append(c)

    # Parasolid сборки (для чертежей в КОМПАС) и STL
    for c in comps:
        try:
            asm.ComponentAssembly.ReplaceReferenceSet(c, "Entire Part")
        except Exception:
            pass
    for prt in s.Parts:
        if prt is not asm and not prt.IsFullyLoaded:
            try:
                prt.LoadFully()
            except Exception:
                pass
    try:
        pe = s.DexManager.CreateParasolidExporter()
        pe.ExportFrom = NXOpen.ParasolidExporter.ExportFromOption.DisplayedPart
        pe.ObjectTypes.Solids = True
        pe.ObjectTypes.Surfaces = True
        pe.ObjectTypes.Curves = True
        pe.ExportSelectionBlock.SelectionScope = NXOpen.ObjectSelector.Scope.EntireAssembly
        pe.OutputFile = os.path.join(OUT_DIR, "STEND_sborka.x_t")
        pe.Commit()
        pe.Destroy()
        log.append("X_T_OK")
    except Exception as e:
        log.append("X_T_FAIL %s: %s" % (e.__class__.__name__, e))
    try:
        asm.WCS.SetOriginAndMatrix(NXOpen.Point3d(0.0, 0.0, 0.0), im)
        sc = s.DexManager.CreateStlCreator()
        arr = sc.ExportSelectionBlock
        arr.SetArray(list(asm.Bodies))
        sc.ChordalTol = 0.05
        sc.AngularTol = 0.5
        sc.OutputType = NXOpen.STLCreator.OutputTypeEnum.Binary
        sc.OutputFile = os.path.join(OUT_DIR, "STEND_sborka.stl")
        sc.Commit()
        sc.Destroy()
        log.append("STL_OK")
    except Exception as e:
        log.append("STL_FAIL %s: %s" % (e.__class__.__name__, e))
    with open(os.path.join(OUT_DIR, "STEND_build.log"), "w", encoding="utf-8") as fh:
        fh.write("Детали стенда (объём мм3, масса г):\n" + "\n".join(log) + "\n")
    print("STEND_BUILD_OK comps=%d" % len(comps))


if __name__ == "__main__":
    try:
        main()
    finally:
        pass
