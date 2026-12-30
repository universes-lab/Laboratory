# DS-C30 · Claude_A · минимальная проверка первого замкнутого контура между двумя модулями. R = 1.
# Новых деталей нет: Qs, рукав A и латчер B1 взяты из DS-B17, мост N — кольцо DS-T03, второй модуль — первый после поворота на пол-оборота.
# Запуск: python3 DS-C30_CLAUDE_A_CHECK.py [папка HONC_Theory/Dynamics_Stage] [DS-C30_CLAUDE_A_COORDS.json]   (numpy, scipy; без аргументов — папка скрипта)
import sys, os, json, itertools, numpy as np
from scipy.spatial import cKDTree, HalfspaceIntersection
from scipy.optimize import brentq
here = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1] if len(sys.argv) > 1 else here
B17 = json.load(open(os.path.join(D, 'DS-B17_CLAUDE_B_COORDS.json'), encoding='utf-8'))
J = json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, 'DS-C30_CLAUDE_A_COORDS.json'), encoding='utf-8'))
v = lambda x: np.array(x, float); unit = lambda x: x/np.linalg.norm(x); ok = []
def say(name, cond, text=''): ok.append(bool(cond)); print(('[OK]   ' if cond else '[FAIL] ') + name + (': ' + text if text else ''))

# ---------- детали ----------
S = .55; G = 2*np.pi*(1 - S)/(3*np.sqrt(3)); RHO = G + S                    # мост DS-T03: три дуги радиуса S и три отрезка, длина 2π; каспы на расстоянии RHO от центра
s72, c72 = np.sin(np.radians(72)), np.cos(np.radians(72)); d, c = 1 + s72, np.sqrt(3)*RHO   # хорда звена L1 и хорда моста
def ring(r, N):                                                             # точки кольца
    if r['kind'] == 'ellipse': t = np.arange(N)*2*np.pi/N; return v(r['C']) + r['p']*np.cos(t)[:, None]*v(r['u']) + r['q']*np.sin(t)[:, None]*v(r['W'])
    z = []; m = N//6
    for k in range(3):
        f = 2*np.pi*k/3; g = f + np.pi/3; e = np.array([np.cos(f), np.sin(f)]); h = np.array([np.cos(g), np.sin(g)]); a = f - np.pi/3 + np.arange(m)*2*np.pi/3/m
        z += [G*e + S*np.c_[np.cos(a), np.sin(a)], G*e + S*h + np.arange(m)[:, None]/m*c/RHO*G*np.array([-h[1], h[0]])]
    z = np.vstack(z); return v(r['O']) + z[:, :1]*v(r['ex']) + z[:, 1:]*v(r['ey'])
def core(A, T, N=720): e = unit(np.cross(T, [.3, .9, .2])); t = np.arange(N)*2*np.pi/N; return A + .5*np.cos(t)[:, None]*e + .5*np.sin(t)[:, None]*np.cross(T, e)
def dist(P, A, T): q = P - A; z = q @ T; return np.hypot(np.sqrt(np.maximum((q*q).sum(-1) - z*z, 0)) - .5, z)     # расстояние до осевой окружности тора
class Set:                                                                  # набор целых латчеров: тор и его кольцо
    def __init__(s, A, T, R, th): s.n = list(A); s.A, s.T, s.R, s.th = A, T, R, th
    def moved(s, M, b, f=lambda x: x):
        q = lambda r: {**r, **{k: M @ v(r[k]) + (b if k in 'CO' else 0) for k in ('C', 'u', 'W', 'O', 'ex', 'ey') if k in r}}
        return Set({f(n): M @ s.A[n] + b for n in s.n}, {f(n): M @ s.T[n] for n in s.n}, {f(n): q(s.R[n]) for n in s.n}, {f(n): [f(t) for t in s.th[n]] for n in s.n})
    def __add__(s, o): return Set({**s.A, **o.A}, {**s.T, **o.T}, {**s.R, **o.R}, {**s.th, **o.th})
    def part(s, n): return Set(*[{k: x[k] for k in n} for x in (s.A, s.T, s.R, s.th)])
load = lambda X: Set({n: v(t['A']) for n, t in X['tori'].items()}, {n: unit(v(t['T'])) for n, t in X['tori'].items()}, X['rings'], {n: r['threads'] for n, r in X['rings'].items()})
B = load(B17); HALF = np.diag([-1., -1, 1]); prime = lambda x: x[:-1] if x.endswith("'") else x + "'"
ARM = [n for n in B.n if n in ('A1', 'A2', 'A3', 'A4', 'A5', 'MG') or n[0] == 'G' or n.endswith('a')]; KEEP = ['Qs'] + ARM + ['B1']
def build(up, side):                                                        # up: хорда моста под 60° (+1) или 120° (−1) к оси Qs; side: по какую сторону от плоскости нити
    u1 = unit(B.A['B1']); cf = up*c72/(2*s72)/(np.sqrt(3)/2); u2 = np.array([np.sqrt(3)/2*cf, side*np.sqrt(3)/2*np.sqrt(1 - cf*cf), up/2])   # u1 ⟂ u2: прямоугольник
    M = np.array([u1, u2, np.cross(u1, u2)]); O = (d*u1 + c*u2)/2; m = B.part(KEEP).moved(M, -M @ O); y = np.array([0, 1., 0])
    A, T = m.A['B1'], m.T['B1']*np.sign(m.T['B1'] @ y); o = A + RHO*unit(y - (y @ T)*T); q = np.array([d/2, c/2, 0]); N = 3*o - A - q           # q — касп второго Qs, N — свой касп моста
    m = m + Set({'N': N}, {'N': y}, {'N': dict(kind='gamma', O=o, ex=unit(N - o), ey=y)}, {'N': ['N', 'B1', "Qs'"]}); return m + m.moved(HALF, np.zeros(3), prime), M, O
def gaps(X, a_, b_, N=1440):                                                # наименьшие зазоры между наборами a_ и b_: тор–тор, кольцо–тор, кольцо–кольцо; продетые пары не считаются
    P = {n: ring(X.R[n], N) for n in set(a_) | set(b_)}; m = [(9., ''), (9., ''), (9., '')]
    def put(i, g, w): m[i] = min(m[i], (round(float(g), 4), w))
    for a in a_:
        for b in b_:
            if a == b or np.linalg.norm(X.A[a] - X.A[b]) > 6: continue
            if not (b in X.th[a] or a in X.th[b]): put(0, dist(core(X.A[a], X.T[a]), X.A[b], X.T[b]).min() - 1, a + '–' + b)
            for p, q in ((a, b), (b, a)):
                if q not in X.th[p]: put(1, dist(P[p], X.A[q], X.T[q]).min() - .5, 'K_' + p + '–' + q)
            if not set(X.th[a]) & set(X.th[b]): put(2, cKDTree(P[a]).query(P[b])[0].min(), 'K_' + a + '–K_' + b)
    return m
def closures(h):                                                            # все пол-обороты, которые замыкают пару, если мост второго модуля выходит из каспа h: касп и ось Qs′, поворот, сдвиг, свой касп моста и его ось
    A, T = B.A[h], B.T[h]; e1 = unit(np.cross(T, [.3, .9, .2])); e2 = np.cross(T, e1); z = np.array([0, 0, 1.]); gp = np.linspace(0, 2*np.pi, 1441); out = []
    for s in (1, -1):
        def pose(p): n = np.cos(p)*e1 + np.sin(p)*e2; f = lambda k: (A + RHO*n + RHO*(.5*n + k*.5*np.sqrt(3)*T), k*.5*np.sqrt(3)*n - .5*T); return f(s) + f(-s)
        fn = lambda p: (z @ unit(pose(p)[0]))**2 - (pose(p)[1] @ unit(pose(p)[0]))**2; y = [fn(p) for p in gp]
        for i in range(1440):
            if y[i]*y[i + 1] >= 0: continue
            q, zq, m, zm = pose(brentq(fn, gp[i], gp[i + 1], xtol=1e-14)); l = unit(q); a = z @ l
            for zk in (zq, -zq):
                if abs(zk @ l + a) < 1e-7: x = unit(z - a*l + zk + a*l); R = 2*np.outer(x, x) - np.eye(3); out.append((q, R, q/2 - R @ q/2, m, zm))
    return out
show = lambda m: '; '.join(f'{x[0]:.3f}R {x[1]}' for x in m if x[1])
def address(X, N=7200):                                                     # деление пространства по ближайшему каспу: тор в своей клетке, кольцо только в клетках своих каспов
    s_ = np.array([X.A[n] for n in X.n]); T = np.array([X.T[n] for n in X.n]); E = s_[None] - s_[:, None]; L = np.linalg.norm(E, axis=2) + 9*np.eye(len(s_))
    t = L/2 - .5 - .5*np.sqrt(np.maximum(0, 1 - np.einsum('ijk,ik->ij', E/L[..., None], T)**2)); np.fill_diagonal(t, 9); w = []
    for i, n in enumerate(X.n):
        P = ring(X.R[n], N); q = ((P[:, None] - s_[None])**2).sum(2); al = [X.n.index(x) for x in X.th[n]] or [i]; a = np.array(al)[q[:, al].argmin(1)]; h = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1).max()
        z = q - q[np.arange(len(P)), a][:, None] - h*np.linalg.norm(s_[a][:, None] - s_[None], axis=2); z[:, al] = 9e9; j = np.unravel_index(z.argmin(), z.shape); w.append((round(float(z[j]), 4), 'K_' + n, X.n[j[1]]))
    return t.min(), sorted(w)                                               # оценка снизу: поправка на шаг выборки уже вычтена
def graph(X, drop=(), glue=lambda n: n):                                    # узлы, связи «кольцо проходит чужой касп», части, независимые циклы; glue сворачивает группу в один узел
    n = {glue(x) for x in X.n if x not in drop}; E = [(glue(r), glue(t)) for r in X.n if r not in drop for t in X.th[r] if t != r and t not in drop]; E = [e for e in E if e[0] != e[1]]; p = {x: x for x in n}
    def f(x):
        while p[x] != x: x = p[x]
        return x
    for a, b in E: p[f(a)] = f(b)
    k = len({f(x) for x in n}); return len(n), len(E), k, len(E) - len(n) + k

print('1. Детали и координаты'); X, M, O = build(1, 1); F = load(J); one = [n for n in X.n if not n.endswith("'")]; two = [n for n in X.n if n.endswith("'")]
e = max(max(np.linalg.norm(X.A[n] - F.A[n]), 1 - X.T[n] @ F.T[n], np.abs(ring(X.R[n], 720) - ring(F.R[n], 720)).max(), 9.*(X.th[n] != F.th[n])) for n in X.n)
say('файл координат совпал со сборкой из деталей DS-B17 и моста DS-T03', set(X.n) == set(F.n) and e < 1e-12 and abs(2*np.pi*S + 3*np.sqrt(3)*G - 2*np.pi) < 1e-12, f'{len(X.n)} латчера: Qs 2, Q2 {len(X.n) - 2}; расхождение меньше 1e-12R; кольцо моста длиной 2πR')
c36 = np.cos(np.radians(36)); k = np.sqrt(3); node = {'Qs': (-d/2, -c/2, 0), 'B1': (d/2, -c/2, 0), 'N': (d/2 + k*RHO*c72, 0, k*RHO*c36), 'A1': (-d/2 - d*c36, -c/2 + d*c72, -d/2)}
ax = {'Qs': (c72, .5, -c36), 'B1': (-c72, .5, -c36), 'N': (0, 1, 0), 'A1': (c36, c72, -.5)}
e = max(max(np.linalg.norm(F.A[n] - node[n]), 1 - abs(F.T[n] @ v(ax[n])), np.linalg.norm(F.A[n + "'"] - HALF @ v(node[n])), 1 - abs(F.T[n + "'"] @ HALF @ v(ax[n]))) for n in node)
say('восемь центральных узлов стоят точно по формулам отчёта', e < 1e-12, f'каспы контура — прямоугольник {d:.5f} × {c:.5f}R, от Qs до Qs′ {np.hypot(d, c):.4f}R')

print('2. Кольца в каспах — по геометрии, не по таблице'); P = {n: ring(F.R[n], 21600) for n in F.n}; got = {n: [] for n in F.n}; tilt = 0.
for r in F.n:
    for n in F.n:
        q = np.linalg.norm(P[r] - F.A[n], axis=1); i = q.argmin()
        if q[i] < 2e-4: got[n].append(r); tilt = max(tilt, 1 - abs(unit(P[r][(i + 1) % len(q)] - P[r][i - 1]) @ F.T[n]))
cnt = [sum(len(x) == i for x in got.values()) for i in range(1, 5)]
say('состав каспов совпал с таблицей, кольца идут вдоль осей', all(sorted(got[n]) == sorted(J['cusps'][n]) for n in F.n) and tilt < 1e-6, f'каспы с 1 / 2 / 3 / 4 кольцами: {cnt[0]} / {cnt[1]} / {cnt[2]} / {cnt[3]}')
own = np.linalg.norm(P['Qs'] - F.A['Qs'], axis=1)
say('касп Qs держит три чужих кольца и ни одного своего', sorted(got['Qs']) == ['A1', 'B1', "N'"] and sorted(got["Qs'"]) == ["A1'", "B1'", 'N'] and own.min() > .999, f"K_A1, K_B1, K_N′; своё кольцо лежит на экваторе, до каспа {own.min():.3f}R")
say('касп крайнего L1 (B1): своё кольцо и мост, третье место свободно', sorted(got['B1']) == ['B1', 'N'] and got['N'] == ['N'])

print('3. Контур проходит между модулями'); g = graph(F); g1 = graph(F, ('N',)); g2 = graph(F, ('N', "N'")); mol = lambda n: n.strip("'")[0] + n[-1]*n.endswith("'") if n[0] in 'GWZ' else n
say('граф сборки', g == (62, 68, 1, 7) and g1[2:] == (1, 6) and g2[2:] == (2, 6), f'узлов {g[0]}, чужих проходов {g[1]}, частей {g[2]}, циклов {g[3]}; без одного моста: частей {g1[2]}, циклов {g1[3]}; без обоих мостов: частей {g2[2]}, циклов {g2[3]}')
gm = graph(F, glue=mol); gg = graph(F, glue=lambda n: 2 if n.endswith("'") else 1)
say('после сворачивания G8, W4 и Z2 в узлы остаётся один контур', gm[2:] == (1, 1) and gg == (2, 2, 1, 1), f'узлов {gm[0]}, связей {gm[1]}, циклов {gm[3]}; если свернуть и модули: 2 узла, 2 связи, 1 цикл')
# один L1 и два моста: Qs, L1 и Qs′ — равнобедренный треугольник; оба моста идут вдоль одной оси в Qs′, только если 2c·cosα = 1 + sinα
al = brentq(lambda x: 2*c*np.cos(x) - 1 - np.sin(x), .5, 1.4)
say('с одним L1 вместо двух контур из готовых колец не замыкается', min(abs(np.degrees(al) - q) for q in (33.142, 35, 72, 72.612, 90)) > 5, f'понадобилась бы хорда {np.degrees(al):.2f}° к оси; в DS-B17 есть 33,1; 35; 72; 72,6 и 90°')

print('4. Зазоры и клетки: все четыре способа замкнуть такой контур')
for up, side in itertools.product((1, -1), (1, -1)):
    Y = build(up, side)[0]; a = [n for n in Y.n if not n.endswith("'")]; b = [n for n in Y.n if n.endswith("'")]; q = gaps(Y, a, b); t, w = address(Y); free = min(x[0] for x in q) > 0; cell = t > -1e-9 and w[0][0] > 0
    print(f'       хорда моста под {60 if up > 0 else 120}° к оси Qs, сторона {side:+d}: ' + show(q) + (' — столкновение' if not free else ' — столкновений нет; клетки: ' + ('каждое кольцо в своих' if cell else f'{w[0][1]} заходит в клетку {w[0][2]}, {w[0][0]:.2f}R²')))
    if (up, side) == (1, 1): good = free and cell; Q = q; W = w; TT = t
    else: good = good and not (free and cell)
cl = closures('B1'); say('проходит ровно один способ, он и записан в файле', good and len(cl) == 4 and max(abs(np.linalg.norm(q[0]) - np.hypot(d, c)) for q in cl) < 1e-9, 'перебор азимута моста находит те же четыре положения и ни одного другого')
arm = [n for n in one if n not in ('Qs', 'B1', 'N')]; q1 = gaps(F, arm, two); q2 = gaps(F, ['N'], [n for n in one if n != 'N'])
say('рукава не мешают соседнему модулю', min(x[0] for x in q1 + q2) > .3, show(q1))
say('62 адреса: каждый тор в своей клетке, каждое кольцо только в клетках своих каспов', TT > -1e-9 and W[0][0] > 0, f'самое тесное место {W[0][1]} у клетки {W[0][2]}, не меньше {W[0][0]:.4f}R²; в контуре ' + ', '.join(f'{x[1]} {x[0]:.2f}' for x in W if x[1] in ('K_Qs', 'K_B1', 'K_N')) + 'R²')
print(f'       свободный шар в середине контура: радиус {min(min(dist(np.zeros(3), F.A[n], F.T[n]) - .5 for n in F.n), min(np.linalg.norm(P[n], axis=1).min() for n in F.n)):.3f}R')

print('5. Один пример пены вокруг контура: 128 ячеек равного объёма'); Z = J['foam']; s_ = v(Z['sites']); w = s_[:, 3]; s_ = s_[:, :3]; L = Z['box_side']; C8 = Z['occupied']; sh = v(list(itertools.product((-1, 0, 1), repeat=3)))*L
im = (s_[None] + sh[:, None]).reshape(-1, 3); iw = np.tile(w, 27); ii = np.tile(np.arange(len(s_)), 27); tree = cKDTree(im); vol = []; faces = []
for i in range(len(s_)):                                                    # выпуклая ячейка — пересечение полупространств соседей
    nb = v([j for j in tree.query_ball_point(s_[i], 6.2) if np.linalg.norm(im[j] - s_[i]) > 1e-9]).astype(int); E = im[nb] - s_[i]; l = np.linalg.norm(E, axis=1); h = (l*l + w[i] - iw[nb])/(2*l); U = E/l[:, None]
    V = HalfspaceIntersection(np.c_[U, -h], np.zeros(3)).intersections; on = np.abs(V @ U.T - h) < 1e-9; f = []; q = 0.
    for k in np.where(on.sum(0) > 2)[0]:
        p = V[on[:, k]]; p = p - p.mean(0); e1 = unit(np.cross(U[k], [.31, .52, .79])); e2 = np.cross(U[k], e1); p = p[np.argsort(np.arctan2(p @ e2, p @ e1))]; a = np.cross(p, np.roll(p, -1, 0)).sum(0) @ U[k]/2
        if a > 1e-9: f.append((ii[nb[k]], a, h[k], U[k])); q += a*h[k]/3
    vol.append(q); faces.append(f)
vol = v(vol); nf = [len(f) for f in faces]; iq = 36*np.pi*vol**2/v([sum(x[1] for x in f) for f in faces])**3                # 36πV²/S³: у шара 1, у ячейки Кельвина 0,757
say('объёмы ячеек равны', np.ptp(vol) < 1e-9 and abs(vol.sum() - L**3) < 1e-6, f'{len(vol)} × {vol.mean():.6f}R³ (ячейка DS-B12), куб со стороной {L:.4f}R; граней от {min(nf)} до {max(nf)}, у занятых ' + ', '.join(f'{n} {nf[i]}' for i, n in enumerate(C8[:4])) + f'; округлость 36πV²/S³ в среднем {iq.mean():.2f}, у занятых от {iq[:8].min():.2f} до {iq[:8].max():.2f}')
say('восемь занятых ячеек стоят на каспах сборки', max(np.linalg.norm(s_[i] - F.A[n]) for i, n in enumerate(C8)) < 1e-12 and np.ptp(w[:8]) == 0)
tq = [(h - .5 - .5*np.sqrt(max(0, 1 - (u @ F.T[n])**2)), j) for i, n in enumerate(C8) for j, a, h, u in faces[i]]; tm = min(tq)[0]; te = min(x for x, j in tq if j > 7); rm = re = 9.; share = {}
for i, n in enumerate(C8):
    p = ring(F.R[n], 7200); al_ = [C8.index(x) for x in F.th[n]] or [i]; near = np.linalg.norm(im, axis=1) < 12; q = ((p[:, None] - im[near][None])**2).sum(2) - iw[near]; o = np.isin(np.where(near)[0], [j + 13*len(s_) for j in al_])
    best = q[:, o].min(1); rm = min(rm, (q[:, ~o].min(1) - best).min()); re = min(re, (q[:, ii[near] > 7].min(1) - best).min()); ds = np.linalg.norm(np.roll(p, -1, 0) - p, axis=1); wh = q[:, o].argmin(1); share[n] = [ds[wh == x].sum()/ds.sum() for x in range(len(al_))]
say('торы и кольца восьми латчеров не выходят из разрешённых ячеек, остальные 120 пусты', tm > -1e-9 and rm > 0, f'до пустых ячеек торам остаётся {te:.2f}R, кольцам {re:.2f}R²; звено K_B1 лежит в двух ячейках, мост K_N в трёх, по {100*share["N"][0]:.0f}% длины в каждой')
fa = lambda a, b: sum(x[1] for x in faces[C8.index(a)] if x[0] == C8.index(b)); pr = [('Qs', 'B1'), ('B1', 'N'), ('N', "Qs'"), ('B1', "Qs'"), ('Qs', 'A1')]
say('сцепленные ячейки граничат настоящими гранями', min(fa(*x) for x in pr) > 1, ', '.join(f'{a}|{b} {fa(a, b):.2f}' for a, b in pr) + 'R²')
z = np.linspace(-3, 3, 6001); q = ((np.c_[0*z, 0*z, z][:, None] - im[None])**2).sum(2) - iw; ord_ = np.sort(q, axis=1); four = z[(ord_[:, 3] - ord_[:, 0] < 1e-9) & (np.argsort(q, axis=1)[:, 0] % len(s_) < 8)]
say('внутри контура пустой ячейки нет: четыре ячейки сходятся на общем ребре', fa('Qs', "Qs'") == fa('B1', "B1'") == 0 and len(four) > 100, f'ребро по оси пол-оборота, z от {four.min():.2f} до {four.max():.2f}R')

print('6. Для сравнения: два целых DS-B17 и только два моста'); use = {n: sum(n in t for t in B.th.values()) for n in B.n}
host = [n for n in B.n if use[n] < 3 and n not in ('Qs', 'MH') and not n.endswith('b') and n[0] not in 'BH']                   # по одному из каждой пары каспов, симметричных в модуле
BA = np.array([B.A[n] for n in B.n]); BT = np.array([B.T[n] for n in B.n]); BC = [core(a, t, 120) for a, t in zip(BA, BT)]; res = []
for q, R, b, m, zm in itertools.chain(*map(closures, host)):
    A2 = np.vstack([BA @ R.T + b, m, R @ m + b]); T2 = np.vstack([BT @ R.T, zm, R @ zm]); near = np.argwhere(np.linalg.norm(BA[:, None] - A2[None], axis=2) < 2.05)
    res.append(min([dist(BC[i], A2[j], T2[j]).min() - 1 for i, j in near] + [dist(core(m, zm, 120), A2[-1], T2[-1]).min() - 1]))
say('прямо двумя мостами целые DS-B17 не замыкаются', max(res) < -.1, f'симметричных положений {len(res)}, свободных каспов {len(host)}; торы перекрываются в каждом, самое малое перекрытие {-max(res):.3f}R')
print(f'\nИтог: {sum(ok)} OK / {len(ok) - sum(ok)} FAIL'); sys.exit(0 if all(ok) else 1)
