# -*- coding: utf-8 -*-
"""DS-C27-A1 · Claude_A / Physics Lead · HONC · 29.12.2026
Есть ли у закрытой камеры 65 градусов дверь, если квантрону нельзя появиться за стенкой в обход пути.
Цепь из n полных латчеров в позе G8: кольцо i продето в каспы торов i и i+1, кольцо последнего латчера свободно –
стандартная окружность наружу через собственный касп. При n = 8 цепь замкнута, это G8. Единица длины R = 1.
Сравниваются неподвижные картины; закон роста цепи не назначается. Нужны numpy и scipy, время около 2 с.
"""
from math import pi, sin, cos, sqrt, radians
from itertools import product
import numpy as np
from scipy.optimize import brentq
from scipy.spatial import cKDTree

OK = [0, 0]
def check(name, cond):
    OK[0] += bool(cond); OK[1] += 1; print(("[OK]   " if cond else "[FAIL] ")+name)

Y = np.array([0., 1., 0.]); NR = 1440
def g8(beta, N=8):                                   # каркас: как в DS-C27 и DS-T14
    dl = pi/N; b = radians(beta); cg = sin(b)*cos(dl); s = sqrt(1-cg*cg); c = (1+s)/2; Rc = c/sin(dl); tg = s/cg
    q = lambda p: tg*p*sqrt(max(p*p/(c*c)-1, 0))
    def per(p, q):
        a, d = max(p, q), min(p, q); h = ((a-d)/(a+d))**2; return pi*(a+d)*(1+3*h/(10+sqrt(4-3*h)))
    p = brentq(lambda t: per(t, q(t))-2*pi, c*(1+1e-12), c*60, xtol=1e-15, rtol=1e-15); Q = q(p); y0 = c*Q*Q/(tg*p*p)
    rh = lambda f: np.array([cos(f), 0, sin(f)]); th = lambda f: np.array([-sin(f), 0, cos(f)])
    A = np.array([Rc*rh(2*dl*i) for i in range(N)]); T = np.array([cos(b)*Y+(-1)**i*sin(b)*th(2*dl*i) for i in range(N)])
    t = np.arange(NR)*2*pi/NR; R = []
    for i in range(N):
        f = 2*dl*i+dl; u = th(f); W = T[i]+T[(i+1) % N]; W = W/np.linalg.norm(W)
        if np.sign(T[i]@u) != np.sign(cg): W = -W
        R.append(rh(f)*Rc*cos(dl)-y0*W+np.outer(p*np.cos(t), u)+np.outer(Q*np.sin(t), W))
    return A, T, np.array(R), p*pi/NR                # последнее – полушаг выборки кольца
A8, T8, R8, GAP = g8(65)
def free_ring(i):                                    # кольцо латчера i до продевания: окружность R наружу через свой касп
    e = A8[i]/np.linalg.norm(A8[i]); e = e-(e@T8[i])*T8[i]; e /= np.linalg.norm(e); t = np.arange(NR)*2*pi/NR
    return A8[i]+e+np.outer(np.cos(t), e)+np.outer(np.sin(t), T8[i])
def chain(first, n, last_threaded=False):            # латчеры first, first+1, ..., всего n
    idx = [(first+k) % 8 for k in range(n)]; full = n == 8 and last_threaded
    rings = [R8[i] for i in idx[:-1]]+[R8[idx[-1]] if full else free_ring(idx[-1])]; P = np.concatenate(rings)
    return dict(idx=idx, A=A8[idx], T=T8[idx], rings=rings, P=P, tree=cKDTree(P))
def no_free(v): P = np.concatenate(v['rings'][:-1]); return dict(v, P=P, tree=cKDTree(P))       # то же без свободного кольца
def to_core(V, n): z = V@n; return np.hypot(np.sqrt(np.maximum(0, (V*V).sum(-1)-z*z))-.5, z)
def ball(v, X):                                      # запас гостя-шара R (Q0, Qu, Qd) с центром X
    X = np.atleast_2d(X); return np.minimum(np.min([to_core(X-a, t) for a, t in zip(v['A'], v['T'])], axis=0)-.5, v['tree'].query(X)[0])-1
def threaded(K, j):                                  # сколько раз кольцо проходит сквозь отверстие тора j
    V = K-A8[j]; z = V@T8[j]; z2 = np.roll(z, -1); rho = np.sqrt(np.maximum(0, (V*V).sum(1)-z*z)); return int(np.sum((np.sign(z) != np.sign(z2)) & (rho < .5)))
def closed(v, h=0.03, far=2.2):                      # заливка кубиками: кубик отброшен, только если запрещён весь
    r = h*sqrt(3)/2; near = [d for d in product((-1, 0, 1), repeat=3) if any(d)]; seen = {(0, 0, 0)}; front = [(0, 0, 0)]; kept = []
    while front:
        ok = ball(v, np.array(front)*h)+r >= 0; new = set()
        for c, o in zip(front, ok):
            if o:
                kept.append(c)
                for d in near:
                    n = (c[0]+d[0], c[1]+d[1], c[2]+d[2])
                    if n not in seen: seen.add(n); new.add(n)
        front = sorted(new)
        if np.abs(np.array(kept)).max()*h > far: return False, None
    return True, (np.abs(np.array(kept)).max(0)*h+h/2).round(3).tolist()
def along(v, pts, step=0.002):                       # наименьший запас на ломаной и его нижняя граница с погрешностью
    pts = np.array(pts, float); out = [pts[:1]]
    for a, b in zip(pts[:-1], pts[1:]):
        m = int(np.ceil(np.linalg.norm(b-a)/step)); out.append(a+(b-a)*np.arange(1, m+1)[:, None]/m)
    f = ball(v, np.vstack(out)).min(); return f, f-step/2-GAP

print("DS-C27-A1 / CLAUDE_A DOOR CHECK. Наклон 65 градусов, единица длины R. Гость – шаровой: Q0, Qu или Qd.")
print("\n1. НЕЗАМКНУТАЯ ЦЕПЬ В ПОЗЕ G8 ДОПУСТИМА")
for n in range(2, 9):
    v = chain(0, n); K = v['rings'][-1]; own = v['idx'][-1]
    dt = min(to_core(K-A8[j], T8[j]).min()-.5 for j in v['idx'][:-1]); dr = min([cKDTree(r).query(K)[0].min() for r in v['rings'][:-2]] or [9.])
    ok = dt > .5 and dr > .5 and threaded(K, own) == 1 and all(threaded(K, j) == 0 for j in v['idx'][:-1])
    print(f"  n={n}: свободное кольцо до чужих торов {dt:.3f}"+(f", до колец без общего каспа {dr:.3f}" if dr < 9 else ""), "" if ok else "ОШИБКА"); assert ok
check("свободное кольцо последнего латчера не задевает цепь и продето только в свой касп", True)
check("в G8 каждое кольцо продето в два каспа, свой и соседний; у свободного кольца соседнего нет: продевание меняет 0 на 1",
      all(threaded(R8[i], i) == 1 and threaded(R8[i], (i+1) % 8) == 1 and threaded(free_ring(i), (i+1) % 8) == 0 for i in range(8)))

print("\n2. НА КАКОМ ЛАТЧЕРЕ ЗАПИРАЕТСЯ КАМЕРА")
PATH = {2: [(0, 0, 0), (-4, 0, -4)], 3: [(0, 0, 0), (-4, 0, -4)], 4: [(0, 0, 0), (-4, -4, -4)],
        5: [(0, 0, 0), (0, -.25, -.25), (-.1, -.5, -.5), (-.3, -.75, -.75), (-1.05, -1.5, -1.5), (-3, -4, -3)],
        6: [(0, 0, 0), (0, -.35, 0), (.15, -.65, -.35), (.3, -.7, -.9), (.3, -.7, -2.15), (1.2, -.7, -5)]}
opened = {}
for n in range(2, 7):
    f, low = along(chain(0, n), PATH[n]); opened[n] = low > 0
    print(f"  n={n}: выход открыт, наименьший запас на указанном пути {f:.4f}, с погрешностью не меньше {low:.4f}" if low > 0 else f"  n={n}: указанный путь не проходит, {f:.4f}")
shut = {}
for nm, v in (("n=7", chain(0, 7)), ("n=7, свободное кольцо не учтено", no_free(chain(0, 7))), ("n=8, восьмое кольцо ещё не продето", chain(0, 8)), ("n=8, цепь замкнута – G8", chain(0, 8, True))):
    c, reg = closed(v); shut[nm] = c; print(f"  {nm}: " + (f"выхода нет ни по какому пути, центр гостя остаётся в |x|,|y|,|z| <= {reg}" if c else "не заперт"))
check("цепи из 2–6 латчеров гостя не держат", all(opened.values()))
check("седьмой латчер запирает камеру; восьмой и продевание последнего кольца её уже не меняют", all(shut.values()))
S = lambda P: np.c_[(P[:, 0]-P[:, 2])/sqrt(2), -P[:, 1], (P[:, 0]+P[:, 2])/sqrt(2)]      # поворот на 45 градусов и отражение вдоль оси
dev = max(max(cKDTree(R8[(i+1) % 8]).query(S(R8[i]))[0].max(), np.abs(S(A8[i:i+1])-A8[(i+1) % 8]).max(), 1-abs(float((S(T8[i:i+1])@T8[(i+1) % 8])[0]))) for i in range(8))
check(f"все восемь мест равноправны (расхождение {dev:.0e}): без одного любого латчера камера заперта, без двух соседних открыта", dev < 1e-9)

print("\n3. ЕСЛИ БЫ КВАНТРОН МОГ ПОЯВИТЬСЯ ЗА СТЕНКОЙ")
inside, outside = ball(chain(0, 8, True), [0, 0, 0])[0], ball(chain(0, 8, True), [0, 2, 0])[0]
print(f"  запас в камере {inside:.4f}, в соседнем адресе на оси {outside:.4f}: оба кадра допустимы сами по себе")
check("правило без выделенной стороны пускает и внутрь, и наружу: закрытая камера тогда не держит никого", inside > 0 and outside > 0)

print(f"\nИТОГ: {OK[0]}/{OK[1]}")
