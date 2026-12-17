# -*- coding: utf-8 -*-
"""Изометрическая кинематическая схема ИМРУВ (наглядная, геометрически точная):
O = (0, 0, 0) — точка пересечения всех трёх осей.
1 — корпус (основание); 2 — внешняя рама (тангаж, ось Y ±22°);
3 — внутренняя рама (крен, ось X ±20°); 4 — вал с рукояткой (рыскание, ось Z ±15°);
5 — скоба общего шага (±12 мм). W = 6n − 5p5 = 4."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

NAVY = "#1F3B63"; ACC = "#2E74B5"; GREY = "#6B7785"; DARK = "#1A1A1A"
RED = "#C0504D"; ORANGE = "#D9822B"

fig = plt.figure(figsize=(10.5, 7.6))
ax = fig.add_subplot(111, projection="3d")
ax.set_proj_type("ortho")
ax.view_init(elev=22, azim=-48)


def box(cx, cy, cz, dx, dy, dz, fc, ec=NAVY, alpha=0.88, lw=0.9):
    x0, x1 = cx - dx / 2, cx + dx / 2
    y0, y1 = cy - dy / 2, cy + dy / 2
    z0, z1 = cz - dz / 2, cz + dz / 2
    p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    q = [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    faces = [p, q, [p[0], p[1], q[1], q[0]], [p[1], p[2], q[2], q[1]],
             [p[2], p[3], q[3], q[2]], [p[3], p[0], q[0], q[3]]]
    ax.add_collection3d(Poly3DCollection(faces, facecolor=fc, edgecolor=ec, linewidths=lw, alpha=alpha))


def cyl_z(x0, y0, z0, z1, r, fc, ec=NAVY, alpha=0.92, n=28):
    th = np.linspace(0, 2 * np.pi, n)
    T, Z = np.meshgrid(th, np.linspace(z0, z1, 2))
    ax.plot_surface(x0 + r * np.cos(T), y0 + r * np.sin(T), Z, color=fc, linewidth=0, alpha=alpha)
    for z in (z0, z1):
        ax.plot(x0 + r * np.cos(th), y0 + r * np.sin(th), np.full(n, z), color=ec, lw=0.9)


def cyl_x(x0, x1, y0, z0, r, fc, ec=NAVY, alpha=0.92, n=24):
    th = np.linspace(0, 2 * np.pi, n)
    T, X = np.meshgrid(th, np.linspace(x0, x1, 2))
    ax.plot_surface(X, y0 + r * np.cos(T), z0 + r * np.sin(T), color=fc, linewidth=0, alpha=alpha)
    for x in (x0, x1):
        ax.plot(np.full(n, x), y0 + r * np.cos(th), z0 + r * np.sin(th), color=ec, lw=0.9)


def cyl_y(x0, y0, y1, z0, r, fc, ec=NAVY, alpha=0.92, n=24):
    th = np.linspace(0, 2 * np.pi, n)
    T, Y = np.meshgrid(th, np.linspace(y0, y1, 2))
    ax.plot_surface(x0 + r * np.cos(T), Y, z0 + r * np.sin(T), color=fc, linewidth=0, alpha=alpha)
    for y in (y0, y1):
        ax.plot(x0 + r * np.cos(th), np.full(n, y), z0 + r * np.sin(th), color=ec, lw=0.9)


def rot_arc(axis, r, t0, t1, color, offset=0.0):
    t = np.linspace(np.radians(t0), np.radians(t1), 60)
    ds = 0.06 if t1 > t0 else -0.06
    if axis == "Y":      # вращение вокруг Y — дуга в X–Z
        xs, ys, zs = r * np.cos(t), np.full_like(t, offset), r * np.sin(t)
        dx, dy, dz = -np.sin(t[-1]) * ds, 0.0, np.cos(t[-1]) * ds
    elif axis == "X":    # вокруг X — дуга в Y–Z
        xs, ys, zs = np.full_like(t, offset), r * np.cos(t), r * np.sin(t)
        dx, dy, dz = 0.0, -np.sin(t[-1]) * ds, np.cos(t[-1]) * ds
    else:                # вокруг Z — дуга в X–Y
        xs, ys, zs = r * np.cos(t), r * np.sin(t), np.full_like(t, offset)
        dx, dy, dz = -np.sin(t[-1]) * ds, np.cos(t[-1]) * ds, 0.0
    ax.plot(xs, ys, zs, color=color, lw=2.3)
    ax.quiver(xs[-2], ys[-2], zs[-2], dx * 2.5, dy * 2.5, dz * 2.5,
              color=color, arrow_length_ratio=0.45, lw=2.3)


# ---------- 1. Корпус (основание) ----------
box(0, 0, -96, 150, 150, 32, "#DCE4EF", GREY, alpha=0.92)
# две опоры корпуса под ось тангажа Y (проходит через O = (0, 0, 0))
box(0, -68, -60, 26, 14, 48, "#C8D5E6", NAVY, alpha=0.88)
box(0, 68, -60, 26, 14, 48, "#C8D5E6", NAVY, alpha=0.88)

# ---------- 2. Внешняя рама (тангаж, ось Y) ----------
box(0, -54, 0, 102, 10, 96, "#BFD3EA", NAVY, alpha=0.72)
box(0, 54, 0, 102, 10, 96, "#BFD3EA", NAVY, alpha=0.72)
box(0, 0, -50, 42, 100, 10, "#BFD3EA", NAVY, alpha=0.72)  # нижняя перемычка (под точкой O)

# ---------- 3. Внутренняя рама (крен, ось X) ----------
box(-40, 0, 0, 10, 78, 76, "#F3D9A4", NAVY, alpha=0.78)
box(40, 0, 0, 10, 78, 76, "#F3D9A4", NAVY, alpha=0.78)
box(0, 0, 40, 86, 40, 10, "#F3D9A4", NAVY, alpha=0.78)    # верхняя перемычка

# ---------- 4. Вал с рукояткой (рыскание, ось Z) ----------
cyl_z(0, 0, -32, 138, 10, "#9FB5CE", NAVY, alpha=0.95)
# наклонная/верхняя часть хвата (114 мм до центра хвата)
cyl_z(0, 0, 112, 178, 12, "#8BA4C2", NAVY, alpha=0.95)

# ---------- 5. Скоба общего шага (под большой палец) ----------
box(0, -18, 162, 22, 34, 12, "#E6A5A3", RED, alpha=0.95)

# ---------- Оси координат (штриховые через O = (0,0,0)) ----------
L_ax = 112
for a, b in [((-L_ax, 0, 0), (L_ax, 0, 0)),
             ((0, -L_ax, 0), (0, L_ax, 0)),
             ((0, 0, -68), (0, 0, 205))]:
    ax.plot([a[0], b[0]], [a[1], b[1]], [a[2], b[2]], color=DARK, ls="--", lw=1.1, alpha=0.75)

# Стрелки осей
ax.quiver(L_ax, 0, 0, 18, 0, 0, color=DARK, arrow_length_ratio=0.35, lw=1.6)
ax.quiver(0, L_ax, 0, 0, 18, 0, color=DARK, arrow_length_ratio=0.35, lw=1.6)
ax.quiver(0, 0, 205, 0, 0, 18, color=DARK, arrow_length_ratio=0.35, lw=1.6)

# Дуги вращения
rot_arc("Y", 112, 45, 95, RED, offset=0)        # тангаж (вокруг Y)
rot_arc("X", 92, 130, 180, ORANGE, offset=0)    # крен (вокруг X)
rot_arc("Z", 58, 195, 295, ACC, offset=92)      # рыскание (вокруг Z)

# Точка O
ax.scatter([0], [0], [0], color=RED, s=85, depthshade=False, zorder=10)

# Подписи осей (вынесены за стрелки)
ax.text(L_ax + 26, 0, 4, "X (крен ±20°)", fontsize=11, color=ORANGE, weight="bold")
ax.text(0, L_ax + 26, 4, "Y (тангаж ±22°)", fontsize=11, color=RED, weight="bold")
ax.text(0, 0, 232, "Z (рыскание ±15°)", fontsize=11, color=ACC, weight="bold")

ax.set_xlim(-145, 165); ax.set_ylim(-145, 165); ax.set_zlim(-125, 245)
ax.set_box_aspect((310, 310, 370))
ax.set_axis_off()

fig.text(0.5, 0.955, "Кинематическая схема ИМРУВ в изометрии", ha="center",
         fontsize=16, color=NAVY, weight="bold")
fig.text(0.5, 0.915, "W = 6n − 5p₅ = 6·4 − 5·4 = 4 (Чебышев); все оси пересекаются в точке O",
         ha="center", fontsize=11.5, color=GREY)
fig.text(0.04, 0.78,
         "1 — корпус (основание)\n"
         "2 — внешняя рама: тангаж, ось Y (±22°)\n"
         "3 — внутренняя рама: крен, ось X (±20°)\n"
         "4 — вал с рукояткой: рыскание, ось Z (±15°)\n"
         "5 — скоба общего шага (±12 мм)\n"
         "O (•) — точка пересечения всех осей:\n"
         "      паразитных смещений нет",
         fontsize=11, color=DARK, va="top",
         bbox=dict(boxstyle="round,pad=0.55", fc="#F4F7FB", ec=ACC, lw=1.1))

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "предзащита", "slides_img", "kin_iso.png")
fig.savefig(OUT, dpi=220, bbox_inches="tight", facecolor="white")
print("saved", OUT)
