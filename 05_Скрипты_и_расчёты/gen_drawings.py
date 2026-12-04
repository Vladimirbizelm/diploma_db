"""
Генерация всех чертежей ЕСКД для агрегата ИМРУВ (4 листа А3).
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Polygon, Arc, Wedge, FancyArrowPatch
import numpy as np
import os

plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 8
plt.rcParams['axes.unicode_minus'] = False

OUT = "/home/z/my-project/work/drawings"
os.makedirs(OUT, exist_ok=True)

# ============ ХЕЛПЕРЫ ============

def frame(ax, w=420, h=297, title="", number="ИМРУВ.463131.001", scale="1:2", sheet="1", sheets="4"):
    ax.add_patch(Rectangle((0, 0), w, h, fill=False, edgecolor='black', linewidth=0.6))
    ax.plot([20, 20], [0, h], 'black', linewidth=1.2)
    ax.plot([20, w], [5, 5], 'black', linewidth=1.2)
    ax.plot([20, w], [h-5, h-5], 'black', linewidth=1.2)
    ax.plot([w-5, w-5], [5, h-5], 'black', linewidth=1.2)

    sx, sy = w-5-185, 5
    sw, sh = 185, 55
    ax.add_patch(Rectangle((sx, sy), sw, sh, fill=False, edgecolor='black', linewidth=1.0))
    for dy in [10, 20, 30, 40]:
        ax.plot([sx, sx+sw], [sy+dy, sy+dy], 'black', linewidth=0.6)
    for dx in [7, 17, 25, 40, 55, 65, 85, 100, 120, 145, 165]:
        ax.plot([sx+dx, sx+dx], [sy, sy+30], 'black', linewidth=0.6)
    ax.plot([sx+65, sx+65], [sy+30, sy+sh], 'black', linewidth=0.6)
    ax.plot([sx+120, sx+120], [sy+30, sy+sh], 'black', linewidth=0.6)

    ax.text(sx+32, sy+46, number, fontsize=9, ha='center', va='center', fontweight='bold')
    ax.text(sx+32, sy+36, title, fontsize=7, ha='center', va='center')
    ax.text(sx+92, sy+46, "Агрегат ИМРУВ", fontsize=7, ha='center', va='center', fontweight='bold')
    ax.text(sx+92, sy+36, "Сборочный чертёж", fontsize=6, ha='center', va='center')
    ax.text(sx+152, sy+46, "МАИ Каф. ПАС", fontsize=6, ha='center', va='center')
    ax.text(sx+12, sy+25, "Разраб.", fontsize=5)
    ax.text(sx+12, sy+15, "Пров.", fontsize=5)
    ax.text(sx+12, sy+5, "Н.контр.", fontsize=5)
    ax.text(sx+47, sy+25, "Иванов", fontsize=6)
    ax.text(sx+47, sy+15, "Петров", fontsize=6)
    ax.text(sx+100, sy+15, sheet, fontsize=9, ha='center')
    ax.text(sx+132, sy+15, sheets, fontsize=9, ha='center')
    ax.text(sx+160, sy+25, "Масса 2,8", fontsize=6, ha='center')
    ax.text(sx+160, sy+15, f"М {scale}", fontsize=8, ha='center')
    ax.text(sx+72, sy+25, "1", fontsize=6, ha='center')

    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect('equal')
    ax.axis('off')


def pos(ax, x, y, num, dx=0, dy=0, r=4.5):
    ax.plot([x, x+dx], [y, y+dy], 'black', linewidth=0.5, zorder=4)
    ax.add_patch(Circle((x+dx, y+dy), r, fill=True, facecolor='white', edgecolor='black', linewidth=0.7, zorder=5))
    ax.text(x+dx, y+dy, str(num), fontsize=7, ha='center', va='center', fontweight='bold', zorder=6)


def dim_h(ax, x1, x2, y, text, off=4):
    ax.plot([x1, x1], [y-2, y+2], 'black', linewidth=0.4)
    ax.plot([x2, x2], [y-2, y+2], 'black', linewidth=0.4)
    ax.annotate('', xy=(x1, y), xytext=(x2, y),
                arrowprops=dict(arrowstyle='<|-|>', color='black', linewidth=0.5, mutation_scale=5))
    ax.text((x1+x2)/2, y+off, text, fontsize=6, ha='center', va='bottom')


def dim_v(ax, y1, y2, x, text, off=-4):
    ax.plot([x-2, x+2], [y1, y1], 'black', linewidth=0.4)
    ax.plot([x-2, x+2], [y2, y2], 'black', linewidth=0.4)
    ax.annotate('', xy=(x, y1), xytext=(x, y2),
                arrowprops=dict(arrowstyle='<|-|>', color='black', linewidth=0.5, mutation_scale=5))
    ax.text(x+off, (y1+y2)/2, text, fontsize=6, ha='right', va='center', rotation=90)


def centerline(ax, x1, y1, x2, y2):
    ax.plot([x1, x2], [y1, y2], 'black', linewidth=0.4, linestyle=(0, (14, 3, 3, 3)))


def hatch_rect(ax, x, y, w, h, pattern='////'):
    ax.add_patch(Rectangle((x, y), w, h, fill=False, edgecolor='black', linewidth=0.5, hatch=pattern))


def spring_v(ax, x, y, w, h, n=8, lw=0.7):
    """Пружина сжатия вертикальная (витки)."""
    for i in range(n):
        cy = y + (i + 0.5) * h / n
        ax.plot([x-w/2, x+w/2], [cy - h/(n*3.5), cy + h/(n*3.5)], 'black', linewidth=lw)


def bearing_h(ax, x, y, d, D, B):
    """Подшипник, ось вертикальна."""
    ax.add_patch(Rectangle((x-D/2, y-B/2), D, B, fill=False, edgecolor='black', linewidth=0.6))
    ax.add_patch(Rectangle((x-d/2, y-B/2), d, B, fill=False, edgecolor='black', linewidth=0.6))
    # Шарики
    for dy in [-D/4, 0, D/4]:
        ax.add_patch(Circle((x, y+dy), 1.0, fill=False, edgecolor='black', linewidth=0.4))


def bearing_v(ax, x, y, d, D, B):
    """Подшипник, ось горизонтальна."""
    ax.add_patch(Rectangle((x-B/2, y-D/2), B, D, fill=False, edgecolor='black', linewidth=0.6))
    ax.add_patch(Rectangle((x-B/2, y-d/2), B, d, fill=False, edgecolor='black', linewidth=0.6))
    for dx in [-D/4, 0, D/4]:
        ax.add_patch(Circle((x+dx, y), 1.0, fill=False, edgecolor='black', linewidth=0.4))


def section_line(ax, x1, y1, x2, y2, label="А"):
    ax.plot([x1, x2], [y1, y2], 'black', linewidth=1.0, linestyle=(0, (12, 3, 3, 3)))
    dx, dy = x2-x1, y2-y1
    L = max(np.hypot(dx, dy), 0.01)
    ux, uy = dx/L, dy/L
    for (px, py) in [(x1, y1), (x2, y2)]:
        ax.annotate('', xy=(px+ux*1, py+uy*1), xytext=(px-ux*7, py-uy*7),
                    arrowprops=dict(arrowstyle='-|>', color='black', linewidth=1.0))
    ax.text(x1-4, y1+6, label, fontsize=10, fontweight='bold')
    ax.text(x2-4, y2+6, label, fontsize=10, fontweight='bold')


# ============ ЛИСТ 1: ОБЩИЙ ВИД ============
def sheet1():
    fig, ax = plt.subplots(figsize=(16.5, 11.7))
    frame(ax, 420, 297, "Общий вид", sheet="1", sheets="4")

    s = 0.42
    ox, oy = 50, 155
    W, H = 150*s, 117*s
    # Главный вид
    ax.add_patch(Rectangle((ox, oy), W, H, fill=False, edgecolor='black', linewidth=0.9))
    ax.add_patch(Rectangle((ox-4*s, oy-7*s), 160*s, 7*s, fill=False, edgecolor='black', linewidth=0.9))
    for bx in [ox+10*s, ox+140*s]:
        ax.add_patch(Circle((bx, oy-3.5*s), 1.4, fill=False, edgecolor='black', linewidth=0.5))
    hx = ox + W/2
    ax.add_patch(Rectangle((hx-16*s, oy+H), 32*s, 128*s, fill=False, edgecolor='black', linewidth=0.9))
    ax.add_patch(Rectangle((hx-12*s, oy+H+128*s), 24*s, 16*s, fill=False, edgecolor='black', linewidth=0.9))
    ax.add_patch(Rectangle((hx-16*s, oy+H+92*s), 5*s, 24*s, fill=False, edgecolor='black', linewidth=0.6))
    ax.plot(hx, oy+H+94*s, 'k+', markersize=5)
    ax.text(hx+4, oy+H+94*s, "O", fontsize=7)
    centerline(ax, hx-25*s, oy+H+75*s, hx+25*s, oy+H+75*s)

    # Вид сверху
    oy2 = 65
    ax.add_patch(Rectangle((ox-4*s, oy2), 160*s, 150*s, fill=False, edgecolor='black', linewidth=0.9))
    ax.add_patch(Rectangle((ox+6*s, oy2+10*s), 138*s, 130*s, fill=False, edgecolor='black', linewidth=0.5, linestyle='--'))
    for bx in [ox+8*s, ox+144*s]:
        for by in [oy2+8*s, oy2+140*s]:
            ax.add_patch(Circle((bx, by), 1.8, fill=False, edgecolor='black', linewidth=0.5))
    ax.add_patch(Circle((hx, oy2+75*s), 16*s, fill=False, edgecolor='black', linewidth=0.9))
    ax.add_patch(Circle((hx, oy2+75*s), 12*s, fill=False, edgecolor='black', linewidth=0.6))
    ax.add_patch(Rectangle((hx-3*s, oy2+56*s), 6*s, 18*s, fill=False, edgecolor='black', linewidth=0.6))
    centerline(ax, ox-12, oy2+75*s, ox+158*s, oy2+75*s)

    # Вид слева
    ox3 = 190
    ax.add_patch(Rectangle((ox3, oy), 150*s, 117*s, fill=False, edgecolor='black', linewidth=0.9))
    ax.add_patch(Rectangle((ox3-4*s, oy-7*s), 160*s, 7*s, fill=False, edgecolor='black', linewidth=0.9))
    hx3 = ox3 + 75*s
    ax.add_patch(Rectangle((hx3-16*s, oy+117*s), 32*s, 128*s, fill=False, edgecolor='black', linewidth=0.9))
    ax.add_patch(Rectangle((hx3-12*s, oy+117*s+128*s), 24*s, 16*s, fill=False, edgecolor='black', linewidth=0.9))

    # Изометрия — правый нижний
    ix, iy = 275, 145
    ax.add_patch(Polygon([(ix, iy), (ix+35, iy+15), (ix+35, iy+50), (ix, iy+35)],
                         closed=True, fill=False, edgecolor='black', linewidth=0.8))
    ax.add_patch(Polygon([(ix, iy), (ix+30, iy-14), (ix+65, iy+1), (ix+35, iy+15)],
                         closed=True, fill=False, edgecolor='black', linewidth=0.8))
    ax.add_patch(Polygon([(ix+35, iy+15), (ix+65, iy+1), (ix+65, iy+36), (ix+35, iy+50)],
                         closed=True, fill=False, edgecolor='black', linewidth=0.8))
    ax.plot([ix+17, ix+15], [iy+43, iy+105], 'black', linewidth=1.8)
    ax.plot([ix+24, ix+22], [iy+43, iy+105], 'black', linewidth=1.8)
    ax.plot([ix+15, ix+22], [iy+105, iy+105], 'black', linewidth=1.8)
    ax.text(ix+2, iy+112, "Изометрия", fontsize=7, style='italic')

    # Позиции
    pos(ax, ox+20, oy+50, 1, -22, -12)
    pos(ax, ox+65, oy-3, 2, 5, -18)
    pos(ax, hx-10, oy+H+70, 6, -28, 12)
    pos(ax, hx-14, oy+H+100, 14, -35, 30)
    pos(ax, hx+14, oy+H+22, 5, 28, -12)
    pos(ax, ox+70, oy+65, 3, -38, -18)
    pos(ax, ox+70, oy2+70, 7, -42, -8)
    pos(ax, hx+11, oy2+82, 15, 25, 15)

    # Размеры
    dim_h(ax, ox, ox+150*s, oy-14, "150")
    dim_h(ax, ox-4*s, ox+156*s, oy-24, "160")
    dim_v(ax, oy, oy+117*s, ox-10, "117")
    dim_v(ax, oy+117*s, oy+117*s+144*s, ox-18, "144")
    dim_h(ax, hx-16*s, hx+16*s, oy+H+148*s, "Ø32")
    dim_h(ax, hx-12*s, hx+12*s, oy+H+162*s, "Ø24")
    dim_v(ax, oy, oy+117*s+144*s, ox+162*s, "261")
    dim_h(ax, ox-4*s, ox+156*s, oy2-14, "160")
    dim_v(ax, oy2, oy2+150*s, ox-10, "150")
    dim_h(ax, hx-16*s, hx+16*s, oy2-24, "Ø32")

    section_line(ax, ox+18, oy+H+60, ox+128, oy+H+60, "А")
    section_line(ax, hx-30, oy2+22, hx-30, oy2+120, "Б")

    ax.text(ox, oy+H+170*s, "Вид спереди", fontsize=9, fontweight='bold')
    ax.text(ox, oy2-32, "Вид сверху", fontsize=9, fontweight='bold')
    ax.text(ox3, oy+H+170*s, "Вид слева", fontsize=9, fontweight='bold')

    plt.savefig(f"{OUT}/list1_obshchiy_vid.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("OK: list1")


# ============ ЛИСТ 2: ПРОДОЛЬНЫЙ РАЗРЕЗ А-А ============
def sheet2():
    fig, ax = plt.subplots(figsize=(16.5, 11.7))
    frame(ax, 420, 297, "Разрез А-А", sheet="2", sheets="4")

    s = 0.55
    cx = 150   # ось вала
    base_y = 70  # опорная плоскость

    # Корпус в разрезе (150×117)
    Wc, Hc = 150*s, 117*s
    ax.add_patch(Rectangle((cx-Wc/2, base_y), 8*s, Hc, fill=False, edgecolor='black', linewidth=0.8, hatch='///'))
    ax.add_patch(Rectangle((cx+Wc/2-8*s, base_y), 8*s, Hc, fill=False, edgecolor='black', linewidth=0.8, hatch='///'))
    # Дно корпуса
    ax.add_patch(Rectangle((cx-Wc/2, base_y), Wc, 6*s, fill=False, edgecolor='black', linewidth=0.8, hatch='///'))
    # Фланец
    ax.add_patch(Rectangle((cx-80*s, base_y-8*s), 160*s, 8*s, fill=False, edgecolor='black', linewidth=0.8, hatch='////'))
    for bx in [cx-70*s, cx+70*s]:
        ax.add_patch(Circle((bx, base_y-4*s), 2, fill=False, edgecolor='black', linewidth=0.5))

    # Перегородка с окном под пружины
    ax.add_patch(Rectangle((cx-Wc/2, base_y+40*s), Wc, 5*s, fill=False, edgecolor='black', linewidth=0.6, hatch='///'))
    # Окно в перегородке (показываем разрыв)
    ax.add_patch(Rectangle((cx-25*s, base_y+40*s), 50*s, 5*s, fill=True, facecolor='white', edgecolor='black', linewidth=0.6))

    # Стакан пружин
    ax.add_patch(Rectangle((cx-21*s, base_y+45*s), 42*s, 5*s, fill=False, edgecolor='black', linewidth=0.7))
    ax.add_patch(Rectangle((cx-21*s, base_y+45*s), 4*s, 45*s, fill=False, edgecolor='black', linewidth=0.7))
    ax.add_patch(Rectangle((cx+17*s, base_y+45*s), 4*s, 45*s, fill=False, edgecolor='black', linewidth=0.7))

    # Пружина сжатия основная (D=34)
    spring_v(ax, cx, base_y+50*s, 34*s, 40*s, n=7)
    # Пружина резервная (D=24)
    spring_v(ax, cx, base_y+50*s, 24*s, 40*s, n=7, lw=0.5)

    # Плунжер Ø12
    ax.add_patch(Rectangle((cx-6*s, base_y+90*s), 12*s, 12*s, fill=False, edgecolor='black', linewidth=0.8, hatch='\\\\'))
    # Площадки плунжера
    for dx in [-28*s, 28*s]:
        ax.add_patch(Rectangle((cx+dx-3*s, base_y+102*s), 6*s, 4*s, fill=False, edgecolor='black', linewidth=0.6))

    # Плита Ø84×20
    ax.add_patch(Rectangle((cx-42*s, base_y+106*s), 84*s, 20*s, fill=False, edgecolor='black', linewidth=0.9, hatch='////'))
    # Профиль плиты (эллиптические пазы)
    ax.plot([cx-42*s, cx-28*s, cx-15*s, cx, cx+15*s, cx+28*s, cx+42*s],
            [base_y+126*s, base_y+122*s, base_y+120*s, base_y+120*s, base_y+120*s, base_y+122*s, base_y+126*s],
            'black', linewidth=0.5, linestyle='--')

    # Кардан: внешняя вилка
    ax.add_patch(Rectangle((cx-45*s, base_y+126*s), 12*s, 35*s, fill=False, edgecolor='black', linewidth=0.8, hatch='///'))
    ax.add_patch(Rectangle((cx+33*s, base_y+126*s), 12*s, 35*s, fill=False, edgecolor='black', linewidth=0.8, hatch='///'))
    # Внутренняя вилка
    ax.add_patch(Rectangle((cx-25*s, base_y+140*s), 50*s, 20*s, fill=False, edgecolor='black', linewidth=0.8, hatch='\\\\\\'))

    # Подшипники вала (2 шт) + датчики
    bearing_h(ax, cx, base_y+145*s, 15*s, 32*s, 9*s)
    bearing_h(ax, cx, base_y+160*s, 15*s, 32*s, 9*s)

    # Вал Ø20/Ø15
    ax.add_patch(Rectangle((cx-7.5*s, base_y+140*s), 15*s, 45*s, fill=False, edgecolor='black', linewidth=0.9))
    ax.add_patch(Rectangle((cx-10*s, base_y+185*s), 20*s, 90*s, fill=False, edgecolor='black', linewidth=0.9))

    # Крышка подшипника с датчиком
    ax.add_patch(Rectangle((cx-16*s, base_y+165*s), 32*s, 6*s, fill=False, edgecolor='black', linewidth=0.7, hatch='///'))
    ax.add_patch(Rectangle((cx-4*s, base_y+171*s), 8*s, 3*s, fill=False, edgecolor='black', linewidth=0.6))

    # Рукоятка Ø36
    ax.add_patch(Rectangle((cx-18*s, base_y+220*s), 36*s, 100*s, fill=False, edgecolor='black', linewidth=0.9))
    ax.add_patch(Rectangle((cx-14*s, base_y+320*s), 28*s, 15*s, fill=False, edgecolor='black', linewidth=0.9))
    # Скоба
    ax.add_patch(Rectangle((cx-18*s, base_y+280*s), 6*s, 25*s, fill=False, edgecolor='black', linewidth=0.6))

    # Пружина скобы (кручения, D=12)
    ax.add_patch(Circle((cx-15*s, base_y+285*s), 6*s, fill=False, edgecolor='black', linewidth=0.6))
    ax.add_patch(Circle((cx-15*s, base_y+285*s), 3*s, fill=False, edgecolor='black', linewidth=0.4))

    # Осевые линии
    centerline(ax, cx-70*s, base_y+165*s, cx+70*s, base_y+165*s)
    centerline(ax, cx, base_y+45*s, cx, base_y+340*s)

    # Позиции
    pos(ax, cx-Wc/2+4, base_y+70, 1, -35, -15)
    pos(ax, cx-70*s, base_y-4, 2, -10, -22)
    pos(ax, cx-15*s, base_y+55, 9, -45, 5)
    pos(ax, cx-8*s, base_y+60, 10, -52, -15)
    pos(ax, cx-5*s, base_y+95, 8, -50, 12)
    pos(ax, cx-20*s, base_y+115, 7, -55, 25)
    pos(ax, cx-40*s, base_y+140, 3, -25, -25)
    pos(ax, cx-20*s, base_y+150, 4, -40, 30)
    pos(ax, cx+7*s, base_y+200, 5, 30, -10)
    pos(ax, cx+15*s, base_y+250, 6, 28, 0)
    pos(ax, cx-16*s, base_y+290, 14, -30, 5)
    pos(ax, cx-14*s, base_y+287, 13, -38, 18)
    pos(ax, cx+10*s, base_y+148, 15, 40, 25)
    pos(ax, cx+8*s, base_y+163, 20, 45, 35)
    pos(ax, cx+20*s, base_y+172, 18, 40, 45)

    # Размеры
    dim_h(ax, cx-80*s, cx+80*s, base_y-15, "160")
    dim_h(ax, cx-75*s, cx+75*s, base_y-22, "150")
    dim_v(ax, base_y, base_y+117*s, cx-90*s, "117")
    dim_v(ax, base_y, base_y+335*s, cx+95*s, "276")
    dim_v(ax, base_y+45*s, base_y+90*s, cx-55*s, "45")
    dim_v(ax, base_y+106*s, base_y+126*s, cx+55*s, "20")
    dim_h(ax, cx-42*s, cx+42*s, base_y+106*s-5, "Ø84")
    dim_h(ax, cx-17*s, cx+17*s, base_y+90*s-5, "Ø34")
    dim_h(ax, cx-12*s, cx+12*s, base_y+80*s, "Ø24")
    dim_v(ax, base_y+45*s, base_y+126*s, cx-65*s, "81")

    # Точка O
    ax.plot(cx, base_y+165*s, 'k+', markersize=6)
    ax.text(cx+5, base_y+165*s, "O", fontsize=8)

    ax.text(cx-90*s, base_y+345*s, "Разрез А-А (М 1:2)", fontsize=9, fontweight='bold')

    plt.savefig(f"{OUT}/list2_razrez_AA.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("OK: list2")


# ============ ЛИСТ 3: ПОПЕРЕЧНЫЙ РАЗРЕЗ Б-Б + УЗЕЛ ПОДШИПНИК-ДАТЧИК ============
def sheet3():
    fig, ax = plt.subplots(figsize=(16.5, 11.7))
    frame(ax, 420, 297, "Разрез Б-Б. Узел подшипник-датчик", sheet="3", sheets="4")

    s = 0.55
    cx, cy = 110, 170

    # ===== РАЗРЕЗ Б-Б (горизонтальная плоскость через кардан) =====
    # Корпус (контур)
    ax.add_patch(Rectangle((cx-75*s, cy-65*s), 150*s, 130*s, fill=False, edgecolor='black', linewidth=0.8))
    ax.add_patch(Rectangle((cx-75*s, cy-65*s), 150*s, 6*s, fill=False, edgecolor='black', linewidth=0.8, hatch='///'))
    ax.add_patch(Rectangle((cx-75*s, cy+59*s), 150*s, 6*s, fill=False, edgecolor='black', linewidth=0.8, hatch='///'))
    ax.add_patch(Rectangle((cx-75*s, cy-65*s), 6*s, 130*s, fill=False, edgecolor='black', linewidth=0.8, hatch='///'))
    ax.add_patch(Rectangle((cx+69*s, cy-65*s), 6*s, 130*s, fill=False, edgecolor='black', linewidth=0.8, hatch='///'))

    # Внешняя вилка (по оси Y — цапфы слева и справа)
    ax.add_patch(Rectangle((cx-45*s, cy-30*s), 90*s, 60*s, fill=False, edgecolor='black', linewidth=0.8, hatch='\\\\'))
    # Щёки внешней вилки
    ax.add_patch(Rectangle((cx-45*s, cy-30*s), 15*s, 60*s, fill=False, edgecolor='black', linewidth=0.8, hatch='///'))
    ax.add_patch(Rectangle((cx+30*s, cy-30*s), 15*s, 60*s, fill=False, edgecolor='black', linewidth=0.8, hatch='///'))

    # Цапфы Ø8 по оси Y (слева и справа)
    ax.add_patch(Rectangle((cx-60*s, cy-4*s), 15*s, 8*s, fill=False, edgecolor='black', linewidth=0.8))
    ax.add_patch(Rectangle((cx+45*s, cy-4*s), 15*s, 8*s, fill=False, edgecolor='black', linewidth=0.8))

    # Подшипники на цапфах (608)
    bearing_v(ax, cx-52*s, cy, 8*s, 22*s, 7*s)
    bearing_v(ax, cx+52*s, cy, 8*s, 22*s, 7*s)

    # Внутренняя вилка (по оси X)
    ax.add_patch(Rectangle((cx-25*s, cy-22*s), 50*s, 44*s, fill=False, edgecolor='black', linewidth=0.8, hatch='////'))
    # Цапфы внутренней вилки по X
    ax.add_patch(Rectangle((cx-4*s, cy-32*s), 8*s, 10*s, fill=False, edgecolor='black', linewidth=0.8))
    ax.add_patch(Rectangle((cx-4*s, cy+22*s), 8*s, 10*s, fill=False, edgecolor='black', linewidth=0.8))
    bearing_h(ax, cx, cy-27*s, 8*s, 22*s, 7*s)
    bearing_h(ax, cx, cy+27*s, 8*s, 22*s, 7*s)

    # Вал Ø15/Ø20
    ax.add_patch(Circle((cx, cy), 7.5*s, fill=False, edgecolor='black', linewidth=0.9))
    ax.add_patch(Circle((cx, cy), 10*s, fill=False, edgecolor='black', linewidth=0.5, linestyle='--'))

    # Осевые
    centerline(ax, cx-85*s, cy, cx+85*s, cy)
    centerline(ax, cx, cy-75*s, cx, cy+75*s)

    # Позиции
    pos(ax, cx-72*s, cy+40*s, 1, -18, 15)
    pos(ax, cx-40*s, cy+25*s, 3, -20, 25)
    pos(ax, cx-15*s, cy+15*s, 4, -25, -35)
    pos(ax, cx+5*s, cy-5*s, 5, 30, -25)
    pos(ax, cx-52*s, cy+8*s, 16, -12, 22)
    pos(ax, cx+52*s, cy-8*s, 16, 12, -22)
    pos(ax, cx-52*s, cy+11*s, 17, -20, 30)
    pos(ax, cx+52*s, cy+11*s, 20, 20, 30)

    # Размеры
    dim_h(ax, cx-75*s, cx+75*s, cy-75*s, "150")
    dim_v(ax, cy-65*s, cy+65*s, cx-85*s, "130")
    dim_h(ax, cx-52*s-11*s, cx-52*s+11*s, cy+15*s, "Ø22")
    dim_h(ax, cx-10*s, cx+10*s, cy-35*s, "Ø20")

    ax.text(cx-85*s, cy+72*s, "Разрез Б-Б (М 1:2)", fontsize=9, fontweight='bold')

    # ===== УЗЕЛ I: ПОДШИПНИК + ДАТЧИК ХОЛЛА (увеличено М 2:1) =====
    ux, uy = 290, 180
    S = 2.0  # масштаб 2:1 относительно мм

    # Вал (цапфа) Ø8
    ax.add_patch(Rectangle((ux-40, uy-4*S), 45, 8*S, fill=False, edgecolor='black', linewidth=1.0))
    # Магнит Ø6×2,5 на торце
    ax.add_patch(Rectangle((ux+5, uy-3*S), 2.5*S, 6*S, fill=True, facecolor='#cccccc', edgecolor='black', linewidth=0.8))
    ax.text(ux+6.25*S, uy+7*S, "Магнит Ø6×2,5", fontsize=5, ha='center')
    # Подшипник 608 (8×22×7)
    ax.add_patch(Rectangle((ux-40, uy-11*S), 7*S, 22*S, fill=False, edgecolor='black', linewidth=1.0))
    ax.add_patch(Rectangle((ux-40, uy-4*S), 7*S, 8*S, fill=True, facecolor='white', edgecolor='black', linewidth=1.0))
    # Шарики
    for dy in [-5*S, 0, 5*S]:
        ax.add_patch(Circle((ux-36.5, uy+dy), 2.2, fill=False, edgecolor='black', linewidth=0.6))
    # Крышка подшипника
    ax.add_patch(Rectangle((ux+7, uy-13*S), 8, 26*S, fill=False, edgecolor='black', linewidth=1.0, hatch='///'))
    # Плата датчика
    ax.add_patch(Rectangle((ux+10, uy-6*S), 4, 12*S, fill=False, edgecolor='black', linewidth=0.8))
    ax.add_patch(Rectangle((ux+11, uy-2*S), 2, 4*S, fill=True, facecolor='#888888', edgecolor='black', linewidth=0.5))
    ax.text(ux+18, uy+8*S, "Плата A1335", fontsize=5)
    ax.text(ux+18, uy+3*S, "8×8 мм", fontsize=5)
    # Зазор
    ax.annotate('', xy=(ux+7, uy+10*S), xytext=(ux+7, uy+13*S),
                arrowprops=dict(arrowstyle='<|-|>', color='black', linewidth=0.6))
    ax.text(ux+8, uy+11.5*S, "1,5", fontsize=5)

    # Позиции узла
    pos(ax, ux-20, uy, 16, -15, -20)
    pos(ax, ux+6, uy, 19, 0, 22)
    pos(ax, ux+12, uy, 17, 25, 15)
    pos(ax, ux+8, uy-10*S, 20, 25, -15)

    ax.text(ux-45, uy+35*S, "Узел I — подшипник + датчик", fontsize=8, fontweight='bold')
    ax.text(ux-45, uy+30*S, "(М 2:1)", fontsize=7)

    # Выносная линия узла I из разреза
    ax.add_patch(Circle((cx+52*s, cy+11*s), 14, fill=False, edgecolor='black', linewidth=0.8, linestyle='--'))
    ax.plot([cx+52*s+14, ux-50], [cy+11*s, uy-5], 'black', linewidth=0.6, linestyle='--')
    ax.text(cx+52*s+20, cy+11*s+8, "I", fontsize=10, fontweight='bold')

    plt.savefig(f"{OUT}/list3_razrez_BB.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("OK: list3")


# ============ ЛИСТ 4: СПЕЦИФИКАЦИЯ ============
def sheet4():
    fig, ax = plt.subplots(figsize=(16.5, 11.7))
    frame(ax, 420, 297, "Спецификация", sheet="4", sheets="4")

    # Заголовок
    ax.text(30, 270, "СПЕЦИФИКАЦИЯ", fontsize=14, fontweight='bold')
    ax.text(30, 260, "ИМРУВ.463131.001", fontsize=10)

    # Таблица спецификации
    x0, y0 = 25, 258
    widths = [12, 75, 95, 15, 70]  # Поз, Обозначение, Наименование, Кол, Примечание
    col_x = [x0]
    for w in widths:
        col_x.append(col_x[-1] + w)
    row_h = 6.5

    # Заголовки
    headers = ["Поз.", "Обозначение", "Наименование", "Кол.", "Примечание"]
    ax.add_patch(Rectangle((x0, y0-row_h), sum(widths), row_h, fill=True, facecolor='#e8e8e8', edgecolor='black', linewidth=0.8))
    for i, h in enumerate(headers):
        ax.text(col_x[i] + widths[i]/2, y0 - row_h/2, h, fontsize=7, ha='center', va='center', fontweight='bold')

    # Данные спецификации
    spec = [
        ("1", "ИМРУВ.463131.001.01", "Корпус", "1", "АК6 ГОСТ 1583-93"),
        ("2", "ИМРУВ.463131.001.02", "Фланец", "1", "АК6"),
        ("3", "ИМРУВ.463131.001.03", "Вилка тангажа (внешняя)", "1", "30ХГСА"),
        ("4", "ИМРУВ.463131.001.04", "Вилка крена (внутренняя)", "1", "30ХГСА"),
        ("5", "ИМРУВ.463131.001.05", "Вал", "1", "30ХГСА Ø20"),
        ("6", "ИМРУВ.463131.001.06", "Рукоятка", "1", "АК6 Ø36"),
        ("7", "ИМРУВ.463131.001.07", "Плита механизма загрузки", "1", "30ХГСА Ø84×20"),
        ("8", "ИМРУВ.463131.001.08", "Плунжер", "1", "30ХГСА Ø12"),
        ("9", "ИМРУВ.463131.001.09", "Пружина сжатия (основная)", "1", "60С2А D34/d3,2/n6,3"),
        ("10", "ИМРУВ.463131.001.10", "Пружина сжатия (резервная)", "1", "60С2А D24/d2,2/n6,5"),
        ("11", "ИМРУВ.463131.001.11", "Демпфер осевой", "1", "30ХГСА+резина"),
        ("12", "ИМРУВ.463131.001.12", "Пружина кручения рыскания", "2", "60С2А D16/d2,5/n11,3"),
        ("13", "ИМРУВ.463131.001.13", "Пружина кручения скобы", "1", "60С2А D12/d2,5/n4,3"),
        ("14", "ИМРУВ.463131.001.14", "Скоба общего шага", "1", "АК6"),
        ("15", "", "Подшипник 6002", "2", "ГОСТ 8338-75"),
        ("16", "", "Подшипник 608", "4", "ГОСТ 8338-75"),
        ("17", "", "Датчик A1335", "2", "Allegro MicroSystems"),
        ("18", "", "Датчик AS5048A", "2", "AMS AG"),
        ("19", "ИМРУВ.463131.001.19", "Магнит датчика Ø6×2,5", "4", "NdFeB N42"),
        ("20", "ИМРУВ.463131.001.20", "Крышка подшипника с датчиком", "4", "АК6 + плата"),
        ("21", "ИМРУВ.463131.001.21", "Электронный блок", "1", "STM32H743"),
        ("22", "", "Винт-упор М4×12", "6", "30ХГСА ГОСТ 14971-84"),
        ("23", "", "Контргайка М4", "6", "30ХГСА ГОСТ 11872-89"),
        ("24", "ИМРУВ.463131.001.24", "Разъём CAN FD", "1", "ТРА-КП"),
        ("25", "ИМРУВ.463131.001.25", "Стакан пружин", "1", "АК6 Ø42"),
        ("26", "ИМРУВ.463131.001.26", "Направляющая втулка плунжера", "1", "БрОФ-10-1"),
        ("27", "ИМРУВ.463131.001.27", "Штифт фиксации рукоятки", "2", "30ХГСА Ø3"),
    ]

    for i, row in enumerate(spec):
        yy = y0 - row_h*(i+2)
        ax.add_patch(Rectangle((x0, yy), sum(widths), row_h, fill=False, edgecolor='black', linewidth=0.4))
        # Поз — центр, Обозначение — слева, Наименование — слева, Кол — центр, Примечание — слева
        ax.text(col_x[0] + widths[0]/2, yy + row_h/2, row[0], fontsize=6, ha='center', va='center')
        ax.text(col_x[1] + 2, yy + row_h/2, row[1], fontsize=5.5, ha='left', va='center')
        ax.text(col_x[2] + 2, yy + row_h/2, row[2], fontsize=5.5, ha='left', va='center')
        ax.text(col_x[3] + widths[3]/2, yy + row_h/2, row[3], fontsize=6, ha='center', va='center')
        ax.text(col_x[4] + 2, yy + row_h/2, row[4], fontsize=5.5, ha='left', va='center')
        for j in range(1, len(widths)):
            ax.plot([col_x[j], col_x[j]], [yy, yy+row_h], 'black', linewidth=0.4)

    # Вертикальные линии для заголовка
    for j in range(1, len(widths)):
        ax.plot([col_x[j], col_x[j]], [y0-row_h, y0], 'black', linewidth=0.6)

    # Нижняя подпись
    y_bottom = y0 - row_h*(len(spec)+2)
    ax.text(x0, 268, "Итого: 27 позиций", fontsize=7, fontweight="bold")
    ax.text(x0+sum(widths)-60, 268, "Масса: 2,8 кг", fontsize=7, fontweight="bold")

    plt.savefig(f"{OUT}/list4_specifikaciya.png", dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print("OK: list4")


if __name__ == "__main__":
    sheet1()
    sheet2()
    sheet3()
    sheet4()
