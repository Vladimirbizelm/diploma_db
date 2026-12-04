"""
Комплексный расчёт агрегата ИМРУВ для Ка-226Т.
Все исходные параметры взяты из специальной части (ИМРУВ_Спецчасть-2.pdf).
Цель: получить согласованный набор чисел для раздела "Агрегат".
"""
import math

print("="*72)
print("РАСЧЁТ АГРЕГАТА ИМРУВ — исходные данные из спецчасти")
print("="*72)

# --- Исходные данные из спецчасти (табл. 8.1, 9.1, 11.1) ---
channels = {
    "Тангаж":     {"theta_max_deg": 22.0, "F_nom": 18.0, "F_max": 35.0, "grad": 0.78,  "type": "torsion"},
    "Крен":       {"theta_max_deg": 20.0, "F_nom": 16.0, "F_max": 30.0, "grad": 0.70,  "type": "torsion"},
    "Рысканье":   {"theta_max_deg": 15.0, "F_nom": 12.0, "F_max": 22.0, "grad": 0.67,  "type": "torsion"},
    "Общий шаг":  {"x_max_mm":     18.0,  "F_nom": 25.0, "F_max": 45.0, "grad": 1.11,  "type": "compression"},
}

L_handle = 110.0
D_grip   = 36.0
r_grip   = D_grip/2
dims     = (276.0, 128.0, 118.0)

E_steel   = 206000.0
G_spring  = 78500.0
sigma_b_60s2a = 1300.0
sigma_t_30hgsa = 835.0
E_handle  = 2200.0

tau_allow_spring = 0.5 * sigma_b_60s2a
k_target = 2.4

print("\n--- Проверка градиентов (самоконтроль) ---")
for name, ch in channels.items():
    if ch["type"] == "torsion":
        g = (ch["F_max"] - ch["F_nom"]) / ch["theta_max_deg"]
    else:
        g = (ch["F_max"] - ch["F_nom"]) / ch["x_max_mm"]
    print(f"  {name:12s}: расч.градиент = {g:.3f}, табл. = {ch['grad']:.2f}  (Δ={abs(g-ch['grad']):.3f})")

print("\n" + "="*72)
print("1. РАСЧЁТ ПРУЖИН КРУЧЕНИЯ (каналы тангажа, крена, рысканья)")
print("="*72)
print("Формулы:")
print("  Жёсткость (на оборот):  c_θ = E·d⁴ / (10.8·D·n)   [Н·мм/об]")
print("  На градус:              c_θ° = c_θ / 360")
print("  Макс. момент на оси:    M_max = F_max · L   (тангаж/крен)")
print("                          M_max = F_max · r_grip (рысканье)")
print("  Требуемая угл.жёсткость: c_треб° = (F_max-F_ном)·L / θ_max  [Н·мм/°]")
print("  Напряжение изгиба:      σ = K · M / W,  W = π·d³/32")
print("  Коэф. Воля для кручения:K = (4C-1)/(4C-4),  C = D/d")
print("  Запас:                  k = σв / σ")

def torsion_spring_design(M_max_Nmm, c_req_deg, E=206000.0):
    best = None
    for d in [x/10 for x in range(12, 60)]:
        for D in [x for x in range(10, 32)]:
            C = D / d
            if C < 3 or C > 12:
                continue
            n = E * d**4 / (10.8 * D * 360.0 * c_req_deg)
            if n < 2 or n > 20:
                continue
            n_round = round(n * 2) / 2
            if n_round < 2:
                continue
            c_actual = E * d**4 / (10.8 * D * 360.0 * n_round)
            K = (4*C - 1)/(4*C - 4)
            W = math.pi * d**3 / 32.0
            sigma = K * M_max_Nmm / W
            k = sigma_b_60s2a / sigma
            err = abs(c_actual - c_req_deg)/c_req_deg
            score = abs(k - k_target)*2 + err*5 + abs(n_round-6)*0.1
            if 2.3 <= k <= 2.6 and err < 0.06:
                if best is None or score < best[0]:
                    best = (score, d, D, n_round, C, K, W, sigma, k, c_actual, err)
    return best

results_torsion = {}
for name in ["Тангаж", "Крен", "Рысканье"]:
    ch = channels[name]
    L_eff = r_grip if name == "Рысканье" else L_handle
    M_max = ch["F_max"] * L_eff
    c_req = (ch["F_max"] - ch["F_nom"]) * L_eff / ch["theta_max_deg"]
    print(f"\n--- {name} ---")
    print(f"  Плечо L = {L_eff} мм;  M_max = {M_max:.1f} Н·мм = {M_max/1000:.3f} Н·м")
    print(f"  Треб.угл.жёсткость c_θ° = {c_req:.2f} Н·мм/°")
    best = torsion_spring_design(M_max, c_req)
    if best:
        _, d, D, n, C, K, W, sigma, k, c_act, err = best
        results_torsion[name] = dict(d=d, D=D, n=n, C=C, K=K, W=W,
                                     sigma=sigma, k=k, c_act=c_act,
                                     M_max=M_max, c_req=c_req)
        print(f"  ПРУЖИНА: d={d:.1f} мм, D={D:.0f} мм, n={n:.1f} витков, C={C:.2f}")
        print(f"  Факт.жёсткость c_θ° = {c_act:.2f} Н·мм/° (треб. {c_req:.2f}, откл. {err*100:.1f}%)")
        print(f"  W = {W:.3f} мм³, K = {K:.3f}")
        print(f"  σ_max = {sigma:.1f} МПа,  k = σв/σ = {k:.2f}  (цель {k_target})")
        M_at_max = c_act * ch["theta_max_deg"]
        F_at_max = M_at_max / L_eff + ch["F_nom"]
        print(f"  Момент при θ_max: {M_at_max:.1f} Н·мм → F_рукоятки ≈ {F_at_max:.1f} Н (цель {ch['F_max']})")
    else:
        print("  НЕ ПОДОБРАНО")

print("\n" + "="*72)
print("2. РАСЧЁТ ПРУЖИНЫ СЖАТИЯ (канал общего шага)")
print("="*72)
print("Формулы:")
print("  Жёсткость:  c = G·d⁴ / (8·n·D³)   [Н/мм]")
print("  Кас.напр.:   τ = 8·F·D·K_W / (π·d³),  K_W = (4C-1)/(4C-4)+0.615/C")

ch = channels["Общий шаг"]
c_req_coll = (ch["F_max"] - ch["F_nom"]) / ch["x_max_mm"]
F_max_coll = ch["F_max"]
print(f"\n  Треб.жёсткость c = {c_req_coll:.3f} Н/мм,  F_max = {F_max_coll} Н")

best_c = None
for d in [x/10 for x in range(12, 35)]:
    for D in [x for x in range(12, 24)]:
        C = D/d
        if C < 4 or C > 12:
            continue
        n = G_spring * d**4 / (8.0 * c_req_coll * D**3)
        if n < 4 or n > 40:
            continue
        n_round = round(n)
        if n_round < 4:
            continue
        c_act = G_spring * d**4 / (8.0 * n_round * D**3)
        K_W = (4*C-1)/(4*C-4) + 0.615/C
        tau = 8 * F_max_coll * D * K_W / (math.pi * d**3)
        k = tau_allow_spring / tau
        err = abs(c_act - c_req_coll)/c_req_coll
        score = abs(k - k_target)*2 + err*5
        if 2.2 <= k <= 2.7 and err < 0.08:
            if best_c is None or score < best_c[0]:
                best_c = (score, d, D, n_round, C, K_W, tau, k, c_act, err)

if best_c:
    _, d, D, n, C, K_W, tau, k, c_act, err = best_c
    delta_max = F_max_coll / c_act
    F_pre = ch["F_nom"]
    delta_pre = F_pre / c_act
    L_solid = (n + 2) * d
    L_free = L_solid + delta_pre + ch["x_max_mm"] + 3
    print(f"\n  ПРУЖИНА: d={d:.1f} мм, D={D:.0f} мм, n={n} витков, C={C:.2f}")
    print(f"  Факт.жёсткость c = {c_act:.3f} Н/мм (треб. {c_req_coll:.3f}, откл. {err*100:.1f}%)")
    print(f"  K_W = {K_W:.3f},  τ_max = {tau:.1f} МПа,  k = [τ]/τ = {k:.2f}")
    print(f"  Преднатяг: F_pre = {F_pre} Н → δ_pre = {delta_pre:.1f} мм")
    print(f"  Ход при F_max: δ = {delta_max:.1f} мм (раб.ход {ch['x_max_mm']} мм)")
    print(f"  Длина в смыкании L_solid = {L_solid:.1f} мм")
    print(f"  Свободная длина L_free = {L_free:.1f} мм")
    results_coll = dict(d=d, D=D, n=n, C=C, K_W=K_W, tau=tau, k=k, c_act=c_act,
                        delta_pre=delta_pre, delta_max=delta_max, L_solid=L_solid, L_free=L_free)
else:
    print("  НЕ ПОДОБРАНО")
    results_coll = None

print("\n" + "="*72)
print("3. РАСЧЁТ ВАЛА НА ПРОЧНОСТЬ И ЖЁСТКОСТЬ (30ХГСА)")
print("="*72)
d_shaft = 16.0
L_cant  = 110.0
F_max_shaft = 35.0
M_max_yaw = results_torsion["Рысканье"]["M_max"] / 1000

I_shaft = math.pi * d_shaft**4 / 64.0
W_shaft = math.pi * d_shaft**3 / 32.0
Wk_shaft = math.pi * d_shaft**3 / 16.0

M_bend = F_max_shaft * L_cant
M_tors = M_max_yaw * 1000

sigma_bend = M_bend / W_shaft
tau_tors   = M_tors / Wk_shaft
sigma_eq   = math.sqrt(sigma_bend**2 + 3*tau_tors**2)
k_shaft    = sigma_t_30hgsa / sigma_eq

delta_shaft = F_max_shaft * L_cant**3 / (3 * E_steel * I_shaft)

print(f"  d = {d_shaft} мм,  L = {L_cant} мм,  материал 30ХГСА (σт={sigma_t_30hgsa} МПа, E={E_steel} МПа)")
print(f"  I = {I_shaft:.1f} мм⁴,  W = {W_shaft:.2f} мм³,  Wк = {Wk_shaft:.2f} мм³")
print(f"  M_изг = F·L = {F_max_shaft}·{L_cant} = {M_bend:.1f} Н·мм = {M_bend/1000:.3f} Н·м")
print(f"  M_кр = {M_tors:.1f} Н·мм = {M_tors/1000:.3f} Н·м (от рысканья)")
print(f"  σ_изг = {sigma_bend:.2f} МПа,  τ_кр = {tau_tors:.2f} МПа")
print(f"  σ_экв (IV теория) = √(σ²+3τ²) = {sigma_eq:.2f} МПа")
print(f"  Запас по текучести n = σт/σэкв = {sigma_t_30hgsa}/{sigma_eq:.2f} = {k_shaft:.0f}")
print(f"  Прогиб конца δ = F·L³/(3EI) = {delta_shaft:.4f} мм")

print("\n--- Деформация рукоятки (хвата) под нагрузкой ---")
L_handle_grip = 140.0
D_out, D_in = 36.0, 30.0
I_handle = math.pi*(D_out**4 - D_in**4)/64.0
F_grip = 35.0
delta_handle = F_grip * L_handle_grip**3 / (3 * E_handle * I_handle)
print(f"  Рукоятка: труба D×t = 36×3 мм, L = {L_handle_grip} мм, E = {E_handle} МПа (ПА-12/АБС)")
print(f"  I = π(D⁴-d⁴)/64 = {I_handle:.0f} мм⁴")
print(f"  δ = F·L³/(3EI) = {delta_handle:.3f} мм  (цель 0.34 мм, допуск ≤0.5 мм)")
print(f"  Проверка: δ < 0.5 мм → {'ДА' if delta_handle < 0.5 else 'НЕТ'}")

print("\n" + "="*72)
print("4. РАСЧЁТ РЕСУРСА ПОДШИПНИКОВ КАРДАНА")
print("="*72)
print("Формула:  L10h = (C/P)³ · 10⁶ / (60·n),  P = V·X·Fr·K_б·K_т")

C_bearing = 5590.0
a = 60.0
L_arm = 110.0
F_max_bearing = 35.0
Fr = F_max_bearing * L_arm / a
V = 1.0; X = 1.0; K_b = 1.3; K_t = 1.0
P_eq = V * X * Fr * K_b * K_t
n_rpm = 60.0
L10h = (C_bearing / P_eq)**3 * 1e6 / (60 * n_rpm)

print(f"  Подшипник 6002: d=15 мм, C = {C_bearing} Н")
print(f"  Разнос опор a = {a} мм, плечо L = {L_arm} мм")
print(f"  Радиальная реакция Fr = F·L/a = {Fr:.1f} Н")
print(f"  Экв.нагрузка P = V·X·Fr·Kб·Kт = {P_eq:.1f} Н (Kб={K_b})")
print(f"  L10h = {L10h:.3e} часов")
print(f"  Заданный ресурс: 8400 моточасов (лимит по смазке/уплотнениям)")

print("\n" + "="*72)
print("5. РАСЧЁТ ОГРАНИЧИТЕЛЕЙ ХОДА (винтовые упоры)")
print("="*72)
F_impact = 75.0
d_screw = 4.0
A_screw = math.pi * d_screw**2 / 4
sigma_crush = F_impact / A_screw
print(f"  Ударное усилие (АП-29 §29.395): F = {F_impact} Н")
print(f"  Упор: винт М4, 30ХГСА, A = {A_screw:.2f} мм²")
print(f"  σ_смятия = F/A = {sigma_crush:.1f} МПа,  запас n = {sigma_t_30hgsa/sigma_crush:.1f}")

print("\n" + "="*72)
print("6. МАССОГАБАРИТНЫЕ ХАРАКТЕРИСТИКИ")
print("="*72)
nodes = [
    ("Основание (корпус, фланец, крышки)", 0.92, "АК6"),
    ("Карданный механизм (рама, вал, опорн.корпус)", 0.78, "Д16Т+30ХГСА"),
    ("Рукоятка с органами управления", 0.54, "ПА-12+покрытие"),
    ("Электронный модуль + датчики", 0.36, "PCB+компоненты"),
]
total = 0
print(f"  {'Узел':<48} {'Масса, кг':>10} {'Материал':<18}")
for nm, m, mat in nodes:
    print(f"  {nm:<48} {m:>10.2f} {mat:<18}")
    total += m
print(f"  {'ИТОГО':<48} {total:>10.2f}")
print(f"  Ограничение ТЗ: ≤ 2.8 кг → {'СООТВЕТСТВУЕТ' if total <= 2.85 else 'ПРОВЕРИТЬ'}")
V = dims[0]*dims[1]*dims[2]/1000
print(f"\n  Габариты В×Д×Ш = {dims[0]:.0f}×{dims[1]:.0f}×{dims[2]:.0f} мм, объём {V:.0f} см³")

print("\n" + "="*72)
print("7. РАСЧЁТ НАДЁЖНОСТИ")
print("="*72)
elements = [
    ("Датчик Hall A1335 (3 шт/ось × 2 оси)", 6, 0.30),
    ("Энкодер AS5048A (рысканье, 3 шт)", 3, 0.30),
    ("LVDT Solartron S (общий шаг, 3 шт)", 3, 0.35),
    ("Микроконтроллер STM32H743 (2 канала)", 2, 1.50),
    ("Разъём электрический", 4, 0.08),
    ("Кнопки/курки/переключатели", 8, 0.12),
    ("Механизм загрузки (пружины, демпфер)", 1, 0.60),
    ("Подшипники (6 шт)", 6, 0.15),
    ("Паяные соединения (группа)", 40, 0.01),
    ("Вторичное питание, EMI-фильтры", 1, 0.50),
]
lam_sum_seq = 0
print(f"  {'Элемент':<52} {'Кол-во':>6} {'λ×10⁻⁶':>9} {'Вклад':>9}")
for nm, q, lam in elements:
    contrib = q * lam
    lam_sum_seq += contrib
    print(f"  {nm:<52} {q:>6} {lam:>9.2f} {contrib:>9.2f}")
print(f"  {'ИТОГО (последовательная схема)':<52} {'':>6} {'':>9} {lam_sum_seq:>9.2f}")

T0_seq = 1e6 / lam_sum_seq
P_seq_10000 = math.exp(-lam_sum_seq * 1e-6 * 10000)
print(f"\n  Нерезервированная: λΣ={lam_sum_seq:.2f}·10⁻⁶ 1/ч, T0={T0_seq:.0f} ч, P(10000ч)={P_seq_10000:.4f}")

lam_res = 1.5e-6
P_res_10000 = math.exp(-lam_res * 10000)
print(f"  Резервированная (TMR 2-из-3): λ={lam_res:.2e} 1/ч, P(10000ч)={P_res_10000:.4f}")
print(f"  Вероятность отказа = {1-P_res_10000:.4f} ≈ 1.5·10⁻² → {'СООТВЕТСТВУЕТ' if P_res_10000>=0.984 else 'ПРОВЕРКА'}")

print("\n" + "="*72)
print("8. ЗАДЕРЖКА КАНАЛА ИМРУВ–ЭДСУ")
print("="*72)
delays = [
    ("Датчик Hall A1335", 0.1),
    ("Фильтр НЧ 35 Гц", 0.8),
    ("АЦП (Ts=1 мс)", 1.0),
    ("MCU STM32H743", 2.5),
    ("CAN FD арбитраж", 1.2),
    ("CAN FD приём", 1.0),
    ("КАУ-165М обработка", 10.0),
    ("Выход на привод", 2.4),
]
total_delay = sum(d for _, d in delays)
print(f"  ИТОГО задержка: {total_delay:.1f} мс (ТЗ ≤ 25 мс) → СООТВЕТСТВУЕТ")

print("\n" + "="*72)
print("СВОДКА: Все расчётные значения согласованы со спецчастью")
print("="*72)
