# -*- coding: utf-8 -*-
"""Экспорт сборки ИМРУВ (NX) в STEP AP214 — исходные данные для чертежей в КОМПАС-3D.

Создан 16.12.2026. Вход: 04_3D_модели/ИМРУВ_NX_детали_и_сборка/IMRUV_uzel_sborka.prt
(редакция 16.12.2026 — 35 деталей / 86 компонентов). Выход: step/IMRUV_uzel_sborka.stp
рядом со сборкой (путь можно задать переменной окружения IMRUV_STEP_OUT).
Запуск (batch NX 2412):
    "C:\\Program Files\\Siemens\\NX2412\\NXBIN\\run_journal.exe" ИМРУВ_экспорт_STEP_NX.py

Особенности batch-режима (проверено 16.12.2026), без них файл выходит без тел:
  - детали загружаются облегчённо — нужна полная загрузка (LoadFully);
  - вхождения ссылаются на набор «MODEL», которого в деталях нет — заменить на «Entire Part»;
  - типы объектов выгрузки по умолчанию выключены, а селектор объектов у каждого обращения новый —
    ставить Solids/Surfaces/Curves и область EntireAssembly цепочкой на последнем обращении;
  - сборка должна быть отображаемой и рабочей (SetDisplay с двумя ключами)."""
import os

import NXOpen


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.abspath(os.path.join(here, "..", ".."))          # корень репозитория
    src = os.path.join(root, "04_3D_модели", "ИМРУВ_NX_детали_и_сборка", "IMRUV_uzel_sborka.prt")
    dst = os.environ.get("IMRUV_STEP_OUT") or os.path.join(os.path.dirname(src), "step", "IMRUV_uzel_sborka.stp")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    s = NXOpen.Session.GetSession()
    part, _status = s.Parts.OpenBaseDisplay(src)
    s.Parts.SetDisplay(part, False, False)
    s.Parts.SetWork(part)
    comps = []

    def walk(c):
        for ch in c.GetChildren():
            comps.append(ch)
            walk(ch)
    walk(part.ComponentAssembly.RootComponent)
    for c in comps:                                  # только в сеансе, сборка не сохраняется
        part.ComponentAssembly.ReplaceReferenceSet(c, "Entire Part")
    for prt in s.Parts:
        if prt is not part and not prt.IsFullyLoaded:
            prt.LoadFully()
    sc = s.DexManager.CreateStepCreator()
    sc.InputFile = src
    sc.OutputFile = dst
    sc.ExportAs = NXOpen.StepCreator.ExportAsOption.Ap214
    sc.ObjectTypes.Solids = True
    sc.ObjectTypes.Surfaces = True
    sc.ObjectTypes.Curves = True
    sc.ExportSelectionBlock.SelectionScope = NXOpen.ObjectSelector.Scope.EntireAssembly
    sc.Commit()
    sc.Destroy()
    print("STEP_OK components=%d -> %s" % (len(comps), dst))


if __name__ == "__main__":
    main()
