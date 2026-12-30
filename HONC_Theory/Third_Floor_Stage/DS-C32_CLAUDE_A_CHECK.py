# DS-C32 · Claude_A · минимальная проверка внутреннего канала между двумя порами DS-C31. R = 1.
# Новых деталей нет: обычный L1 с хордой 72° к оси и мост DS-T03. Первые 75 латчеров — сборка DS-C31 без изменений.
# Запуск: python3 DS-C32_CLAUDE_A_CHECK.py [папка HONC_Theory/Third_Floor_Stage] [DS-C32_CLAUDE_A_COORDS.json]   (numpy, scipy; без аргументов — папка скрипта)
# Кольца, торы, зазоры и адреса считают функции DS-C31_CLAUDE_A_CHECK.py из той же папки.
import sys, os, json, itertools, importlib.util, numpy as np
from collections import deque
from scipy.spatial import cKDTree, HalfspaceIntersection, ConvexHull
sys.dont_write_bytecode = True; here = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1] if len(sys.argv) > 1 else here
sp = importlib.util.spec_from_file_location('c31', os.path.join(D, 'DS-C31_CLAUDE_A_CHECK.py')); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
J1 = json.load(open(os.path.join(D, 'DS-C31_CLAUDE_A_COORDS.json'), encoding='utf-8')); v, unit, pr, say, ok = K.v, K.unit, K.pr, K.say, K.ok; NEW = ['V1', 'V2', 'V3', 'V4', 'MV']; way_ = lambda q: ' – '.join(pr(n) for n in q)
line = lambda y, h=.004: np.vstack([a + (b - a)*np.linspace(0, 1, int(np.ceil(np.linalg.norm(b - a)/h)) + 1)[:, None] for a, b in zip(y, y[1:])])
low = lambda f, y: f(line(y)).min() - .002 - .0012                          # строгая нижняя оценка: шаг по пути 0,004R и шаг точек кольца 0,0022R уже вычтены
def crossings(y, loop, apex):                                               # сколько раз ломаная y пересекает плёнку, натянутую на контур
    n = 0
    for a, b in zip(loop, np.roll(loop, -1, 0)):
        for x, z in zip(y, y[1:]):
            u = z - x; q = np.cross(u, b - apex); det = q @ (a - apex); s = ((x - apex) @ q)/det; g = np.cross(x - apex, a - apex); t = (u @ g)/det; w = ((b - apex) @ g)/det; n += int(s >= 0 and t >= 0 and s + t <= 1 and 0 <= w < 1)
    return n
def above(f, loop, apex, h=.01):                                            # оценка просвета сверху: любой путь сквозь контур пересекает эту плёнку
    m = 0
    for a, b in zip(loop, np.roll(loop, -1, 0)):
        k = int(np.ceil(max(np.linalg.norm(a - apex), np.linalg.norm(b - apex), np.linalg.norm(a - b))/h)); i, j = np.meshgrid(np.arange(k + 1)/k, np.arange(k + 1)/k, indexing='ij'); q = i + j <= 1 + 1e-9
        m = max(m, f(a*i[q][:, None] + b*j[q][:, None] + apex*(1 - i - j)[q][:, None]).max())
    return m + .6*h

# ---------- пена: ячейки, грани, пояса и окна ----------
class Foam:
    def __init__(s, F, X):
        s.F, s.X, s.O = F, X, v(F['box_center']); q = v(F['sites']); s.w = q[:, 3]; s.s = q[:, :3] - s.O; s.L = F['box_side']; s.occ = F['occupied']; s.no = len(s.occ); s.n = len(q)
        sh = v(list(itertools.product((-1, 0, 1), repeat=3)))*s.L; s.im = (s.s[None] + sh[:, None]).reshape(-1, 3); s.iw = np.tile(s.w, 27); s.ii = np.tile(np.arange(s.n), 27); tree = cKDTree(s.im); s.f, vol = [], []
        for i in range(s.n):                                                # выпуклая ячейка — пересечение полупространств соседей
            nb = v([j for j in tree.query_ball_point(s.s[i], 6.2) if np.linalg.norm(s.im[j] - s.s[i]) > 1e-9]).astype(int); E = s.im[nb] - s.s[i]; l = np.linalg.norm(E, axis=1); h = (l*l + s.w[i] - s.iw[nb])/(2*l); U = E/l[:, None]
            V = HalfspaceIntersection(np.c_[U, -h], np.zeros(3)).intersections; V = V[np.unique((np.linalg.norm(V[:, None] - V[None], axis=2) < 1e-6).argmax(1))]; on = np.abs(V @ U.T - h) < 1e-8; fc = []; q = 0.
            for k in np.where(on.sum(0) > 2)[0]:
                p = V[on[:, k]]; p0 = p.mean(0); e1 = unit(np.cross(U[k], [.31, .52, .79])); e2 = np.cross(U[k], e1); p = p[np.argsort(np.arctan2((p - p0) @ e2, (p - p0) @ e1))]; a = np.cross(p - p0, np.roll(p, -1, 0) - p0).sum(0) @ U[k]/2
                if a > 1e-9: fc.append((s.ii[nb[k]], a, h[k], U[k], p, set(np.where(on[:, k])[0]), nb[k])); q += a*h[k]/3
            s.f.append(fc); vol.append(q)
        s.vol = v(vol); s.lab = lambda j: s.occ[j] if j < s.no else ''
        s.R = {n: K.ring(X.R[n], 7200) for n in X.n}
    def hollow(s, i, G):                                                    # «без адреса» ещё не значит «пусто» (DS-B19): запас ячейки до торов, колец и гостей всей сборки, считая рукава и G8
        n = v([x[3] for x in s.f[i]]); h = v([x[2] for x in s.f[i]]); o = s.O + s.s[i]; near = [m for m in s.X.n if np.linalg.norm(s.X.A[m] - o) < 4.6]; far = lambda c, r: ((c - o) @ n.T - h - r).max()       # отделяет плоскость одной из граней
        return min([9.] + [far(s.X.A[m], .5 + .5*np.sqrt(np.maximum(0, 1 - (n @ s.X.T[m])**2))) for m in near] + [((s.R[m] - o) @ n.T - h).max(1).min() - 5e-4 for m in near] + [far(g, 1.) for g in G])
    def rooms(s, i, wall=()):                                               # окна: группы граней с соседями без адреса, сцепленные рёбрами; два окна — значит, между ними пояс
        ix = [a for a, x in enumerate(s.f[i]) if x[0] >= s.no and x[0] not in wall]; out = []
        while ix:
            g = [ix.pop()]
            for a in g:
                for b in [b for b in ix if len(s.f[i][a][5] & s.f[i][b][5]) > 1]: g.append(b); ix.remove(b)
            out.append(g)
        return out
    def belt(s, i, con):                                                    # грани с ячейками контура идут кольцом: соседние по контуру имеют общее ребро
        lab = [s.lab(x[0]) for x in s.f[i]]; k = [lab.index(n) if n in lab else -1 for n in con]; return min(k) >= 0 and all(len(s.f[i][a][5] & s.f[i][b][5]) > 1 for a, b in zip(k, k[1:] + k[:1]))
    def area(s, i, j): return sum(x[1] for x in s.f[i] if x[0] == j)
    def along(s, y, keep):                                                  # через какие ячейки идёт путь и какой у него запас до всех прочих
        P = line(y) - s.O; k = np.linalg.norm(s.im, axis=1) < 11; q = ((P[:, None] - s.im[k][None])**2).sum(2) - s.iw[k]; o = s.ii[k][q.argmin(1)]; seq = [int(x) for x, _ in itertools.groupby(o)]; m = np.isin(s.ii[k], keep); return seq, (q[:, ~m].min(1) - q[:, m].min(1)).min()
    def sound(s):                                                           # объёмы равны; занятые сайты на своих каспах с нулевым весом; торы и кольца не выходят из разрешённых ячеек
        a = max(np.linalg.norm(s.s[i] + s.O - s.X.A[n]) for i, n in enumerate(s.occ)); t = min(x[2] - .5 - .5*np.sqrt(max(0, 1 - (x[3] @ s.X.T[n])**2)) for i, n in enumerate(s.occ) for x in s.f[i] if x[0] >= s.no); r = 9.
        for i, n in enumerate(s.occ):
            p = K.ring(s.X.R[n], 7200) - s.O; al = [s.occ.index(x) for x in s.X.th[n]] or [i]; k = np.linalg.norm(s.im, axis=1) < 14; q = ((p[:, None] - s.im[k][None])**2).sum(2) - s.iw[k]; o = np.isin(np.where(k)[0], [j + 13*s.n for j in al]); r = min(r, (q[:, ~o].min(1) - q[:, o].min(1)).min())
        z = s.vol; return np.ptp(z) < 1e-6 and abs(z.sum() - s.L**3) < 1e-6 and abs(z.mean() - J1['foam']['cell_volume']) < 1e-6 and a < 1e-12 and np.abs(s.w[:s.no]).max() == 0 and t > 0 and r > 0, f'{s.n} × {z.mean():.6f}R³, разброс {np.ptp(z):.0e}R³, занятых {s.no}; торам до ячеек без адреса остаётся {t:.3f}R, кольцам до чужих {r:.2f}R²'
    def share(s, i): return sum(x[1] for x in s.f[i] if x[0] < s.no)/sum(x[1] for x in s.f[i])

if __name__ == '__main__':
    J = json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, 'DS-C32_CLAUDE_A_COORDS.json'), encoding='utf-8')); B = K.load(J1); X = K.load(J); way = v(J['way']); C1, CX, C2 = [z['contour'] for z in J['pores']]; mid = v(J['pores'][1]['site']); G = v(list(J['guests'].values()))
    print('1. Детали и координаты')
    say('первые 75 латчеров взяты из DS-C31 без изменений', X.n[:75] == B.n and all((X.A[n] == B.A[n]).all() and (X.T[n] == B.T[n]).all() and X.th[n] == B.th[n] and K.same(X.R[n], B.R[n]) < 1e-12 for n in B.n) and sorted(X.n[75:]) == sorted(NEW), 'всего 80, новые: ' + ', '.join(NEW))
    q = ['P1', 'V1', 'V2', 'V3', 'V4', 'S1']; A, T = X.A['P1'], X.T['P1']; e = 0.; own = ['V1', 'V2', 'MV', 'V3', 'V4']; J_ = []; ends = [(A, T)]
    for i, (n, o) in enumerate(zip(q[1:], own)):                            # каждое звено строится заново: обычный L1 под 72° к оси или мост
        u = unit(X.A[n] - A); e = max(e, abs(abs(T @ u) - (K.c72 if o != 'MV' else .5)))
        if o == 'MV': m, t, r = K.bridge(A, T, A + K.c*u); e = max(e, np.linalg.norm(m - X.A['MV']), 1 - abs(t @ X.T['MV'])); A, T = A + K.c*u, T - 2*(T @ u)*u
        else:
            z = K.l1(A, T, u)
            if z is None: say(f'звено {o} — обычный L1 под 72° к оси', False); sys.exit(1)
            A, T, r = z
        e = max(e, np.linalg.norm(A - X.A[n]), 1 - abs(T @ X.T[n]), K.same(r, X.R[o]), 9.*(sorted(X.th[o]) != sorted(([o] if o == 'MV' else []) + [q[i], n]))); ends.append((A, T))
    for a, t in ends[:-1]: J_.append(np.r_[np.cross(t, A - a), np.cross(np.cross(t, T), X.T['S1'])])     # как конец цепочки отзывается на поворот каждого звена
    sv = np.linalg.svd(v(J_).T)[1]
    say('арка V1–V4 с мостом MV замыкается между P1 и S1', e < 1e-12, f'четыре обычных L1 с хордой {K.d:.5f}R под 72° и один мост с хордой {K.c:.5f}R; невязка {e:.0e}R')
    say('у такой арки остаётся одна свободная настройка', sv[-1] < 1e-9 < 1e-2 < sv[-2] and abs(X.A['V4'][0] - 1.65) < 1e-12, f'пять поворотов, независимых условий четыре (сингулярные числа {sv[-2]:.2f} и {sv[-1]:.0e}); взято положение x(V4) = 1,65R')

    print('2. Кольца, циклы, стыки'); P = {n: K.ring(X.R[n], 21600) for n in X.n}; got = {n: [r for r in X.n if np.linalg.norm(P[r] - X.A[n], axis=1).min() < 2e-4] for n in X.n}; cnt = [sum(len(x) == i for x in got.values()) for i in range(1, 5)]
    say('состав каспов по геометрии совпал с таблицей, четвёртого кольца нет', all(sorted(got[n]) == sorted(r for r in X.n if n in X.th[r]) == sorted(J['cusps'][n]) for n in X.n) and cnt[3] == 0, f'каспы с 1 / 2 / 3 / 4 кольцами: {cnt[0]} / {cnt[1]} / {cnt[2]} / {cnt[3]}; в P1 и S1 теперь по три кольца')
    g = [K.graph(B), K.graph(X), K.graph(X, ('MV',))]; say('арка добавляет ровно один цикл', [x[3] for x in g] == [10, 11, 10] and g[1][2] == 1, f'циклов было {g[0][3]}, стало {g[1][3]}; без моста MV снова {g[2][3]}')
    t0, t1 = K.touch(B), K.touch(X); nt = [x for x in t1 if x not in t0]; gb = min(K.dist(K.core(X.A[a], X.T[a], 7200), X.A[b], X.T[b]).min() - 1 for a, b in itertools.combinations(X.th['MV'], 2))
    say('новых касаний 2D–2D четыре, по одному на обычный L1', len(t0) == 60 and len(nt) == 4 and gb > .029, f'всего {len(t1)}; новые: ' + ', '.join(pr(f'{a}|{b}') for a, b in nt) + f'; у моста MV касаний нет, зазоры {gb:.3f}R')
    m = K.gaps(X, NEW, B.n); own = K.gaps(X, NEW, NEW); gu = min(min(K.dist(x, X.A[n], X.T[n]).min() - .5, np.linalg.norm(P[n] - x, axis=1).min()) - 1 for x in G for n in NEW)
    say('новые латчеры не задевают ни прежних, ни друг друга', min(x[0] for x in m) > .65 and min(x[0] for x in own) > .029, 'теснее всего к прежним: ' + K.show(m) + f'; между собой теснее всего пара моста {pr(own[0][1])}; гости G8 дальше {int(gu)}R')
    t, w = K.address(X); w_ = [x for x in w if x[1][2:] in NEW]; say('80 адресов: каждый тор в своей клетке, каждое кольцо только в клетках своих каспов', t > -1e-9 and w[0][0] > 0, f'рабочий фильтр DS-C30 и DS-C31; запас новых колец не меньше {w_[0][0]:.1f}R²')

    print('3. Неизменная сборка DS-C31'); f1, fx = K.free(B, 2880), K.free(X, 2880); U = Foam(J1['foam'], B); a, b = J1['foam']['pore_cells']; emp = lambda i: {x[0] for x in U.f[i] if x[0] >= U.no}
    two = [i for i in range(U.no, U.n) if len(U.rooms(i)) != 1]; full = {i for i in range(U.no, U.n) if U.hollow(i, G) <= 0}; tw_ = [i for i in range(U.no, U.n) if i not in full and len(U.rooms(i, full)) != 1]
    say('в опубликованной пене опоясаны только сами поры', two == [a, b] == tw_, f'ячеек без адреса {U.n - U.no}: два окна у {len(two)}, у остальных {U.n - U.no - len(two)} окно одно; то же, если считать стенками и {len(full)} ячейки, задетые рукавами и G8 (без периодических образов)')
    dist = {a: 0}; back = {a: []}; dq = deque([a])                          # кратчайшие цепочки соседних ячеек без адреса
    while dq:
        i = dq.popleft()
        for j in emp(i):
            if j not in dist: dist[j] = dist[i] + 1; back[j] = [i]; dq.append(j)
            elif dist[j] == dist[i] + 1: back[j].append(i)
    ch = [[a, i, j, b] for j in back[b] for i in back[j]]; hq = min(U.hollow(i, G) for q in ch for i in q); say('общей грани и общего пустого соседа у пор 21 и 22 там нет', b not in emp(a) and not emp(a) & emp(b) and dist[b] == 3 and hq > 0, 'кратчайшие цепочки: ' + '; '.join('–'.join(map(str, q)) + ' (грани ' + ' / '.join(f'{U.area(x, y):.2f}' for x, y in zip(q, q[1:])) + 'R²)' for q in ch) + f'; все эти ячейки пусты, до торов, колец и гостей всей сборки не меньше {hq:.3f}R')
    N = Foam(J['foam_control'], B); n0, n2, nx = J['foam_control']['pore_cells']; r = N.sound(); say('другая пена на тех же координатах, центр средней ячейки задан', r[0] and np.linalg.norm(N.s[nx] + N.O - mid) < 1e-12, r[1])
    seq, mg = N.along(way, [n0, nx, n2]); lw = low(f1, way); hq = min(N.hollow(i, G) for i in (n0, nx, n2)); say('   в ней общий пустой сосед есть, и шар R проходит из поры в пору', seq == [n0, nx, n2] and lw > 1 and mg > 0 and hq > 0, f'все три ячейки пусты с запасом {hq:.3f}R; центр шара не выходит из трёх ячеек; радиус по всему пути не меньше {lw:.3f}R; общие грани {N.area(n0, nx):.2f} и {N.area(nx, n2):.2f}R²')
    rm = N.rooms(nx); say('   но средняя ячейка не опоясана', len(rm) == 1 and [i for i in range(N.no, N.n) if len(N.rooms(i)) != 1] == sorted([n0, n2]), f'окно у неё одно, {sum(N.f[nx][k][1] for k in rm[0]):.1f}R²: вход, выход и наружное пространство не разделены; занято {100*N.share(nx):.0f}% поверхности: ' + ', '.join(f'{pr(N.lab(x[0]))} {x[1]:.2f}' for x in sorted(N.f[nx], key=lambda x: -x[1]) if x[0] < N.no) + 'R²')
    far = min((np.linalg.norm(B.A[n] - mid), n) for n in B.n if B.A[n][0] > 2.05); mx = max(np.linalg.norm(q.im[x[6]] - q.s[i]) for q in (U, N) for i in range(q.n) for x in q.f[i]); d_ = np.linalg.norm(B.A['P1'] - B.A['S1'])
    say('   замкнуть пояс нечем', d_ > mx and far[0] > 5, f'крайние P1 и S1 разделяют {d_:.2f}R, а общую грань в этих пенах имеют ячейки не дальше {mx:.2f}R; снаружи от прохода ближайший адрес {pr(far[1])}, до него {far[0]:.1f}R')
    t = np.arange(24)*np.pi/12; t, y = [k.ravel() for k in np.meshgrid(t, t)]; body = lambda X, n: X.A[n] + np.outer((.5 + .5*np.cos(y))*np.cos(t), unit(np.cross(X.T[n], [.3, .9, .2]))) + np.outer((.5 + .5*np.cos(y))*np.sin(t), np.cross(X.T[n], unit(np.cross(X.T[n], [.3, .9, .2])))) + np.outer(.5*np.sin(y), X.T[n])
    hull = lambda X, q: ConvexHull(np.vstack([body(X, n) for n in q])).equations; deep = lambda H: -(line(way, .02) @ H[:, :3].T + H[:, 3]).max(1); fr = list(dict.fromkeys(C1 + C2 + ['MP', 'MS'])); h1, h2 = deep(hull(B, fr)), deep(hull(X, fr + NEW))
    say('   выпуклая оболочка рамки ответа не даёт', h1.min() > 0 and (h1 < 1).any(), f'оболочка {len(fr)} торов обеих пор: центр шара внутри неё на всём пути (глубина от {h1.min():.2f}R), а целый шар R лишь на {100*(h1 > 1).mean():.0f}% пути; поэтому за границу она не взята')

    print('4. Пена с аркой'); W = Foam(J['foam'], X); p1, p2, px = J['foam']['pore_cells']; r = W.sound(); say('объёмы равны, занятые ячейки на своих каспах, торы и кольца в разрешённых ячейках', r[0], r[1])
    near = {n for n in X.n if min(np.linalg.norm(X.A[n] - v(z['site'])) for z in J['pores']) < 5}; say('учтены все адреса ближе 5R к центрам трёх ячеек', near <= set(W.occ), f'их {len(near)}'); s0 = v(J1['foam']['sites'])
    say('центры двух прежних пор те же, что в DS-C31', np.abs(W.s[[p1, p2]] + W.O - s0[[a, b], :3]).max() < 1e-12)

    print('5. Канал: три опоясанные ячейки'); names = ['пора 1', 'средняя пора', 'пора 2']; ids = [p1, px, p2]; two = [i for i in range(W.no, W.n) if len(W.rooms(i)) != 1]
    say('опоясаны ровно три ячейки', sorted(two) == sorted(ids), f'из {W.n - W.no} без адреса; у каждой два отдельных окна'); door = {}
    for i, n, z in zip(ids, names, J['pores']):
        rm = W.rooms(i); f = W.f[i]; hq = W.hollow(i, G); door[i] = [{f[k][0] for k in q} for q in rm]
        say(f'   {n}: целая ячейка {W.vol[i]:.4f}R³, пояс замкнут', W.belt(i, z['contour']) and hq > 0, way_(z['contour'] + z['contour'][:1]) + '; площади ' + ', '.join(f'{pr(W.lab(x[0]))} {x[1]:.2f}' for x in sorted(f, key=lambda x: -x[1]) if x[0] < W.no) + f'R²; занято {100*W.share(i):.0f}%; окна ' + ' и '.join(f'{sum(f[k][1] for k in q):.2f}' for q in rm) + f'R²; пуста, до всех 80 латчеров и гостей не меньше {hq:.3f}R')
    s1, s2 = W.area(p1, px), W.area(px, p2); say('соседние ячейки канала имеют общие грани', s1 > .1 and s2 > .1, f'пора 1 – средняя {s1:.2f}R², средняя – пора 2 {s2:.2f}R²')
    say('в средней поре вход и выход лежат в разных окнах', any(p1 in q and p2 not in q for q in door[px]) and any(p2 in q and p1 not in q for q in door[px]), 'их разделяет пояс нового контура')
    seq, mg = W.along(way, ids); lw = low(fx, way); say('центр шара R проходит канал, не выходя из трёх ячеек', seq == ids and mg > 0 and lw > 1 and np.linalg.norm(way[0] - W.s[p1] - W.O) < 1e-9 and np.linalg.norm(way[-1] - W.s[p2] - W.O) < 1e-9, f'длина пути {np.linalg.norm(np.diff(way, axis=0), axis=1).sum():.2f}R, самое узкое место не меньше {lw:.3f}R; запас до других ячеек {mg:.2f}R²')
    Z = line(way) - W.O; dd = lambda i: ((Z - W.s[i])**2).sum(1) - W.w[i]; k1 = np.where(np.diff(np.sign(dd(p1) - dd(px))))[0][0]; k2 = np.where(np.diff(np.sign(dd(px) - dd(p2))))[0][-1]; say('   общие грани он пересекает там, где просторнее R', fx(Z[[k1, k2]] + W.O).min() > 1, f'свободный радиус в этих точках {fx(Z[[k1]] + W.O)[0]:.2f} и {fx(Z[[k2]] + W.O)[0]:.2f}R')

    print('6. Сечения и выходы'); lx = K.name(X, CX); apex = v(J['pores'][1]['apex']); up = above(fx, lx, apex); H = ConvexHull(np.vstack([lx, apex])).equations; end = lambda x: (H[:, :3] @ x + H[:, 3]).max() > .5
    say('просвет нового контура', crossings(way, lx, apex) % 2 == 1 and lw < up and end(way[0]) and end(way[-1]), f'от {lw:.3f} до {up:.3f}R; у контуров двух пор он прежний, от 1.100 до 1.118R (DS-C31)')
    say('с аркой шар R целиком внутри оболочки рамки на всём пути', h2.min() > 1.1, f'оболочка {len(fr) + 5} торов, глубина центра от {h2.min():.2f}R'); al = np.vstack([v(list(X.A.values())), G])
    for z in J['exits']:
        y = v(z['path']); u = unit(y[-1] - y[-2]); lo = low(fx, y); gg = np.linalg.norm(line(y)[:, None] - G, axis=2).min() - 1; say(f'   выход: {z["name"]}', lo > 1 and gg > 1 and ((al - y[-1]) @ u).max() < -2.2, f'шар {lo:.2f}R уходит за пределы всей сборки')
    print(f'\nИтог: {sum(ok)} OK / {len(ok) - sum(ok)} FAIL'); sys.exit(0 if all(ok) else 1)
