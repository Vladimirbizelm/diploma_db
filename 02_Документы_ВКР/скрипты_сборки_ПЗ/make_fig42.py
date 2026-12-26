# -*- coding: utf-8 -*-
# Рисунок 4.2 ПЗ — концептуальная визуализация кабины с ИМРУВ (ред. 24.12.2026):
# подушка 12° к линии пола, спинка 95° к подушке, S = 328 над полом,
# O = 506 над полом, площадка 411, верх рукоятки 704, подлокотник 521…550, глаз ~1020.
import math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon

FIGS = r"C:\диплом\Temp\pz_16_12\figs"
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

HS, T, BK = 328.0, math.radians(12), math.radians(95)
n = (-math.sin(T), math.cos(T))
b = (math.cos(T + BK), math.sin(T + BK))


def fl(X, Y):
    return (X * math.cos(T) - Y * math.sin(T), HS + Y * math.cos(T) + X * math.sin(T))


fig, (a1, a2) = plt.subplots(1, 2, figsize=(15.6, 7.6), gridspec_kw={"width_ratios": [1050, 1920]})
# ---------------- вид сверху ----------------
ax = a1
ax.add_patch(Rectangle((60, -620), 1300, 1240, fc="#f3f1ea", ec="#8c8c8c", lw=1.0))   # кабина
ax.add_patch(Rectangle((1310, -620), 24, 1240, fc="#3a3a3a", ec="#3a3a3a"))            # приборная доска
for z, name in ((417, "ПРАВЫЙ ПИЛОТ"), (-417, "ЛЕВЫЙ ПИЛОТ")):
    ax.add_patch(Rectangle((-170, z - 180), 530, 360, fc="#dfe7f1", ec="#5b6b7f", lw=1.0))
    ax.add_patch(Rectangle((-190, z - 180), 20, 360, fc="#6d7d90", ec="#5b6b7f"))
    ax.plot(0, z, "x", color="#1f3b63"); ax.text(-14, z + 28, "S", fontsize=8, color="#1f3b63")
    ax.text(-40, z, name, fontsize=7, color="#1f3b63", va="center")
ax.add_patch(Rectangle((250, -265), 1080, 530, fc="#e4e0d6", ec="#8c8c8c", lw=1.0))   # консоль + площадка
ax.plot([250, 1330], [0, 0], "--", color="#555", lw=0.7)
ax.text(860, 60, "центральная консоль", fontsize=7, ha="center")
for z, nm in ((260, "ИМРУВ-1"), (-260, "ИМРУВ-2")):
    ax.add_patch(Rectangle((260, z - 75), 160, 150, fc="#2e8b57", ec="#1e5c3a", lw=1.0))
    ax.plot(340, z, "o", mfc="w", mec="k", ms=5)
    ax.text(440 if z > 0 else 330, z + (0 if z > 0 else -92), nm, fontsize=8, ha="center", fontweight="bold", color="#1e5c3a")
ax.add_patch(Rectangle((560, -110), 420, 220, fc="none", ec="#555", ls="--", lw=0.8))
ax.text(770, 0, "зона между коленями\nполностью свободна", fontsize=6.5, ha="center", va="center", color="#333")
ax.annotate("", xy=(0, 700), xytext=(340, 700), arrowprops=dict(arrowstyle="<->", lw=0.8, color="#1f4e9a"))
ax.plot([340, 340], [-560, 560], "--", color="#1f4e9a", lw=0.7)
ax.plot([0, 0], [-560, 560], "--", color="#1f4e9a", lw=0.7)
ax.text(170, 715, "340 (вдоль подушки)", fontsize=8, ha="center", color="#1f4e9a")
ax.annotate("", xy=(340, 260), xytext=(340, 417), arrowprops=dict(arrowstyle="<->", lw=0.8, color="#b05a00"))
ax.text(430, 338, "B1 = 260", fontsize=7.5, color="#b05a00", va="center")
ax.set_xlim(-260, 790); ax.set_ylim(-660, 760); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Вид сверху (план кабины)", fontsize=10)

# ---------------- вид сбоку ----------------
ax = a2
ax.add_patch(Rectangle((-450, 0), 1900, 20, fc="#9a9a9a", ec="none"))                 # пол
ax.text(-440, -38, "пол кабины", fontsize=7)
S = (0.0, HS)
C1 = (S[0] + 530 * math.cos(T), S[1] + 530 * math.sin(T))
ax.add_patch(Polygon([S, C1, (C1[0] - 80 * n[0], C1[1] - 80 * n[1]), (S[0] - 80 * n[0], S[1] - 80 * n[1])],
                     closed=True, fc="#c9d6e4", ec="#34495e", lw=1.0))
B1 = (S[0] + 630 * b[0], S[1] + 630 * b[1])
f = (math.cos(T + BK - math.pi / 2), math.sin(T + BK - math.pi / 2))
ax.add_patch(Polygon([S, B1, (B1[0] + 60 * f[0], B1[1] + 60 * f[1]), (S[0] + 60 * f[0], S[1] + 60 * f[1])],
                     closed=True, fc="#c9d6e4", ec="#34495e", lw=1.0))
ax.plot(0, HS, "o", ms=4, color="#1f3b63"); ax.text(-42, HS - 6, "S", fontsize=9, color="#1f3b63", fontweight="bold")
ax.text(150, 318, "подушка: 12° к линии пола", fontsize=7, rotation=12, color="#34495e")
ax.text(B1[0] - 252, B1[1] - 152, "спинка: 95° к подушке", fontsize=7, rotation=73, color="#34495e")
ax.add_patch(Rectangle((530, 0), 800, 380, fc="#e4e0d6", ec="#8c8c8c", lw=1.0))        # консоль
ax.text(930, 150, "центральная\nконсоль", fontsize=7, ha="center")
ax.plot([1330, 1330], [380, 900], color="#3a3a3a", lw=3)
ax.text(1345, 740, "приборная доска\n(нижний срез 700)", fontsize=7, va="center")
ax.add_patch(Rectangle((245, 411 - 8), 285, 8, fc="none", ec="#555", ls="--", lw=0.9))
ax.add_patch(Rectangle((230, 411), 160, 10, fc="#bbbbbb", ec="#444", lw=0.8))         # фланец
ax.add_patch(Rectangle((235, 421), 150, 147, fc="#2e8b57", ec="#1e5c3a", lw=1.0))      # корпус
O = fl(340, 110)
ax.plot([O[0]], [O[1]], "o", ms=4, mfc="w", mec="k")
ax.text(O[0] + 14, O[1] - 4, "O", fontsize=9, fontweight="bold")
hx = math.radians(12); axv, ayv = -math.sin(hx), math.cos(hx); px, py = math.cos(hx), math.sin(hx)
ax.plot([O[0] + axv * 62, O[0] + axv * 85.5], [O[1] + ayv * 62, O[1] + ayv * 85.5], color="#333", lw=2)
ax.add_patch(Polygon([(O[0] + axv * 85.5 + px * 18, O[1] + ayv * 85.5 + py * 18),
                      (O[0] + axv * 181.5 + px * 18, O[1] + ayv * 181.5 + py * 18),
                      (O[0] + axv * 181.5 - px * 18, O[1] + ayv * 181.5 - py * 18),
                      (O[0] + axv * 85.5 - px * 18, O[1] + ayv * 85.5 - py * 18)],
                     closed=True, fc="#444", ec="#222"))
top = (O[0] + axv * 197.5, O[1] + ayv * 197.5)
ax.text(O[0] + 40, top[1] + 8, "верх рукоятки 704", fontsize=7)
ax.text(O[0] + 98, O[1] - 40, "ИМРУВ\n(высота 292,5 мм)", fontsize=7.5, fontweight="bold", color="#1e5c3a")
SH, EL, HA = fl(-2, 561), fl(86, 245), fl(340, 220)
ax.plot([SH[0], EL[0], HA[0]], [SH[1], EL[1], HA[1]], color="#d98c4a", lw=3, solid_capstyle="round")
for q, name, dx, dy in ((SH, "плечевой сустав", -232, 30), (EL, "локоть", 14, 24), (HA, "центр хвата (614)", 24, 18)):
    ax.plot(q[0], q[1], "o", ms=5, color="#b05a00")
    ax.text(q[0] + dx, q[1] + dy, name, fontsize=7, color="#b05a00")
ax.plot([EL[0] - 90, EL[0] + 80], [535, 535], color="#8a5a2b", lw=4)
ax.text(EL[0] - 90, 452, "подлокотник\n521…550", fontsize=7, color="#5a3a1b")
for R in (401, 522):
    th = [math.radians(a) for a in range(-60, 6, 2)]
    ax.plot([SH[0] + R * math.cos(t) for t in th], [SH[1] + R * math.sin(t) for t in th], ":", color="#888", lw=0.8)
ax.text(SH[0] + 420, SH[1] - 92, "зона досягаемости\nR = 401…522 мм", fontsize=7, color="#555")
EYE = fl(50 - 780 * math.sin(math.radians(17)), 780 * math.cos(math.radians(17)))
ax.plot(EYE[0], EYE[1], "o", ms=5, color="k")
ax.text(EYE[0] - 44, EYE[1] + 26, "глаз (~1020)", fontsize=7.5)
ax.plot([EYE[0], 1330], [EYE[1], 700], "--", color="#777", lw=0.8)
ax.text(700, 790, "луч зрения к нижнему срезу доски —\nна 194 мм выше верха рукоятки", fontsize=7, color="#555")
for h, name, x0, x1, xt in ((HS, "S = 328", -120, 0, -150), (O[1], "O = 506", 120, O[0] - 82, 86),
                            (411, "площадка 411", 190, 245, 150), (380, "380", 470, 530, 448)):
    ax.plot([x0, x1], [h, h], "--", color="#777", lw=0.6)
    ax.annotate("", xy=(x0, 0), xytext=(x0, h), arrowprops=dict(arrowstyle="<->", lw=0.7, color="#777"))
    ax.text(xt, h / 2, name, fontsize=7, rotation=90, va="center", ha="center", color="#333")
ax.plot([0, O[0] - 110 * n[0]], [HS, O[1] - 110 * n[1]], color="#1f4e9a", lw=1.0)
ax.plot([O[0] - 110 * n[0], O[0]], [O[1] - 110 * n[1], O[1]], color="#b05a00", lw=1.0)
ax.text(-6, 446, "L = 340", fontsize=7.5, color="#1f4e9a")
ax.text(318, 440, "H1 = 110", fontsize=7.5, rotation=78, color="#b05a00")
ax.set_xlim(-520, 1560); ax.set_ylim(-70, 1090); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Вид сбоку (правое рабочее место): кресло — подушка 12° к полу, спинка 95° к подушке", fontsize=10)

fig.suptitle("Ка-226Т с ИМРУВ: боковое размещение на монтажной площадке заднего торца консоли "
             "(сайдстик-схема, управление левой рукой правого пилота)", fontsize=11, fontweight="bold", x=0.5)
fig.tight_layout(rect=(0, 0, 1, 0.96))
fig.savefig(os.path.join(FIGS, "fig_025_01.png"), dpi=100)
print("FIG42 OK")
