#!/usr/bin/env python3
"""Стенд «фальшивая NX»: прогон собранного скрипта по сценариям отказов.

Для каждого сценария (какие вызовы NX отказывают) скрипт импортируется заново,
каждая деталь строится в том же порядке, что в main(): опорная система координат,
построение, чистка выражений, плотность, атрибуты.  Проверяется:
  * ни одна деталь не упала с исключением;
  * каждый эскиз полностью определён (степеней свободы 0, без конфликтов);
  * тела совпадают с идеальным сценарием (воксельная подпись);
  * в диагностике нет ошибок уровня Python (всё, кроме NXException);
  * способ привязки, авто-размеры и закрепления — на экран.

Использование: python3 dof_harness.py [путь к собранному скрипту] [шаг сетки, мм]
"""
import contextlib
import hashlib
import importlib.util
import io
import os
import re
import sys
import time
import traceback
from collections import Counter

import numpy as np

import fakenx
import fakesk
import fakefeat
from fakefeat import solid_box

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "nxdeliv_test.py")
STEP = 2.0
for _a in sys.argv[1:]:
    if os.path.isfile(_a) and os.path.abspath(_a) != os.path.abspath(__file__):
        BUILD = _a
    else:
        try:
            STEP = float(_a)
        except ValueError:
            pass
OFFSET = 0.5137
ERR_RE = re.compile(r": ((?:[A-Za-z_]+Error)|(?:[A-Za-z_]*Exception)): (.*)")

SCENARIOS = [
    ("идеальная NX", {}),
    ("Builder2 на базовой плоскости отказывает", {"builder2_base_fail": 1}),
    ("привязка к базовой плоскости отказывает", {"base_commit_fail": 1}),
    ("Inferred кладёт эскиз не на ту плоскость", {"inferred_wrong": 1}),
    ("только классическая фабрика эскиза", {"builder2_raises": 1}),
    ("PlaneOrFace недоступно", {"plane_orface_raises": 1}),
    ("PlaneReference недоступно", {"plane_reference_raises": 1}),
    ("PlaneOrFace и PlaneReference недоступны", {"plane_orface_raises": 1, "plane_reference_raises": 1}),
    ("базовая система координат не создаётся", {"csys_fail": 1}),
    ("фиксация базовой системы не проходит", {"csys_commit_fail": 1}),
    ("объекты базовой системы не возвращаются", {"csys_no_objects": 1}),
    ("объекты базовой системы не находятся", {"csys_no_objects": 1, "find_raises": 1}),
    ("размеры по осям не создаются", {"axis_ref_fail": 1}),
    ("размеры по осям и перпендикулярные не создаются", {"axis_ref_fail": 1, "perp_fails": 1}),
    ("размер от свободной точки не создаётся", {"free_point_fail": 1}),
    ("оси, перпендикулярные размеры и свободная точка отказывают", {"axis_ref_fail": 1, "free_point_fail": 1,
                                                                     "perp_fails": 1}),
    ("внешняя точка не добавляется в эскиз", {"ext_point_fail": 1}),
    ("автоматическое нанесение размеров недоступно", {"auto_fail": 1}),
    ("горизонталь/вертикаль не создаются", {"hor_fail": 1, "ver_fail": 1}),
    ("закрепление не создаётся", {"fix_fail": 1}),
    ("число степеней свободы не читается", {"dof_unreadable": 1}),
    ("статус эскиза не читается", {"status_raises": 1}),
    ("размеры создаются справочными", {"dims_reference": 1}),
    ("выражения не создаются", {"expr_fail": 1}),
    ("размер с выражением не создаётся", {"expr_dim_fail": 1}),
    ("совпадения не создаются", {"coin_fail": 1}),
    ("никакой размер не создаётся", {"all_dims_fail": 1}),
    ("пределы выдавки отсчитываются иначе", {"limits_clamped": 1}),
    ("габариты тела не читаются", {"bbox_raises": 1}),
    ("ориентация эскиза не читается", {"orientation_raises": 1}),
    ("начало эскиза не читается", {"origin_raises": 1}),
    ("начало эскиза игнорируется", {"origin_always_zero": 1}),
    ("ось Y эскиза направлена иначе", {"mirror_y": 1}),
    ("тело по траектории не строится", {"sweep_fail": 1}),
    ("тело по траектории и труба не строятся", {"sweep_fail": 1, "tube_fail": 1}),
    ("опорные плоскости деталей не создаются", {"datum_plane_fail": 1}),
    ("комбинация отказов", {"builder2_base_fail": 1, "axis_ref_fail": 1, "auto_fail": 1, "expr_dim_fail": 1,
                            "csys_no_objects": 1, "inferred_wrong": 1}),
]


def load(path):
    spec = importlib.util.spec_from_file_location("nxdeliv_scn", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def signature(body):
    bb = solid_box(body)
    lo = np.array(bb[:3])
    hi = np.array(bb[3:])
    axes = [np.arange(np.floor(lo[k] / STEP) * STEP, hi[k] + STEP, STEP) + OFFSET * STEP for k in range(3)]
    G = np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, 3)
    inside = np.zeros(len(G), dtype=bool)
    for n in body.solids:
        inside |= n.inside(G)
    digest = hashlib.sha1(np.packbits(inside).tobytes()).hexdigest()[:16]
    return digest, int(inside.sum()), tuple(round(float(v), 4) for v in bb)


def part_info(mod, wp, uid):
    sks = []
    for sk in list(wp.Sketches):
        sk.CalculateStatus()
        curves = [g.curve for g in sk.geos if g.kind in ("L", "A", "C")]
        dimmed, fixed, free = set(), set(), set()
        for c in sk.cons:
            if not object.__getattribute__(c, "_alive"):
                continue
            if c.dim:
                dimmed.update(c.curves)
            if c.fix:
                fixed.update(c.curves)
            if c.auto:
                fixed.update(c.curves)
        touched = set()
        for c in sk.cons:
            touched.update(c.curves)
        for c in curves:
            if c not in dimmed and c not in fixed:
                free.add(c)
        sks.append({"dof": sk._dof, "st": sk._st, "n": len(curves), "nodim": len(free),
                    "fix": len(fixed), "pt": len([g for g in sk.geos if g.kind == "P"])})
    bodies = [signature(b) for b in list(wp.Bodies)]
    return sks, bodies


def run(flags, quick=False):
    nx = fakefeat.install()
    fakenx.SC.update(flags)
    mod = load(BUILD)
    sess = nx.Session.GetSession()
    out = {"fails": [], "parts": {}, "diag": Counter()}
    buf = io.StringIO()
    t0 = time.time()
    with contextlib.redirect_stdout(buf):
        for d in mod.DETS:
            mod._OFS[0], mod._OFS[1], mod._OFS[2] = d.origin
            mod._ACTIVE[0] = None
            mod._PART[0] = d.uid
            mod._PURGE.clear()
            mod.sk_reset()
            diag0 = len(mod._DIAG)
            info = {"ok": True}
            try:
                wp = sess.Parts.NewDisplay(os.path.join(mod.OUT_DIR, d.fname), nx.Part.Units.Millimeters)
                d.nxpart = wp
                mod.ensure_base(wp)
                d.builder(wp)
                mod.purge_expressions(wp)
                mod.reset_wcs(wp)
                mod.set_density(wp, d.rho)
                mod.set_part_attrs(wp, d.designation, d.name, d.material)
                sks, bodies = part_info(mod, wp, d.uid)
                info["sk"] = sks
                if not quick:
                    info["bodies"] = bodies
            except Exception as e:
                info["ok"] = False
                tb = traceback.extract_tb(sys.exc_info()[2])
                where = ", ".join("%s:%d %s" % (os.path.basename(f.filename), f.lineno, f.name)
                                  for f in tb[-3:])
                out["fails"].append((d.uid, d.builder.__name__ if hasattr(d.builder, "__name__") else "spring",
                                     "%s: %s" % (e.__class__.__name__, e), where))
            info["diag"] = list(mod._DIAG[diag0:])
            out["parts"][d.uid] = info
            for ln in info["diag"]:
                m = ERR_RE.search(ln)
                if m:
                    out["diag"][(m.group(1), m.group(2)[:70])] += 1
        mod.report_sketches()
    out["time"] = time.time() - t0
    out["stats"] = dict(mod._STATS)
    out["modes"] = list(mod._MODES)
    out["bad"] = sorted(mod._BAD)
    out["cnt"] = dict((k, tuple(v)) for k, v in mod._CNT.items())
    out["n"] = mod._SK_N[0]
    return out


def py_errors(res):
    return sorted((k, v) for (k, v) in res["diag"].items() if k != "NXException")


def sketch_summary(res):
    under = over = nodim = fix = nsk = 0
    bad = []
    for uid, info in res["parts"].items():
        for sk in info.get("sk", []):
            nsk += 1
            if sk["dof"] > 0:
                under += 1
            if sk["st"] in ("OverConstrained", "InconsistentlyConstrained"):
                over += 1
            nodim += sk["nodim"]
            fix += sk["fix"]
            if sk["dof"] > 0 or sk["st"] in ("OverConstrained", "InconsistentlyConstrained"):
                bad.append((uid, sk))
    return nsk, under, over, nodim, fix, bad


def main():
    quick = "--quick" in sys.argv
    res = run({}, quick)
    ideal = dict((uid, info.get("bodies")) for uid, info in res["parts"].items())
    total_parts = len(res["parts"])
    allok = True
    for name, flags in SCENARIOS:
        t0 = time.time()
        r = res if not flags else run(flags, quick)
        nsk, under, over, nodim, fix, bad = sketch_summary(r)
        diff = []
        if not quick:
            for uid, info in r["parts"].items():
                if info.get("bodies") != ideal[uid]:
                    diff.append(uid)
        perr = py_errors(r)
        ok = not r["fails"] and under == 0 and over == 0 and not perr and not diff
        allok = allok and ok
        print("%s %-58s детали %2d/%2d  эскизов %3d  недоопр %2d  конфл %2d  без разм %3d  закр %3d  "
              "отличаются тела %2d  ош.Python %d  %.1fs"
              % ("OK " if ok else "BAD", name, total_parts - len(r["fails"]), total_parts, nsk, under, over,
                 nodim, fix, len(diff), len(perr), r["time"]))
        print("      режимы %s  авто %d  отключено %s  stats %s"
              % (r["modes"], r["stats"].get("auto", 0), r["bad"], r["stats"]))
        for f in r["fails"]:
            print("      СБОЙ детали %s (%s): %s @ %s" % f)
        for (uid, sk) in bad[:6]:
            print("      эскиз детали %s: %s, степеней свободы %d, кривых %d, без разм %d, закреплено %d"
                  % (uid, sk["st"], sk["dof"], sk["n"], sk["nodim"], sk["fix"]))
        if diff:
            print("      тела отличаются от идеала: %s" % ", ".join(diff))
        for (cls, msg), n in perr[:8]:
            print("      Python-ошибка %s: %s — %d" % (cls, msg, n))
        if "--diag" in sys.argv and flags:
            seen = Counter()
            for uid, info in r["parts"].items():
                for ln in info["diag"]:
                    seen[re.sub(r"\d+", "#", ln)[:150]] += 1
            for ln, n in seen.most_common(14):
                print("      [%3d] %s" % (n, ln))
    print("ВСЕ СЦЕНАРИИ БЕЗ ЗАМЕЧАНИЙ: %s" % allok)


if __name__ == "__main__":
    main()
