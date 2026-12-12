# -*- coding: utf-8 -*-
"""
ИМРУВ — деталировка: отдельные детали (файлы .prt) и сборка из них (нейтральное положение).
Siemens NX 2412, NX Open, Python-журнал.

Запуск:
  в пакете:      "C:\\Program Files\\Siemens\\NX2412\\NXBIN\\run_journal.exe" ИМРУВ_скрипт_деталировки_NX.py
  интерактивно:  Файл -> Выполнить -> Выполнить журнал... (детали и сборка создаются заново)

Модель строится «как руками»: в файлах деталей — только эскизы и операции (вытягивания,
вращения, булевы, трубчатые пружины), без конструктивных плоскостей и координатных систем
на каждый эскиз (плоскость эскиза задаётся им самим, как в диалоге «Создать эскиз»; способ
выбирается пробой в начале работы, см. probe_sketch_mode); в файлах нет пользовательских
выражений — размеры заданы числами в командах построения. Имена признакам, эскизам и
ограничениям НЕ назначаются (в деревьях системные имена NX, как при ручном построении);
осмысленные имена — только у компонентов сборки. Сборка ограничениями по реальной
геометрии (посадки, касания, расстояния — числами) удерживает нейтральное положение,
междетальных связей нет; кинематика — на уровне сборки: углы звеньев ведутся выражениями
ugol_tangazh / ugol_kren / ugol_ryskanie с пределами ±22/±20/±15° в режиме перетаскивания
(рукоятку можно тянуть мышью), осадка плунжера и ход пинов — формулами от углов
(osadka_plunzhera, khod_pina, rasstoyanie_*); длины пружин при текущих углах — в
dlina_pruzhiny_* (тела пружин построены без междетальных связей и не сжимаются).

Результат (в папке деталей и сборки — по умолчанию рядом со скриптом; при запуске из папки
03_Методика_и_моделирование репозитория — 04_3D_модели/ИМРУВ_NX_детали_и_сборка):
  IMRUV_pNN_<имя>.prt    — детали: у каждой своё дерево признаков (эскизы, вытягивания,
                           вращения, труба для витых пружин, булевы операции) и своя
                           система координат (z = 0 — базовая плоскость детали); атрибуты
                           детали: обозначение (DB_PART_NO), наименование (DB_PART_NAME),
                           материал («Материал»); телам задана плотность (для массовых
                           свойств)
  IMRUV_uzel_sborka.prt  — сборка: детали добавлены компонентами на свои места (положение
                           совпадает со сводной моделью IMRUV_node_NX.prt); ограничения
                           сборки по граням деталей: подшипники 608 посажены в гнёзда корпуса
                           (тангаж) и рамы 610 (крен), 61904 — в корпус опоры 520 (рыскание),
                           углы поворота — «Углы» при нейтрали (0°)
  IMRUV_sostav_sborki.md — состав сборки (поз., обозначение, наименование, количество, файл)
  IMRUV_build_parts.log  — журнал построения

Принципы: построение эскизами (Sketch) и операциями Extrude/Revolve (+ Helix/Tube для витых
пружин, Intersect/Unite/Subtract); никаких привязок к именам граней.
Оси сборки (п. 10.1 спецчасти): Y — тангаж, X — крен, Z — рыскание; z = 0 — низ фланца,
центр кардана O на z = 95.

Геометрия перенесена из скрипта сводной модели (ИМРУВ_скрипт_построения_NX.py, v7) 1:1, добавлены
только гнёзда под подшипники 608; отличие только в разбиении на детали: площадки 1200 объединены
с плунжером (поз. 7), стойки и планки упоров тангажа — с рамой 610 (поз. 12), упоры рыскания —
с валом (поз. 15). Пружины построены трубчатой вытяжкой по винтовой линии с теми же
параметрами, что в сводной модели (установочная длина — нейтральное положение механизма).
Кронштейны пинов рыскания (поз. 52) крепятся лапами на фланец корпуса опоры 520 (поз. 14) и в
сборке скреплены с ним: узел рыскания (вал с упорами, пины, пружины, кронштейны) собран как
одно целое.

Проверка: ИМРУВ_проверка_сборки_NX.py — габариты и объёмы всех вхождений сборки
сравниваются с телами сводной модели.
"""

import math
import os

import NXOpen
import NXOpen.Features
import NXOpen.GeometricUtilities
import NXOpen.Positioning
import NXOpen.UF

HERE = os.path.dirname(os.path.abspath(__file__))
# Папка деталей и сборки: если скрипт лежит в папке методики репозитория (03_…), результат
# кладётся в 04_3D_модели/ИМРУВ_NX_детали_и_сборка; иначе (скрипт лежит среди деталей) —
# рядом со скриптом.
# найти папку методики (03_*): скрипт лежит в ней или в её подпапке (NX_скрипты)
_root = HERE
for _ in range(3):
    if os.path.basename(_root).startswith("03_"):
        break
    _root = os.path.dirname(_root)
if os.path.basename(_root).startswith("03_"):
    OUT_DIR = os.path.normpath(os.path.join(_root, "..", "04_3D_модели", "ИМРУВ_NX_детали_и_сборка"))
    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)
else:
    OUT_DIR = HERE
ASSY_NAME = "IMRUV_uzel_sborka"
ASSY_NO = "ИМРУВ.463131.001"          # обозначение сборки
_D = "ИМРУВ.463131.001"               # обозначения деталей по спецификации: _D + ".NNN"

# ------------------------------------------------------------------ размеры (geom.py + спецчасть)
FL = dict(L=160.0, W=150.0, T=10.0, HOLE_D=26.0, BX=140.0, BY=130.0, BD=6.6)
HOUS = dict(L=150.0, W=130.0, Z0=10.0, Z1=131.0, WALL=2.0, BOT=6.0)
COVER = dict(Z0=131.0, Z1=136.0, OPEN_D=90.0, BOSS_XY=43.0, BOSS_D=18.0, SCREW_Z=121.0, TAP_D=3.5)
CUP = dict(D_OUT=46.0, D_IN=39.0, Z0=10.0, SEAT=20.0, TOP=48.6, FL_D=60.0, FL_T=4.0, BOT=4.0)
BUSH = dict(D=28.0, D_IN=18.0, Z0=12.0, Z1=28.0, FL_D=26.0, FL_H=2.0)
KEY = dict(B=4.0, R0=7.0, R1=11.0, L=16.0, Z0=12.0)                 # шпонка 4x4x16: радиально r = 7…11
PLUN = dict(D=18.0, D_IN=10.0, Z0=-6.0, Z_FL=66.9, FL_T=4.0, FL_D=46.0, HUB_D=60.0,
            GR_B=4.0, GR_H=2.5, GR_Z0=10.0, GR_Z1=49.0)
PAD = dict(R=32.4, LEN=16.0, WID=6.0, H=3.1, ANG=45.0, Z=73.9)
PLATE = dict(D=84.0, Z0=80.0, Z1=97.0, BORE=50.0, DISK_D=82.0, DISK_Z=70.9, DISK_T=3.0)
RING = dict(D=84.0, D_IN=56.0, Z=77.0, T=3.0)
SPR_OUT = dict(D=34.0, W=3.2, Z=20.0, L=46.9, L0=49.0, N=6.3)
SPR_IN = dict(D=24.0, W=2.2, Z=28.0, L=38.9, L0=41.0, N=6.5)
UCUP = dict(D_IN=46.8, D_OUT=52.2, Z0=30.0, Z1=70.9)                # верхний (телескопический) стакан
FRAME = dict(A=55.0, WIN_X=94.0, WIN_Y=86.0, Z0=81.0, Z1=103.0)
FRIN = dict(OUT_X=30.0, OUT_Y=28.0, WALL=5.0, Z=(91.0, 103.0),
            RIB_LX=19.0, RIB_LY=17.0, SLOT_CLR=0.3,
            TRUN_D=8.0,
            X_T=(39.0, 47.0), BRG_X=43.5,
            Y_T=(53.0, 62.5), BRG_Y=58.5,
            POCK_R=11.3, POCK_X=39.5, POCK_FL_X=38.0, POCK_X1=47.6)
H520 = dict(D=44.0, Z0=81.0, Z1=109.0, FL_D=84.0, FL_Z0=97.0, FL_Z1=100.0, BORE=37.0)
SHAFT = dict(D=20.0, D2=11.0, Z0=81.5, Z1=109.0, Z2=149.0, Z3=175.0, BORE=8.0)
YAW = dict(NECK_D=11.0, DOG_FL_Z=(112.0, 118.0), DOG_D=22.0, FOOT_Z=(109.0, 112.0), FOOT_D=44.0,
           LUG_Z=(118.0, 126.0), LUG_Y=21.0, LUG_X=(4.0, 20.5),      # упоры на валу
           LUG_ROOT=((5.0, 1.5), (2.5, 2.0)),
           SPR_MEAN_R=6.2, SPR_DW=1.6, SPR_N=3.9, SPR_L0=14.0,      # пружина сжатия Ø14xØ1,6
           SPR_CX=12.0, SPR_Z=121.0,
           PIN_D=4.0, HEAD_D=12.0, HEAD_T=2.0, PIN_Y1=36.5,          # конец стержня — у входа в направляющую
           KRT_X=(3.0, 21.0), KRT_Y=(37.0, 41.0), KRT_Z=(113.0, 129.0),  # кронштейн на корпусе опоры 520
           KRT_FOOT_Y=(30.0, 42.0), KRT_FOOT_Z=(100.0, 103.0),       # лапа на фланце корпуса опоры (верх z = 100)
           KRT_POST_X=(3.0, 4.5), KRT_POST_Y=(30.0, 37.5), KRT_POST_Z=(103.0, 119.5),  # стойки вкруг пружины
           KRT_CH=((37.5, 117.9), (41.0, 118.7)),                    # фаска башмака (проход у рамы при крене)
           HOLE_D=4.2)
BRKP = dict(PL_X=(47.0, 55.0), PL_Y=12.0, PL_Z=(103.0, 118.0),
            BAR_X=(28.0, 55.0), BAR_Z=(118.0, 124.0), SCREW_X_TIP=35.4, SCREW_X0=28.0,
            SCREW_Z=121.0, SCREW_D=8.0)
GRIP = dict(STEM_D=28.0, STEM_Z0=149.0, STEM_Z1=157.0, D=36.0, Z0=157.0, Z1=253.0,
            TOP_D=28.0, TOP_Z1=269.0, SOCKET=20.0, SOCK_Z0=149.0, SOCK_Z1=175.0)
BRK = dict(PL_W=24.0, PL_T=4.0, OFF=19.5, PL_Z0=178.7, PL_Z1=218.7, PAD_L=28.0, PAD_W=24.0, PAD_H=5.0)
BRG608 = dict(OD=22.0, ID=8.0, W=7.0)
BRG61904 = dict(OD=37.0, ID=20.0, W=9.0)
# гнёзда подшипников 608 (посадочные места): тангаж — на внутренних стенках корпуса (ось Y),
# крен — на внутренних гранях стенок окна рамы (ось X)
SEAT_Y = dict(PAD_R=15.0, PAD_T=7.5)      # бобышка Ø30x7,5; торец на y = ±55,5, дно — стенка y = ±63
SEAT_X = dict(PAD_R=14.0, PAD_T=4.0)      # бобышка Ø28x4 (x = ±43…47), расточка до x = ±48
# ---- нейтральное положение сборки (п. 10.1, 11.2 спецчасти)
PLUN_BASE = BUSH["Z0"] - PLUN["Z0"]           # расстояние низ плунжера — низ втулки в нейтрали: 18
PIN_BASE = YAW["KRT_Y"][0] - (YAW["LUG_Y"] + YAW["HEAD_T"])   # торец головки пина — кронштейн: 14
PIN_ARM = YAW["SPR_CX"]                        # плечо пина (x = 12)
LUG_Y0 = YAW["LUG_Y"]                          # грань упора вала (y = 21)
PIN_CONTACT = PIN_ARM + YAW["HEAD_D"] / 2       # кромка головки пина: x = 18
LUG_X1 = YAW["LUG_X"][1]                        # наружное ребро упора вала: x = 20,5
# пределы отклонений рукоятки (п. спецчасти) и геометрия площадок 1200 для осадки плунжера
LIM = dict(pitch=22.0, roll=20.0, yaw=15.0)    # тангаж ±22°, крен ±20°, рыскание ±15°
R_PAD = PAD["R"]                                # радиус установки площадок 1200: 32,4
RRAD = (PAD["LEN"] / 2) ** 2 / (2.0 * PAD["H"]) + PAD["H"] / 2.0     # профиль по радиусу (R11,87)
RTAN = (PAD["WID"] / 2) ** 2 / (2.0 * PAD["H"]) + PAD["H"] / 2.0    # профиль поперёк (R3,0)
H_CONTACT = 95.0 - RING["Z"]                    # плоскость кольца под осью O: 18 мм
GSPR = dict(D=16.0, W=2.8, N=5.1, L=14.3, X=7.0, Y0=-7.15, Z=230.0)     # пружина скобы 28 (Y0 — начало витка)
FST = dict(s32=dict(x0=28.0, x1=35.4, y=4.0, z0=117.0, z1=125.0),       # винт упорный М8х1х20 (тангаж)
           s33=dict(d=8.0, ln=15.0, xy=43.0, z=121.0),                  # винт упорный М8х1х25 (крен)
           v36=dict(d=4.0, ln=5.0, z=131.0, ax=67.0, ay=57.0, n=12),    # винт М4х10
           v37=dict(d=3.0, ln=8.0, z=94.0, r=38.0, n=16, a0=11.25),     # винт М3х8
           v38=dict(d=2.5, ln=8.0, z=92.0, r=34.0, n=6, a0=0.0),        # винт М2,5х8
           b41=dict(d=6.0, ln=10.0, x=70.0, y=65.0),                    # болт М6х16
           p43=dict(w=4.0, xl=18.0, z=(160.0, 170.0)),                  # штифт 4x36
           p44=dict(w=3.0, h=4.0, xl=13.0, z=(113.0, 117.0)),           # штифт 3x26
           p45=dict(d=2.0, ln=6.1, r=30.5, z=73.9, n=6, a0=30.0))       # штифт 2x10

UPD = NXOpen.SmartObject.UpdateOption.WithinModeling
RVF = getattr(NXOpen.SketchViewReorient, "FalseValue")
ULM = NXOpen.Sketch.UpdateLevel.Model
B_CREATE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
B_UNITE = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Unite
B_SUBTRACT = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract
SOLID = NXOpen.GeometricUtilities.FeatureOptions.BodyStyle.Solid

LOG = []
_OFS = [0.0, 0.0, 0.0]                 # начало координат текущей детали (в абсолютных координатах)
_ACTIVE = [None]                       # активный эскиз
_LAST_PLUNGER = [None]
_LAST_PLATE = [None]
_LAST_SHAFT = [None]
_CUR = [None]                          # ключ (uid) строящейся детали


def log(msg):
    LOG.append(str(msg))


def save_log():
    try:
        with open(os.path.join(OUT_DIR, "IMRUV_build_parts.log"), "w", encoding="utf-8") as f:
            f.write("\n".join(LOG) + "\n")
    except Exception:
        pass


def name_feat(feat, name):
    """Имена признакам и эскизам НЕ назначаются: дерево остаётся с системными именами
    (Sketch, Extrude...), как после ручного построения; осмысленные имена — только у
    компонентов сборки. name сохранён в сигнатуре, чтобы вызовы в построителях не менять."""
    return


def body_of(feat):
    return feat.GetBodies()[0]


# ================================================================ низкоуровневые примитивы
# Все координаты в функциях построения задаются в АБСОЛЮТНЫХ координатах сводной модели;
# в файл детали они попадают сдвинутыми на начало координат детали (_OFS).
def loc(p):
    return (float(p[0]) - _OFS[0], float(p[1]) - _OFS[1], float(p[2]) - _OFS[2])


def P3(p):
    if isinstance(p, NXOpen.Point3d):
        p = (p.X, p.Y, p.Z)
    q = loc(p)
    return NXOpen.Point3d(q[0], q[1], q[2])


def frame_of(zdir):
    """Ортонормированный базис с Z = zdir."""
    zz = tuple(zdir)
    ax = (1.0, 0.0, 0.0)
    if abs(zz[0]) > 0.9:
        ax = (0.0, 1.0, 0.0)
    d = sum(a * b for a, b in zip(ax, zz))
    xx = tuple(a - d * b for a, b in zip(ax, zz))
    ln = math.sqrt(sum(a * a for a in xx))
    xx = tuple(a / ln for a in xx)
    yy = (zz[1] * xx[2] - zz[2] * xx[1], zz[2] * xx[0] - zz[0] * xx[2], zz[0] * xx[1] - zz[1] * xx[0])
    return xx, yy, zz


def matrix_of(xx, yy, zz):
    m = NXOpen.Matrix3x3()
    m.Xx, m.Xy, m.Xz = xx[0], xx[1], xx[2]
    m.Yx, m.Yy, m.Yz = yy[0], yy[1], yy[2]
    m.Zx, m.Zy, m.Zz = zz[0], zz[1], zz[2]
    return m


_SKMODE = [None]          # способ задания плоскости эскиза: "new" (собственная плоскость эскиза)
                          # или "legacy" (фиксированная плоскость, как раньше); выбирается пробой


def _sketch_attach_new(skb, o, xx, zz):
    """Прикрепить эскиз его собственной «новой плоскостью» — как в диалоге «Создать эскиз»:
    в дереве детали не появляется ни конструктивных плоскостей, ни координатных систем.
    Свойства, которых нет в данной версии NX, пропускаются; принят ли способ — проверяет
    probe_sketch_mode."""
    skb.PlaneOption = NXOpen.Sketch.PlaneOption.NewPlane
    if hasattr(skb, "PlaneOrigin"):
        skb.PlaneOrigin = NXOpen.Point3d(*o)
    if hasattr(skb, "PlaneNormal"):
        skb.PlaneNormal = NXOpen.Vector3d(*zz)
    if hasattr(skb, "XDirection"):
        skb.XDirection = NXOpen.Vector3d(*xx)
    ro = getattr(NXOpen.SketchInPlaceBuilder, "ReferenceOption", None)
    if ro is not None and hasattr(ro, "XDirection"):
        skb.ReferenceOption = ro.XDirection


def probe_sketch_mode(s):
    """Проба способа задания плоскости эскиза в черновой детали (не сохраняется): «новая
    плоскость» эскиза не должна добавлять в дерево ничего, кроме самого эскиза, а кривые,
    добавленные в эскиз, обязаны остаться на своих абсолютных местах. Если NX так не умеет
    (свойств нет, ошибка или в дереве появляются лишние признаки) — откат на прежний способ
    (фиксированная плоскость на эскиз), о чём пишется в журнал."""
    o, z = (1.0, -2.0, 3.0), (0.0, 1.0, 0.0)
    a, b = NXOpen.Point3d(2.0, -2.0, 3.0), NXOpen.Point3d(5.0, -2.0, 3.0)
    p = os.path.join(OUT_DIR, "IMRUV_zond_ellipsa.prt")
    if os.path.exists(p):
        os.remove(p)
    wp = s.Parts.NewDisplay(p, NXOpen.Part.Units.Millimeters)
    ok, why = False, ""
    try:
        xx, yy, zz = frame_of(z)
        n0 = len(list(wp.Features))
        mark = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "probe")
        try:
            skb = wp.Sketches.CreateSketchInPlaceBuilder2(NXOpen.Sketch.Null)
            skb.SketchOrigin = wp.Points.CreatePoint(NXOpen.Point3d(*o))
            _sketch_attach_new(skb, o, xx, zz)
            sk = skb.Commit()
            skb.Destroy()
            ln = wp.Curves.CreateLine(a, b)
            sk.AddGeometry(ln, NXOpen.Sketch.InferConstraintsOption.InferNoConstraints)
            sk.Deactivate(RVF, ULM)
            s.UpdateManager.DoUpdate(mark)
            q0, q1 = ln.StartPoint, ln.EndPoint
            if (abs(q0.X - a.X) + abs(q0.Y - a.Y) + abs(q0.Z - a.Z)
                    + abs(q1.X - b.X) + abs(q1.Y - b.Y) + abs(q1.Z - b.Z)) > 1e-6:
                raise RuntimeError("кривая в эскизе сместилась")
            junk = len(list(wp.Features)) - n0 - 1
            if junk > 0:
                raise RuntimeError("в дереве +%d лишних признака на один эскиз" % junk)
            ok = True
        except Exception as e:
            why = str(e)[:120]
        finally:
            s.UndoToMark(mark, None)
            s.DeleteUndoMark(mark, None)
    finally:
        s.Parts.CloseAll(NXOpen.BasePart.CloseModified.CloseModified, None)
    try:                                  # пробный файл не нужен ни в папке, ни в git
        if os.path.exists(p):
            os.remove(p)
    except Exception:
        pass
    _SKMODE[0] = "new" if ok else "legacy"
    log("проба эскиза: способ «новая плоскость» %s" % (
        "принят — в деревах деталей будут только эскизы и операции" if ok
        else "не принят (%s) — у каждого эскиза останется фиксированная плоскость, как раньше" % why))


def new_sketch(wp, origin, zdir):
    """Эскиз на плоскости через начало в origin с нормалью zdir — без конструктивных
    элементов в дереве (режим выбран пробой, см. probe_sketch_mode)."""
    o = loc(origin)
    xx, yy, zz = frame_of(zdir)
    skb = wp.Sketches.CreateSketchInPlaceBuilder2(NXOpen.Sketch.Null)
    skb.SketchOrigin = wp.Points.CreatePoint(NXOpen.Point3d(*o))
    cs = pln = None
    if _SKMODE[0] == "new":
        _sketch_attach_new(skb, o, xx, zz)
    else:
        cs = wp.CoordinateSystems.CreateCoordinateSystem(NXOpen.Point3d(*o),
                                                         matrix_of(xx, yy, zz), False)
        wp.WCS.SetCoordinateSystem(cs)
        skb.PlaneOption = NXOpen.Sketch.PlaneOption.ExistingPlane
        pln = wp.Planes.CreateFixedPlane(NXOpen.Point3d(*o), matrix_of(xx, yy, zz))
        skb.PlaneReference = pln
    sk = skb.Commit()
    skb.Destroy()
    # вспомогательная СК и фиксированная плоскость нужны были только для ориентации WCS и
    # привязки эскиза; скрываем их, иначе сотни триад и плоскостей попадают на чертёжные
    # виды (геометрию и эскиз скрытие не затрагивает)
    if cs is not None:
        try:
            cs.Blank()
        except Exception:
            pass
    if pln is not None:
        try:
            pln.Blank()
        except Exception:
            pass
    sk.Activate(RVF)
    return sk


def sk_add(curve):
    _ACTIVE[0].AddGeometry(curve, NXOpen.Sketch.InferConstraintsOption.InferNoConstraints)


def sk_begin(wp, origin, zdir):
    _ACTIVE[0] = new_sketch(wp, origin, zdir)
    return _ACTIVE[0]


def sk_end(fname=None):
    """Закрыть активный эскиз; fname — имя признака, для которого эскиз построен
    (эскиз получает имя «Эскиз «<fname>»»)."""
    if _ACTIVE[0] is not None:
        _ACTIVE[0].Deactivate(RVF, ULM)
        if fname:
            name_feat(_ACTIVE[0], "Эскиз «%s»" % fname)
        _ACTIVE[0] = None


def curve_poly(wp, pts):
    """Замкнутая ломаная по 3D-точкам (абсолютные координаты), добавленная в активный эскиз."""
    cs = []
    n = len(pts)
    for i in range(n):
        cs.append(wp.Curves.CreateLine(P3(pts[i]), P3(pts[(i + 1) % n])))
    for c in cs:
        sk_add(c)
    return cs


def curve_circle(wp, center, radius, zdir):
    xx, yy, zz = frame_of(zdir)
    c = wp.Curves.CreateArc(P3(center), NXOpen.Vector3d(*xx), NXOpen.Vector3d(*yy),
                            radius, 0.0, 2.0 * math.pi)
    sk_add(c)
    return c


def make_section(wp, curves, help_pt):
    sec = wp.Sections.CreateSection(0.0005, 0.0005, 0.05)
    rule = wp.ScRuleFactory.CreateRuleCurveDumb(list(curves))
    sec.AddToSection([rule], curves[0], NXOpen.NXObject.Null, NXOpen.NXObject.Null,
                     help_pt, NXOpen.Section.Mode.Create, False)
    return sec


def do_extrude(wp, curves, help_pt, origin, zdir, dist, mode, targets=None, name=None):
    """Выдавливание готовых кривых вдоль zdir от эскизной плоскости на dist."""
    sec = make_section(wp, curves, P3(help_pt))
    ext = wp.Features.CreateExtrudeBuilder(None)
    ext.Section = sec
    ext.Direction = wp.Directions.CreateDirection(P3(origin),
                                                 NXOpen.Vector3d(*[float(v) for v in zdir]), UPD)
    ext.Limits.StartExtend.Value.SetFormula("0")
    ext.Limits.EndExtend.Value.SetFormula("%.6f" % dist)
    ext.BooleanOperation.Type = mode
    if targets is not None:
        ext.BooleanOperation.SetTargetBodies(list(targets))
    ext.FeatureOptions.BodyType = SOLID
    feat = ext.CommitFeature()
    ext.Destroy()
    if name:
        name_feat(feat, name)
    log("  вытягивание «%s» dist=%g" % (name or "-", dist))
    return feat


def poly_extrude(wp, pts, zdir, dist, mode, targets=None, name=None):
    """Многоугольник (pts — 3D-точки в плоскости) -> выдавливание."""
    sk_begin(wp, pts[0], zdir)
    cs = curve_poly(wp, pts)
    sk_end(name)
    return do_extrude(wp, cs, pts[0], pts[0], zdir, dist, mode, targets, name)


def circle_extrude(wp, center, radius, zdir, dist, mode, targets=None, name=None):
    sk_begin(wp, center, zdir)
    cs = [curve_circle(wp, center, radius, zdir)]
    sk_end(name)
    return do_extrude(wp, cs, center, center, zdir, dist, mode, targets, name)


def revolve_xz(wp, profile, z0=0.0, mode=B_CREATE, targets=None, name=None):
    """Тело вращения вокруг вертикальной оси (0,0,z0); profile — точки (x, z) плоскости XZ."""
    pts3d = [(p[0], 0.0, p[1]) for p in profile]       # абсолютные; сдвиг — в curve_poly
    sk_begin(wp, (0.0, 0.0, 0.0), (0.0, 1.0, 0.0))
    curves = curve_poly(wp, pts3d)
    sk_end(name)
    sec = make_section(wp, curves, P3(pts3d[0]))
    ax0 = P3((0.0, 0.0, z0))
    rev = wp.Features.CreateRevolveBuilder(NXOpen.Features.Feature.Null)
    rev.Axis = wp.Axes.CreateAxis(wp.Points.CreatePoint(ax0),
                                  wp.Directions.CreateDirection(ax0, NXOpen.Vector3d(0.0, 0.0, 1.0), UPD), UPD)
    rev.Section = sec
    rev.Limits.StartExtend.Value.SetFormula("0")
    rev.Limits.EndExtend.Value.SetFormula("360")
    rev.Tolerance = 0.0005
    rev.BooleanOperation.Type = mode
    if targets is not None:
        rev.BooleanOperation.SetTargetBodies(list(targets))
    feat = rev.CommitFeature()
    rev.Destroy()
    if name:
        name_feat(feat, name)
    log("  вращение «%s» (%d точек)" % (name or "-", len(profile)))
    return feat


def revolve_gen(wp, profile, plane_origin, plane_zdir, axis_origin, axis_dir,
                mode=B_CREATE, targets=None, name=None):
    """Вращение профиля (точки 2D в плоскости с нормалью plane_zdir: X-лок — вдоль оси,
    Y-лок — радиально) вокруг оси axis_dir через axis_origin."""
    po = tuple(float(v) for v in plane_origin)         # абсолютные; сдвиг — в curve_poly
    xx, yy, zz = frame_of(plane_zdir)
    pts3d = [tuple(po[k] + p[0] * xx[k] + p[1] * yy[k] for k in range(3)) for p in profile]
    sk_begin(wp, plane_origin, plane_zdir)
    curves = curve_poly(wp, pts3d)
    sk_end(name)
    sec = make_section(wp, curves, P3(pts3d[0]))
    ao = P3(axis_origin)
    rev = wp.Features.CreateRevolveBuilder(NXOpen.Features.Feature.Null)
    rev.Axis = wp.Axes.CreateAxis(wp.Points.CreatePoint(ao),
                                  wp.Directions.CreateDirection(ao, NXOpen.Vector3d(*[float(v) for v in axis_dir]),
                                                                UPD), UPD)
    rev.Section = sec
    rev.Limits.StartExtend.Value.SetFormula("0")
    rev.Limits.EndExtend.Value.SetFormula("360")
    rev.Tolerance = 0.0005
    rev.BooleanOperation.Type = mode
    if targets is not None:
        rev.BooleanOperation.SetTargetBodies(list(targets))
    feat = rev.CommitFeature()
    rev.Destroy()
    if name:
        name_feat(feat, name)
    log("  вращение «%s»" % (name or "-"))
    return feat


def boolean_bodies(wp, target, tool, op, name):
    """Булева операция над двумя телами (Intersect/Unite) через коллекторы."""
    bb = wp.Features.CreateBooleanBuilderUsingCollector(NXOpen.Features.BooleanFeature.Null)
    try:
        bb.Operation = op
        ct = wp.ScCollectors.CreateCollector()
        ct.AddRules([wp.ScRuleFactory.CreateRuleBodyDumb([target], False)])
        bb.TargetBodyCollector = ct
        cl = wp.ScCollectors.CreateCollector()
        cl.AddRules([wp.ScRuleFactory.CreateRuleBodyDumb([tool], False)])
        bb.ToolBodyCollector = cl
        feat = bb.CommitFeature()
        bb.Destroy()
        name_feat(feat, name)
        log("  булева «%s» ok" % name)
        return feat
    except Exception as e:
        try:
            bb.Destroy()
        except Exception:
            pass
        raise RuntimeError("булева «%s»: %s" % (name, str(e)[:150]))


def intersect_bodies(wp, b1, b2, name):
    return boolean_bodies(wp, b1, b2, NXOpen.Features.Feature.BooleanType.Intersect, name)


def unite_bodies(wp, target, tool, name):
    return boolean_bodies(wp, target, tool, NXOpen.Features.Feature.BooleanType.Unite, name)


def helix_spline_tube(wp, name, ox, oy, oz, xx, yy, zz, mean_r, wire_d, n_coils,
                      pitch=None, hand=1, seg=36, length=None, phase=0.0):
    """Витая пружина: гладкая винтовая направляющая (сплайн через точки, UF
    CreateSplineThruPts) + трубчатая вытяжка wire_d (Tube). Ось = zz с началом в (ox,oy,oz);
    length — длина центральной линии (габарит пружины = length + wire_d)."""
    if not pitch:
        pitch = length / float(n_coils)
    o = loc((ox, oy, oz))
    pts = []
    n = int(round(n_coils * seg))
    for i in range(n + 1):
        t = i / float(seg)
        a = phase + 2.0 * math.pi * t * hand
        rv = (mean_r * math.cos(a), mean_r * math.sin(a))
        h = pitch * t
        pts.append(tuple(o[k] + rv[0] * xx[k] + rv[1] * yy[k] + h * zz[k] for k in range(3)))
    uf = NXOpen.UF.UFSession.GetUFSession()
    arr = []
    params = []
    total = 0.0
    m = len(pts)
    for i in range(m):
        dv = [pts[i + 1][k] - pts[i][k] for k in range(3)] if i < m - 1 else \
             [pts[i][k] - pts[i - 1][k] for k in range(3)]
        p = uf.Curve.PtSlopeCrvatr()
        p.Point = list(pts[i])
        p.Slope = dv
        p.Crvatr = [0.0, 0.0, 0.0]
        p.SlopeType = 1
        p.CrvatrType = 1
        arr.append(p)
        if i > 0:
            total += math.sqrt(dv[0] ** 2 + dv[1] ** 2 + dv[2] ** 2)
        params.append(total)
    res = uf.Curve.CreateSplineThruPts(3, 0, m, arr, params, m)
    tag = res[0] if isinstance(res, (tuple, list)) else res
    sp = NXOpen.TaggedObjectManager.GetTaggedObject(tag)
    tb = wp.Features.CreateTubeBuilder(NXOpen.Features.Feature.Null)
    sec = tb.PathSection
    rule = wp.ScRuleFactory.CreateRuleCurveDumb([sp])
    sec.AddToSection([rule], sp, NXOpen.NXObject.Null, NXOpen.NXObject.Null,
                     NXOpen.Point3d(*pts[0]), NXOpen.Section.Mode.Create, False)
    tb.OuterDiameter.Value = wire_d
    tb.InnerDiameter.Value = 0.0
    tb.Tolerance = 0.001
    tb.BooleanOption.Type = B_CREATE
    feat = tb.CommitFeature()
    tb.Destroy()
    name_feat(feat, name)
    log("  пружина «%s»: D=%.1f, проволока %.1f, %.1f витка" % (name, 2.0 * mean_r + wire_d, wire_d, n_coils))
    return feat


def pack_spring(wp, spec, name):
    """Пружина сжатия пакета под плунжером: z = Z…Z+L (установочная длина)."""
    w = spec["W"]
    return helix_spline_tube(wp, name, 0.0, 0.0, spec["Z"] + w / 2.0, (1.0, 0.0, 0.0),
                             (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (spec["D"] - w) / 2.0, w,
                             spec["N"], length=spec["L"] - w)


def build_pack_spring(wp, spec):
    """Пружина пакета (поз. 10/11): z = Z…Z+L — установочная длина, нейтральное положение
    (как в сводной модели). Начало винтовой линии внизу (опора на стакан)."""
    return pack_spring(wp, spec, "Пружина")


def reset_wcs(wp):
    m = NXOpen.Matrix3x3()
    m.Xx, m.Xy, m.Xz = 1.0, 0.0, 0.0
    m.Yx, m.Yy, m.Yz = 0.0, 1.0, 0.0
    m.Zx, m.Zy, m.Zz = 0.0, 0.0, 1.0
    wp.WCS.SetOriginAndMatrix(NXOpen.Point3d(0.0, 0.0, 0.0), m)


def hide_helpers(wp):
    """Скрыть вспомогательные объекты (координатные системы, фиксированные плоскости,
    точки) — иначе они попадают на чертёжные виды и превращают их в «паутину» из триад.
    Тела, эскизы и геометрия не затрагиваются (скрытие — только отображение)."""
    n = 0
    for coll in (wp.CoordinateSystems, wp.Planes, wp.Points):
        try:
            items = list(coll)
        except Exception:
            items = []
        for o in items:
            try:
                o.Blank()
                n += 1
            except Exception:
                pass
    return n


# ================================================================ построение деталей
# Координаты — абсолютные (сводная модель); в файл попадают сдвинутыми на начало детали.
def build_flange(wp):
    """Поз. 2 Фланец 160x150x10: центральное отверстие 26, 4 отв. 6,6 (140x130)."""
    pts = [(-FL["L"] / 2, -FL["W"] / 2, 0.0), (FL["L"] / 2, -FL["W"] / 2, 0.0),
           (FL["L"] / 2, FL["W"] / 2, 0.0), (-FL["L"] / 2, FL["W"] / 2, 0.0)]
    sk_begin(wp, pts[0], (0, 0, 1))
    cs = curve_poly(wp, pts)
    cs.append(curve_circle(wp, (0.0, 0.0, 0.0), FL["HOLE_D"] / 2, (0, 0, 1)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            cs.append(curve_circle(wp, (sx * FL["BX"] / 2, sy * FL["BY"] / 2, 0.0),
                                   FL["BD"] / 2, (0, 0, 1)))
    sk_end("Фланец")
    do_extrude(wp, cs, pts[0], pts[0], (0, 0, 1), FL["T"], B_CREATE, name="Фланец")


def build_housing(wp):
    """Поз. 1 Корпус 330: короб 150x130, стенка 2, дно 6, z=10..131; в дне отверстие 46
    под стакан; окно под разъём."""
    L, W, z0, z1, t, bot = HOUS["L"], HOUS["W"], HOUS["Z0"], HOUS["Z1"], HOUS["WALL"], HOUS["BOT"]
    a, b = L / 2, W / 2
    f = poly_extrude(wp, [(-a, -b, z0), (a, -b, z0), (a, b, z0), (-a, b, z0)],
                     (0, 0, 1), z1 - z0, B_CREATE, name="Корпус")
    body = body_of(f)
    poly_extrude(wp, [(-(a - t), -(b - t), z0 + bot), (a - t, -(b - t), z0 + bot),
                      (a - t, b - t, z0 + bot), (-(a - t), b - t, z0 + bot)],
                 (0, 0, 1), z1 - z0 - bot, B_SUBTRACT, [body], name="Полость")
    circle_extrude(wp, (0.0, 0.0, z0), CUP["D_OUT"] / 2, (0, 0, 1), bot, B_SUBTRACT, [body],
                   name="Отверстие 46 под стакан")
    poly_extrude(wp, [(-a - 1, -12.0, z0 + 20.0), (-a + 2.5, -12.0, z0 + 20.0),
                      (-a + 2.5, 12.0, z0 + 20.0), (-a - 1, 12.0, z0 + 20.0)],
                 (0, 0, 1), 40.0, B_SUBTRACT, [body], name="Окно разъёма")
    # гнёзда подшипников 608 тангажа (ось Y, z = 95): бобышки Ø30x7,5 на внутренних стенках,
    # торец на y = ±55,5 (зазор 0,5 мм к раме); расточка Ø22 до стенки — подшипник (y = 55…62)
    # сидит в ней и выступает из бобышки на 0,5 мм к стенке рамы; цапфа (до y = 62,5) не доходит
    # до дна гнезда 0,5 мм
    for k, sy in enumerate((1, -1)):
        c0 = (0.0, sy * (b - t), 95.0)
        d = (0.0, -float(sy), 0.0)
        circle_extrude(wp, c0, SEAT_Y["PAD_R"], d, SEAT_Y["PAD_T"], B_UNITE, [body],
                       name="Гнездо подшипника тангажа %d" % (k + 1))
        circle_extrude(wp, c0, BRG608["OD"] / 2, d, SEAT_Y["PAD_T"], B_SUBTRACT, [body],
                       name="Расточка под подшипник 608 %d" % (k + 1))


def build_cover(wp):
    """Поз. 3 Крышка 150x130x5 (z=131..136): отверстие 90, 4 бобышки 18 (±43; ±43)
    с отверстиями под М8х1 (3,5)."""
    L, W = HOUS["L"], HOUS["W"]
    z0, z1 = COVER["Z0"], COVER["Z1"]
    h = z1 - z0
    f = poly_extrude(wp, [(-L / 2, -W / 2, z0), (L / 2, -W / 2, z0), (L / 2, W / 2, z0),
                          (-L / 2, W / 2, z0)], (0, 0, 1), h, B_CREATE, name="Крышка")
    body = body_of(f)
    circle_extrude(wp, (0.0, 0.0, z0), COVER["OPEN_D"] / 2, (0, 0, 1), h, B_SUBTRACT, [body],
                   name="Отверстие 90")
    k = 0
    for sx in (-1, 1):
        for sy in (-1, 1):
            k += 1
            bx, by = sx * COVER["BOSS_XY"], sy * COVER["BOSS_XY"]
            circle_extrude(wp, (bx, by, z0), COVER["BOSS_D"] / 2, (0, 0, 1), h, B_UNITE, [body],
                           name="Бобышка %d" % k)
            circle_extrude(wp, (bx, by, z1), COVER["TAP_D"] / 2, (0.0, 0.0, -1.0),
                           z1 - COVER["SCREW_Z"], B_SUBTRACT, [body], name="Отверстие М8 %d" % k)


def build_cup(wp):
    """Поз. 4 Стакан пружин опорный: 46, сиденье z=20, фланец 60x4, стенка до z=48,6, дно 4;
    в дне отверстия 26 под втулку и 19 под плунжер."""
    r, ri = CUP["D_OUT"] / 2, CUP["D_IN"] / 2
    z0 = CUP["Z0"]
    prof = [(0.0, z0), (r, z0), (r, CUP["SEAT"]), (CUP["FL_D"] / 2, CUP["SEAT"]),
            (CUP["FL_D"] / 2, CUP["SEAT"] + CUP["FL_T"]), (r, CUP["SEAT"] + CUP["FL_T"]),
            (r, CUP["TOP"]), (ri, CUP["TOP"]), (ri, z0 + CUP["BOT"]), (0.0, z0 + CUP["BOT"])]
    f = revolve_xz(wp, prof, name="Стакан")
    body = body_of(f)
    circle_extrude(wp, (0.0, 0.0, 12.0), 13.0, (0, 0, 1), 2.5, B_SUBTRACT, [body],
                   name="Отверстие 26 под втулку")
    circle_extrude(wp, (0.0, 0.0, 9.5), 9.5, (0, 0, 1), 3.0, B_SUBTRACT, [body],
                   name="Отверстие 19 под плунжер")


def build_bush(wp):
    """Поз. 5 Втулка направляющая плунжера: 28/18H7, z=12..28, поясок 26x2 снизу,
    2 паза 4H9x2 (r = 9…11); верх (z = 20…28) облегчен до 27 под наружную пружину."""
    r, ri = BUSH["D"] / 2, BUSH["D_IN"] / 2
    prof = [(ri, BUSH["Z0"]), (BUSH["FL_D"] / 2, BUSH["Z0"]),
            (BUSH["FL_D"] / 2, BUSH["Z0"] + BUSH["FL_H"]), (r, BUSH["Z0"] + BUSH["FL_H"]),
            (r, BUSH["Z1"]), (ri, BUSH["Z1"]), (ri, BUSH["Z0"])]
    f = revolve_xz(wp, prof, name="Втулка")
    body = body_of(f)
    revolve_xz(wp, [(13.5, 20.0), (15.0, 20.0), (15.0, BUSH["Z1"] + 1.0),
                    (13.5, BUSH["Z1"] + 1.0), (13.5, 20.0)],
              mode=B_SUBTRACT, targets=[body], name="Облегчение под пружину")
    k = 0
    for sy in (-1, 1):
        k += 1
        d = (0.0, -float(sy), 0.0)
        yp = sy * (ri + 2.0)                 # r = 11; вырез проходит на 0,5 мм в отверстие
        poly_extrude(wp, [(-2.0, yp, BUSH["Z0"] - 1), (2.0, yp, BUSH["Z0"] - 1),
                          (2.0, yp, BUSH["Z1"] + 1), (-2.0, yp, BUSH["Z1"] + 1)],
                     d, 2.5, B_SUBTRACT, [body], name="Паз %d" % k)


def build_key(wp):
    """Поз. 6 Шпонка 4x4x16 ГОСТ 24071-97 (z=12..28, радиально r = 7…11)."""
    b, r0, r1, z0 = KEY["B"], KEY["R0"], KEY["R1"], KEY["Z0"]
    poly_extrude(wp, [(-b / 2, r0, z0), (b / 2, r0, z0), (b / 2, r1, z0), (-b / 2, r1, z0)],
                 (0.0, 0.0, 1.0), KEY["L"], B_CREATE, name="Шпонка")


def build_plunger(wp):
    """Поз. 7 Плунжер 562 с пластиной 570 и площадками 1200: ствол 18/10 (z=-6..66,9),
    фланец 46x4, ступица 60, пазы 4H9x2,5 (z=10..49); пластина — диск 82x3 (z=70,9..73,9);
    четыре площадки-купола 16x6x3,1 (z=73,9..77), объединённые с пластиной."""
    r, ri = PLUN["D"] / 2, PLUN["D_IN"] / 2
    ztop = PLATE["DISK_Z"] + PLATE["DISK_T"]
    prof = [(0.0, PLUN["Z0"]), (r, PLUN["Z0"]), (r, PLUN["Z_FL"]),
            (PLUN["FL_D"] / 2, PLUN["Z_FL"]), (PLUN["FL_D"] / 2, PLUN["Z_FL"] + PLUN["FL_T"]),
            (PLUN["HUB_D"] / 2, PLUN["Z_FL"] + PLUN["FL_T"]),
            (PLUN["HUB_D"] / 2, ztop), (0.0, ztop), (0.0, PLUN["Z0"])]
    f = revolve_xz(wp, prof, name="Плунжер")
    body = body_of(f)
    _LAST_PLUNGER[0] = body
    circle_extrude(wp, (0.0, 0.0, PLUN["Z0"]), ri, (0, 0, 1), PLUN["Z_FL"] - PLUN["Z0"],
                   B_SUBTRACT, [body], name="Отверстие 10")
    k = 0
    for sy in (-1, 1):
        k += 1
        d = (0.0, -float(sy), 0.0)
        yp = sy * (PLUN["D"] / 2 + 0.5)
        poly_extrude(wp, [(-PLUN["GR_B"] / 2, yp, PLUN["GR_Z0"]),
                          (PLUN["GR_B"] / 2, yp, PLUN["GR_Z0"]),
                          (PLUN["GR_B"] / 2, yp, PLUN["GR_Z1"]),
                          (-PLUN["GR_B"] / 2, yp, PLUN["GR_Z1"])],
                     d, PLUN["GR_H"] + 0.5, B_SUBTRACT, [body], name="Паз %d" % k)
    circle_extrude(wp, (0.0, 0.0, PLATE["DISK_Z"]), PLATE["DISK_D"] / 2, (0, 0, 1),
                   PLATE["DISK_T"], B_UNITE, [body], name="Пластина 570")
    # площадки 1200 (купола): пересечение двух выдавливаний с профилями R6 и R20
    h = PAD["H"]
    r_rad = (PAD["LEN"] / 2) ** 2 / (2.0 * h) + h / 2.0
    r_tan = (PAD["WID"] / 2) ** 2 / (2.0 * h) + h / 2.0
    half_l, half_w, n = PAD["LEN"] / 2, PAD["WID"] / 2, 24
    for k in range(4):
        a = math.radians(PAD["ANG"] + 90.0 * k)
        ca, sa = math.cos(a), math.sin(a)
        cx, cy = PAD["R"] * ca, PAD["R"] * sa
        nx, ny = -sa, ca
        pts_r = [(cx + ca * (-half_l) + nx * half_w, cy + sa * (-half_l) + ny * half_w, PAD["Z"])]
        for i in range(n + 1):
            t = -half_l + PAD["LEN"] * i / n
            zt = h - (r_rad - math.sqrt(max(r_rad ** 2 - t ** 2, 0.0)))
            pts_r.append((cx + ca * t + nx * half_w, cy + sa * t + ny * half_w, PAD["Z"] + zt))
        pts_r.append((cx + ca * half_l + nx * half_w, cy + sa * half_l + ny * half_w, PAD["Z"]))
        f1 = poly_extrude(wp, pts_r, (-nx, -ny, 0.0), PAD["WID"], B_CREATE,
                          name="Заготовка площадки %d (R6)" % (k + 1))
        pts_t = [(cx - ca * half_l + nx * (-half_w), cy - sa * half_l + ny * (-half_w), PAD["Z"])]
        for i in range(n + 1):
            t = -half_w + PAD["WID"] * i / n
            zt = h - (r_tan - math.sqrt(max(r_tan ** 2 - t ** 2, 0.0)))
            pts_t.append((cx - ca * half_l + nx * t, cy - sa * half_l + ny * t, PAD["Z"] + zt))
        pts_t.append((cx - ca * half_l + nx * half_w, cy - sa * half_l + ny * half_w, PAD["Z"]))
        f2 = poly_extrude(wp, pts_t, (ca, sa, 0.0), PAD["LEN"], B_CREATE,
                          name="Заготовка площадки %d (R20)" % (k + 1))
        it = intersect_bodies(wp, body_of(f1), body_of(f2), "Площадка %d" % (k + 1))
        unite_bodies(wp, body, body_of(it), "Присоединение площадки %d" % (k + 1))


def build_plate540(wp):
    """Поз. 8 Плита приведения в действие 540 (внутренняя вилка крена): 84, z=80..97, отв. 50;
    внутренняя рамка 60x56 из четырёх рёбер (z=91..103); цапфы крена 8 (ось X, z=95) —
    x = 39…47; выборки 22,6 под подшипники 608 (x = 39,5…47,6)."""
    prof = [(PLATE["BORE"] / 2, PLATE["Z0"]), (PLATE["D"] / 2, PLATE["Z0"]),
            (PLATE["D"] / 2, PLATE["Z1"]), (PLATE["BORE"] / 2, PLATE["Z1"]),
            (PLATE["BORE"] / 2, PLATE["Z0"])]
    f = revolve_xz(wp, prof, name="Плита 540")
    plate = body_of(f)
    _LAST_PLATE[0] = plate
    ox, oy, t = FRIN["OUT_X"], FRIN["OUT_Y"], FRIN["WALL"]
    lx, ly = FRIN["RIB_LX"], FRIN["RIB_LY"]
    z0, z1 = FRIN["Z"]
    sk_begin(wp, (0.0, 0.0, z0), (0.0, 0.0, 1.0))
    cs = []
    for sy in (-1, 1):                      # поперечные рёбра (по оси Y): |x| <= 19, |y| = 23…28
        ya, yb = sorted((sy * (oy - t), sy * oy))
        cs += curve_poly(wp, [(-lx, ya, z0), (lx, ya, z0), (lx, yb, z0), (-lx, yb, z0)])
    for sx in (-1, 1):                      # продольные рёбра (по оси X): |x| = 25…30, |y| <= 17
        xa, xb = sorted((sx * (ox - t), sx * ox))
        cs += curve_poly(wp, [(xa, -ly, z0), (xb, -ly, z0), (xb, ly, z0), (xa, ly, z0)])
    sk_end("Внутренняя рамка")
    do_extrude(wp, cs, (-lx, -oy, z0), (0.0, 0.0, z0), (0.0, 0.0, 1.0), z1 - z0, B_UNITE, [plate],
               name="Внутренняя рамка")
    for k, sx in enumerate((1, -1)):
        circle_extrude(wp, (sx * FRIN["POCK_X"], 0.0, 95.0), FRIN["POCK_R"], (float(sx), 0.0, 0.0),
                       FRIN["POCK_X1"] - FRIN["POCK_X"], B_SUBTRACT, [plate],
                       name="Выборка под подшипник %d" % (k + 1))
    for k, sx in enumerate((1, -1)):
        d = (float(sx), 0.0, 0.0)
        nm = "Цапфа %d" % (k + 1)
        c0 = (sx * FRIN["X_T"][0], 0.0, 95.0)
        sk_begin(wp, c0, d)
        c = curve_circle(wp, c0, FRIN["TRUN_D"] / 2, d)
        sk_end(nm)
        do_extrude(wp, [c], c0, c0, d, FRIN["X_T"][1] - FRIN["X_T"][0], B_UNITE, [plate], name=nm)


def build_ring(wp):
    """Поз. 9 Кольцо беговое 84/56x3, z=77..80 (ШХ15)."""
    prof = [(RING["D_IN"] / 2, RING["Z"]), (RING["D"] / 2, RING["Z"]),
            (RING["D"] / 2, RING["Z"] + RING["T"]), (RING["D_IN"] / 2, RING["Z"] + RING["T"]),
            (RING["D_IN"] / 2, RING["Z"])]
    revolve_xz(wp, prof, name="Кольцо")


def build_upper_cup(wp):
    """Верхний (телескопический) стакан: 46,8/52,2, z=30..70,9 — надевается снаружи на
    опорный стакан 4; перекрытие 18,6 мм больше полного хода плунжера 11,7 мм."""
    prof = [(UCUP["D_IN"] / 2, UCUP["Z0"]), (UCUP["D_OUT"] / 2, UCUP["Z0"]),
            (UCUP["D_OUT"] / 2, UCUP["Z1"]), (UCUP["D_IN"] / 2, UCUP["Z1"]),
            (UCUP["D_IN"] / 2, UCUP["Z0"])]
    revolve_xz(wp, prof, name="Стакан верхний")


def build_frame(wp):
    """Поз. 12 Рама кардана 610 с кронштейнами упоров тангажа (внешняя вилка): 110x110x22,
    окно 94x86 (z=81..103); цапфы тангажа 8 (ось Y) выходят из наружных стенок (y=53…62,5);
    стойки 8x24x15 (x=47…55, z=103..118) и планки 27x24x6 (z=118..124) с отв. М8х1."""
    A = FRAME["A"]
    z0, z1 = FRAME["Z0"], FRAME["Z1"]
    f = poly_extrude(wp, [(-A, -A, z0), (A, -A, z0), (A, A, z0), (-A, A, z0)],
                     (0, 0, 1), z1 - z0, B_CREATE, name="Рама")
    body = body_of(f)
    wx, wy = FRAME["WIN_X"] / 2, FRAME["WIN_Y"] / 2
    poly_extrude(wp, [(-wx, -wy, z0), (wx, -wy, z0), (wx, wy, z0), (-wx, wy, z0)],
                 (0, 0, 1), z1 - z0, B_SUBTRACT, [body], name="Окно")
    for k, sy in enumerate((1, -1)):
        nm = "Цапфа %d" % (k + 1)
        c0 = (0.0, sy * FRIN["Y_T"][0], 95.0)
        d = (0.0, float(sy), 0.0)
        sk_begin(wp, c0, d)
        c = curve_circle(wp, c0, FRIN["TRUN_D"] / 2, d)
        sk_end(nm)
        do_extrude(wp, [c], c0, c0, d, FRIN["Y_T"][1] - FRIN["Y_T"][0], B_UNITE, [body], name=nm)
    for k, sx in enumerate((1, -1)):
        px0, px1 = sorted((sx * BRKP["PL_X"][0], sx * BRKP["PL_X"][1]))
        poly_extrude(wp, [(px0, -BRKP["PL_Y"], BRKP["PL_Z"][0]),
                          (px1, -BRKP["PL_Y"], BRKP["PL_Z"][0]),
                          (px1, BRKP["PL_Y"], BRKP["PL_Z"][0]),
                          (px0, BRKP["PL_Y"], BRKP["PL_Z"][0])],
                     (0.0, 0.0, 1.0), BRKP["PL_Z"][1] - BRKP["PL_Z"][0], B_UNITE, [body],
                     name="Стойка упора %d" % (k + 1))
        bx0, bx1 = BRKP["BAR_X"][0] * sx, BRKP["BAR_X"][1] * sx
        poly_extrude(wp, [(bx0, -BRKP["PL_Y"], BRKP["BAR_Z"][0]),
                          (bx1, -BRKP["PL_Y"], BRKP["BAR_Z"][0]),
                          (bx1, BRKP["PL_Y"], BRKP["BAR_Z"][0]),
                          (bx0, BRKP["PL_Y"], BRKP["BAR_Z"][0])],
                     (0.0, 0.0, 1.0), BRKP["BAR_Z"][1] - BRKP["BAR_Z"][0], B_UNITE, [body],
                     name="Планка %d" % (k + 1))
        circle_extrude(wp, ((BRKP["SCREW_X0"] + 2.0) * sx, 0.0, BRKP["BAR_Z"][0]),
                       3.5, (0.0, 0.0, 1.0), BRKP["BAR_Z"][1] - BRKP["BAR_Z"][0], B_SUBTRACT,
                       [body], name="Отверстие М8 %d" % (k + 1))
    # гнёзда подшипников 608 крена (ось X, z = 95): бобышки Ø28x4 на внутренних гранях стенок окна
    # (x = ±43…47) с расточкой Ø22 на глубину 5 мм (до x = ±48): подшипник (x = 40…47) сидит в гнезде
    # рамы и в выборке Ø22,6 плиты 540; цапфа плиты (до x = ±47) не доходит до дна 1 мм
    for k, sx in enumerate((1, -1)):
        c0 = (sx * wx, 0.0, 95.0)
        d = (-float(sx), 0.0, 0.0)
        circle_extrude(wp, c0, SEAT_X["PAD_R"], d, SEAT_X["PAD_T"], B_UNITE, [body],
                       name="Гнездо подшипника крена %d" % (k + 1))
        circle_extrude(wp, (sx * (wx + 1.0), 0.0, 95.0), BRG608["OD"] / 2, d, SEAT_X["PAD_T"] + 1.0,
                       B_SUBTRACT, [body], name="Расточка под подшипник 608 %d" % (k + 1))


def build_h520(wp):
    """Поз. 14 Корпус опоры 520: 44/37x28 (z=81..109) + фланец 84x3 (z=97..100) с пазами
    под рёбра внутренней рамки и выборками 22,6 под подшипники 608."""
    prof = [(H520["BORE"] / 2, H520["Z0"]), (H520["D"] / 2, H520["Z0"]),
            (H520["D"] / 2, H520["FL_Z0"]), (H520["FL_D"] / 2, H520["FL_Z0"]),
            (H520["FL_D"] / 2, H520["FL_Z1"]), (H520["D"] / 2, H520["FL_Z1"]),
            (H520["D"] / 2, H520["Z1"]), (H520["BORE"] / 2, H520["Z1"]),
            (H520["BORE"] / 2, H520["Z0"])]
    f = revolve_xz(wp, prof, name="Корпус опоры")
    body = body_of(f)
    ox, oy, t, c = FRIN["OUT_X"], FRIN["OUT_Y"], FRIN["WALL"], FRIN["SLOT_CLR"]
    lx, ly = FRIN["RIB_LX"] + c, FRIN["RIB_LY"] + c
    zf = H520["FL_Z0"]
    sk_begin(wp, (0.0, 0.0, zf), (0.0, 0.0, 1.0))
    cs = []
    for sy in (-1, 1):
        ya, yb = sorted((sy * (oy - t - c), sy * (oy + c)))
        cs += curve_poly(wp, [(-lx, ya, zf), (lx, ya, zf), (lx, yb, zf), (-lx, yb, zf)])
    for sx in (-1, 1):
        xa, xb = sorted((sx * (ox - t - c), sx * (ox + c)))
        cs += curve_poly(wp, [(xa, -ly, zf), (xb, -ly, zf), (xb, ly, zf), (xa, ly, zf)])
    sk_end("Пазы под рамку")
    do_extrude(wp, cs, (-lx, -oy, zf), (0.0, 0.0, zf), (0.0, 0.0, 1.0),
               H520["FL_Z1"] - H520["FL_Z0"], B_SUBTRACT, [body], name="Пазы под рамку")
    for k, sx in enumerate((1, -1)):
        circle_extrude(wp, (sx * FRIN["POCK_FL_X"], 0.0, 95.0), FRIN["POCK_R"],
                       (float(sx), 0.0, 0.0), FRIN["POCK_X1"] - FRIN["POCK_FL_X"],
                       B_SUBTRACT, [body], name="Выборка под подшипник %d" % (k + 1))


def build_shaft(wp):
    """Поз. 15 Вал 320: 20k6 (81,5..109), 11h9 (109..149), 20k6 (149..175), канал 8;
    упоры узла рыскания — два выступа на шейке (z=118..126, плоские грани y=21, x=±4…20,5)."""
    prof = [(SHAFT["BORE"] / 2, SHAFT["Z0"]), (SHAFT["D"] / 2, SHAFT["Z0"]),
            (SHAFT["D"] / 2, SHAFT["Z1"]), (SHAFT["D2"] / 2, SHAFT["Z1"]),
            (SHAFT["D2"] / 2, SHAFT["Z2"]), (SHAFT["D"] / 2, SHAFT["Z2"]),
            (SHAFT["D"] / 2, SHAFT["Z3"]), (SHAFT["BORE"] / 2, SHAFT["Z3"]),
            (SHAFT["BORE"] / 2, SHAFT["Z0"])]
    f = revolve_xz(wp, prof, name="Вал")
    body = body_of(f)
    _LAST_SHAFT[0] = body
    z0, z1 = YAW["LUG_Z"]
    fy = YAW["LUG_Y"]
    ax0, ax1 = YAW["LUG_X"]
    (cx, cy), (dx, dy) = YAW["LUG_ROOT"]
    sk_begin(wp, (0.0, 0.0, z0), (0.0, 0.0, 1.0))
    cs = []
    for sx in (-1, 1):
        cs += curve_poly(wp, [(sx * ax0, fy, z0), (sx * ax1, fy, z0),
                              (sx * cx, cy, z0), (sx * dx, dy, z0)])
    sk_end("Упоры")
    do_extrude(wp, cs, (ax0, fy, z0), (0.0, 0.0, z0), (0.0, 0.0, 1.0), z1 - z0, B_UNITE, [body],
               name="Упоры")


def build_dog(wp):
    """Поз. 16 Поводок рыскания: втулка 22x6 на шейке вала (z=112..118)."""
    prof = [(YAW["NECK_D"] / 2, YAW["DOG_FL_Z"][0]), (YAW["DOG_D"] / 2, YAW["DOG_FL_Z"][0]),
            (YAW["DOG_D"] / 2, YAW["DOG_FL_Z"][1]), (YAW["NECK_D"] / 2, YAW["DOG_FL_Z"][1]),
            (YAW["NECK_D"] / 2, YAW["DOG_FL_Z"][0])]
    revolve_xz(wp, prof, name="Поводок")


def build_stoyka(wp):
    """Поз. 17 Стойка пружин рыскания: основание 44x3 на корпусе опоры 520 (z=109..112)."""
    prof = [(YAW["NECK_D"] / 2, YAW["FOOT_Z"][0]), (YAW["FOOT_D"] / 2, YAW["FOOT_Z"][0]),
            (YAW["FOOT_D"] / 2, YAW["FOOT_Z"][1]), (YAW["NECK_D"] / 2, YAW["FOOT_Z"][1]),
            (YAW["NECK_D"] / 2, YAW["FOOT_Z"][0])]
    revolve_xz(wp, prof, name="Стойка")


def build_pin_bracket(wp):
    """Кронштейн пина рыскания — на корпусе опоры 520 (поз. 14): лапа 18×12×3 лежит на фланце
    корпуса опоры (верх фланца z = 100), две стойки 1,5×7,5×16,5 поднимаются по бокам пружины
    (мимо витков, x = 3…4,5 и 19,5…21 при витке Ø14 на x = 5…19), наверху — башмак с
    направляющим отверстием 4,2 (ось Y, z = 121); внутренняя грань башмака (y = 37) — опора
    торца пружины. Фаска наружной грани башмака (37,5; 117,9)–(41; 118,7) и вылет стоек
    до y = 37,5: при крене кронштейн (вместе с корпусом опоры) поворачивается вокруг оси X
    через O и проходит у верхнего внутреннего ребра рамы 610 (y = 43, z = 103), не задевая
    его (зазор ≥ 0,25 мм при ±20°). Строится для стороны +X (ось отверстия x = 12); деталь
    симметрична относительно плоскости x = 12, экземпляр −X ставится тем же телом."""
    kx0, kx1 = YAW["KRT_X"]
    ky0, ky1 = YAW["KRT_Y"]
    kz0, kz1 = YAW["KRT_Z"]
    fy0, fy1 = YAW["KRT_FOOT_Y"]
    fz0, fz1 = YAW["KRT_FOOT_Z"]
    f = poly_extrude(wp, [(kx0, fy0, fz0), (kx1, fy0, fz0), (kx1, fy1, fz0), (kx0, fy1, fz0)],
                     (0.0, 0.0, 1.0), fz1 - fz0, B_CREATE, name="Лапа на фланце")
    body = body_of(f)
    px0, px1 = YAW["KRT_POST_X"]
    py0, py1 = YAW["KRT_POST_Y"]
    pz0, pz1 = YAW["KRT_POST_Z"]
    cx = 2.0 * YAW["SPR_CX"]                                  # плоскость симметрии x = 12
    for k, (ax0, ax1) in enumerate(((px0, px1), (cx - px1, cx - px0))):
        poly_extrude(wp, [(ax0, py0, pz0), (ax1, py0, pz0), (ax1, py1, pz0), (ax0, py1, pz0)],
                     (0.0, 0.0, 1.0), pz1 - pz0, B_UNITE, [body], name="Стойка %d" % (k + 1))
    (cy0, cz0), (cy1, cz1) = YAW["KRT_CH"]
    sec = [(ky0, kz0), (cy0, kz0), (cy0, cz0), (cy1, cz1), (ky1, kz1), (ky0, kz1)]
    poly_extrude(wp, [(kx0, y, z) for (y, z) in sec], (1.0, 0.0, 0.0), kx1 - kx0, B_UNITE, [body],
                 name="Башмак с седлом пружины")
    c0 = (YAW["SPR_CX"], ky0 - 0.5, YAW["SPR_Z"])
    sk_begin(wp, c0, (0.0, 1.0, 0.0))
    c = curve_circle(wp, c0, YAW["HOLE_D"] / 2, (0.0, 1.0, 0.0))
    sk_end("Направляющее отверстие")
    do_extrude(wp, [c], c0, c0, (0.0, 1.0, 0.0), (ky1 - ky0) + 1.0, B_SUBTRACT, [body],
               name="Направляющее отверстие")


def build_pin(wp):
    """Пин-плунжер рыскания: стержень 4 с головкой 12x2 (торец головки касается упора
    на валу). Строится для стороны +X: торец головки в (12; 21; 121), ось вдоль +Y; конец
    стержня (y = 36,5) — у входа в направляющую кронштейна (y = 37): при ходе от рыскания
    (до 5,6 мм) стержень входит в отверстие, не выходя за кронштейн и не задевая раму."""
    fy = YAW["LUG_Y"]
    d = (0.0, 1.0, 0.0)
    c0 = (YAW["SPR_CX"], fy, YAW["SPR_Z"])
    sk_begin(wp, c0, d)
    c = curve_circle(wp, c0, YAW["PIN_D"] / 2, d)
    sk_end("Пин")
    fp = do_extrude(wp, [c], c0, c0, d, YAW["PIN_Y1"] - fy, B_CREATE, name="Пин")
    sk_begin(wp, c0, d)
    c = curve_circle(wp, c0, YAW["HEAD_D"] / 2, d)
    sk_end("Головка")
    do_extrude(wp, [c], c0, c0, d, YAW["HEAD_T"], B_UNITE, [body_of(fp)], name="Головка")


def build_yaw_spring(wp):
    """Поз. 18 Пружина рыскания (сжатия): 14×1,6, 3,9 витка, длина 14 — установочная
    (нейтральное положение), как в сводной модели. Лежит горизонтально (ось Y) на пине,
    опирается на головку пина (y = 23) и кронштейн (y = 37). Начало винтовой линии —
    у головки пина. Оба экземпляра в сборке — из одного файла детали."""
    ys = YAW["LUG_Y"] + YAW["HEAD_T"] + YAW["SPR_DW"] / 2.0
    return helix_spline_tube(wp, "Пружина", YAW["SPR_CX"], ys, YAW["SPR_Z"],
                             (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0),
                             YAW["SPR_MEAN_R"], YAW["SPR_DW"], YAW["SPR_N"],
                             length=YAW["SPR_L0"] - YAW["SPR_DW"], hand=1,
                             phase=0.3 * math.pi)


def build_grip(wp):
    """Поз. 24 Рукоятка 310 со стволом (без наклона 12°): ствол 28 (149..157), тело 36
    (157..253), торец 28 (253..269), гнездо 20 (149..175), отверстия 4 под штифты 43."""
    prof = [(GRIP["SOCKET"] / 2, GRIP["STEM_Z0"]), (GRIP["STEM_D"] / 2, GRIP["STEM_Z0"]),
            (GRIP["STEM_D"] / 2, GRIP["STEM_Z1"]), (GRIP["D"] / 2, GRIP["Z0"]),
            (GRIP["D"] / 2, GRIP["Z1"]), (GRIP["TOP_D"] / 2, GRIP["TOP_Z1"]),
            (0.0, GRIP["TOP_Z1"]), (0.0, GRIP["STEM_Z0"])]
    f = revolve_xz(wp, prof, name="Рукоятка")
    body = body_of(f)
    circle_extrude(wp, (0.0, 0.0, GRIP["STEM_Z0"]), GRIP["SOCKET"] / 2, (0, 0, 1),
                   GRIP["SOCK_Z1"] - GRIP["SOCK_Z0"], B_SUBTRACT, [body], name="Гнездо 20")
    for zz in FST["p43"]["z"]:
        nm = "Отверстие под штифт (z=%d)" % int(zz)
        sk_begin(wp, (-19.0, 0.0, zz), (1.0, 0.0, 0.0))
        c = curve_circle(wp, (-19.0, 0.0, zz), FST["p43"]["w"] / 2, (1.0, 0.0, 0.0))
        sk_end(nm)
        do_extrude(wp, [c], (-19.0, 0.0, zz), (-19.0, 0.0, zz), (1.0, 0.0, 0.0), 38.0,
                   B_SUBTRACT, [body], name=nm)


def build_skoba(wp):
    """Поз. 25 Скоба общего шага (рычаг): пластина 24x40x4 (y=19,5..23,5, z=178,7..218,7)."""
    off = BRK["OFF"]
    poly_extrude(wp, [(BRK["PL_W"] / 2, off, BRK["PL_Z0"]),
                      (-BRK["PL_W"] / 2, off, BRK["PL_Z0"]),
                      (-BRK["PL_W"] / 2, off, BRK["PL_Z1"]),
                      (BRK["PL_W"] / 2, off, BRK["PL_Z1"])],
                 (0, 1, 0), BRK["PL_T"], B_CREATE, name="Скоба")


def build_pad(wp):
    """Поз. 29 Подушечка скобы: 24x28x5 (y=23,5..28,5)."""
    off = BRK["OFF"] + BRK["PL_T"]
    zc = BRK["PL_Z1"] - 6.0                      # центр подушечки: z = 198,7…226,7
    poly_extrude(wp, [(BRK["PAD_W"] / 2, off, zc - BRK["PAD_L"] / 2),
                      (-BRK["PAD_W"] / 2, off, zc - BRK["PAD_L"] / 2),
                      (-BRK["PAD_W"] / 2, off, zc + BRK["PAD_L"] / 2),
                      (BRK["PAD_W"] / 2, off, zc + BRK["PAD_L"] / 2)],
                 (0, 1, 0), BRK["PAD_H"], B_CREATE, name="Подушечка")


def build_grip_spring(wp):
    """Поз. 28 Пружина скобы: 16x2,8, n=5,1, длина 14,3, ось Y (для оси 26 скобы)."""
    helix_spline_tube(wp, "Пружина скобы", GSPR["X"], GSPR["Y0"], GSPR["Z"],
                      (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0),
                      (GSPR["D"] - GSPR["W"]) / 2.0, GSPR["W"], GSPR["N"],
                      length=GSPR["L"], hand=1)


def build_bearing608(wp):
    """Поз. 30 Подшипник 608 (8x22x7): наружное и внутреннее кольца; ось X, центр (43,5; 0; 95)."""
    c = (FRIN["BRG_X"], 0.0, 95.0)
    ax = (1.0, 0.0, 0.0)
    mid = (BRG608["OD"] / 2 + BRG608["ID"] / 2) / 2.0
    a0 = -BRG608["W"] / 2

    def prof(r0, r1):
        return [(a0, r0), (a0, r1), (a0 + BRG608["W"], r1), (a0 + BRG608["W"], r0), (a0, r0)]

    revolve_gen(wp, prof(mid + 1.0, BRG608["OD"] / 2), c, (0.0, 1.0, 0.0), c, ax,
                name="Наружное кольцо")
    revolve_gen(wp, prof(BRG608["ID"] / 2, mid - 1.0), c, (0.0, 1.0, 0.0), c, ax,
                name="Внутреннее кольцо")


def build_bearing61904(wp):
    """Поз. 31 Подшипник 61904 (20x37x9): кольца, ось Z, посадка z=81,5…90,5."""
    z0 = SHAFT["Z0"]
    mid = (BRG61904["OD"] / 2 + BRG61904["ID"] / 2) / 2.0
    w = BRG61904["W"]
    revolve_xz(wp, [(mid + 1.0, z0), (BRG61904["OD"] / 2, z0), (BRG61904["OD"] / 2, z0 + w),
                    (mid + 1.0, z0 + w), (mid + 1.0, z0)], name="Наружное кольцо")
    revolve_xz(wp, [(BRG61904["ID"] / 2, z0), (mid - 1.0, z0), (mid - 1.0, z0 + w),
                    (BRG61904["ID"] / 2, z0 + w), (BRG61904["ID"] / 2, z0)], name="Внутреннее кольцо")


def build_screw32(wp):
    """Винт М8х1х20 упорный (тангаж): стержень 8x8, x=28…35,4, z=117..125 (торец x=35,4)."""
    s = FST["s32"]
    poly_extrude(wp, [(s["x0"], -s["y"], s["z0"]), (s["x1"], -s["y"], s["z0"]),
                      (s["x1"], -s["y"], s["z1"]), (s["x0"], -s["y"], s["z1"])],
                 (0.0, 1.0, 0.0), 2.0 * s["y"], B_CREATE, name="Винт")


def build_screw33(wp):
    """Винт М8х1х25 упорный (крен): стержень 8 от z=121 вниз на 15 (торец z=121)."""
    s = FST["s33"]
    circle_extrude(wp, (s["xy"], s["xy"], s["z"]), s["d"] / 2, (0.0, 0.0, -1.0), s["ln"],
                   B_CREATE, name="Винт")


def _vz(wp, c, d, ln, name):
    """Винт/штифт — стержень диаметром d длиной ln вдоль +Z от точки c."""
    circle_extrude(wp, c, d / 2, (0, 0, 1), ln, B_CREATE, name=name)


def build_v36(wp):
    s = FST["v36"]
    _vz(wp, (s["ax"], 0.0, s["z"]), s["d"], s["ln"], "Винт")


def build_v37(wp):
    s = FST["v37"]
    a = math.radians(s["a0"])
    _vz(wp, (s["r"] * math.cos(a), s["r"] * math.sin(a), s["z"]), s["d"], s["ln"], "Винт")


def build_v38(wp):
    s = FST["v38"]
    _vz(wp, (s["r"], 0.0, s["z"]), s["d"], s["ln"], "Винт")


def build_b41(wp):
    s = FST["b41"]
    _vz(wp, (s["x"], s["y"], 0.0), s["d"], s["ln"], "Болт")


def build_p43(wp):
    """Штифт 4x36 (рукоятка — вал): вдоль X, z=160."""
    s = FST["p43"]
    z = s["z"][0]
    poly_extrude(wp, [(-s["xl"], -s["w"] / 2, z - s["w"] / 2), (s["xl"], -s["w"] / 2, z - s["w"] / 2),
                      (s["xl"], -s["w"] / 2, z + s["w"] / 2), (-s["xl"], -s["w"] / 2, z + s["w"] / 2)],
                 (0.0, 1.0, 0.0), s["w"], B_CREATE, name="Штифт")


def build_p44(wp):
    """Штифт 3x26 (поводок — вал): вдоль X, z=113..117."""
    s = FST["p44"]
    z0, z1 = s["z"]
    poly_extrude(wp, [(-s["xl"], -s["w"] / 2, z0), (s["xl"], -s["w"] / 2, z0),
                      (s["xl"], -s["w"] / 2, z1), (-s["xl"], -s["w"] / 2, z1)],
                 (0.0, 1.0, 0.0), s["w"], B_CREATE, name="Штифт")


def build_p45(wp):
    s = FST["p45"]
    a = math.radians(s["a0"])
    _vz(wp, (s["r"] * math.cos(a), s["r"] * math.sin(a), s["z"]), s["d"], s["ln"], "Штифт")


# ================================================================ реестр деталей
# Ориентация компонента — поворот вокруг оси Z: столбцы матрицы R — образы осей X, Y, Z детали.
def _rz(deg):
    a = math.radians(deg)
    return ((math.cos(a), -math.sin(a), 0.0), (math.sin(a), math.cos(a), 0.0), (0.0, 0.0, 1.0))


I = _rz(0.0)
RZ90 = _rz(90.0)          # ось X детали -> ось Y сборки
RZ180 = _rz(180.0)
RZ270 = _rz(270.0)        # ось X детали -> −Y сборки


def _circle_pts(r, z, n, a0=0.0):
    return [(r * math.cos(math.radians(a0 + 360.0 * i / n)), r * math.sin(math.radians(a0 + 360.0 * i / n)), z)
            for i in range(n)]


def _ellipse_pts(ax, ay, z, n):
    return [(ax * math.cos(2.0 * math.pi * i / n), ay * math.sin(2.0 * math.pi * i / n), z) for i in range(n)]


def _num(name, i, n):
    """Имя экземпляра: без номера, если экземпляр один."""
    return name if n == 1 else "%s (%02d)" % (name, i + 1)


class Det(object):
    """Деталь: поз., файл, наименование, обозначение, материал, плотность (кг/м³),
    начало координат, функция построения и список экземпляров (ориентация, положение,
    имя компонента)."""

    def __init__(self, pos, key, name, designation, material, rho, origin, builder, places, uid=None):
        self.pos = pos
        self.uid = uid or pos           # ключ детали в скрипте (поз., с буквой если файлов несколько)
        self.key = key
        self.name = name
        self.designation = designation
        self.material = material
        self.rho = rho
        self.origin = origin
        self.builder = builder
        self.places = places                # [(R, target, имя компонента)]
        self.fname = "IMRUV_p%s_%s.prt" % (pos, key)
        self.nxpart = None


def _pl(name, targets, R=I):
    n = len(targets)
    return [(R, t, _num(name, i, n)) for i, t in enumerate(targets)]


# материалы (как в спецификации отчёта) и плотности, кг/м³
_M_AK6 = "АК6 Т1 ГОСТ 4784-97"
_M_AMG6 = "АМг6М-2,0 ГОСТ 21631-2019"
_M_30 = "30ХГСА ГОСТ 4543-71"
_M_SPR = "60С2А-3-ХН ГОСТ 14963-78"
_M_ST45 = "Сталь 45 ГОСТ 1050-2013"
_M_BR = "БрАЖ9-4 ГОСТ 18175-78"
_M_SHH = "ШХ15 ГОСТ 5950-2000"
_R_AL, _R_STEEL, _R_BR, _R_SPR, _R_TPE = 2750.0, 7800.0, 7700.0, 7850.0, 1200.0

_YSPR = YAW["LUG_Y"] + YAW["HEAD_T"]

DETS = [
    # ---- детали
    Det("01", "Korpus", "Корпус 330", _D + ".001", _M_AMG6, 2640.0,
        (0.0, 0.0, HOUS["Z0"]), build_housing, _pl("Корпус 330", [(0.0, 0.0, HOUS["Z0"])])),
    Det("02", "Flanets", "Фланец", _D + ".002", _M_AK6, _R_AL,
        (0.0, 0.0, 0.0), build_flange, _pl("Фланец", [(0.0, 0.0, 0.0)])),
    Det("03", "Kryshka", "Крышка корпуса с бобышками упоров крена", _D + ".003", _M_AK6, _R_AL,
        (0.0, 0.0, COVER["Z0"]), build_cover, _pl("Крышка корпуса", [(0.0, 0.0, COVER["Z0"])])),
    Det("04", "Stakan", "Стакан пружин опорный", _D + ".004", _M_AK6, _R_AL,
        (0.0, 0.0, CUP["Z0"]), build_cup, _pl("Стакан пружин опорный", [(0.0, 0.0, CUP["Z0"])])),
    Det("05", "Vtulka", "Втулка направляющая плунжера", _D + ".005", _M_BR, _R_BR,
        (0.0, 0.0, BUSH["Z0"]), build_bush, _pl("Втулка направляющая", [(0.0, 0.0, BUSH["Z0"])])),
    Det("06", "Shponka", "Шпонка 4×4×16 ГОСТ 24071-97", _D + ".006", _M_ST45, 7820.0,
        (0.0, (KEY["R0"] + KEY["R1"]) / 2.0, KEY["Z0"]), build_key,
        _pl("Шпонка", [(0.0, (KEY["R0"] + KEY["R1"]) / 2.0, KEY["Z0"]),
                       (0.0, -(KEY["R0"] + KEY["R1"]) / 2.0, KEY["Z0"])])),
    Det("07", "Plunzher", "Плунжер 562 с пластиной 570 и площадками 1200", _D + ".007", _M_30, _R_STEEL,
        (0.0, 0.0, PLUN["Z0"]), build_plunger,
        _pl("Плунжер с пластиной и площадками", [(0.0, 0.0, PLUN["Z0"])])),
    Det("08", "Plita_540", "Плита приведения в действие 540", _D + ".008", _M_AK6, _R_AL,
        (0.0, 0.0, PLATE["Z0"]), build_plate540, _pl("Плита 540", [(0.0, 0.0, PLATE["Z0"])])),
    Det("09", "Koltso", "Кольцо беговое плиты 540", _D + ".009", _M_SHH, 7810.0,
        (0.0, 0.0, RING["Z"]), build_ring, _pl("Кольцо беговое", [(0.0, 0.0, RING["Z"])])),
    Det("10", "Pruzhina_paketa_osnovnaya", "Пружина пакета основная", _D + ".010", _M_SPR, _R_SPR,
        (0.0, 0.0, SPR_OUT["Z"]), lambda wp: build_pack_spring(wp, SPR_OUT),
        _pl("Пружина пакета основная", [(0.0, 0.0, SPR_OUT["Z"])])),
    Det("11", "Pruzhina_paketa_rezervnaya", "Пружина пакета резервная", _D + ".011", _M_SPR, _R_SPR,
        (0.0, 0.0, SPR_IN["Z"]), lambda wp: build_pack_spring(wp, SPR_IN),
        _pl("Пружина пакета резервная", [(0.0, 0.0, SPR_IN["Z"])])),
    Det("12", "Rama_kardana", "Рама кардана 610 с кронштейнами упоров тангажа", _D + ".012", _M_AK6, _R_AL,
        (0.0, 0.0, FRAME["Z0"]), build_frame, _pl("Рама кардана 610", [(0.0, 0.0, FRAME["Z0"])])),
    Det("14", "Korpus_opory", "Корпус опоры 520", _D + ".014", _M_30, _R_STEEL,
        (0.0, 0.0, H520["Z0"]), build_h520, _pl("Корпус опоры 520", [(0.0, 0.0, H520["Z0"])])),
    Det("15", "Val_320", "Вал 320 с упорами рыскания", _D + ".015", _M_30, _R_STEEL,
        (0.0, 0.0, SHAFT["Z0"]), build_shaft, _pl("Вал 320", [(0.0, 0.0, SHAFT["Z0"])])),
    Det("16", "Povodok", "Поводок рыскания", _D + ".016", _M_30, _R_STEEL,
        (0.0, 0.0, YAW["DOG_FL_Z"][0]), build_dog,
        _pl("Поводок", [(0.0, 0.0, YAW["DOG_FL_Z"][0])])),
    Det("17", "Stoyka", "Стойка пружин рыскания", _D + ".017", _M_AK6, _R_AL,
        (0.0, 0.0, YAW["FOOT_Z"][0]), build_stoyka,
        _pl("Стойка пружин", [(0.0, 0.0, YAW["FOOT_Z"][0])])),
    Det("18", "Pruzhina_ryskaniya", "Пружина рыскания (сжатия) 14×1,6, n=3,9, L=14", _D + ".018", _M_SPR, _R_SPR,
        (YAW["SPR_CX"], _YSPR, YAW["SPR_Z"]), build_yaw_spring,
        [(I, (YAW["SPR_CX"], _YSPR, YAW["SPR_Z"]), "Пружина рыскания против часовой (X плюс)"),
         (I, (-YAW["SPR_CX"], _YSPR, YAW["SPR_Z"]), "Пружина рыскания по часовой (X минус)")]),
    Det("24", "Rukoyatka", "Рукоятка 310 со стволом", _D + ".024", _M_AK6, _R_AL,
        (0.0, 0.0, GRIP["STEM_Z0"]), build_grip, _pl("Рукоятка", [(0.0, 0.0, GRIP["STEM_Z0"])])),
    Det("25", "Skoba", "Скоба общего шага (рычаг)", _D + ".025", _M_30, _R_STEEL,
        (0.0, BRK["OFF"], BRK["PL_Z0"]), build_skoba,
        _pl("Скоба общего шага", [(0.0, BRK["OFF"], BRK["PL_Z0"])])),
    Det("28", "Pruzhina_skoby", "Пружина скобы", _D + ".028", _M_SPR, _R_SPR,
        (GSPR["X"], GSPR["Y0"], GSPR["Z"]), build_grip_spring,
        _pl("Пружина скобы", [(GSPR["X"], GSPR["Y0"], GSPR["Z"])])),
    Det("29", "Podushechka", "Подушечка скобы", _D + ".029", "ТПЭ, 50 ед. Шор А", _R_TPE,
        (0.0, BRK["OFF"] + BRK["PL_T"], BRK["PL_Z1"] - BRK["PAD_L"] / 2 - 6.0), build_pad,
        _pl("Подушечка скобы",
            [(0.0, BRK["OFF"] + BRK["PL_T"], BRK["PL_Z1"] - BRK["PAD_L"] / 2 - 6.0)])),
    # ---- стандартные изделия (обозначение — в наименовании, как в спецификации отчёта)
    Det("30", "Podshipnik_608", "Подшипник 608 ГОСТ 8338-75", "", "", 7810.0,
        (FRIN["BRG_X"], 0.0, 95.0), build_bearing608,
        [(I, (FRIN["BRG_X"], 0.0, 95.0), "Подшипник 608 крен (X плюс)"),
         (RZ180, (-FRIN["BRG_X"], 0.0, 95.0), "Подшипник 608 крен (X минус)"),
         (RZ90, (0.0, FRIN["BRG_Y"], 95.0), "Подшипник 608 тангаж (Y плюс)"),
         (RZ270, (0.0, -FRIN["BRG_Y"], 95.0), "Подшипник 608 тангаж (Y минус)")]),
    Det("31", "Podshipnik_61904", "Подшипник 61904 ГОСТ 8338-75", "", "", 7810.0,
        (0.0, 0.0, SHAFT["Z0"]), build_bearing61904,
        [(I, (0.0, 0.0, SHAFT["Z0"]), "Подшипник 61904 нижний"),
         (I, (0.0, 0.0, 99.5), "Подшипник 61904 верхний")]),
    Det("32", "Vint_M8x1x20_upornyy", "Винт М8×1×20.45Н.ГОСТ 11074-93 (упорный, тангаж)", "", "", _R_SPR,
        (31.7, 0.0, FST["s32"]["z0"]), build_screw32,
        _pl("Винт упорный М8х1х20 тангаж", [(31.7, 0.0, FST["s32"]["z0"]), (-31.7, 0.0, FST["s32"]["z0"])])),
    Det("33", "Vint_M8x1x25_upornyy", "Винт М8×1×25.45Н.ГОСТ 11074-93 (упорный, крен)", "", "", _R_SPR,
        (FST["s33"]["xy"], FST["s33"]["xy"], FST["s33"]["z"]), build_screw33,
        _pl("Винт упорный М8х1х25 крен",
            [(sx * FST["s33"]["xy"], sy * FST["s33"]["xy"], FST["s33"]["z"])
             for sx in (1, -1) for sy in (1, -1)])),
    Det("36", "Vint_M4x10", "Винт М4×10.ГОСТ 11738-84", "", "", _R_SPR,
        (FST["v36"]["ax"], 0.0, FST["v36"]["z"]), build_v36,
        _pl("Винт М4х10", _ellipse_pts(FST["v36"]["ax"], FST["v36"]["ay"], FST["v36"]["z"], FST["v36"]["n"]))),
    Det("37", "Vint_M3x8", "Винт М3×8.ГОСТ 11738-84", "", "", _R_SPR,
        (FST["v37"]["r"] * math.cos(math.radians(FST["v37"]["a0"])),
         FST["v37"]["r"] * math.sin(math.radians(FST["v37"]["a0"])), FST["v37"]["z"]), build_v37,
        _pl("Винт М3х8", _circle_pts(FST["v37"]["r"], FST["v37"]["z"], FST["v37"]["n"], FST["v37"]["a0"]))),
    Det("38", "Vint_M2_5x8", "Винт М2,5×8.ГОСТ 11738-84", "", "", _R_SPR,
        (FST["v38"]["r"], 0.0, FST["v38"]["z"]), build_v38,
        _pl("Винт М2,5х8", _circle_pts(FST["v38"]["r"], FST["v38"]["z"], FST["v38"]["n"], FST["v38"]["a0"]))),
    Det("41", "Bolt_M6x16", "Болт М6×16.ГОСТ 7805-70", "", "", _R_SPR,
        (FST["b41"]["x"], FST["b41"]["y"], 0.0), build_b41,
        _pl("Болт М6х16", [(sx * FST["b41"]["x"], sy * FST["b41"]["y"], 0.0)
                           for sx in (1, -1) for sy in (1, -1)])),
    Det("43", "Shtift_4x36", "Штифт 4m6×36.ГОСТ 3128-70", "", "", _R_SPR,
        (0.0, 0.0, FST["p43"]["z"][0]), build_p43,
        _pl("Штифт 4х36", [(0.0, 0.0, z) for z in FST["p43"]["z"]])),
    Det("44", "Shtift_3x26", "Штифт 3m6×26.ГОСТ 3128-70", "", "", _R_SPR,
        (0.0, 0.0, FST["p44"]["z"][0]), build_p44,
        _pl("Штифт 3х26", [(0.0, 0.0, FST["p44"]["z"][0])])),
    Det("45", "Shtift_2x10", "Штифт 2m6×10.ГОСТ 3128-70", "", "", _R_SPR,
        (FST["p45"]["r"] * math.cos(math.radians(FST["p45"]["a0"])),
         FST["p45"]["r"] * math.sin(math.radians(FST["p45"]["a0"])), FST["p45"]["z"]), build_p45,
        _pl("Штифт 2х10", _circle_pts(FST["p45"]["r"], FST["p45"]["z"], FST["p45"]["n"], FST["p45"]["a0"]))),
    # ---- новые позиции (в спецификации отчёта от 07.12.2026 отсутствуют)
    Det("52", "Kronshteyn_pina", "Кронштейн пина рыскания (на корпусе опоры 520)", "", _M_AK6, _R_AL,
        (YAW["SPR_CX"], YAW["KRT_Y"][0], YAW["SPR_Z"]), build_pin_bracket,
        _pl("Кронштейн пина", [(sx * YAW["SPR_CX"], YAW["KRT_Y"][0], YAW["SPR_Z"]) for sx in (1, -1)])),
    Det("53", "Pin_plunzher", "Пин-плунжер рыскания с головкой", "", _M_30, _R_STEEL,
        (YAW["SPR_CX"], YAW["LUG_Y"], YAW["SPR_Z"]), build_pin,
        _pl("Пин-плунжер", [(sx * YAW["SPR_CX"], YAW["LUG_Y"], YAW["SPR_Z"]) for sx in (1, -1)])),
    Det("54", "Stakan_verkhnij", "Стакан верхний телескопический", "", _M_AK6, _R_AL,
        (0.0, 0.0, UCUP["Z0"]), build_upper_cup,
        _pl("Стакан верхний", [(0.0, 0.0, UCUP["Z0"])])),
]


# ================================================================ сборка
def set_part_attrs(part, designation, name, material):
    """Атрибуты детали. Материал — обычный атрибут «Материал»: зарезервированный заголовок
    MATERIAL NX принимает только для материала из библиотеки (прочее не сохраняет и
    помечает деталь признаком NX_MaterialMissingAssignments)."""
    for title, val in (("DB_PART_NO", designation), ("DB_PART_NAME", name), ("Материал", material)):
        if val:
            part.SetUserAttribute(title, -1, val, NXOpen.Update.Option.Now)


def set_density(wp, rho):
    """Плотность тел детали, кг/м³ (для массовых свойств)."""
    try:
        for b in wp.Bodies:
            b.Density = rho
    except Exception as e:
        log("  ! плотность не задана: %s" % str(e)[:100])


def mat_of(R):
    """Matrix3x3 по матрице поворота R (столбцы R — образы осей X, Y, Z детали)."""
    m = NXOpen.Matrix3x3()
    m.Xx, m.Xy, m.Xz = R[0][0], R[1][0], R[2][0]
    m.Yx, m.Yy, m.Yz = R[0][1], R[1][1], R[2][1]
    m.Zx, m.Zy, m.Zz = R[0][2], R[1][2], R[2][2]
    return m


def write_sostav(path):
    """Состав сборки (markdown): строка на позицию; если у позиции несколько файлов (поз. 18),
    они перечислены в одной строке."""
    lines = ["# Состав сборки ИМРУВ (деталировка)", "",
             "Сборка: `%s.prt`; детали — в той же папке (файлы `IMRUV_pNN_<имя>.prt`)." % ASSY_NAME,
             "Положение деталей совпадает со сводной моделью `IMRUV_node_NX.prt`. Сборка "
             "статическая, нейтральное положение: ограничения сборки — по граням деталей "
             "(посадки подшипников в гнёзда, касания торцов, расстояния числами, углы при "
             "нейтрали); пользовательских выражений и междетальных связей нет.", "",
             "| Поз. | Обозначение | Наименование | Кол-во | Файл детали | Материал |",
             "|---|---|---|---|---|---|"]
    done = []
    for d in DETS:
        if d.pos in done:
            continue
        done.append(d.pos)
        same = [x for x in DETS if x.pos == d.pos]
        lines.append("| %s | %s | %s | %d | %s | %s |" % (
            d.pos, d.designation or "—", d.name, sum(len(x.places) for x in same),
            ", ".join("`%s`" % x.fname for x in same), d.material or "—"))
    lines += ["", "Файлов деталей: %d (позиций %d); компонентов в сборке: %d." % (
        len(DETS), len(done), sum(len(d.places) for d in DETS)),
        "",
        "Гнёзда подшипников 608: тангажа — в корпусе 330 (поз. 1, бобышки Ø30×7,5 на внутренних стенках, "
        "расточка Ø22), крена — в раме 610 (поз. 12, бобышки Ø28×4 на стенках окна, расточка Ø22).",
        "",
        "Поз. 18 (пружина рыскания) — один файл детали на оба экземпляра: пружины одинаковы, "
        "установочная длина (нейтральное положение) — 14 мм.",
        "",
        "Узел рыскания: кронштейны пинов (поз. 52) крепятся лапами на фланец корпуса опоры 520 "
        "(поз. 14) и в сборке скреплены с ним — вместе с пинами (поз. 53), пружинами (поз. 18) "
        "и валом с упорами (поз. 15) они движутся как одно целое при тангаже и крене; пружины "
        "рыскания сжимаются и разжимаются только при вращении вала рукоятки (рыскании).",
        "",
        "Поз. 52–54 в спецификации отчёта от 07.12.2026 отсутствуют (кронштейн пина, пин-плунжер, "
        "верхний стакан) — номера присвоены здесь, их нужно внести в спецификацию.",
        "",
        "Отличия от спецификации отчёта:",
        "",
        "- поз. 13 (цапфа кардана, 4 шт.) отдельными деталями не выполнена: цапфы крена едины с плитой 540 "
        "(поз. 8), цапфы тангажа — с рамой 610 (поз. 12);",
        "- стойки и планки упоров тангажа едины с рамой 610 (поз. 12); упоры рыскания — с валом (поз. 15); "
        "площадки 1200 — с плунжером (поз. 7); кронштейны пинов рыскания (поз. 52) — на корпусе опоры 520 "
        "(поз. 14), не на раме 610;",
        "- поз. 18 — пружина сжатия 14×1,6, n = 3,9, L = 14 (в отчёте записаны 14×2,0, n = 4,6, L = 12 — "
        "устаревшие данные);",
        "- поз. 14–17: в модели поводок 16 — втулка Ø22×6 на шейке вала, стойка 17 — основание Ø44×3 на "
        "корпусе опоры 520, цапф на корпусе опоры нет (описания этих позиций в отчёте относятся к прежней "
        "схеме узла рыскания);",
        "- поз. 19–23, 26, 27, 34, 35, 39, 40, 42, 46–51 (датчики, платы, ось и втулки скобы, гайки, "
        "прочий крепёж, электронный блок) в 3D-модели не выполнены."]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


# ================================================================ сборка (ограничения)
# Сочленения механизма (п. 10.1 спецчасти: тангаж — рама 610 относительно корпуса, ось Y через O;
# крен — плита 540 с корпусом опоры 520 относительно рамы, ось X; рыскание — вал 320 относительно
# корпуса опоры, ось Z) собраны из классических ограничений сборки — как это сделал бы человек
# (типы «Шарнир» и «Ползун» решатель из журнала NX Open не принимает). Значения — числа,
# пользовательских выражений нет; сборка статична и удерживает нейтральное положение:
#   «Посадка» (Fit) цилиндров одного радиуса — оси совмещаются: наружное кольцо в гнезде,
#       цапфа или вал во внутреннем кольце;
#   «Касание» (Touch) и «Расстояние» (Distance) торцов — осевая фиксация;
#   «Касание» осей цилиндров — соосность при разных радиусах (пин в отверстии кронштейна);
#   «Угол» (Angle) плоскостей, содержащих ось вращения, — при нейтрали (0°).
# Кронштейны пинов рыскания (поз. 52) крепятся на фланце корпуса опоры 520 (поз. 14) и
# скреплены с ним: узел рыскания собран как одно целое.
# Неподвижные детали фиксируются каждая отдельной «Фиксацией».


def status_name(c):
    """Имя статуса ограничения по решателю."""
    SS = NXOpen.Positioning.Constraint.SolverStatus
    try:
        st = c.GetConstraintStatus()
    except Exception:
        return "?"
    for nm in dir(SS):
        if nm[:1].isupper() and st == getattr(SS, nm):
            return nm
    return str(st)


def face_type(f):
    v = f.SolidFaceType
    try:
        return int(getattr(v, "value", v))
    except Exception:
        return int(v)


def face_data(uf, f):
    """(точка, наружная нормаль) грани — UF только ЧИТАЕТ свойства поверхности."""
    res = uf.Modeling.AskFaceProps(f.Tag, [0.5, 0.5])
    p = res[0]
    n = res[5]
    ln = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) or 1.0
    return (p[0], p[1], p[2]), (n[0] / ln, n[1] / ln, n[2] / ln)


def solve_constraints(s, pos, cons):
    """Решить ограничения и применить к модели."""
    net = pos.EstablishNetwork()
    for c in cons:
        net.AddConstraint(c)
    net.Solve()
    net.ApplyToModel()
    pos.ClearNetwork()
    mark = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "kin")
    s.UpdateManager.DoUpdate(mark)


class FaceLookup(object):
    """Поиск граней детали по геометрии. Грани задаются в АБСОЛЮТНЫХ координатах сборки в
    нейтральном положении (направление оси или нормали и точка на оси или плоскости); в
    координаты детали они пересчитываются по положению её экземпляра. Имена граней не нужны."""

    def __init__(self, uf, comp, R, target):
        self.uf, self.comp, self.R, self.t = uf, comp, R, target
        if not comp.Prototype.IsFullyLoaded:
            comp.Prototype.LoadFully()
        self.bodies = list(comp.Prototype.Bodies)

    def _pt(self, p):
        q = [p[k] - self.t[k] for k in range(3)]
        return tuple(sum(self.R[i][k] * q[i] for i in range(3)) for k in range(3))

    def _vec(self, v):
        return tuple(sum(self.R[i][k] * v[i] for i in range(3)) for k in range(3))

    def _faces(self):
        for b in self.bodies:
            for f in b.GetFaces():
                yield f

    def _box(self, f):
        """Габарит грани в абсолютных координатах: ((min), (max))."""
        try:
            b = self.uf.ModlGeneral.AskBoundingBox(f.Tag)
            pts = [(b[0], b[1], b[2]), (b[3], b[1], b[2]), (b[0], b[4], b[2]), (b[0], b[1], b[5]),
                   (b[3], b[4], b[2]), (b[3], b[1], b[5]), (b[0], b[4], b[5]), (b[3], b[4], b[5])]
        except Exception:
            pts = [(v.X, v.Y, v.Z) for e in f.GetEdges() for v in e.GetVertices()]
        if not pts:
            return None
        ap = [tuple(sum(self.R[k][j] * p[j] for j in range(3)) + self.t[k] for k in range(3)) for p in pts]
        return (tuple(min(p[k] for p in ap) for k in range(3)), tuple(max(p[k] for p in ap) for k in range(3)))

    def cyl(self, radius, axis, pt, half):
        """Цилиндрическая грань радиуса radius с осью axis через точку pt, лежащая вдоль оси
        в пределах ±half от pt. Радиус определяется по точке на грани (UF даёт её в произвольном
        месте вдоль оси), протяжённость — по габариту грани: так из одинаковых граней (две цапфы,
        два гнезда) выбирается нужная."""
        ax, p0 = self._vec(axis), self._pt(pt)
        k = [i for i in range(3) if abs(axis[i]) > 0.5][0]
        best, best_len = None, 0.0
        for f in self._faces():
            if face_type(f) != 2:
                continue
            p, _n = face_data(self.uf, f)
            d = [p[i] - p0[i] for i in range(3)]
            dn = sum(d[i] * ax[i] for i in range(3))
            q = [d[i] - dn * ax[i] for i in range(3)]
            if abs(math.sqrt(sum(x * x for x in q)) - radius) >= 0.05:
                continue
            box = self._box(f)
            if box is None:
                continue
            ov = min(pt[k] + half, box[1][k]) - max(pt[k] - half, box[0][k])       # перекрытие по оси
            if ov > 0.01 and ov > best_len:
                best, best_len = f, ov
        return best

    def plane(self, normal, pt, tol=0.05):
        """Плоская грань с наружной нормалью normal, проходящая через точку pt."""
        n0, p0 = self._vec(normal), self._pt(pt)
        for f in self._faces():
            if face_type(f) != 1:
                continue
            p, n = face_data(self.uf, f)
            if sum(n[i] * n0[i] for i in range(3)) < 1.0 - 1e-3:
                continue
            if abs(sum(n[i] * (p[i] - p0[i]) for i in range(3))) < tol:
                return f
        return None

    def occ(self, f):
        return self.comp.FindOccurrence(f) if f is not None else None

    def occ_any(self):
        for f in self._faces():
            try:
                occ = self.comp.FindOccurrence(f)
            except Exception:
                occ = None
            if occ is not None:
                return occ
        return None


# ================================================================ кинематика сборки
# Углы звеньев ведутся СОБСТВЕННЫМИ выражениями угловых ограничений «Угол» (ugol_tangazh /
# ugol_kren / ugol_ryskanie, град, пределы ±22/±20/±15) в режиме перетаскивания: при
# перетаскивании рукоятки решатель сам записывает углы в выражения. Ведомые звенья идут
# «Расстоянием», выражение которого считается от углов (осадка плунжера — по геометрии
# площадок 1200, ход пина — по кромочному контакту головки с упором вала). Все выражения —
# на уровне СБОРКИ; файлы деталей остаются без пользовательских выражений. Тела пружин
# построены «как руками» (без междетальных связей) и при поворотах не сжимаются — их длина
# при текущих углах видна в выражениях dlina_pruzhiny_*.
EXPR_ANG = dict(pitch="ugol_tangazh", roll="ugol_kren", yaw="ugol_ryskanie")
EXPR_LEN = dict(out="dlina_pruzhiny_paketa_osn", inn="dlina_pruzhiny_paketa_rez",
                yplus="dlina_pruzhiny_ryskaniya_X_plus", yminus="dlina_pruzhiny_ryskaniya_X_minus")


def mx2(a, b):
    """max(a, b) в синтаксисе выражений NX (функции max там нет)."""
    return "((%s)+(%s)+abs((%s)-(%s)))/2" % (a, b, a, b)


def pad_ridge_points(n=12):
    """Точки линии пересечения профилей площадки (первая четверть): (t — вдоль радиуса, s — поперёк,
    g — глубина от вершины). Опора наклонённой плоскости кольца на площадку с уклонами (p, q)
    достигается на этой линии: d = max(p*t + q*s - g)."""
    out = []
    th_max = math.asin(PAD["LEN"] / 2 / RRAD)
    for i in range(1, n + 1):
        th = th_max * i / n
        g = RRAD * (1.0 - math.cos(th))
        out.append((RRAD * math.sin(th), math.sqrt(max(g * (2.0 * RTAN - g), 0.0)), g))
    return out


class Sborka(object):
    """Ограничения сборки по граням деталей (посадки, касания, расстояния, углы при
    нейтрали) — удерживают собранный узел в нейтральном положении. Значения — числа,
    пользовательских выражений и междетальных связей нет."""

    def __init__(self, s, asm, comps):
        self.s, self.asm, self.comps = s, asm, comps
        self.uf = NXOpen.UF.UFSession.GetUFSession()
        self.pos = asm.ComponentAssembly.Positioner
        self.CT = NXOpen.Positioning.Constraint.Type
        self.cons = []                 # [(имя, ограничение)]
        self.notes = []                # замечания (не найденная геометрия, пробы)
        self.failed = False            # статическая проверка не сошлась
        self._lk = {}
        self.angle = {}                # канал -> (имя выражения, ограничение «Угол»)
        self.signs = {}                # калибровка знаков углов и ходов

    # ------------------------------------------------------------ кинематика
    def ex(self, name, formula):
        return self.asm.Expressions.CreateExpression("Number", "%s = %s" % (name, formula))

    def named_angle(self, con, name):
        """Собственное выражение ограничения «Угол» получает осмысленное имя (значение — в градусах).
        Привязывать ограничение к отдельному выражению через SetExpression нельзя: размер становится
        «по формуле», и перетаскивание перестаёт поворачивать деталь."""
        try:
            self.asm.Expressions.Rename(con.Expression, name)
        except Exception as e:
            self.notes.append("угловое выражение осталось под именем %s: %s" % (con.Expression.Name, str(e)[:90]))
        return con.Expression.Name

    def set_angles(self, **vals):
        """Задать углы (град) выражениями: на время ограничения выходят из режима перетаскивания
        (в нём выражение заблокировано — решатель пишет в него угол)."""
        for key, v in vals.items():
            con = self.angle[key][1]
            con.ExpressionDriven = False
            con.Expression.Value = float(v)
        self.solve()

    def drag_mode(self, on=True):
        """Режим перетаскивания: решатель пишет углы в выражения при движении детали мышью."""
        for key in ("pitch", "roll", "yaw"):
            self.angle[key][1].ExpressionDriven = on
        self.solve()

    def calibrate(self):
        """Знаки: куда наклоняется рукоятка при угле > 0 и какой пин при этом поджимается."""
        shaft = self.lk("15").comp
        for key in ("yaw", "pitch", "roll"):
            con = self.angle[key][1]
            con.ExpressionDriven = False
            con.Expression.Value = 5.0
            self.solve()
            _o, m = shaft.GetPosition()
            if key == "yaw":
                y_c = YAW["SPR_CX"] * m.Xy + LUG_Y0 * m.Yy        # точка грани упора (x = 12) после поворота
                self.signs["yaw_pin_plus"] = y_c > LUG_Y0 + 1e-6
            elif key == "pitch":
                self.signs["pitch_tip_x"] = m.Zx > 0               # рукоятка (ось Z) наклоняется к +X
            else:
                self.signs["roll_tip_y"] = m.Zy > 0
            con.Expression.Value = 0.0
        self.solve()

    def make_movable(self, ang_pitch, ang_roll, ang_yaw, dist_plunger, dist_pin):
        """Слой кинематики на уровне сборки: именованные угловые выражения с пределами,
        осадка плунжера и ход пинов формулами от углов, режим перетаскивания, контрольные пробы.
        Тела пружин не параметричны («как руками») — их длина при углах видна в dlina_pruzhiny_*."""
        A = self.named_angle(ang_pitch, EXPR_ANG["pitch"])
        B = self.named_angle(ang_roll, EXPR_ANG["roll"])
        T = self.named_angle(ang_yaw, EXPR_ANG["yaw"])
        self.angle = dict(pitch=(A, ang_pitch), roll=(B, ang_roll), yaw=(T, ang_yaw))

        # ---- осадка плунжера. Нижняя плоскость кольца отстоит от O на h и наклонена с
        # направляющими косинусами (u, v, nz). Над площадкой, стоящей по направлению наклона
        # (радиус установки R), плоскость опускается на h*(1/nz-1) + R*p, где p — её уклон вдоль
        # радиуса площадки, q — поперёк. Верх площадки — пересечение профилей R11,87 (вдоль радиуса)
        # и R3,0 (поперёк): максимум опоры взят по точкам линии пересечения профилей.
        k45 = 1.0 / math.sqrt(2.0)
        self.ex("naklon_u", "cos(%s)*sin(%s)" % (B, A))
        self.ex("naklon_v", "sin(%s)" % B)
        self.ex("naklon_nz", "cos(%s)*cos(%s)" % (B, A))
        self.ex("uklon_radial", "%.10f*(abs(naklon_u)+abs(naklon_v))/naklon_nz" % k45)
        self.ex("uklon_poperech", "%.10f*abs(abs(naklon_u)-abs(naklon_v))/naklon_nz" % k45)
        pts = pad_ridge_points(12)
        for k in range(0, len(pts), 4):
            js = ["%.4f*uklon_radial%+.4f*uklon_poperech%+.4f" % (t, s, -g) for (t, s, g) in pts[k:k + 4]]
            self.ex("opora_%d" % (k // 4 + 1), mx2(mx2(js[0], js[1]), mx2(js[2], js[3])))
        a_rad = "%.4f*(sqrt(1+uklon_radial^2)-1)" % RRAD
        a_tan = "%.4f*(sqrt(1+uklon_poperech^2)-1)" % RTAN
        self.ex("opora_ploshchadki", mx2(mx2("opora_1", "opora_2"), mx2("opora_3", mx2(a_rad, a_tan))))
        self.ex("osadka_plunzhera", "%.4f*(1/naklon_nz-1)+%.4f*uklon_radial+opora_ploshchadki"
                % (H_CONTACT, R_PAD))
        self.ex("rasstoyanie_plunzhera", "%.4f+osadka_plunzhera" % PLUN_BASE)
        dist_plunger.SetExpression("rasstoyanie_plunzhera")

        # ---- ход пинов: упор вала давит на торец головки Ø12. Контакт кромочный: либо кромка
        # головки (x = 18) скользит по плоскости грани упора (y = 21/cos + 18*tg), либо наружное
        # ребро упора (x = 20,5; его орбита — y = 20,5*sin + 21*cos) идёт по торцу головки —
        # берётся большее: какая кромка первой коснётся торца. Ход — всегда к кронштейну.
        t = "abs(%s)" % T
        self.ex("khod_kromka_golovki", "%.4f*tan(%s)+%.4f*(1/cos(%s)-1)" % (PIN_CONTACT, t, LUG_Y0, t))
        self.ex("khod_rebro_upora", "%.4f*sin(%s)+%.4f*(cos(%s)-1)" % (LUG_X1, t, LUG_Y0, t))
        self.ex("khod_pina", mx2("khod_kromka_golovki", "khod_rebro_upora"))
        self.calibrate()
        cp, cm = (">", "<") if self.signs.get("yaw_pin_plus", True) else ("<", ">")
        self.ex("khod_pin_X_plus", "if (%s %s 0) (khod_pina) else (0)" % (T, cp))
        self.ex("khod_pin_X_minus", "if (%s %s 0) (khod_pina) else (0)" % (T, cm))
        self.ex("rasstoyanie_pin_X_plus", "%.4f-khod_pin_X_plus" % PIN_BASE)
        self.ex("rasstoyanie_pin_X_minus", "%.4f-khod_pin_X_minus" % PIN_BASE)
        dist_pin[1.0].SetExpression("rasstoyanie_pin_X_plus")
        dist_pin[-1.0].SetExpression("rasstoyanie_pin_X_minus")
        self.ex(EXPR_LEN["out"], "%.4f-osadka_plunzhera" % SPR_OUT["L"])
        self.ex(EXPR_LEN["inn"], "%.4f-osadka_plunzhera" % SPR_IN["L"])
        self.ex(EXPR_LEN["yplus"], "%.4f-khod_pin_X_plus" % YAW["SPR_L0"])
        self.ex(EXPR_LEN["yminus"], "%.4f-khod_pin_X_minus" % YAW["SPR_L0"])

        # ---- пределы отклонений (тангаж ±22°, крен ±20°, рыскание ±15°)
        for key, lim in (("pitch", LIM["pitch"]), ("roll", LIM["roll"]), ("yaw", LIM["yaw"])):
            con = self.angle[key][1]
            con.LowerLimitRightHandSide = "%g" % (-lim)
            con.UpperLimitRightHandSide = "%g" % lim
            con.LowerLimitEnabled = True
            con.UpperLimitEnabled = True
        log("  кинематика: углы %s / %s / %s с пределами ±%g/±%g/±%g°, осадка плунжера и ход пинов — "
            "формулами от углов" % (A, B, T, LIM["pitch"], LIM["roll"], LIM["yaw"]))

        self.kin_probe()
        self.drag_mode(True)
        log("  режим перетаскивания включён: рукоятку можно тянуть мышью (тангаж, крен, рыскание); "
            "тела пружин без междетальных связей — их длину при углах показывают dlina_pruzhiny_*")
        return self

    def kin_probe(self):
        """Контрольные пробы (углы задаются выражениями): по каждому каналу 10° — поворот звена
        вокруг своей оси через O (z = 95), осадка плунжера, ход пинов; возврат в нейтраль."""
        exf = self.asm.Expressions.FindObject
        plunger = self.lk("07").comp
        pin = (self.lk("53", 0).comp, self.lk("53", 1).comp)

        def org(c):
            return c.GetPosition()[0]

        def pin_loc(i):
            """Начало пина в координатах корпуса опоры (пины идут только вдоль своей оси):
            строки матрицы компонента — образы его локальных осей в мире."""
            o, m = self.lk("14").comp.GetPosition()
            p = org(pin[i])
            d = (p.X - o.X, p.Y - o.Y, p.Z - o.Z)
            return (m.Xx * d[0] + m.Xy * d[1] + m.Xz * d[2],
                    m.Yx * d[0] + m.Yy * d[1] + m.Yz * d[2],
                    m.Zx * d[0] + m.Zy * d[1] + m.Zz * d[2])

        z0 = org(plunger).Z
        p0 = (pin_loc(0), pin_loc(1))

        def rot_chk(uid, axis):
            """Фактический поворот звена вокруг оси (0 — X, 1 — Y, 2 — Z) через O и отклонение
            начала детали от положения при чистом повороте вокруг O."""
            o, m = self.lk(uid).comp.GetPosition()
            o0 = self.comps[(uid, 0)][2]
            v = (o0[0], o0[1], o0[2] - 95.0)
            if axis == 1:
                a = math.atan2(-m.Xz, m.Zz)
                r = (math.cos(a) * v[0] + math.sin(a) * v[2], v[1], -math.sin(a) * v[0] + math.cos(a) * v[2])
            elif axis == 0:
                a = math.atan2(m.Yz, m.Yy)
                r = (v[0], math.cos(a) * v[1] - math.sin(a) * v[2], math.sin(a) * v[1] + math.cos(a) * v[2])
            else:
                a = math.atan2(m.Xy, m.Xx)
                r = (math.cos(a) * v[0] - math.sin(a) * v[1], math.sin(a) * v[0] + math.cos(a) * v[1], v[2])
            dev = math.sqrt((o.X - r[0]) ** 2 + (o.Y - r[1]) ** 2 + (o.Z - (95.0 + r[2])) ** 2)
            return math.degrees(a), dev

        names = dict(pitch="тангаж", roll="крен", yaw="рыскание")
        for key, uid, axis in (("pitch", "12", 1), ("roll", "08", 0), ("yaw", "15", 2)):
            self.set_angles(**{key: 10.0})
            rot, dev = rot_chk(uid, axis)
            sag = exf("osadka_plunzhera").Value
            dz = z0 - org(plunger).Z
            kh = (exf("khod_pin_X_plus").Value, exf("khod_pin_X_minus").Value)
            dl = (tuple(a - b for a, b in zip(pin_loc(0), p0[0])),
                  tuple(a - b for a, b in zip(pin_loc(1), p0[1])))
            bad = []
            if abs(abs(rot) - 10.0) > 0.05 or dev > 0.05:
                bad.append("поворот звена")
            if key in ("pitch", "roll") and abs(dz - sag) > 0.05:
                bad.append("ход плунжера")
            if key == "yaw" and (abs(dl[0][0]) > 1e-4 or abs(dl[0][2]) > 1e-4 or abs(dl[0][1] - kh[0]) > 0.05
                                 or abs(dl[1][0]) > 1e-4 or abs(dl[1][2]) > 1e-4 or abs(dl[1][1] - kh[1]) > 0.05):
                bad.append("ход пинов")
            self.notes.append("проба: %s 10° — поворот %.2f° (ось через O: отклонение %.3f мм); плунжер %.3f "
                              "(формула %.3f); пины (в координатах корпуса опоры) %+.3f/%+.3f "
                              "(формула %.3f/%.3f)%s" % (
                                  names[key], rot, dev, dz, sag, dl[0][1], dl[1][1], kh[0], kh[1],
                                  (" — НЕ СХОДИТСЯ: " + ", ".join(bad)) if bad else ""))
            if bad:
                self.failed = True
            self.set_angles(**{key: 0.0})


    # ------------------------------------------------------------ компоненты
    def lk(self, uid, i=0):
        if (uid, i) not in self._lk:
            comp, R, target = self.comps[(uid, i)]
            self._lk[(uid, i)] = FaceLookup(self.uf, comp, R, target)
        return self._lk[(uid, i)]

    def count(self, uid):
        return sum(1 for (u, _i) in self.comps if u == uid)

    def group(self, *uids):
        return [self.lk(u, i) for u in uids for i in range(self.count(u))]

    # ------------------------------------------------------------ ограничения
    def _start(self, name, ctype):
        """Ограничение создаётся без имени (в дереве сборки — системные имена NX);
        name используется только в журнале построения."""
        c = self.pos.CreateConstraint(True)
        c.ConstraintType = ctype
        self.cons.append((name, c))
        return c

    def add(self, name, ctype, refs, value=None):
        """refs: [(грани детали, грань прототипа[, по оси геометрии])]; грань None — не найдена.
        Третий элемент (True — ссылаться на ось цилиндра) можно опускать."""
        found = [(r[0], r[1], r[2] if len(r) > 2 else None) for r in refs if r[1] is not None]
        if len(found) < 2:
            self.notes.append("«%s»: найдено геометрии %d из 2" % (name, len(found)))
        c = self._start(name, ctype)
        for (l, g, ax) in found:
            c.CreateConstraintReference(l.comp, l.occ(g), bool(ax), False)
        if value is not None:
            c.Expression.SetFormula("%.6g" % value)
        return c

    def fix(self, name, l):
        c = self._start(name, self.CT.Fix)
        c.CreateConstraintReference(l.comp, l.occ_any(), False, False)
        return c

    def bond(self, name, lks):
        c = self._start(name, self.CT.Bond)
        for l in lks:
            c.CreateConstraintReference(l.comp, l.occ_any(), False, False)
        return c

    def solve(self):
        solve_constraints(self.s, self.pos, [c for _n, c in self.cons])

    def unsolved(self):
        return [(nm, status_name(c)) for nm, c in self.cons if status_name(c) != "Solved"]

    def pname(self, uid, i=0):
        """Имя детали (с номером экземпляра) — для названия ограничения."""
        d = [x for x in DETS if x.uid == uid][0]
        return "%s (%d)" % (d.name, i + 1) if self.count(uid) > 1 else d.name

    def try_each(self, label, items):
        """Необязательные (дублирующие) ограничения, по одному: если с очередным что-то перестаёт
        решаться — оно откатывается и не добавляется. items: [(имя, тип, ссылки, значение)]."""
        dropped = []
        for name, ctype, refs, value in items:
            mark = self.s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "kin_extra")
            n0 = len(self.cons)
            self.add(name, ctype, refs, value)
            self.solve()
            bad = self.unsolved()
            if bad:
                self.s.UndoToMark(mark, None)
                self.s.DeleteUndoMark(mark, None)
                del self.cons[n0:]
                dropped.append("%s — %s" % (name, bad[0][1]))
            else:
                self.s.DeleteUndoMark(mark, None)
        if dropped:
            self.solve()
            self.notes.append("%s: решатель не принял — %s" % (label, "; ".join(dropped)))

    def report(self, tag):
        bad = self.unsolved()
        log("  %s: ограничений %d, решено %d" % (tag, len(self.cons), len(self.cons) - len(bad)))
        for nm, st in bad:
            log("    ! %s — %s" % (nm, st))

    # ------------------------------------------------------------ построение
    def build(self):
        """Схема: корпус (фиксация) -> подшипник 608 тангажа (посадка в гнезде + упор торца) ->
        цапфа рамы (посадка во внутреннем кольце) -> рама кардана -> подшипник 608 крена (посадка
        в гнезде рамы + упор) -> цапфа плиты -> плита с корпусом опоры -> подшипник 61904 (посадка
        в расточке + упор) -> вал с рукояткой. Углы звеньев — «Углы» при нейтрали (0°)."""
        CT = self.CT
        Y, X, Z = (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)
        housing, frame, plate, h520, shaft = self.lk("01"), self.lk("12"), self.lk("08"), self.lk("14"), self.lk("15")
        bush, plunger = self.lk("05"), self.lk("07")
        brg = {"Y+": self.lk("30", 2), "Y-": self.lk("30", 3), "X+": self.lk("30", 0), "X-": self.lk("30", 1)}
        brg6 = (self.lk("31", 0), self.lk("31", 1))

        # ---- неподвижные детали: своя «Фиксация» на каждую
        for uid in ("01", "02", "03", "04", "05", "06", "10", "11", "33", "36", "41"):
            for i in range(self.count(uid)):
                self.fix("Фиксация: %s" % self.pname(uid, i), self.lk(uid, i))

        # ---- жёсткие звенья (внутри звена детали скреплены)
        self.bond("Звено тангажа: рама кардана 610 с винтами упоров", self.group("12", "32"))
        self.bond("Звено крена: плита 540 с кольцом, корпусом опоры 520 и крепежом",
                  self.group("08", "09", "14", "17", "37", "38", "45"))
        self.bond("Кронштейны пинов рыскания (поз. 52) — на корпусе опоры 520 (поз. 14)",
                  [self.lk("52", 0), self.lk("52", 1), self.lk("14")])
        self.bond("Звено рыскания: вал 320 с рукояткой", self.group("15", "16", "24", "25", "28", "29", "43", "44"))
        self.bond("Плунжер с верхним стаканом", self.group("07", "54"))
        self.bond("Пин (X плюс) с пружиной", [self.lk("53", 0), self.lk("18", 0)])
        self.bond("Пин (X минус) с пружиной", [self.lk("53", 1), self.lk("18", 1)])

        # ---- тангаж: корпус -> подшипник 608 в гнезде корпуса -> цапфа рамы (ось Y через O)
        y_wall = HOUS["W"] / 2 - HOUS["WALL"]                 # внутренняя стенка корпуса (дно гнезда): y = 63
        y_out = FRIN["BRG_Y"] + BRG608["W"] / 2               # наружный торец подшипника: y = 62

        def pitch_side(sg, b, nm):
            return [
                ("Тангаж: подшипник 608 в гнезде корпуса (%s)" % nm, CT.Fit,
                 [(b, b.cyl(BRG608["OD"] / 2, Y, (0.0, sg * (y_wall - 4.0), 95.0), 4.0)),
                  (housing, housing.cyl(BRG608["OD"] / 2, Y, (0.0, sg * (y_wall - 4.0), 95.0), 4.0))], None),
                ("Тангаж: упор подшипника в дно гнезда (%s)" % nm, CT.Distance,
                 [(b, b.plane((0.0, sg, 0.0), (0.0, sg * y_out, 95.0))),
                  (housing, housing.plane((0.0, -sg, 0.0), (0.0, sg * y_wall, 95.0)))], y_wall - y_out),
                ("Тангаж: цапфа рамы в подшипнике 608 (%s)" % nm, CT.Fit,
                 [(frame, frame.cyl(FRIN["TRUN_D"] / 2, Y, (0.0, sg * 58.0, 95.0), 5.0)),
                  (b, b.cyl(BRG608["ID"] / 2, Y, (0.0, sg * 58.5, 95.0), 3.5))], None),
                ("Тангаж: стенка рамы упирается в подшипник (%s)" % nm, CT.Touch,
                 [(frame, frame.plane((0.0, sg, 0.0), (0.0, sg * FRAME["A"], 95.0))),
                  (b, b.plane((0.0, -sg, 0.0), (0.0, sg * (y_out - BRG608["W"]), 95.0)))], None)]

        # ---- крен: рама -> подшипник 608 в гнезде рамы -> цапфа плиты (ось X через O)
        x_bot = FRAME["WIN_X"] / 2 + 1.0                      # дно гнезда рамы: x = 48
        x_out = FRIN["BRG_X"] + BRG608["W"] / 2               # наружный торец подшипника: x = 47
        x_in = x_out - BRG608["W"]                            # внутренний торец подшипника: x = 40

        def roll_side(sg, b, nm):
            return [
                ("Крен: подшипник 608 в гнезде рамы (%s)" % nm, CT.Fit,
                 [(b, b.cyl(BRG608["OD"] / 2, X, (sg * FRIN["BRG_X"], 0.0, 95.0), 3.5)),
                  (frame, frame.cyl(BRG608["OD"] / 2, X, (sg * (x_bot - 2.5), 0.0, 95.0), 2.5))], None),
                ("Крен: упор подшипника в дно гнезда (%s)" % nm, CT.Distance,
                 [(b, b.plane((sg, 0.0, 0.0), (sg * x_out, 0.0, 95.0))),
                  (frame, frame.plane((-sg, 0.0, 0.0), (sg * x_bot, 0.0, 95.0)))], x_bot - x_out),
                ("Крен: цапфа плиты в подшипнике 608 (%s)" % nm, CT.Fit,
                 [(plate, plate.cyl(FRIN["TRUN_D"] / 2, X, (sg * 43.0, 0.0, 95.0), 4.0)),
                  (b, b.cyl(BRG608["ID"] / 2, X, (sg * FRIN["BRG_X"], 0.0, 95.0), 3.5))], None),
                ("Крен: зазор подшипника до выборки плиты (%s)" % nm, CT.Distance,
                 [(b, b.plane((-sg, 0.0, 0.0), (sg * x_in, 0.0, 95.0))),
                  (plate, plate.plane((sg, 0.0, 0.0), (sg * FRIN["POCK_X"], 0.0, 95.0)))], x_in - FRIN["POCK_X"])]

        # ---- рыскание: корпус опоры -> подшипник 61904 в расточке -> вал (ось Z)
        def yaw_seat(b, zb, nm, nm2):
            return [
                ("Рыскание: %s подшипник 61904 в расточке корпуса опоры" % nm, CT.Fit,
                 [(b, b.cyl(BRG61904["OD"] / 2, Z, (0.0, 0.0, zb), 4.5), None),
                  (h520, h520.cyl(H520["BORE"] / 2, Z, (0.0, 0.0, zb), 4.5), None)], None),
                ("Рыскание: вал в %s подшипнике 61904" % nm2, CT.Fit,
                 [(shaft, shaft.cyl(SHAFT["D"] / 2, Z, (0.0, 0.0, zb), 4.5), None),
                  (b, b.cyl(BRG61904["ID"] / 2, Z, (0.0, 0.0, zb), 4.5), None)], None)]

        zb0 = SHAFT["Z0"] + BRG61904["W"] / 2                 # середина нижнего подшипника: z = 86
        zb1 = 99.5 + BRG61904["W"] / 2                        # середина верхнего подшипника: z = 104
        first = (pitch_side(1.0, brg["Y+"], "Y плюс") + roll_side(1.0, brg["X+"], "X плюс")
                 + yaw_seat(brg6[0], zb0, "нижний", "нижнем")
                 + [("Рыскание: упор подшипника в дно расточки", CT.Distance,
                     [(brg6[0], brg6[0].plane((0.0, 0.0, -1.0), (0.0, 0.0, SHAFT["Z0"])), None),
                      (h520, h520.plane((0.0, 0.0, -1.0), (0.0, 0.0, H520["Z0"])), None)],
                     SHAFT["Z0"] - H520["Z0"]),
                    ("Рыскание: буртик вала на торце корпуса опоры", CT.Touch,
                     [(shaft, shaft.plane(Z, (0.0, 0.0, SHAFT["Z1"])), None),
                      (h520, h520.plane(Z, (0.0, 0.0, H520["Z1"])), None)], None)])
        for item in first:
            self.add(*item)
        # «Угол» — между плоскостями, СОДЕРЖАЩИМИ ось вращения (нормаль перпендикулярна оси):
        # пара плоскостей, перпендикулярных оси, угол поворота не измеряет (двугранный угол всегда 0).
        # Значение не задаётся: ограничение создаётся по измеренному углу (0° в нейтрали) и
        # удерживает нейтральное положение звена. Первая ссылка — неподвижная сторона сочленения.
        ang_pitch = self.add("Тангаж: угол поворота рамы", CT.Angle,
                             [(housing, housing.plane(Z, (0.0, 0.0, HOUS["Z1"]))),
                              (frame, frame.plane(Z, (0.0, 0.0, FRAME["Z1"])))])
        ang_roll = self.add("Крен: угол поворота плиты", CT.Angle,
                            [(frame, frame.plane(Z, (0.0, 0.0, FRAME["Z1"]))),
                             (plate, plate.plane(Z, (0.0, 0.0, PLATE["Z1"])))])
        ang_yaw = self.add("Рыскание: угол поворота вала", CT.Angle,
                           [(h520, h520.plane(Y, (0.0, FRIN["OUT_Y"] - FRIN["WALL"] - FRIN["SLOT_CLR"],
                                                 H520["FL_Z0"]))),
                            (shaft, shaft.plane(Y, (0.0, YAW["LUG_Y"], YAW["LUG_Z"][0])))])

        # ---- плунжер: ствол в направляющей втулке; положение вдоль Z — нейтраль
        self.add("Плунжер: ствол в направляющей втулке", CT.Fit,
                                [(plunger, plunger.cyl(PLUN["D"] / 2, Z, (0.0, 0.0, (PLUN["Z0"] + PLUN["Z_FL"]) / 2),
                                                       (PLUN["Z_FL"] - PLUN["Z0"]) / 2)),
                                 (bush, bush.cyl(BUSH["D_IN"] / 2, Z, (0.0, 0.0, (BUSH["Z0"] + BUSH["Z1"]) / 2),
                                                 (BUSH["Z1"] - BUSH["Z0"]) / 2))])
        dist_plunger = self.add("Плунжер: ход (осадка от углов наклона)", CT.Distance,
                                [(plunger, plunger.plane((0.0, 0.0, -1.0), (0.0, 0.0, PLUN["Z0"]))),
                                 (bush, bush.plane((0.0, 0.0, -1.0), (0.0, 0.0, BUSH["Z0"])))], PLUN_BASE)

        # ---- пины: стержень в отверстии кронштейна (оси цилиндров); ход вдоль Y — от угла рыскания
        dist_pin = {}
        for i, sg in ((0, 1.0), (1, -1.0)):
            pin, kre = self.lk("53", i), self.lk("52", i)
            px = sg * YAW["SPR_CX"]
            self.add("Пин (%s): стержень в отверстии кронштейна" % side(sg), CT.Touch,
                     [(pin, pin.cyl(YAW["PIN_D"] / 2, Y, (px, (YAW["LUG_Y"] + YAW["PIN_Y1"]) / 2, YAW["SPR_Z"]),
                                    (YAW["PIN_Y1"] - YAW["LUG_Y"]) / 2), True),
                      (kre, kre.cyl(YAW["HOLE_D"] / 2, Y, (px, sum(YAW["KRT_Y"]) / 2, YAW["SPR_Z"]),
                                    (YAW["KRT_Y"][1] - YAW["KRT_Y"][0]) / 2), True)])
            dist_pin[sg] = self.add("Пин (%s): ход от угла рыскания" % side(sg), CT.Distance,
                                    [(pin, pin.plane(Y, (px, YAW["LUG_Y"] + YAW["HEAD_T"], YAW["SPR_Z"]))),
                                     (kre, kre.plane((0.0, -1.0, 0.0), (px, YAW["KRT_Y"][0], YAW["SPR_Z"])))],
                                    PIN_BASE)
        self.solve()
        self.report("после создания ограничений")

        # ---- вторые подшипники каждой пары — те же посадки (дублирующие ограничения)
        self.try_each("Вторые подшипники", pitch_side(-1.0, brg["Y-"], "Y минус")
                      + roll_side(-1.0, brg["X-"], "X минус") + yaw_seat(brg6[1], zb1, "верхний", "верхнем"))
        self.report("после добавления вторых подшипников")

        # ---- осевая фиксация верхнего подшипника 61904 (зазор 0,5 до торца корпуса опоры).
        # Знак «Расстояния» между однонаправленными плоскостями подбирается по решению: если
        # подшипник съехал — формула меняется на противоположную; совсем не встаёт — ограничение
        # откатывается (подшипник остаётся без осевого упора, как раньше).
        z_want = zb1 - BRG61904["W"] / 2

        def bearing_z():
            return self.comps[("31", 1)][0].GetPosition()[0].Z

        mark = self.s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "kin_axial")
        n0 = len(self.cons)
        c_ax = self.add("Рыскание: упор верхнего подшипника в торец корпуса опоры", CT.Distance,
                        [(brg6[1], brg6[1].plane(Z, (0.0, 0.0, zb1 + BRG61904["W"] / 2))),
                         (h520, h520.plane(Z, (0.0, 0.0, H520["Z1"])))], -0.5)
        self.solve()
        if abs(bearing_z() - z_want) > 0.05:
            c_ax.Expression.SetFormula("0.5")
            self.solve()
        if abs(bearing_z() - z_want) > 0.05:
            self.s.UndoToMark(mark, None)
            self.s.DeleteUndoMark(mark, None)
            del self.cons[n0:]
            self.solve()
            self.notes.append("верхний 61904: осевая фиксация не встала, подшипник оставлен без упора")
        else:
            self.s.DeleteUndoMark(mark, None)
        self.report("после осевой фиксации верхнего подшипника")
        return self.make_movable(ang_pitch, ang_roll, ang_yaw, dist_plunger, dist_pin)

    def static_check(self):
        """Статическая проверка собранного узла: после решения ни одна деталь не ушла с места
        (положение и ориентация — как при добавлении в сборку), длины пружин — в журнал.
        Выражения: в файлах деталей их нет вовсе (только системные p<N> у размеров); в сборке
        допущены только кинематические (ugol_*, osadka_*, khod_*, rasstoyanie_*, dlina_*, opora_*)."""
        for (_uid, _i), (comp, R, target) in sorted(self.comps.items()):
            o, m = comp.GetPosition()
            dev = abs(o.X - target[0]) + abs(o.Y - target[1]) + abs(o.Z - target[2])
            m0 = mat_of(R)
            mdev = (abs(m.Xx - m0.Xx) + abs(m.Xy - m0.Xy) + abs(m.Xz - m0.Xz)
                    + abs(m.Yx - m0.Yx) + abs(m.Yy - m0.Yy) + abs(m.Yz - m0.Yz)
                    + abs(m.Zx - m0.Zx) + abs(m.Zy - m0.Zy) + abs(m.Zz - m0.Zz))
            if dev > 0.05 or mdev > 1e-3:
                self.notes.append("%s: сместилась при решении (сдвиг %.3f мм, поворот %.4f)" % (
                    comp.Name, dev, mdev))
                self.failed = True
        for uid, ln, axis in (("10", SPR_OUT["L"], 2), ("11", SPR_IN["L"], 2), ("18", YAW["SPR_L0"], 1)):
            d = [x for x in DETS if x.uid == uid][0]
            b = self.uf.ModlGeneral.AskBoundingBox(list(d.nxpart.Bodies)[0].Tag)
            log("  пружина поз. %s: габарит %.2f мм (номинал %.1f; та же геометрия, что в "
                "сводной модели — её проверяет ИМРУВ_проверка_сборки_NX.py)" % (
                    uid, b[axis + 3] - b[axis], ln))
        kin_pref = ("ugol_", "naklon_", "uklon_", "opora_", "osadka_", "rasstoyanie_", "khod_", "dlina_")
        named, checked = [], 0
        for d in DETS:                    # в файлах деталей выражений нет вовсе
            try:
                exprs = list(d.nxpart.Expressions)
            except Exception:
                continue
            checked += 1
            for e in exprs:
                if not (e.Name[:1] == "p" and e.Name[1:].isdigit()):
                    named.append("%s: %s" % (d.fname, e.Name))
        try:
            for e in list(self.asm.Expressions):     # сборка: только кинематика
                if not (e.Name[:1] == "p" and e.Name[1:].isdigit()) and not e.Name.startswith(kin_pref):
                    named.append("сборка: %s" % e.Name)
        except Exception:
            pass
        if checked == 0:
            self.notes.append("пользовательские выражения не проверены (коллекция не читается)")
        elif named:
            self.notes.append("пользовательские выражения (не должно быть): %s" % "; ".join(named[:10]))
            self.failed = True
        return self

    def summary(self):
        """Итог в журнал: решённость ограничений и замечания."""
        bad = self.unsolved()
        log("  ограничений %d, решено %d" % (len(self.cons), len(self.cons) - len(bad)))
        for nm, st in bad:
            log("    ! %s — %s" % (nm, st))
        for n in self.notes:
            log("    ! " + n)
        if self.failed:
            log("  ВНИМАНИЕ: статическая проверка не сошлась")
        return len(bad)


def side(sg):
    return "X плюс" if sg > 0 else "X минус"



def main():
    s = NXOpen.Session.GetSession()
    ap = os.path.join(OUT_DIR, ASSY_NAME + ".prt")
    # прежние файлы не удаляются заранее: каждый заменяется непосредственно перед записью нового
    # (если построение прервётся, не заменённые файлы останутся на месте)
    for fn in [d.fname for d in DETS] + [os.path.basename(ap)]:
        p = os.path.join(OUT_DIR, fn)
        if not os.path.exists(p):
            continue
        try:                              # файл открыт в NX — заменить не удастся
            fd = os.open(p, os.O_RDWR)
            os.close(fd)
        except Exception as e:
            raise RuntimeError("файл %s занят (закройте его в NX): %s" % (fn, e))
    # устаревшие файлы прежних версий скрипта (пружина рыскания была в двух файлах —
    # длины задавались междетальными выражениями, теперь один файл на оба экземпляра)
    for fn in ("IMRUV_p18_Pruzhina_ryskaniya_2.prt",):
        p = os.path.join(OUT_DIR, fn)
        if os.path.exists(p):
            try:
                os.remove(p)
                log("удалён устаревший файл %s" % fn)
            except Exception as e:
                raise RuntimeError("не удалось удалить %s (закройте его в NX): %s" % (fn, e))

    probe_sketch_mode(s)

    def replace(p, what):
        if os.path.exists(p):
            try:
                os.remove(p)
            except Exception as e:
                raise RuntimeError("не удалось заменить %s (закройте его в NX): %s" % (what, e))

    for d in DETS:
        p = os.path.join(OUT_DIR, d.fname)
        _OFS[0], _OFS[1], _OFS[2] = d.origin
        _CUR[0] = d.uid
        _LAST_PLUNGER[0] = _LAST_PLATE[0] = _LAST_SHAFT[0] = None
        _ACTIVE[0] = None
        log("деталь %s — %s (%s)" % (d.pos, d.name, d.fname))
        replace(p, "файл %s" % d.fname)
        wp = s.Parts.NewDisplay(p, NXOpen.Part.Units.Millimeters)
        d.nxpart = wp
        d.builder(wp)
        reset_wcs(wp)
        nhidden = hide_helpers(wp)
        if nhidden:
            log("  скрыто вспомогательных объектов: %d" % nhidden)
        set_density(wp, d.rho)
        set_part_attrs(wp, d.designation, d.name, d.material)
        wp.Save(NXOpen.BasePart.SaveComponents.TrueValue, NXOpen.BasePart.CloseAfterSave.FalseValue)
        log("  сохранена: признаков %d, тел %d" % (len(list(wp.Features)), len(list(wp.Bodies))))

    log("сборка %s.prt" % ASSY_NAME)
    replace(ap, "файл сборки")
    asm = s.Parts.NewDisplay(ap, NXOpen.Part.Units.Millimeters)
    comps = {}                    # (ключ детали, номер экземпляра) -> (компонент, ориентация, положение)
    ncomp = 0
    for d in DETS:
        for i, (R, target, iname) in enumerate(d.places):
            # «MODEL» — в чертёжных видах сборки остаются только тела деталей;
            # «Entire Part» выносил на чертежи все СК, плоскости и эскизы каждой детали
            res = asm.ComponentAssembly.AddComponent(d.nxpart, "MODEL", iname,
                                                     NXOpen.Point3d(*target), mat_of(R), -1)
            comp = res[0] if isinstance(res, (tuple, list)) else res
            comps[(d.uid, i)] = (comp, R, target)
            ncomp += 1
            if comp.Name != iname.upper():
                log("  ! имя компонента «%s» NX заменил на «%s»" % (iname, comp.Name))
    set_part_attrs(asm, ASSY_NO, "ИМРУВ. Узел механический. Сборка", "")
    reset_wcs(asm)
    hide_helpers(asm)

    # сборка: жёсткие группы, сочленения через подшипники; статическая проверка
    log("сборка: ограничения")
    sb = Sborka(s, asm, comps).build().static_check()
    nbad = sb.summary()
    asm.Save(NXOpen.BasePart.SaveComponents.TrueValue, NXOpen.BasePart.CloseAfterSave.FalseValue)
    write_sostav(os.path.join(OUT_DIR, "IMRUV_sostav_sborki.md"))
    log("сборка сохранена: файлов деталей %d, компонентов %d, ограничений %d" % (
        len(DETS), ncomp, len(sb.cons)))
    if nbad:
        log("ВНИМАНИЕ: не решено ограничений: %d" % nbad)
    elif sb.failed:
        log("ВНИМАНИЕ: статическая проверка не сошлась (см. замечания выше)")
    else:
        log("OK")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        log("ERROR")
        log(traceback.format_exc())
    finally:
        save_log()
