#!/usr/bin/env python3
"""DS-C18 · Claude_A · 27.12.2026 · что должно измениться в Qc/Qt, чтобы предъявился смещённый Qf.

Геометрия (01 §1.5, 02 §2.3, C16 G1–G4): рогатый тор внешнего радиуса R, трубка a = R/2, ось ±z;
  открытое тело: (ρ−a)² + z² < a²; кольцо — окружность радиуса R.
  Q1: кольцо соцентрично, плоскость xz.  Qf: центр кольца сдвинут на σR вдоль x (линия контактов).
Часть T — топология: L(кольцо, образующая) определено, если кольцо не входит в открытое тело
  (касание замкнутой поверхности и каспа допустимо); образующая лежит в теле на расстоянии a от границы,
  поэтому L не меняется при любой непрерывной деформации кольца вне открытого тела.
Часть M — меридиональное переотображение (доворот 180°) поперечной части в смещённой организации,
  два прочтения оси: (a) собственный диаметр поперечной части; (b) собственная ось продольной части.
Часть H — адресные истории G0…G3 одиночного рождения для H1(a), H1(b), H3 (Г-ЧЕР C13) и наложения H2.
Q3, силы, энергия, механические пути и [Мост] не используются.
Запуск: python3 -I DS-C18_CLAUDE_A_CHECK.py (стандартная библиотека, детерминирован).
"""
import math

R = 1.0
A = R / 2
ok_all = []


def say(*a):
    print(*a, flush=True)


def check(name, cond):
    ok_all.append(bool(cond))
    say(("  [OK] " if cond else "  [FAIL] ") + name)


class Torus:
    def __init__(self, c=(0.0, 0.0, 0.0), ax=1, T=1):
        self.c, self.ax, self.T = c, ax, T  # центр, знак оси (±z), порядок T вокруг своей оси

    def f(self, p):
        x, y, z = p[0] - self.c[0], p[1] - self.c[1], p[2] - self.c[2]
        return (math.hypot(x, y) - A) ** 2 + z * z - A * A


def ring(c, K=1, n_ax="y", N=4000):
    """Окружность радиуса R с центром c; плоскость ⊥ n_ax; K — обход по правилу правой руки вокруг +n_ax."""
    pts = []
    for i in range(N):
        th = 2 * math.pi * (i + 0.5) / N
        u, v = R * math.cos(th), -K * R * math.sin(th)
        if n_ax == "y":
            pts.append((c[0] + u, c[1], c[2] + v))
        else:
            raise ValueError
    return pts


def minf(pts, tor):
    return min(tor.f(p) for p in pts)


def link(pts, tor):
    """Зацепление с образующей тора: подписанные проколы её диска (радиус a, плоскость тора) по ориентации ax·T."""
    s = 0
    n = len(pts)
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]
        zp, zq = p[2] - tor.c[2], q[2] - tor.c[2]
        if zp == zq or (zp > 0) == (zq > 0):
            continue
        t = zp / (zp - zq)
        x = p[0] + t * (q[0] - p[0]) - tor.c[0]
        y = p[1] + t * (q[1] - p[1]) - tor.c[1]
        if math.hypot(x, y) < A:
            s += (1 if zq > zp else -1) * tor.ax * tor.T
    return s


def dist_core(pts, tor):
    """Расстояние от кольца до образующей тора (окружность радиуса a в плоскости тора)."""
    return min(math.hypot(math.hypot(p[0] - tor.c[0], p[1] - tor.c[1]) - A, p[2] - tor.c[2]) for p in pts)


# =========================================================================
say("=" * 78 + "\nT. Зацепление: где определено, чем инвариантно, что меняется при рождении\n" + "=" * 78)
tor0 = Torus()
q1 = ring((0, 0, 0))
say(f"  Q1: min f = {minf(q1, tor0):+.2e}; L = {link(q1, tor0)}; расстояние до образующей = {dist_core(q1, tor0):.4f}·R")
Ls = {}
for s in (1, -1):
    for K in (1, -1):
        for T in (1, -1):
            tq = Torus(T=T)
            pts = ring((s * R, 0, 0), K)
            Ls[(s, K, T)] = (link(pts, tq), minf(pts, tq), dist_core(pts, tq))
say("  Qf: (σ,K,T) → L: " + ", ".join(f"({s:+d},{K:+d},{T:+d})→{v[0]:+d}" for (s, K, T), v in Ls.items()))
check("L определено и для Q1 (две регулярные точки касания), и для Qf (касание в каспе): кольцо не входит в открытое тело,"
      " до образующей ≥ a",
      minf(q1, tor0) > -1e-12 and all(v[1] > -1e-12 for v in Ls.values())
      and dist_core(q1, tor0) > 0.49 and all(v[2] > 0.49 for v in Ls.values()))
check("Q1: L = 0; Qf: L = σ·K·T, |L| = 1 при любых ориентациях: |L| — геометрия положения, знак L — ориентированные порядки",
      link(q1, tor0) == 0 and all(v[0] == s * K * T for (s, K, T), v in Ls.items()))

inpl = [c / 20 * R for c in range(1, 20)]
inpl_f = [minf(ring((c, 0, 0), N=1500), tor0) for c in inpl]
check("прямой путь центра 0 → R·x в плоскости кольца: все 19 промежуточных положений входят в открытое тело",
      all(v < -1e-6 for v in inpl_f))

path = []
for k in range(13):  # подъём Q1-кольца по y
    path.append(((0.0, 1.2 * R * k / 12, 0.0), "подъём"))
for k in range(1, 13):  # перенос над тором
    path.append(((R * k / 12, 1.2 * R, 0.0), "перенос"))
for k in range(1, 49):  # опускание к положению Qf
    path.append(((R, 1.2 * R * (1 - k / 48), 0.0), "опускание"))
rows = []
for c, stage in path:
    pts = ring(c, N=1500)
    rows.append((c, stage, minf(pts, tor0) > -1e-9, link(pts, tor0)))
jumps = [i for i in range(1, len(rows)) if rows[i][3] != rows[i - 1][3]]
say(f"  обход вне плоскости ({len(rows)} шагов): L меняется на шагах {jumps}; при этом высота y = "
    + ", ".join(f"{rows[i][0][1]:.3f}" for i in jumps) + "R")
adm_L1 = [i for i, r in enumerate(rows) if r[2] and r[3] == 1]
check("на обходном пути L меняется 0 → 1 один раз — там, где кольцо пересекает образующую (y ≈ R/2) внутри тела;"
      " единственное допустимое положение с L = 1 — конечный Qf",
      len(jumps) == 1 and not rows[jumps[0]][2] and adm_L1 == [len(rows) - 1])
check("следствие: непрерывного пути без проникновения из Q1 (L=0) в Qf (|L|=1) нет; рождение — дискретное перепредъявление,"
      " которое новое зацепление не выводит, а предъявляет",
      rows[0][2] and rows[0][3] == 0 and rows[-1][2] and rows[-1][3] == 1 and len(jumps) == 1 and not rows[jumps[0]][2])

# =========================================================================
say("\n" + "=" * 78 + "\nM. Меридиональное переотображение поперечной части после смещения: два прочтения оси\n" + "=" * 78)


def rot_pi(p, axis, through):
    x, y, z = p[0] - through[0], p[1] - through[1], p[2] - through[2]
    if axis == "z":
        x, y = -x, -y
    elif axis == "y":
        x, z = -x, -z
    return (x + through[0], y + through[1], z + through[2])


def state(rc, K, tor):
    return dict(rc=rc, K=K, tc=tor.c, ax=tor.ax, T=tor.T)


def evaluate(rc, K, tor):
    pts = ring(rc, K, N=2000)
    side = round((rc[0] - tor.c[0]) / R)
    return dict(adm=minf(pts, tor) > -1e-9, L=link(pts, tor), side=side, rc=rc, tc=tor.c)


M = {}
s0, K0, T0 = 1, 1, 1
base_t = Torus(T=T0)
base_rc = (s0 * R, 0.0, 0.0)
b0 = evaluate(base_rc, K0, base_t)
# Qc: продольная часть — тор (V = ось тора z через центр тора); поперечная — кольцо (нормаль y).
#   (b) кольцо поворачивается на π вокруг оси тора: центр кольца → −σR, нормаль y → −y (внешний K → −K).
rc_b = rot_pi(base_rc, "z", base_t.c)
M["Qc (b): кольцо вокруг оси тора"] = evaluate(rc_b, -K0, base_t)
#   (a) кольцо поворачивается вокруг своего диаметра ∥ z через свой центр: множество то же, внешний K → −K.
M["Qc (a): кольцо вокруг своего диаметра"] = evaluate(base_rc, -K0, base_t)
# Qt: продольная часть — кольцо (V = ось кольца, ∥ y через центр кольца); поперечная — тор (ось z).
#   (b) тор поворачивается на π вокруг оси кольца: центр тора → 2σR, ось z → −z.
tc_b = rot_pi(base_t.c, "y", base_rc)
M["Qt (b): тор вокруг оси кольца"] = evaluate(base_rc, K0, Torus(c=tc_b, ax=-1, T=T0))
#   (a) тор поворачивается вокруг своего диаметра ∥ y через свой центр: множество то же, ось z → −z.
M["Qt (a): тор вокруг своего диаметра"] = evaluate(base_rc, K0, Torus(c=base_t.c, ax=-1, T=T0))
say(f"  исход Qf: тор@{b0['tc'][0]:+.0f}R, центр кольца {b0['rc'][0]:+.0f}R, сторона σ={b0['side']:+d}, L={b0['L']:+d}")
for k, v in M.items():
    moved = ("кольцо" if v["rc"] != b0["rc"] else "") + (" и " if v["rc"] != b0["rc"] and v["tc"] != b0["tc"] else "") + \
            ("тор" if v["tc"] != b0["tc"] else "")
    say(f"  {k:40s}: допустим {v['adm']}; тор@{v['tc'][0]:+.0f}R, кольцо@{v['rc'][0]:+.0f}R; сторона σ={v['side']:+d}; L={v['L']:+d};"
        f" сменил адрес: {moved or 'никто'}")
check("(b) — поворот поперечной части вокруг оси продольной: допустимый Qf, сторона кольца меняется (чередование), L сохраняется;"
      " у Qc адрес меняет кольцо, у Qt — тор",
      all(M[k]["adm"] for k in M) and M["Qc (b): кольцо вокруг оси тора"]["side"] == -1 and M["Qt (b): тор вокруг оси кольца"]["side"] == -1
      and M["Qc (b): кольцо вокруг оси тора"]["L"] == b0["L"] and M["Qt (b): тор вокруг оси кольца"]["L"] == b0["L"]
      and M["Qc (b): кольцо вокруг оси тора"]["tc"] == b0["tc"] and M["Qt (b): тор вокруг оси кольца"]["rc"] == b0["rc"])
check("(a) — поворот вокруг собственного диаметра: положения не меняются (P = 1, чередования нет), знак L меняется каждый кадр",
      all(M[k]["rc"] == b0["rc"] and M[k]["tc"] == b0["tc"] and M[k]["side"] == 1 and M[k]["L"] == -b0["L"]
          for k in ("Qc (a): кольцо вокруг своего диаметра", "Qt (a): тор вокруг своего диаметра")))
q1_b = rot_pi((0.0, 0.0, 0.0), "z", (0.0, 0.0, 0.0))
check("в соцентричном Q1 прочтения (a) и (b) совпадают (общий центр): конфигурация переходит в себя, L = 0 — расхождение"
      " возникает только после смещения", q1_b == (0.0, 0.0, 0.0) and link(ring(q1_b, -1), tor0) == 0)

# =========================================================================
say("\n" + "=" * 78 + "\nH. Одиночное рождение в адресах: G0…G3 (тор, кольцо), t = 2 (C), σ = +1\n" + "=" * 78)
LET = "ABCDEFG"


def nm(a):
    return LET[a]


def hist(rule, first="2D"):
    t, ring_lo = 2, 2  # тор в C, кольцо {C, D}
    out = []
    ptr = 0 if first == "2D" else 1
    for n in range(4):
        out.append((t, (ring_lo, ring_lo + 1)))
        if rule == "H1a":
            pass
        elif rule == "H1b-Qt":
            t = ring_lo + 1 if t == ring_lo else ring_lo
        elif rule == "H1b-Qc":
            ring_lo = t - 1 if ring_lo == t else t
        elif rule == "H3":
            if ptr == 0:
                t = ring_lo + 1 if t == ring_lo else ring_lo
            ptr = 1 - ptr
    return out


H = {"H1(a) — доворот вокруг собственного диаметра": hist("H1a"),
     "H1(b), Qt — тор вокруг оси кольца": hist("H1b-Qt"),
     "H1(b), Qc — кольцо вокруг оси тора": hist("H1b-Qc"),
     "H3 (Г-ЧЕР C13), первый такт 2D": hist("H3", "2D"),
     "H3 (Г-ЧЕР C13), первый такт 1D": hist("H3", "1D")}
for k, v in H.items():
    say(f"  {k:44s}: " + " | ".join(f"G{n}: тор {nm(t)}, кольцо {nm(r[0])}–{nm(r[1])}" for n, (t, r) in enumerate(v)))
say("  H2 (обращение знака K или T) не меняет ни одного адреса: наложение на любую строку даёт ту же запись (C17-A1).")


def first_diff(a, b):
    for n in range(4):
        if H[a][n] != H[b][n]:
            return n
    return None


keys = list(H)
pairs = {(a, b): first_diff(a, b) for i, a in enumerate(keys) for b in keys[i + 1:]}
for (a, b), n in pairs.items():
    say(f"    {a.split(' —')[0]:28s} vs {b.split(' —')[0]:28s}: первое различие в G{n}")
check("все пять адресных историй различимы не позже G2; G0 у всех одинаков (кадр рождения)",
      all(n is not None and 1 <= n <= 2 for n in pairs.values()) and len({v[0] for v in H.values()}) == 1)
check("H1(b)-Qc отличается от H3 уже в G1 (адрес меняет кольцо, тор стоит); H1(b)-Qt и H3 с первым 2D — только в G2 (частота)",
      pairs[(keys[2], keys[3])] == 1 and pairs[(keys[1], keys[3])] == 2)

# пара: Qc-рождённый гость в сцепке с соседом h (тор h в D): кольцо гостя {C,D} проходит касп h
g_t, g_ring = 2, (2, 3)
h_t = 3
new_ring = (g_t - 1, g_t)  # H1(b)-Qc: кольцо гостя поворачивается вокруг оси своего тора
check("H1(b)-Qc в сцепке: чередование гостя уводит его кольцо из каспа хозяина — нить C13 из таких звеньев без нового правила"
      " не строится", h_t in g_ring and h_t not in new_ring)

say(f"\n  пройдено {sum(ok_all)} из {len(ok_all)}")
