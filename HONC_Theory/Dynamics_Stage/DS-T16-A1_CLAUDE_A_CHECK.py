# -*- coding: utf-8 -*-
"""DS-T16-A1 · Claude_A / Physics Lead · HONC · 30.12.2026
«Хлоп»: два кадра «чужое кольцо касается тора» и «чужое кольцо в каспе» и нижние фильмы, которые их дают.
Единица длины R = 1. Рогатый тор: тело F = rho^2 + z^2 - rho < 0, средняя окружность gamma радиуса 1/2.
Чужой тор T1 стоит в (0,0,0), свой тор T2 кольца K - в (d,0,0), оси параллельны z. M фракций на оборот - условная
координата, не закон. Чтение «кольцо = след одной точки» НЕ доказывается: проверяется, что из него следует.
Нужна только стандартная библиотека Python 3.
"""
import random
from bisect import bisect_right
from math import pi, sin, cos, sqrt, hypot, acos, atan2, dist, radians

OK = [0, 0]
def check(name, cond):
    OK[0] += bool(cond); OK[1] += 1; print(("[OK]   " if cond else "[FAIL] ")+name)

# ---------- кривые: таблица точек по длине; доля оборота s от 0 до 1, счёт от собственного каспа ----------
class Ring:
    def __init__(self, f, n=24000):                               # f(u), u от 0 до 1 - замкнутая кривая в пространстве
        self.P = [f(i/n) for i in range(n+1)]; self.S = [0.]
        for a, b in zip(self.P, self.P[1:]): self.S.append(self.S[-1]+dist(a, b))
        self.L = self.S[-1]
    def at(self, s):
        s = s % 1*self.L; j = min(bisect_right(self.S, s), len(self.P)-1)-1; t = (s-self.S[j])/(self.S[j+1]-self.S[j])
        return tuple(a+t*(b-a) for a, b in zip(self.P[j], self.P[j+1]))
def body(X, c): r = hypot(X[0]-c, X[1]); return r*r+X[2]*X[2]-r      # F тора с каспом (c,0,0): меньше 0 - внутри тела
def low(K, c): return min(body(X, c) for X in K.P)
def passes(K, c):                                                 # сцепление: проходы сквозь диск внутри gamma, со знаком
    k = 0
    for a, b in zip(K.P, K.P[1:]+K.P[:1]):
        if (a[2] > 0) != (b[2] > 0):
            t = a[2]/(a[2]-b[2]); r = hypot(a[0]+t*(b[0]-a[0])-c, a[1]+t*(b[1]-a[1]))
            if r < .5: k += 1 if b[2] > a[2] else -1
    return k
def gauss(K, c, n=600, m=240):                                    # то же вторым способом: интеграл Гаусса
    A = [K.at(i/n) for i in range(n)]; G = [(c+cos(2*pi*j/m)/2, sin(2*pi*j/m)/2, 0.) for j in range(m)]; s = 0.
    for i in range(n):
        a, b = A[i], A[(i+1) % n]; u = [b[k]-a[k] for k in range(3)]; p = [(a[k]+b[k])/2 for k in range(3)]
        for j in range(m):
            g, h = G[j], G[(j+1) % m]; v = [h[k]-g[k] for k in range(3)]; r = [p[k]-(g[k]+h[k])/2 for k in range(3)]
            s += (r[0]*(u[1]*v[2]-u[2]*v[1])+r[1]*(u[2]*v[0]-u[0]*v[2])+r[2]*(u[0]*v[1]-u[1]*v[0]))/hypot(*r)**3
    return s/(4*pi)
def root(f, a, b):                                                # f растёт
    for _ in range(80): m = (a+b)/2; a, b = (m, b) if f(m) < 0 else (a, m)
    return (a+b)/2
def per(p, q, n=4000): return sum(hypot(p*sin((i+.5)*2*pi/n), q*cos((i+.5)*2*pi/n)) for i in range(n))*2*pi/n
def oval(right, p):                                               # эллипс длины 2pi в плоскости y=0; правый конец - собственный касп
    q = root(lambda x: per(p, x)-2*pi, .1, 3.); return Ring(lambda u: (right-p+p*cos(2*pi*u), 0., q*sin(2*pi*u))), q
def frames(d): (I, qi), (II, qii) = oval(d, (d-1)/2), oval(d, d/2); return I, II, qi, qii   # кадр I: касается T1 в (1,0,0); кадр II: в каспе T1

print("DS-T16-A1 / CLAUDE_A CHECK. Единица длины R")
D, M = 2.3, 48
I, II, qi, qii = frames(D)
print("\n1. ДВА ВЕРХНИХ КАДРА (торы раздвинуты: расстояние между каспами 2,3)")
print(f"  кадр I : эллипс {(D-1)/2:.4f} x {qi:.4f}, длина {I.L:.6f}; кадр II: эллипс {D/2:.4f} x {qii:.4f}, длина {II.L:.6f}; 2пиR = {2*pi:.6f}")
check("оба кольца длины 2пиR и вне открытых тел обоих торов", all(abs(K.L-2*pi) < 1e-6 and low(K, 0) > -1e-9 and low(K, D) > -1e-9 for K in (I, II)))
touch = [X for X in I.P if body(X, 0) < 1e-6]
check("кадр I: одно касание регулярной поверхности чужого тора, в (1,0,0); чужой касп не пройден", max(dist(X, (1, 0, 0)) for X in touch) < 2e-3 and min(hypot(*X) for X in I.P) > .99)
check("кадр II: кольцо проходит чужой касп", min(hypot(*X) for X in II.P) < 1e-9)
own = Ring(lambda u: (-1+cos(2*pi*u), 0., sin(2*pi*u)))
links = [(passes(K, 0), passes(K, D)) for K in (I, II, own)]; gs = [(round(gauss(K, 0), 3), round(gauss(K, D), 3)) for K in (I, II)]
print(f"  сцепление с чужим и своим тором: кадр I {links[0]}, кадр II {links[1]}; интеграл Гаусса {gs[0]}, {gs[1]}")
check("чужая сцепка 0 -> 1, своя не изменилась; два способа согласны", [tuple(map(abs, l)) for l in links] == [(0, 1), (1, 1), (1, 0)] and all(abs(abs(g)-abs(l)) < .02 for G, L in zip(gs, links) for g, l in zip(G, L)))
check("собственное кольцо T1 встречает кольцо K только в каспе T1", min(X[0] for X in II.P) > -1e-12 and max(X[0] for X in own.P) < 1e-12)

print("\n2. НИЖНИЕ ФИЛЬМЫ: в микрокадре предъявлена одна фракция, M = 48 за оборот")
def film(turns, m=M): return [(n, k, K.at(k/m)) for n, K in enumerate(turns) for k in range(m)]
def sound(f, tori, m=M):                                          # порядок, соседство, непроникновение
    o = all((b[1]-a[1]) % m == 1 for a, b in zip(f, f[1:])); n = max(dist(a[2], b[2]) for a, b in zip(f, f[1:]))
    return o and n < 2*pi/m+1e-6 and all(body(X, c) > -1e-7 for _, _, X in f for c in tori)
fA, fB, fC, fR = film([I, I, I]), film([I, II, II]), film([II, II, II]), film([II, I, I])
check("A касание без защёлки, B касание -> защёлка, C уже защёлкнуто, обратный 1 -> 0: везде целы порядок и соседство, ни одной фракции в теле", all(sound(f, (0, D)) for f in (fA, fB, fC, fR)))
eq = lambda f, g, n: sum(a == b for a, b in zip(f, g) if a[0] == n)
print(f"  одинаковых микрокадров: A и B, оборот 1: {eq(fA, fB, 0)} из {M}; B и C, оборот 2: {eq(fB, fC, 1)} из {M}")
check("на обороте касания A и B совпадают целиком; на обороте в каспе совпадают B и C", eq(fA, fB, 0) == M and eq(fB, fC, 1) == M)
sh = [dist(I.at(k/M), II.at(k/M)) for k in range(M)]; first = next(k for k in range(M) if sh[k] > 0)
print(f"  первое различие A и B: оборот 2, фракция {first} (сдвиг {sh[first]:.4f}); наибольшее: фракция {sh.index(max(sh))}, сдвиг {max(sh):.6f}")
print(f"  фракция {M//2}: на обороте 1 в точке касания ({I.at(.5)[0]:.3f}; 0), на обороте 2 в каспе ({abs(II.at(.5)[0]):.3f}; 0)")
check("одна и та же фракция: касание, через оборот - касп; сдвиг ровно R, меньше нельзя (DS-T15 Dot, раздел 3)", sh.index(max(sh)) == M//2 and abs(max(sh)-1) < 1e-6)
fine = [K.at(k/9600) for K in (I, II) for k in range(9600)]
check("пересечений поверхности чужого тора вдоль всего следа: 0", sum((body(a, 0) < -1e-9) != (body(b, 0) < -1e-9) for a, b in zip(fine, fine[1:])) == 0)
half = Ring(lambda u: (.5+cos(2*pi*u), 0., sin(2*pi*u))); skip = [m for m in fB if m[1] != 30]; jump = fB[:60]+[(1, k, II.at((k+20)/M)) for k in range(12, M)]
check("контроль самой проверки: отвергнуты кольцо на полпути внутри тора, фильм с пропущенной фракцией и фильм со скачком", not any((sound(film([half]), (0,)), sound(skip, (0, D)), sound(jump, (0, D)))))
good = True
for d in (2., 2.02, 2.1, 2.2, 2.3, 2.4):
    a, b, _, _ = frames(d); good &= all(sound(film([a, b], m), (0, d), m) for m in (12, 48, 480)) and abs(passes(a, 0)) == 0 and abs(passes(b, 0)) == 1 and abs(dist(a.at(.5), b.at(.5))-1) < 1e-6
check("то же при расстоянии каспов 2,0 ... 2,4 и при M = 12, 48, 480", good)

print("\n3. КАСАНИЕ НЕ ОБЯЗАТЕЛЬНО; ТОТ ЖЕ ФИЛЬМ ДЛЯ СОБСТВЕННОЙ СЦЕПКИ")
kk = 1.578247006584918                                           # смятое кольцо DS-B09-A1 (сверка Dot) на поверхности своего тора
crumpled = Ring(lambda u: ((lambda th: (D+(1+cos(th))/2*cos(pi+kk*th), (1+cos(th))/2*sin(pi+kk*th), sin(th)/2))(pi-2*pi*u)))
print(f"  смятое кольцо: длина {crumpled.L:.6f}, до чужого тора F >= {low(crumpled, 0):.3f}; сцепление с чужим {passes(crumpled, 0)}, своим {passes(crumpled, D)}")
check("из смятого кольца, которое чужого тора не касается, следующий оборот тоже может пройти через касп", sound(film([crumpled, II]), (0, D)) and low(crumpled, 0) > .1 and passes(crumpled, 0) == 0 and abs(passes(crumpled, D)) == 1)
Qc = Ring(lambda u: (cos(pi/3+2*pi*u), 0., sin(pi/3+2*pi*u))); Qf = Ring(lambda u: (1+cos(2*pi/3+2*pi*u), 0., sin(2*pi/3+2*pi*u)))
check("Qc/Qt -> Qf: то же кольцо и тот же тор, сцепление 0 -> 1; след меняет путь в общей точке вне тора", sound(film([Qc, Qf]), (0,)) and passes(Qc, 0) == 0 and abs(passes(Qf, 0)) == 1 and dist(Qc.at(0), Qf.at(0)) < 1e-12 and body(Qc.at(0), 0) > .49)
check("и обратно Qf -> Qc/Qt: тем же чтением собственная сцепка не защищена", sound(film([Qf, Qc]), (0,)))

print("\n4. ЕСЛИ В КАЖДОМ МИКРОКАДРЕ ПРЕДЪЯВЛЕНО ВСЁ КОЛЬЦО")
apart = [dist(II.at(k/M), I.at((k+1)/M)) for k in range(M)]; step = 2*pi/M
print(f"  соседние фракции на смене пути расходятся до {max(apart):.3f} при обычном расстоянии {step:.3f}; дальше двух шагов - {sum(a > 2*step for a in apart)} микрокадров из {M}")
check("цепочка из всех фракций при смене пути рвётся: соседи расходятся на R", max(apart) > .99)
print(f"  переставить всё сразу: скачок {max(sh)/step:.1f} предельного шага при M = 48 и {max(sh)/(2*pi/4800):.0f} при M = 4800")
check("переставить всё сразу нельзя: скачок фракции больше одного шага за микрокадр и растёт вместе с M", max(sh)/step > 7)

print("\n5. ПРАВИЛО ЧЕТВЕРТИ")
def around(A, B, side):                                           # кратчайший путь A -> B в обход трубки (центр 1/2, радиус 1/2) по заданной стороне
    a, b = (A[0]-.5, A[1]), (B[0]-.5, B[1]); da, db = max(hypot(*a), .5), max(hypot(*b), .5)
    w = side*(atan2(b[1], b[0])-atan2(a[1], a[0])) % (2*pi)-acos(.5/da)-acos(.5/db)
    return sqrt(da*da-.25)+sqrt(db*db-.25)+w/2 if w > 0 else dist(a, b)
random.seed(16); tot = []
while len(tot) < 20000:
    A, B = (random.uniform(0, 2), random.uniform(0, 1.5)), (random.uniform(0, 2), random.uniform(-1.5, 0))
    if min(hypot(A[0]-.5, A[1]), hypot(B[0]-.5, B[1])) >= .5: tot.append(around(A, (0, 0), 1)+around((0, 0), B, 1)+around(A, B, -1))
top, bot = (.5, .5), (.5, -.5); pair = (around(top, bot, -1), around(top, (0, 0), 1)+around((0, 0), bot, 1))
print(f"  два обхода трубки между случайными концами (20 000 пар): вместе не короче {min(tot):.4f}; пиR = {pi:.4f}; от верха до низа трубки: {pair[0]:.4f} и {pair[1]:.4f}")
check("снаружи и через касп вместе не короче обхвата трубки пиR - половины кольца", min(tot) >= pi-1e-9)
def bez(b, t): u = 1-t; return tuple(u**3*p+3*u*u*t*q+3*u*t*t*r+t**3*s for p, q, r, s in zip(top, (.5, .5+b), (D, 1.), (D, 0.)))
bl = lambda b: sum(dist(bez(b, i/2000), bez(b, (i+1)/2000)) for i in range(2000)); hb = root(lambda b: bl(b)-3*pi/4, 0., 2.)
def quarter(sgn):                                                 # 3/4 кольца общие, последняя четверть - снаружи (+1) или через касп (-1)
    def f(u):
        if u < 3/8: x, z = bez(hb, 1-u*8/3)
        elif u > 5/8: x, z = bez(hb, (u-5/8)*8/3); z = -z
        else: g = pi/2-(u-3/8)*4*pi; x, z = .5+sgn*cos(g)/2, sin(g)/2
        return x, 0., z
    return Ring(f)
Ko, Kc = quarter(1), quarter(-1); same = sum(dist(Ko.at((k+.5)/4800), Kc.at((k+.5)/4800)) < 1e-6 for k in range(4800))/4800
print(f"  крайний пример: длины {Ko.L:.5f} и {Kc.L:.5f}, на месте остаётся {same:.4f} кольца; сцепления с чужим и своим: {passes(Ko, 0), passes(Ko, D)} и {passes(Kc, 0), passes(Kc, D)}")
check("четверти достаточно: 3/4 кольца те же, оба кольца длины 2пиR и вне тел, чужая сцепка 0 и 1, своя цела", abs(same-.75) < 1e-3 and all(abs(K.L-2*pi) < 1e-4 and low(K, 0) > -1e-6 and low(K, D) > -1e-6 for K in (Ko, Kc)) and [abs(passes(K, c)) for K in (Ko, Kc) for c in (0, D)] == [0, 1, 1, 1])
flat = lambda X: (X[0], X[2])
def lack(g, n=2400):                                              # голова на новом пути, хвост ещё на старом, между ними непредъявленная дуга g: сколько длины не хватает
    return max(min(around(flat(Kc.at(i/n)), flat(Ko.at(i/n+g)), w) for w in (1, -1))-g*2*pi for i in range(int(n*(1-g))+1))
short = {g: lack(g) for g in (.5, .25, .24, .2, .1)}; print("  непредъявленная дуга -> нехватка длины: "+"; ".join(f"{100*g:.0f} % -> {max(v, 0):.3f}" for g, v in short.items()))
check("меньше четверти мало: недостающему куску негде поместиться, не хватает (1/4 - g)*2пи", short[.5] < 1e-3 and short[.25] < 1e-3 and all(abs(short[g]-(.25-g)*2*pi) < 5e-3 for g in (.24, .2, .1)))
loose = lambda g, n=2400: max(dist(Kc.at(i/n), Ko.at(i/n+g)) for i in range(int(n*(1-g))+1))-g*2*pi   # от куска требуется только длина: концы не дальше неё
r0 = 1/(2*pi); print(f"  если от куска требовать только длину, без разрешённого места: дуга R ({100*r0:.1f} %) -> {max(loose(r0), 0):.3f}; 15 % -> {loose(.15):.3f}; 10 % -> {loose(.1):.3f}")
check("тогда порог опускается до R, но не ниже", loose(r0) < 1e-6 and loose(.15) > .05 and loose(.1) > .3)
hull = lambda d: pi+2*(d-1); far = 1+pi/2
check(f"кольцо 2пиR достаёт до чужого каспа, если каспы не дальше {far:.4f} (оси параллельны)", abs(hull(far)-2*pi) < 1e-12)

print("\n6. ЦЕНА: ЗАПЕРТЫЙ ГОСТЬ В G8 (каркас 65 градусов и путь наружу - из DS-C28)")
def vec(a, k, b, m=1.): return tuple(m*x+k*y for x, y in zip(a, b))
def dot(a, b): return sum(x*y for x, y in zip(a, b))
def g8(beta, n=1440):
    dl, b = pi/8, radians(beta); cg = sin(b)*cos(dl); s = sqrt(1-cg*cg); c = (1+s)/2; Rc = c/sin(dl); tg = s/cg
    q = lambda p: tg*p*sqrt(max(p*p/(c*c)-1, 0)); p = root(lambda x: per(x, q(x))-2*pi, c, 3*c); Q = q(p); y0 = c*Q*Q/(tg*p*p)
    rh = lambda f: (cos(f), 0., sin(f)); th = lambda f: (-sin(f), 0., cos(f)); A = [vec((0, 0, 0), Rc, rh(2*dl*i)) for i in range(8)]
    T = [vec(vec((0, 0, 0), cos(b), (0, 1, 0)), (-1)**i*sin(b), th(2*dl*i)) for i in range(8)]; K = []
    for i in range(8):
        f = 2*dl*i+dl; W = vec(T[i], 1, T[(i+1) % 8]); W = tuple(x/hypot(*W) for x in W); W = W if dot(T[i], th(f)) > 0 else tuple(-x for x in W)
        C = vec(vec((0, 0, 0), Rc*cos(dl), rh(f)), -y0, W); K.append(Ring(lambda u: vec(vec(C, p*cos(2*pi*u), th(f)), Q*sin(2*pi*u), W), n))
    o = [-i % 8 for i in range(8)]; return [A[i] for i in o], [T[i] for i in o], [K[i] for i in o]
A, T, K = g8(65); W = [(0, 0, 0), (0, -.6, 0), (-.15, -1.4, -.35), (-.15, -4, -.35)]; way, clock, h = [(0., 0., 0.)], [0.], .01
for a, b in zip(W, W[1:]):
    m = int(dist(a, b)/h)+1
    for j in range(1, m+1): way.append(vec(a, j/m, vec(b, -1, a))); clock.append(clock[-1]+dist(a, b)/m)
def tube(X, a, n): v = vec(X, -1, a); z = dot(v, n); return hypot(sqrt(max(0, dot(v, v)-z*z))-.5, z)-.5
tori = min(tube(X, a, n) for X in way for a, n in zip(A, T))-1; whole = {i+1: min(dist(X, Y) for X in way for Y in K[i].P)-1 for i in range(8)}
stop = [i for i in whole if whole[i] < 0]; print(f"  на пути мешают только кольца {', '.join('№'+str(i) for i in stop)}; запас до торов {tori:.3f}, до остальных колец {min(v for v in whole.values() if v >= 0):.3f}")
def need(R_, sg, n=3600):                                         # какая сплошная дуга должна отсутствовать; |sg| - во сколько раз кольцо быстрее гостя
    bad = set()
    for X, t in zip(way, clock):
        for j, Y in enumerate(R_.P[:-1]):
            if dist(X, Y) < 1+h: bad.update((int((R_.S[j]-sg*t)/R_.L*n)+e) % n for e in (-2, -1, 0, 1, 2))
    b = sorted(bad); return 1-max(y-x-1 for x, y in zip(b, b[1:]+[b[0]+n]))/n
g = {q: max(need(K[i-1], s*q) for i in stop for s in (1, -1)) for q in (1, 2)}
print(f"  непредъявленная дуга у каждого из двух колец: темпы кольца и гостя равны - {g[1]:.3f} кольца; гость вдвое медленнее - {g[2]:.3f}")
check("гость выходит из замкнутой G8, если у двух колец из восьми не предъявлено по 30 % дуги; остальные кольца и все торы целы", stop == [3, 5] and tori > 0 and g[1] < .30)

print(f"\nИТОГ: {OK[0]} OK / {OK[1]-OK[0]} FAIL")
