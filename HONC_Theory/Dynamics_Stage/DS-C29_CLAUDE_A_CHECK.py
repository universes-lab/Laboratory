# DS-C29 · Claude_A · одна проверка рекомендации: два целых модуля DS-B17 с общей крайней G8.
# Новых форм нет: второй модуль — тот же DS-B17 после движения, при котором его крайняя G8 переходит сама в себя.
# Запуск: python3 DS-C29_CLAUDE_A_CHECK.py [папка HONC_Theory/Dynamics_Stage]   (numpy, scipy; около 10 с; без аргумента — папка самого скрипта)
import sys, os, json, importlib.util, numpy as np
from scipy.spatial import cKDTree
D = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)); f = lambda n: os.path.join(D, n); v = lambda x: np.array(x, float)
sys.argv = ['', f('DS-B04_loaded_gluon_check.json')]; sys.dont_write_bytecode = True   # сборщик Клода_Б читает DS-B04 при загрузке; следов в папке не оставляем
spec = importlib.util.spec_from_file_location('b17', f('DS-B17_CLAUDE_B_ASSEMBLY.py'))
b17 = importlib.util.module_from_spec(spec); spec.loader.exec_module(b17)
CAGE = [f'G{i}' for i in range(1, 9)]; ok = []
def say(name, cond, text=''): ok.append(bool(cond)); print(('[OK]   ' if cond else '[FAIL] ') + name + (': ' + text if text else ''))
def core(A, X, N=720):                                                   # осевая окружность рогатого тора, радиус R/2
    e = np.cross(X, [.3, .9, .2]); e /= np.linalg.norm(e); t = np.arange(N)*2*np.pi/N
    return A + .5*np.cos(t)[:, None]*e + .5*np.sin(t)[:, None]*np.cross(X, e)
def dist(P, A, X): q = P - A; z = q @ X; return np.hypot(np.sqrt(np.maximum((q*q).sum(-1) - z*z, 0)) - .5, z)
class Module:                                                            # k = 1 — DS-B17, рукав 5 звеньев; k = 2 — рукав 7 звеньев
    def __init__(s, k):
        T, R = b17.build(k); s.n = list(T); s.th = {n: R[n]['threads'] for n in T}
        s.A = {n: v(T[n]['A']) for n in T}; s.X = {n: v(T[n]['T'])/np.linalg.norm(T[n]['T']) for n in T}
        s.P = {n: b17.pts(R[n], 2400) for n in T}; s.C = {n: core(s.A[n], s.X[n]) for n in T}
        g = np.array([s.A[n] for n in CAGE]); s.c = g.mean(0); s.a = np.linalg.svd(g - s.c)[2][2]; s.body = [n for n in s.n if n not in CAGE]
    def moved(s, j):                                                     # поворот на 45°·j вокруг оси G8; при нечётном j ещё отражение в плоскости G8
        a = s.a; w = j*np.pi/4; K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
        M = np.eye(3) + np.sin(w)*K + (1 - np.cos(w))*K@K
        if j % 2: M = M @ (np.eye(3) - 2*np.outer(a, a))
        q = object.__new__(Module); q.__dict__.update(s.__dict__); mv = lambda x: (x - s.c) @ M.T + s.c
        q.A, q.P, q.C = [{n: mv(u[n]) for n in s.n} for u in (s.A, s.P, s.C)]; q.X = {n: M @ s.X[n] for n in s.n}
        q.to = {n: min(CAGE, key=lambda m: np.linalg.norm(q.A[n] - s.A[m])) for n in CAGE}      # куда встал каждый латчер общей G8
        q.err = max(max(np.linalg.norm(q.A[n] - s.A[q.to[n]]), 1 - abs(q.X[n] @ s.X[q.to[n]]), cKDTree(s.P[q.to[n]]).query(q.P[n])[0].max(),
                        9*({q.to[t] for t in s.th[n] if t in CAGE} != {t for t in s.th[q.to[n]] if t in CAGE})) for n in CAGE)
        return q
def gaps(S, Q, pairs):                                                   # наименьшие зазоры: тор–тор, кольцо–чужой тор, кольцо–кольцо без общего каспа
    m = [(99, '')]*3; put = lambda i, d, w: m.__setitem__(i, min(m[i], (float(d), w)))
    for a, b in pairs:
        d = np.linalg.norm(S.A[a] - Q.A[b]); same = S is Q; b_ = b if same else b + "'"
        if d > 6: put(0, d - 2, a + '–' + b_); continue
        if not (same and (b in S.th[a] or a in S.th[b])): put(0, dist(S.C[a], Q.A[b], Q.X[b]).min() - 1, a + '–' + b_)
        if not (same and b in S.th[a]): put(1, dist(S.P[a], Q.A[b], Q.X[b]).min() - .5, 'K_' + a + '–' + b_)
        if not (same and a in S.th[b]): put(1, dist(Q.P[b], S.A[a], S.X[a]).min() - .5, 'K_' + b_ + '–' + a)
        if not (same and set(S.th[a]) & set(S.th[b])): put(2, cKDTree(S.P[a]).query(Q.P[b])[0].min(), 'K_' + a + '–K_' + b_)
    return m
fmt = lambda m: ' | '.join(f'{x[0]:.3f}R {x[1]}' if x[1] else 'далеко' for x in m)
def census(M, js):                                                       # состав сборки: сам модуль и его образы с одной общей G8
    th = dict(M.th)
    for j in js:
        to = M.moved(j).to; r = lambda n: to.get(n, f'{n}@{j}'); th.update({r(n): [r(t) for t in M.th[n]] for n in M.body})
    E = [(o, t) for o, x in th.items() for t in x if t != o]; p = {n: n for n in th}
    def root(x):
        while p[x] != x: x = p[x]
        return x
    for a, b in E: p[root(a)] = root(b)
    comp = len({root(n) for n in p}); cusp = [sum(t == n for x in th.values() for t in x) for n in th]; qs = sum(n.startswith('Qs') for n in th)
    return dict(Q2=len(th) - qs, Qs=qs, проходов=len(E), частей=comp, циклов=len(E) - len(th) + comp, мостов=sum(len(x) == 3 for x in th.values()), каспы_1_2_3_4=[cusp.count(i) for i in (1, 2, 3, 4)])

print('1. Модуль DS-B17'); M = Module(1); J = json.load(open(f('DS-B17_CLAUDE_B_COORDS.json'), encoding='utf-8'))
say('координаты совпали с файлом Клода_Б', max(np.linalg.norm(M.A[n] - v(J['tori'][n]['A'])) for n in M.n) < 1e-12)
c = census(M, []); say('состав', c['Q2'] == 56 and c['циклов'] == 6 and c['мостов'] == 6 and c['частей'] == 1, str(c))
part = lambda n: 'Qs' if n == 'Qs' else {'M': 'мосты', 'A': 'нити', 'B': 'нити', 'U': 'ветви', 'D': 'ветви', 'G': 'G8', 'H': 'G8', 'W': 'W4', 'Z': 'Z2'}[n[0]]; free = {}
for n in M.n: free[part(n)] = free.get(part(n), 0) + 3 - sum(n in x for x in M.th.values())
say('свободных мест в каспах 53', sum(free.values()) == 53, str(free))
R_ = np.linalg.norm(M.c - M.A['Qs']); out = max(np.linalg.norm(M.C[n] - M.c, axis=1).max() + .5 for n in CAGE)
print(f'       центр Qs – центр G8 {R_:.2f}R; между центрами двух G8 {np.linalg.norm(M.c - v(J["guests"]["H"])):.2f}R; наружный поперечник G8 {2*out:.2f}R')

print('2. Второй такой же модуль на общей G8, мост в каждом из семи её свободных каспов (№ — номер латчера в G8)'); res = {}; num = lambda Q: '№' + Q.to['G1'][1:]
for j in range(1, 8):
    Q = M.moved(j); res[j] = gaps(M, Q, [(a, b) for a in M.body for b in M.body]) if j <= 4 else res[8 - j]      # j и 8−j — одна и та же пара модулей
    print(f'       касп {num(Q)} ({45*j}°{", зеркальный модуль" if j % 2 else ""}); каркас G8 переходит в себя, невязка {Q.err:.0e}; зазоры {fmt(res[j]) if j <= 4 else "как при " + str(360 - 45*j) + "°"}')
    if Q.err > 1e-9: ok.append(False)
free_ = [j for j in res if min(x[0] for x in res[j]) > 0]; say('без проникновения', free_ == [3, 4, 5], 'каспы ' + ', '.join(num(M.moved(j)) for j in free_) + '; просторно только в №5')
say('третий такой же рукав сюда не встаёт', not any((b - a) % 8 in free_ for a in free_ for b in free_ if a < b), 'каспы №4, №5 и №6 отстоят друг от друга на 45° и 90°, а при таких углах модули сталкиваются')

print('3. Рекомендуемая пара: касп №5, пол-оборота вокруг оси G8'); c = census(M, [4])
say('состав', c['Q2'] == 104 and c['Qs'] == 2 and c['частей'] == 1 and c['циклов'] == 11 and c['каспы_1_2_3_4'][3] == 0, str(c))
say('формула леммы ГП: 1 − q + Σ(k − 2)', 1 - c['Qs'] + c['мостов'] == c['циклов'], f'1 − {c["Qs"]} + {c["мостов"]} = {c["циклов"]}')
z = M.X['Qs']; n = np.cross(z, M.a); h = 2*abs((M.c - M.A['Qs']) @ n)/np.linalg.norm(n); X0 = np.array([M.A[m] for m in M.n]); size = np.linalg.norm(X0[:, None] - X0[None], axis=-1).max()
say('цепь модулей продолжается без самопересечений', 2*h - size > 2, f'шаг {h:.2f}R, поворот {2*np.degrees(np.arccos(abs(z @ M.a))):.1f}°; модули через один разнесены не меньше чем на {2*h - size:.1f}R между центрами')

print('4. Тот же модуль с рукавом в 7 звеньев (ещё два L1, как в DS-B17)'); L = Module(2)
hh = np.array([L.A[f'H{i}'] for i in range(1, 9)]); ha = np.linalg.svd(hh - hh.mean(0))[2][2]
print(f'       между центрами двух G8 {np.linalg.norm(L.c - hh.mean(0)):.2f}R; наклон одной G8 к другой {np.degrees(np.arccos(abs(L.a @ ha))):.1f}°')
inner = lambda S: gaps(S, S, [(a, b) for i, a in enumerate(S.n) for b in S.n[i+1:]])
i1, i2 = inner(M), inner(L); print('       внутри DS-B17:', fmt(i1)); print('       внутри нового:', fmt(i2)); say('наименьшие зазоры внутри модуля прежние', all(abs(a[0] - b[0]) < 1e-6 for a, b in zip(i1, i2)))
r = {j: gaps(L, L.moved(j), [(a, b) for a in L.body for b in L.body]) for j in (2, 4)}
for j in r: print(f'       соседи под {45*j}°: {fmt(r[j])}')
c = census(L, [2, 4, 6]); say('четыре модуля на одной G8 расходятся', min(x[0] for j in r for x in r[j]) > 1 and c['частей'] == 1 and c['каспы_1_2_3_4'][3] == 0, str(c))
print(f'\nИтого: {sum(ok)} OK / {len(ok) - sum(ok)} FAIL')
