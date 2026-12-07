# -*- coding: utf-8 -*-
"""Проверка построенной модели IMRUV_node.prt: тела, габариты, признаки, масса."""
import math
import os

import NXOpen
import NXOpen.UF

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "verify.log")


def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(str(msg) + "\n")


def main():
    s = NXOpen.Session.GetSession()
    ppath = os.path.join(HERE, "IMRUV_node.prt")
    wp, status = s.Parts.OpenBaseDisplay(ppath)
    # Python-обёртка возвращает (часть, PartLoadStatus)
    log("open ok: %s" % wp.Name)
    feats = list(wp.Features.GetFeatures() if hasattr(wp.Features, "GetFeatures") else [])
    try:
        feats = list(wp.Features)
    except Exception:
        pass
    named = [f for f in feats if f.Name and not f.Name.startswith(("EXTRUDE", "REVOLVE", "UNITE", "SUBTRACT", "SEW", "INTERSECT"))]
    log("features total=%d named=%d" % (len(feats), len(named)))
    for f in feats:
        log("  feat %s (%s)" % (f.Name, type(f).__name__))

    seen = {}
    for f in feats:
        try:
            for b in f.GetBodies():
                seen[b.Tag] = b
        except Exception:
            pass
    bodies = list(seen.values())
    log("unique bodies=%d (entries=%d)" % (len(bodies), len(seen)))

    # габарит по всем телам
    x0 = y0 = z0 = 1e9
    x1 = y1 = z1 = -1e9
    vol = 0.0
    try:
        meas = wp.MeasureManager.NewMassProperties([wp.UnitCollection.GetBase("kg"),
                                                    wp.UnitCollection.GetBase("mm")],
                                                   0.99, list(bodies))
        log("mass=%g kg" % meas.Mass)
        log("volume=%g mm^3" % meas.Volume)
        c = meas.Centroid
        log("centroid=(%.1f, %.1f, %.1f)" % (c.X, c.Y, c.Z))
    except Exception as e:
        log("mass props: %s" % str(e)[:120])

    # bbox каждого тела через UF
    uf = NXOpen.UF.UFSession.GetUFSession()
    for i, b in enumerate(bodies):
        try:
            tag = b.Tag
            box = [0.0] * 6
            try:
                res = uf.ModlGeneral.AskBoundingBox(tag)
                box = res if isinstance(res, (list, tuple)) else box
            except Exception as e2:
                log("  body %d bbox err %s" % (i, str(e2)[:80]))
                continue
            log("  body %d bbox x[%.1f..%.1f] y[%.1f..%.1f] z[%.1f..%.1f]" %
                (i, box[0], box[3], box[1], box[4], box[2], box[5]))
            x0 = min(x0, box[0])
            y0 = min(y0, box[1])
            z0 = min(z0, box[2])
            x1 = max(x1, box[3])
            y1 = max(y1, box[4])
            z1 = max(z1, box[5])
        except Exception as e:
            log("  body %d bbox err %s" % (i, str(e)[:60]))
    log("overall bbox x[%.1f..%.1f] y[%.1f..%.1f] z[%.1f..%.1f]" % (x0, x1, y0, y1, z0, z1))

    wp.Close(NXOpen.BasePart.CloseWholeTree.TrueValue,
             NXOpen.BasePart.CloseModified.CloseModified, None)
    log("done")


if __name__ == "__main__":
    try:
        main()
        log("OK")
    except Exception:
        import traceback
        log("ERROR")
        log(traceback.format_exc())
