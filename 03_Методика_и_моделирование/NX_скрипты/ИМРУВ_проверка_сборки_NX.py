# -*- coding: utf-8 -*-
"""
ИМРУВ — проверка деталировки: сборка против сводной модели.
Siemens NX 2412, NX Open, Python-журнал.

Запуск:
  "C:\\Program Files\\Siemens\\NX2412\\NXBIN\\run_journal.exe" IMRUV_verify_assy_nx.py
  (при заданной переменной окружения IMRUV_STL=1 дополнительно выгружается STL сборки)

Что проверяется:
  1. сборка открывается, все компоненты загружаются; для каждого компонента — имя, файл
     детали, положение, ориентация, габариты и объём каждого тела;
  2. габариты и объёмы всех вхождений сборки сравниваются с телами сводной модели
     IMRUV_node_NX.prt (v7). Ожидается точное совпадение, кроме тел, которые в деталировке
     объединены в одну деталь: площадки 1200 -> плунжер, стойки и планки упоров тангажа ->
     рама 610 (их габариты объединяются, объёмы складываются);
  3. атрибуты деталей (обозначение, наименование, материал) и плотность тел.
Результат — IMRUV_verify_assy.log рядом со сборкой.
"""

import os
import traceback

import NXOpen
import NXOpen.UF

HERE = os.path.dirname(os.path.abspath(__file__))
# папка деталей и сборки (как в скрипте деталировки)
# найти папку методики (03_*): скрипт лежит в ней или в её подпапке (NX_скрипты)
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
REF = None      # сводная модель v7 — эталон
for _n in ("IMRUV_node_NX.prt", "IMRUV_node.prt"):
    _p = os.path.normpath(os.path.join(OUT_DIR, "..", _n))
    if os.path.exists(_p):
        REF = _p
        break
LOGF = os.path.join(OUT_DIR, "IMRUV_verify_assy.log")
BBOX_TOL = 0.02          # мм
VOL_TOL = 2.0e-3         # относительная разность объёмов
MERGED = ("1200_", "12_stoyka_upora", "12_planka")   # тела сводной модели, вошедшие в другие детали
MERGED_INTO = {"7_Plunzher_562": ("1200_",), "12_Rama_610": ("12_stoyka_upora", "12_planka")}
LOG = []


def log(m=""):
    LOG.append(str(m))


def units_of(p):
    return [p.UnitCollection.FindObject(n) for n in
            ("SquareMilliMeter", "CubicMilliMeter", "Gram", "MilliMeter", "Newton")]


def volume_of(p, units, body):
    try:
        return p.MeasureManager.NewMassProperties(units, 0.9999, [body]).Volume
    except Exception:
        return None


def bbox_of(uf, body):
    b = uf.ModlGeneral.AskBoundingBox(body.Tag)
    return (b[0], b[1], b[2], b[3], b[4], b[5])


def owner_of(part, body):
    """Имя первого признака, которому принадлежит тело (тела безымянные)."""
    for f in part.Features:
        try:
            if body in f.GetBodies():
                return f.Name
        except Exception:
            continue
    return "?"


def attr(part, title):
    try:
        return part.GetStringUserAttribute(title, -1)
    except Exception:
        return None


def bb_str(b):
    return "x[%.2f..%.2f] y[%.2f..%.2f] z[%.2f..%.2f]" % (b[0], b[3], b[1], b[4], b[2], b[5])


def main():
    s = NXOpen.Session.GetSession()
    uf = NXOpen.UF.UFSession.GetUFSession()
    s.Parts.CloseAll(NXOpen.BasePart.CloseModified.CloseModified, None)

    # ---------------------------------------------------------------- сборка
    asm, st = s.Parts.OpenBaseDisplay(ASSY)
    units = units_of(asm)
    comps = list(asm.ComponentAssembly.RootComponent.GetChildren())
    log("СБОРКА %s: компонентов %d, атрибуты: обозначение=%r, наименование=%r" % (
        os.path.basename(ASSY), len(comps), attr(asm, "DB_PART_NO"), attr(asm, "DB_PART_NAME")))
    occ_items = []          # (comp name, proto name, bbox, volume)
    gmin = [1e9, 1e9, 1e9]
    gmax = [-1e9, -1e9, -1e9]
    seen = {}
    log("")
    log("КОМПОНЕНТЫ (имя | деталь | положение | ось X | ось Y | тела: габарит в координатах сборки, объём)")
    for c in comps:
        o, m = c.GetPosition()
        proto = c.Prototype
        if not proto.IsFullyLoaded:
            try:
                proto.LoadFully()
            except Exception:
                pass
        bodies = list(proto.Bodies)
        vols = []
        log("- %s | %s | (%.1f; %.1f; %.1f) | X=(%.0f; %.0f; %.0f) Y=(%.0f; %.0f; %.0f) | тел %d" % (
            c.Name, proto.Name, o.X, o.Y, o.Z, m.Xx, m.Xy, m.Xz, m.Yx, m.Yy, m.Yz, len(bodies)))
        for b in bodies:
            occ = c.FindOccurrence(b)
            bb = bbox_of(uf, occ)
            v = volume_of(asm, units, occ)
            occ_items.append((c.Name, proto.Name, bb, v))
            vols.append(v)
            log("    %s  V=%.1f мм3" % (bb_str(bb), v if v is not None else -1.0))
            for k in range(3):
                gmin[k] = min(gmin[k], bb[k])
                gmax[k] = max(gmax[k], bb[k + 3])
        if proto.Name not in seen:
            rho = None
            try:
                rho = bodies[0].Density
            except Exception:
                pass
            seen[proto.Name] = (c.Name, bodies, vols, rho)
    log("")
    log("Общий габарит сборки: x[%.2f..%.2f] y[%.2f..%.2f] z[%.2f..%.2f]" % (
        gmin[0], gmax[0], gmin[1], gmax[1], gmin[2], gmax[2]))
    log("Компонентов %d, тел в сборке %d, уникальных деталей %d" % (
        len(comps), len(occ_items), len(seen)))

    log("")
    log("ДЕТАЛИ (файл | обозначение | наименование | материал | объём, мм3 | плотность, кг/м3 | масса, г)")
    for name in sorted(seen):
        cname, bodies, vols, rho = seen[name]
        proto = None
        for c in comps:
            if c.Prototype.Name == name:
                proto = c.Prototype
                break
        vt = sum(v for v in vols if v is not None)
        mass = vt * rho * 1.0e-6 if rho else None
        log("- %s.prt | %s | %s | %s | %.1f | %s | %s" % (
            name, attr(proto, "DB_PART_NO") or "—", attr(proto, "DB_PART_NAME") or "—",
            attr(proto, "МАТЕРИАЛ") or "—", vt, ("%.0f" % rho) if rho else "—",
            ("%.1f" % mass) if mass is not None else "—"))
        log("    признаков в детали: %d; атрибуты: %s" % (
            len(list(proto.Features)), ", ".join(a.Title for a in proto.GetUserAttributes())))

    if os.environ.get("IMRUV_STL"):
        try:
            objs = []
            for c in comps:
                for b in c.Prototype.Bodies:
                    objs.append(c.FindOccurrence(b))
            mi = NXOpen.Matrix3x3()
            mi.Xx, mi.Xy, mi.Xz = 1.0, 0.0, 0.0
            mi.Yx, mi.Yy, mi.Yz = 0.0, 1.0, 0.0
            mi.Zx, mi.Zy, mi.Zz = 0.0, 0.0, 1.0
            asm.WCS.SetOriginAndMatrix(NXOpen.Point3d(0.0, 0.0, 0.0), mi)
            stl = s.DexManager.CreateStlCreator()
            stl.ExportSelectionBlock.SetArray(objs)
            stl.ChordalTol = 0.05
            stl.AngularTol = 5.0
            stl.OutputType = NXOpen.STLCreator.OutputTypeEnum.Binary
            out = os.path.join(OUT_DIR, "IMRUV_uzel_sborka.stl")
            if os.path.exists(out):
                os.remove(out)
            stl.OutputFile = out
            stl.Commit()
            stl.Destroy()
            log("")
            log("STL сборки: %s (%d байт)" % (out, os.path.getsize(out)))
        except Exception:
            log("STL не выгружен: %s" % traceback.format_exc()[-300:])
    s.Parts.CloseAll(NXOpen.BasePart.CloseModified.CloseModified, None)

    # ---------------------------------------------------------------- сводная модель (эталон)
    if not os.path.exists(REF):
        log("")
        log("Сводная модель не найдена (%s) — сравнение пропущено" % REF)
        return
    ref, st = s.Parts.OpenBaseDisplay(REF)
    runits = units_of(ref)
    exp = []                # [name, bbox, volume] ожидаемые тела
    merged = {}
    for b in ref.Bodies:
        nm = owner_of(ref, b)
        bb = bbox_of(uf, b)
        v = volume_of(ref, runits, b)
        tgt = None
        for host, prefixes in MERGED_INTO.items():
            if nm.startswith(prefixes):
                tgt = host
        if tgt:
            e = merged.setdefault(tgt, [tgt, list(bb), 0.0])
            for k in range(3):
                e[1][k] = min(e[1][k], bb[k])
                e[1][k + 3] = max(e[1][k + 3], bb[k + 3])
            e[2] += v or 0.0
        else:
            exp.append([nm, list(bb), v])
    for e in merged.values():
        for x in exp:
            if x[0] == e[0]:
                for k in range(3):               # габарит объединённой детали — объединение габаритов
                    x[1][k] = min(x[1][k], e[1][k])
                    x[1][k + 3] = max(x[1][k + 3], e[1][k + 3])
                x[2] = (x[2] or 0.0) + e[2]
    log("")
    log("СРАВНЕНИЕ СО СВОДНОЙ МОДЕЛЬЮ %s" % os.path.basename(REF))
    log("тел в сводной модели: %d; ожидаемых тел в сборке: %d (объединены: %s)" % (
        len(list(ref.Bodies)), len(exp), ", ".join("%s +%d" % (k, sum(1 for b in ref.Bodies
                                                                        if owner_of(ref, b).startswith(MERGED_INTO[k])))
                                                  for k in merged) or "нет"))
    used = [False] * len(exp)
    n_ok = 0
    fails = []
    for (cname, pname, bb, v) in occ_items:
        best = None
        for i, x in enumerate(exp):
            if used[i]:
                continue
            d = max(abs(bb[k] - x[1][k]) for k in range(6))
            if d <= BBOX_TOL:
                dv = abs((v or 0.0) - (x[2] or 0.0)) / max(abs(x[2] or 1.0), 1e-9)
                if dv <= VOL_TOL:
                    best = i
                    break
        if best is not None:
            used[best] = True
            n_ok += 1
        else:
            fails.append((cname, pname, bb, v))
    log("совпали по габариту и объёму: %d из %d" % (n_ok, len(occ_items)))
    for f in fails:
        cname, pname, bb, v = f
        log("  НЕ СОВПАЛО: %s (%s) %s V=%s" % (cname, pname, bb_str(bb), ("%.1f" % v) if v else "?"))
    for i, x in enumerate(exp):
        if not used[i]:
            log("  в сводной модели есть, в сборке не найдено: %s %s V=%s" % (
                x[0], bb_str(x[1]), ("%.1f" % x[2]) if x[2] is not None else "?"))
    vs_a = sum(v for (_, _, _, v) in occ_items if v)
    vs_r = sum(x[2] for x in exp if x[2] is not None)
    log("суммарный объём: сборка %.1f мм3, сводная модель %.1f мм3, разность %.3f%%" % (
        vs_a, vs_r, 100.0 * (vs_a - vs_r) / vs_r))
    log("")
    log("ИТОГ: %s" % ("OK — сборка совпадает со сводной моделью" if not fails and all(used)
                      else "ЕСТЬ РАСХОЖДЕНИЯ"))
    s.Parts.CloseAll(NXOpen.BasePart.CloseModified.CloseModified, None)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log("ERROR")
        log(traceback.format_exc())
    finally:
        with open(LOGF, "w", encoding="utf-8") as f:
            f.write("\n".join(LOG) + "\n")
