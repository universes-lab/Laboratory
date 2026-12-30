# DS-C31 · Claude_A · минимальная проверка первой межмодульной поры и следующего стыка. R = 1.
# Новых деталей нет: обычный L1 с хордой 72° к оси и мост DS-T03. Первые 62 латчера — сборка DS-C30 без изменений.
# Запуск: python3 DS-C31_CLAUDE_A_CHECK.py [папка HONC_Theory/Third_Floor_Stage] [DS-C31_CLAUDE_A_COORDS.json]   (numpy, scipy; без аргументов — папка скрипта)
import sys, os, json, itertools, numpy as np
from scipy.spatial import cKDTree, HalfspaceIntersection, ConvexHull
here = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1] if len(sys.argv) > 1 else here
J0 = json.load(open(os.path.join(D, 'DS-C30_CLAUDE_A_COORDS.json'), encoding='utf-8'))
v = lambda x: np.array(x, float); unit = lambda x: x/np.linalg.norm(x); ok = []; pr = lambda n: n.replace("'", '′')
def say(name, cond, text=''): ok.append(bool(cond)); print(('[OK]   ' if cond else '[FAIL] ') + name + (': ' + text if text else ''))

# ---------- детали ----------
S = .55; G = 2*np.pi*(1 - S)/(3*np.sqrt(3)); RHO = G + S                    # мост DS-T03: три дуги радиуса S и три отрезка, длина 2π; каспы на расстоянии RHO от центра
s72, c72, c36 = np.sin(np.radians(72)), np.cos(np.radians(72)), np.cos(np.radians(36)); d, c = 1 + s72, np.sqrt(3)*RHO       # хорда звена L1 и хорда моста
def ring(r, N):                                                             # точки кольца
    if r['kind'] == 'ellipse': t = np.arange(N)*2*np.pi/N; return v(r['C']) + r['p']*np.cos(t)[:, None]*v(r['u']) + r['q']*np.sin(t)[:, None]*v(r['W'])
    z = []; m = N//6
    for k in range(3):
        f = 2*np.pi*k/3; g = f + np.pi/3; e = np.array([np.cos(f), np.sin(f)]); h = np.array([np.cos(g), np.sin(g)]); a = f - np.pi/3 + np.arange(m)*2*np.pi/3/m
        z += [G*e + S*np.c_[np.cos(a), np.sin(a)], G*e + S*h + np.arange(m)[:, None]/m*c/RHO*G*np.array([-h[1], h[0]])]
    z = np.vstack(z); return v(r['O']) + z[:, :1]*v(r['ex']) + z[:, 1:]*v(r['ey'])
def core(A, T, N=720): e = unit(np.cross(T, [.3, .9, .2])); t = np.arange(N)*2*np.pi/N; return A + .5*np.cos(t)[:, None]*e + .5*np.sin(t)[:, None]*np.cross(T, e)
def dist(P, A, T): q = P - A; z = q @ T; return np.hypot(np.sqrt(np.maximum((q*q).sum(-1) - z*z, 0)) - .5, z)     # расстояние до осевой окружности тора
class Set:                                                                  # набор целых латчеров: касп, ось, кольцо, продетые каспы
    def __init__(s, A, T, R, th): s.n = list(A); s.A, s.T, s.R, s.th = A, T, R, th
    def moved(s, M, b, f=lambda x: x):
        q = lambda r: {**r, **{k: M @ v(r[k]) + (b if k in 'CO' else 0) for k in ('C', 'u', 'W', 'O', 'ex', 'ey') if k in r}}
        return Set({f(n): M @ s.A[n] + b for n in s.n}, {f(n): M @ s.T[n] for n in s.n}, {f(n): q(s.R[n]) for n in s.n}, {f(n): [f(t) for t in s.th[n]] for n in s.n})
    def __add__(s, o): return Set({**s.A, **o.A}, {**s.T, **o.T}, {**s.R, **o.R}, {**s.th, **o.th})
    def part(s, n): return Set(*[{k: x[k] for k in n} for x in (s.A, s.T, s.R, s.th)])
load = lambda X: Set({n: v(t['A']) for n, t in X['tori'].items()}, {n: unit(v(t['T'])) for n, t in X['tori'].items()}, X['rings'], {n: list(r['threads']) for n, r in X['rings'].items()})
def l1(A, T, u):                                                            # обычный L1 с хордой 72°: из каспа A по единичному u; второй касп, его ось (отражение) и кольцо
    p, q = J0['rings']['B1']['p'], J0['rings']['B1']['q']; w = unit(T - (T @ u)*u); y = d/2*q*q*c72/(s72*p*p); M = A + d/2*u
    for W in (w, -w):
        C = M - y*W; t = np.arctan2((A - C) @ W/q, (A - C) @ u/p)
        if abs(abs(unit(-p*np.sin(t)*u + q*np.cos(t)*W) @ T) - 1) < 1e-9: return A + d*u, T - 2*(T @ u)*u, dict(kind='ellipse', C=C, u=u, W=W, p=p, q=q)
def bridge(A, T, B):                                                        # мост DS-T03 через каспы A (ось T) и B: свой касп моста, его ось и кольцо
    w = B - A; n = unit(w - (w @ T)*T); o = A + RHO*n; m = 3*o - A - B; return m, unit(w), dict(kind='gamma', O=o, ex=unit(m - o), ey=unit(np.cross(np.cross(m - o, w), m - o)))
def same(a, b):                                                             # расхождение двух колец одного вида
    if a['kind'] == 'ellipse': return max(np.linalg.norm(v(a['C']) - v(b['C'])), abs(a['p'] - b['p']), abs(a['q'] - b['q']), 1 - abs(v(a['u']) @ v(b['u'])), 1 - abs(v(a['W']) @ v(b['W'])))
    f = lambda r: v(r['O']) + v([[np.cos(t), np.sin(t)] for t in 2*np.pi*np.arange(3)/3]) @ v([r['ex'], r['ey']]); x, y = f(a), f(b); return max(np.linalg.norm(x[:, None] - y[None], axis=2).min(1))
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
def touch(X):                                                               # точные касания 2D–2D: обе опорные точки торов лежат в середине между каспами и совпадают
    out = []
    for a, b in itertools.combinations(X.n, 2):
        w = X.A[b] - X.A[a]; l = np.linalg.norm(w)
        if l > 2.01: continue
        w = w/l; f = lambda A, T, u: A + .5*u + .5*unit(u - (u @ T)*T) if np.linalg.norm(u - (u @ T)*T) > 1e-9 else A + .5*u; x, y = f(X.A[a], X.T[a], w), f(X.A[b], X.T[b], -w)
        if np.linalg.norm(x - y) < 1e-9: out.append((a, b))
    return out
def address(X, N=7200):                                                     # деление пространства по ближайшему каспу: тор в своей клетке, кольцо только в клетках своих каспов
    s_ = np.array([X.A[n] for n in X.n]); T = np.array([X.T[n] for n in X.n]); E = s_[None] - s_[:, None]; L = np.linalg.norm(E, axis=2) + 9*np.eye(len(s_))
    t = L/2 - .5 - .5*np.sqrt(np.maximum(0, 1 - np.einsum('ijk,ik->ij', E/L[..., None], T)**2)); np.fill_diagonal(t, 9); w = []
    for i, n in enumerate(X.n):
        P = ring(X.R[n], N); q = ((P[:, None] - s_[None])**2).sum(2); al = [X.n.index(x) for x in X.th[n]] or [i]; a = np.array(al)[q[:, al].argmin(1)]; h = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1).max()
        z = q - q[np.arange(len(P)), a][:, None] - h*np.linalg.norm(s_[a][:, None] - s_[None], axis=2); z[:, al] = 9e9; j = np.unravel_index(z.argmin(), z.shape); w.append((round(float(z[j]), 4), 'K_' + n, X.n[j[1]]))
    return t.min(), sorted(w)                                               # оценка снизу: поправка на шаг выборки уже вычтена
def graph(X, drop=()):                                                      # узлы, связи «кольцо проходит чужой касп», части, независимые циклы
    n = {x for x in X.n if x not in drop}; E = [(r, t) for r in X.n if r not in drop for t in X.th[r] if t != r and t not in drop]; p = {x: x for x in n}
    def f(x):
        while p[x] != x: x = p[x]
        return x
    for a, b in E: p[f(a)] = f(b)
    k = len({f(x) for x in n}); return len(n), len(E), k, len(E) - len(n) + k
show = lambda m: '; '.join(f'{x[0]:.3f}R {pr(x[1])}' for x in m if x[1])

# ---------- просвет контура ----------
def free(X, N=2880):                                                        # свободный радиус: расстояние от точки до ближайшего тела тора или линии кольца
    A = np.array([X.A[n] for n in X.n]); T = np.array([X.T[n] for n in X.n]); tr = cKDTree(np.vstack([ring(X.R[n], N) for n in X.n]))
    def f(P):
        o = []
        for x in np.array_split(P, len(P)//20000 + 1): q = x[:, None] - A[None]; z = (q*T[None]).sum(2); o.append(np.minimum((np.hypot(np.sqrt(np.maximum((q*q).sum(2) - z*z, 0)) - .5, z) - .5).min(1), tr.query(x)[0]))
        return np.concatenate(o)
    return f
def opening(f, loop, path, apex, h=.01):                                    # наибольший шар, который проходит сквозь контур. Свободный радиус меняется не быстрее расстояния, поэтому обе оценки строгие
    P = np.vstack([a + (b - a)*np.linspace(0, 1, int(np.ceil(np.linalg.norm(b - a)/h)) + 1)[:, None] for a, b in zip(path, path[1:])]); low = f(P).min() - h/2          # снизу: шар едет по ломаной
    up = cross = 0
    for a, b in zip(loop, np.roll(loop, -1, 0)):                            # сверху: любой путь сквозь контур пересекает натянутую на него поверхность
        m = int(np.ceil(max(np.linalg.norm(a - apex), np.linalg.norm(b - apex), np.linalg.norm(a - b))/h)); i, j = np.meshgrid(np.arange(m + 1)/m, np.arange(m + 1)/m, indexing='ij'); k = i + j <= 1 + 1e-9
        up = max(up, f(a*i[k][:, None] + b*j[k][:, None] + apex*(1 - i - j)[k][:, None]).max() + .6*h)
        for x, y in zip(path, path[1:]):                                    # сколько раз ломаная пересекает ту же поверхность
            u = y - x; q = np.cross(u, b - apex); det = q @ (a - apex); s = ((x - apex) @ q)/det; g = np.cross(x - apex, a - apex); t = (u @ g)/det; w = ((b - apex) @ g)/det; cross += int(s >= 0 and t >= 0 and s + t <= 1 and 0 <= w < 1)
    H = ConvexHull(np.vstack([loop, apex])).equations; return low, up, cross, all((H[:, :3] @ e + H[:, 3]).max() > 1 for e in (path[0], path[-1]))
def extra(X, loop, h=.1, H=.6):                                             # ещё один адрес с тем же весом внутри контура, не дальше H от его средней плоскости и 1,3R от каспов: лучший запас, при котором кольца и торы соседей остаются в своих клетках
    c0 = loop.mean(0); e1, e2, n = np.linalg.svd(loop - c0)[2]; q = np.c_[(loop - c0) @ e1, (loop - c0) @ e2]; a, b = [y.ravel() for y in np.meshgrid(np.arange(-30, 31)*h, np.arange(-30, 31)*h, indexing='ij')]
    t = np.arctan2(q[:, 1][:, None] - b, q[:, 0][:, None] - a); t = (np.diff(np.vstack([t, t[:1]]), axis=0) + np.pi) % (2*np.pi) - np.pi; k = np.abs(np.round(t.sum(0)/(2*np.pi))) == 1           # контур обходит точку один раз
    P = np.vstack([c0 + a[k][:, None]*e1 + b[k][:, None]*e2 + z*n for z in np.arange(-H, H + 1e-9, h)]); A = np.array([X.A[m] for m in X.n]); T = np.array([X.T[m] for m in X.n]); P = P[np.linalg.norm(P[:, None] - A[None], axis=2).min(1) > 1.3]
    E = P[:, None] - A[None]; L = np.linalg.norm(E, axis=2); t = (L*L - L*(1 + np.sqrt(np.maximum(0, 1 - np.einsum('ijk,jk->ij', E/L[..., None], T)**2)))).min(1)
    R = np.vstack([ring(X.R[m], 720) for m in X.n]); q = np.concatenate([np.min([((ring(X.R[m], 720) - X.A[j])**2).sum(1) for j in X.th[m] or [m]], 0) for m in X.n]); near = np.linalg.norm(R - c0, axis=1) < 6; R, q = R[near], q[near]; best = -9.
    for i in np.argsort(-t):                                                # сначала точки, где просторнее торам
        if t[i] <= best: break
        best = max(best, min(t[i], (((R - P[i])**2).sum(1) - q).min()))
    return float(best)
name = lambda X, q: np.array([X.A[n] for n in q])

if __name__ == '__main__':
    J = json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, 'DS-C31_CLAUDE_A_COORDS.json'), encoding='utf-8'))
    print('1. Детали и координаты'); B = load(J0); F = load(J); ARCH, NEXT, ARCH2 = J['parts']['arch'], J['parts']['rectangle_2'], J['parts']['arch_2']; one = B.n + ARCH; new = NEXT + ARCH2
    say('первые 62 латчера взяты из DS-C30 без изменений', F.n[:62] == B.n and all((F.A[n] == B.A[n]).all() and (F.T[n] == B.T[n]).all() and F.th[n] == B.th[n] and same(F.R[n], B.R[n]) < 1e-12 for n in B.n), f'всего {len(F.n)}: 62 + {len(ARCH)} + {len(new)}, все новые — Q2')
    X_, Y, N = np.eye(3)[0], np.eye(3)[1], B.A['N']; k = (c/2 - N[0])/d; u1x, u2x = (k + c36)/2, (k - c36)/2; u1 = v([u1x, c72, np.sqrt(s72**2 - u1x**2)])      # арка зеркальна относительно x = 0; мост стоит на ней посередине
    a, b, r = 1 - 2*c72**2, -2*c72*u1[2], c72*(2*u1x*u2x - 1); n2 = a*a + b*b; h = np.sqrt((1 - u2x**2)/n2 - (r/n2)**2); u2 = max([v([u2x, a*r/n2 + s*b*h, b*r/n2 - s*a*h]) for s in (1, -1)], key=lambda x: x[2])
    A1, T1, r1 = l1(N, Y, u1); A2, T2, r2 = l1(A1, T1, u2); MIR = np.diag([-1., 1, 1]); arc = Set({'P1': A1, 'P2': A2}, {'P1': T1, 'P2': T2}, {'P1': r1, 'P2': r2}, {'P1': ['N', 'P1'], 'P2': ['P1', 'P2']})
    arc = arc + arc.moved(MIR, 0*Y, lambda x: {'N': "N'", 'P1': 'P4', 'P2': 'P3'}[x]); m, t, r = bridge(A2, T2, arc.A['P3']); arc = arc + Set({'MP': m}, {'MP': t}, {'MP': r}, {'MP': ['MP', 'P2', 'P3']})
    err = lambda S_: max(max(np.linalg.norm(S_.A[n] - F.A[n]), 1 - abs(S_.T[n] @ F.T[n]), same(S_.R[n], F.R[n]), 9.*(sorted(S_.th[n]) != sorted(F.th[n]))) for n in S_.n); e = err(arc)
    say('арка P1–P4 с мостом MP стоит точно по формулам отчёта', e < 1e-12 and abs(T2 @ X_ + .5) < 1e-12 and abs(A2[0] - c/2) < 1e-12, f'четыре обычных L1 с хордой {d:.5f}R под 72° и один мост с хордой {c:.5f}R; расхождение с файлом {e:.0e}R')
    mid = (A2 + arc.A['P3'])/2; t = unit(np.r_[0, T2[1:]]); k = c72/np.linalg.norm(T2[1:]); u = max([k*t + s*np.sqrt(1 - k*k)*np.cross(X_, t) for s in (1, -1)], key=lambda x: x[2])        # направление двух новых L1: 72° к осям P2 и P3, вверх
    M = np.column_stack([-u, X_, np.cross(-u, X_)]); b = mid + d/2*u; g = lambda S_, f: S_.moved(M, b, lambda x: f[x])
    to = {'B1': 'P3', "Qs'": 'P2', 'N': 'MP', 'Qs': 'E2', "B1'": 'E1', "N'": 'ME', 'P1': 'S1', 'P2': 'S2', 'P3': 'S3', 'P4': 'S4', 'MP': 'MS'}
    e0 = max(max(np.linalg.norm(M @ B.A[x] + b - arc.A[y]), 1 - abs(M @ B.T[x] @ arc.T[y])) for x, y in (('B1', 'P3'), ("Qs'", 'P2'), ('N', 'MP')))
    say('верх арки совпадает со стороной прямоугольника DS-C30', abs(np.linalg.det(M) - 1) < 1e-12 and e0 < 1e-12, f'одно движение переводит B1, Qs′ и мост N в P3, P2 и MP; каспы и оси расходятся на {e0:.0e}R')
    rect = Set({}, {}, {}, {})
    for x, own in (('Qs', 'B1'), ("B1'", "B1'"), ("N'", "N'")):             # звено Qs–B1 на новом месте принадлежит E2, а не P3: у P3 своё кольцо уже есть
        z = B.part([own]).moved(M, b); rect = rect + Set({to[x]: M @ B.A[x] + b}, {to[x]: M @ B.T[x]}, {to[x]: z.R[own]}, {to[x]: [to[t] for t in B.th[own]]})
    Z = rect + g(arc, to); e1 = err(Z); turn = np.degrees(np.arccos((np.trace(M) - 1)/2)); say('следующий прямоугольник и вторая арка — образы прежних при том же движении', e1 < 1e-12 and set(Z.n) == set(new) and np.abs(M - v(J['step']['M'])).max() + np.abs(b - v(J['step']['b'])).max() < 1e-12, f'расхождение с файлом {e1:.0e}R; поворот на {turn:.2f}°, нормаль прямоугольника повернулась на {np.degrees(np.arccos(M[2, 2])):.2f}°')

    print('2. Кольца в каспах — по геометрии, не по таблице'); P = {n: ring(F.R[n], 21600) for n in F.n}; got = {n: [] for n in F.n}; tilt = 0.
    for r in F.n:
        for n in F.n:
            q = np.linalg.norm(P[r] - F.A[n], axis=1); i = q.argmin()
            if q[i] < 2e-4: got[n].append(r); tilt = max(tilt, 1 - abs(unit(P[r][(i + 1) % len(q)] - P[r][i - 1]) @ F.T[n]))
    cnt = [sum(len(x) == i for x in got.values()) for i in range(1, 5)]; tab = {n: sorted(r for r in F.n if n in F.th[r]) for n in F.n}
    say('состав каспов совпал с таблицей, четвёртого кольца нет нигде', all(sorted(got[n]) == tab[n] == sorted(J['cusps'][n]) for n in F.n) and tilt < 1e-6 and cnt[3] == 0, f'каспы с 1 / 2 / 3 / 4 кольцами: {cnt[0]} / {cnt[1]} / {cnt[2]} / {cnt[3]}')
    say('третье место B1 и B1′ осталось свободным', len(got['B1']) == len(got["B1'"]) == 2, 'N и N′ заняли по одному из двух свободных мест')

    print('3. Графовый цикл'); gr = [graph(B), graph(F.part(one)), graph(F.part(one), ('MP',)), graph(F.part(one + NEXT)), graph(F)]
    say('арка добавляет ровно один межмодульный контур', [x[3] for x in gr[:3]] == [7, 8, 7] and gr[1][2] == 1, f'67 узлов, чужих проходов {gr[1][1]}, циклов {gr[1][3]}; было {gr[0][3]}; без моста MP снова {gr[2][3]}')
    say('следующий прямоугольник и вторая арка добавляют ещё по одному', [x[3] for x in gr[3:]] == [9, 10] and gr[4][2] == 1, f'75 узлов, чужих проходов {gr[4][1]}, циклов {gr[4][3]}')

    print('4. Новые стыки'); tc = [touch(F.part(x)) for x in (B.n, one, F.n)]; nw = [x for x in tc[2] if x not in tc[0]]; br = [(m_, sorted(F.th[m_], key=lambda x: x != m_)) for m_ in ('MP', 'ME', 'MS')]
    gb = [dist(core(F.A[x], F.T[x], 7200), F.A[y], F.T[y]).min() - 1 for m_, t in br for x, y in itertools.combinations(t, 2)]
    say('касаний 2D–2D ровно по одному на каждый обычный L1', len(tc[1]) - len(tc[0]) == 4 and len(tc[2]) - len(tc[1]) == 6 and all(b_ in F.th[a_] or a_ in F.th[b_] for a_, b_ in nw), f'в DS-C30 {len(tc[0])}, с аркой {len(tc[1])}, со второй порой {len(tc[2])}; новые: ' + ', '.join(pr(f'{a_}|{b_}') for a_, b_ in nw))
    say('у трёх новых мостов касаний нет', min(gb) > .029, f'в каждой из девяти пар торов зазор {min(gb):.3f}R')
    q = [gaps(F, ARCH, B.n), gaps(F, NEXT, one), gaps(F, ARCH2, one + NEXT)]; own = gaps(F, ARCH, ARCH) + gaps(F, new, new)
    say('новые латчеры не задевают ни прежних, ни друг друга', min(x[0] for y in q for x in y) > .85 and min(x[0] for x in own) > .029, 'арка и DS-C30: ' + show(q[0]) + '; вторая очередь и первая: ' + show([min(q[1][i], q[2][i]) for i in range(3)]) + '; внутри очередей теснее всего только пары одного моста')
    gu = min(min(dist(v(x), F.A[n], F.T[n]).min() - .5, np.linalg.norm(P[n] - v(x), axis=1).min()) - 1 for x in J0['guests'].values() for n in ARCH + new); t, w = address(F); w_ = [x for x in w if x[1][2:] in ARCH + new]
    say('75 адресов: каждый тор в своей клетке, каждое кольцо только в клетках своих каспов', t > -1e-9 and w[0][0] > 0, f'бескасповых входов нет; самое тесное место прежнее, {pr(w[0][1])} у клетки {pr(w[0][2])}, не меньше {w[0][0]:.4f}R²; у новых колец не меньше {w_[0][0]:.2f}R²; гости G8 дальше {int(gu)}R от новых деталей')

    print('5. Просвет: какой шар проходит сквозь контур'); C = load(J['compare']['B1_B1']); XB = B + C; f = {'c30': free(B), 'b1': free(XB), 'pore': free(F)}; res = {}
    for key, X, z, txt in (('c30', B, J['compare']['C30'], 'прямоугольник DS-C30'), ('b1', XB, J['compare']['B1_B1'], 'контур через третьи места B1 и B1′'), ('pore', F, J['pores'][0], 'контур арки')):
        lo, up, cr, far = opening(f[key], name(X, z['contour']), v(z['path']), v(z['apex'])); res[key] = lo, up; say(txt, cr == 1 and far and lo < up, f'каспов {len(z["contour"])}, радиус просвета от {lo:.3f} до {up:.3f}R')
    ex = {}
    for key, X, z in (('c30', B, J['compare']['C30']), ('b1', XB, J['compare']['B1_B1']), ('pore', F, J['pores'][0])): ex[key] = extra(X, name(X, z['contour']))
    say('лишний адрес в середину контура встаёт только у арки', ex['c30'] < -.3 and ex['b1'] < -.3 and ex['pore'] > .3, f'лучший запас колец и торов соседей по сетке 0,1R: в DS-C30 {ex["c30"]:.2f}, через B1–B1′ {ex["b1"]:.2f}, в арке {ex["pore"]:+.2f}R² (минус — чужое кольцо или тор заходит в новую клетку)')
    say('целый Q1 радиуса R проходит только сквозь контур арки', res['c30'][1] < 1 and res['b1'][1] < 1 < res['pore'][0])
    e = max(max(np.linalg.norm(np.cross(C.T[a_], unit(P_[(i + 1) % 21600] - P_[i - 1]))) for a_ in C.th[n] if a_ in C.n for P_ in [ring(C.R[n], 21600)] for i in [np.linalg.norm(P_ - C.A[a_], axis=1).argmin()]) for n in C.n)
    e = max([e] + [np.linalg.norm(ring(C.R[n], 21600) - XB.A[x], axis=1).min() for n in C.n for x in C.th[n]]); q = gaps(XB, C.n, B.n) + gaps(XB, C.n, C.n); t, w = address(XB); use = [sum(n in t_ for t_ in XB.th.values()) for n in XB.n]
    say('контур B1–B1′ сам по себе законный, ему мешает только узкий просвет', e < 1e-3 and max(use) == 3 and use[XB.n.index('B1')] == 3 and min(x[0] for x in q) > 0 and t > -1e-9 and w[0][0] > 0, 'столкновений нет, кольца в своих клетках, в B1 и B1′ по три кольца')

    print('6. Пена равного объёма вокруг обеих пор'); W = J['foam']; O = v(W['box_center']); s_ = v(W['sites']); w = s_[:, 3]; s_ = s_[:, :3] - O; L = W['box_side']; OC = W['occupied']; no = len(OC); sh = v(list(itertools.product((-1, 0, 1), repeat=3)))*L
    im = (s_[None] + sh[:, None]).reshape(-1, 3); iw = np.tile(w, 27); ii = np.tile(np.arange(len(s_)), 27); tree = cKDTree(im); vol = []; faces = []
    for i in range(len(s_)):                                                # выпуклая ячейка — пересечение полупространств соседей
        nb = v([j for j in tree.query_ball_point(s_[i], 6.2) if np.linalg.norm(im[j] - s_[i]) > 1e-9]).astype(int); E = im[nb] - s_[i]; l = np.linalg.norm(E, axis=1); h = (l*l + w[i] - iw[nb])/(2*l); U = E/l[:, None]
        V = HalfspaceIntersection(np.c_[U, -h], np.zeros(3)).intersections; on = np.abs(V @ U.T - h) < 1e-9; fc = []; q = 0.
        for k in np.where(on.sum(0) > 2)[0]:
            p = V[on[:, k]]; p0 = p.mean(0); e1 = unit(np.cross(U[k], [.31, .52, .79])); e2 = np.cross(U[k], e1); p = p[np.argsort(np.arctan2((p - p0) @ e2, (p - p0) @ e1))]; a = np.cross(p - p0, np.roll(p, -1, 0) - p0).sum(0) @ U[k]/2
            if a > 1e-9: fc.append((ii[nb[k]], a, h[k], U[k], p, l[k])); q += a*h[k]/3
        vol.append(q); faces.append(fc)
    vol = v(vol); nf = [len(x) for x in faces]; iq = 36*np.pi*vol**2/v([sum(x[1] for x in y) for y in faces])**3; pi = W['pore_cells']      # 36πV²/S³: у шара 1, у ячейки Кельвина 0,757
    say('объёмы всех ячеек равны', np.ptp(vol) < 1e-6 and abs(vol.sum() - L**3) < 1e-6, f'{len(vol)} × {vol.mean():.6f}R³ (ячейка DS-B12), разброс {np.ptp(vol):.0e}R³; куб со стороной {L:.4f}R; граней от {min(nf)} до {max(nf)}, округлость в среднем {iq.mean():.2f}')
    say(f'{no} занятая ячейка стоит на каспе своего латчера, веса у них одинаковы', max(np.linalg.norm(s_[i] + O - F.A[n]) for i, n in enumerate(OC)) < 1e-12 and np.ptp(w[:no]) == 0 and min(pi) >= no, 'это все адреса ближе 5R к центрам двух пор')
    tq = [(h - .5 - .5*np.sqrt(max(0, 1 - (u @ F.T[n])**2)), j) for i, n in enumerate(OC) for j, a, h, u, p, l in faces[i]]; rm = re = 9.
    for i, n in enumerate(OC):
        p = ring(F.R[n], 7200) - O; al = [OC.index(x) for x in F.th[n]] or [i]; near = np.linalg.norm(im, axis=1) < 14; q = ((p[:, None] - im[near][None])**2).sum(2) - iw[near]; o = np.isin(np.where(near)[0], [j + 13*len(s_) for j in al])
        best = q[:, o].min(1); rm = min(rm, (q[:, ~o].min(1) - best).min()); re = min(re, (q[:, ii[near] >= no].min(1) - best).min())
    say('их торы и кольца не выходят из разрешённых ячеек, остальные ячейки пусты', min(tq)[0] > -1e-9 and rm > 0, f'до пустых ячеек торам остаётся {min(x for x, j in tq if j >= no):.3f}R, кольцам {re:.2f}R²')

    print('7. Поры'); axis = []
    for z, i in zip(J['pores'], pi):
        fc = faces[i]; s0 = s_[i] + O; lab = [OC[x[0]] if x[0] < no else '' for x in fc]; U = v([x[3] for x in fc]); H = v([x[2] for x in fc]); ad = {(a, b) for a, b in itertools.combinations(range(len(fc)), 2) if (np.linalg.norm(fc[a][4][:, None] - fc[b][4][None], axis=2) < 1e-7).any(1).sum() > 1}; near_ = lambda a, b: (min(a, b), max(a, b)) in ad
        out = min(((P[n] - s0) @ U.T - H).max(1).min() for n in F.n); outT = min(((F.A[n] - s0) @ U.T - H - .5 - .5*np.sqrt(np.maximum(0, 1 - (U @ F.T[n])**2))).max() for n in F.n)
        say(f'{z["name"]}: целая ячейка той же ёмкости, внутри ни одного тора и кольца', abs(vol[i] - W['cell_volume']) < 1e-6 and out > 0 and outT > 0, f'{vol[i]:.4f}R³, граней {len(fc)}, округлость {iq[i]:.2f}; проверены все 75 латчеров; свободный шар в центре ячейки {f["pore"](s0[None])[0]:.2f}R')
        t = np.arange(24)*np.pi/12; t, y = [k.ravel() for k in np.meshgrid(t, t)]; e = {n: unit(np.cross(F.T[n], [.3, .9, .2])) for n in lab if n}; hull = ConvexHull(np.vstack([F.A[n] + np.outer((.5 + .5*np.cos(y))*np.cos(t), e[n]) + np.outer((.5 + .5*np.cos(y))*np.sin(t), np.cross(F.T[n], e[n])) + np.outer(.5*np.sin(y), F.T[n]) for n in e])).equations
        V = np.vstack([x[4] for x in fc]); q = V.min(0) + np.random.default_rng(0).random((60000, 3))*np.ptp(V, axis=0); q = q[(q @ U.T <= H).all(1)] + s0; part = (q @ hull[:, :3].T + hull[:, 3] <= 0).all(1).mean()
        say('   она не выступает из рамки соседей', part > .98 and len(e) == 9, f'{100*part:.1f}% её объёма лежит внутри выпуклой оболочки торов девяти соседей')
        belt = [lab.index(n) for n in z['contour']]; say('   её грани с ячейками контура замыкают пояс', all(near_(a, b) for a, b in zip(belt, belt[1:] + belt[:1])), ' – '.join(pr(n) for n in z['contour'] + z['contour'][:1]) + '; площади ' + ', '.join(f'{pr(lab[a])} {fc[a][1]:.2f}' for a in sorted(range(len(fc)), key=lambda a: -fc[a][1]) if lab[a]) + 'R²')
        gr_ = []
        for a in (a for a in range(len(fc)) if not lab[a]):
            t = [y for y in gr_ if any(near_(a, b) for b in y)]; gr_ = [y for y in gr_ if y not in t] + [[a] + sum(t, [])]
        ar = [sum(fc[a][1] for a in y) for y in gr_]; dr = [unit(sum(fc[a][1]*fc[a][3] for a in y)) for y in gr_]; tot = sum(x[1] for x in fc); axis.append(unit(dr[0] - dr[1]) if len(dr) == 2 else None)
        say('   остальные грани — два отдельных окна', len(gr_) == 2, f'грани с пустыми ячейками: {" и ".join(str(len(y)) for y in gr_)}, площадь {" и ".join(f"{x:.2f}" for x in ar)}R²; занято {100*(1 - sum(ar)/tot):.0f}% поверхности')
        wy = [v(y) for y in z['ways_out']]; lo = [f['pore'](np.vstack([a + (b - a)*np.linspace(0, 1, int(np.ceil(np.linalg.norm(b - a)/.01)) + 1)[:, None] for a, b in zip(y, y[1:])])).min() - .005 for y in wy]; side = [(y[1] - y[0]) @ axis[-1] for y in wy]
        say('   через оба окна пора открыта наружу', min(lo) > 1 and side[0]*side[1] < 0 and all(np.linalg.norm(y[0] - s0) < 1e-9 and np.linalg.norm(y[-1] - s0) > 4.5 for y in wy), f'шар радиуса {lo[0]:.2f}R и {lo[1]:.2f}R уходит от центра поры на 4,5R и дальше, ничего не задевая')
    e = np.linalg.norm(M @ (s_[pi[0]] + O) + b - s_[pi[1]] - O); q = name(F, J['pores'][0]['contour']); nr = np.linalg.svd(q - q.mean(0))[2][2]; say('вторая пора — точное повторение первой в другом направлении', e < 1e-9, f'между центрами {np.linalg.norm(s_[pi[0]] - s_[pi[1]]):.2f}R; средние плоскости двух контуров под углом {np.degrees(np.arccos(abs(nr @ M @ nr))):.0f}°')

    print('8. Тот же шаг дальше'); X = F; U_ = Z; res = []; prev = {'P2': 'S2', 'P3': 'S3', 'MP': 'MS'}
    for k in range(3, 11):                                                  # очередь k держится за S2, S3 и мост MS предыдущей
        U_ = U_.moved(M, b); nm = lambda x, k=k: x + f'^{k}' if x in new else prev[x] + (f'^{k - 1}' if k > 3 else ''); V_ = Set({nm(n): U_.A[n] for n in new}, {nm(n): U_.T[n] for n in new}, {nm(n): U_.R[n] for n in new}, {nm(n): [nm(t) for t in U_.th[n]] for n in new})
        nn = [n for n in X.n if min(np.linalg.norm(X.A[n] - a) for a in V_.A.values()) < 6]; X = X + V_; res.append(min(x[0] for x in gaps(X, V_.n, nn, 360)))
    say('повторение до десятой поры идёт без столкновений', min(res) > .85, f'очередь от предыдущих отделяет не меньше {min(res):.2f}R; пена для них не строилась')
    print(f'\nИтог: {sum(ok)} OK / {len(ok) - sum(ok)} FAIL'); sys.exit(0 if all(ok) else 1)
