#!/usr/bin/env python3
"""DS-C19 · Claude_A · 28.12.2026 · относительный порядок встреч в каспах: латчер → пара → G8.

Стандартная библиотека, детерминирован. Запуск: python3 -I DS-C19_CLAUDE_A_CHECK.py
A — арифметика a_i = k_i − t_i, d_i = t_(i+1) − k_i (контроль 3 Dot): тождество, примеры, gcd(8,N),
    «сначала локальные условия»: доля локальных назначений, совместимых с замыканием.
B — наблюдаемость: перемаркировка фракций (калибровка) и цикловый ранг графа встреч.
C — один латчер, D — пара: минимальные записи прохождений в слотах; ветви С (только одновременные
    микрофракции двух 1D в общем месте родительского кадра) и Р (разновременные допустимы).
E — G8 по геометрии стенда Qs_Loaded_Gluon_Study_v0_1.html (build(8, β), ring2D, perim, правило Om):
    задержка кольца между его двумя каспами и условие замыкания при ветви С и посылке «дуга».
Q3, силы, энергия, механические траектории, Курамото и [Мост] не используются.
"""
import math
import random
from itertools import product
from functools import reduce

ok_all = []


def say(*a):
    print(*a, flush=True)


def check(name, cond):
    ok_all.append(bool(cond))
    say(("  [OK] " if cond else "  [FAIL] ") + name)


def head(t):
    say("\n" + "=" * 78 + "\n" + t + "\n" + "=" * 78)


# =============================================================================
head("A. Арифметика a_i = k_i − t_i, d_i = t_(i+1) − k_i, i mod 8")
rng = random.Random(19)
tele, sd_nonzero, tot = True, 0, 0
for N in range(2, 13):
    for _ in range(500):
        t = [rng.randrange(N) for _ in range(8)]
        k = [rng.randrange(N) for _ in range(8)]
        a = [(k[i] - t[i]) % N for i in range(8)]
        d = [(t[(i + 1) % 8] - k[i]) % N for i in range(8)]
        tele &= sum(a[i] + d[i] for i in range(8)) % N == 0
        sd_nonzero += sum(d) % N != 0
        tot += 1
check(f"из глобальных фаз Σ(a_i+d_i) ≡ 0 mod N всегда ({tot} проб, N=2…12); Σd_i ≠ 0 в {sd_nonzero} из них", tele and sd_nonzero > 0)
N = 6
t, k = [0] * 8, [5] * 8
d = [(t[(i + 1) % 8] - k[i]) % N for i in range(8)]
check("N=6, t_i=0, k_i=5: все d_i=1, Σd_i=8≡2≠0 mod 6, полный цикл Σ(a_i+d_i)=0 замкнут",
      d == [1] * 8 and sum(d) % 6 == 2 and sum(((k[i] - t[i]) + d[i]) for i in range(8)) % 6 == 0)
N = 8
uni = [dd for dd in range(N) if (8 * dd) % N == (-1) % N]
t = [0, 1, 1, 1, 1, 1, 1, 1]                      # пример с Σa = 1
k = [1] + [1] * 7
a = [(k[i] - t[i]) % N for i in range(8)]
d = [(t[(i + 1) % 8] - k[i]) % N for i in range(8)]
check(f"N=8, Σa_i=1: единое d_i невозможно (решений {len(uni)}); разные возможны, напр. a={a}, d={d}",
      not uni and sum(a) % 8 == 1 and sum(x + y for x, y in zip(a, d)) % 8 == 0 and len(set(d)) > 1)
gg = all(sum(1 for dl in range(N) if (8 * dl) % N == 0) == math.gcd(8, N) for N in range(1, 25))
check("равное δ: число решений 8δ ≡ 0 mod N равно gcd(8,N) для N=1…24", gg)


def count_closed(N, m=16):
    dp = [1] + [0] * (N - 1)
    for _ in range(m):
        dp = [sum(dp[(s - v) % N] for v in range(N)) for s in range(N)]
    return dp[0]


frac = all(count_closed(N) == N ** 15 for N in range(2, 9))
check("если 16 локальных величин (a_i, d_i) задаются независимо, замыкание выполняется ровно у доли 1/N (N=2…8):"
      " ограничение появляется только при локальных условиях", frac)

# =============================================================================
head("B. Наблюдаемость: перемаркировка фракций и цикловый ранг графа встреч")


def cyc_rank(V, E):
    parent = {v: v for v in V}

    def f(x):
        while parent[x] != x:
            x = parent[x]
        return x
    comps = len(V)
    for u, v in E:
        ru, rv = f(u), f(v)
        if ru != rv:
            parent[ru] = rv
            comps -= 1
    return len(E) - len(V) + comps


G1 = (["T", "K"], [("K", "T")])
G2 = (["Tg", "Kg", "Th", "Kh"], [("Kg", "Tg"), ("Kg", "Th"), ("Kh", "Th")])
G8 = ([f"T{i}" for i in range(8)] + [f"K{i}" for i in range(8)],
      [(f"K{i}", f"T{i}") for i in range(8)] + [(f"K{i}", f"T{(i + 1) % 8}") for i in range(8)])
r1, r2, r8 = cyc_rank(*G1), cyc_rank(*G2), cyc_rank(*G8)
say(f"  цикловый ранг: латчер {r1}, пара {r2}, G8 {r8}")
check("латчер и пара — деревья (нет калибровочно-инвариантной фазы); у G8 ровно один цикл", (r1, r2, r8) == (0, 0, 1))
recA = [(s, s) for s in range(4)]
recB = [(s, (s + 1) % 4) for s in range(4)]
relabel = [(t_, (kk - 1) % 4) for t_, kk in recB]
check("одиночный латчер: встречи (0,0)…(3,3) и (0,1)…(3,0) переходят друг в друга сдвигом меток K —"
      " без правила соответствия фракций это одна запись", sorted(relabel) == sorted(recA))

# =============================================================================
head("C. Один латчер: прохождения через собственный касп в слотах 0…3 одного родительского кадра")
C = {
    "a1 одна частота, сдвиг 0": dict(K=[0, 2], T=[0, 2]),
    "a2 одна частота, сдвиг 1": dict(K=[1, 3], T=[0, 2]),
    "b  частоты 2:1, начало общее": dict(K=[0, 1, 2, 3], T=[0, 2]),
    "c  одна частота, обход обратный": dict(K=[0, 2], T=[0, 2]),
}
for kname, r in C.items():
    say(f"  {kname:30s}: K в слотах {r['K']}, смены T {r['T']}, совпадений {len(set(r['K']) & set(r['T']))}")
sp = lambda xs: sorted({(xs[(j + 1) % len(xs)] - xs[j]) % 4 for j in range(len(xs))})
co = {kname: len(set(r["K"]) & set(r["T"])) for kname, r in C.items()}
check("a1/a2: у каждого носителя тот же период и число прохождений; различие — только совместное отношение"
      " (совпадений 2 и 0)", sp(C["a1 одна частота, сдвиг 0"]["K"]) == sp(C["a2 одна частота, сдвиг 1"]["K"]) == [2]
      and co["a1 одна частота, сдвиг 0"] == 2 and co["a2 одна частота, сдвиг 1"] == 0)
check("b: при общем начале различаются собственные периоды (1 и 2 слота) — это признак отдельного носителя,"
      " а не встречи", sp(C["b  частоты 2:1, начало общее"]["K"]) == [1] and sp(C["b  частоты 2:1, начало общее"]["T"]) == [2])
check("c: обращение обхода не меняет моменты прохождения через одну точку — запись в одном каспе тождественна a1",
      C["c  одна частота, обход обратный"] == C["a1 одна частота, сдвиг 0"])
lam = 0.3
own_to_guest = {+1: lam, -1: 1 - lam}
check("обход проявляется только при втором каспе того же кольца: задержка λ ↔ 1−λ (λ ≠ 1/2)",
      abs(own_to_guest[+1] - own_to_guest[-1]) > 1e-9)

# =============================================================================
head("D. Пара g→h: общий касп хозяина (кольца K_h свое, K_g гостевое), слоты 0…3")
D = {"синхронно": dict(Kh=[0, 2], Kg=[0, 2]), "в разных слотах": dict(Kh=[0, 2], Kg=[1, 3])}
for kname, r in D.items():
    J = len(set(r["Kh"]) & set(r["Kg"]))
    say(f"  {kname:16s}: K_h {r['Kh']}, K_g {r['Kg']}, совместных прохождений J={J}")
same_marg = all(sp(D[x][y]) == [2] for x in D for y in ("Kh", "Kg"))
check("одинаковые локусы и числа посещений; различает только J (совместное отношение в общем каспе)", same_marg)
allowedC = [kname for kname, r in D.items() if set(r["Kh"]) == set(r["Kg"])]
check("ветвь С оставляет только синхронную запись; ветвь Р — обе", allowedC == ["синхронно"])
ok_rates = [(a_, b_) for a_, b_ in product((2, 3), repeat=2)
            if {s for s in range(6) if s % (6 // a_) == 0} == {s for s in range(6) if s % (6 // b_) == 0}]
check("ветвь С при разных числах прохождений (2 и 3 за 6 слотов) невыполнима: остаются только равные",
      ok_rates == [(2, 2), (3, 3)])

# =============================================================================
head("E. G8 по геометрии стенда: задержка кольца между каспами и замыкание")
A0 = BR = BZ = 0.5
TWO_PI = 2 * math.pi


def perim(p, q):
    a, b = max(p, q), min(p, q)
    h = ((a - b) / (a + b)) ** 2
    return math.pi * (a + b) * (1 + 3 * h / (10 + math.sqrt(4 - 3 * h)))


def ring2D(c, cosg):
    if cosg < 1e-6:
        lo, hi = 1e-6, 10.0
        for _ in range(90):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if perim(c, m) < TWO_PI else (lo, m)
        return c, (lo + hi) / 2, 0.0
    tg = math.sqrt(1 - cosg * cosg) / cosg
    qOf = lambda pp: tg * pp * math.sqrt(max(pp * pp / (c * c) - 1, 0))
    lo, hi = c * (1 + 1e-12), c * 60
    for _ in range(120):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if perim(m, qOf(m)) < TWO_PI else (lo, m)
    p = (lo + hi) / 2
    q = qOf(p)
    return p, q, c * q * q / (tg * p * p)


def support(u):
    S = math.sqrt(1 - u * u)
    return A0 * S + math.sqrt(BR * BR * S * S + BZ * BZ * u * u)


vadd = lambda a, b: [a[i] + b[i] for i in range(3)]
vsub = lambda a, b: [a[i] - b[i] for i in range(3)]
vmul = lambda a, s: [x * s for x in a]
vdot = lambda a, b: sum(a[i] * b[i] for i in range(3))
vnrm = lambda a: vmul(a, 1 / math.sqrt(vdot(a, a)))
rhat = lambda p: [math.cos(p), 0.0, math.sin(p)]
that = lambda p: [-math.sin(p), 0.0, math.cos(p)]


def build(bd, N=8):
    dl, beta = math.pi / N, math.radians(bd)
    cosg = math.sin(beta) * math.cos(dl)
    c = support(cosg)
    Rc = c / math.sin(dl)
    p, q, y0 = ring2D(c, cosg)
    A = [vmul(rhat(2 * dl * i), Rc) for i in range(N)]
    T = [vadd([0, math.cos(beta), 0], vmul(that(2 * dl * i), (1 if i % 2 == 0 else -1) * math.sin(beta))) for i in range(N)]
    rings = []
    for i in range(N):
        pm = 2 * dl * i + dl
        u, w = that(pm), vnrm(vadd(T[i], T[(i + 1) % N]))
        sg = lambda x: (x > 0) - (x < 0)
        W = w if (sg(vdot(T[i], u)) == sg(cosg) or cosg < 1e-12) else vmul(w, -1)
        rings.append(dict(M=vmul(rhat(pm), Rc * math.cos(dl)), u=u, W=W))
    thR = math.atan2(y0 / q, c / p) if cosg > 1e-6 else 0.0
    return dict(c=c, p=p, q=q, y0=y0, A=A, T=T, rings=rings, thR=thR, thL=math.pi - thR)


def ept(g, r, th):
    return vadd(vadd(r["M"], vmul(r["u"], g["p"] * math.cos(th))), vmul(r["W"], -g["y0"] + g["q"] * math.sin(th)))


def etan(g, r, th):
    return vnrm(vadd(vmul(r["u"], -g["p"] * math.sin(th)), vmul(r["W"], g["q"] * math.cos(th))))


def arc(g, a, b, n=2000):
    h = (b - a) / n
    f = lambda t: math.hypot(g["p"] * math.sin(t), g["q"] * math.cos(t))
    return h / 3 * (f(a) + f(b) + sum((4 if j % 2 else 2) * f(a + j * h) for j in range(1, n)))


def geo(bd):
    g = build(bd)
    lamS = arc(g, g["thR"], g["thL"]) / arc(g, 0, TWO_PI)
    lamT = (g["thL"] - g["thR"]) / TWO_PI
    Om = [1]
    for i in range(1, 8):
        ta = vmul(etan(g, g["rings"][i - 1], g["thR"]), Om[i - 1])
        Om.append(1 if vdot(ta, etan(g, g["rings"][i], g["thL"])) > 0 else -1)
    close = vdot(vmul(etan(g, g["rings"][7], g["thR"]), Om[7]), vmul(etan(g, g["rings"][0], g["thL"]), Om[0])) > 0
    herr = max(math.dist(ept(g, g["rings"][i], g["thL"]), g["A"][i]) for i in range(8))
    herr = max(herr, max(math.dist(ept(g, g["rings"][i], g["thR"]), g["A"][(i + 1) % 8]) for i in range(8)))
    axial = min(abs(vdot(etan(g, g["rings"][i], g["thL"]), g["T"][i])) for i in range(8))
    Tj, Aj = g["T"][1], g["A"][1]

    def cdir(r):
        Cc = vsub(vadd(r["M"], vmul(r["W"], -g["y0"])), Aj)
        return vnrm(vsub(Cc, vmul(Tj, vdot(Cc, Tj))))
    psi = math.degrees(math.acos(max(-1, min(1, vdot(cdir(g["rings"][0]), cdir(g["rings"][1]))))))
    lam_own_guest = [(1 - lamS) if o == 1 else lamS for o in Om]   # θ растёт: A_(i+1) → A_i по короткой дуге
    return dict(lamS=lamS, lamT=lamT, Om=Om, close=close, herr=herr, axial=axial, psi=psi, lam=lam_own_guest)


say("   β°   λ_S(дуга)  λ_θ(параметр)  Om              ψ(°)     ошибка каспов  |τ·T|")
for bd in (0, 30, 60, 63.49, 65, 66.54, 67, 71.3):
    G = geo(bd)
    say(f"  {bd:6.2f}  {G['lamS']:.6f}   {G['lamT']:.6f}     {''.join('+' if o > 0 else '−' for o in G['Om'])}  {G['psi']:8.4f}  {G['herr']:.1e}       {G['axial']:.6f}")
gs = {bd: geo(bd) for bd in (0, 30, 60, 65, 67, 71.3)}
check("кольцо i проходит касп A_i и A_(i+1) по оси тора (ошибка < 1e-12, |τ·T| = 1)",
      all(G["herr"] < 1e-12 and abs(G["axial"] - 1) < 1e-12 for G in gs.values()))
check("правило стенда «в общем каспе кольца идут вместе»: при β>0 все Om=+1 и правило замыкается на A_0;"
      " при β=0 Om чередуется, но λ_S=1/2", all(G["Om"] == [1] * 8 and G["close"] for b_, G in gs.items() if b_ > 0)
      and gs[0]["Om"] == [1, -1] * 4 and abs(gs[0]["lamS"] - 0.5) < 1e-12)
mono = all(geo(b0 / 4)["lamS"] > geo((b0 + 1) / 4)["lamS"] for b0 in range(0, 285))
check("λ_S(β) строго убывает на [0°, 71.25°]: одна дуга на каждое значение", mono)


def beta_of(target, key="lamS", lo=0.0, hi=71.3):
    flo = geo(lo)[key] - target
    for _ in range(50):
        m = (lo + hi) / 2
        fm = geo(m)[key] - target
        if (fm > 0) == (flo > 0):
            lo, flo = m, fm
        else:
            hi = m
    return (lo + hi) / 2


b38, b14 = beta_of(3 / 8), beta_of(1 / 4)
bpsi = beta_of(90.0, key="psi", lo=60, hi=67)
say(f"  λ_S = 1/2 при β=0°; 3/8 при β={b38:.4f}°; 1/4 при β={b14:.4f}°;  ψ = 90° при β={bpsi:.4f}°")
check("тилты, где 8λ_S ∈ Z (замыкание при любой частоте N_K): ровно три — 0°, ≈27.16°, ≈69.08°",
      abs(b38 - 27.164) < 0.01 and abs(b14 - 69.080) < 0.01)

say("\n  Ветвь С + «дуга» + общая шкала + кольца в общем каспе идут вместе:")
say("  фаза прохождения φ_(i+1) ≡ φ_i + λ (mod 1/N_K) обязательна в каждом каспе; G8 замкнут ⟺ 8·N_K·λ_S(β) ∈ Z")
lo60, hi60 = gs[67]["lamS"], gs[60]["lamS"]
win = (geo(66.54)["lamS"], geo(63.49)["lamS"])
rows, first60, firstwin = [], None, None
for NK in range(1, 17):
    ms = [m for m in range(1, 8 * NK) if lo60 <= m / (8 * NK) <= hi60]
    bs = [beta_of(m / (8 * NK), lo=59.0, hi=68.0) for m in ms]
    inwin = [b for b, m in zip(bs, ms) if win[0] <= m / (8 * NK) <= win[1]]
    if bs and first60 is None:
        first60 = (NK, ms[0], bs[0])
    if inwin and firstwin is None:
        firstwin = (NK, inwin[0])
    rows.append((NK, bs))
for NK, bs in rows:
    say(f"    N_K={NK:2d}: β в [60°,67°] — " + (", ".join(f"{b:.3f}°" for b in bs) if bs else "нет"))
say(f"  первый N_K с замыканием в [60°,67°]: {first60[0]} (λ_S={first60[1]}/{8 * first60[0]}, β={first60[2]:.3f}°);"
    f" в окне шести квантронов [63.49°,66.54°]: N_K={firstwin[0]}, β={firstwin[1]:.3f}°")
check("при N_K ≤ 5 в [60°,67°] замкнутого G8 нет; первый — N_K=6 (β≈60.1°); в окне квантронов первый N_K=10 (β≈63.5°)",
      first60[0] == 6 and firstwin[0] == 10 and all(not bs for NK, bs in rows[:5]))

bc = first60[2]
Gc = geo(bc)
NK = 6
phi = [0.0]
for i in range(8):
    phi.append((phi[-1] + Gc["lam"][i]) % (1 / NK))
mis = min(phi[8] % (1 / NK), (1 / NK) - phi[8] % (1 / NK))
check(f"конструкция при β={bc:.4f}°, N_K=6: синхронность во всех 8 каспах, рассогласование на A_0 {mis:.1e}", mis < 1e-9)
mm = {}
for bd in (60, 65, 67):
    lS = gs[bd]["lamS"]
    mm[bd] = min(abs(8 * n * lS - round(8 * n * lS)) / n for n in range(1, 65))
say("  наименьшее рассогласование замыкания (доля периода) при N_K ≤ 64: "
    + ", ".join(f"β={b}°: {v:.2e}" for b, v in mm.items()))
check("при β = 60°, 65°, 67° ровно замкнутого G8 нет ни при одном N_K ≤ 64", all(v > 1e-6 for v in mm.values()))

lS = gs[65]["lamS"]
alt = 4 * (1 - lS) + 4 * lS
one_rev = 7 * (1 - lS) + lS
check("встречный обход в общих каспах (Om чередуется): Σλ = 4 при любом β — замыкание без условия на β", abs(alt - 4) < 1e-12)
check("одно кольцо с обратным обходом меняет условие на 6·N_K·λ_S ∈ Z (другое множество β)",
      abs(one_rev - (7 - 6 * lS)) < 1e-12)
lawT = [m for m in range(1, 8 * 6) if gs[67]["lamT"] <= m / 48 <= gs[60]["lamT"]]
lawS = [m for m in range(1, 8 * 6) if lo60 <= m / 48 <= hi60]
check(f"закон предъявления меняет ответ: при N_K=6 по дуге m={lawS}, по параметру θ m={lawT}", lawS != lawT)
G = gs[65]
NK = 6
ph = [0.0]
for i in range(7):                                   # цепочка K_0…K_7 без сцепки K_7 → T_0
    ph.append((ph[-1] + G["lam"][i]) % (1 / NK))
open_mis = [min(x, 1 / NK - x) for x in [((ph[i] + G["lam"][i]) - ph[i + 1]) % (1 / NK) for i in range(7)]]
cl = ((ph[7] + G["lam"][7]) - ph[0]) % (1 / NK)
close_mis = min(cl, 1 / NK - cl)
check(f"β=65°, N_K=6: открытая цепочка (7 общих каспов) синхронна, max рассогласование {max(open_mis):.1e};"
      f" замыкающий касп A_0 — {close_mis:.4f} периода", max(open_mis) < 1e-12 and close_mis > 1e-3)

say(f"\n  пройдено {sum(ok_all)} из {len(ok_all)}")
