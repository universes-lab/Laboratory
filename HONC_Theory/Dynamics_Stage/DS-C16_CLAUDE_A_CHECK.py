#!/usr/bin/env python3
"""DS-C16 · Claude_A · 27.12.2026 · рождение Qf из Qc/Qt: что может выбрать сторону σ и первый такт.

Часть G — геометрия родителя Q1 (Qc/Qt) и латчера Q2, рогатый тор внешнего радиуса R (трубка a=R/2):
  тор: ось z, f(x,y,z) = (√(x²+y²) − a)² + z² − a²  (f<0 — открытое тело);
  кольцо Q1: радиус R, плоскость xz, центр в центре тора (соцентрично);
  кольцо Q2: тот же радиус, центр d = σ·R·x̂ (тор сдвинут вдоль кольца на R), проходит касп.
Часть S — какие наборы признаков родителя (и окружения) допускают знаково-однозначный σ при ковариантности
  относительно симметрий исходной геометрии (D2h); ковариантные кандидаты правила и их два продолжения λ=±1.
Часть K — три камеры Келли и сдвиг на один родительский кадр для каждого кандидата; различающая сила.
Часть A — адресная модель C13 (Г-ЧЕР, условная): G−1/G0/G1/G2 одиночного рождения, зеркальный контрпример,
  рождение рядом с Qf (впереди/позади/далеко/нет) с раздельными «адрес доступен / касание / сцепка».
Q3, силы, энергия, скорость, спин, законы [Мост] не используются. Направленный «пинок» не назначается:
  направленное воздействие e — только перебираемый бинарный признак-кандидат.
Запуск: python3 -I DS-C16_CLAUDE_A_CHECK.py (стандартная библиотека, детерминирован).
"""
import itertools
import math

ok_all = []
R = 1.0
A_TUBE = R / 2


def say(*a):
    print(*a, flush=True)


def head(s):
    say("\n" + "=" * 78 + "\n" + s + "\n" + "=" * 78)


def check(name, cond):
    ok_all.append(bool(cond))
    say(("  [OK] " if cond else "  [FAIL] ") + name)


def ftor(p):
    x, y, z = p
    return (math.hypot(x, y) - A_TUBE) ** 2 + z * z - A_TUBE ** 2


def ring_pts(c, n, K=+1, plane="xz"):
    """Кольцо радиуса R с центром c в плоскости xz; K=+1 — обход по правилу правой руки вокруг +y."""
    pts = []
    for i in range(n):
        th = 2 * math.pi * i / n
        if plane == "xz":
            pts.append((c[0] + R * math.cos(th), c[1], c[2] - K * R * math.sin(th)))
    return pts


def core_pts(n, T=+1):
    """Образующая (средняя) окружность тора радиуса a в плоскости xy; T=+1 — обход вокруг +z."""
    return [(A_TUBE * math.cos(2 * math.pi * i / n), T * A_TUBE * math.sin(2 * math.pi * i / n), 0.0) for i in range(n)]


def gauss_link(c1, c2):
    n1, n2 = len(c1), len(c2)
    s = 0.0
    for i in range(n1):
        p, q = c1[i], c1[(i + 1) % n1]
        m1 = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2)
        d1 = (q[0] - p[0], q[1] - p[1], q[2] - p[2])
        for j in range(n2):
            u, v = c2[j], c2[(j + 1) % n2]
            m2 = ((u[0] + v[0]) / 2, (u[1] + v[1]) / 2, (u[2] + v[2]) / 2)
            d2 = (v[0] - u[0], v[1] - u[1], v[2] - u[2])
            r = (m1[0] - m2[0], m1[1] - m2[1], m1[2] - m2[2])
            cr = (d1[1] * d2[2] - d1[2] * d2[1], d1[2] * d2[0] - d1[0] * d2[2], d1[0] * d2[1] - d1[1] * d2[0])
            rr = math.sqrt(r[0] ** 2 + r[1] ** 2 + r[2] ** 2)
            s += (r[0] * cr[0] + r[1] * cr[1] + r[2] * cr[2]) / rr ** 3
    return s / (4 * math.pi)


# =========================================================================
head("G. Геометрия родителя Qc/Qt и латчера: контакты, линия смещения, симметрии, знак L")
N = 20000
q1 = ring_pts((0, 0, 0), N)
fq1 = [ftor(p) for p in q1]
zeros = [i for i, v in enumerate(fq1) if v < 1e-9]
clusters = sorted({round(q1[i][0], 3) for i in zeros})
say(f"  кольцо Q1: min f = {min(fq1):.2e}; точки касания x = {clusters}; f>0 вне них — {all(v > 0 for i, v in enumerate(fq1) if i not in zeros)}")
check("Q1 (Qc/Qt): соцентричное меридиональное кольцо касается регулярной поверхности тора ровно в двух противоположных точках (±R, 0, 0)",
      min(fq1) > -1e-12 and clusters == [-1.0, 1.0])
res = {}
for lab, c in (("+x", (R, 0, 0)), ("−x", (-R, 0, 0)), ("+z", (0, 0, R)), ("−z", (0, 0, -R))):
    pts = ring_pts(c, N)
    fv = [ftor(p) for p in pts]
    res[lab] = (min(fv), sum(1 for v in fv if abs(v) < 1e-9))
    say(f"  кольцо Q2 с центром {lab}: min f = {min(fv):+.3e}  (точек на поверхности: {res[lab][1]})")
check("смещение d = ±R·x̂ (перпендикулярно оси тора в плоскости кольца): кольцо проходит только касп, тело не задето",
      all(res[k][0] > -1e-12 and res[k][1] == 1 for k in ("+x", "−x")))
check("смещение вдоль оси тора (±z) вводит кольцо в тело (min f < 0): линия смещения единственна, знак σ — нет",
      all(res[k][0] < -1e-3 for k in ("+z", "−z")))

D2h = {"E": (1, 1, 1), "C2x": (1, -1, -1), "C2y": (-1, 1, -1), "C2z": (-1, -1, 1),
       "i": (-1, -1, -1), "σx": (-1, 1, 1), "σy": (1, -1, 1), "σz": (1, 1, -1)}


def det(M):
    return M[0] * M[1] * M[2]


tor_samples = []
for i in range(60):
    for j in range(60):
        u, v = 2 * math.pi * i / 60, 2 * math.pi * j / 60
        rho = A_TUBE + A_TUBE * math.cos(v)
        tor_samples.append((rho * math.cos(u), rho * math.sin(u), A_TUBE * math.sin(v)))
resid = {}
for g, M in D2h.items():
    rt = max(abs(ftor((M[0] * p[0], M[1] * p[1], M[2] * p[2]))) for p in tor_samples)
    rr = max(abs((M[0] * p[0]) ** 2 + (M[2] * p[2]) ** 2 - R * R) + abs(M[1] * p[1]) for p in q1[::50])
    resid[g] = max(rt, rr)
flip_d = [g for g, M in D2h.items() if M[0] == -1]
say(f"  невязка образа тора и кольца Q1 под 8 элементами D2h: max {max(resid.values()):.1e}; меняют знак d: {flip_d}")
check("все 8 элементов D2h сохраняют неориентированную геометрию Q1; 4 из них (C2y, C2z, i, σx) переводят d → −d",
      max(resid.values()) < 1e-12 and flip_d == ["C2y", "C2z", "i", "σx"])

NL = 360
Lq1 = gauss_link(ring_pts((0, 0, 0), NL), core_pts(NL))
say(f"  L(кольцо Q1, образующая тора) = {Lq1:+.4f}")
Ltab = {}
for s, K, T in itertools.product((1, -1), repeat=3):
    L = gauss_link(ring_pts((s * R, 0, 0), NL, K), core_pts(NL, T))
    chi = K * T * s  # χ = sign[(n_K × n_T)·d], n_K = K·ŷ, n_T = T·ẑ (конвенция LS-D08)
    Ltab[(s, K, T)] = (L, chi)
say("  L(кольцо Q2, образующая) по интегралу Гаусса и χ = sign[(n_K×n_T)·d]:")
for (s, K, T), (L, chi) in Ltab.items():
    say(f"    σ={s:+d} K={K:+d} T={T:+d}:  L = {L:+.4f},  χ = {chi:+d}")
check("у Q1 L = 0; у Q2 |L| = 1 и знак L совпадает с χ = σ·K·T: при сохранённых собственных порядках L и класс меняются вместе с σ",
      abs(Lq1) < 1e-3 and all(abs(abs(L) - 1) < 2e-2 and round(L) == chi for L, chi in Ltab.values()))

# =========================================================================
head("S. Выводим ли σ из признаков родителя и окружения (ковариантность относительно D2h)")
# признаки: (имя, тип, ось): 'p' — полярный вектор, 'a' — аксиальный (псевдовектор), 's' — псевдоскаляр
FEAT = {"T": ("a", 2), "K": ("a", 1), "Ωc": ("a", 2), "Ωt": ("a", 1), "χ1": ("s", None), "Z1": ("p", 0),
        "ex": ("p", 0), "ey": ("p", 1), "ez": ("p", 2), "rn": ("p", 0)}
DESC = {"T": "порядок тора (вокруг оси z)", "K": "порядок кольца (вокруг нормали y)",
        "Ωc": "меридиональное вращение кольца Qc (вокруг вертикали = оси тора)",
        "Ωt": "меридиональное вращение тора Qt (вокруг вертикали = нормали кольца)",
        "χ1": "класс XYZ/YXZ как собственная метка Q1", "Z1": "знаковая виртуальная ось Z у Q1 (вдоль x)",
        "ex": "направленное воздействие вдоль линии контактов x", "ey": "воздействие вдоль нормали кольца y",
        "ez": "воздействие вдоль оси тора z", "rn": "сосед Qf на линии x (впереди/позади)"}


def act(g, f, val):
    M = D2h[g]
    typ, ax = FEAT[f]
    if typ == "p":
        return M[ax] * val
    if typ == "a":
        return det(M) * M[ax] * val
    return det(M) * val


def stabilizer(data):
    return [g for g in D2h if all(act(g, f, v) == v for f, v in data.items())]


rows = [
    ("только геометрия (оси — прямые, без знаков)", {}),
    ("+ порядок тора T", {"T": 1}),
    ("+ порядок кольца K", {"K": 1}),
    ("+ оба порядка K, T", {"K": 1, "T": 1}),
    ("+ K, T и меридиональное вращение Qc", {"K": 1, "T": 1, "Ωc": 1}),
    ("+ K, T и меридиональное вращение Qt", {"K": 1, "T": 1, "Ωt": 1}),
    ("+ K, T и класс χ1 (метка)", {"K": 1, "T": 1, "χ1": 1}),
    ("+ знаковая ось Z1 родителя", {"Z1": 1}),
    ("+ воздействие e вдоль x", {"ex": 1}),
    ("+ воздействие e вдоль y", {"ey": 1}),
    ("+ воздействие e вдоль z", {"ez": 1}),
    ("+ T и воздействие вдоль y", {"T": 1, "ey": 1}),
    ("+ K и воздействие вдоль z", {"K": 1, "ez": 1}),
    ("+ K, T и воздействие вдоль x", {"K": 1, "T": 1, "ex": 1}),
    ("+ сосед Qf на линии x", {"rn": 1}),
    ("+ K, T, χ1 и воздействие вдоль x", {"K": 1, "T": 1, "χ1": 1, "ex": 1}),
]
S_res = {}
for name, data in rows:
    st = stabilizer(data)
    fl = [g for g in st if D2h[g][0] == -1]
    S_res[name] = fl
    say(f"  {name:48s} стабилизатор {','.join(st):24s} → " +
        (f"σ НЕ выводится: {fl[0]} сохраняет данные и меняет σ" if fl else "знаковый σ допустим"))
check("без направленного признака σ не выводится: геометрия, порядок одного или обоих носителей, меридиональное вращение Qc/Qt",
      all(S_res[r[0]] for r in rows[:6]))
check("контрпример для полного набора K, T (Qc и Qt): инверсия i сохраняет геометрию и оба собственных порядка, но d → −d",
      S_res[rows[3][0]] == ["i"] and S_res[rows[4][0]] == ["i"] and S_res[rows[5][0]] == ["i"])
check("знаковый σ допустим только при признаке, не инвариантном к i: χ1 (вместе с K,T), Z1, e вдоль x, T+e_y, K+e_z, сосед на x",
      all(not S_res[r[0]] for r in rows[6:9] + rows[11:]) and S_res[rows[9][0]] and S_res[rows[10][0]])

RULES = {
    "ВНЕШ": lambda D: D["ex"],
    "ВН-Z": lambda D: D["Z1"],
    "ВН-χ": lambda D: D["χ1"] * D["K"] * D["T"],
    "СОВМ-T": lambda D: -D["T"] * D["ey"],
    "СОВМ-K": lambda D: D["K"] * D["ez"],
    "СОСЕД": lambda D: D["rn"],
}
RDESC = {"ВНЕШ": "внешний: σ = λ·sign(e_x), воздействие вдоль линии контактов",
         "ВН-Z": "внутренний: σ = λ·sign(Z1), знаковая виртуальная ось родителя",
         "ВН-χ": "внутренний: σ = λ·χ1·K·T, унаследованный класс при сохранённых порядках",
         "СОВМ-T": "совместный: d ∥ λ·(n_T × e), поперечное воздействие вдоль нормали кольца",
         "СОВМ-K": "совместный: d ∥ λ·(n_K × e), поперечное воздействие вдоль оси тора",
         "СОСЕД": "соседский: σ = λ·sign(r_N), к соседу (λ=+1) или от него (λ=−1)",
         "НЕТ": "без направленного признака"}
for k, v in RDESC.items():
    say(f"  {k:7s} — {v}")
PROBE = {"искусственный e_x·K·T": lambda D: D["ex"] * D["K"] * D["T"]}
base = {"T": 1, "K": 1, "Ωc": 1, "Ωt": 1, "χ1": 1, "Z1": 1, "ex": 1, "ey": 1, "ez": 1, "rn": 1}
combos = []
for vals in itertools.product((1, -1), repeat=len(base)):
    combos.append(dict(zip(base, vals)))


def covariant(rule):
    for D in combos[::7]:
        for g in D2h:
            gD = {f: act(g, f, v) for f, v in D.items()}
            if rule(gD) != D2h[g][0] * rule(D):
                return False
    return True


for nm_, rl in RULES.items():
    say(f"  кандидат {nm_:7s}: ковариантен — {covariant(rl)}; λ=−1 — тоже ковариантен: {covariant(lambda D, rl=rl: -rl(D))}")
for nm_, rl in PROBE.items():
    say(f"  проба   {nm_}: ковариантна — {covariant(rl)}")
check("шесть кандидатов ковариантны, причём каждый вместе со знаком λ=+1 и λ=−1: посылки дают два ковариантных продолжения",
      all(covariant(r) and covariant(lambda D, r=r: -r(D)) for r in RULES.values()))
check("«искусственный знак» e_x·K·T не ковариантен (меняется при повороте C2z): такой выбор σ отвергается",
      not covariant(PROBE["искусственный e_x·K·T"]))

PROPER = [g for g in D2h if det(D2h[g]) == 1]
st_pr = [g for g in PROPER if all(act(g, f, v) == v for f, v in {"K": 1, "T": 1}.items())]
chiral = lambda D: D["K"] * D["T"]


def covariant_on(rule, group):
    return all(rule({f: act(g, f, v) for f, v in D.items()}) == D2h[g][0] * rule(D) for D in combos[::7] for g in group)


Lnew = {(K, T): (K * T * (1 * K * T)) for K in (1, -1) for T in (1, -1)}
say(f"  только собственные повороты {PROPER}: стабилизатор (K,T) = {st_pr}; правило σ = λ·K·T ковариантно к поворотам — "
    f"{covariant_on(chiral, PROPER)}, к зеркалам — {covariant_on(chiral, list(D2h))}")
say(f"  при σ = λ·K·T (λ=+1) знак зацепления новорождённого L = σ·K·T = {sorted(set(Lnew.values()))} для всех четырёх (K,T)")
check("в нехиральной теории порядки K,T не дают σ (инверсия); в хиральной (фиксированный λ) дают σ = λ·K·T — новый постулат знака",
      st_pr == ["E"] and covariant_on(chiral, PROPER) and not covariant_on(chiral, list(D2h)))
check("следствие хирального правила: у всех новорождённых Qf один и тот же знак L = λ (один класс), независимо от порядков родителя",
      set(Lnew.values()) == {1})

Rp = {"Qc": D2h["C2z"], "Qt": D2h["C2y"]}
say(f"  доворот на ±180° вокруг вертикали: Qc — вокруг z, матрица {Rp['Qc']}; Qt — вокруг y, матрица {Rp['Qt']}; R(+π) = R(−π)")
dov = {}
for q, g in (("Qc", "C2z"), ("Qt", "C2y")):
    dov[q] = {f: act(g, f, 1) for f in ("K", "T", "Z1", "χ1")}
    say(f"    {q}: внешнее чтение после одного кадра доворота: K→{dov[q]['K']:+d}, T→{dov[q]['T']:+d}, Z1→{dov[q]['Z1']:+d}, χ1→{dov[q]['χ1']:+d}")
check("знак доворота (кандидат XYZ/YXZ) не меняет ни одного положения: R(+π)=R(−π); за кадр у Qc обращается K, у Qt — T",
      dov["Qc"] == {"K": -1, "T": 1, "Z1": -1, "χ1": 1} and dov["Qt"] == {"K": 1, "T": -1, "Z1": -1, "χ1": 1})

# =========================================================================
head("K. Три камеры Келли и сдвиг на один кадр родителя: σ сохраняется (S) или меняется (F)")
mat = ("T", "K", "Ωc", "Ωt", "χ1", "Z1")


def mirror(g, D):
    return {f: act(g, f, v) for f, v in D.items()}


CAMS = {
    "1: противоположное воздействие": lambda D: {**D, "ex": -D["ex"], "ey": -D["ey"], "ez": -D["ez"]},
    "2a: обращён порядок кольца K": lambda D: {**D, "K": -D["K"]},
    "2b: обращён порядок тора T": lambda D: {**D, "T": -D["T"]},
    "2c: обращены оба порядка": lambda D: {**D, "K": -D["K"], "T": -D["T"]},
    "2d: зеркало σy всей сцены": lambda D: mirror("σy", D),
    "2e: зеркало σx всей сцены": lambda D: mirror("σx", D),
    "3: сосед впереди ↔ позади": lambda D: {**D, "rn": -D["rn"]},
    "П-Qc: кадр родителя +1": lambda D: {**D, **{f: act("C2z", f, D[f]) for f in mat}},
    "П-Qt: кадр родителя +1": lambda D: {**D, **{f: act("C2y", f, D[f]) for f in mat}},
}
CANDS = list(RULES) + ["НЕТ"]
sig = {}
D0 = dict(base)
for cam, tf in CAMS.items():
    D1 = tf(D0)
    row = []
    for c in CANDS:
        if c == "НЕТ":
            row.append("U")
        else:
            row.append("S" if RULES[c](D1) == RULES[c](D0) else "F")
    sig[cam] = row
say("  " + " " * 36 + "".join(f"{c:8s}" for c in CANDS) + "классов")
for cam, row in sig.items():
    say(f"  {cam:36s}" + "".join(f"{x:8s}" for x in row) + f"{len(set(row))}")
check("камера 1 отделяет внешний и совместные кандидаты (F) от внутренних и соседского (S)",
      sig["1: противоположное воздействие"] == ["F", "S", "S", "F", "F", "S", "U"])
check("камера 2: обращение одного порядка меняет σ у внутреннего χ и у совместного кандидата с этим порядком; обращение обоих — только у совместных",
      sig["2a: обращён порядок кольца K"] == ["S", "S", "F", "S", "F", "S", "U"]
      and sig["2b: обращён порядок тора T"] == ["S", "S", "F", "F", "S", "S", "U"]
      and sig["2c: обращены оба порядка"] == ["S", "S", "S", "F", "F", "S", "U"])
check("зеркало σy не равно обращению порядка: при ковариантном правиле зеркальная сцена даёт тот же σ (d лежит в плоскости зеркала)",
      sig["2d: зеркало σy всей сцены"] == ["S"] * 6 + ["U"])
check("зеркало σx (d → −d) меняет σ у всех ковариантных кандидатов сразу: зеркала камер не различают, различают обращения порядков",
      sig["2e: зеркало σx всей сцены"] == ["F"] * 6 + ["U"])
hist528 = [c for i, c in enumerate(CANDS[:-1]) if sig["2a: обращён порядок кольца K"][i] == "S" and sig["2b: обращён порядок тора T"][i] == "S"]
say(f"  КВ 528 (XYZ и YXZ летят в одну сторону) при прочтении «смена класса = обращение одного порядка»: совместимы {hist528}")
check("исторический образ КВ 528 совместим с ВНЕШ, ВН-Z, СОСЕД и противоречит ВН-χ (совместные — лишь при обращении «другого» порядка)",
      hist528 == ["ВНЕШ", "ВН-Z", "СОСЕД"])
check("камера 3 отделяет только соседский кандидат",
      sig["3: сосед впереди ↔ позади"] == ["S"] * 5 + ["F", "U"])
check("сдвиг на один кадр: у Qc меняется σ внутренних и K×e, у Qt — внутренних и T×e (каноническое различие Qc/Qt)",
      sig["П-Qc: кадр родителя +1"] == ["S", "F", "F", "S", "F", "S", "U"]
      and sig["П-Qt: кадр родителя +1"] == ["S", "F", "F", "F", "S", "S", "U"])
best_single = max(len(set(r)) for r in sig.values())
pairs = {}
for a, b in itertools.combinations(sig, 2):
    keys = [(sig[a][i], sig[b][i]) for i in range(len(CANDS))]
    pairs[(a, b)] = len(set(keys))
best_pair = max(pairs.values())
pq = pairs[("П-Qc: кадр родителя +1", "П-Qt: кадр родителя +1")]
say(f"  одиночный парный контроль даёт не больше {best_single} классов из {len(CANDS)}; лучшие пары — {best_pair} классов")
say(f"  сдвиг на один кадр, выполненный для Qc и для Qt: {pq} классов")
say(f"  пар с {best_pair} классами: {sum(1 for v in pairs.values() if v == best_pair)} из {len(pairs)}; ни одна пара не разделяет все {len(CANDS)}")
keyQ = [(sig["П-Qc: кадр родителя +1"][i], sig["П-Qt: кадр родителя +1"][i]) for i in range(len(CANDS))]
grp = {}
for c, k in zip(CANDS, keyQ):
    grp.setdefault(k, []).append(c)
say("  классы сдвига на кадр (Qc, Qt): " + "; ".join(f"{a}{b}: {','.join(v)}" for (a, b), v in grp.items()))
check("одиночный бинарный контроль различает не больше 3 классов; сдвиг на кадр для Qc и Qt — один из лучших (5 классов), без назначения e",
      best_single == 3 and pq == best_pair == 5)

FT = {"первый такт всегда 2D": "same", "первый такт всегда 1D": "same",
      "первый такт чередуется с кадром родителя": "changed"}
outc = set()
for q in ("П-Qc: кадр родителя +1", "П-Qt: кадр родителя +1"):
    for i, c in enumerate(CANDS[:-1]):
        for ft, dl in FT.items():
            outc.add((sig[q][i], dl))
say(f"  сдвиг на кадр, исходы (σ, задержка первого перепредъявления): {sorted(outc)}")
check("пространственный признак, выбирающий σ, не действует на метку такта: все 4 исхода (σ S/F × задержка та же/иная) совместимы",
      len(outc) == 4)

# =========================================================================
head("A. Адресная модель C13: одиночное рождение, зеркальный контрпример, рождение рядом с Qf")
LET = "ABCDEFGHIJ"
ORD = ("2D", "1D")


def nm(a):
    return LET[a] if 0 <= a < len(LET) else f"#{a}"


def Q1(t):
    return dict(kind="Q1", t=t)


def QF(t, s, first="2D"):
    return dict(kind="Qf", t=t, s=s, ptr=ORD.index(first), host=None, nt=0)


def span(q):
    return frozenset({q["t"]}) if q["kind"] == "Q1" or q["s"] == 0 else frozenset({q["t"], q["t"] + q["s"]})


def fsl(Q):
    return [k for k in Q if Q[k]["kind"] == "Qf"]


def guests(Q, h):
    return [g for g in fsl(Q) if Q[g]["host"] == h]


def coincides(Q, k):
    return Q[k]["s"] != 0 and any(span(Q[j]) == span(Q[k]) for j in fsl(Q) if j != k and Q[j]["s"] != 0)


def admissible(Q):
    ts = [Q[k]["t"] for k in Q]
    if len(set(ts)) != len(ts):
        return False, "два тора в одной ячейке"
    for k in fsl(Q):
        h = Q[k]["host"]
        if h is not None and (abs(Q[h]["t"] - Q[k]["t"]) != 1 or Q[k]["s"] != Q[h]["t"] - Q[k]["t"]):
            return False, f"кольцо {k} не проходит касп {h}"
        if len(guests(Q, k)) > 1:
            return False, f"в каспе {k} два чужих кольца"
        if coincides(Q, k):
            return False, f"кольцо {k} совпадает с другим"
    return True, ""


def contacts(Q):
    out = []
    for g in fsl(Q):
        q = Q[g]
        if q["host"] is None and q["s"] != 0:
            for h in fsl(Q):
                if h != g and Q[h]["t"] == q["t"] + q["s"] and not guests(Q, h) and Q[h]["host"] != g:
                    out.append((g, h))
    return out


def step(Q, latch):
    rec = dict(formed=[], moved=[], ev1=[])
    if latch:
        for g, h in contacts(Q):
            Q[g]["host"] = h
            rec["formed"].append(f"{g}→{h}")
    ev = {k: ORD[Q[k]["ptr"]] for k in fsl(Q)}
    mov = {k: Q[k]["t"] + Q[k]["s"] for k in fsl(Q) if ev[k] == "2D" and Q[k]["s"] != 0}
    old = {k: Q[k].get("s") for k in Q}
    for k, tg in mov.items():
        Q[k]["t"] = tg
    for g in fsl(Q):
        if Q[g]["host"] is not None:
            Q[g]["s"] = Q[Q[g]["host"]]["t"] - Q[g]["t"]
    free = [k for k in mov if Q[k]["host"] is None]
    for k in free:
        Q[k]["s"] = -old[k]
    for k in [k for k in free if coincides(Q, k)]:
        Q[k]["s"] = 0
    for k in fsl(Q):
        if ev[k] == "1D":
            rec["ev1"].append(k)
            if Q[k]["host"] is None and Q[k]["s"] == 0:
                opts = []
                for sg in (1, -1):
                    Q[k]["s"] = sg
                    if not coincides(Q, k):
                        opts.append(sg)
                Q[k]["s"] = opts[0] if len(opts) == 1 else 0
    for k in fsl(Q):
        Q[k]["ptr"] = 1 - Q[k]["ptr"]
        Q[k]["nt"] += 1
    rec["moved"] = sorted(mov)
    return rec, admissible(Q)


def history(init, births, n0, n1, latch=True):
    Q = {k: dict(v) for k, v in init.items()}
    fr, ac = {n0: {k: dict(v) for k, v in Q.items()}}, {}
    ok, why = admissible(Q)
    if not ok:
        return fr, ac, (n0 - 1, why)
    for n in range(n0, n1):
        rec, (ok, why) = step(Q, latch)
        ac[n] = rec
        for name, sg, first in births.get(n + 1, []):
            Q[name] = QF(Q[name]["t"], sg, first)
            rec.setdefault("born", []).append(name)
        if ok:
            ok, why = admissible(Q)
        if not ok:
            return fr, ac, (n, why)
        fr[n + 1] = {k: dict(v) for k, v in Q.items()}
    return fr, ac, None


def pres(Q):
    out = []
    for q in sorted(Q.values(), key=lambda q: q["t"]):
        if q["kind"] == "Q1":
            out.append(f"квантрон@{nm(q['t'])}")
        else:
            r = "смято" if q["s"] == 0 else "–".join(nm(a) for a in sorted(span(q)))
            out.append(f"тор@{nm(q['t'])} кольцо {r}")
    return tuple(out)


def org(Q):
    out = []
    for k in sorted(Q, key=lambda k: Q[k]["t"]):
        q = Q[k]
        if q["kind"] == "Q1":
            out.append(f"{k}: Q1, собственный порядок не задан")
        else:
            side = {1: "+", -1: "−", 0: "смято"}[q["s"]]
            out.append(f"{k}: Qf, кольцо на стороне {side}, след. {ORD[q['ptr']]}, тактов {q['nt']}")
    return "; ".join(out)


def reflect(Q, t0):
    out = {}
    for k, q in Q.items():
        q2 = dict(q)
        q2["t"] = 2 * t0 - q["t"]
        if q["kind"] == "Qf":
            q2["s"] = -q["s"]
        out[k] = q2
    return out


t0 = 2
lone = {}
for sg, f in itertools.product((1, -1), ORD):
    lone[(sg, f)] = history({"H": Q1(t0)}, {0: [("H", sg, f)]}, -1, 3)
say("  Одиночное рождение в C (G−1: квантрон@C); σ=±1, первый такт 2D/1D:")
for (sg, f), (fr, ac, fail) in lone.items():
    say(f"   σ={sg:+d}, первый такт {f}:")
    for n in range(-1, 3):
        acts = ac.get(n, {})
        born = "преобразование Q1→Qf в интервале (G−1,G0), своего кадра нет" if n == -1 else ""
        own = "; ".join(x for x in (born, f"2D: {','.join(acts.get('moved', [])) or '—'}", f"1D: {','.join(acts.get('ev1', [])) or '—'}") if x)
        say(f"     G{n:+d}  организация: {org(fr[n])}")
        say(f"           предъявление: {' + '.join(pres(fr[n]))}" + (f"   | собственные акты {n:+d}→{n + 1:+d}: {own}" if n < 2 else ""))
delay = {k: min(n for n, a in v[1].items() if a["moved"]) for k, v in lone.items()}
mirror_ok = all(pres(reflect(lone[(1, f)][0][n], t0)) == pres(lone[(-1, f)][0][n]) for f in ORD for n in range(-1, 3))
gm1 = {pres(v[0][-1]) for v in lone.values()}
say(f"  задержка первого перепредъявления тора: {delay}")
check("зеркальный контрпример: отражение адресов a → 2t−a сохраняет G−1 (квантрон@C) и переводит историю σ=+1 в σ=−1 кадр за кадром",
      mirror_ok and len(gm1) == 1)
check("задержка первого перепредъявления (0 при первом 2D, 1 при 1D) инвариантна к отражению: σ и первый такт — независимые записи",
      delay == {(1, "2D"): 0, (1, "1D"): 1, (-1, "2D"): 0, (-1, "1D"): 1})

say("\n  Рождение в C рядом с существующим Qf (сосед N задан в G−1; Q1 в C преобразуется к G0):")
NB = {
    "нет соседа": None,
    "далеко: N@F, кольцо F–G": QF(5, 1, "1D"),
    "впереди, кольцо прочь: N@D, D–E": QF(3, 1, "1D"),
    "впереди, кольцо в ячейку родителя: N@D, C–D": QF(3, -1, "1D"),
    "позади, кольцо в ячейку родителя: N@B, B–C (пример Dot)": QF(1, 1, "1D"),
    "позади, кольцо прочь: N@B, A–B": QF(1, -1, "1D"),
}
C3 = {}
for lab, nq in NB.items():
    say(f"   {lab}:")
    for sg in (1, -1):
        init = {"H": Q1(t0)}
        if nq:
            init["N"] = dict(nq)
        out = {}
        for f in ORD:
            for latch in (True, False):
                fr, ac, fail = history(init, {0: [("H", sg, f)]}, -1, 3, latch)
                if fail and fail[0] == -1:
                    out[(f, latch)] = ("G0×", fail[1])
                    continue
                G0 = fr.get(0)
                if G0 is None:
                    out[(f, latch)] = ("G0×", fail[1])
                    continue
                end = G0["H"]["t"] + G0["H"]["s"]
                cell = "пусто"
                if "N" in G0:
                    if G0["N"]["t"] == end:
                        cell = "тор N"
                    elif end in span(G0["N"]):
                        cell = "кольцо N"
                touch = [f"{g}→{h}" for g, h in contacts(G0)]
                rolefrom = ac.get(0, {}).get("formed", [])
                if fail:
                    res_ = f"× {fail[0]:+d}→{fail[0] + 1:+d} ({fail[1]})"
                else:
                    last = fr[max(fr)]
                    if any(q.get("host") for q in last.values() if q["kind"] == "Qf"):
                        hd = [k for k in fsl(last) if not last[k]["host"] and guests(last, k)][0]
                        res_ = f"нить, голова {hd}"
                    else:
                        res_ = "без сцепки до G3"
                out[(f, latch)] = ("ok", cell, touch, rolefrom, res_)
        C3[(lab, sg)] = out
        first = out[("2D", True)]
        if first[0] == "G0×":
            say(f"     σ={sg:+d}: G0 недопустим — {first[1]}")
        else:
            say(f"     σ={sg:+d}: G0 допустим; адрес дальнего конца кольца H: {first[1]}; геометрическое касание в G0: {first[2] or '—'}")
            for (f, latch), v in out.items():
                say(f"        первый такт {f}, {'автозахват' if latch else 'без сцепки'}: сцепка в G0 {v[3] or '—'}; итог: {v[4]}")


def g0ok(lab, sg):
    return C3[(lab, sg)][("2D", True)][0] == "ok"


check("без соседа и с далёким соседом обе σ допустимы, касания нет: сосед на расстоянии ≥3 σ не выбирает",
      all(g0ok(l, s) and not C3[(l, s)][("2D", True)][2] for l in ("нет соседа", "далеко: N@F, кольцо F–G") for s in (1, -1)))
check("сосед с кольцом в ячейку родителя исключает σ «к нему» (совпадение колец в G0); остаётся σ «от него», и новорождённый — голова",
      not g0ok("впереди, кольцо в ячейку родителя: N@D, C–D", 1) and g0ok("впереди, кольцо в ячейку родителя: N@D, C–D", -1)
      and not g0ok("позади, кольцо в ячейку родителя: N@B, B–C (пример Dot)", -1)
      and "голова H" in C3[("позади, кольцо в ячейку родителя: N@B, B–C (пример Dot)", 1)][("2D", True)][4])
check("сосед с кольцом прочь допускает обе σ; касание только при σ к нему (адрес занят тором N), сцепка — лишь при правиле автозахвата",
      all(g0ok(l, s) for l in ("впереди, кольцо прочь: N@D, D–E", "позади, кольцо прочь: N@B, A–B") for s in (1, -1))
      and C3[("впереди, кольцо прочь: N@D, D–E", 1)][("1D", True)][1] == "тор N"
      and C3[("впереди, кольцо прочь: N@D, D–E", 1)][("1D", True)][3] == ["H→N"]
      and C3[("впереди, кольцо прочь: N@D, D–E", 1)][("1D", False)][3] == []
      and C3[("впереди, кольцо прочь: N@D, D–E", -1)][("1D", True)][2] == [])
single = []
for l, nq in NB.items():
    adm = [sg for sg in (1, -1) if g0ok(l, sg)]
    if nq is not None and len(adm) == 1:
        single.append((l, adm[0], -1 if nq["t"] > t0 else 1))
say(f"  конфигурации с единственной допустимой σ: {[(l.split(':')[0], f'{a:+d}') for l, a, _ in single]}")
check("если допустимость оставляет одну σ, это всегда σ «от соседа» (отбор, не вывод); σ «к соседу» не вынуждается ни в одной конфигурации",
      len(single) == 2 and all(a == away for _, a, away in single))

head("Итог проверок")
say(f"  пройдено {sum(ok_all)} из {len(ok_all)}")
