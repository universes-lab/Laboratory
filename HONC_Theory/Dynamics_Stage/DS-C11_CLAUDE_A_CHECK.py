#!/usr/bin/env python3
"""DS-C11 + DS-I03-A1 · Claude_A · 26.12.2026
Объёмная область H полного свободного Qf: одна область и две спаренные капли.
Только геометрия и вариационные контроли. Нет давления, плотности, сил, скорости,
инерции Q3, флагов, счётчиков или заранее назначенного направления.
R = 1. T=(0,0,0), O=(1,0,0); рогатый тор a=b=1/2, ось z; кольцо радиуса 1 в плоскости xz.
Запуск: python3 -I DS-C11_CLAUDE_A_CHECK.py   (numpy, scipy). Детерминирован.
"""
import sys
import numpy as np
from math import pi, sqrt, acos, cos, sin
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.integrate import quad
from scipy.spatial import cKDTree

LEVELS = (4, 5) if len(sys.argv) < 2 else tuple(int(a) for a in sys.argv[1:])
np.set_printoptions(precision=6, suppress=True)
T0, O0 = np.array([0., 0, 0]), np.array([1., 0, 0])
AXT0, NR0 = np.array([0., 0, 1]), np.array([0., 1, 0])   # ось тора, нормаль кольца
MID0 = 0.5 * (T0 + O0)


def say(*a):
    print(*a, flush=True)


def head(s):
    say("\n" + "=" * 78 + "\n" + s + "\n" + "=" * 78)


# ---------------------------------------------------------------- носители S
def torus_surface(nphi=400, nb=400):
    ph = np.linspace(0, 2 * pi, nphi, endpoint=False)
    b = np.linspace(0, 2 * pi, nb, endpoint=False)          # b = pi -> касп
    P, B = np.meshgrid(ph, b, indexing="ij")
    rho, z = 0.5 + 0.5 * np.cos(B), 0.5 * np.sin(B)
    return np.stack([rho * np.cos(P), rho * np.sin(P), z], -1).reshape(-1, 3)


def ring(n=4000):
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    return np.stack([1 + np.cos(a), 0 * a, np.sin(a)], -1)


TOR, RNG = torus_surface(), ring()
S0 = np.vstack([TOR, RNG])
TORs, RNGs = torus_surface(120, 120), ring(1200)       # облегчённая выборка для сканов
S0s = np.vstack([TORs, RNGs])


def in_torus_body(P):            # замкнутое тело рогатого тора (с поверхностью)
    rho = np.hypot(P[:, 0], P[:, 1])
    return (rho - 0.5) ** 2 + P[:, 2] ** 2 <= 0.25 + 1e-12


# ---------------------------------------------------------------- жёсткие акты
def rot(axis, ang):
    k = axis / np.linalg.norm(axis)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + sin(ang) * K + (1 - cos(ang)) * K @ K


def act(pose, X, u=1.0, sense=1):
    """O: полуоборот вокруг нормали кольца через O; T: вокруг оси тора через T."""
    M, t = pose
    if X == "O":
        piv, ax = M @ O0 + t, M @ NR0
    else:
        piv, ax = M @ T0 + t, M @ AXT0
    Rm = rot(ax, sense * pi * u)
    return Rm @ M, Rm @ (t - piv) + piv


ID = (np.eye(3), np.zeros(3))
MIRROR = (np.diag([-1., 1, 1]), np.array([1., 0, 0]))   # тот же Qf, отражённый через x=1/2


def ap(pose, P):
    return P @ pose[0].T + pose[1]


def history(seq, start=ID):
    poses = [start]
    for X in seq:
        poses.append(act(poses[-1], X))
    return poses


def eaxis(pose):                 # направление T->O
    return pose[0] @ (O0 - T0)


ok_all = []


def check(name, cond):
    ok_all.append(bool(cond))
    say(("  [OK] " if cond else "  [FAIL] ") + name)


# =========================================================================
head("0. Геометрия Qf и четыре порядка (контроль DS-I01 / DS-I03 §2)")
d_tor = np.abs(np.hypot(np.hypot(TOR[:, 0], TOR[:, 1]) - 0.5, TOR[:, 2]) - 0.5).max()
say(f"  невязка уравнения рогатого тора на выборке: {d_tor:.2e}")
say(f"  кольцо ∩ поверхность тора: точек выборки кольца на торе = "
    f"{int((np.abs(np.hypot(np.hypot(RNG[:,0],RNG[:,1])-0.5,RNG[:,2])-0.5)<1e-9).sum())} (только касп)")
inside = in_torus_body(RNG) & (np.linalg.norm(RNG, axis=1) > 1e-9)
check("кольцо не входит в открытое тело тора (НП-2)", not inside.any())
for seq in ("OT", "OO", "TO", "TT"):
    P = history(seq)
    xs = [(round(float(ap(p, T0[None])[0, 0]), 9), round(float(ap(p, O0[None])[0, 0]), 9)) for p in P]
    es = [round(float(eaxis(p)[0]), 9) for p in P]
    comp = P[-1]
    say(f"  {seq}: (T_x,O_x) {xs}; e_x {es}")
c = history("OT")[-1]
check("OT: (x,y,z) -> (x+2,-y,-z)", np.allclose(c[0], np.diag([1, -1, -1])) and np.allclose(c[1], [2, 0, 0]))
for s in (1, -1):
    mx = 0
    for u in np.linspace(0, 1, 101):
        p = act(ID, "O", u, s)
        Rp = ap(p, RNG)
        mx = max(mx, np.abs(np.linalg.norm(Rp - O0, axis=1) - 1).max(), np.abs(Rp[:, 1]).max())
    say(f"  акт O, смысл {s:+d}: максимум отклонения от локуса кольца по 101 позе {mx:.1e}")


# =========================================================================
head("A. Контроли DS-I03 §3: одна область H (теперь — отрицательные контроли слияния)")
r16 = (12 / pi) ** (1 / 3)
f_ax = lambda cx, P=S0: np.sqrt(((P - np.array([cx, 0, 0])) ** 2).sum(1)).max()
say(f"  r(V=16)          = {r16:.9f}   (DS-I03: 1.563185284)")
say(f"  4π(1.5)^3/3      = {4*pi*1.5**3/3:.9f}   (DS-I03: 14.137166941)")
say(f"  max|p-c| при c=(0.5,0,0): {f_ax(0.5):.9f}  (МВШ полного Qf, радиус 1.5)")
lo = brentq(lambda x: f_ax(x) - r16, 0.3, 0.5, xtol=1e-12)
hi = brentq(lambda x: f_ax(x) - r16, 0.5, 0.7, xtol=1e-12)
say(f"  допустимые центры на оси: [{lo:.9f}, {hi:.9f}]  (DS-I03: [0.436814716, 0.563185284])")
check("интервал центров совпадает с 2-r, r-1", abs(lo - (2 - r16)) < 1e-8 and abs(hi - (r16 - 1)) < 1e-8)
yl = brentq(lambda y: np.sqrt(((S0 - np.array([0.5, y, 0])) ** 2).sum(1)).max() - r16, 0, 1)
zl = brentq(lambda z: np.sqrt(((S0 - np.array([0.5, 0, z])) ** 2).sum(1)).max() - r16, 0, 1)
say(f"  поперечная свобода центра при x=0.5: |y|<= {yl:.6f}, |z|<= {zl:.6f}  "
    "(семейство трёхмерное, не только отрезок)")
A16 = 4 * pi * r16 ** 2
say(f"  A = 4πr^2 = {A16:.9f}   (DS-I03: 30.706532683)")
for name, cx in (("позади", lo), ("посередине", 0.5), ("впереди", hi)):
    say(f"   {name:11s} c={cx:.6f}  слой спереди {cx + r16 - 2:.6f}  сзади {-1 - (cx - r16):.6f}")
h = 2 * r16 - 3
vseg = pi * h * h * (r16 - h / 3)
say(f"  max передний сегмент: h={h:.9f}, V={vseg:.9f} = {100*vseg/16:.6f}% H "
    "(DS-I03: 0.126370567, 0.076311254, 0.476945%)")
check("числа §3.1 воспроизведены", abs(vseg - 0.076311254) < 2e-9 and abs(A16 - 30.706532683) < 1e-8)
# капсула §3.2
V83 = 8 * pi / 3
q = brentq(lambda q: pi * (3 * q * q - 2 * q ** 3 / 3) - V83, 1.0, 1.5, xtol=1e-14)
L = 3 - 2 * q
Acap = 6 * pi * q
Aiso83 = 4 * pi * (3 * V83 / (4 * pi)) ** (2 / 3)
say(f"  капсула: q={q:.9f}, L={L:.9f}, A=6πq={Acap:.9f}, изопериметр. граница {Aiso83:.9f}")
check("числа §3.2 воспроизведены", abs(q - 1.081753493) < 1e-9 and abs(Acap - 20.390572966) < 1e-8)


def dist_seg(P, x1, x2):
    xc = np.clip(P[:, 0], x1, x2)
    return np.sqrt((P[:, 0] - xc) ** 2 + P[:, 1] ** 2 + P[:, 2] ** 2)


gap = q - dist_seg(S0, -1 + q, 2 - q).max()
say(f"  запас вмещения S в капсулу: {gap:.2e} (касание по кольцу и экватору тора)")
check("капсула вмещает S (включая касание)", gap > -1e-9)
say("  §3.3: функционал зависит только от S; жёсткий акт g переводит минимум H0 в g·H0.")
say("        После акта O: e = −x, значит передняя асимметрия в общей оси меняет знак.")


# =========================================================================
head("B1. Две капли: минимальные шары, содержащие каждый носитель")


def meb(P, x0):
    f = lambda c: np.sqrt(((P - c) ** 2).sum(1)).max()
    best = None
    for st in (x0, x0 + [0.1, 0.1, 0.1], x0 - [0.1, -0.05, 0.1]):
        r = minimize(f, st, method="Nelder-Mead", options=dict(xatol=1e-10, fatol=1e-12, maxiter=20000))
        if best is None or r.fun < best.fun:
            best = r
    return best.x, best.fun


cT, rT = meb(TORs, np.array([0.2, 0.1, -0.1]))
cO, rO = meb(RNGs, np.array([0.8, 0.1, 0.1]))
say(f"  МВШ(тор):    центр {cT}, радиус {rT:.9f}")
say(f"  МВШ(кольцо): центр {cO}, радиус {rO:.9f}")
check("МВШ тора = шар R вокруг T; МВШ кольца = шар R вокруг O",
      np.allclose(cT, T0, atol=1e-6) and np.allclose(cO, O0, atol=1e-6) and abs(rT - 1) < 1e-8 and abs(rO - 1) < 1e-8)
say("  Причина: экватор тора и кольцо — окружности радиуса R; шар радиуса R содержит такую")
say("  окружность только как большой круг, т.е. с центром в её центре.")
Vb = 4 * pi / 3
lens = pi * (4 + 1) * (2 - 1) ** 2 / 12
uni = 2 * Vb - lens
say(f"  V1={Vb:.9f}; V∩={lens:.9f} (=5π/12 {5*pi/12:.9f}); V∪={uni:.9f} (=9π/4 {9*pi/4:.9f})")
# независимая сеточная проверка объёмов
g = np.linspace(-1.0, 2.0, 361)[:-1] + 1.5 / 360
gy = np.linspace(-1.0, 1.0, 241)[:-1] + 1.0 / 240
X, Y, Z = np.meshgrid(g, gy, gy, indexing="ij")
dv = (3 / 360) * (2 / 240) ** 2
inT = X ** 2 + Y ** 2 + Z ** 2 <= 1
inO = (X - 1) ** 2 + Y ** 2 + Z ** 2 <= 1
say(f"  сетка 360x240x240: V∩≈{(inT&inO).sum()*dv:.4f}, V∪≈{(inT|inO).sum()*dv:.4f}")
check("V∩ и V∪ по сетке", abs((inT & inO).sum() * dv - lens) < 5e-3 and abs((inT | inO).sum() * dv - uni) < 5e-3)
say(f"  дефицит от «двух целых шаров»: 2V1−V∪ = V∩ = {lens:.6f} = {lens/(2*Vb):.5f}·2V1 (5/32)")
say(f"  длина объединения вдоль e: 3R; длина двух целых ячеек 4R; 3R/4R = 0.75")

head("B2. Раздельные капли: перекрытие неизбежно")
# любой шар с тором содержит T внутри, любой шар с кольцом содержит T
worst_T = np.inf
rng = np.random.default_rng(20261226)
for _ in range(400):
    c = rng.normal(size=3) * rng.uniform(0, 0.8)
    r = np.sqrt(((TORs - c) ** 2).sum(1)).max()            # наименьший радиус с этим центром
    worst_T = min(worst_T, r - np.linalg.norm(c - T0))
say(f"  400 случайных шаров, содержащих тор: min(r − |c−T|) = {worst_T:.4f} > 0 → T внутри")
check("T — внутренняя точка любого шара с тором", worst_T > 0)
say("  T лежит на кольце ⇒ шар кольца содержит T ⇒ внутренности двух капель пересекаются.")
say("  Если внутренности двух шаров не пересекаются (касание или разнесение), то S∖{p}")
say("  распадается по шарам; S∖{T} = (тор∖T) ⊔ (кольцо∖T), а при p≠T связно. Тор в одном шаре,")
say("  кольцо в другом требовало бы p=T на границе шара тора — невозможно (T внутри).")
say("  Значит весь S лежит в ОДНОМ шаре радиуса ≥ 1.5R, второй шар без носителей.")
# численный контроль на осевых парах с непересекающимися внутренностями
best = None
for r in np.linspace(1.0, 1.6, 121):
    for x1 in np.linspace(-1.5, 2.0, 141):
        c1, c2 = np.array([x1, 0, 0]), np.array([x1 + 2 * r, 0, 0])
        dd = np.minimum(np.linalg.norm(S0s - c1, axis=1), np.linalg.norm(S0s - c2, axis=1))
        if dd.max() <= r + 1e-12:
            best = r if best is None else min(best, r)
            break
    if best is not None:
        break
say(f"  осевой перебор пар непересекающихся равных шаров: наименьший r ≈ {best:.3f}")
check("раздельная пара требует r ≥ 1.5 (одна капля несёт весь Qf)", best is not None and best >= 1.5 - 0.006)


# =========================================================================
head("B3. Две капли B(T,R)∪B(O,R) и стандартный двойной пузырь")


def cap_vol(r, h):
    return pi * h * h * (3 * r - h) / 3


def bubble(r1, r2):
    """Стандартный двойной пузырь: c1=(0,0,0), c2=(d,0,0). Возвращает словарь."""
    d = sqrt(r1 * r1 + r2 * r2 - r1 * r2)
    x0 = (d * d + r1 * r1 - r2 * r2) / (2 * d)
    a = sqrt(r1 * r1 - x0 * x0)
    h1, h2 = r1 - x0, r2 - (d - x0)
    if abs(r1 - r2) < 1e-13:
        r3, h3, s3, Ap = np.inf, 0.0, np.inf, pi * a * a
        t3 = np.array([0.0, -1.0])
        v3 = 0.0
    else:
        r3 = r1 * r2 / abs(r2 - r1)
        s3 = sqrt(r3 * r3 - a * a)
        h3 = r3 - s3
        Ap = 2 * pi * r3 * h3
        v3 = cap_vol(r3, h3)
        sgn = 1.0 if r1 < r2 else -1.0         # перегородка выгнута в больший пузырь
        t3 = np.array([sgn * a, -s3]) / r3
    if r1 <= r2:
        V1 = 4 * pi * r1 ** 3 / 3 - cap_vol(r1, h1) + v3
        V2 = 4 * pi * r2 ** 3 / 3 - cap_vol(r2, h2) - v3
    else:
        V1 = 4 * pi * r1 ** 3 / 3 - cap_vol(r1, h1) - v3
        V2 = 4 * pi * r2 ** 3 / 3 - cap_vol(r2, h2) + v3
    Aout = 4 * pi * r1 * r1 - 2 * pi * r1 * h1 + 4 * pi * r2 * r2 - 2 * pi * r2 * h2
    t1 = np.array([-a, x0]) / r1
    t2 = np.array([a, d - x0]) / r2
    return dict(r1=r1, r2=r2, d=d, x0=x0, a=a, r3=r3, V1=V1, V2=V2, Aout=Aout, Ap=Ap,
                bal=np.linalg.norm(t1 + t2 + t3), ang12=acos(np.clip(t1 @ t2, -1, 1)),
                ang13=acos(np.clip(t1 @ t3, -1, 1)), ang23=acos(np.clip(t2 @ t3, -1, 1)))


bb = bubble(1.0, 1.0)
say(f"  r1=r2=1: d={bb['d']:.12f} (=|TO|), плоскость x0={bb['x0']:.6f}, радиус стыка a={bb['a']:.9f} (=√3/2)")
say(f"  углы между плёнками в стыке: {np.degrees(bb['ang12']):.9f}°, {np.degrees(bb['ang13']):.9f}°, "
    f"{np.degrees(bb['ang23']):.9f}°; |Σ конормалей|={bb['bal']:.1e}")
check("пара B(T,R),B(O,R) с плоской перегородкой удовлетворяет правилу Плато 120°",
      bb["bal"] < 1e-12 and abs(np.degrees(bb["ang12"]) - 120) < 1e-9)
say(f"  объёмы камер {bb['V1']:.9f}, {bb['V2']:.9f} (=9π/8 {9*pi/8:.9f}); сумма {bb['V1']+bb['V2']:.9f}")
say(f"  внешняя площадь {bb['Aout']:.9f} (=6π {6*pi:.9f}); перегородка {bb['Ap']:.9f} (=3π/4); "
    f"всего {bb['Aout']+bb['Ap']:.9f} (=27π/4 {27*pi/4:.9f})")


def eq_family(dd, Vc=9 * pi / 8):
    """Две равные сферические шапки радиуса ρ, центры на расстоянии δ=dd·ρ, плоская перегородка."""
    hh = 1 - dd / 2
    vol1 = 4 * pi / 3 - cap_vol(1, hh)
    rho = (Vc / vol1) ** (1 / 3)
    Aout = 2 * (4 * pi - 2 * pi * hh) * rho ** 2
    Ap = pi * (1 - (dd / 2) ** 2) * rho ** 2
    return Aout + Ap, rho


res = minimize_scalar(lambda dd: eq_family(dd)[0], bounds=(0.05, 1.95), method="bounded",
                      options=dict(xatol=1e-12))
say(f"  семейство «две равные шапки + плоскость», V камеры=9π/8: минимум при δ/ρ={res.x:.9f}, "
    f"ρ={eq_family(res.x)[1]:.9f}, A={res.fun:.9f}")
check("минимум семейства в точности δ=ρ=R (стандартный пузырь)", abs(res.x - 1) < 1e-6)
for dd in (0.6, 0.8, 1.0, 1.2, 1.4):
    say(f"     δ/ρ={dd:.1f}: A={eq_family(dd)[0]:.6f}")
# носители на стыке
ring_cross = RNG[np.abs(RNG[:, 0] - 0.5) < 2e-3]
eq = np.stack([np.cos(np.linspace(0, 2 * pi, 4000, endpoint=False)),
               np.sin(np.linspace(0, 2 * pi, 4000, endpoint=False)), np.zeros(4000)], -1)
eq_cross = eq[np.abs(eq[:, 0] - 0.5) < 2e-3]
say(f"  кольцо пересекает x=1/2 в (1/2,0,±√3/2): ρ_yz = {np.hypot(ring_cross[:,1],ring_cross[:,2]).round(4)[:4]}")
say(f"  экватор тора пересекает x=1/2 в (1/2,±√3/2,0): ρ_yz = {np.hypot(eq_cross[:,1],eq_cross[:,2]).round(4)[:4]}")
say("  → оба больших круга проходят через окружность стыка, четыре точки через 90°.")
# поверхность тора в плоскости перегородки
ph = np.linspace(0, 2 * pi, 20001)
xs_ = []
bsol = []
for p_ in ph[:-1:50]:
    f = lambda b: (0.5 + 0.5 * cos(b)) * cos(p_) - 0.5
    for bb0, bb1 in ((0, pi), (pi, 2 * pi)):
        try:
            b = brentq(f, bb0, bb1)
            rho = 0.5 + 0.5 * cos(b)
            bsol.append(np.hypot(rho * sin(p_), 0.5 * sin(b)))
        except ValueError:
            pass
say(f"  след поверхности тора на перегородке: max ρ_yz={max(bsol):.6f} (≤ √3/2={sqrt(3)/2:.6f})")
ring_T = (RNG[:, 0] < 0.5).mean()
say(f"  доля длины кольца в камере T (x<1/2): {ring_T:.6f} (=1/3)")
tor_area_w = (0.5 + 0.5 * np.cos(np.linspace(0, 2*pi, 400, endpoint=False)))[None, :].repeat(400, 0).ravel()
say(f"  доля площади тора в камере O (x>1/2): {(tor_area_w*(TOR[:,0]>0.5)).sum()/tor_area_w.sum():.6f}")


def seg_area(rho, h):
    if rho <= h:
        return 0.0
    return rho * rho * acos(h / rho) - h * sqrt(rho * rho - h * h)


def vol_split(hull=False, h=0.5):
    def ar(z):
        w = sqrt(max(0.25 - z * z, 0))
        r2, r1 = 0.5 + w, 0.5 - w
        full = pi * r2 * r2 - (0 if hull else pi * r1 * r1)
        right = seg_area(r2, h) - (0 if hull else seg_area(r1, h))
        return full, right
    Vf = quad(lambda z: ar(z)[0], -0.5, 0.5, epsabs=1e-13, limit=200)[0]
    Vr = quad(lambda z: ar(z)[1], -0.5, 0.5, epsabs=1e-13, limit=200)[0]
    return Vf, Vr


Vtor, VtorO = vol_split(False)
Vhull, VhullO = vol_split(True)
say(f"  тело тора: V={Vtor:.9f} (=π²/4 {pi*pi/4:.9f}); в камере O: {VtorO:.6f}; в камере T: {Vtor-VtorO:.6f}")
say(f"  выпуклая оболочка тора: V={Vhull:.9f} (=5π/12+π²/8 {5*pi/12+pi*pi/8:.9f}); в O: {VhullO:.6f}")
check("объёмы тела и оболочки тора", abs(Vtor - pi * pi / 4) < 1e-9 and abs(Vhull - (5 * pi / 12 + pi * pi / 8)) < 1e-9)


# =========================================================================
head("B4. Нужна ли стяжка: одна внешняя граница не удерживает две капли")
say("  Скругление вогнутого шва объединения B(T)∪B(O) тором-галтелью радиуса ε (меридиан x,ρ):")
for eps in (0.2, 0.1, 0.05, 0.02, 0.01):
    F = np.array([0.5, sqrt((1 + eps) ** 2 - 0.25)])
    Q1 = F / np.linalg.norm(F)
    Q2 = np.array([1, 0]) + (F - [1, 0]) / np.linalg.norm(F - [1, 0])
    P = np.array([0.5, sqrt(3) / 2])
    n = 20001
    # дуги сфер Q1->P и P->Q2 и дуга галтели Q1->Q2 (ближе к оси)
    a1, aP = np.arctan2(Q1[1], Q1[0]), np.arctan2(P[1], P[0])
    s1 = np.linspace(a1, aP, n); arc1 = np.stack([np.cos(s1), np.sin(s1)], -1)
    b2, bP = np.arctan2(Q2[1], Q2[0] - 1), np.arctan2(P[1], P[0] - 1)
    s2 = np.linspace(bP, b2, n); arc2 = np.stack([1 + np.cos(s2), np.sin(s2)], -1)
    g1, g2 = np.arctan2(Q1[1] - F[1], Q1[0] - F[0]), np.arctan2(Q2[1] - F[1], Q2[0] - F[0])
    if g2 < g1:
        g2 += 2 * pi
    sg = np.linspace(g1, g2, n); fil = F + eps * np.stack([np.cos(sg), np.sin(sg)], -1)

    def surf(c):
        ds = np.linalg.norm(np.diff(c, axis=0), axis=1)
        rm = 0.5 * (c[1:, 1] + c[:-1, 1])
        return 2 * pi * (rm * ds).sum()
    poly = np.vstack([arc1, arc2[1:], fil[::-1][1:]])
    x_, y_ = poly[:, 0], poly[:, 1]
    cross = x_ * np.roll(y_, -1) - np.roll(x_, -1) * y_
    Ar = 0.5 * cross.sum()
    cy = ((y_ + np.roll(y_, -1)) * cross).sum() / (6 * Ar)
    dV = 2 * pi * cy * abs(Ar)
    dA = surf(fil) - surf(arc1) - surf(arc2)
    say(f"   ε={eps:5.2f}: ΔA={dA:+.6f}, ΔV={dV:+.6f}, ΔA−(2/R)ΔV={dA-2*dV:+.6f}")
say("  ΔA ~ −ε, ΔV ~ ε²: при сохранении объёма (сдвиг свободных участков сфер, dA/dV=2/R)")
say("  площадь уменьшается ⇒ двухлобовая форма с вогнутым швом НЕ минимум одной границы.")
say("  Шов при 120° стационарен только вместе с внутренней перегородкой и двумя заданными объёмами.")


# =========================================================================
head("B5. Обмен объёмом между каплями (сдвиг перегородки) при постоянном общем объёме")


def bubble_t(t, Vtot):
    """Стандартный пузырь с долями t, 1-t (t<=1/2: камера 1 меньше)."""
    if abs(t - 0.5) < 1e-12:
        k = 1.0
    else:
        fr = lambda k: (lambda b: b["V1"] / (b["V1"] + b["V2"]))(bubble(k, 1.0)) - t
        k = brentq(fr, 1e-4, 1 - 1e-12, xtol=1e-14)
    b = bubble(k, 1.0)
    s = (Vtot / (b["V1"] + b["V2"])) ** (1 / 3)
    out = bubble(k * s, s)
    return out


def violation(c1x, b, P, flip=False):
    """max_p min_i(|p-c_i|-r_i) для осевой пары; flip: камера 1 со стороны O (справа)."""
    if not flip:
        c1, c2, r1, r2 = c1x, c1x + b["d"], b["r1"], b["r2"]
    else:
        c1, c2, r1, r2 = c1x, c1x - b["d"], b["r1"], b["r2"]
    d1 = np.sqrt((P[:, 0] - c1) ** 2 + P[:, 1] ** 2 + P[:, 2] ** 2) - r1
    d2 = np.sqrt((P[:, 0] - c2) ** 2 + P[:, 1] ** 2 + P[:, 2] ** 2) - r2
    return np.minimum(d1, d2).max()


def feasible_interval(b, flip, P=S0s, span=(-1.5, 2.5), n=801):
    xs = np.linspace(*span, n)
    g = np.array([violation(x, b, P, flip) for x in xs])
    ok = g <= 1e-9
    if not ok.any():
        j = int(np.argmin(g))
        r = minimize_scalar(lambda x: violation(x, b, S0, flip), bounds=(xs[max(j-1,0)], xs[min(j+1,n-1)]),
                            method="bounded", options=dict(xatol=1e-10))
        return None, r.fun, r.x
    idx = np.where(ok)[0]
    lo_, hi_ = xs[idx[0]], xs[idx[-1]]
    f = lambda x: violation(x, b, S0, flip)
    if idx[0] > 0:
        lo_ = brentq(f, xs[idx[0] - 1], xs[idx[0]], xtol=1e-11) if f(xs[idx[0]]) <= 0 else lo_
    if idx[-1] < n - 1:
        hi_ = brentq(f, xs[idx[-1]], xs[idx[-1] + 1], xtol=1e-11) if f(xs[idx[-1]]) <= 0 else hi_
    return (lo_, hi_), 0.0, None


for Vtot, lab in ((9 * pi / 4, "9π/4 (плотная пара)"), (8 * pi / 3, "8π/3 (две ячейки по 4π/3)")):
    say(f"  Общий объём {lab}:")
    for t in (0.5, 0.48, 0.45, 0.40, 0.30, 0.20):
        b = bubble_t(t, Vtot)
        row = f"   t={t:.2f}: r1={b['r1']:.5f} r2={b['r2']:.5f} d={b['d']:.5f} A={b['Aout']+b['Ap']:.6f} " \
              f"(внеш. {b['Aout']:.6f})"
        for flip, nm in ((False, "малая у T"), (True, "малая у O")):
            iv, g, x = feasible_interval(b, flip)
            row += f" | {nm}: " + (f"c1∈[{iv[0]:.5f},{iv[1]:.5f}]" if iv else f"нет (min наруш. {g:.4f})")
        say(row)
def feas_sign(t, Vtot, flip):
    iv, g, _ = feasible_interval(bubble_t(t, Vtot), flip)
    return g if iv is None else -(iv[1] - iv[0]) - 1e-9


for flip, nm in ((False, "малая камера у T"), (True, "малая камера у O")):
    tmin = brentq(lambda t: feas_sign(t, 8 * pi / 3, flip), 0.40, 0.45, xtol=1e-7)
    bt = bubble_t(tmin, 8 * pi / 3)
    say(f"  8π/3, {nm}: крайняя допустимая доля t*={tmin:.6f}; A={bt['Aout']+bt['Ap']:.6f}; "
        f"r1={bt['r1']:.5f}, r2={bt['r2']:.5f}")
b8 = bubble_t(0.5, 8 * pi / 3)
iv8, _, _ = feasible_interval(b8, False)
mid_lo, mid_hi = iv8[0] + b8["d"] / 2 - 0.5, iv8[1] + b8["d"] / 2 - 0.5
say(f"  равная пара при 8π/3: r={b8['r1']:.9f} (=(32/27)^(1/3) {(32/27)**(1/3):.9f}); смещение середины пары "
    f"вдоль e: δ∈[{mid_lo:.6f}, {mid_hi:.6f}]")
b9 = bubble_t(0.5, 9 * pi / 4)
iv9, _, _ = feasible_interval(b9, False)
say(f"  равная пара при 9π/4: допустимые c1 {iv9} → единственная посадка c1=T, c2=O")
check("плотная пара 9π/4 посажена единственно (с точностью выборки)", abs(iv9[0]) < 2e-3 and abs(iv9[1]) < 2e-3)

# =========================================================================
head("B6. U, H, H∖U, Q3: доли объёма (U = тело тора — единственный объёмный кандидат)")
VU = Vtor
rows = [
    ("сфера V=16 (контроль слияния)", 16.0),
    ("капсула V=8π/3 (контроль слияния)", 8 * pi / 3),
    ("две капли B(T)∪B(O), V=9π/4", 9 * pi / 4),
    ("«две целые ячейки» 2·4π/3 (двойной счёт)", 8 * pi / 3),
]
for nm, VH in rows:
    say(f"  {nm:44s} V(H)={VH:8.4f}  V(U)/V(H)={VU/VH:.4f}  свободно {1-VU/VH:.4f}")
say(f"  тело тора / одна ячейка 4π/3 = {VU/(4*pi/3):.5f} (=3π/16); с оболочкой {Vhull/(4*pi/3):.5f}")
say(f"  кольцо (1D) и поверхность тора (2D): мера объёма 0 — в U не входят.")
cT_free = 9 * pi / 8 - (Vtor - VtorO)
cO_free = 9 * pi / 8 - VtorO
say(f"  свободно в камере T: {cT_free:.6f} ({cT_free/(9*pi/8):.4f} камеры); в камере O: {cO_free:.6f} "
    f"({cO_free/(9*pi/8):.4f}); доля свободного на стороне O: {cO_free/(cT_free+cO_free):.4f}")
say("  V(U)=3/4·V(H) не следует ни из одной воспроизводимой конструкции U выше.")
say("  3/4 точно равно ЛИНЕЙНОМУ отношению 3R/4R: длина пары B(T)∪B(O) к двум диаметрам ячеек;")
say(f"  в объёме та же пара даёт V∪/(2V1)=27/32={27/32:.5f}, перекрытие 5/32={5/32:.5f} (а не 1/4).")

# =========================================================================
head("B7. Келли: свободная часть после O и после T при жёстком переносе H")


def free_centroid_offset(VH, cH):      # центроид H∖U вдоль e от середины TO (тело тора в T)
    return (VH * cH - VU * 0.0) / (VH - VU) - 0.5


models = [("сфера, центр впереди", 16.0, hi), ("сфера, центр позади", 16.0, lo),
          ("капсула", 8 * pi / 3, 0.5), ("две капли 9π/4", 9 * pi / 4, 0.5)]
say("  δ_f = смещение центроида H∖U от середины TO вдоль собственного e (T→O):")
for nm, VH, cH in models:
    say(f"    {nm:24s} δ_f = {free_centroid_offset(VH, cH):+.6f}")
say("  Знак той же величины в общей оси +x = δ_f·(e·x̂) по ходам:")
for seq, st in (("OT", ID), ("OO", ID), ("TO", ID), ("TT", ID), ("OT", MIRROR)):
    P = history(seq, st)
    ex = [int(round(float(eaxis(p)[0]))) for p in P]
    tag = seq + (" (зеркальный старт W)" if st is MIRROR else "")
    say(f"    {tag:24s} e_x: {ex}   → «свободное спереди по +x» для δ_f>0: {['да' if e>0 else 'нет' for e in ex]}")
say("  Вывод: по e свободная часть всегда со стороны O (не меняется), по +x чередуется +,−,+")
say("  одинаково для OT, OO, TO, TT; перенос и возврат не различаются этим признаком.")

# =========================================================================
head("B8. Условный контроль: «ленивое» обновление H на собственных событиях")
say("  Посылка [Г, не HONC]: H обновляется только на конце акта; если новое S ⊂ старой H, H не")
say("  меняется, иначе H сдвигается минимально внутри вырожденного семейства. Мера сдвига берётся")
say("  в общем кадре — это добавочная посылка «покоя относительно общего кадра», не память Q3.")


def lazy_run(seq, a_, b_, m0=None):
    """1D-модель по оси x: середина TO = xs, e=±1, допустимые δ∈[-a_, b_] вдоль e."""
    pose = ID
    xs = 0.5
    e = 1
    m = xs if m0 is None else m0
    out = []
    for X in seq:
        pose = act(pose, X)
        xs = float(0.5 * (ap(pose, T0[None])[0, 0] + ap(pose, O0[None])[0, 0]))
        e = int(round(float(eaxis(pose)[0])))
        dlo, dhi = sorted((xs - e * a_, xs + e * b_))
        m_new = min(max(m, dlo), dhi)
        out.append((X, round(xs, 6), e, round((m_new - xs) * e, 6), round(abs(m_new - m), 6)))
        m = m_new
    return out, m


for nm, a_, b_ in (("сфера V=16", r16 - 1.5, r16 - 1.5), ("равная пара 8π/3", -mid_lo, mid_hi)):
    say(f"  {nm}: a={a_:.6f}, b={b_:.6f}")
    for seq in ("OTOT", "OOOO", "TTTT", "TOTO"):
        out, _ = lazy_run(seq, a_, b_)
        say(f"    {seq}: δ_e после актов {[o[3] for o in out]}")
    # сильнейший контроль Интегратора: поза (0,1) из (0,-1) через T и из (2,1) через O
    o1, _ = lazy_run("TT", a_, b_)        # (0,1)->(0,-1)->(0,1): пришли через T
    o2, _ = lazy_run("OO", a_, b_)        # (0,1)->(2,1)->(0,1): пришли через O
    say(f"    поза (0,1) после T: δ_e={o1[-1][3]:+.6f}; после O: δ_e={o2[-1][3]:+.6f} → "
        f"{'различимы' if abs(o1[-1][3]-o2[-1][3])>1e-9 else 'неразличимы'}")
    # выбор следующего акта по минимуму обновления H
    seqsel = ""
    pose_m = 0.5
    for start in ("O", "T"):
        seq = start
        for _ in range(5):
            out, m = lazy_run(seq, a_, b_)
            costs = {}
            for X in "OT":
                o, _ = lazy_run(seq + X, a_, b_)
                costs[X] = o[-1][4]
            seq += min(costs, key=costs.get) if abs(costs["O"] - costs["T"]) > 1e-12 else "?"
            if seq[-1] == "?":
                break
        say(f"    правило «минимальное обновление H», старт {start}: {seq}  (стоимости в конце {costs})")
    check(f"{nm}: минимальное обновление даёт возврат (повтор опоры), не OT",
          all(lazy_run(s + "O", a_, b_)[0][-1][4] < lazy_run(s + "T", a_, b_)[0][-1][4] for s in ("O", "TO"))
          and all(lazy_run(s + "T", a_, b_)[0][-1][4] < lazy_run(s + "O", a_, b_)[0][-1][4] for s in ("T", "OT")))
say("  Лемма ковариантности: правило выбора F(S,H,U), ковариантное к движениям (вкл. отражения),")
say("  при жёстко переносимом (S,H,U) выбирает каждый раз один и тот же тип опоры ⇒ OO… или TT….")
say("  Чередование OT требует внутренней переменной, которая НЕ переносится жёстко и меняется на")
say("  каждом акте; ленивая H — пример такой переменной, но с выбором по минимуму обновления даёт возврат.")


# =========================================================================
head("C. Независимая вариационная задача: min площадь внешней границы при V(H)=V0, H ⊇ S")
say("  Класс: H звёздна относительно середины TO c=(0.5,0,0); граница — r(u) на икосфере;")
say("  ограничение r ≥ r_min(u) из 164 000 точек S (консервативно: /cos угла треугольника).")
say("  Расширенный лагранжиан + L-BFGS-B. Это внешняя граница Q2/Q3 без внутренней перегородки.")
C0 = MID0.copy()


def icosphere(level):
    t = (1 + 5 ** 0.5) / 2
    V = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t),
                  (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float)
    V /= np.linalg.norm(V, axis=1)[:, None]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2),
         (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5),
         (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    Vl = list(V)
    for _ in range(level):
        cache, nF = {}, []

        def mid(i, j):
            key = (min(i, j), max(i, j))
            if key not in cache:
                m = Vl[i] + Vl[j]
                cache[key] = len(Vl)
                Vl.append(m / np.linalg.norm(m))
            return cache[key]
        for a, b, c in F:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            nF += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        F = nF
    U, F = np.array(Vl), np.array(F)
    if (U[F[:, 0]] * np.cross(U[F[:, 1]], U[F[:, 2]])).sum() < 0:
        F = F[:, ::-1]
    return U, F


def AV(r, U, F, grad=True):
    P = r[:, None] * U
    p0, p1, p2 = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
    n = np.cross(p1 - p0, p2 - p0)
    nn = np.linalg.norm(n, axis=1)
    A = 0.5 * nn.sum()
    c12 = np.cross(p1, p2)
    V = (p0 * c12).sum() / 6
    if not grad:
        return A, V
    nh = n / nn[:, None]
    gA = np.zeros_like(P)
    gV = np.zeros_like(P)
    np.add.at(gA, F[:, 0], 0.5 * np.cross(nh, p2 - p1))
    np.add.at(gA, F[:, 1], 0.5 * np.cross(nh, p0 - p2))
    np.add.at(gA, F[:, 2], 0.5 * np.cross(nh, p1 - p0))
    np.add.at(gV, F[:, 0], c12 / 6)
    np.add.at(gV, F[:, 1], np.cross(p2, p0) / 6)
    np.add.at(gV, F[:, 2], np.cross(p0, p1) / 6)
    return A, V, (gA * U).sum(1), (gV * U).sum(1)


def locate(U, F, u):
    cen = U[F].mean(1)
    cen /= np.linalg.norm(cen, axis=1)[:, None]
    _, idx = cKDTree(cen).query(u, k=10)
    face = -np.ones(len(u), int)
    for j in range(idx.shape[1]):
        f = F[idx[:, j]]
        a, b, c = U[f[:, 0]], U[f[:, 1]], U[f[:, 2]]
        ins = ((np.cross(a, b) * u).sum(1) >= -1e-13) & ((np.cross(b, c) * u).sum(1) >= -1e-13) & \
              ((np.cross(c, a) * u).sum(1) >= -1e-13) & (face < 0)
        face[ins] = idx[ins, j]
    assert (face >= 0).all(), "точка вне найденных треугольников"
    return face


def radial_lower(U, F, P, c=C0):
    Q = P - c
    rr = np.linalg.norm(Q, axis=1)
    u = Q / rr[:, None]
    face = locate(U, F, u)
    f = F[face]
    cosmin = np.min(np.stack([(U[f[:, k]] * u).sum(1) for k in range(3)], 1), 1)
    need = rr / cosmin
    rmin = np.zeros(len(U))
    for k in range(3):
        np.maximum.at(rmin, f[:, k], need)
    return rmin


def mesh_violation(r, U, F, P, c=C0):
    """Точная проверка: |p-c| минус расстояние до плоскости грани вдоль луча (≤0 — вмещено)."""
    Q = P - c
    rr = np.linalg.norm(Q, axis=1)
    u = Q / rr[:, None]
    face = locate(U, F, u)
    f = F[face]
    p0, p1, p2 = (r[f[:, k], None] * U[f[:, k]] for k in range(3))
    n = np.cross(p1 - p0, p2 - p0)
    s = (n * p0).sum(1) / (n * u).sum(1)
    return (rr - s).max()


def radial_eval(r, U, F, u):
    face = locate(U, F, u)
    f = F[face]
    p0, p1, p2 = (r[f[:, k], None] * U[f[:, k]] for k in range(3))
    n = np.cross(p1 - p0, p2 - p0)
    return (n * p0).sum(1) / (n * u).sum(1)


def solve(U, F, rmin, V0, r0, mu=20.0, outer=25, tol=1e-10):
    r = np.maximum(r0, rmin)
    lam = -2.0 / (3 * V0 / (4 * pi)) ** (1 / 3)
    for it in range(outer):
        def fun(x):
            A, V, gA, gV = AV(x, U, F)
            dv = V - V0
            return A + lam * dv + 0.5 * mu * dv * dv, gA + (lam + mu * dv) * gV
        res = minimize(fun, r, jac=True, method="L-BFGS-B",
                       bounds=[(lo_, None) for lo_ in rmin],
                       options=dict(maxiter=20000, maxcor=30, ftol=1e-15, gtol=1e-10))
        r = res.x
        A, V = AV(r, U, F, grad=False)
        lam += mu * (V - V0)
        if abs(V - V0) < tol * V0 and it > 2:
            break
    A, V = AV(r, U, F, grad=False)
    return r, A, V, lam


def radial_balls(U, balls, c=C0):
    best = np.zeros(len(U))
    for C, rad in balls:
        b = (U * (c - C)).sum(1)
        cc = ((c - C) ** 2).sum() - rad * rad
        best = np.maximum(best, -b + np.sqrt(np.maximum(b * b - cc, 0)))
    return best


def radial_capsule(U, qq, x1, x2, c=C0, n=801):
    return radial_balls(U, [(np.array([x, 0, 0]), qq) for x in np.linspace(x1, x2, n)], c)


def scale_to(U, F, r, V0):
    return r * (V0 / AV(r, U, F, grad=False)[1]) ** (1 / 3)


DATA = {}
SAVE = {}
cases = [("V=8π/3", 8 * pi / 3), ("V=9π/4", 9 * pi / 4), ("V=16 (контроль)", 16.0)]
for lev in LEVELS:
    U, F = icosphere(lev)
    rmin = radial_lower(U, F, S0)
    Amin, Vmin = AV(rmin, U, F, grad=False)
    say(f"\n  Уровень икосферы {lev}: {len(U)} вершин, {len(F)} граней; объём радиальной оболочки S "
        f"из c: {Vmin:.5f} (наименьший объём звёздной H)")
    for nm, V0 in cases:
        rs = (3 * V0 / (4 * pi)) ** (1 / 3)
        ones = np.ones(len(U))
        rsph = scale_to(U, F, ones, V0)
        Asph_mesh = AV(rsph, U, F, grad=False)[0]
        calib = 4 * pi * rs * rs / Asph_mesh
        starts = {"шар из c": rsph}
        if V0 < 10:
            starts["капсула-подобный"] = scale_to(U, F, radial_capsule(U, 1.0, 0.0, 1.0), V0)
            starts["две капли-подобный"] = scale_to(U, F, radial_balls(U, [(T0, 1.0), (O0, 1.0)]), V0)
        else:
            starts["сфера позади"] = radial_balls(U, [(np.array([lo, 0, 0]), r16)])
            starts["сфера впереди"] = radial_balls(U, [(np.array([hi, 0, 0]), r16)])
        sols = {}
        for sn, r0 in starts.items():
            if lev > LEVELS[0] and sn != list(starts)[0] and V0 < 10:
                continue
            r, A, V, lam = solve(U, F, rmin, V0, r0)
            viol = mesh_violation(r, U, F, S0)
            act_frac = np.mean(r <= rmin * (1 + 1e-7))
            P = r[:, None] * U + C0
            # центроид H (тетраэдры от c)
            p0, p1, p2 = P[F[:, 0]] - C0, P[F[:, 1]] - C0, P[F[:, 2]] - C0
            vt = (p0 * np.cross(p1, p2)).sum(1) / 6
            cen = C0 + ((p0 + p1 + p2) / 4 * vt[:, None]).sum(0) / vt.sum()
            perp = np.abs(U[:, 0]) < 0.02
            sols[sn] = r
            dff = (V * cen[0]) / (V - VU) - 0.5
            say(f"   {nm:16s} старт «{sn}»: A={A:.6f} (калибр. {A*calib:.6f}), V={V:.6f}, "
                f"λ={lam:+.5f}, наруш.={viol:+.1e}, активно {act_frac:.3f}, x∈[{P[:,0].min():.4f},{P[:,0].max():.4f}], "
                f"центроид x={cen[0]:.5f}, δ_f={dff:+.4f}, r⊥e∈[{r[perp].min():.4f},{r[perp].max():.4f}]")
            DATA[(lev, nm, sn)] = dict(A=A, Acal=A * calib, V=V, lam=lam, viol=viol, act=act_frac,
                                     xmin=P[:, 0].min(), xmax=P[:, 0].max(), cx=cen[0],
                                     rperp=(r[perp].min(), r[perp].max()))
        if V0 > 10:
            Am = {k: AV(radial_balls(U, [(np.array([cx_, 0, 0]), r16)]), U, F, grad=False)
                  for k, cx_ in (("позади", lo), ("центр", 0.5), ("впереди", hi))}
            say("     сферы семейства на сетке без оптимизации, площадь, приведённая к V0 (A·(V0/V)^(2/3)): " +
                ", ".join(f"{k}: {a_*(V0/v_)**(2/3):.6f}" for k, (a_, v_) in Am.items()))
            say("     → различие площадей — ошибка дискретизации; сетка выбирает центр звезды c,")
            say("       аналитически всё семейство равноправно (см. A).")
        if len(sols) > 1:
            ks = list(sols)
            say(f"     max|r_i − r_j| между стартами: "
                f"{max(np.abs(sols[ks[i]]-sols[ks[j]]).max() for i in range(len(ks)) for j in range(i+1,len(ks))):.2e}")
        # сравнение с аналитическими формами на той же сетке
        if abs(V0 - 8 * pi / 3) < 1e-9:
            rc = radial_capsule(U, q, -1 + q, 2 - q)
            Ac, Vc = AV(rc, U, F, grad=False)
            say(f"     капсула на той же сетке: A={Ac:.6f} (калибр. {Ac*4*pi*rs*rs/AV(scale_to(U,F,ones,Vc),U,F,grad=False)[0]:.6f}; "
                f"точно 20.390573), V={Vc:.6f}")
        if abs(V0 - 9 * pi / 4) < 1e-9:
            ru = radial_balls(U, [(T0, 1.0), (O0, 1.0)])
            Au, Vu = AV(ru, U, F, grad=False)
            say(f"     две капли на той же сетке: A={Au:.6f} (калибр. "
                f"{Au*4*pi*(3*Vu/(4*pi))**(2/3)/AV(scale_to(U,F,ones,Vu),U,F,grad=False)[0]:.6f}; точно 6π=18.849556), "
                f"V={Vu:.6f}; r⊥e у двух капель = √3/2 = 0.8660")
        if lev == LEVELS[-1]:
            th = np.linspace(0, 2 * pi, 721)
            rr0 = sols[list(sols)[0]]
            for pl, uu in (("xz", np.stack([np.cos(th), 0 * th, np.sin(th)], -1)),
                           ("xy", np.stack([np.cos(th), np.sin(th), 0 * th], -1))):
                SAVE[f"{nm.split()[0]}_{pl}"] = C0[[0, 2 if pl == "xz" else 1]] + \
                    radial_eval(rr0, U, F, uu)[:, None] * uu[:, [0, 2 if pl == "xz" else 1]]

np.savez("DS-C11_CLAUDE_A_DATA.npz", **{k.replace("/", "_").replace("π", "pi"): v for k, v in SAVE.items()},
         levels=np.array(LEVELS))
say("\n  сечения минимизаторов сохранены: DS-C11_CLAUDE_A_DATA.npz")
head("Итог проверок")
say(f"  пройдено {sum(ok_all)} из {len(ok_all)}")
if not all(ok_all):
    sys.exit(1)
