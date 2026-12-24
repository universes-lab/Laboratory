# DS-C08 / Claude_A — свободное целое G (8 латчеров) с Q1 внутри у Qs: ближние/дальние части по кадрам
# Геометрия G — из DS-B04 (сцена GQ, торы и собственные кольца цикла G; мост γ отделён). Ничего не подгоняется.
# ЗАДАНО (условно): G перенесена жёстко так, что её плоскость — экваториальная плоскость Qs (ось G ∥ оси Qs),
#   центр на расстоянии D=8R; длина адресного шага λ=2R (R=λ/2, гл.03 §3.3); общий угловой шаг Δφ=2π/64 за кадр.
# ВЫВОДИТСЯ: допустимость снимков, счёты адресных смен частей, обороты, ориентация G к радиусу, требуемый поворот
#   G при разных законах радиального темпа, остаточное рассогласование, допуск Q1 в камере.
import json, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DSB04 = os.environ.get('DSB04_JSON', os.path.join(HERE, 'DS-B04_loaded_gluon_check.json'))
D_AX, LAM, NF = 8.0, 2.0, 64
DPHI = 2*math.pi/NF

def arr(x): return np.array(x, float)
def tdist(X, A, T):                                   # знаковое расстояние до рогатого тора a=b=R/2 (как у Dot)
    V = X-A; z = V@T; rho = np.linalg.norm(V-np.outer(z, T) if V.ndim > 1 else V-z*T, axis=-1)
    return np.hypot(rho-.5, z)-.5
def ring_pts(r, N=4000):
    t = np.arange(N)*2*np.pi/N
    return r['C'][None]+r['p']*np.cos(t)[:, None]*r['u'][None]+r['q']*np.sin(t)[:, None]*r['W'][None]
def support(A, T, B, U):
    m = (B-A)/np.linalg.norm(B-A)
    return (B-A)@m-1-.5*np.sqrt(max(0, 1-(T@m)**2))-.5*np.sqrt(max(0, 1-(U@m)**2))

def load_G():
    g = json.load(open(DSB04))['report']['GQ']['geom']
    tori = [t for t in g['tori'] if t['grp'] == 'G' and t['role'] == 'cycle']
    names = [t['n'] for t in tori]
    rings = [r for r in g['rings'] if r['owner'] in names]
    T = {t['n']: dict(n=t['n'], A=arr(t['A']), T=arr(t['T'])/np.linalg.norm(t['T'])) for t in tori}
    R = {r['n']: dict(n=r['n'], owner=r['owner'], threads=[j for j in r['threads'] if j in names],
                      C=arr(r['C']), u=arr(r['u']), W=arr(r['W']), p=r['p'], q=r['q']) for r in rings}
    return T, R, names

def transform(T, R, Rot, shift):
    T2 = {k: dict(v, A=Rot@v['A']+shift, T=Rot@v['T']) for k, v in T.items()}
    R2 = {k: dict(v, C=Rot@v['C']+shift, u=Rot@v['u'], W=Rot@v['W']) for k, v in R.items()}
    return T2, R2

def incidences(T, R):
    """макс. расстояние каспа до кольца, макс. 1−|cos(касательная, ось)|, мин. опорный зазор соседей."""
    dmax = 0; tmax = 0
    for r in R.values():
        P = ring_pts(r)
        for j in [r['owner']]+r['threads']:
            A = T[j]['A']; k = np.argmin(np.linalg.norm(P-A, axis=1)); dmax = max(dmax, np.linalg.norm(P[k]-A))
            tg = P[(k+1) % len(P)]-P[k-1]; tg /= np.linalg.norm(tg); tmax = max(tmax, 1-abs(tg@T[j]['T']))
    names = list(T); gaps = []
    for i, a in enumerate(names):
        for b in names[i+1:]:
            gaps.append(support(T[a]['A'], T[a]['T'], T[b]['A'], T[b]['T']))
    return dmax, tmax, min(gaps)

def rotz(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

def free_radius(T, R, X):
    f = min(float(tdist(X[None], v['A'], v['T'])[0]) for v in T.values())
    g = min(np.linalg.norm(ring_pts(r)-X, axis=1).min() for r in R.values())
    return min(f, g)

def main():
    T, R, names = load_G()
    A = np.array([T[n]['A'] for n in names]); c = A.mean(0)
    _, _, vt = np.linalg.svd(A-c); ax = vt[-1]
    Rc = np.linalg.norm(A-c, axis=1)
    print('1. G из DS-B04 (сцена GQ, мост отделён): торов %d, своих колец %d; радиус окружности центров торов %.4f R (разброс %.1e)'
          % (len(T), len(R), Rc.mean(), Rc.std()))
    print('   продевания внутри G (кольцо → торы):', {r['n']: [r['owner']]+r['threads'] for r in R.values()})
    d0, t0, g0 = incidences(T, R)
    print('   исходная поза: касп–кольцо ≤ %.1e R, касательная/ось 1−|cos| ≤ %.1e, мин. опорный зазор торов %.2e R' % (d0, t0, g0))
    # симметрия G вокруг собственной оси: повороты k·45° и повороты с отражением в плоскости цикла
    e1 = (A[0]-c)/np.linalg.norm(A[0]-c); e2 = np.cross(ax, e1); B = np.stack([e1, e2, ax])
    loc = (A-c)@B.T; U = np.array([T[n]['T'] for n in names])@B.T
    def match(Q, V):
        err = 0
        for q, v in zip(Q, V):
            k = np.argmin(np.linalg.norm(loc-q, axis=1)); err = max(err, np.linalg.norm(loc[k]-q)+min(np.linalg.norm(U[k]-v), np.linalg.norm(U[k]+v)))
        return err
    sym = []
    for k in range(8):
        a = k*math.pi/4; Rk = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        Sz = np.diag([1, 1, -1.])
        sym.append(('C%d' % k, round(match(loc@Rk.T, U@Rk.T), 4), round(match(loc@(Sz@Rk).T, U@(Sz@Rk).T), 4)))
    print('   совпадение при повороте на k·45° (без / с отражением в плоскости цикла):', sym)
    inv = max(abs(U[i]@U[(i+4) % 8]) for i in range(8))
    print('   инверсия через центр: центры противоположны (ошибка %.1e R); |u_i·u_(i+4)| = %.6f'
          % (np.max(np.linalg.norm(loc+np.roll(loc, 4, axis=0), axis=1)), inv))
    # Q1 в камере
    fr = free_radius(T, R, c)
    print('   Q1 в центре G: свободный радиус %.6f R → запас единичной оболочки %.6f R' % (fr, fr-1))

    # 2. Размещение: ось G → z (ось Qs), центр → (D,0,0); первая часть — дальняя
    z = ax if ax[2] >= 0 else -ax
    x = (A[0]-c)-((A[0]-c)@z)*z; x /= np.linalg.norm(x); y = np.cross(z, x)
    Rot = np.stack([x, y, z]); shift = np.array([D_AX, 0, 0])-Rot@c
    T0, R0 = transform(T, R, Rot, shift); A0 = np.array([T0[n]['A'] for n in names]); c0 = A0.mean(0)
    r_ax = np.hypot(A0[:, 0], A0[:, 1]); order = np.argsort(r_ax)
    roles = {}
    roles[names[order[-1]]] = 'дальняя'; roles[names[order[0]]] = 'ближняя'
    side = [i for i in range(8) if abs(A0[i, 1]) == np.abs(A0[:, 1]).max() or abs(A0[i, 1]+A0[:, 1].max()) < 1e-9]
    ang = np.degrees(np.arctan2(A0[:, 1], A0[:, 0]-D_AX))
    print('2. Поза: плоскость G = экватор Qs, центр G на %.1f R от оси Qs. Части (тор: r от оси Qs, угол в G от радиуса):' % D_AX)
    print('   ', [(names[i], round(r_ax[i], 3), round(ang[i], 1)) for i in range(8)])
    d1, t1, g1 = incidences(T0, R0)
    print('   после переноса: касп–кольцо ≤ %.1e R, 1−|cos| ≤ %.1e, зазор %.2e R' % (d1, t1, g1))
    tan = np.array([0, 1, 0.]); rad = np.array([1, 0, 0.]); axz = np.array([0, 0, 1.])
    def tol(e):
        lo, hi = 0.0, 0.5
        for _ in range(40):
            m = (lo+hi)/2
            if free_radius(T0, R0, c0+m*e) >= 1.0: lo = m
            else: hi = m
        return lo
    print('   допуск смещения Q1 относительно клетки до касания: по касательной %.4f R, по радиусу %.4f R, вдоль оси %.4f R; шаг адреса λ = %.1f R'
          % (tol(tan), tol(rad), tol(axz), LAM))

    # 3. Допустимость снимков
    Rb = rotz(DPHI)
    TB, RB = transform(T0, R0, Rb, np.zeros(3))
    cC = np.array([D_AX*math.cos(DPHI), D_AX*math.sin(DPHI), 0]); TC, RC = transform(T0, R0, np.eye(3), cC-c0)
    print('3. Снимок через один кадр: B (жёсткий поворот вокруг оси Qs на Δφ) и C (перенос по окружности без поворота)')
    for nm, (Tx, Rx) in (('B', (TB, RB)), ('C', (TC, RC))):
        d, t, g = incidences(Tx, Rx); print('   %s: касп–кольцо ≤ %.1e R, 1−|cos| ≤ %.1e, зазор %.2e R — связи сохранены' % (nm, d, t, g))
    for frac in (1.0, 0.25):
        Tp = dict(T0); Rp = dict(R0); n0 = names[order[-1]]
        Tp[n0] = dict(T0[n0], A=Rb@T0[n0]['A'], T=Rb@T0[n0]['T'])
        if frac < 1:
            a = DPHI*frac; Rr = rotz(a); Tp[n0] = dict(T0[n0], A=Rr@T0[n0]['A'], T=Rr@T0[n0]['T'])
        else: Rr = Rb
        for k, r in R0.items():
            if r['owner'] == n0: Rp[k] = dict(r, C=Rr@r['C'], u=Rr@r['u'], W=Rr@r['W'])
        d, t, g = incidences(Tp, Rp)
        print('   частичный шаг (только дальний тор %s со своим кольцом, %.0f%% угла): касп–кольцо до %.3f R, 1−|cos| до %.3f, мин. зазор %+.3f R'
              % (n0, frac*100, d, t, g))

    # 4. Келли A/B/C на 64 кадра: счёт адресных смен частей = floor(накопленный путь / λ)
    def path_counts(kind):
        P = np.vstack([A0, c0[None]]); cnt = np.zeros(9, int); s = np.zeros(9); prev = P.copy(); rows = []
        orient = []; azim = np.zeros(9); prev_az = np.arctan2(P[:, 1], P[:, 0])
        for n in range(1, NF+1):
            if kind == 'A': cur = P
            elif kind == 'B': cur = P@rotz(n*DPHI).T
            else:
                cc = np.array([D_AX*math.cos(n*DPHI), D_AX*math.sin(n*DPHI), 0]); cur = P-c0+cc
            s += np.linalg.norm(cur-prev, axis=1); new = np.floor(s/LAM+1e-12).astype(int)
            rows.append(new-cnt); cnt = new
            az = np.arctan2(cur[:, 1], cur[:, 0]); azim += (az-prev_az+np.pi) % (2*np.pi)-np.pi; prev_az = az
            prev = cur
            if n % 16 == 0:
                cg = cur[8]; v = cur[order[-1]]-cg; rr = cg/np.linalg.norm(cg)
                orient.append(round(math.degrees(math.atan2(np.cross(rr, v)[2], rr@v)), 1))
        return np.array(rows), cnt, azim/(2*math.pi), orient
    print('4. Келли за %d общих кадров (полный обход центра), λ=%.0fR, Δφ=2π/%d. Собственные смены частей — одинаковы во всех случаях (ничто их не меняет).' % (NF, LAM, NF))
    pick = [order[0], order[-1]] + [int(i) for i in np.argsort(np.abs(A0[:, 0]-D_AX))[:2]] + [8]
    lab = ['ближняя '+names[order[0]], 'дальняя '+names[order[-1]], 'боковая '+names[pick[2]], 'боковая '+names[pick[3]], 'Q1 (центр)']
    out = {}
    for kind in 'ABC':
        rows, cnt, rev, orient = path_counts(kind); out[kind] = rows
        print('   %s: адресных смен за обход %s; обороты вокруг оси Qs %s; угол дальней части от радиуса в кадрах 16/32/48/64: %s'
              % (kind, dict(zip(lab, cnt[pick].tolist())), np.round(rev[pick], 3).tolist(), orient))
    print('   кадры 1–8, смены адреса (1 = сменила ячейку):')
    for kind in 'BC':
        for L_, i in zip(lab, pick):
            print('     %s %-14s %s' % (kind, L_, ''.join(str(int(x)) for x in out[kind][:8, i])))

    # 5. Какой поворот G «требуют» законы радиального темпа (R: Ω=const; G-правило: Ω∝1/r; K: Ω∝1/r²)
    P = A0[:, :2]; c2 = c0[:2]
    print('5. Требуемый поворот G и остаток: каждая часть хочет угловой шаг Δφ_i = Δφ·(D/r_i)^p; лучшая жёсткая подгонка (по 8 торам)')
    for p, nm in ((0, 'R: Ω=const'), (1, 'G-правило: Ω∝1/r'), (2, 'K: Ω∝1/r²')):
        r = np.hypot(P[:, 0], P[:, 1]); dphi = DPHI*(D_AX/r)**p
        Q = np.stack([np.cos(dphi)*P[:, 0]-np.sin(dphi)*P[:, 1], np.sin(dphi)*P[:, 0]+np.cos(dphi)*P[:, 1]], 1)
        Pm, Qm = P.mean(0), Q.mean(0); H = (P-Pm).T@(Q-Qm); Uu, S_, Vt = np.linalg.svd(H); Rm = (Uu@Vt).T
        if np.linalg.det(Rm) < 0: Vt[-1] *= -1; Rm = (Uu@Vt).T
        spin = math.atan2(Rm[1, 0], Rm[0, 0]); fit = (P-Pm)@Rm.T+Qm; res = np.linalg.norm(fit-Q, axis=1)
        print('   %-18s поворот G за кадр = %.3f·Δφ; остаток частей за кадр: макс %.4f R; за обход ~%.2f R = %.2f λ'
              % (nm, spin/DPHI, res.max(), res.max()*NF, res.max()*NF/LAM))

    # 6. Фазовый узор частей после увлечения по П3 (части заперты на местную фазу Qs, П2′, M=16)
    M = 16
    print('6. Узор собственных фаз частей G при запирании на местную фазу Qs (П2′, M=%d): дипольный вектор Σ(ψ_i−ψ̄)·(x_i−c)' % M)
    th = np.arctan2(A0[:, 1], A0[:, 0])
    for s in (+1, -1):
        psi = -s*M*th/(2*math.pi); dvec = ((psi-psi.mean())[:, None]*(A0-c0)).sum(0)
        print('   s=%+d: диполь = (%.3f, %.3f, %.3f) — вдоль касательной (ось y), знак −s; от δ не зависит' % ((s,)+tuple(np.round(dvec, 3))))

if __name__ == '__main__':
    main()
