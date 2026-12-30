# DS-C33 · Claude_A · минимальная проверка первого узла разветвления: у средней ячейки канала DS-C32 три отдельных окна, за каждым своё плечо. R = 1.
# Новых деталей нет: обычный L1 с хордой 72° к оси, короткий L1 с хордой 35° (U1a из рукава DS-B17) и мост DS-T03. Первые 80 латчеров — сборка DS-C32 без изменений.
# Запуск: python3 DS-C33_CLAUDE_A_CHECK.py [папка HONC_Theory/Third_Floor_Stage] [DS-C33_CLAUDE_A_COORDS.json]   (numpy, scipy; без аргументов — папка скрипта)
# Торы, кольца, зазоры, адреса, ячейки и окна считают функции DS-C31_CLAUDE_A_CHECK.py и DS-C32_CLAUDE_A_CHECK.py из той же папки.
import sys, os, json, itertools, importlib.util, numpy as np
sys.dont_write_bytecode = True; here = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1] if len(sys.argv) > 1 else here
sp = importlib.util.spec_from_file_location('c32', os.path.join(D, 'DS-C32_CLAUDE_A_CHECK.py')); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M); K = M.K; v, unit, pr, say, ok, low = K.v, K.unit, K.pr, K.say, K.ok, M.low
J0 = json.load(open(os.path.join(D, 'DS-C32_CLAUDE_A_COORDS.json'), encoding='utf-8')); NEW = ['W1', 'W2', 'W3', 'W4', 'W5', 'MW']; way_ = lambda q: ' – '.join(pr(n) for n in q)
SH = {a: (K.J0['rings'][n]['p'], K.J0['rings'][n]['q']) for a, n in ((72, 'B1'), (35, 'U1a'))}                   # две готовые формы кольца обычного L1

def l1(A, T, u, a):                                                         # обычный L1: из каспа A по единичному u под углом a к оси; второй касп, его ось и кольцо
    p, q = SH[a]; c = abs(T @ u); s = np.sqrt(1 - c*c); d = 1 + s; w = unit(T - (T @ u)*u); y = d/2*q*q*c/(s*p*p); m = A + d/2*u
    for W in (w, -w):
        C = m - y*W; t = np.arctan2((A - C) @ W/q, (A - C) @ u/p)
        if abs(abs(unit(-p*np.sin(t)*u + q*np.cos(t)*W) @ T) - 1) < 1e-9: return A + d*u, T - 2*(T @ u)*u, dict(kind='ellipse', C=C, u=u, W=W, p=p, q=q)
def rebuild(X, cusps, links, own, bridge, end):                             # арка звено за звеном: links — углы хорд (0 — мост); расхождение с файлом и число независимых условий на повороты звеньев
    A, T = X.A[cusps[0]], X.T[cusps[0]]; e = 0.; hist = [(A, T)]
    for i, (n, a, o) in enumerate(zip(cusps[1:], links, own)):
        u = unit(X.A[n] - A); e = max(e, abs(abs(T @ u) - (np.cos(np.radians(a)) if a else .5)))
        if a: z = l1(A, T, u, a)
        else: m, t, r = K.bridge(A, T, A + K.c*u); e = max(e, np.linalg.norm(m - X.A[bridge]), 1 - abs(t @ X.T[bridge])); z = (A + K.c*u, T - 2*(T @ u)*u, r)
        if z is None: return 9., None
        A, T, r = z; e = max(e, np.linalg.norm(A - X.A[n]), 1 - abs(T @ X.T[n]), K.same(r, X.R[o]), 9.*(sorted(X.th[o]) != sorted(([] if a else [o]) + [cusps[i], n]))); hist.append((A, T))
    J_ = [np.r_[np.cross(t, A - a), np.cross(np.cross(t, T), X.T[end])] for a, t in hist[:-1]]; return e, np.linalg.svd(v(J_).T)[1]
def rim(F, i, g):                                                           # край окна: занятые соседи по порядку вокруг группы граней g
    f = F.f[i]; E = [(k, f[a][5] & f[k][5]) for a in g for k in range(len(f)) if k not in g and len(f[a][5] & f[k][5]) > 1]; k, e = E.pop(); a, b = tuple(e)[:2]; out = [k]
    while E:
        j = next((n for n, (_, x) in enumerate(E) if b in x), None)
        if j is None: break
        k, x = E.pop(j); b = next(t for t in x if t != b); out.append(k)
    q = [k for k, z in zip(out, [None] + out) if k != z]; q = q[:-1] if len(q) > 1 and q[0] == q[-1] else q; return [F.lab(f[k][0]) for k in q], b == a and not E
def cell(F, i, G):                                                          # окна ячейки: соседи без адреса, площадь, край; занятая доля; запас пустоты до всех деталей и гостей
    return [({F.f[i][k][0] for k in g}, sum(F.f[i][k][1] for k in g), *rim(F, i, g)) for g in F.rooms(i)], F.share(i), F.hollow(i, G)
def turn(q, order):                                                         # идут ли адреса q по контуру order в том же круговом порядке, в ту или другую сторону
    for o in (order, order[::-1]):
        k = [o.index(n) for n in q] if all(n in o for n in q) else []
        if k and sum(b < a for a, b in zip(k, k[1:] + k[:1])) == 1: return True
    return False
def loose(X, q): return [f'{a}–{b}' for a, b in zip(q, q[1:] + q[:1]) if a != b and not any(a in t and b in t for t in X.th.values())]     # стыки пояса, где у соседних адресов нет общего кольца
def face(F, i, j): return next(x for x in F.f[i] if x[0] == j)
def cut(F, i, j, y):                                                        # точка, где ломаная y выходит из ячейки i через общую грань с j
    x = face(F, i, j); g = (y - F.O - F.s[i]) @ x[3] - x[2]; k = next(n for n in range(len(y) - 1) if g[n] <= 0 < g[n + 1]); return y[k] + (y[k + 1] - y[k])*g[k]/(g[k] - g[k + 1])
def far(y, L=60.): u = unit(y[-1] - y[-2]); return np.vstack([y, y[-1] + L*u])
def loop2(a, b):                                                            # замкнутый маршрут: из узла через одно плечо, далеко снаружи и назад через другое
    a, b = far(a), far(b); t = np.linspace(0, 1, 26)[1:-1, None]; m = (1 - t)*a[-1] + t*b[-1]; m = m/np.linalg.norm(m, axis=1)[:, None]*70; return np.vstack([a, m, b[::-1]])

if __name__ == '__main__':
    J = json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, 'DS-C33_CLAUDE_A_COORDS.json'), encoding='utf-8')); B, X = K.load(J0), K.load(J); G = v(list(J['guests'].values())); way = v(J['way']); arm = v(J['branch']); Z = {z['name']: z for z in J['pores']}; names = ['пора 1', 'узел', 'пора 2', 'третье плечо']
    s1, s0, s2, s3 = [v(Z[n]['site']) for n in names]; CA, CB, CC = [J['contours'][k] for k in ('к поре 1', 'к поре 2', 'к третьему плечу')]
    print('1. Детали и координаты')
    say('первые 80 латчеров взяты из DS-C32 без изменений', X.n[:80] == B.n and all((X.A[n] == B.A[n]).all() and (X.T[n] == B.T[n]).all() and X.th[n] == B.th[n] and K.same(X.R[n], B.R[n]) < 1e-12 for n in B.n) and sorted(X.n[80:]) == sorted(NEW), 'всего 86, новые: ' + ', '.join(NEW))
    e, sv = rebuild(X, ['S2', 'W1', 'W2', 'W3', 'W4', 'W5', 'E1'], [35, 72, 35, 72, 72, 0], ['W1', 'W2', 'W3', 'W4', 'W5', 'MW'], 'MW', 'E1')
    say('арка W1–W5 с мостом MW замыкается между S2 и E1', e < 1e-12, f'три обычных L1 с хордой {K.d:.5f}R под 72°, два коротких с хордой {1 + np.sin(np.radians(35)):.5f}R под 35° и мост с хордой {K.c:.5f}R; невязка {e:.0e}R')
    say('у неё одна свободная настройка', sv[-1] < 1e-9 < 1e-2 < sv[-2] and abs(X.A['W3'][0] - 4.2) < 1e-12, f'шесть поворотов, независимых условий пять (сингулярные числа {sv[-2]:.2f} и {sv[-1]:.0e}); взято положение x(W3) = 4,20R')

    print('2. Кольца, циклы, стыки'); P = {n: K.ring(X.R[n], 21600) for n in X.n}; got = {n: [r for r in X.n if np.linalg.norm(P[r] - X.A[n], axis=1).min() < 2e-4] for n in X.n}; cnt = [sum(len(x) == i for x in got.values()) for i in range(1, 5)]
    say('состав каспов по геометрии совпал с таблицей, четвёртого кольца нет', all(sorted(got[n]) == sorted(r for r in X.n if n in X.th[r]) == sorted(J['cusps'][n]) for n in X.n) and cnt[3] == 0 and [len(got[n]) for n in ('S1', 'P1', 'P2', 'S2', 'E1')] == [3]*5 and [len(got[n]) for n in ('V1', 'V2', 'V3', 'V4')] == [2]*4, f'каспы с 1 / 2 / 3 / 4 кольцами: {cnt[0]} / {cnt[1]} / {cnt[2]} / {cnt[3]}; третьими стали места в S2 и E1; у V1–V4 по одному месту свободно')
    g = [K.graph(B), K.graph(X), K.graph(X, ('MW',))]; say('арка добавляет ровно один цикл', [x[3] for x in g] == [11, 12, 11] and g[1][2] == 1, f'циклов было {g[0][3]}, стало {g[1][3]}; без моста MW снова {g[2][3]}')
    arcs = [['S1', 'MP', 'P2'], ['S1', 'V4', 'V3', 'V2', 'V1', 'P1', 'P2'], ['S1', 'S2', 'W1', 'W2', 'W3', 'W4', 'W5', 'E1', 'P2']]; lk = lambda q: [[r for r in X.n if a in X.th[r] and b in X.th[r]] for a, b in zip(q, q[1:])]; al_ = [lk(q) for q in arcs]
    say('S1 и P2 — две тройные точки, между ними три дуги', all(all(x) for q in al_ for x in q) and all(sorted(q[k][0] for q in al_) == sorted(J['cusps'][n]) for k, n in ((0, 'S1'), (-1, 'P2'))) and [set(CA), set(CB), set(CC)] == [set(arcs[a]) | set(arcs[b]) for a, b in ((0, 1), (0, 2), (1, 2))], 'через ' + ', через '.join(way_(q[1:-1]) for q in arcs) + '; каждое из трёх колец в S1 и в P2 уходит в свою дугу; пары дуг дают три контура')
    t0, t1 = K.touch(B), K.touch(X); nt = [x for x in t1 if x not in t0]; gb = min(K.dist(K.core(X.A[a], X.T[a], 7200), X.A[b], X.T[b]).min() - 1 for a, b in itertools.combinations(X.th['MW'], 2))
    say('новых касаний 2D–2D пять, по одному на обычный L1', len(t0) == 64 and len(nt) == 5 and gb > .029, f'всего {len(t1)}; новые: ' + ', '.join(pr(f'{a}|{b}') for a, b in nt) + f'; у моста MW касаний нет, зазоры {gb:.3f}R')
    m = K.gaps(X, NEW, B.n); own = K.gaps(X, NEW, NEW); near = lambda a, b: a != b and np.linalg.norm(X.A[a] - X.A[b]) < 5 and not any(a in t and b in t for t in X.th.values()); tt = min((K.dist(K.core(X.A[a], X.T[a], 1440), X.A[b], X.T[b]).min() - 1, f'{a}–{b}') for a in NEW for b in X.n if near(a, b)); gu = min(min(K.dist(x, X.A[n], X.T[n]).min() - .5, np.linalg.norm(P[n] - x, axis=1).min()) - 1 for x in G for n in NEW)
    say('новые латчеры не задевают ни прежних, ни друг друга', tt[0] > .2 and min(x[0] for x in m[1:] + own[1:]) > .35, f'между торами, не связанными одним кольцом, {tt[0]:.3f}R {pr(tt[1])}; дальше ' + K.show([(9., '')] + m[1:]) + f'; гости G8 дальше {int(gu)}R')
    t, w = K.address(X); w_ = [x for x in w if x[1][2:] in NEW]; z_ = [x for x in w if x[2] in NEW]; say('86 адресов: каждый тор в своей клетке, каждое кольцо только в клетках своих каспов', t > -1e-9 and w[0][0] > 0, f'рабочий фильтр DS-C30 – DS-C32; запас новых колец не меньше {w_[0][0]:.2f}R², прежних до новых клеток {min(x[0] for x in z_) if z_ else 9:.2f}R²')

    print('3. A: канал DS-C32 и его боковые выходы'); U = M.Foam(J0['foam'], B); f0, f1 = K.free(B, 2880), K.free(X, 2880); a1, a2, a0 = J0['foam']['pore_cells']; w0, sh0, _ = cell(U, a0, G); big = next(q for q in w0 if a2 in q[0]); c77 = cell(U, 77, G); c166 = cell(U, 166, G)
    p27 = cut(U, a0, a2, way[np.linalg.norm(way - s0, axis=1).argmin():]); best = lambda i, j: (lambda q: q[f0(q).argmax()])(np.vstack([t[0]*(1 - x - y) + t[1]*x + t[2]*y for q in [face(U, i, j)[4] + U.O + U.s[i]] for t in [(q[0], q[k], q[k + 1]) for k in range(1, len(q) - 1)] for x in np.arange(21)/20 for y in np.arange(21)/20 if x + y <= 1 + 1e-9]))
    b77 = best(a0, 77); l77 = low(f0, np.vstack([s0, b77, U.s[77] + U.O])); say('в пене DS-C32 у средней ячейки два окна: к поре 1 и одно общее', len(w0) == 2 and {a2, 77} <= big[0], f'общее окно {big[1]:.2f}R²: в нём и пора 2 ({U.area(a0, a2):.2f}R²), и ячейка 77 ({U.area(a0, 77):.2f}R²)')
    oc = lambda F, i: sorted({F.lab(x[0]) for x in F.f[i]} - {''})
    say('28→77: проход есть, плеча нет', l77 > 1.2 and oc(U, 77) == ['S1', 'S2'] and len(c77[0]) == 1 and U.area(77, a2) > .3, f'от центра до центра шар {l77:.3f}R; но у самой 77 окно одно, {c77[0][0][1]:.1f}R², занято {100*c77[1]:.0f}% поверхности ({" и ".join(oc(U, 77))}), и с порой 2 у неё общая грань {U.area(77, a2):.2f}R²; между переходами 28→27 и 28→77 {np.linalg.norm(b77 - p27):.2f}R: кольцо, проведённое между ними, подошло бы к одному из путей не дальше {np.linalg.norm(b77 - p27)/2:.2f}R')
    b166 = best(a1, 166); p28 = cut(U, a1, a0, way); l166 = low(f0, np.vstack([s1, b166, U.s[166] + U.O])); say('26→166: между двумя проходами нет места', l166 > 1 and len(oc(U, 166)) == 8 and len(c166[0]) == 1 and np.linalg.norm(b166 - p28) < 2, f'шар {l166:.3f}R, занятых соседей {len(oc(U, 166))}, но окно у 166 тоже одно, {c166[0][0][1]:.1f}R², занято {100*c166[1]:.0f}%; между переходами 26→28 и 26→166 {np.linalg.norm(b166 - p28):.2f}R: кольцо между ними подошло бы не дальше {np.linalg.norm(b166 - p28)/2:.2f}R')

    print('4. B: то же третье направление без новой арки'); N = M.Foam(J['foam_control'], B); n1, n2, n0, n3 = J['foam_control']['pore_cells']; r = N.sound(); say('пена с теми же четырьмя центрами на неизменных 80 латчерах', r[0] and max(np.linalg.norm(N.s[i] + N.O - s) for i, s in ((n1, s1), (n2, s2), (n0, s0), (n3, s3))) < 1e-12, r[1])
    w, sh, hq = cell(N, n0, G); q3 = cell(N, n3, G); l0, l1_ = low(f0, arm), low(f1, arm); sq, mq = N.along(arm[:2], [n0, n3]); say('шар R проходит', l0 > 1 and hq > 0 and q3[2] > 0 and sq == [n0, n3] and mq > 0, f'из средней ячейки в новую через их общую грань и дальше наружу, не меньше {l0:.3f}R; ячейки пусты')
    say('но это выход наружу, а не плечо', len(w) == 2 and any({n2, n3} <= q[0] for q in w) and len(q3[0]) == 1, f'у средней ячейки по-прежнему два окна, пора 2 и новая ячейка в одном, {next(q for q in w if n3 in q[0])[1]:.2f}R²; у новой ячейки окно одно, {q3[0][0][1]:.1f}R², занято {100*q3[1]:.0f}% поверхности')

    print('5. Повтор арки DS-C32 на V1 и V4: пять латчеров'); H = J['compare']; Y = B + K.load(H); Q = M.Foam(H['foam'], Y); h1, h2, h0, h3 = H['foam']['pore_cells']; nw = [n for n in Y.n if n not in B.n]
    e, sv = rebuild(Y, ['V1', 'X1', 'X2', 'X3', 'X4', 'V4'], [72, 72, 0, 72, 72], ['X1', 'X2', 'MX', 'X3', 'X4'], 'MX', 'V4'); m = K.gaps(Y, nw, B.n); t, wq = K.address(Y); mx = max(sum(n in x for x in Y.th.values()) for n in Y.n)
    say('арка законная', e < 1e-9 and min(x[0] for x in m) > .5 and t > -1e-9 and wq[0][0] > 0 and mx == 3, f'невязка {e:.0e}R, зазоры до прежних: ' + K.show(m) + '; в каспах не больше трёх колец'); r = Q.sound(); w, sh, hq = cell(Q, h0, G); q3 = cell(Q, h3, G)
    y5 = v(H['way']); l5 = low(K.free(Y, 2880), y5); sq, mq = Q.along(y5, [h0, h3]); say('шар R проходит и здесь', l5 > 1 and hq > 0 and q3[2] > 0 and sq == [h0, h3] and mq > 0 and np.linalg.norm(y5[0] - s0) + np.linalg.norm(y5[-1] - Q.s[h3] - Q.O) < 1e-9, f'из средней ячейки в плечо через общую грань, не меньше {l5:.3f}R')
    nb = {Q.lab(x[0]) for x in Q.f[h0]}; ds = lambda q: ', '.join(f'{pr(n)} {np.linalg.norm(Y.A[n] - s0):.2f}R' for n in q); mid_ = [n for n in ('X2', 'X3', 'MX') if n not in nb]
    say('плечо она опоясывает, а окно узла не делит', r[0] and np.linalg.norm(Q.s[h0] + Q.O - s0) < 1e-12 and len(q3[0]) == 2 and len(w) == 2 and any({h2, h3} <= q[0] for q in w) and len(mid_) == 3, 'у плеча два окна, у средней ячейки их по-прежнему тоже два, ' + ' и '.join(f'{q[1]:.2f}R²' for q in w) + f'; пора 2 и плечо в одном; середина арки далеко и соседом средней ячейки не становится: до центра {ds(mid_)}; у новой арки {", ".join(pr(n) + f" {np.linalg.norm(X.A[n] - s0):.2f}R" for n in ("W2", "W3"))}')

    print('6. C: узел с новой аркой'); W = M.Foam(J['foam'], X); p1, p2, p0, p3 = J['foam']['pore_cells']; r = W.sound(); say('объёмы равны, занятые ячейки на своих каспах, торы и кольца в разрешённых ячейках', r[0], r[1])
    near = {n for n in X.n if min(np.linalg.norm(X.A[n] - s) for s in (s1, s0, s2, s3)) < 5}; o0 = v(J0['foam']['sites'])[:, :3]; say('учтены все адреса ближе 5R к центрам четырёх ячеек', near <= set(W.occ), f'их {len(near)}')
    say('центры обеих пор и средней ячейки те же, что в DS-C32', max(np.abs(W.s[i] + W.O - o0[j]).max() for i, j in ((p1, a1), (p2, a2), (p0, a0))) < 1e-12); w, sh, hq = cell(W, p0, G); to = {p1: 'к поре 1', p2: 'к поре 2', p3: 'к третьему плечу'}
    say('между порой 2 и третьим плечом стали W2 и W3', {'W2', 'W3'} <= {W.lab(x[0]) for x in W.f[p0]} and np.linalg.norm(X.A['W3'] - U.s[77] - U.O) < 1, f'оба — соседи средней ячейки; W3 стоит в {np.linalg.norm(X.A["W3"] - U.s[77] - U.O):.2f}R от бывшего центра ячейки 77, поэтому центр плеча взят в {np.linalg.norm(s3 - U.s[77] - U.O):.2f}R от него')
    say('у средней ячейки три отдельных окна, в каждом ровно одно плечо', len(w) == 3 and sorted(len(q[0] & set(to)) for q in w) == [1, 1, 1] and all(q[3] for q in w) and hq > 0, f'целая ячейка {W.vol[p0]:.4f}R³, пуста с запасом {hq:.3f}R, занято {100*sh:.0f}% поверхности')
    for q in sorted(w, key=lambda q: [p1, p2, p3].index((q[0] & set(to)).pop())):
        n = (q[0] & set(to)).pop(); CT = J['contours'][to[n]]; ex = [a for a in q[2] if a not in CT]; say(f'   окно {to[n]}', turn([a for a in q[2] if a in CT], CT) and ex == (['N'] if n == p1 else []), f'{q[1]:.2f}R², общая грань {W.area(p0, n):.2f}R²; край: {way_(q[2])}' + ('; N стоит рядом с контуром, в старом поясе поры 1' if ex else '') + '; стыки без общего кольца: ' + ', '.join(pr(a) for a in loose(X, q[2])))
    for i, n in ((p1, 'пора 1'), (p2, 'пора 2'), (p3, 'третье плечо')):
        w, sh, hq = cell(W, i, G); inn = next(q for q in w if p0 in q[0]); say(f'   {n}: целая пустая ячейка с замкнутым поясом', len(w) == 2 and all(q[3] for q in w) and hq > 0 and (n != 'третье плечо' or turn(inn[2], CC)), f'{W.vol[i]:.4f}R³, пояс со стороны узла: {way_(inn[2])}; окна {inn[1]:.2f}R² к узлу и {sum(q[1] for q in w) - inn[1]:.2f}R² дальше; занято {100*sh:.0f}%; запас пустоты {hq:.3f}R')
    two = {i: len(W.rooms(i)) for i in range(W.no, W.n)}; say('других таких ячеек нет', sorted(i for i in two if two[i] != 1) == sorted((p1, p2, p0, p3)), f'из {W.n - W.no} без адреса опоясаны четыре')

    print('7. Путь шара'); seq, mg = W.along(way, [p1, p0, p2]); b0, b1 = low(f0, way), low(f1, way); say('прежний проход сохранён', seq == [p1, p0, p2] and mg > 0 and b1 > 1 and abs(b1 - b0) < 1e-9, f'та же ломаная DS-C32, {np.linalg.norm(np.diff(way, axis=0), axis=1).sum():.2f}R; просвет был и остался не меньше {b1:.3f}R; центр шара не выходит из трёх ячеек')
    seq, mg = W.along(arm[:2], [p0, p3]); al = np.vstack([v(list(X.A.values())), G]); u = unit(arm[-1] - arm[-2]); say('третье плечо: из узла через плечо наружу', seq == [p0, p3] and mg > 0 and l1_ > 1 and np.linalg.norm(arm[0] - s0) + np.linalg.norm(arm[1] - s3) < 1e-9 and ((al - arm[-1]) @ u).max() < -2.2, f'{np.linalg.norm(arm[1] - arm[0]):.2f}R по прямой до центра плеча и дальше за пределы сборки; просвет не меньше {l1_:.3f}R; без арки на том же пути {l0:.3f}R')
    i0 = np.linalg.norm(way - s0, axis=1).argmin(); y1, y2 = np.vstack([s0, way[:i0 + 1][::-1]]), np.vstack([s0, way[i0:]]); c = [cut(W, p0, p1, y1), cut(W, p0, p2, y2), cut(W, p0, p3, arm)]; fr = f1(v(c)); say('общие грани шар пересекает там, где просторнее R', fr.min() > 1, 'свободный радиус в точках перехода: к поре 1 {:.2f}, к поре 2 {:.2f}, к третьему плечу {:.2f}R'.format(*fr) + f'; между переходами к поре 2 и к третьему плечу {np.linalg.norm(c[1] - c[2]):.2f}R, между 28→27 и 28→77 было {np.linalg.norm(b77 - p27):.2f}R')
    E = [v(z['path']) for z in J['exits']]; full = [np.vstack([y1, E[0][1:]]), np.vstack([y2, E[4][1:]]), arm]; L = [K.name(X, q) for q in (CA, CB, CC)]; ap = [v(x) for x in J['apexes']]; tab = [[M.crossings(loop2(full[a], full[b]), l, x) % 2 for l, x in zip(L, ap)] for a, b in ((0, 1), (0, 2), (1, 2))]
    say('три плеча проходят сквозь три разных контура', tab == [[1, 1, 0], [1, 0, 1], [0, 1, 1]], f'контуры из {len(CA)}, {len(CB)} и {len(CC)} адресов; замкнутый маршрут через любые два плеча пересекает по одному разу оба своих контура и не пересекает третий')
    eye = s0 + v([-.6, .45, .15]); f = W.f[p0]; nn, hh = v([x[3] for x in f]), v([x[2] for x in f]) - v([x[3] for x in f]) @ (eye - s0); d = np.vstack([M.line(v([X.A[n] for n in q]), .01) for q in arcs]) - eye; cs = d @ nn.T; hit = np.where(cs > 1e-9, hh/np.maximum(cs, 1e-9), 9e9).argmin(1)
    say('изнутри узла каждая дуга видна мимо всех окон', hh.min() > .2 and all(f[k][0] < W.no for k in set(hit)), 'из точки узла в 0,76R от центра три дуги проходят только на фоне занятых соседей и делят обзор на три части, по окну в каждой')
    for z in J['exits']:
        y = v(z['path']); lo = low(f1, y); gg = np.linalg.norm(M.line(y)[:, None] - G, axis=2).min() - 1; u = unit(y[-1] - y[-2]); say(f'   выход: {z["name"]}', lo > 1 and gg > 1 and ((al - y[-1]) @ u).max() < -2.2, f'шар {lo:.2f}R уходит за пределы всей сборки')

    up = M.above(f1, v([X.A[n] for n in ('V1', 'W3', 'W4', 'W5')]), v([X.A[n] for n in ('V1', 'W3', 'W4', 'W5')]).mean(0)); say('щель между V1, W3, W4 и W5 четвёртым плечом не становится', up < 1, f'сквозь неё проходит шар не больше {up:.2f}R')
    print('8. Направления'); n = unit(np.cross(s1 - s0, s2 - s0)); an = lambda q, n: np.degrees(np.arcsin(abs(n @ unit(q - s0)))); nf = unit(np.cross(c[0] - s0, c[1] - s0)); d3 = abs(n @ (s3 - s0)); d7 = abs(n @ (U.s[77] + U.O - s0))
    say('три плеча не лежат в одной плоскости', an(s3, n) > 20, f'по центрам ячеек третье плечо отклонено на {an(s3, n):.0f}° от плоскости прежнего канала, его центр в {d3:.2f}R от неё (у ячейки 77 было {d7:.2f}R); по точкам перехода через общие грани {an(c[2], nf):.0f}°')
    dg = [np.degrees(np.arccos(unit(a - s0) @ unit(b - s0))) for a, b in ((s1, s2), (s1, s3), (s2, s3))]; say('все углы между плечами больше прямого', min(dg) > 90, 'пора 1 – пора 2 {:.0f}°, пора 1 – третье {:.0f}°, пора 2 – третье {:.0f}°'.format(*dg) + f'; сумма {sum(dg):.0f}°, в одной плоскости было бы 360°')
    print(f'\nИтог: {sum(ok)} OK / {len(ok) - sum(ok)} FAIL'); sys.exit(0 if all(ok) else 1)
