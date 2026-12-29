# -*- coding: utf-8 -*-
"""DS-C27 · Claude_A / Physics Lead · HONC · 29.12.2026
G8: ловушка, селектор или реактор Q1. Проверка трёх фиксированных условных камер (60, 65, 67 градусов)
по ИСТИННЫМ локусам гостя и перебор двухкадровых историй. Единица длины R = 1.
Каркас: восстановление build(8, beta) стенда Qs_Loaded_Gluon_Study_v0_1.html (тот же вид, что в DS-T14 Dot).
Метки индивидуальности в п. 6 – запись анализа, не физический признак. Нужны numpy и scipy, время около 30 с.
"""
from math import pi, sin, cos, sqrt, radians
from itertools import product, permutations
import numpy as np
from scipy.optimize import brentq
from scipy.spatial import cKDTree

OK = [0, 0]
def check(name, cond):
    OK[0] += bool(cond); OK[1] += 1
    print(("[OK]   " if cond else "[FAIL] ") + name)

Y = np.array([0., 1., 0.])
def H(deg): return np.array([cos(radians(deg)), 0., sin(radians(deg))])        # горизонтальное направление

# ---------- 0. Каркас G8 ----------
def frame_g8(beta, nring=720, N=8):
    dl = pi/N; b = radians(beta); cg = sin(b)*cos(dl); s = sqrt(1-cg*cg); c = (1+s)/2; Rc = c/sin(dl); tg = s/cg
    q = lambda p: tg*p*sqrt(max(p*p/(c*c)-1, 0))
    def per(p, q):
        a, d = max(p, q), min(p, q); h = ((a-d)/(a+d))**2; return pi*(a+d)*(1+3*h/(10+sqrt(4-3*h)))
    p = brentq(lambda t: per(t, q(t))-2*pi, c*(1+1e-12), c*60, xtol=1e-15, rtol=1e-15); Q = q(p); y0 = c*Q*Q/(tg*p*p)
    rh = lambda f: np.array([cos(f), 0, sin(f)]); th = lambda f: np.array([-sin(f), 0, cos(f)])
    A = np.array([Rc*rh(2*dl*i) for i in range(N)])
    T = np.array([cos(b)*Y + (-1)**i*sin(b)*th(2*dl*i) for i in range(N)])
    t = np.arange(nring)*2*pi/nring; R = []
    for i in range(N):
        f = 2*dl*i+dl; u = th(f); W = T[i]+T[(i+1) % N]; W = W/np.linalg.norm(W)
        if np.sign(T[i]@u) != np.sign(cg): W = -W
        R.append(rh(f)*Rc*cos(dl) - y0*W + np.outer(p*np.cos(t), u) + np.outer(Q*np.sin(t), W))
    R = np.array(R)
    return dict(beta=beta, A=A, T=T, R=R, P=R.reshape(-1, 3), tree=cKDTree(R.reshape(-1, 3)), Rc=Rc, p=p, q=Q, y0=y0, gap=p*pi/nring)

# ---------- гость: шаровой (внешняя граница – сфера R) и торовый (тор a=b=R/2 с осью a, кольцо R с нормалью m) ----------
def circle(n, r, k):
    n = n/np.linalg.norm(n); e = np.array([1., 0, 0]) if abs(n[0]) < .9 else np.array([0, 1., 0]); e1 = np.cross(n, e); e1 /= np.linalg.norm(e1)
    t = np.arange(k)*2*pi/k; return r*(np.outer(np.cos(t), e1)+np.outer(np.sin(t), np.cross(n, e1)))
def to_core(V, n):                                                             # расстояние до осевой окружности тора (радиус 1/2)
    z = V@n; return np.hypot(np.sqrt(np.maximum(0, (V*V).sum(-1)-z*z))-.5, z)
def frame_tori(g, P): return np.min([to_core(P-A, T) for A, T in zip(g['A'], g['T'])], axis=0)
def ball(g, X):                                                                # запас шарового гостя с центром X
    X = np.atleast_2d(X); return np.minimum(frame_tori(g, X)-.5, g['tree'].query(X)[0])-1
def torus(g, X, a, m, k=180, chunk=256):
    """запасы: кольца G – тор гостя; тор гостя – торы G; кольцо гостя – торы G; кольцо гостя – кольца G"""
    a = a/np.linalg.norm(a); m = m/np.linalg.norm(m); C = circle(a, .5, k); K = circle(m, 1., k); X = np.atleast_2d(X); out = []
    for s in range(0, len(X), chunk):
        x = X[s:s+chunk][:, None]
        out.append(np.c_[to_core(g['P'][None]-x, a).min(1)-.5, frame_tori(g, x+C[None]).min(1)-1,
                         frame_tori(g, x+K[None]).min(1)-.5, g['tree'].query((x+K[None]).reshape(-1, 3))[0].reshape(len(x), -1).min(1)])
    return np.vstack(out)

def closed(fun, h=0.03, far=2.0):
    """Заливка кубиками ребра h от центра. Кубик отброшен, только если запас в его центре < -h*sqrt(3)/2: запас
    1-липшицев, а выборка точек его завышает, поэтому запрещён весь кубик. Заливка кончилась внутри => выхода нет."""
    r = h*sqrt(3)/2; near = [d for d in product((-1, 0, 1), repeat=3) if any(d)]; seen = {(0, 0, 0)}; front = [(0, 0, 0)]; kept = []
    while front:
        ok = fun(np.array(front)*h)+r >= 0; new = set()
        for c, o in zip(front, ok):
            if o:
                kept.append(c)
                for d in near:
                    n = (c[0]+d[0], c[1]+d[1], c[2]+d[2])
                    if n not in seen: seen.add(n); new.add(n)
        front = sorted(new)
        if kept and np.abs(np.array(kept)).max()*h > far: return False, None, len(seen)
    return True, (np.abs(np.array(kept)).max(0)*h+h/2).round(3).tolist(), len(seen)

ys = np.linspace(0, 2.4, 241); AX = np.c_[0*ys, ys, 0*ys]; STEP = ys[1]/2
def up_ball(g): return ball(g, AX)
def up_torus(g, a, m, k=720):
    """нижняя граница запаса на всём пути вверх по оси без поворота: минус шаг пути и минус полушаги выборок"""
    F = torus(g, AX, a, m, k); e = np.array([g['gap'], .5*pi/k, pi/k, g['gap']+pi/k]); return F.min(), (F-e).min()-STEP, F

print("DS-C27 / CLAUDE_A CHECK. Единица длины R. Каркас неподвижен; три камеры – три разные установки, не раскрытие.")
print("\n0. КАЛИБРОВКА КАРКАСА")
G = {b: frame_g8(b) for b in (60, 65, 67)}
for b, g in G.items():
    B = up_ball(g); print(f"  beta={b}: Rc={g['Rc']:.6f}  свободный радиус в центре {1+B[0]:.6f}  наименьший на оси {1+B.min():.6f} при y={ys[B.argmin()]:.2f}")
g65 = G[65]; rho = np.hypot(g65['P'][:, 0], g65['P'][:, 2])
check("65: Rc, p, q, y0 совпали с DS-T14 (2.020879630; 1.153532818; 0.833565716; 0.618486899)",
      np.allclose([g65['Rc'], g65['p'], g65['q'], g65['y0']], [2.020879630, 1.153532818, 0.833565716, 0.618486899], atol=2e-9))
check("65: горловина 0.9459 при |y|=1.1225 создана кольцами", abs(rho.min()-.94588) < 1e-4 and abs(abs(g65['P'][rho.argmin(), 1])-1.12246) < 1e-4)

print("\n1. ШАРОВОЙ ГОСТЬ (Q0, Qu, Qd: внешняя граница – одна и та же сфера R)")
b60, b65, b67 = (up_ball(G[b]) for b in (60, 65, 67))
check(f"60: проходит по оси, запас {b60.min():.4f}", b60.min()-G[60]['gap']-STEP > 0)
c65 = closed(lambda X: ball(g65, X)); print("  65: область центров внутри камеры |x|,|y|,|z| <=", c65[1], " кубиков", c65[2])
check("65: выхода нет ни по какому пути; тот же путь назад – входа тоже нет", c65[0] and b65[0] > 0)
check(f"67: в центре не помещается, запас {b67[0]:.4f}", b67[0] < 0)

print("\n2. ТОРОВЫЙ ГОСТЬ, ИСТИННЫЕ ЛОКУСЫ (поворота гостя как целого нет)")
A1, B1 = (Y, H(22.5)), (H(22.5), H(112.5))                                     # (ось тора, нормаль кольца)
print("  поза А: ось тора вдоль оси сборки, кольцо стоит (Qc рядом с Qu: та же ось 2D, то же кольцо)")
print("  поза Б: ось тора поперёк оси сборки (азимут 22.5), кольцо стоит вдоль неё; «ребром»")
res = {}
for b in (60, 65, 67):
    for nm, (a, m) in (("А", A1), ("Б", B1), ("Б, Qs", (H(22.5), H(22.5)))):
        mn, low, F = up_torus(G[b], a, m); res[b, nm] = (F[0].min(), mn, low)
        print(f"  beta={b} поза {nm:6s}: в центре {F[0].min():+.4f}  наименьший запас на пути вверх {mn:+.4f}  нижняя граница с погрешностью {low:+.4f}")
check("60: обе позы проходят", res[60, "А"][2] > 0 and res[60, "Б"][2] > 0)
check("65, поза Б: явный путь наружу открыт (Qc/Qt/Qb и Qs)", res[65, "Б"][2] > .06 and res[65, "Б, Qs"][2] > .06)
cA = closed(lambda X: torus(g65, X, *A1, k=120)[:, :2].min(1)); print("  65, поза А: область центров", cA[1], " кубиков", cA[2])
check("65, поза А: сдвигами без поворота выхода нет, при любом положении кольца (запрещает сам тор)", cA[0])
check("67: поза А не помещается, поза Б помещается и проходит", res[67, "А"][0] < 0 and res[67, "Б"][2] > 0)
check("65: весь гость лежит в шаре R, а шар R в центре свободен: поворот на месте ничем не закрыт", b65[0]-g65['gap'] > 0)

print("\n3. НАСКОЛЬКО ПОЗА Б МОЖЕТ ОТЛИЧАТЬСЯ (65, только прямой путь по оси)")
sm = AX[::2]; ax_min = lambda a, m: torus(g65, sm, a, m, 180).min()
az = {d: ax_min(H(d), H(d+90)) for d in np.arange(0, 45.1, 2.5)}
tl = {d: ax_min(cos(radians(d))*H(22.5)+sin(radians(d))*Y, H(112.5)) for d in range(0, 91, 5)}
rg = {d: ax_min(H(22.5), cos(radians(d))*H(112.5)+sin(radians(d))*Y) for d in range(0, 91, 5)}
show = lambda D: "  ".join(f"{d:g}:{v:+.3f}" for d, v in D.items())
print("  азимут оси тора (0 и 45 – на звено, 22.5 – между звеньями):\n   ", show(az))
print("  наклон оси тора: 0 – ребром, 90 – плашмя:\n   ", show(tl))
print("  поворот кольца вокруг оси тора: 0 – стоит, 90 – плашмя (ниже 0.01 – кольца пересекаются в пределах погрешности выборки):\n   ", show(rg))
check("азимут: открыто от 5 до 40 градусов, на звено (0, 45) прямой путь закрыт", min(v for d, v in az.items() if 5 <= d <= 40) > .01 and az[0] < 0 and az[45] < 0)
check("наклон: открыто до 45 градусов, закрыто на прямом пути от 55", min(v for d, v in tl.items() if d <= 45) > .01 and max(v for d, v in tl.items() if d >= 55) < 0)
check("кольцо: открыто при повороте до 55 градусов, от 65 на прямом пути кольца пересекаются", min(v for d, v in rg.items() if d <= 55) > .03 and max(v for d, v in rg.items() if d >= 65) < .01)

print("\n4. СОБСТВЕННЫЕ СМЕНЫ И РИТМ")
def turn(P, n, ang):
    n = n/np.linalg.norm(n); c, s = cos(ang), sin(ang); return P*c+np.cross(n, P)*s+np.outer(P@n, n)*(1-c)
def same(P, Q): return max(cKDTree(P).query(Q)[0].max(), cKDTree(Q).query(P)[0].max())
a, m = B1; C, K = circle(a, .5, 720), circle(m, 1., 720)
d_own = max(same(C, turn(C, a, 2*pi*37/720)), same(K, turn(K, m, 2*pi*37/720)))
d_flip = max(same(K, turn(K, a, pi)), same(C, turn(C, m, pi)))
check("собственный оборот и доворот 180 градусов переводят тор и кольцо в самих себя", max(d_own, d_flip) < 1e-9)
def film(Nrep, frames=30):                                                      # смена гостя через каждые Nrep кадров: доворот кольца
    out = []; Kk = K
    for t in range(frames):
        if t and t % Nrep == 0: Kk = turn(Kk, a, pi)
        out.append((round(float(frame_tori(g65, Kk).min()-.5), 9), round(float(g65['tree'].query(Kk)[0].min()), 9)))
    return out
f3, f5 = film(3), film(5)
check("ритмы N=3 и N=5: во всех 30 кадрах одни и те же запасы, исход одинаков", f3 == f5 and len(set(f3)) == 1)
gap_t = b65[0]; gap_r = np.linalg.norm(g65['P'], axis=1).min()-1
print(f"  гость Qu в центре: до торов каркаса {gap_t:.4f}, до колец {gap_r:.4f}")
check("общего места у гостя и каркаса нет: правилу совместной смены не к чему приложиться", gap_t > 0 and gap_r > 0)

print("\n5. СОСЕДНИЙ АДРЕС НА ОСИ (сдвиг 2R)")
e2 = ball(g65, [0, 2., 0])[0]; print(f"  шаровой гость с центром y=2: запас до каркаса {e2:.4f}; до гостя в центре 2R – касание")
check("оба крайних кадра «внутри» и «снаружи» допустимы, закрыт только путь между ними", e2 > 0 and b65[0] > 0 and b65.min() < 0)

print("\n6. ИСТОРИИ С ОДНИМ И ТЕМ ЖЕ КИНО В КАМЕРЕ: Q0 -> Qu")
print("  Перебор: камера C и n внешних адресов, в адресе не больше одного гостя; за кадр гость остаётся или меняет адрес")
print("  внутри области, тип Q0/Qu сохраняется или меняется. Разрешённость событий НЕ утверждается: это список возможностей.")
def histories(n):
    H_ = []
    for ext in product((None, "Q0", "Qu"), repeat=n):
        cells = ("Q0",)+ext; who = [i for i, c in enumerate(cells) if c]
        for to in permutations(range(n+1), len(who)):
            for typ in product(("Q0", "Qu"), repeat=len(who)):
                after = [None]*(n+1)
                for w, c, y in zip(who, to, typ): after[c] = y
                if after[0] != "Qu": continue
                w = who[to.index(0)]; kind = "родился в камере" if w == 0 else ("вошёл готовым" if cells[w] == "Qu" else "сменился на входе")
                H_.append(dict(before=cells, after=tuple(after), kind=kind, cross=any((w == 0) != (c == 0) for w, c in zip(who, to))))
    return H_
short = lambda S: ", ".join(sorted(S))
for n in (1, 2):
    L = histories(n); N1 = lambda s: sum(c == "Qu" for c in s)
    groups = {
        "только камера, два кадра": lambda h: 0,
        "камера + изменение числа Q1 во всей области": lambda h: N1(h['after'])-N1(h['before']),
        "камера + все внешние адреса в обоих кадрах": lambda h: (h['before'], h['after'])}
    print(f"  n={n}: историй {len(L)}")
    amb = {}
    for nm, key in groups.items():
        D = {}
        for h in L: D.setdefault(key(h), set()).add(h['kind'])
        amb[nm] = {k: v for k, v in D.items() if len(v) > 1}
        print(f"    {nm}: наблюдений {len(D)}, из них неоднозначных {len(amb[nm])}")
    iso = {h['kind'] for h in L if not any(h['before'][1:])}; shut = {h['kind'] for h in L if not h['cross']}
    noq1 = {h['kind'] for h in L if "Qu" not in h['before'][1:]}
    print("    снаружи в первом кадре нет Q1:", short(noq1)); print("    снаружи в первом кадре пусто:", short(iso)); print("    граница камеры никем не перейдена:", short(shut))
    check(f"n={n}: кино камеры, счёт Q1 и даже полный двухкадровый снимок оставляют разные истории", all(amb.values()))
    check(f"n={n}: пустое окружение или непереходимая граница оставляют одну – «родился в камере»", iso == shut == {"родился в камере"})
L = histories(1)
for bf, af in ((("Q0", "Qu"), ("Qu", "Q0")), (("Q0", "Qu"), ("Qu", "Qu"))):
    print("  пример, камера|снаружи:", "|".join(bf), "->", "|".join(af), " =>", short({h['kind'] for h in L if h['before'] == bf and h['after'] == af}))

print("\n7. КОГДА СМЕНА ВИДА В КАМЕРЕ МОЖЕТ БЫТЬ ПОДМЕНОЙ ПО НЕПРЕРЫВНОМУ ПУТИ")
gate = {(60, "шар"): b60.min() > 0, (65, "шар"): not c65[0], (67, "шар"): False}
gate.update({(b, "тор ребром"): res[b, "Б"][2] > 0 for b in (60, 65, 67)})
for b in (60, 65, 67):
    print(f"  beta={b}: " + ";  ".join(f"{x} -> {y}: {'возможна' if gate[b, x] and gate[b, y] else 'нет'}" for x in ("шар", "тор ребром") for y in ("шар", "тор ребром")))
check("65: подмена возможна только «тор ребром -> тор ребром»; Q0 -> Qu подменой быть не может", not gate[65, "шар"] and gate[65, "тор ребром"])

print("\n8. МИКРОФИЛЬМ РОЖДЕНИЯ Qu (модель мест APP-05: 4 широты x 8 азимутов, 32 элемента; разделение только в контакте с кольцом)")
def undivided(a, L=4, Kz=8, T=8):
    left = {(i, j) for i in range(L) for j in range(Kz)}; out = [len(left)]
    for t in range(T): left -= {(i, j) for i, j in left if (j+a*t) % Kz in (0, Kz//2)}; out.append(len(left))
    return out
u1, u4 = undivided(1), undivided(4); print("  цельных элементов по микрокадрам: сдвиг на 1 место", u1, "; полуоборот за микрокадр", u4)
check("при сдвиге 1 разделяются все 32, при полуобороте – только 8; у готового Qu цельных 0 во всех микрокадрах", u1[4] == 0 and u4[-1] == 24)

print(f"\nИТОГ: {OK[0]}/{OK[1]}")
