# -*- coding: utf-8 -*-
"""Проверка построенной модели IMRUV_node.prt: тела с именами деталей и габаритами,
пересечения тел (булево пересечение каждой пары с перекрывающимися габаритами,
с откатом по undo-mark), масса. Модель не сохраняется.

Запуск: "C:\\Program Files\\Siemens\\NX2412\\NXBIN\\run_journal.exe" IMRUV_verify_nx.py
Результат — verify.log рядом со скриптом (кириллица в stdout консоли портится).
"""
import os
import traceback

import NXOpen
import NXOpen.Features
import NXOpen.UF

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "verify.log")
# крепёж: отверстия под него в деталях не моделируются, пересечения ожидаемы
FASTENERS = ("36_", "41_", "33_", "38_", "37_", "45_", "43_", "44_", "32_")


def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(str(msg) + "\n")


def bbox_of(uf, b):
    r = uf.ModlGeneral.AskBoundingBox(b.Tag)
    return [float(v) for v in r]


def overlaps(a, b, eps=1e-6):
    return (a[0] < b[3] - eps and b[0] < a[3] - eps and
            a[1] < b[4] - eps and b[1] < a[4] - eps and
            a[2] < b[5] - eps and b[2] < a[5] - eps)


def intersect(wp, a, b):
    bb = wp.Features.CreateBooleanBuilderUsingCollector(NXOpen.Features.BooleanFeature.Null)
    try:
        bb.Operation = NXOpen.Features.Feature.BooleanType.Intersect
        ct = wp.ScCollectors.CreateCollector()
        ct.AddRules([wp.ScRuleFactory.CreateRuleBodyDumb([a], False)])
        bb.TargetBodyCollector = ct
        cl = wp.ScCollectors.CreateCollector()
        cl.AddRules([wp.ScRuleFactory.CreateRuleBodyDumb([b], False)])
        bb.ToolBodyCollector = cl
        feat = bb.CommitFeature()
        bb.Destroy()
        return feat
    except Exception:
        try:
            bb.Destroy()
        except Exception:
            pass
        raise


def main():
    s = NXOpen.Session.GetSession()
    uf = NXOpen.UF.UFSession.GetUFSession()
    wp, status = s.Parts.OpenBaseDisplay(os.path.join(HERE, "IMRUV_node.prt"))
    log("open ok: %s" % wp.Name)
    feats = list(wp.Features)
    # тело -> первый (создающий) признак: по нему тело получает имя детали
    owner = {}
    for f in feats:
        try:
            bl = f.GetBodies()
        except Exception:
            bl = []
        for b in bl:
            owner.setdefault(b.Tag, f.Name or "?")
    bodies = list(wp.Bodies)
    items = []
    for b in bodies:
        items.append([b, owner.get(b.Tag, "?"), bbox_of(uf, b)])
    items.sort(key=lambda t: (t[2][2], t[2][5], t[1]))
    log("features total=%d, unique bodies=%d" % (len(feats), len(items)))
    x0 = y0 = z0 = 1e9
    x1 = y1 = z1 = -1e9
    for b, nm, bx in items:
        log("  %-44s x[%7.2f..%7.2f] y[%7.2f..%7.2f] z[%7.2f..%7.2f]" %
            (nm, bx[0], bx[3], bx[1], bx[4], bx[2], bx[5]))
        x0, y0, z0 = min(x0, bx[0]), min(y0, bx[1]), min(z0, bx[2])
        x1, y1, z1 = max(x1, bx[3]), max(y1, bx[4]), max(z1, bx[5])
    log("overall bbox x[%.1f..%.1f] y[%.1f..%.1f] z[%.1f..%.1f]" % (x0, x1, y0, y1, z0, z1))
    try:
        meas = wp.MeasureManager.NewMassProperties([wp.UnitCollection.GetBase("kg"),
                                                    wp.UnitCollection.GetBase("mm")],
                                                   0.99, list(bodies))
        log("mass=%g kg, volume=%g mm^3" % (meas.Mass, meas.Volume))
    except Exception as e:
        log("mass props: %s" % str(e)[:120])

    # ---- пересечения тел
    n = len(items)
    tested = 0
    hits = []
    for i in range(n):
        a = items[i]
        for j in range(i + 1, n):
            c = items[j]
            if c[2][2] > a[2][5] + 1e-6:
                break                      # отсортировано по z_min
            if not overlaps(a[2], c[2]):
                continue
            tested += 1
            mark = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "chk")
            try:
                f = intersect(wp, a[0], c[0])
                r = f.GetBodies()
                bx = bbox_of(uf, r[0]) if len(r) else None
                if bx is not None:
                    dims = (bx[3] - bx[0], bx[4] - bx[1], bx[5] - bx[2])
                    if min(dims) > 0.05:       # все габариты > допуска, иначе — касание/допуск сплайна
                        hits.append((a[1], c[1], dims))
            except Exception:
                pass                       # пустое пересечение — тела не мешают друг другу
            s.UndoToMark(mark, None)
            s.DeleteUndoMark(mark, None)
    log("interference: tested %d pairs with overlapping bboxes" % tested)
    real = [h for h in hits if not (h[0].startswith(FASTENERS) or h[1].startswith(FASTENERS))]
    fast = [h for h in hits if h not in real]
    log("INTERFERENCES (non-fastener) = %d" % len(real))
    for h in real:
        log("  ! %-38s x %-38s  %.2f x %.2f x %.2f mm" % (h[0], h[1], h[2][0], h[2][1], h[2][2]))
    log("fastener-in-body overlaps (expected, holes not modelled) = %d" % len(fast))
    for h in fast:
        log("  = %-38s x %-38s  %.2f x %.2f x %.2f mm" % (h[0], h[1], h[2][0], h[2][1], h[2][2]))

    wp.Close(NXOpen.BasePart.CloseWholeTree.TrueValue,
             NXOpen.BasePart.CloseModified.CloseModified, None)
    log("done")


if __name__ == "__main__":
    try:
        main()
        log("OK")
    except Exception:
        log("ERROR")
        log(traceback.format_exc())
