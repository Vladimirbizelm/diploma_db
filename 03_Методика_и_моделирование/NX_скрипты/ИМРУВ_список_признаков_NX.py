# -*- coding: utf-8 -*-
"""Список признаков модели с номерами, которые показывает навигатор автора.

Правило нумерации (проверено по 12 ссылкам автора на моделях v2…v6): строка эскиза
и строка признака считаются отдельно, системы координат (DatumCsys) не показываются;
Tube (пружины) и Boolean занимают одну строку. Номер автора N = (число строк без
систем координат) − 1: у первого признака (фланец) N = 1. Примеры v6: 71 — плита 540,
79 — рама 610, 97 — вал 320, 99/111 — наружные кольца подшипников 608.

Запуск: run_journal.exe IMRUV_featlist_nx.py  -> featlist.log
"""
import os
import traceback

import NXOpen

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "featlist.log")


def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(str(msg) + "\n")


def user_number(feat_type):
    """2 — признак с эскизом (2 строки), 1 — Tube/Boolean (1 строка), 0 — не показывается."""
    if feat_type in ("DatumCsys", "DatumAxis", "DatumPlane"):
        return 0
    if feat_type in ("SketchFeature",):
        return 2          # строка эскиза + строка его признака
    if feat_type in ("Tube", "BooleanFeature"):
        return 1
    return 2


def main():
    try:
        s = NXOpen.Session.GetSession()
        wp, _ = s.Parts.OpenBaseDisplay(os.path.join(HERE, "IMRUV_node.prt"))
        feats = list(wp.Features)
        log("total=%d" % len(feats))
        rows = 0
        for i, f in enumerate(feats, 1):
            try:
                nm = f.Name or "(без имени)"
            except Exception:
                nm = "?"
            t = type(f).__name__
            k = user_number(t)
            if k == 2 and t == "SketchFeature":
                rows += 1                      # строка эскиза (перед своим признаком)
                continue
            if k == 0:
                continue
            rows += 1
            log("%4d  N=%-4d %-14s %s" % (i, rows - 1, t, nm))
        log("done")
        wp.Close(NXOpen.BasePart.CloseWholeTree.TrueValue,
                 NXOpen.BasePart.CloseModified.CloseModified, None)
        log("OK")
    except Exception:
        log("ERROR")
        log(traceback.format_exc())


if __name__ == "__main__":
    main()
