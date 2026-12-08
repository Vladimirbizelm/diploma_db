# -*- coding: utf-8 -*-
"""
ИМРУВ — деревья признаков деталей: что видно в навигаторе каждого файла.
Siemens NX 2412, NX Open, Python-журнал.

Запуск:
  "C:\\Program Files\\Siemens\\NX2412\\NXBIN\\run_journal.exe" IMRUV_featlist_parts_nx.py

Для каждого файла IMRUV_pNN_*.prt из папки деталей и сборки выводятся признаки в порядке
навигатора (эскизы и операции; системы координат не показываются) с габаритом детали
в её собственной системе координат. Результат — IMRUV_derevya_priznakov.txt.
"""

import glob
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
OUT = os.path.join(OUT_DIR, "IMRUV_derevya_priznakov.txt")
SKIP = ("DATUM_CSYS", "DATUM_PLANE", "DATUM_AXIS")
L = []


def w(m=""):
    L.append(str(m))


def feat_kind(f):
    """(название типа по-русски, имя)."""
    t = str(f.FeatureType).upper()
    if isinstance(f, NXOpen.Features.SketchFeature):
        return "эскиз", f.Sketch.Name
    if isinstance(f, NXOpen.Features.Tube):
        return "трубка", f.Name
    if isinstance(f, NXOpen.Features.BooleanFeature) and "EXTRUDE" not in t and "SWP" not in t:
        return {"UNITE": "объединение", "SUBTRACT": "вычитание",
                "INTERSECT": "пересечение"}.get(t, t.lower()), f.Name
    if "EXTRUDE" in t:
        return "вытягивание", f.Name
    if "REVOLVED" in t or "SWP" in t:
        return "вращение", f.Name
    return t.lower(), f.Name


def main():
    s = NXOpen.Session.GetSession()
    uf = NXOpen.UF.UFSession.GetUFSession()
    files = sorted(glob.glob(os.path.join(OUT_DIR, "IMRUV_p*.prt")))
    w("ДЕРЕВЬЯ ПРИЗНАКОВ ДЕТАЛЕЙ ИМРУВ (%d файлов)" % len(files))
    w("Нумерация строк — как в навигаторе: эскиз и операция считаются отдельными строками,")
    w("система координат не показывается. Габариты — в системе координат детали.")
    for path in files:
        s.Parts.CloseAll(NXOpen.BasePart.CloseModified.CloseModified, None)
        p, st = s.Parts.OpenBaseDisplay(path)
        if not p.IsFullyLoaded:
            p.LoadFully()
        w("")
        w("=" * 78)
        try:
            no = p.GetStringUserAttribute("DB_PART_NO", -1)
        except Exception:
            no = "—"
        try:
            nm = p.GetStringUserAttribute("DB_PART_NAME", -1)
        except Exception:
            nm = "—"
        try:
            mt = p.GetStringUserAttribute("МАТЕРИАЛ", -1)
        except Exception:
            mt = "—"
        bodies = list(p.Bodies)
        if bodies:
            g = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]
            for b in bodies:
                bb = uf.ModlGeneral.AskBoundingBox(b.Tag)
                for k in range(3):
                    g[k] = min(g[k], bb[k])
                    g[k + 3] = max(g[k + 3], bb[k + 3])
            gs = "x[%.1f..%.1f] y[%.1f..%.1f] z[%.1f..%.1f]" % (g[0], g[3], g[1], g[4], g[2], g[5])
        else:
            gs = "нет тел"
        w("%s  —  %s  %s" % (os.path.basename(path), no, nm))
        w("материал: %s; тел: %d; габарит детали: %s" % (mt, len(bodies), gs))
        row = 0
        for f in p.Features:
            t = str(f.FeatureType).upper()
            if any(t.startswith(k) for k in SKIP):
                continue
            row += 1
            try:
                kind, fn = feat_kind(f)
            except Exception:
                kind, fn = "?", "?"
            try:
                nb = len(f.GetBodies())
            except Exception:
                nb = 0
            w("  %2d  %-12s %s%s" % (row, kind, fn, ("  (тел: %d)" % nb) if nb else ""))
    s.Parts.CloseAll(NXOpen.BasePart.CloseModified.CloseModified, None)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        w("ERROR")
        w(traceback.format_exc())
    finally:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write("\n".join(L) + "\n")
