#!/usr/bin/env python3
"""DS-C12 · Claude_A · 26.12.2026
Часть A: две непересекающиеся адресные ячейки Qf, собственный резерв F, минимум внешней площади.
Часть B: нить ЛМ1 из 7 полных Qf — локальные и согласованные полуповороты, сцепки по именам.
Только геометрия. Нет сил, давления, скорости, инерции Q3, флагов и заранее назначенного направления.
R = 1. T=(0,0,0), O=(1,0,0); рогатый тор a=b=1/2, ось z; кольцо радиуса 1 в плоскости xz.
Запуск: python3 -I DS-C12_CLAUDE_A_CHECK.py [fast]   (numpy, scipy). Детерминирован.
"""
import sys
import numpy as np
from math import pi, sqrt, cos, sin, acos
from scipy.optimize import minimize
from scipy.integrate import quad

FAST = len(sys.argv) > 1 and sys.argv[1] == "fast"
np.set_printoptions(precision=6, suppress=True)
OUT = {}


def say(*a):
    print(*a, flush=True)


def head(s):
    say("\n" + "=" * 78 + "\n" + s + "\n" + "=" * 78)


ok_all = []


def check(name, cond):
    ok_all.append(bool(cond))
    say(("  [OK] " if cond else "  [FAIL] ") + name)


# ---------------------------------------------------------------- носители
def torus_surface(nphi=400, nb=400):
    ph = np.linspace(0, 2 * pi, nphi, endpoint=False)
    b = np.linspace(0, 2 * pi, nb, endpoint=False)
    P, B = np.meshgrid(ph, b, indexing="ij")
    rho, z = 0.5 + 0.5 * np.cos(B), 0.5 * np.sin(B)
    return np.stack([rho * np.cos(P), rho * np.sin(P), z], -1).reshape(-1, 3)


def ring(n=4000):
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    return np.stack([1 + np.cos(a), 0 * a, np.sin(a)], -1)


TOR, RNG = torus_surface(), ring()
S0 = np.vstack([TOR, RNG])
T0, O0 = np.array([0., 0, 0]), np.array([1., 0, 0])
AXT0, NR0 = np.array([0., 0, 1]), np.array([0., 1, 0])


def rot(axis, ang):
    k = axis / np.linalg.norm(axis)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + sin(ang) * K + (1 - cos(ang)) * K @ K


def act(pose, X, u=1.0, sense=1):
    M, t = pose
    piv, ax = (M @ O0 + t, M @ NR0) if X == "O" else (M @ T0 + t, M @ AXT0)
    Rm = rot(ax, sense * pi * u)
    return Rm @ M, Rm @ (t - piv) + piv


ID = (np.eye(3), np.zeros(3))


def ap(pose, P):
    return P @ pose[0].T + pose[1]


def rmin2_axis(x, c1=0.0, c2=1.0):
    """Квадрат наибольшего удаления S от оси x в сечении x (экватор тора / кольцо)."""
    x = np.asarray(x, float)
    a = np.where(np.abs(x - c1) <= 1, 1 - (x - c1) ** 2, 0.0)
    b = np.where(np.abs(x - c2) <= 1, 1 - (x - c2) ** 2, 0.0)
    return np.maximum(a, b)


# =========================================================================
head("A0. Конструктивный профиль Dot (DS-I04 §2): проверка")
s = 1.1
Acoef = 6 / pi - s
Msys = np.array([[4, 8, 16], [1 / 3, 1 / 4, 1 / 5], [7 / 3, 15 / 4, 31 / 5]])
rhs = np.array([-s, 4 / pi - s, 4 / pi - s])
bcd = np.linalg.solve(Msys, rhs)
say(f"  A={Acoef:.15f} (Dot 0.809859317102744); b,c,d={bcd} (Dot 0.474296585513720, 0.350703414486280, -0.362675853621570)")
check("коэффициенты совпадают с DS-I04", np.allclose(bcd, [0.474296585513720, 0.350703414486280, -0.362675853621570], atol=1e-14)
      and abs(Acoef - 0.809859317102744) < 1e-14)
pL = np.polynomial.Polynomial([0, s, -s / 4]) + Acoef * np.polynomial.Polynomial([0, 4, -4, 1])   # t(2-t)^2
pR = np.polynomial.Polynomial([s, 0, *bcd])
vL = pi * (pL.integ()(2) - pL.integ()(0))
vR1 = pi * (pR.integ()(1) - pR.integ()(0))
vR2 = pi * (pR.integ()(2) - pR.integ()(1))
say(f"  объёмы (точно по многочленам): левая {vL:.12f}, правая до x=2: {vR1:.12f}, резерв F: {vR2:.12f}")
check("V0=8, U=12, F=4, H=16", abs(vL - 8) < 1e-12 and abs(vR1 - 4) < 1e-12 and abs(vR2 - 4) < 1e-12)
tt = np.linspace(0, 2, 200001)
say(f"  min q_L на (0,2): {pL(tt[1:]).min():.3e}; min q_R на [0,2): {pR(tt[:-1]).min():.3e}; q_R(2)={pR(2):.1e}")
say(f"  стык: q_L(2)={pL(2):.12f}, q_R(0)={pR(0):.12f}; q'_L(2)={pL.deriv()(2):.1e}, q'_R(0)={pR.deriv()(0):.1e}; "
    f"q''_L(2)={pL.deriv(2)(2):.6f}, q''_R(0)={pR.deriv(2)(0):.6f}")
check("C¹ в шейке и локальный минимум радиуса при x=1", abs(pL.deriv()(2)) < 1e-12 and abs(pR.deriv()(0)) < 1e-12
      and pL.deriv(2)(2) > 0 and pR.deriv(2)(0) > 0)


def qDot(x):
    x = np.asarray(x, float)
    return np.where(x <= 1, pL(np.clip(x + 1, 0, 2)), pR(np.clip(x - 1, 0, 2)))


xs = np.linspace(-1, 2, 300001)
slack = qDot(xs) - rmin2_axis(xs)
say(f"  вмещение (осевая оболочка S): min(q − r_min²) на [−1,2] = {slack.min():.6f} при x={xs[np.argmin(slack)]:.4f}")
worst = []
for k, seq in enumerate(("", "O", "OT")):
    pose = ID
    for X in seq:
        pose = act(pose, X)
    P = ap(pose, S0)
    d = qDot(P[:, 0] - k) - (P[:, 1] ** 2 + P[:, 2] ** 2)
    worst.append(d.min())
say(f"  вмещение полной 3D-выборкой S в позах k=0,1,2 (H сдвинута на k): min запас {np.round(worst, 6)}")
check("S ⊂ U во всех трёх позах", min(worst) > -1e-9)


def area_rev(qf, dqf, a, b):
    return 2 * pi * quad(lambda x: sqrt(max(qf(x) + dqf(x) ** 2 / 4, 0)), a, b, limit=400, epsabs=1e-12)[0]


AL = area_rev(lambda x: pL(x + 1), lambda x: pL.deriv()(x + 1), -1, 1)
AR = area_rev(lambda x: pR(x - 1), lambda x: pR.deriv()(x - 1), 1, 3)
ADot = AL + AR
say(f"  площадь внешней границы профиля Dot: {ADot:.6f} (левая {AL:.6f}, правая {AR:.6f})")
OUT["A_Dot"] = ADot


# =========================================================================
head("A1. Минимум внешней площади: осесимметричный класс (тело вращения вокруг оси TO)")
say("  Внешняя граница H — поверхность вращения r(x); объёмы заданы в слоях между плоскостями,")
say("  неподвижными относительно Qf (адресная граница x=1 через O; граница резерва x=2 — передний")
say("  край S). Учётная граница не несёт площади и натяжения. Вмещение: r(x) ≥ r_min(x) осевой")
say("  оболочки S (одинаковой во всех трёх позах). Стенки x=xa, xb: торцевые диски входят в площадь.")


def solve_axi(xa, xb, h, slabs, walls=True, contain=True, r0=None, mu=30.0, outer=40, tol=1e-11):
    N = int(round((xb - xa) / h))
    x = xa + h * np.arange(N + 1)
    lo = np.zeros(N + 1)
    if contain:
        fine = np.linspace(xa, xb, 20 * N + 1)
        m2 = rmin2_axis(fine)
        for k in range(N + 1):
            sel = (fine >= x[max(k - 1, 0)] - 1e-12) & (fine <= x[min(k + 1, N)] + 1e-12)
            lo[k] = sqrt(m2[sel].max())
    seg_slab = []
    for (a, b, V) in slabs:
        ka, kb = int(round((a - xa) / h)) if a > xa - 1e-9 else 0, int(round((b - xa) / h)) if b < xb + 1e-9 else N
        ka, kb = max(ka, 0), min(kb, N)
        seg_slab.append((ka, kb, V))
    bounds = [(l, None) for l in lo]
    if not walls:
        bounds[0] = bounds[-1] = (0.0, 0.0)
    lam = np.zeros(len(slabs))

    def AVg(r):
        dr = np.diff(r)
        Ls = np.sqrt(h * h + dr * dr)
        A = pi * ((r[:-1] + r[1:]) * Ls).sum()
        gA = np.zeros_like(r)
        gA[:-1] += pi * Ls - pi * (r[:-1] + r[1:]) * dr / Ls
        gA[1:] += pi * Ls + pi * (r[:-1] + r[1:]) * dr / Ls
        if walls:
            A += pi * (r[0] ** 2 + r[-1] ** 2)
            gA[0] += 2 * pi * r[0]
            gA[-1] += 2 * pi * r[-1]
        segV = pi * h * (r[:-1] ** 2 + r[:-1] * r[1:] + r[1:] ** 2) / 3
        Vs, gVs = [], []
        for ka, kb, _ in seg_slab:
            Vs.append(segV[ka:kb].sum())
            g = np.zeros_like(r)
            g[ka:kb] += pi * h * (2 * r[ka:kb] + r[ka + 1:kb + 1]) / 3
            g[ka + 1:kb + 1] += pi * h * (2 * r[ka + 1:kb + 1] + r[ka:kb]) / 3
            gVs.append(g)
        return A, np.array(Vs), gA, gVs

    if r0 is None:
        r = np.maximum(lo, 1.1)
        if not walls:
            r[0] = r[-1] = 0
    else:
        r = np.maximum(np.interp(x, r0[0], r0[1]), lo)
    Vt = np.array([V for *_, V in slabs])
    for it in range(outer):
        def fun(rr):
            A, Vs, gA, gVs = AVg(rr)
            dv = Vs - Vt
            g = gA.copy()
            for j in range(len(Vs)):
                g += (lam[j] + mu * dv[j]) * gVs[j]
            return A + lam @ dv + 0.5 * mu * dv @ dv, g
        res = minimize(fun, r, jac=True, method="L-BFGS-B", bounds=bounds,
                       options=dict(maxiter=50000, maxcor=40, ftol=1e-16, gtol=1e-11))
        r = res.x
        A, Vs, _, _ = AVg(r)
        lam += mu * (Vs - Vt)
        if np.abs(Vs - Vt).max() < tol and it > 3:
            break
    A, Vs, _, _ = AVg(r)
    return dict(x=x, r=r, A=A, V=Vs, lam=lam.copy(), lo=lo, active=np.mean(r <= lo + 1e-7))


def necks(x, r, tol=1e-4):
    """Внутренние строгие локальные минимумы r (шейки) с глубиной относительно меньшего соседнего максимума."""
    out = []
    i = 1
    n = len(r)
    while i < n - 1:
        if r[i] <= 0:
            i += 1
            continue
        j = i
        while j + 1 < n - 1 and abs(r[j + 1] - r[i]) < 1e-12:
            j += 1
        left, right = r[:i], r[j + 1:]
        if len(left) and len(right) and r[i] < r[i - 1] - 1e-12 and r[i] < r[j + 1] - 1e-12:
            depth = min(left.max(), right.max()) - r[i]
            if depth > tol:
                out.append((round(float(x[(i + j) // 2]), 4), round(float(r[i]), 5), round(float(depth), 5)))
        i = j + 1
    return out


def report(tag, res):
    x, r = res["x"], res["r"]
    nk = necks(x, r)
    occ = x[r > 1e-6]
    say(f"  {tag}: A={res['A']:.6f}; V слоёв={np.round(res['V'], 6)}; κ=−λ (сумма главных кривизн) "
        f"по слоям={np.round(-res['lam'], 5)}; активное вмещение {res['active']:.3f}; "
        f"x∈[{occ.min():.3f},{occ.max():.3f}]; r(торцы)={r[0]:.4f},{r[-1]:.4f}; шейки={nk if nk else 'нет'}")
    return nk


H_AX = 0.0025 if not FAST else 0.01
V0 = 8.0
cases = {}
cases["M1 основной: стенки [−1,3], 8|4|4"] = (-1, 3, [(-1, 1, 8), (1, 2, 4), (2, 3, 4)], True)
cases["M2 без адресной границы: 16 и F=4"] = (-1, 3, [(-1, 2, 12), (2, 3, 4)], True)
cases["M3 только общий объём 16"] = (-1, 3, [(-1, 3, 16)], True)
cases["M4 зеркало: резерв сзади, [−2,2], 4|4|8"] = (-2, 2, [(-2, -1, 4), (-1, 0, 4), (0, 2, 8)], True)
cases["M5 симметрично: [−1.5,2.5], 2|6|6|2"] = (-1.5, 2.5, [(-1.5, -1, 2), (-1, 0.5, 6), (0.5, 2, 6), (2, 2.5, 2)], True)
cases["M6 свободная длина: 8|4|4"] = (-3.5, 5.5, [(-3.5, 1, 8), (1, 2, 4), (2, 5.5, 4)], False)
AXI = {}
for tag, (xa, xb, sl, walls) in cases.items():
    res = solve_axi(xa, xb, H_AX, sl, walls=walls)
    AXI[tag] = res
    report(tag, res)
m1 = AXI["M1 основной: стенки [−1,3], 8|4|4"]
m2 = AXI["M2 без адресной границы: 16 и F=4"]
xx, rr = m2["x"], m2["r"]
segV = pi * H_AX * (rr[:-1] ** 2 + rr[:-1] * rr[1:] + rr[1:] ** 2) / 3
k1 = int(round((1 + 1) / H_AX))
say(f"  M2: свободный минимум сам делит объём в x<1 / 1<x<2 как {segV[:k1].sum():.5f} / {segV[k1:int(round(3/H_AX))].sum():.5f}")
say(f"  разница площадей M1−M2 (цена адресного деления 8|4): {m1['A']-m2['A']:+.6f}")
check("M4 (зеркало) равна M1 по площади (осевая оболочка S симметрична x→1−x)",
      abs(AXI["M4 зеркало: резерв сзади, [−2,2], 4|4|8"]["A"] - m1["A"]) < 1e-6)
say(f"  профиль Dot: A={ADot:.6f}; минимум M1: {m1['A']:.6f}; разница {ADot-m1['A']:+.6f} ({100*(ADot-m1['A'])/m1['A']:+.2f}%)")
check("профиль Dot не является минимумом (минимум M1 меньше)", m1["A"] < ADot - 1e-3)
# сходимость по шагу
if not FAST:
    for hh in (0.01, 0.005):
        rr_ = solve_axi(-1, 3, hh, cases["M1 основной: стенки [−1,3], 8|4|4"][2])
        say(f"   сходимость M1: h={hh}: A={rr_['A']:.6f}")
OUT["AXI"] = {k: dict(A=v["A"], lam=v["lam"].tolist()) for k, v in AXI.items()}


# =========================================================================
head("A2. Тот же минимум в 3D (граница r(x,φ) над осью TO; вмещение по реальным точкам S)")
say("  Сечения звёздны относительно оси x; поверхность — треугольники между узлами (x_i, φ_j);")
say("  объёмы слоёв — точный объём многогранника; вмещение по 164 000 точкам S, консервативно.")


def solve_3d(xa, xb, nx, nphi, slabs, walls=True, Spts=S0, init=None, mu=60.0, outer=14, tol=1e-6,
             maxiter=3000):
    from scipy.sparse import csr_matrix
    h = (xb - xa) / nx
    x = xa + h * np.arange(nx + 1)
    dph = 2 * pi / nphi
    ph = dph * np.arange(nphi)
    cph, sph = np.cos(ph), np.sin(ph)
    nv = (nx + 1) * nphi
    lo = np.zeros((nx + 1, nphi))
    rho = np.hypot(Spts[:, 1], Spts[:, 2])
    ang = np.mod(np.arctan2(Spts[:, 2], Spts[:, 1]), 2 * pi)
    ii = np.clip(np.floor((Spts[:, 0] - xa) / h).astype(int), 0, nx - 1)
    jj = np.floor(ang / dph).astype(int) % nphi
    need = rho / cos(dph / 2)
    for di in (0, 1):
        for dj in (0, 1):
            np.maximum.at(lo, (ii + di, (jj + dj) % nphi), need)
    I, J = np.meshgrid(np.arange(nx), np.arange(nphi), indexing="ij")
    a_ = I * nphi + J
    b_ = (I + 1) * nphi + J
    c_ = (I + 1) * nphi + (J + 1) % nphi
    d_ = I * nphi + (J + 1) % nphi
    tri = np.concatenate([np.stack([a_, c_, b_], -1).reshape(-1, 3), np.stack([a_, d_, c_], -1).reshape(-1, 3)])
    nt = len(tri)
    cell = np.concatenate([I.ravel(), I.ravel()])
    Sc = [csr_matrix((np.ones(nt), (tri[:, k], np.arange(nt))), shape=(nv, nt)) for k in range(3)]
    Xv = np.repeat(x, nphi)
    Cv = np.tile(cph, nx + 1)
    Sv = np.tile(sph, nx + 1)
    refx = x[cell]
    slab_cells = []
    for (sa, sb, V) in slabs:
        ka = 0 if sa <= xa + 1e-9 else int(round((sa - xa) / h))
        kb = nx if sb >= xb - 1e-9 else int(round((sb - xa) / h))
        slab_cells.append((ka, kb, V, ((cell >= ka) & (cell < kb)).astype(float)))

    def geom(rf, grad=True):
        P = np.column_stack([Xv, rf * Cv, rf * Sv])
        p0, p1, p2 = P[tri[:, 0]], P[tri[:, 1]], P[tri[:, 2]]
        n = np.cross(p1 - p0, p2 - p0)
        nn = np.sqrt((n * n).sum(1) + 1e-30)
        A = 0.5 * nn.sum()
        r2 = rf.reshape(nx + 1, nphi)
        capA = 0.5 * sin(dph) * (r2 * np.roll(r2, -1, axis=1)).sum(1)
        q0, q1, q2 = p0.copy(), p1.copy(), p2.copy()
        q0[:, 0] -= refx
        q1[:, 0] -= refx
        q2[:, 0] -= refx
        c12 = np.cross(q1, q2)
        tv = (q0 * c12).sum(1) / 6
        cellV = np.bincount(cell, weights=tv, minlength=nx) + capA[1:] * h / 3
        if walls:
            A += capA[0] + capA[-1]
        Vs = np.array([cellV[ka:kb].sum() for ka, kb, _, _ in slab_cells])
        if not grad:
            return A, Vs
        nh = n / nn[:, None]
        e0, e1, e2 = 0.5 * np.cross(nh, p2 - p1), 0.5 * np.cross(nh, p0 - p2), 0.5 * np.cross(nh, p1 - p0)
        gA3 = Sc[0] @ e0 + Sc[1] @ e1 + Sc[2] @ e2
        gAr = gA3[:, 1] * Cv + gA3[:, 2] * Sv
        dcap = 0.5 * sin(dph) * (np.roll(r2, 1, axis=1) + np.roll(r2, -1, axis=1))
        if walls:
            gAr = gAr.reshape(nx + 1, nphi)
            gAr[0] += dcap[0]
            gAr[-1] += dcap[-1]
            gAr = gAr.ravel()
        g0, g1, g2 = c12 / 6, np.cross(q2, q0) / 6, np.cross(q0, q1) / 6
        gVs = []
        for ka, kb, _, m in slab_cells:
            G = Sc[0] @ (g0 * m[:, None]) + Sc[1] @ (g1 * m[:, None]) + Sc[2] @ (g2 * m[:, None])
            gr = (G[:, 1] * Cv + G[:, 2] * Sv).reshape(nx + 1, nphi)
            gr[ka + 1:kb + 1] += dcap[ka + 1:kb + 1] * h / 3
            gVs.append(gr.ravel())
        return A, Vs, gAr, gVs

    lob = lo.ravel().copy()
    upb = np.full(nv, np.inf)
    if not walls:
        lob[:nphi] = lob[-nphi:] = 0.0
        upb[:nphi] = upb[-nphi:] = 0.0
    Vt = np.array([V for _, _, V, _ in slab_cells])
    if init is None:
        r = np.maximum(lob, 1.0)
    else:
        r = np.maximum(lob, init)
    r = np.minimum(r, upb)
    lam = np.zeros(len(slab_cells))
    bl = list(zip(lob, [None if np.isinf(u) else u for u in upb]))
    for it in range(outer):
        def fun(rf):
            A, Vs, gAr, gVs = geom(rf)
            dv = Vs - Vt
            g = gAr.copy()
            for j_ in range(len(Vs)):
                g += (lam[j_] + mu * dv[j_]) * gVs[j_]
            return A + lam @ dv + 0.5 * mu * dv @ dv, g
        res = minimize(fun, r, jac=True, method="L-BFGS-B", bounds=bl,
                       options=dict(maxiter=maxiter, maxcor=30, ftol=1e-15, gtol=1e-9))
        r = res.x
        A, Vs = geom(r, grad=False)
        lam += mu * (Vs - Vt)
        if np.abs(Vs - Vt).max() < tol and it > 3:
            break
    A, Vs = geom(r, grad=False)
    r2 = r.reshape(nx + 1, nphi)
    fx = (Spts[:, 0] - xa) / h - ii
    fj = ang / dph - np.floor(ang / dph)
    ra, rb, rc, rd = r2[ii, jj], r2[ii + 1, jj], r2[ii + 1, (jj + 1) % nphi], r2[ii, (jj + 1) % nphi]
    lowtri = fj <= fx
    rr_lin = np.where(lowtri, ra + fx * (rb - ra) + fj * (rc - rb), ra + fj * (rd - ra) + fx * (rc - rd))
    viol = (rho - rr_lin * np.cos(dph / 2)).max()
    return dict(x=x, r=r2, A=A, V=Vs, lam=lam.copy(), lo=lo, viol=viol, active=np.mean(r2 <= lo + 1e-7),
                geom=geom, r_flat=r)


def report3(tag, res):
    x = res["x"]
    capA = 0.5 * sin(2 * pi / res["r"].shape[1]) * (res["r"] * np.roll(res["r"], -1, axis=1)).sum(1)
    nk = necks(x, np.sqrt(capA / pi), tol=2e-3)
    occ = x[capA > 1e-6]
    say(f"  {tag}: A={res['A']:.5f}; V слоёв={np.round(res['V'], 5)}; κ по слоям={np.round(-res['lam'], 4)}; "
        f"нарушение вмещения ≤ {res['viol']:+.1e}; активно {res['active']:.3f}; x∈[{occ.min():.2f},{occ.max():.2f}]; "
        f"шейки (по площади сечения)={nk if nk else 'нет'}")
    return nk


NX3 = 80 if FAST else 160
NP3 = 32 if FAST else 48
# основной случай в 3D — проверка, что осесимметричный минимум не улучшается реальным S
r3m = solve_3d(-1, 3, NX3 // 2 if FAST else 80, NP3, [(-1, 1, 8), (1, 2, 4), (2, 3, 4)], walls=True)
report3("3D M1 основной (стенки [−1,3], 8|4|4)", r3m)
say(f"   сравнение: осесимметричный M1 {m1['A']:.5f}")
# компактный случай V0=4π/3: осесимметрично недопустим
Vc = 4 * pi / 3
Uax = pi * quad(lambda t: rmin2_axis(t), -1, 2, limit=200, points=[0, 0.5, 1])[0]
say(f"\n  Компактная нормировка V0=4π/3: U=1.5V0={1.5*Vc:.6f}; осевой оболочке S нужно ≥ {Uax:.6f} (=9π/4) → "
    "осесимметричная H недопустима, нужна несимметричная 3D-форма.")
check("компактный V0=4π/3 недопустим в классе тел вращения (U < 9π/4)", 1.5 * Vc < Uax)
CMP = {}
cdef = {
    "C0 одна камера, только общий 8π/3": [(-2.5, 4.0, 2 * Vc)],
    "C1 резерв впереди: 4π/3|2π/3|2π/3": [(-2.5, 1, Vc), (1, 2, Vc / 2), (2, 4.0, Vc / 2)],
    "C2 резерв сзади (зеркально): 2π/3|2π/3|4π/3": [(-2.5, -1, Vc / 2), (-1, 0, Vc / 2), (0, 4.0, Vc)],
    "C3 симметрично: π/3|π|π|π/3": [(-2.5, -1, Vc / 4), (-1, 0.5, 3 * Vc / 4), (0.5, 2, 3 * Vc / 4), (2, 4.0, Vc / 4)],
}
NXC = 64 if FAST else 130
def upsample(res, nx, nphi, xa, xb):
    xc, rc = res["x"], res["r"]
    npc = rc.shape[1]
    xf = np.linspace(xa, xb, nx + 1)
    phf = 2 * pi * np.arange(nphi) / nphi
    phc = 2 * pi * np.arange(npc + 1) / npc
    rcp = np.concatenate([rc, rc[:, :1]], axis=1)
    tmp = np.array([np.interp(phf, phc, row) for row in rcp])          # по φ
    return np.array([np.interp(xf, xc, tmp[:, j]) for j in range(nphi)]).T.ravel()


for tag, sl in cdef.items():
    res = solve_3d(-2.5, 4.0, NXC // 2, NP3 // 2, sl, walls=False)
    if not FAST:
        res = solve_3d(-2.5, 4.0, NXC, NP3, sl, walls=False, init=upsample(res, NXC, NP3, -2.5, 4.0), outer=10)
    CMP[tag] = res
    report3(tag, res)
d12 = CMP["C2 резерв сзади (зеркально): 2π/3|2π/3|4π/3"]["A"] - CMP["C1 резерв впереди: 4π/3|2π/3|2π/3"]["A"]
say(f"  компактно: A(резерв сзади) − A(резерв впереди) = {d12:+.5f}")
OUT["C3D"] = {k: dict(A=v["A"], lam=v["lam"].tolist()) for k, v in CMP.items()}
SAVE = {}
for key, tag in (("M1", "M1 основной: стенки [−1,3], 8|4|4"), ("M2", "M2 без адресной границы: 16 и F=4"),
                 ("M3", "M3 только общий объём 16"), ("M5", "M5 симметрично: [−1.5,2.5], 2|6|6|2"),
                 ("M6", "M6 свободная длина: 8|4|4")):
    SAVE[key + "_x"], SAVE[key + "_r"] = AXI[tag]["x"], AXI[tag]["r"]
xd = np.linspace(-1, 3, 2001)
SAVE["Dot_x"], SAVE["Dot_r"] = xd, np.sqrt(np.maximum(qDot(xd), 0))
for key, tag in (("C1", "C1 резерв впереди: 4π/3|2π/3|2π/3"), ("C2", "C2 резерв сзади (зеркально): 2π/3|2π/3|4π/3")):
    rr3 = CMP[tag]["r"]
    SAVE[key + "_x"] = CMP[tag]["x"]
    SAVE[key + "_r"] = rr3
np.savez("DS-C12_CLAUDE_A_DATA.npz", **SAVE)
say("  профили и сечения сохранены: DS-C12_CLAUDE_A_DATA.npz")


# =========================================================================
head("B0. Нить ЛМ1 (Тополог LS-T01): 7 полных Qf, шаг 2R, проверка по именам")
say("  L_i: тор T_i с центром c_i=(−2i,0,0), ось z; кольцо K_i с центром c_i+(1,0,0) в плоскости xz.")
say("  Своя сцепка: K_i через касп T_i (жёсткость Qf). Чужая: K_{i+1} через касп T_i («ловушка»).")
say("  Допустимость: нет входа кольца в открытое тело чужого тора, нет перекрытия тел торов, нет")
say("  совпадения торов или колец, и в каждом каспе остаётся то же чужое кольцо (по имени).")
NL = 7
TORc, RNGc = torus_surface(60, 60), ring(3600)
TORd = torus_surface(240, 240)            # плотная выборка для касаний тор–тор
EPS = 1e-7


def chain(step=2.0, n=NL):
    return [(np.eye(3), np.array([-step * i, 0.0, 0.0])) for i in range(n)]


def depth_in_torus(pose, P):
    q = (P - pose[1]) @ pose[0]
    rho = np.hypot(q[:, 0], q[:, 1])
    return 0.25 - ((rho - 0.5) ** 2 + q[:, 2] ** 2)


def circle_dist(p, pose):
    C, n = ap(pose, O0[None])[0], pose[0] @ NR0
    v = p - C
    vn = v @ n
    vp = v - vn * n
    L = np.linalg.norm(vp)
    if L < 1e-12:
        return 1.0, None
    t = np.cross(n, vp / L)
    return sqrt(vn * vn + (L - 1) ** 2), t


def cusp_names(poses):
    out = []
    for i, pi_ in enumerate(poses):
        c = ap(pi_, T0[None])[0]
        a = pi_[0] @ AXT0
        nm = []
        for j, pj in enumerate(poses):
            d, t = circle_dist(c, pj)
            if d < 1e-7 and t is not None and abs(abs(t @ a) - 1) < 1e-6:
                nm.append(j)
        out.append(nm)
    return out


def violations(poses, focus=None):
    """Максимальные глубины нарушений по парам (имена). focus — множество латчеров, чьи пары проверять."""
    n = len(poses)
    rings = [ap(p, RNGc) for p in poses]
    tors = [ap(p, TORc) for p in poses]
    worst = {"ring_in_torus": (0.0, None), "torus_torus": (0.0, None), "coincide": []}
    for i in range(n):
        for j in range(n):
            if i == j or (focus is not None and i not in focus and j not in focus):
                continue
            d = depth_in_torus(poses[i], rings[j]).max()
            if d > worst["ring_in_torus"][0]:
                worst["ring_in_torus"] = (d, f"K{j}→T{i}")
            if j > i:
                ci, cj = ap(poses[i], T0[None])[0], ap(poses[j], T0[None])[0]
                if np.linalg.norm(ci - cj) < 1e-9:
                    worst["coincide"].append(f"T{i}=T{j}")
                Ci, Cj = ap(poses[i], O0[None])[0], ap(poses[j], O0[None])[0]
                ni, nj = poses[i][0] @ NR0, poses[j][0] @ NR0
                if np.linalg.norm(Ci - Cj) < 1e-9 and abs(abs(ni @ nj) - 1) < 1e-9:
                    worst["coincide"].append(f"K{i}=K{j}")
                if np.linalg.norm(ci - cj) < 2.5:     # соседи: плотная выборка у точки касания
                    d2 = max(depth_in_torus(poses[i], ap(poses[j], TORd)).max(),
                             depth_in_torus(poses[j], ap(poses[i], TORd)).max())
                else:
                    d2 = max(depth_in_torus(poses[i], tors[j]).max(), depth_in_torus(poses[j], tors[i]).max())
                if d2 > worst["torus_torus"][0]:
                    worst["torus_torus"] = (d2, f"T{i}∩T{j}")
    return worst


def bad(w):
    return w["ring_in_torus"][0] > EPS or w["torus_torus"][0] > EPS or len(w["coincide"]) > 0


def describe(w):
    s_ = []
    if w["ring_in_torus"][0] > EPS:
        s_.append(f"кольцо в теле {w['ring_in_torus'][1]} (глубина {w['ring_in_torus'][0]:.2e})")
    if w["torus_torus"][0] > EPS:
        s_.append(f"перекрытие {w['torus_torus'][1]} (глубина {w['torus_torus'][0]:.2e})")
    if w["coincide"]:
        s_.append("совпадение " + ",".join(w["coincide"]))
    return "; ".join(s_) if s_ else "нет"


P0 = chain()
w0 = violations(P0)
nm0 = cusp_names(P0)
say(f"  исходная нить: нарушения — {describe(w0)}; кольца в каспах (по именам): "
    + ", ".join(f"T{i}:{nm}" for i, nm in enumerate(nm0)))
check("исходная ЛМ1-нить допустима; в каспе T_i — свои K_i и чужое K_{i+1}",
      not bad(w0) and all(nm0[i] == ([i, i + 1] if i < NL - 1 else [i]) for i in range(NL)))
tt_contact = [np.linalg.norm(ap(P0[i], np.array([[1.0, 0, 0]]))[0] - ap(P0[i + 1], np.array([[1.0, 0, 0]]))[0]) for i in range(NL - 1)]
say(f"  торы T_i и T_(i+1) касаются в одной точке экватора; эта точка совпадает с O_(i+1) — центром кольца K_(i+1).")


def apply_act(poses, who, X, u, sense=1):
    out = list(poses)
    for i in who:
        out[i] = act(poses[i], X, u, sense)
    return out


def first_violation(poses, who, X, sense, focus=None, n=400):
    us = np.linspace(0, 1, n + 1)[1:]
    for k, u in enumerate(us):
        w = violations(apply_act(poses, who, X, u, sense), focus)
        if bad(w):
            lo_, hi_ = (us[k - 1] if k else 0.0), u
            for _ in range(30):
                m = 0.5 * (lo_ + hi_)
                if bad(violations(apply_act(poses, who, X, m, sense), focus)):
                    hi_ = m
                else:
                    lo_ = m
            return hi_, describe(violations(apply_act(poses, who, X, min(1.0, hi_ + 1e-3), sense), focus))
    return None, "нет"


def names_change(before, after):
    ch = []
    for i, (b, a) in enumerate(zip(before, after)):
        fb, fa = [j for j in b if j != i], [j for j in a if j != i]
        if fb != fa:
            ch.append(f"T{i}: чужое {fb}→{fa}")
        if i not in a:
            ch.append(f"T{i}: потеряно своё K{i}")
    return ch


def move_report(tag, poses, who, X, sense, ref_names):
    u0, what = first_violation(poses, who, X, sense, focus=set(who) if len(who) < len(poses) else None)
    endp = apply_act(poses, who, X, 1.0, sense)
    w_end = violations(endp, focus=set(who) if len(who) < len(poses) else None)
    ch = names_change(ref_names, cusp_names(endp))
    ang = "—" if u0 is None else f"{180*u0:.4f}°"
    say(f"   {tag}: первое нарушение при повороте {ang} ({what}); конечный кадр: {describe(w_end)}; "
        f"смена имён в каспах: {ch if ch else 'нет'}")
    return dict(u0=u0, what=what, end=describe(w_end), names=ch)


head("B1. Локальный шаг одного латчера при неподвижных соседях (фаза P0 — нить как есть)")
LOC = {}
for i, role in ((3, "средний L3"), (0, "головной L0"), (NL - 1, "хвостовой L6")):
    for X in "OT":
        for sg in (1, -1):
            LOC[(i, X, sg)] = move_report(f"{role}, акт {X}, смысл {sg:+d}", P0, [i], X, sg, nm0)

say(f"  аналитика: головной акт T входит в T1, когда 4R·cos(θ/2) < R, т.е. θ > 2·arccos(1/4) = {np.degrees(2*np.arccos(0.25)):.4f}°")
say("  аналитика: хвостовой акт O вращает T6 вокруг точки касания с T5 (O6); сечения труб R/2 в плоскости xz")
say("  перекрываются при любом α>0 (расстояние центров R·cos(α/2) < R); глубина ~ α², поэтому выборка ловит позже.")
check("головной акт T: численный порог совпадает с 2·arccos(1/4)", LOC[(0, "T", 1)]["u0"] is not None and
      abs(180 * LOC[(0, "T", 1)]["u0"] - np.degrees(2 * np.arccos(0.25))) < 0.05)

head("B2. Фаза P1 «уже движущегося состава»: все сделали O (геометрический контроль) — затем локальный шаг")
P1 = apply_act(P0, range(NL), "O", 1.0, 1)
nm1 = cusp_names(P1)
say(f"  P1 (после одновременного O всех): нарушения — {describe(violations(P1))}; каспы: "
    + ", ".join(f"T{i}:{nm}" for i, nm in enumerate(nm1)))
for i, role in ((3, "средний L3"),):
    for X in "OT":
        for sg in (1, -1):
            move_report(f"P1, {role}, акт {X}, смысл {sg:+d}", P1, [i], X, sg, nm1)

head("B3. Согласованные одинаковые акты всех звеньев (геометрический контроль, не причинное событие)")
COH = {}
for X in "OT":
    for sg in (1, -1):
        COH[(X, sg)] = move_report(f"все звенья, акт {X}, смысл {sg:+d}", P0, list(range(NL)), X, sg, nm0)
for sg in (1, -1):
    move_report(f"после всех-O: все звенья, акт T, смысл {sg:+d} (вторая половина OT)", P1, list(range(NL)), "T", sg, nm1)
PT = apply_act(P0, range(NL), "T", 1.0, 1)
say(f"  после всех-T (начало TO, назад): каспы " + ", ".join(f"T{i}:{nm}" for i, nm in enumerate(cusp_names(PT))))

head("B4. Свободы сочленения пары (L2 неподвижен, хвост L3..L6 жёстко с L3)")


def tail_rotate(poses, k, axis_pt, axis_dir, ang):
    Rm = rot(axis_dir, ang)
    out = list(poses)
    for i in range(k, len(poses)):
        M, t = poses[i]
        out[i] = (Rm @ M, Rm @ (t - axis_pt) + axis_pt)
    return out


c2 = ap(P0[2], T0[None])[0]
psi_ok = []
for deg in np.arange(0.0, 180.01, 0.5):
    w = violations(tail_rotate(P0, 3, c2, AXT0, np.radians(deg)))
    nmq = cusp_names(tail_rotate(P0, 3, c2, AXT0, np.radians(deg)))
    psi_ok.append((deg, not bad(w) and nmq == nm0))
okdeg = [d for d, o in psi_ok if o]
first_bad = next((d for d, o in psi_ok if not o), None)
say(f"  ψ — поворот хвоста вокруг оси тора T2 (изгиб): допустим до {max(d for d in okdeg if first_bad is None or d < first_bad):.1f}°; "
    f"первое нарушение {first_bad}° ({describe(violations(tail_rotate(P0, 3, c2, AXT0, np.radians(first_bad))))  if first_bad else ''}); имена сохраняются")
O3 = ap(P0[3], O0[None])[0]
for sg in (1, -1):
    for deg in (0.05, 0.5, 2.0):
        w = violations(tail_rotate(P0, 3, O3, NR0, sg * np.radians(deg)))
        say(f"  σ — скольжение K3 через касп T2 (поворот хвоста вокруг нормали K3 через O3) на {sg*deg:+.2f}°: {describe(w)}")

head("B5. Собственный резерв в общей геометрии нити ЛМ1")
say(f"  шаг 2R; профиль H одного Qf из §2 занимает по оси 4R → у соседей общие осевые отрезки длиной 2R.")
say(f"  передний резерв L_i (x∈(c_i+2, c_i+3]) содержит половину тела тора T_(i−1): {pi*pi/8:.6f} R³ (=π²/8).")
say("  Касп c_i — внутренняя точка любой выпуклой области с целым T_i (DS-I03-A2); K_(i+1) проходит через c_i.")
say("  ⇒ выпуклые ячейки L_i и L_(i+1) с непересекающимися внутренностями невозможны; нужна невыпуклая")
say("    ячейка L_i с туннелем вокруг чужого кольца, сужающимся до точки в каспе.")
# объём пересечения двух соседних H (осесимметричный минимум M1, сдвиг на 2R)
xm, rm_ = m1["x"], m1["r"]
xsh = np.linspace(-1, 3, 4001)
r_i = np.interp(xsh, xm, rm_)
r_n = np.interp(xsh - 2, xm, rm_, left=0, right=0)        # сосед впереди: его H = [c_i+1, c_i+5]
ov = pi * np.trapezoid(np.minimum(r_i, r_n) ** 2, xsh)
say(f"  объём пересечения H_i и H_(i−1) (минимум M1, соосные, сдвиг 2R): {ov:.4f} R³ из {16:.0f}")
OUT["thread_overlap"] = ov

head("B6. Отрицательный контроль: ряд Qf с шагом 4R (без чужих колец в каспах)")
P4 = chain(4.0)
nm4 = cusp_names(P4)
say(f"  каспы: " + ", ".join(f"T{i}:{nm}" for i, nm in enumerate(nm4)) + f"; нарушения — {describe(violations(P4))}")
for X in "OT":
    for sg in (1, -1):
        move_report(f"шаг 4R, средний L3, акт {X}, смысл {sg:+d}", P4, [3], X, sg, nm4)
say("  Конечные кадры акта T среднего: K3 переходит в x∈[c3−2, c3]; передний резерв заднего соседа L4")
say("  по §2 — x∈(c4+2, c4+3] = (c3−2, c3−1]: кольцо L3 входит в собственную территорию L4.")
PT4 = apply_act(P4, [3], "T", 1.0, 1)
K3 = ap(PT4[3], RNGc)
inF4 = (K3[:, 0] > -12 - 2 + 1e-9) & (K3[:, 0] <= -12 - 1)
say(f"  точек выборки K3 в слое резерва L4 после акта T: {int(inF4.sum())} из {len(K3)}")

head("Итог проверок")
say(f"  пройдено {sum(ok_all)} из {len(ok_all)}")
