# -*- coding: utf-8 -*-
"""
ИМРУВ — починка готовых моделей для чертежей (Siemens NX 2412, Python-журнал).

Устраняет обе причины «нечитаемых» чертёжных видов (тела не выглядят телами,
листы затканы триадами X/Y/Z и каркасом):
  1) в каждой детали скрываются вспомогательные объекты — координатные системы
     (триады X/Y/Z, создаются по одной на эскиз в резервном режиме построения),
     фиксированные плоскости эскизов и точки. Скрытие действует только на
     отображение: тела, эскизы и деревья признаков не меняются;
  2) в сборке каждый компонент переводится с набора ссылок «Entire Part»
     (в вид попадает всё содержимое детали) на «MODEL» — в чертёжных видах
     остаются только тела.

Запуск: положить этот журнал в папку с файлами деталей (IMRUV_pNN_*.prt) и
сборкой (IMRUV_uzel_sborka.prt), закрыть эти файлы в NX и выполнить:
  Файл -> Выполнить -> Выполнить журнал... (выбрать этот файл)
либо указать папку в переменной FOLDER ниже и запускать откуда угодно.

Журнал пересохраняет обработанные файлы; отчёт — IMRUV_fix_drawings.log.
Повторный запуск безопасен (изменений уже не будет).
"""
import glob
import os

import NXOpen

# FOLDER = r"C:\...\04_3D_модели\ИМРУВ_NX_детали_и_сборка"   # <- укажите папку, если журнал лежит не рядом с деталями
FOLDER = None

LOG = []


def log(msg):
    LOG.append(str(msg))
    try:
        print(msg)
    except Exception:
        pass


def save_log():
    folder = FOLDER
    if folder is None:
        try:
            folder = os.path.dirname(os.path.abspath(__file__))
        except NameError:
            return
    try:
        with open(os.path.join(folder, "IMRUV_fix_drawings.log"), "w", encoding="utf-8") as f:
            f.write("\n".join(LOG) + "\n")
    except Exception:
        pass


def hide_helpers(wp):
    """Скрыть СК, фиксированные плоскости и точки; вернуть число скрытых объектов."""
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


def all_components(root):
    """Все компоненты сборки (рекурсивно)."""
    stack = list(root.GetChildren())
    while stack:
        c = stack.pop()
        yield c
        try:
            stack.extend(c.GetChildren())
        except Exception:
            pass


def change_refset(comp, refset):
    """Перевести компонент на набор ссылок; вернуть True при успехе."""
    try:
        comp.ChangeReferenceSet(refset)      # стандартный API NXOpen (NX 2007+)
        return True
    except AttributeError:
        for name in ("SetReferenceSet", "SetReferenceSetByName"):
            if hasattr(comp, name):
                try:
                    getattr(comp, name)(refset)
                    return True
                except Exception:
                    pass
        return False
    except Exception:
        return False


def main():
    s = NXOpen.Session.GetSession()
    folder = FOLDER
    if folder is None:
        try:
            folder = os.path.dirname(os.path.abspath(__file__))
        except NameError:
            raise RuntimeError("задайте папку с деталями в переменной FOLDER в начале журнала")
    log("папка: %s" % folder)

    # сборка — первой: при её открытии загрузятся все детали-компоненты
    assy = os.path.join(folder, "IMRUV_uzel_sborka.prt")
    done = set()          # уже пересохранённые файлы деталей (через сборку)

    if os.path.exists(assy):
        s.Parts.CloseAll(NXOpen.BasePart.CloseModified.CloseModified, None)
        log("сборка: %s" % os.path.basename(assy))
        p, st = s.Parts.OpenBaseDisplay(assy)
        root = p.ComponentAssembly.RootComponent
        ncomp = nref = 0
        for c in all_components(root):
            ncomp += 1
            try:
                proto = c.Prototype            # файл детали за компонентом
                nh = hide_helpers(proto)
                if nh:
                    log("  %s: скрыто вспомогательных объектов %d" % (c.Name, nh))
            except Exception as e:
                log("  ! %s: не удалось очистить деталь (%s)" % (c.Name, str(e)[:80]))
            if change_refset(c, "MODEL"):
                nref += 1
            else:
                log("  ! %s: не удалось сменить набор ссылок — смените вручную "
                    "(ПКМ по компоненту -> Набор ссылок -> MODEL)" % c.Name)
        hide_helpers(p)
        log("компонентов %d, переведено на «MODEL» %d" % (ncomp, nref))
        p.Save(NXOpen.BasePart.SaveComponents.TrueValue,
               NXOpen.BasePart.CloseAfterSave.FalseValue)      # сохранит и все детали
        log("сборка и детали сохранены")
        try:
            for c in all_components(root):
                proto = c.Prototype
                if getattr(proto, "FullPath", None):
                    done.add(os.path.normcase(proto.FullPath))
        except Exception:
            pass

    # остальные файлы деталей (не вошедшие в сборку) и сводная модель
    rest = [os.path.join(folder, "IMRUV_uzel_sborka.prt")]
    for pat in ("IMRUV_p*.prt", "IMRUV_node*.prt"):
        rest.extend(glob.glob(os.path.join(folder, pat)))
    for path in sorted(set(rest)):
        if os.path.normcase(path) in done or not os.path.exists(path):
            continue
        s.Parts.CloseAll(NXOpen.BasePart.CloseModified.CloseModified, None)
        log("файл: %s" % os.path.basename(path))
        p, st = s.Parts.OpenBaseDisplay(path)
        nh = hide_helpers(p)
        if nh:
            log("  скрыто вспомогательных объектов %d" % nh)
        else:
            log("  скрывать нечего")
        # если файл сам оказался сборкой — компоненты тоже переводим на MODEL
        try:
            root = p.ComponentAssembly.RootComponent
            comps = list(all_components(root)) if root else []
        except Exception:
            comps = []
        for c in comps:
            hide_helpers(c.Prototype)
            change_refset(c, "MODEL")
        if comps:
            log("  компонентов %d переведено на «MODEL»" % len(comps))
        p.Save(NXOpen.BasePart.SaveComponents.TrueValue,
               NXOpen.BasePart.CloseAfterSave.FalseValue)
        log("  сохранён")

    s.Parts.CloseAll(NXOpen.BasePart.CloseModified.CloseModified, None)
    log("ГОТОВО. Дальше в чертежах: у каждого вида (ПКМ -> Параметры) проверьте "
        "«Набор ссылок» = MODEL, «Невидимые линии» = Невидимые, сглаженные кромки — выкл.")


if __name__ == "__main__":
    try:
        main()
        log("OK")
    except Exception:
        import traceback
        log("ERROR")
        log(traceback.format_exc())
    finally:
        save_log()
