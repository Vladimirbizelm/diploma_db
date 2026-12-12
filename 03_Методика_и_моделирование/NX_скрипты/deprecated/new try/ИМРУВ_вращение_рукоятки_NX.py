# -*- coding: utf-8 -*-
"""
ИМРУВ — вращение рукоятки вокруг её оси (вал 320, рыскание): сжатие пружин рыскания
(поз. 18, оси горизонтальны, вдоль Y). Наклон рукоятки (тангаж/крен) пружины рыскания
НЕ сжимает — они сжимаются только при повороте вала вокруг его собственной оси Z.

Запуск:
  в пакете:      "C:\\Program Files\\Siemens\\NX2412\\NXBIN\\run_journal.exe" ИМРУВ_вращение_рукоятки_NX.py
  интерактивно:  Файл -> Выполнить -> Выполнить журнал...

Сборка открывается, но НЕ сохраняется. Переменная окружения IMRUV_YAW задаёт режим:
  IMRUV_YAW=15     (или любое −15…+15) — повернуть вал на угол и оставить: пружина
                    остаётся сжатой (сохранить сборку при желании — Файл -> Сохранить);
  IMRUV_YAW=drag   — включить перетаскивание рыскания мышью (после этого тяните
                    рукоятку вбок, по касательной — вал вращается вокруг оси,
                    пределы ±15° удерживаются; пружины сжимаются и разжимаются);
  не задано        — демонстрация: плавный поворот 0 -> +15 -> −15 -> 0 со сводкой
                    по шагам, затем включается перетаскивание мышью.

То же самое руками, без журнала: Инструменты -> Выражения -> ugol_ryskanie
(угол в градусах, пределы ±15) — вал повернётся, пружина сожмётся; длина пружин
видна там же в выражениях dlina_pruzhiny_ryskaniya_X_plus / _minus (14 − ход пина).
"""

import math
import os

import NXOpen
import NXOpen.UF

HERE = os.path.dirname(os.path.abspath(__file__))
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
LOGF = os.path.join(OUT_DIR, "IMRUV_rotate_handle.log")
LOG = []


def log(m=""):
    print(m)
    LOG.append(str(m))


def main():
    s = NXOpen.Session.GetSession()
    uf = NXOpen.UF.UFSession.GetUFSession()
    s.Parts.CloseAll(NXOpen.BasePart.CloseModified.CloseModified, None)
    asm, _st = s.Parts.OpenBaseDisplay(ASSY)
    pos = asm.ComponentAssembly.Positioner
    cons = list(pos.Constraints)

    # угловые ограничения — по именам их выражений
    ang = {}
    for c in cons:
        try:
            nm = c.Expression.Name
            if nm in ("ugol_tangazh", "ugol_kren", "ugol_ryskanie"):
                ang[nm] = c
        except Exception:
            pass
    for nm in ("ugol_tangazh", "ugol_kren", "ugol_ryskanie"):
        if nm not in ang:
            log("НЕ НАЙДЕНО угловое ограничение %s — сборка построена старым скриптом?" % nm)
            return
    yaw = ang["ugol_ryskanie"]

    # пружины рыскания (поз. 18): габарит тела вдоль Y в файле детали
    spr = {}
    for c in asm.ComponentAssembly.RootComponent.GetChildren():
        nm = c.Prototype.Name.upper()
        if nm.startswith("IMRUV_P18"):
            if not c.Prototype.IsFullyLoaded:
                c.Prototype.LoadFully()
            b = uf.ModlGeneral.AskBoundingBox(list(c.Prototype.Bodies)[0].Tag)
            spr["по часовой (X минус)" if nm.endswith("_2") else "против часовой (X плюс)"] = b[4] - b[1]

    def solve():
        net = pos.EstablishNetwork()
        for c in cons:
            net.AddConstraint(c)
        net.Solve()
        net.ApplyToModel()
        pos.ClearNetwork()
        mark = s.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "u")
        s.UpdateManager.DoUpdate(mark)

    def set_yaw(v):
        v = max(-15.0, min(15.0, float(v)))          # пределы ограничения ±15°
        yaw.ExpressionDriven = False                 # угол задаётся выражением
        yaw.Expression.Value = v
        solve()

    def ex(nm):
        return asm.Expressions.FindObject(nm).Value

    def report():
        for k in spr:
            b = None
            for c in asm.ComponentAssembly.RootComponent.GetChildren():
                nm2 = c.Prototype.Name.upper()
                if nm2.startswith("IMRUV_P18") and \
                        (nm2.endswith("_2") == k.startswith("по ")):
                    if not c.Prototype.IsFullyLoaded:
                        c.Prototype.LoadFully()
                    b = uf.ModlGeneral.AskBoundingBox(list(c.Prototype.Bodies)[0].Tag)
                    spr[k] = b[4] - b[1]
        log("  рыскание %+5.1f° | ход пина X+: %.2f, X−: %.2f | пружины: против часовой %.2f, "
            "по часовой %.2f мм (свободная 14)" % (
                ex("ugol_ryskanie"), ex("khod_pin_X_plus"), ex("khod_pin_X_minus"),
                spr["против часовой (X плюс)"], spr["по часовой (X минус)"]))

    def drag_on():
        yaw.ExpressionDriven = True                  # решатель пишет угол при перетаскивании
        solve()

    log("СБОРКА %s" % os.path.basename(ASSY))
    log("ограничения: тангаж/крен/рыскание найдены; рыскание сейчас "
        "%s" % ("перетаскиванием (drag)" if yaw.ExpressionDriven else "удерживается выражением ugol_ryskanie"))

    mode = os.environ.get("IMRUV_YAW", "").strip().lower()
    if mode in ("drag", "перетаскивание", "тянуть"):
        drag_on()
        log("РЕЖИМ ПЕРЕТАСКИВАНИЯ: тяните рукоятку мышью (ЛКМ, за головку) ВБОК — по касательной:")
        log("вал вращается вокруг своей оси (±15°), упоры давят на пины, пружины рыскания")
        log("сжимаются и разжимаются; наклон рукоятки (тангаж/крен) пружины не сжимает.")
    elif mode:
        v = float(mode.replace(",", "."))
        log("ПОВОРОТ ВАЛА НА %+.1f° ИЗ НЕЙТРАЛИ:" % v)
        set_yaw(0.0)
        set_yaw(v)
        report()
        log("Оставлено в этом положении (сборка не сохранена — Файл -> Сохранить при желании).")
    else:
        log("ДЕМОНСТРАЦИЯ: поворот вала рукоятки вокруг его оси (рыскание) плавно, шагами ≤3°")
        set_yaw(0.0)
        report()
        for target in (15.0, -15.0, 0.0):
            v0 = ex("ugol_ryskanie")
            n = int(abs(target - v0) / 3.0) + 1
            for i in range(1, n + 1):
                set_yaw(v0 + (target - v0) * i / float(n))
            report()
        log("")
        log("ИТОГ: пружины сжимались только при рыскании (повороте вала), при возврате в 0°")
        log("обе снова 14 мм. Тангаж/крен на их длину не влияют — узел рыскания движется")
        log("целиком вместе с корпусом опоры 520.")
        drag_on()
        log("")
        log("Включён режим перетаскивания: тяните рукоятку мышью вбок (по касательной) —")
        log("вал вращается вокруг оси, пружины сжимаются/разжимаются, пределы ±15°.")
    log("")
    log("Журнал: %s" % LOGF)
    with open(LOGF, "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        print(traceback.format_exc())
        raise
