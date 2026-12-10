# -*- coding: utf-8 -*-
"""
ИМРУВ — проверка кинематики сборки (механизма).
Siemens NX 2412, NX Open, Python-журнал.

Запуск:
  "C:\\Program Files\\Siemens\\NX2412\\NXBIN\\run_journal.exe" ИМРУВ_проверка_кинематики_NX.py

Файл сборки не изменяется — ничего не сохраняется. Результат — IMRUV_verify_kin.log рядом
со сборкой.

Что проверяется (сборка открывается с диска — заодно проверяется, что ограничения,
выражения и междетальные связи пружин сохранились):
  1. все ограничения решены; именованные углы и пределы на месте;
  2. задание углов выражениями (тангаж, крен, рыскание по отдельности и вместе, до пределов
     ±22°/±20°/±15°): рама поворачивается вокруг оси Y через точку O, плита — вокруг оси X
     рамы, вал — вокруг своей оси Z; неподвижные детали не смещаются; подшипники остаются в
     гнёздах; плунжер, пины и пружины следуют за углами; пины и пружины рыскания жёстко
     следуют за кронштейнами на корпусе опоры 520 (поз. 14) — сжимаются только при рыскании;
  3. геометрия контактов: площадки плунжера касаются нижней плоскости кольца (без зазора и
     без вдавливания), грань упора вала касается торца головки пина;
  4. зазоры между подвижными звеньями и неподвижными деталями при изменении углов — и углы
     первого касания (реальные пределы хода по геометрии модели); отдельный скан: узел
     рыскания (кронштейны на корпусе опоры, пины, пружины) против рамы при отрицательном
     крене до −20° и при сочетании крен −20° × рыскание ±15°;
  5. перетаскивание рукоятки (как мышью в окне NX): решатель записывает углы в выражения,
     ведомые звенья пересчитываются, пределы удерживаются.
"""

import math
import os
import traceback

import NXOpen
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
else:
    OUT_DIR = HERE
ASSY = os.path.join(OUT_DIR, "IMRUV_uzel_sborka.prt")
LOGF = os.path.join(OUT_DIR, "IMRUV_verify_kin.log")
LOG = []
FAILS = []                    # замечания, из-за которых итог отрицательный

# геометрия модели (как в скрипте деталировки)
PAD = dict(R=32.4, LEN=16.0, WID=6.0, H=3.1, Z=73.9)
RING = dict(D=84.0, D_IN=56.0, Z=77.0)
LUG = dict(Z=(118.0, 126.0), Z_LOC=(36.5, 44.5), Y=21.0, X=(4.0, 20.5), PIN_X=12.0, PIN_Z=121.0,
           HEAD_D=12.0)          # Z_LOC — грань упора в координатах вала (начало вала z = 81,5)
RRAD = (PAD["LEN"] / 2) ** 2 / (2 * PAD["H"]) + PAD["H"] / 2
RTAN = (PAD["WID"] / 2) ** 2 / (2 * PAD["H"]) + PAD["H"] / 2
O = (0.0, 0.0, 95.0)
LIM = dict(pitch=22.0, roll=20.0, yaw=15.0)
SS = NXOpen.Positioning.Constraint.SolverStatus


def log(m=""):
    LOG.append(str(m))


def fail(m):
    FAILS.append(m)
    log("  НЕ СХОДИТСЯ: " + m)


def st_name(stt):
    for nm in dir(SS):
        if nm[:1].isupper() and stt == getattr(SS, nm):
            return nm
    return str(stt)


def st_of(c):
    try:
        return st_name(c.GetConstraintStatus())
    except Exception:
        return "?"


# ---------------------------------------------------------------- векторы и матрицы
def v_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def v_add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def v_dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def v_len(a):
    return math.sqrt(v_dot(a, a))


def m_t(A):
    return ((A[0][0], A[1][0], A[2][0]), (A[0][1], A[1][1], A[2][1]), (A[0][2], A[1][2], A[2][2]))


def m_mul(A, B):
    return tuple(tuple(A[i][0] * B[0][j] + A[i][1] * B[1][j] + A[i][2] * B[2][j] for j in range(3))
                 for i in range(3))


def m_v(A, v):
    return (v_dot(A[0], v), v_dot(A[1], v), v_dot(A[2], v))


def tf(c):
    o, m = c.GetPosition()
    return (o.X, o.Y, o.Z), ((m.Xx, m.Xy, m.Xz), (m.Yx, m.Yy, m.Yz), (m.Zx, m.Zy, m.Zz))


def tf_diff(A, B):
    return max([abs(A[0][i] - B[0][i]) for i in range(3)]
               + [abs(A[1][i][j] - B[1][i][j]) for i in range(3) for j in range(3)])


def m_diff(A, B):
    return max(abs(A[i][j] - B[i][j]) for i in range(3) for j in range(3))


def rot_y(a):
    ca, sa = math.cos(a), math.sin(a)
    return ((ca, 0.0, sa), (0.0, 1.0, 0.0), (-sa, 0.0, ca))


def rot_x(a):
    ca, sa = math.cos(a), math.sin(a)
    return ((1.0, 0.0, 0.0), (0.0, ca, -sa), (0.0, sa, ca))


def rot_z(a):
    ca, sa = math.cos(a), math.sin(a)
    return ((ca, -sa, 0.0), (sa, ca, 0.0), (0.0, 0.0, 1.0))


def turn(m, a):
    """Матрица поворота вокруг оси m (0 — X, 1 — Y, 2 — Z) на угол a."""
    return (rot_x, rot_y, rot_z)[m](a)


def g_rad(t):
    return RRAD - math.sqrt(max(RRAD * RRAD - t * t, 0.0))


def g_tan(s):
    return RTAN - math.sqrt(max(RTAN * RTAN - s * s, 0.0))


def main():
    s = NXOpen.Session.GetSession()
    uf = NXOpen.UF.UFSession.GetUFSession()
    s.Parts.CloseAll(NXOpen.BasePart.CloseModified.CloseModified, None)
    asm, _st = s.Parts.OpenBaseDisplay(ASSY)
    mm = asm.UnitCollection.FindObject("MilliMeter")
    pos = asm.ComponentAssembly.Positioner
    cons = list(pos.Constraints)

    def update():
        mark = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "u")
        s.UpdateManager.DoUpdate(mark)

    def solve():
        net = pos.EstablishNetwork()
        for c in cons:
            net.AddConstraint(c)
        net.Solve()
        net.ApplyToModel()
        pos.ClearNetwork()
        update()

    # ------------------------------------------------------------ 1. ограничения
    log("СБОРКА %s" % os.path.basename(ASSY))
    bad = [(c.Name, st_of(c)) for c in cons if st_of(c) != "Solved"]
    log("ограничений %d, решено %d%s" % (len(cons), len(cons) - len(bad),
                                          ("" if not bad else "; НЕ решено: " + ", ".join("%s=%s" % b for b in bad))))
    if bad:
        fail("не все ограничения решены")
    ang = {}
    for c in cons:
        try:
            if c.Expression.Name in ("ugol_tangazh", "ugol_kren", "ugol_ryskanie"):
                ang[c.Expression.Name] = c
        except Exception:
            pass
    names = dict(pitch="ugol_tangazh", roll="ugol_kren", yaw="ugol_ryskanie")
    for key, lim in LIM.items():
        c = ang.get(names[key])
        if c is None:
            fail("нет ограничения угла %s" % names[key])
            continue
        log("  %-16s = %6.2f  пределы %s…%s (включены: %s/%s), перетаскивание: %s" % (
            names[key], c.Expression.Value, c.LowerLimitExpression.Value, c.UpperLimitExpression.Value,
            c.LowerLimitEnabled, c.UpperLimitEnabled, "да" if c.ExpressionDriven else "нет (угол задаётся выражением)"))
        if abs(c.LowerLimitExpression.Value + lim) > 1e-6 or abs(c.UpperLimitExpression.Value - lim) > 1e-6:
            fail("пределы %s не ±%g" % (names[key], lim))
    for nm in ("osadka_plunzhera", "khod_pina", "opora_ploshchadki", "dlina_pruzhiny_paketa_osn",
               "dlina_pruzhiny_paketa_rez", "dlina_pruzhiny_ryskaniya_X_plus", "dlina_pruzhiny_ryskaniya_X_minus"):
        try:
            asm.Expressions.FindObject(nm)
        except Exception:
            fail("нет выражения %s" % nm)
    yaw_drag = ang[names["yaw"]].ExpressionDriven if names["yaw"] in ang else None

    # ------------------------------------------------------------ компоненты
    comps = {}
    for c in asm.ComponentAssembly.RootComponent.GetChildren():
        nm = c.Prototype.Name.upper()
        key = nm[7:9]
        if key == "18":
            key = "18b" if nm.endswith("_2") else "18a"
        if not c.Prototype.IsFullyLoaded:
            c.Prototype.LoadFully()
        comps.setdefault(key, []).append(c)
    T0 = {}
    for c in asm.ComponentAssembly.RootComponent.GetChildren():
        T0[c] = tf(c)

    def one(key):
        if len(comps[key]) != 1:
            fail("деталь %s: экземпляров %d" % (key, len(comps[key])))
        return comps[key][0]

    def pick(key, axis, sign):
        best = None
        for c in comps[key]:
            if best is None or sign * tf(c)[0][axis] > sign * tf(best)[0][axis]:
                best = c
        return best

    housing, frame, plate, ring, h520, shaft = one("01"), one("12"), one("08"), one("09"), one("14"), one("15")
    cover, cup, plunger, ucup = one("03"), one("04"), one("07"), one("54")
    grip = one("24")
    brg_y = {"+": pick("30", 1, 1.0), "-": pick("30", 1, -1.0)}
    brg_x = {"+": pick("30", 0, 1.0), "-": pick("30", 0, -1.0)}
    brg_z = {"+": pick("31", 2, 1.0), "-": pick("31", 2, -1.0)}
    pin = {"+": pick("53", 0, 1.0), "-": pick("53", 0, -1.0)}
    kre = {"+": pick("52", 0, 1.0), "-": pick("52", 0, -1.0)}
    fixed = [c for k in ("01", "02", "03", "04", "05", "06", "10", "11", "33", "36", "41") for c in comps[k]]
    bodies = {}
    for c in asm.ComponentAssembly.RootComponent.GetChildren():
        bodies[c] = list(c.Prototype.Bodies)

    def bbox_len(c, axis):
        b = uf.ModlGeneral.AskBoundingBox(bodies[c][0].Tag)
        return b[axis + 3] - b[axis]

    def mindist(ca, cb):
        best = 1e9
        for ba in bodies[ca]:
            for bb in bodies[cb]:
                try:
                    d = asm.MeasureManager.NewDistance(
                        mm, NXOpen.MeasureManager.MeasureType.Minimum, ca.FindOccurrence(ba),
                        cb.FindOccurrence(bb)).Value
                except Exception:
                    d = float("nan")
                if d < best:
                    best = d
        return best

    # ------------------------------------------------------------ управление углами
    def set_angles(t, k, r):
        for c in ang.values():
            c.ExpressionDriven = False
        ang[names["pitch"]].Expression.Value = t
        ang[names["roll"]].Expression.Value = k
        ang[names["yaw"]].Expression.Value = r
        solve()

    def drag_mode():
        ang[names["pitch"]].ExpressionDriven = True
        ang[names["roll"]].ExpressionDriven = True
        ang[names["yaw"]].ExpressionDriven = bool(yaw_drag)
        solve()

    def vals():
        return [ang[names[k]].Expression.Value for k in ("pitch", "roll", "yaw")]

    def ex(nm):
        return asm.Expressions.FindObject(nm).Value

    def axis_line(c, base, axis_world):
        """Ось подшипника (точка — его начало, направление — образ локальной оси) в текущих
        координатах детали base. Матрица: строки — образы локальных осей в мире."""
        oc, Mc = tf(c)
        ob, Mb = tf(base)
        d_w = m_v(m_t(Mc), m_v(T0[c][1], axis_world))     # ось в мире (сейчас)
        return m_v(Mb, v_sub(oc, ob)), m_v(Mb, d_w)       # в координатах base

    def pose_checks(tag, t, k, r, sgn):
        """Проверки позы; sgn — знаки (угол звена = sgn*значение выражения).
        Матрица компонента: строки — образы локальных осей в мире (local->world = M^T)."""
        of, Mf = tf(frame)
        opl, Mpl = tf(plunger)
        o0f, M0f = T0[frame]
        o0p, M0p = T0[plate]
        o0s, M0s = T0[shaft]
        a, b, th = ang_ax(Mf, tf(plate)[1], tf(shaft)[1])
        got = (a, b, th)
        want = (sgn[0] * t, sgn[1] * k, sgn[2] * r)
        if max(abs(got[i] - want[i]) for i in range(3)) > 0.03:
            fail("%s: углы звеньев %.3f/%.3f/%.3f, ожидалось %.3f/%.3f/%.3f" % ((tag,) + got + want))
        # чистота поворотов: рама вокруг +Y, плита вокруг +X (в раме), вал вокруг +Z (в плите)
        if abs(Mf[0][1]) + abs(Mf[1][0]) + abs(Mf[1][2]) + abs(Mf[2][0]) + abs(Mf[2][1]) \
                + abs(Mf[1][1] - 1.0) > 1e-6:
            fail("%s: рама повернулась не вокруг оси Y" % tag)
        ex_p = m_v(Mf, tf(plate)[1][0])
        ez_p = m_v(Mf, tf(plate)[1][2])
        if abs(ex_p[0] - 1.0) + abs(ex_p[1]) + abs(ex_p[2]) + abs(ez_p[0]) > 1e-6:
            fail("%s: плита повернулась не вокруг оси X рамы" % tag)
        ey_s = m_v(tf(plate)[1], tf(shaft)[1][1])
        ez_s = m_v(tf(plate)[1], tf(shaft)[1][2])
        if abs(ey_s[2]) + abs(ez_s[0]) + abs(ez_s[1]) + abs(ez_s[2] - 1.0) > 1e-6:
            fail("%s: вал повернулся не вокруг своей оси" % tag)
        # оси проходят через O: начало звена = O + поворот(начало_нейтраль − O)
        exp_f = v_add(O, m_v(m_t(Mf), v_sub(o0f, O)))
        if v_len(v_sub(of, exp_f)) > 1e-4:
            fail("%s: ось рамы не проходит через O (смещение %.4f мм)" % (tag, v_len(v_sub(of, exp_f))))
        O_f0 = m_v(M0f, v_sub(O, o0f))
        d_f0 = m_v(M0f, v_sub(T0[plate][0], o0f))
        d1 = v_add(O_f0, m_v(rot_x(math.radians(b)), v_sub(d_f0, O_f0)))
        exp_p = v_add(of, m_v(m_t(Mf), d1))
        if v_len(v_sub(tf(plate)[0], exp_p)) > 1e-4:
            fail("%s: ось плиты не проходит через O (смещение %.4f мм)" % (tag, v_len(v_sub(tf(plate)[0], exp_p))))
        O_p0 = m_v(M0p, v_sub(O, o0p))
        d_p0 = m_v(M0p, v_sub(o0s, o0p))
        d1 = v_add(O_p0, m_v(rot_z(math.radians(th)), v_sub(d_p0, O_p0)))
        exp_s = v_add(tf(plate)[0], m_v(m_t(tf(plate)[1]), d1))
        if v_len(v_sub(tf(shaft)[0], exp_s)) > 1e-4:
            fail("%s: ось вала не проходит через O (смещение %.4f мм)" % (tag, v_len(v_sub(tf(shaft)[0], exp_s))))
        # неподвижные детали
        for c in fixed:
            if tf_diff(tf(c), T0[c]) > 1e-6:
                fail("%s: неподвижная деталь %s сместилась" % (tag, c.Name))
        # подшипники в гнёздах
        for c, base, ax in ((brg_y["+"], housing, (0.0, 1.0, 0.0)), (brg_y["-"], housing, (0.0, 1.0, 0.0)),
                            (brg_x["+"], frame, (1.0, 0.0, 0.0)), (brg_x["-"], frame, (1.0, 0.0, 0.0)),
                            (brg_z["+"], h520, (0.0, 0.0, 1.0)), (brg_z["-"], h520, (0.0, 0.0, 1.0))):
            p0, d0 = axis_line_neutral[c, base, ax]
            p1, d1 = axis_line(c, base, ax)
            if v_len(v_sub(p0, p1)) > 1e-4 or v_len(v_sub(d0, d1)) > 1e-4:
                fail("%s: подшипник %s вышел из гнезда (точка %.5f, ось %.5f)" % (
                    tag, c.Name, v_len(v_sub(p0, p1)), v_len(v_sub(d0, d1))))
        # плунжер: только вниз на осадку, без поворота; верхний стакан следует за ним
        dpl = v_sub(opl, T0[plunger][0])
        sag = ex("osadka_plunzhera")
        if abs(dpl[0]) + abs(dpl[1]) > 1e-6 or abs(-dpl[2] - sag) > 1e-4 \
                or m_diff(Mpl, T0[plunger][1]) > 1e-9:
            fail("%s: плунжер сместился на (%.4f;%.4f;%.4f), осадка по выражению %.4f" % ((tag,) + dpl + (sag,)))
        if m_diff(tf(ucup)[1], T0[ucup][1]) > 1e-9 \
                or v_len(v_sub(v_sub(tf(ucup)[0], T0[ucup][0]), dpl)) > 1e-6:
            fail("%s: верхний стакан не следует за плунжером" % tag)
        # пины жёстко следуют за кронштейнами на корпусе опоры 520 (поз. 14): смещение
        # проверяем в координатах корпуса опоры — только ход вдоль оси пина от рыскания
        oh, Mh = tf(h520)
        o0h, M0h = T0[h520]
        for sg in ("+", "-"):
            p_l = m_v(Mh, v_sub(tf(pin[sg])[0], oh))
            p0_l = m_v(M0h, v_sub(T0[pin[sg]][0], o0h))
            dl = v_sub(p_l, p0_l)
            kh = ex("khod_pin_X_%s" % ("plus" if sg == "+" else "minus"))
            if abs(dl[0]) + abs(dl[2]) > 1e-6 or abs(dl[1] - kh) > 1e-4:
                fail("%s: пин X %s сместился в координатах корпуса опоры на (%.4f;%.4f;%.4f), ход %.4f" % (
                    (tag, sg) + dl + (kh,)))
        # пружины: габарит вдоль оси = выражению длины
        for c, ax, nm in ((one("10"), 2, "dlina_pruzhiny_paketa_osn"), (one("11"), 2, "dlina_pruzhiny_paketa_rez"),
                          (comps["18a"][0], 1, "dlina_pruzhiny_ryskaniya_X_plus"),
                          (comps["18b"][0], 1, "dlina_pruzhiny_ryskaniya_X_minus")):
            if abs(bbox_len(c, ax) - ex(nm)) > 0.06:
                fail("%s: длина пружины %s %.3f, по выражению %.3f" % (tag, c.Name, bbox_len(c, ax), ex(nm)))
        return got

    def pad_gap():
        """Зазор между верхом площадок и нижней плоскостью кольца: (минимум, число точек
        вдавливания). Отрицательный минимум — площадки выше плоскости кольца (вдавливание)."""
        opl, Mpl = tf(plunger)
        orr, Mr = tf(ring)
        o0r, M0r = T0[ring]
        o0pl, M0pl = T0[plunger]
        q_loc = m_v(M0r, v_sub((0.0, 0.0, RING["Z"]), o0r))       # точка плоскости в прототипе кольца
        Q = v_add(orr, m_v(m_t(Mr), q_loc))
        n = Mr[2]                                                  # локальная Z кольца в мире
        best, npen = 1e9, 0
        for kk in range(4):
            a = math.radians(45.0 + 90.0 * kk)
            ca, sa = math.cos(a), math.sin(a)
            cx, cy = PAD["R"] * ca, PAD["R"] * sa
            for i in range(-16, 17):
                t = 0.5 * i
                for j in range(-12, 13):
                    sq = 0.25 * j
                    g = max(g_rad(t), g_tan(sq))
                    x0 = (cx + ca * t - sa * sq, cy + sa * t + ca * sq, PAD["Z"] + PAD["H"] - g)
                    x = v_add(opl, m_v(m_t(Mpl), m_v(M0pl, v_sub(x0, o0pl))))
                    d = v_sub(x, Q)
                    h = v_dot(d, n)
                    rad = v_len(v_sub(d, tuple(h * q for q in n)))
                    if 28.0 - 0.05 <= rad <= 42.0 + 0.05:
                        best = min(best, -h)
                        npen += 1 if -h < -0.01 else 0
        return best, npen

    def pin_gap(sg):
        """Зазор между задним торцом головки пина и гранью его упора (y = 21 в координатах вала)
        по точкам торца, приходящимся на грань."""
        on, Mn = tf(pin[sg])
        os_, Ms = tf(shaft)
        o0n, M0n = T0[pin[sg]]
        o0s, M0s = T0[shaft]
        sx = 1.0 if sg == "+" else -1.0
        best = 1e9
        for i in range(0, 13):
            rho = LUG["HEAD_D"] / 2 * i / 12.0
            for j in range(0, 24):
                ph = 2 * math.pi * j / 24.0
                x0 = (sx * LUG["PIN_X"] + rho * math.cos(ph), LUG["Y"], LUG["PIN_Z"] + rho * math.sin(ph))
                x = v_add(on, m_v(m_t(Mn), m_v(M0n, v_sub(x0, o0n))))
                xl = m_v(Ms, v_sub(x, os_))                        # точка в координатах вала
                if (min(LUG["X"]) - 0.01 <= sx * xl[0] <= max(LUG["X"]) + 0.01
                        and LUG["Z_LOC"][0] - 0.01 <= xl[2] <= LUG["Z_LOC"][1] + 0.01):
                    best = min(best, xl[1] - LUG["Y"])
        return best

    def contact_checks(tag, strict=True):
        """strict — контакт площадка—кольцо обязателен (одиночные наклоны и умеренные сочетания);
        при больших сочетаниях кольцо на стороне наклона отходит от площадок (геометрия v7)."""
        g, npen = pad_gap()
        if g > 0.5 or g < -0.06 or (npen and strict):
            fail("%s: зазор площадка—кольцо %.3f мм (точек вдавливания %d)" % (tag, g, npen))
        elif not strict and g > 0.5:
            log("    ! %s: кольцо отошло от площадок на %.3f мм (комбинированный наклон)" % (tag, g))
        gp, gm = pin_gap("+"), pin_gap("-")
        for sg, g2 in (("+", gp), ("-", gm)):
            if g2 > 0.08 or g2 < -0.06:
                fail("%s: зазор пин X %s — упор %.3f мм" % (tag, sg, g2))
        return g, gp, gm

    # нейтральные оси подшипников
    axis_line_neutral = {}
    for c, base, ax in ((brg_y["+"], housing, (0.0, 1.0, 0.0)), (brg_y["-"], housing, (0.0, 1.0, 0.0)),
                        (brg_x["+"], frame, (1.0, 0.0, 0.0)), (brg_x["-"], frame, (1.0, 0.0, 0.0)),
                        (brg_z["+"], h520, (0.0, 0.0, 1.0)), (brg_z["-"], h520, (0.0, 0.0, 1.0))):
        axis_line_neutral[c, base, ax] = axis_line(c, base, ax)

    # ------------------------------------------------------------ 2. позы
    log("")
    log("ПОЗЫ (углы задаются выражениями; проверяются повороты звеньев вокруг осей через O, "
        "неподвижные детали, гнёзда подшипников, плунжер, пины, пружины, контакты)")
    # знаки: угол звена = sgn * значение выражения
    def ang_ax(Mf_, Mp_, Ms_):
        """Углы звеньев (град): тангаж — рама вокруг +Y, крен — плита вокруг +X в координатах
        рамы, рыскание — вал вокруг +Z в координатах плиты (строки матрицы — образы локальных
        осей в мире)."""
        e = Mf_[0]
        a = math.degrees(math.atan2(-e[2], e[0]))
        ef = m_v(Mf_, Mp_[1])
        b = math.degrees(math.atan2(ef[2], ef[1]))
        es = m_v(Mp_, Ms_[0])
        th = math.degrees(math.atan2(es[1], es[0]))
        return a, b, th

    sgn = [0.0, 0.0, 0.0]
    for i, key in enumerate(("pitch", "roll", "yaw")):
        set_angles(10.0 if i == 0 else 0.0, 10.0 if i == 1 else 0.0, 10.0 if i == 2 else 0.0)
        got = ang_ax(tf(frame)[1], tf(plate)[1], tf(shaft)[1])
        sgn[i] = 1.0 if got[i] > 0 else -1.0

    log("знаки: угол звена = значение выражения × (%+.0f; %+.0f; %+.0f) для ugol_tangazh / ugol_kren / ugol_ryskanie"
        % tuple(sgn))
    poses = [(0.0, 0.0, 0.0), (10.0, 0.0, 0.0), (-10.0, 0.0, 0.0), (0.0, 10.0, 0.0), (0.0, -10.0, 0.0),
             (0.0, 0.0, 10.0), (0.0, 0.0, -10.0), (22.0, 0.0, 0.0), (0.0, 20.0, 0.0), (0.0, 0.0, 15.0),
             (22.0, 20.0, 0.0), (-22.0, -20.0, 0.0), (22.0, -20.0, 0.0), (15.0, -12.0, 10.0),
             (-15.0, 12.0, -15.0), (22.0, 20.0, 15.0)]
    log("  тангаж  крен  рыскан | осадка, мм | ход пинов +/−, мм | пружины: пакет осн/рез, рыскан. +/−, мм | "
        "зазоры: площадки—кольцо, пины—упоры")
    for (t, k, r) in poses:
        set_angles(t, k, r)
        tag = "поза (%g; %g; %g)" % (t, k, r)
        pose_checks(tag, t, k, r, sgn)
        g, gp, gm = contact_checks(tag, strict=max(abs(t), abs(k)) <= 15)
        log("  %6.1f %5.1f %6.1f | %10.3f | %5.2f/%-5.2f | %6.2f/%-5.2f  %5.2f/%-5.2f | %+.3f; %+.3f/%+.3f" % (
            t, k, r, ex("osadka_plunzhera"), ex("khod_pin_X_plus"), ex("khod_pin_X_minus"),
            bbox_len(one("10"), 2), bbox_len(one("11"), 2), bbox_len(comps["18a"][0], 1), bbox_len(comps["18b"][0], 1),
            g, gp, gm))
        bad = [st_of(c) for c in cons if st_of(c) != "Solved"]
        if bad:
            fail("%s: статусы ограничений %s" % (tag, sorted(set(bad))))
    set_angles(0.0, 0.0, 0.0)

    # ------------------------------------------------------------ 4. зазоры
    log("")
    log("ЗАЗОРЫ (минимальные расстояния по измерению NX), мм")
    pairs = [
        ("рама, винты 32, подшипники 608 крена — крышка",
         [frame] + comps["32"] + [brg_x["+"], brg_x["-"]], [cover]),
        ("рама — упорные винты 33", [frame] + comps["32"], comps["33"]),
        ("рама — корпус", [frame], [housing]),
        ("плита, кольцо, корпус опоры, кронштейны пинов — крышка",
         [plate, ring, h520] + comps["52"], [cover]),
        ("вал, рукоятка, скоба — крышка", [shaft, grip, one("25")], [cover]),
        ("плита, корпус опоры — рама", [plate, h520], [frame]),
        ("кронштейны пинов — рама (ход при крене)", comps["52"], [frame]),
        ("вал — кронштейны пинов", [shaft], comps["52"]),
        ("стакан верхний — стакан", [ucup], [cup]),
        ("пины, пружины рыскания — рама (ход при крене)",
         [pin["+"], pin["-"], comps["18a"][0], comps["18b"][0]], [frame]),
        ("пины — кронштейны", [pin["+"], pin["-"]], comps["52"]),
    ]

    def clearances():
        out = []
        for nm, ga, gb in pairs:
            best = min(mindist(ca, cb) for ca in ga for cb in gb)
            out.append(best)
        return out

    c0 = clearances()
    for (nm, _ga, _gb), d in zip(pairs, c0):
        log("  нейтраль: %-62s %7.3f" % (nm, d))
    log("")
    log("  угол | " + " | ".join("П%d" % (i + 1) for i in range(len(pairs))))
    first = [None] * len(pairs)
    scan = ([(float(v), 0.0, 0.0) for v in range(0, 23)] + [(0.0, float(v), 0.0) for v in range(0, 21)]
            + [(0.0, 0.0, float(v)) for v in range(0, 16)])
    for (t, k, r) in scan[1:]:
        set_angles(t, k, r)
        cl = clearances()
        log("  %5.0f | " % max(t, k, r) + " | ".join("%7.3f" % d for d in cl))
        for i, d in enumerate(cl):
            if first[i] is None and c0[i] > 1e-4 and d < 1e-3:
                what = "тангаж" if t else ("крен" if k else "рыскание")
                first[i] = "%s %g°" % (what, max(t, k, r))
    set_angles(0.0, 0.0, 0.0)
    log("")
    log("ПЕРВОЕ КАСАНИЕ при увеличении угла (пределы хода по геометрии модели):")
    for i, (nm, _ga, _gb) in enumerate(pairs):
        log("  П%d %-62s %s" % (i + 1, nm, first[i] if first[i] else
                                ("контакт в нейтрали" if c0[i] <= 1e-4 else "в пределах ±22°/±20°/±15° не касается")))

    # узел рыскания (кронштейны поз. 52 на корпусе опоры, пины, пружины) против рамы:
    # опасное направление — отрицательный крен (корпус опоры с кронштейнами уходит к
    # верхним рёбрам окна рамы), отдельно — предельное сочетание с рысканием (вылет пина)
    yaw_unit = comps["52"] + [pin["+"], pin["-"], comps["18a"][0], comps["18b"][0]]
    log("")
    log("УЗЕЛ РЫСКАНИЯ ПРОТИВ РАМЫ (кронштейны, пины, пружины; крепление — корпус опоры 520):")
    worst = 1e9
    for v in range(1, 21):
        set_angles(0.0, -float(v), 0.0)
        d = min(mindist(c, frame) for c in yaw_unit)
        worst = min(worst, d)
        if d < 1e-3:
            fail("крен −%d°: узел рыскания задевает раму (зазор %.3f мм)" % (v, d))
            break
    log("  крен 0…−20°: минимальный зазор до рамы %.3f мм" % worst)
    for r in (-15.0, 15.0):
        set_angles(0.0, -20.0, r)
        d = min(mindist(c, frame) for c in yaw_unit)
        log("  крен −20° + рыскание %+.0f°: зазор %.3f мм" % (r, d))
        if d < -1e-3:
            fail("крен −20° + рыскание %+.0f°: узел рыскания задевает раму (%.3f мм)" % (r, d))
    set_angles(0.0, 0.0, 0.0)

    # ------------------------------------------------------------ 5. перетаскивание
    log("")
    log("ПЕРЕТЯГИВАНИЕ (как мышью: поворотное — решатель сам пишет углы в выражения)")
    drag_mode()
    for axis, nm, lim in ((1, "вокруг оси Y (тангаж)", LIM["pitch"]), (0, "вокруг оси X (крен)", LIM["roll"]),
                          (2, "вокруг оси Z (рыскание)", LIM["yaw"])):
        set_angles(0.0, 0.0, 0.0)
        drag_mode()
        free = (axis != 2) or bool(yaw_drag)
        row = []
        for step in (8.0, 8.0, 14.0):
            net = pos.EstablishNetwork()
            for c in cons:
                net.AddConstraint(c)
            net.AddMovableObject(grip)
            net.BeginDrag()
            try:
                for i in range(1, 11):
                    net.DragByTransform(NXOpen.Vector3d(0.0, 0.0, 0.0), mtx(turn(axis, math.radians(step * i / 10.0))))
                net.EndDrag()
            finally:
                net.ApplyToModel()
                pos.ClearNetwork()
            solve()                      # доводка: решатель фиксирует записанные в выражения углы
            row.append(vals()[axis])
        log("  рукоятка %s: после шагов 8°, 8°, 14° — угол в выражении %s, предел %g°%s" % (
            nm, ["%+.2f" % v for v in row], lim,
            "" if free else " (рыскание удерживается выражением — перетаскивание не меняет угол)"))
        want = sgn[axis] * lim if free else 0.0
        if abs(row[-1] - want) > 0.02:
            fail("перетаскивание %s: ожидалось %+.2f, получено %+.2f" % (nm, want, row[-1]))
        if max(abs(v) for i, v in enumerate(vals()) if i != axis) > 0.02:
            fail("перетаскивание %s: изменился другой угол %s" % (nm, vals()))
        sag, kp = ex("osadka_plunzhera"), ex("khod_pina")
        dpl = -v_sub(tf(plunger)[0], T0[plunger][0])[2]
        if abs(dpl - sag) > 1e-3:
            fail("перетаскивание %s: плунжер %.3f, осадка %.3f" % (nm, dpl, sag))
        if axis == 2 and free:
            dys = [v_sub(tf(pin[sg])[0], T0[pin[sg]][0])[1] for sg in ("+", "-")]
            if abs(max(dys) - kp) > 1e-3 or abs(min(dys)) > 1e-4:
                fail("перетаскивание %s: ход пинов %.3f/%.3f, по выражению %.3f" % (nm, dys[0], dys[1], kp))
        if axis != 2 and abs(dpl) < 1e-6:
            fail("перетаскивание %s: плунжер не пошёл" % nm)
        log("    после перетаскивания: осадка %.3f, ход пина %.3f, пружина пакета %.2f, пружины рыскания %.2f/%.2f" % (
            sag, kp, bbox_len(one("10"), 2), bbox_len(comps["18a"][0], 1), bbox_len(comps["18b"][0], 1)))
    set_angles(0.0, 0.0, 0.0)
    drag_mode()

    log("")
    log("ИТОГ: %s" % ("OK — кинематика сходится (%d замечаний)" % len(FAILS) if not FAILS
                      else "ЕСТЬ ЗАМЕЧАНИЯ (%d)" % len(FAILS)))
    s.Parts.CloseAll(NXOpen.BasePart.CloseModified.CloseModified, None)


def mtx(A):
    m = NXOpen.Matrix3x3()
    m.Xx, m.Xy, m.Xz = A[0]
    m.Yx, m.Yy, m.Yz = A[1]
    m.Zx, m.Zy, m.Zz = A[2]
    return m


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log("ERROR")
        log(traceback.format_exc())
        FAILS.append("ошибка выполнения журнала")
    finally:
        if FAILS:
            log("")
            log("ЗАМЕЧАНИЯ:")
            for f in FAILS:
                log("  - " + f)
        with open(LOGF, "w", encoding="utf-8") as f:
            f.write("\n".join(LOG) + "\n")
