# -*- coding: utf-8 -*-
"""ИМРУВ — датчики и платы в сборке (NX Open, пакетный запуск run_journal.exe). АКТУАЛЬНЫЙ.

Создан: 12.12.2026. Изменён: 16.12.2026 — только документация (без правок геометрии).
Требует предварительной пересборки базовой сборки ИМРУВ_скрипт_деталировки_NX_кандидат.py.

Копирует утверждённую сборку (04_3D_модели/ИМРУВ_NX_детали_и_сборка)
в 04_3D_модели/ИМРУВ_NX_датчики_и_платы и дополняет её узлами датчиков угла и
платой электронного блока. Исходная (утверждённая) папка не изменяется.

Размещение (система координат сборки: Z вверх, ноль — низ фланца, O кардана z = 95):
  тангаж  A1335   — магнит в торце цапфы рамы (+Y), плата снаружи стенки корпуса;
                     в стенке корпуса — отверстие Ø10;
  крен    A1335   — магнит на держателе в торце цапфы плиты (+X), плата на наружной
                     стенке рамы; в стенке рамы — отверстие Ø10, в цапфе — гнездо Ø6×1,5;
  рыскание AS5048A — магнит в осевом канале вала (верх), плата в полости рукоятки;
                     в рукоятке — полость Ø26×16;
  плата электронного блока 110×9×1,6 — в корпусе над беговым кольцом.
Зазор магнит — плата 1,5…1,8 мм (норма 1,5…2,0 мм).
"""

import math
import os
import shutil
import sys

import NXOpen
import NXOpen.UF

HERE = os.path.dirname(os.path.abspath(__file__))


def _repo_root():
    root = HERE
    while root and not os.path.basename(root).startswith("03_"):
        root = os.path.dirname(root)
    if not root:
        raise RuntimeError("скрипт должен лежать внутри папки 03_Методика_и_моделирование")
    return os.path.dirname(root)


ROOT = _repo_root()
SRC_DIR = os.path.join(ROOT, "04_3D_модели", "ИМРУВ_NX_детали_и_сборка")
OUT_DIR = os.path.join(ROOT, "04_3D_модели", "ИМРУВ_NX_датчики_и_платы")
ASSY = "IMRUV_uzel_sborka.prt"
CAND = os.path.join(ROOT, "03_Методика_и_моделирование", "NX_скрипты",
                    "ИМРУВ_скрипт_деталировки_NX_кандидат.py")


def _load_helpers():
    import importlib.util
    spec = importlib.util.spec_from_file_location("imruv_cand", CAND)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    if os.path.abspath(SRC_DIR) == os.path.abspath(OUT_DIR):
        raise RuntimeError("исходная и выходная папки совпадают")
    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)
    for fn in os.listdir(SRC_DIR):
        if fn.lower().endswith(".prt"):
            shutil.copy2(os.path.join(SRC_DIR, fn), os.path.join(OUT_DIR, fn))

    h = _load_helpers()
    B_CR, B_SUB = h.B_CREATE, h.B_SUBTRACT
    s = NXOpen.Session.GetSession()
    uf = NXOpen.UF.UFSession.GetUFSession()
    lw = s.ListingWindow
    lw.Open()

    # --- правки утверждённых деталей (только в копии, каждая деталь открывается отдельно).
    # Координаты в файлах деталей ЛОКАЛЬНЫЕ (начало — исходная точка детали):
    # корпус z−10, рама z−81, плита z−80, рукоятка z−149 относительно сборки.
    # в сборке открыт лист чертежа, и менять детали через сборку NX не даёт -------------
    def edit(fname, fn):
        res = s.Parts.OpenBaseDisplay(os.path.join(OUT_DIR, fname))
        wp = res[0] if isinstance(res[0], NXOpen.BasePart) else res[1]
        s.Parts.SetWork(wp)
        fn(wp)
        wp.Save(NXOpen.BasePart.SaveComponents.TrueValue,
                NXOpen.BasePart.CloseAfterSave.FalseValue)
        wp.Close(NXOpen.BasePart.CloseWholeTree.FalseValue,
                 NXOpen.BasePart.CloseModified.CloseModified, None)

    def holes_housing(wp):
        # тангаж: отверстие Ø10 в стенке корпуса (внутренняя стенка y = 63, наружная y = 65)
        h.circle_extrude(wp, (0.0, 60.0, 85.0), 5.0, (0.0, 1.0, 0.0), 10.0, B_SUB, list(wp.Bodies))
        h.reset_wcs(wp)

    def holes_frame(wp):
        # крен: отверстие Ø10 в наружной стенке рамы (x = 47…55)
        h.circle_extrude(wp, (60.0, 0.0, 14.0), 5.0, (-1.0, 0.0, 0.0), 14.0, B_SUB, list(wp.Bodies))
        # гнездо Ø6×1,5 под магнит в торце цапфы тангажа (+Y)
        h.circle_extrude(wp, (0.0, 63.0, 14.0), 3.1, (0.0, -1.0, 0.0), 2.0, B_SUB, list(wp.Bodies))
        h.reset_wcs(wp)

    def pocket_plate(wp):
        # цапфы крена выполнены заодно с плитой 540 (начало координат детали z = 80)
        h.circle_extrude(wp, (47.5, 0.0, 15.0), 3.1, (-1.0, 0.0, 0.0), 2.0, B_SUB, list(wp.Bodies))
        h.reset_wcs(wp)

    def cavity_grip(wp):
        # рыскание: полость Ø26×16 под плату датчика в рукоятке над торцом вала (z = 175)
        h.circle_extrude(wp, (0.0, 0.0, 25.5), 13.0, (0.0, 0.0, 1.0), 16.5, B_SUB, list(wp.Bodies))
        h.reset_wcs(wp)

    edit("IMRUV_p01_Korpus.prt", holes_housing)
    edit("IMRUV_p12_Rama_kardana.prt", holes_frame)
    edit("IMRUV_p08_Plita_540.prt", pocket_plate)
    edit("IMRUV_p24_Rukoyatka.prt", cavity_grip)

    # --- новые детали (строятся до открытия сборки и остаются открытыми) -------------
    def new_part(fname, desig, name, material, rho, builder):
        path = os.path.join(OUT_DIR, fname)
        if os.path.exists(path):
            os.remove(path)
        wp = s.Parts.NewDisplay(path, NXOpen.Part.Units.Millimeters)
        h.ensure_base(wp)
        builder(wp)
        h.purge_expressions(wp)
        h.reset_wcs(wp)
        h.set_density(wp, rho)
        h.set_part_attrs(wp, desig, name, material)
        wp.Save(NXOpen.BasePart.SaveComponents.TrueValue,
                NXOpen.BasePart.CloseAfterSave.FalseValue)
        return wp

    D = "ИМРУВ.463131.001"
    FR4 = "FR-4 ГОСТ 10316-78"
    p_magnet = new_part("IMRUV_p19_Magnit.prt", D + ".019", "Магнит Ø6×2,5", "NdFeB N42", 7500.0,
                        lambda wp: h.circle_extrude(wp, (0.0, 0.0, 0.0), 3.0, (0.0, 0.0, 1.0), 2.5, B_CR))
    p_board = new_part("IMRUV_p20_Plata_datchika.prt", D + ".020", "Плата датчика угла 10×10",
                       FR4, 1850.0,
                       lambda wp: h.poly_extrude(wp, [(-5.0, -5.0, 0.0), (5.0, -5.0, 0.0),
                                                      (5.0, 5.0, 0.0), (-5.0, 5.0, 0.0)],
                                                 (0.0, 0.0, 1.0), 1.6, B_CR))
    p_holder = new_part("IMRUV_p55_Derzhatel_magnita.prt", "", "Держатель магнита",
                        "30ХГСА ГОСТ 4543-71", 7800.0,
                        lambda wp: h.circle_extrude(wp, (0.0, 0.0, 0.0), 2.9, (0.0, 0.0, 1.0), 4.7, B_CR))
    p_cap = new_part("IMRUV_p56_Kolpachok.prt", D + ".056", "Колпачок датчика", "АК6 Т1 ГОСТ 4784-97",
                     2750.0,
                     lambda wp: h.circle_extrude(wp, (0.0, 0.0, 0.0), 11.0, (0.0, 0.0, 1.0), 3.5, B_CR))
    p_main = new_part("IMRUV_p23_Plata_bloka.prt", D + ".023", "Плата электронного блока 110×9",
                      FR4, 1850.0,
                      lambda wp: h.poly_extrude(wp, [(-55.0, -4.5, 0.0), (55.0, -4.5, 0.0),
                                                     (55.0, 4.5, 0.0), (-55.0, 4.5, 0.0)],
                                                (0.0, 0.0, 1.0), 1.6, B_CR))
    new_parts = [p_magnet, p_board, p_holder, p_cap, p_main]

    # --- сборка (в ней открыт лист чертежа — детали через сборку не правим) -----
    res = s.Parts.OpenBaseDisplay(os.path.join(OUT_DIR, ASSY))
    asm = res[0] if isinstance(res[0], NXOpen.BasePart) else res[1]
    if asm is not s.Parts.Work:
        s.Parts.SetWork(asm)
    asm.LoadFully()
    for part in new_parts:
        part.LoadFully()

    # --- размещение в сборке -------------------------------------------------
    def rot(axis, deg):
        a = math.radians(deg)
        c, q = math.cos(a), math.sin(a)
        if axis == "x":
            return NXOpen.Matrix3x3(1.0, 0.0, 0.0, 0.0, c, -q, 0.0, q, c)
        if axis == "y":
            return NXOpen.Matrix3x3(c, 0.0, q, 0.0, 1.0, 0.0, -q, 0.0, c)
        return NXOpen.Matrix3x3(c, -q, 0.0, q, c, 0.0, 0.0, 0.0, 1.0)

    I3 = NXOpen.Matrix3x3(1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)

    def add(part, origin, matrix, name):
        res = asm.ComponentAssembly.AddComponent(part, "MODEL", name, NXOpen.Point3d(*origin),
                                                 matrix, -1)
        return res[0] if isinstance(res, (tuple, list)) else res
    added = []

    # локальная ось Z деталей — вдоль оси датчика, от магнита к плате
    added.append(add(p_magnet, (0.0, 61.0, 95.0), rot("x", -90.0), "Магнит тангаж").JournalIdentifier)
    added.append(add(p_board, (0.0, 65.0, 95.0), rot("x", -90.0), "Плата A1335 тангаж").JournalIdentifier)
    added.append(add(p_cap, (0.0, 66.6, 95.0), rot("x", -90.0), "Колпачок датчика тангаж").JournalIdentifier)

    added.append(add(p_holder, (46.8, 0.0, 95.0), rot("y", 90.0), "Держатель магнита крен").JournalIdentifier)
    added.append(add(p_magnet, (51.5, 0.0, 95.0), rot("y", 90.0), "Магнит крен").JournalIdentifier)
    added.append(add(p_board, (55.5, 0.0, 95.0), rot("y", 90.0), "Плата A1335 крен").JournalIdentifier)

    added.append(add(p_magnet, (0.0, 0.0, 172.5), I3, "Магнит рыскания").JournalIdentifier)
    added.append(add(p_board, (0.0, 0.0, 176.5), I3, "Плата AS5048A рыскание").JournalIdentifier)

    added.append(add(p_main, (0.0, 48.5, 78.0), I3, "Плата электронного блока").JournalIdentifier)

    h.purge_expressions(asm)
    asm.Save(NXOpen.BasePart.SaveComponents.TrueValue, NXOpen.BasePart.CloseAfterSave.FalseValue)

    # --- проверка пересечений: каждый новый компонент против всех остальных --------------
    comps = list(asm.ComponentAssembly.RootComponent.GetChildren())
    report = ["ИМРУВ — датчики и платы: сборка %s" % os.path.join(OUT_DIR, ASSY),
              "Компонентов в сборке: %d (было 84, добавлено %d)" % (len(comps), len(added)), ""]
    occs = []
    for c in comps:
        for bd in c.Prototype.Bodies:
            occ = c.FindOccurrence(bd)
            if occ is not None:
                occs.append((c.JournalIdentifier, c.DisplayName, occ, uf.ModlGeneral.AskBoundingBox(occ.Tag)))
    new_set = set(added)
    bad = unknown = checked = 0
    for (i1, n1, o1, b1) in occs:
        if i1 not in new_set:
            continue
        for (i2, n2, o2, b2) in occs:
            if i2 == i1:
                continue
            if (b1[0] > b2[3] - 1e-4 or b2[0] > b1[3] - 1e-4 or b1[1] > b2[4] - 1e-4
                    or b2[1] > b1[4] - 1e-4 or b1[2] > b2[5] - 1e-4 or b2[2] > b1[5] - 1e-4):
                continue
            checked += 1
            mark = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "chk")
            try:
                bb = asm.Features.CreateBooleanBuilderUsingCollector(NXOpen.Features.Feature.Null)
                bb.Operation = NXOpen.Features.Feature.BooleanType.Intersect
                t = asm.ScCollectors.CreateCollector()
                t.ReplaceRules([asm.ScRuleFactory.CreateRuleBodyDumb([o1], False)], False)
                bb.Target = t
                tl = asm.ScCollectors.CreateCollector()
                tl.ReplaceRules([asm.ScRuleFactory.CreateRuleBodyDumb([o2], False)], False)
                bb.Tool = tl
                bb.CommitFeature()
                bb.Destroy()
                bad += 1
                report.append("ПЕРЕСЕЧЕНИЕ: %s <-> %s" % (n1, n2))
            except Exception as e:
                msg = str(e)
                if "outside" in msg.lower():
                    report.append("ок: %s | %s" % (n1, n2))
                else:
                    unknown += 1
                    report.append("НЕ ПРОВЕРЕНО (%s): %s <-> %s" % (msg[:80], n1, n2))
            finally:
                s.UndoToMark(mark, None)
                s.DeleteUndoMark(mark, None)
    report += ["", "Проверено пар с перекрытием габаритов: %d; пересечений: %d; не проверено: %d"
               % (checked, bad, unknown), ""]
    report.append("Новые компоненты (габариты в сборке, мм):")
    for (i1, n1, o1, b1) in occs:
        if i1 in new_set:
            report.append("  %-34s x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f"
                          % (n1, b1[0], b1[3], b1[1], b1[4], b1[2], b1[5]))
    with open(os.path.join(OUT_DIR, "IMRUV_датчики_отчёт.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(report))
    for line in report[:3] + report[-12:]:
        lw.WriteLine(line)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import traceback
        NXOpen.Session.GetSession().ListingWindow.WriteLine("ОШИБКА: %s\n%s" % (e, traceback.format_exc()))
