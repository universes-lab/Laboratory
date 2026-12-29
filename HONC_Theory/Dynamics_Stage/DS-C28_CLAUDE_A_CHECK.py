# -*- coding: utf-8 -*-
"""DS-C28 · Claude_A / Physics Lead · HONC · 29.12.2026
Сборка G8 из восьми свободных полных латчеров вокруг одного покоящегося гостя: неподвижные кадры и то, что между ними
изменилось. Наклон 65 градусов, единица длины R = 1, гость – шаровой (Q0, Qu, Qd). Такт тора взят из принятой схемы
(Г-ЧЕР, DS-C13). Вход свободного кольца в касп соседа НЕ выводится: всё после него – при условии, что он состоялся.
Нужны numpy и scipy, время около 5 с.
"""
from math import pi, sin, cos, sqrt, radians, degrees, acos
from itertools import product
from collections import Counter
import numpy as np
from scipy.optimize import brentq
from scipy.spatial import cKDTree

OK = [0, 0]
def check(name, cond):
    OK[0] += bool(cond); OK[1] += 1; print(("[OK]   " if cond else "[FAIL] ")+name)
unit = lambda v: v/np.linalg.norm(v)

# ---------- геометрия: каркас как в DS-C27 и DS-T14 ----------
Y = np.array([0., 1., 0.]); NR = 1440; t = np.arange(NR)*2*pi/NR
def g8(beta, N=8):
    dl = pi/N; b = radians(beta); cg = sin(b)*cos(dl); s = sqrt(1-cg*cg); c = (1+s)/2; Rc = c/sin(dl); tg = s/cg
    q = lambda p: tg*p*sqrt(max(p*p/(c*c)-1, 0))
    def per(p, q):
        a, d = max(p, q), min(p, q); h = ((a-d)/(a+d))**2; return pi*(a+d)*(1+3*h/(10+sqrt(4-3*h)))
    p = brentq(lambda x: per(x, q(x))-2*pi, c*(1+1e-12), c*60, xtol=1e-15, rtol=1e-15); Q = q(p); y0 = c*Q*Q/(tg*p*p)
    rh = lambda f: np.array([cos(f), 0, sin(f)]); th = lambda f: np.array([-sin(f), 0, cos(f)]); R = []
    A = np.array([Rc*rh(2*dl*i) for i in range(N)]); T = np.array([cos(b)*Y+(-1)**i*sin(b)*th(2*dl*i) for i in range(N)])
    for i in range(N):
        f = 2*dl*i+dl; u = th(f); W = unit(T[i]+T[(i+1) % N]); W = W*np.sign(T[i]@u)
        R.append(rh(f)*Rc*cos(dl)-y0*W+np.outer(p*np.cos(t), u)+np.outer(Q*np.sin(t), W))
    return A, T, np.array(R), p*pi/NR                             # последнее – полушаг выборки кольца
_A, _T, _R, GAP = g8(65); o = [-i % 8 for i in range(8)]; A, T, B = _A[o], _T[o], _R[o]
# i = 0..7 – латчеры №1..№8. A – место тора в G8, T – ось тора, B[i] – кольцо, продетое в свой касп и в касп предыдущего
off = lambda v, n: unit(v-(v@n)*n)
FW = np.array([off(A[i-1]-A[i], T[i]) for i in range(8)])         # сторона, где впереди стоит предыдущий латчер
circle = lambda i, e: A[i]+e+np.outer(np.cos(t), e)+np.outer(np.sin(t), T[i])
X = A-2*FW; F = np.array([circle(i, -FW[i]) for i in range(8)])   # X – наружный адрес, F – свободное кольцо, окружность R через A и X
def to_core(V, n): z = V@n; return np.hypot(np.sqrt(np.maximum(0, (V*V).sum(-1)-z*z))-.5, z)
def core(a, n): e = off(np.array([.31, .52, .79]), n); return a+.5*(np.outer(np.cos(t), e)+np.outer(np.sin(t), np.cross(n, e)))
tt = lambda a, n, b, m: to_core(core(b, m)-a, n).min()-1          # тор – тор
rt = lambda K, a, n: to_core(K-a, n).min()-.5                     # кольцо – тор
rr = lambda K, L: cKDTree(K).query(L)[0].min()                    # кольцо – кольцо
def threads(K, a, n):                                             # сколько раз кольцо проходит сквозь отверстие тора
    V = K-a; z = V@n; z2 = np.roll(z, -1); r = np.sqrt(np.maximum(0, (V*V).sum(1)-z*z)); return int(np.sum(((z > 0) != (z2 > 0)) & (r < .5)))
length = lambda K: np.linalg.norm(K-np.roll(K, 1, 0), axis=1).sum()

print("DS-C28 / CLAUDE_A CHECK. Наклон 65 градусов, единица длины R, гость – шаровой")
print("\n1. ЧТО МОЖЕТ СВОБОДНЫЙ L1 И ЧТО МЕНЯЕТСЯ У КОЛЬЦА ПРИ СЦЕПКЕ")
own = all(threads(F[i], A[i], T[i]) == threads(F[i], X[i], T[i]) == threads(B[i], A[i], T[i]) == 1 for i in range(8))
check("своё кольцо продето в свой тор во всех трёх видах: тор снаружи, тор на месте, кольцо в чужом каспе", own)
check("такт тора: шаг 2R к другому концу своего кольца; ось тора и кольцо те же", all(abs(np.linalg.norm(X[i]-A[i])-2) < 1e-12 and abs(rt(F[i], X[i], T[i])) < 1e-12 and abs(rt(F[i], A[i], T[i])) < 1e-12 for i in range(8)))
flat = max(abs(np.linalg.norm(np.cross(np.cross(FW[i], T[i]), np.cross(B[i][0]-A[i], B[i][300]-A[i]))))/np.linalg.norm(np.cross(B[i][0]-A[i], B[i][300]-A[i])) for i in range(8))
print(f"  длина кольца: свободного {length(F[0]):.4f}, сцепленного {length(B[0]):.4f}, 2пиR = {2*pi:.4f}; отклонение плоскостей {flat:.0e}")
check("вход кольца в касп соседа: другая сторона своего тора, та же плоскость, та же длина; сцеплений с чужим каспом 0 -> 1", flat < 1e-9 and all(threads(B[i], A[i-1], T[i-1]) == 1 and all(threads(B[i], A[j], T[j]) == 0 for j in range(8) if j not in (i, i-1 & 7)) and all(threads(F[i], A[j], T[j]) == 0 for j in range(8) if j != i) for i in range(8)))
front = min(rt(circle(i, FW[i]), A[i-1], T[i-1]) for i in range(8)); d = np.linalg.norm(A[1]-A[0]); ax = degrees(acos(abs(T[0]@T[1])))
print(f"  соседние места на расстоянии {d:.3f}, оси соседних торов под углом {ax:.1f} градуса; окружность вперёд при соседе на месте: {front:.3f}")
check("окружность вперёд не помещается, а сама она соединяет места только через 2R: для сцепки G8 кольцо должно согнуться", front < 0 and d < 2)
check("одними тактами тора сцепка не возникает: свободное кольцо не проходит ни через один адрес чужого тора", all(threads(F[i], p, T[j]) == 0 and np.linalg.norm(F[i]-p, axis=1).min() > .3 for i in range(8) for j in range(8) if j != i for p in (A[j], X[j])))
check("у сцепленного латчера такт тора пуст: другой конец кольца занят, и ось пришлось бы повернуть на 66 градусов", 66 < ax < 67)

print("\n2. ЛЮБОЕ СОЧЕТАНИЕ ПОЛОЖЕНИЙ ДОПУСТИМО (наименьшие зазоры по всем парам)")
P = [(i, j) for i in range(8) for j in range(8) if i != j]; near = lambda i, j: (i-j) % 8 in (1, 7)
z = {"торы на местах, соседние": min(tt(A[i], T[i], A[j], T[j]) for i, j in P if near(i, j)), "торы на местах, прочие": min(tt(A[i], T[i], A[j], T[j]) for i, j in P if not near(i, j)),
     "тор на месте – тор снаружи": min(tt(A[i], T[i], X[j], T[j]) for i, j in P), "торы снаружи": min(tt(X[i], T[i], X[j], T[j]) for i, j in P),
     "свободное кольцо – чужой тор": min(min(rt(F[i], A[j], T[j]), rt(F[i], X[j], T[j])) for i, j in P), "сцепленное кольцо – чужой тор": min(min(rt(B[i], X[j], T[j]), rt(B[i], A[j], T[j]) if j != (i-1) % 8 else 9) for i, j in P),
     "кольца свободные": min(rr(F[i], F[j]) for i, j in P), "кольцо сцепленное – свободное без общего каспа": min(rr(B[i], F[j]) for i, j in P if j != (i-1) % 8),
     "кольца сцепленные без общего каспа": min(rr(B[i], B[j]) for i, j in P if not near(i, j)), "гость – торы": min(np.linalg.norm(core(A[i], T[i]), axis=1).min()-1.5 for i in range(8)), "гость – кольца": min(np.linalg.norm(K, axis=1).min()-1 for K in [*F, *B])}
print("  "+"; ".join(f"{k} {v:.3f}".replace("-0.000", "0.000") for k, v in z.items()))
check("проникновений нет ни в одном кадре; соседние торы только касаются", all(v > .02 for k, v in z.items() if "соседние" not in k) and abs(z["торы на местах, соседние"]) < 1e-4)
turn = [degrees(acos(FW[i]@off(A[(i+1) % 8]-A[i], T[i]))) for i in range(8)]; print(f"  в одном каспе сцепленное кольцо соседа и своё кольцо расходятся на {min(turn):.1f} (своё сцеплено) или {180-max(turn):.1f} градуса (своё свободно)")
check("кольца одного каспа лежат в разных полуплоскостях вокруг оси тора и встречаются только в самом каспе", all(80 < a < 100 for a in turn))

print("\n3. ЧТО ЗАПИРАЕТ ГОСТЯ: ТОРЫ ИЛИ СЦЕПКИ")
def ball(tori, rings, Q):                                         # запас гостя-шара R с центром Q
    f = np.min([to_core(Q-a, n) for a, n in tori], 0)-.5; return np.minimum(f, cKDTree(np.concatenate(rings)).query(Q)[0])-1
def closed(tori, rings, h=.03, far=2.2):                          # заливка кубиками: отброшен только запрещённый целиком
    nb = [e for e in product((-1, 0, 1), repeat=3) if any(e)]; seen = {(0, 0, 0)}; fr = [(0, 0, 0)]; top = 0
    while fr:
        ok = ball(tori, rings, np.array(fr)*h)+h*sqrt(3)/2 >= 0; kept = [c for c, q in zip(fr, ok) if q]; fr = []
        for c in kept:
            top = max(top, *map(abs, c))
            for e in nb:
                n = (c[0]+e[0], c[1]+e[1], c[2]+e[2])
                if n not in seen: seen.add(n); fr.append(n)
        if top*h > far: return False
    return True
S = lambda V: np.c_[(V[:, 0]-V[:, 2])/sqrt(2), -V[:, 1], (V[:, 0]+V[:, 2])/sqrt(2)]            # симметрия G8: 45 градусов и отражение вдоль оси
W = np.array([(0, 0, 0), (0, -.6, 0), (-.15, -1.4, -.35), (-.15, -5, -.35)]); step = .002; W = np.vstack([W[:1]]+[a+(b-a)*np.arange(1, m+1)[:, None]/m for a, b in zip(W[:-1], W[1:]) for m in [int(np.ceil(np.linalg.norm(b-a)/step))]])
allt = [(p, T[i]) for i in range(8) for p in (A[i], X[i])]; C = []
for k in range(8):                                                # путь и его образы: запас против всех торов и свободных колец и против каждой сцепки
    base = ball(allt, F, W).min(); C.append([min(base, cKDTree(B[i]).query(W)[0].min()-1)-step/2-GAP for i in range(8)]+[base-step/2-GAP]); W = S(W)
way = lambda L: any(c[8] > 0 and all(c[i] > 0 for i in L) for c in C)
lock = lambda L: any({a, a+4} <= L for a in (0, 2)) and any({a, a+4} <= L for a in (1, 3))      # по паре сцепок друг против друга сверху и снизу
least = {1, 2, 5, 6}; shut = closed([(A[i], T[i]) for i in (0, 1, 2, 4, 5, 6)], [B[i] for i in least])
sets = [{i for i in range(8) if b >> i & 1} for b in range(256)]
check("шесть торов и четыре сцепки 2->1, 3->2, 6->5, 7->6 гостя запирают", shut)
check("все 256 наборов сцепок: заперт ровно тогда, когда сверху и снизу есть по паре сцепок друг против друга; иначе указан путь наружу", all(way(L) != lock(L) for L in sets))
print(f"  наборов, которые запирают: {sum(map(lock, sets))}; на пути наружу запас не меньше {min(c[8] for c in C):.4f} с учётом погрешности")
gaps = {k: lock({i for i in range(8) if i not in (0, k) and (i-1) % 8 not in (0, k)}) for k in (1, 2, 3, 4)}
check("четыре случая Dot с двумя убранными латчерами воспроизведены: рядом, через один и через два – открыто, напротив – заперто", list(gaps.values()) == [False, False, False, True])

print("\n4. КАДРЫ. Ряд: такт; что изменилось; латчеров на местах; сцепок; адресов; гость; новое место вкуса")
OWN = [(1, 1, 1), (-1, -1, 1), (1, -1, -1), (-1, 1, -1)]*2; sg = lambda v: "".join("+" if q > 0 else "-" for q in v)   # X кольца, YZ тора: таблица Автора
TASTE = {"+++": "сладкий", "---": "сладкий", "--+": "кислый", "++-": "кислый", "+--": "солёный", "+-+": "солёный", "-+-": "горький", "-++": "горький"}
seat = lambda q, i: sg((q[i][0],)+q[i-1][1:])                     # место в каспе предыдущего: X этого кольца, YZ того тора
inn, L, k = set(), set(), 0; print("  k0:  -       все восемь свободны, торы снаружи; 0; 0; 16; свободен"); log = {}
for new in [(0, 1)]+[(m,) for m in range(2, 8)]:
    inn |= set(new); k += 1; print(f"  k{k}: тор    "+", ".join(f"№{m+1}" for m in new)+f" на месте; {len(inn)}; {len(L)}; {16-len(L)}; {'заперт' if lock(L) else 'свободен'}")
    ent = [m for m in range(8) if m in inn and (m-1) % 8 in inn and m not in L]; L |= set(ent); k += 1; log[k] = (len(L), lock(L))
    print(f"  k{k}: кольцо "+", ".join(f"{m+1}->{(m-1) % 8+1}" for m in ent)+f"; {len(inn)}; {len(L)}; {16-len(L)}; {'заперт' if lock(L) else 'свободен'}; "+", ".join(f"{(m-1) % 8+1}{m+1} {seat(OWN, m)} {TASTE[seat(OWN, m)]}" for m in ent))
check("сборка заняла 14 тактов; гостя запирает шестая сцепка (k12), цикл замкнут в k14", k == 14 and log[10] == (5, False) and log[12] == (6, True) and log[14] == (8, True))

print("\n5. КОНТРПРИМЕРЫ")
check("К1: восемь на местах, сцепок нет – гость выходит вдоль оси", way(set()) and not lock(set()))
check("К2: две дуги 1-2-3 и 5-6-7 – четыре сцепки, гость заперт, единого цикла нет", lock(least) and len(least) == 4)
K3 = [B[0], B[1], B[2], B[4], F[4], B[5], B[6], B[7]]              # кольца №1..№8: №4 вошло в касп №5 (то же место, что у сцепки 5->4), №5 осталось свободным
cusps = [sum(threads(K, A[j], T[j]) for K in K3) for j in range(8)]; print("  К3, колец в каспах №1..№8:", cusps)
check("К3: одно звено (№4) смотрит навстречу – семь сцепок, стык 3-4 пуст, у №5 три кольца; гость заперт, единого цикла нет", cusps == [2, 2, 1, 1, 3, 2, 2, 2] and lock({0, 1, 2, 4, 5, 6, 7}))
one = sum(len({i if q < 0 else (i+1) % 8 for i, q in enumerate(s)}) == 8 for s in product((-1, 1), repeat=8))
check("восемь сцепок возможны, только если все кольца смотрят в одну сторону: 2 набора сторон из 256", one == 2)
bad = list(OWN); bad[2], bad[3] = bad[3], bad[2]; prod_ = lambda q: [np.prod((q[i][0],)+q[i-1][1:]) for i in range(8)]; full = lambda q: Counter(TASTE[s] for s in [sg(v) for v in q]+[seat(q, i) for i in range(8)])
tell = lambda q: ", ".join(f"{k} {full(q)[k]}" for k in ("сладкий", "кислый", "солёный", "горький")); print(f"  мест каждого вкуса в порядке Автора: {tell(OWN)}; если №3 и №4 переставить: {tell(bad)}")
check("К4: та же геометрия и тот же цикл, но при перестановке №3 и №4 в двух каспах знаки X совпали и набор вкусов неровный", set(prod_(OWN)) == {-1} and set(full(OWN).values()) == {4} and sum(q > 0 for q in prod_(bad)) == 2)
fits = [s for s in range(4) if any((2+1) % 4 == f and (f+1) % 4 == s for f in range(4))]
check("две дуги с правильным порядком вкусов дополняются до G8 только при одном сдвиге из четырёх", fits == [0])

print("\n6. ПОВТОРЕНИЕ ОДНОЙ СЦЕПКИ")
u = unit(A[0]-A[1]); ga = acos(abs(T[1]@u)); ph = acos(off(A[0]-A[1], T[1])@off(A[2]-A[1], T[1]))
def walk(signs):
    a, n, e = np.zeros(3), np.array([0, 0, 1.]), np.array([1., 0, 0])
    for s in signs:
        v = cos(ga)*n+sin(ga)*e; w = sin(ga)*n-cos(ga)*e; a = a+d*v; n = cos(ga)*v-sin(ga)*w; q = off(-v, n); e = cos(ph)*q+s*sin(ph)*np.cross(n, q)
    return np.linalg.norm(a)
print(f"  ось тора к звену {degrees(ga):.1f} градуса, поворот между кольцами в каспе {degrees(ph):.1f}; конец восьмого звена от начала: сторона поворота чередуется {walk([1, -1]*4):.0e}, не чередуется {walk([1]*8):.1f}")
check("цепь сама приходит к началу на восьмом звене, если сторона поворота чередуется; иначе уходит винтом", walk([1, -1]*4) < 1e-9 and walk([1]*8) > 5)

print("\n7. НУЖЕН ЛИ ВОСЬМИ ОБЩИЙ ТАКТ. Свободные качаются по принятой схеме, начальные такты любые: 4^8 сочетаний, 60 кадров")
c = np.array(list(product(range(4), repeat=8))); same = (c == np.roll(c, 1, 1)).any(1)          # 0 тор внутрь, 1 кольцо, 2 тор наружу, 3 кольцо
st = (c == 1) | (c == 2); ln = np.zeros_like(st)
for _ in range(60):
    s2 = np.where((c % 2 == 0) & ~(ln | np.roll(ln, -1, 1)), ~st, st)                           # у сцепленных такт тора пуст
    ln = ln | ((c % 2 == 1) & st & np.roll(st, 1, 1) & np.roll(s2, 1, 1)); st = s2; c = (c+1) % 4       # УСЛОВИЕ: кольцо входит, если впереди открытый касп
done = ln.all(1); print(f"  при условии входа G8 собралась в {done.sum()} случаях из {len(done)}")
check("общий такт нужен только первой паре: G8 собирается ровно там, где он есть хотя бы у двух соседей", np.array_equal(done, same) and ln[~same].sum() == 0)

print(f"\nИТОГ: {OK[0]}/{OK[1]}")
