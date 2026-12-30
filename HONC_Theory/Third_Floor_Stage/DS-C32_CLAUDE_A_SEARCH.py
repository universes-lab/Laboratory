# DS-C32 · Claude_A · перебор: какая наименьшая арка на свободных местах DS-C31 охватывает проход между порами. R = 1.
# Необязательная часть: канал проверяется без неё, в DS-C32_CLAUDE_A_CHECK.py. На двух ядрах работает около 15 минут.
# Просвет здесь оценён грубо, по редкой сетке; строгие границы даёт DS-C32_CLAUDE_A_CHECK.py. Случайные старты — не доказательство.
# Запуск: python3 DS-C32_CLAUDE_A_SEARCH.py [папка HONC_Theory/Third_Floor_Stage] [случайных стартов на вариант, обычно 40] [номер серии]
# Геометрию, сборку латчеров и фильтр берёт из DS-C31_CLAUDE_A_CHECK.py и DS-C31_CLAUDE_A_SEARCH.py той же папки.
import sys, os, json, itertools, importlib.util, collections, multiprocessing, numpy as np
from scipy.spatial import cKDTree
sys.dont_write_bytecode = True; here = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1] if len(sys.argv) > 1 else here
starts = int(sys.argv[2]) if len(sys.argv) > 2 else 40; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
sp = importlib.util.spec_from_file_location('s31', os.path.join(D, 'DS-C31_CLAUDE_A_SEARCH.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S); K = S.K
J = json.load(open(os.path.join(D, 'DS-C31_CLAUDE_A_COORDS.json'), encoding='utf-8')); B = K.load(J)
S.B = B; S.A = np.array([B.A[n] for n in B.n]); S.T = np.array([B.T[n] for n in B.n]); S.RB = np.array([K.ring(B.R[n], S.NP) for n in B.n]); S.own = np.array([np.min([((S.RB[i] - B.A[t])**2).sum(1) for t in B.th[n] or [n]], 0) for i, n in enumerate(B.n)])      # фильтр DS-C31 работает теперь на 75 латчерах
c1, c2 = [K.v(z['site']) for z in J['pores']]; use = {n: sum(n in t for t in B.th.values()) for n in B.n}; FREE = [n for n in B.n if use[n] < 3 and min(np.linalg.norm(B.A[n] - c1), np.linalg.norm(B.A[n] - c2)) < 5]
SIDE = {'справа от MP': [[.9, -1.3, 3.3], [2.13, -1.2, 4.6], [1.9, -1.4, 6.2], c2, [-30, -1.5, 7.05], [-30, 40, 3], [0, 40, 2.95]], 'слева от MP': [[-.9, -1.3, 3.2], [-1.95, -1.6, 4.7], [-1.9, -1.6, 6.4], c2, [30, -1.5, 7.05], [30, 40, 3], [0, 40, 2.95]]}      # два прохода вокруг моста MP, замкнутые далеко снаружи
SIDE = {k: K.v([c1] + y + [c1]) for k, y in SIDE.items()}

def close(A0, T0, A1, T1, al, ph, it=32):                                   # метод Левенберга — Марквардта с точной производной: поворот звена i поворачивает весь остаток цепочки вокруг оси T_i
    n, L = al.shape; out = np.full(n, 9.); lam = np.full(n, 1e-2); ix = np.arange(n); al0, p = al, ph.copy()
    g = lambda q, a: (lambda c: (np.stack(c[0], 1), np.stack(c[1], 1), np.concatenate([c[0][-1] - A1, np.cross(c[1][-1], T1)], 1)))(S.chain(A0, T0, a, q)); A, T, r = g(p, al); f = (r*r).sum(1)
    for k in range(it):
        J_ = np.stack([np.concatenate([np.cross(T[:, i], A[:, -1] - A[:, i]), np.cross(np.cross(T[:, i], T[:, -1]), T1)], 1) for i in range(L)], 2); st = -np.linalg.solve(np.einsum('nki,nkj->nij', J_, J_) + lam[:, None, None]*np.eye(L), np.einsum('nki,nk->ni', J_, r)[..., None])[..., 0]; st *= np.minimum(1, .6/np.maximum(np.abs(st).max(1), 1e-12))[:, None]
        q = p + st; A2, T2, r2 = g(q, al); f2 = (r2*r2).sum(1); ok = f2 < f; p[ok] = q[ok]; A[ok] = A2[ok]; T[ok] = T2[ok]; r[ok] = r2[ok]; f = np.where(ok, f2, f); lam = np.where(ok, np.maximum(lam*.2, 1e-12), np.minimum(lam*8, 1e6))
        if k % 4 == 3 or k == it - 1:                                       # сошедшиеся и застрявшие больше не считаем
            go = (f > 1e-24) & (lam < 1e5) & (k < it - 1); ph[ix[~go]] = p[~go]; out[ix[~go]] = np.sqrt(f[~go]); ix, al, p, A, T, r, f, lam = ix[go], al[go], p[go], A[go], T[go], r[go], f[go], lam[go]
            if len(ix) == 0: break
    A, T, _ = g(ph, al0); return A, T, out
def odd(y, loop):                                                           # нечётно ли кривая y пересекает плёнку контура
    n = 0; apex = loop.mean(0) + [.013, .007, -.011]
    for a, b in zip(loop, np.roll(loop, -1, 0)):
        for x, z in zip(y, y[1:]):
            u = z - x; q = np.cross(u, b - apex); det = q @ (a - apex) or 1e-30; s = ((x - apex) @ q)/det; g = np.cross(x - apex, a - apex); t = (u @ g)/det; w = ((b - apex) @ g)/det; n += int(s >= 0 and t >= 0 and s + t <= 1 and 0 <= w < 1)
    return n % 2
NB = collections.defaultdict(set)
for t in B.th.values():
    for a, b in itertools.permutations(t, 2): NB[a].add(b)
def ways(a, b, most):                                                       # пути по кольцам прежней сети от одного конца арки до другого
    out, st = [], [[a]]
    while st:
        p = st.pop()
        if p[-1] == b: out.append(p); continue
        if len(p) <= most: st += [p + [y] for y in NB[p[-1]] if y not in p]
    return out
g_ = np.arange(-3.4, 3.41, .2); LENS = np.stack(np.meshgrid(g_, g_, g_, indexing='ij'), -1).reshape(-1, 3) + (c1 + c2)/2; LENS = LENS[(np.linalg.norm(LENS - c1, axis=1) < 3.3) & (np.linalg.norm(LENS - c2, axis=1) < 3.3)]
def room(X, side):                                                          # место для средней ячейки: лучший запас колец и торов соседей в точках не дальше 3,3R от обеих пор
    P = LENS[LENS[:, 0] > 0] if side == 'справа от MP' else LENS[LENS[:, 0] < 0]; A = np.array([X.A[m] for m in X.n]); T = np.array([X.T[m] for m in X.n]); E = P[:, None] - A[None]; L = np.linalg.norm(E, axis=2); t = (L*L - L*(1 + np.sqrt(np.maximum(0, 1 - np.einsum('ijk,jk->ij', E/L[..., None], T)**2)))).min(1)
    R = np.vstack([K.ring(X.R[m], 720) for m in X.n]); q = np.concatenate([np.min([((K.ring(X.R[m], 720) - X.A[j])**2).sum(1) for j in X.th[m] or [m]], 0) for m in X.n]); near = np.linalg.norm(R - (c1 + c2)/2, axis=1) < 6; R, q = R[near], q[near]; best = -9.
    for i in np.argsort(-t):
        if t[i] <= best: break
        best = max(best, min(t[i], (((R - P[i])**2).sum(1) - q).min()))
    return float(best)
def gauge(X, loop):                                                         # просвет сверху: наименьший из максимумов свободного радиуса на 24 плёнках
    f = K.free(X, 720); a = np.linspace(0, 1, 15); a, h = [y.ravel() for y in np.meshgrid(a, a, indexing='ij')]; base = loop[:, None]*(1 - h)[None, :, None] + np.roll(loop, -1, 0)[:, None]*h[None, :, None]; r = np.random.default_rng(0).normal(size=(24, 3))*.8; r[0] = 0
    return min(f((base*(1 - a)[None, :, None] + (loop.mean(0) + y)*a[None, :, None]).reshape(-1, 3)).max() for y in r)
def job(x):
    s, e, L, starts = x; var = [x[:b] + (m,) + x[b:] for x in itertools.product(S.FORM, repeat=L - 1) for b in range(L) for m in S.BR]; al = np.repeat(np.array(var), starts, 0); rng = np.random.default_rng(seed); seen = {}; good = []; total = 0
    for k in range(0, len(al), 4000):
        y = al[k:k + 4000]; P, T, f = close(B.A[s], B.T[s], B.A[e], B.T[e], y, rng.random(y.shape)*2*np.pi); i = np.where(f < 1e-10)[0]; total += len(i); P, T, y = P[i], T[i], y[i]
        if len(i) == 0: continue
        near = np.linalg.norm(P[:, 1:-1, None] - S.A[None, None], axis=3).min((1, 2)) if L > 1 else np.full(len(i), 9.); me = (np.linalg.norm(P[:, :, None] - P[:, None], axis=3) + 9*np.eye(L + 1)).min((1, 2))
        for j in np.where((near > .99) & (me > .99))[0]: seen.setdefault(tuple(int(t) for t in y[j]) + tuple(np.round(P[j, 1:-1].ravel(), 3) + 0.), (tuple(int(t) for t in y[j]), P[j], T[j]))
    for v_, P, T in seen.values():
        b = [i for i in range(L) if v_[i] in S.BR][0]; m, t, _ = K.bridge(P[b], T[b], P[b + 1])
        if S.tori_apart(np.vstack([P[1:-1], m]), np.vstack([T[1:-1], t])) < -.003: continue
        X = S.latchers(v_, P, T, s, e); g, q = S.fits(X)
        if g > 0 and q > 0: good.append((v_, P, X))
    hit = []
    for v_, P, X in good:
        near = {}
        for w in sorted(ways(s, e, 11 - L), key=len):                       # контуры не длиннее десяти адресов; из контуров одной арки берётся кратчайший
            loop = np.vstack([P, [B.A[n] for n in w[1:-1][::-1]]]) if len(w) > 2 else P; o = [k for k, y in SIDE.items() if odd(y, loop)]
            if len(loop) <= 10 and len(o) == 1: near.setdefault(o[0], loop)
        hit += [(len(loop), k, v_, gauge(B + X, loop), room(B + X, k)) for k, loop in near.items()]
    return s, e, L, total, len(seen), len(good), hit
def table(R):
    H = [(s, e) + h for s, e, _, _, _, _, hit in R for h in hit]; tab = collections.defaultdict(list)
    for h in H: tab[(h[2], h[0], h[1], h[3])].append(h)
    for k in sorted(tab): t = tab[k]; b = max(t, key=lambda h: (h[6] > 0 and h[5] > 1, h[5])); print(f'      {K.pr(k[1])} – {K.pr(k[2])}, {k[3]}: контур из {k[0]} адресов, арок {len(t)}; лучшая {" ".join(map(str, b[4]))}°, просвет около {b[5]:.2f}R, запас для средней ячейки {b[6]:+.2f}R²', flush=True)
    return H
if __name__ == '__main__':
    print('свободные места не дальше 5R от центров пор: ' + ', '.join(K.pr(n) for n in FREE) + f'; пар {len(FREE)*(len(FREE) - 1)//2}, стартов на вариант {starts}', flush=True); pairs = list(itertools.combinations(FREE, 2))
    with multiprocessing.Pool() as pool:
        for L in (1, 2, 3, 4, 5):
            R = pool.map(job, [(s, e, L, starts) for s, e in pairs], chunksize=1); n = sum(len({(h[2], round(h[4], 6)) for h in r[6]}) for r in R)
            print(f'звеньев {L}: замкнулось {sum(r[3] for r in R)}, разных и не тесных {sum(r[4] for r in R)}, прошло фильтр {sum(r[5] for r in R)}, охватывает один из проходов {n}', flush=True); H = table(R)
        few = min(h[2] for h in H); best = sorted({h[:2] for h in H if h[2] == few}); print(f'кратчайший контур, {few} адресов, проверен плотнее, стартов на вариант {10*starts}:', flush=True); table([(*r[:6], [h for h in r[6] if h[0] == few]) for r in pool.map(job, [(s, e, 5, 10*starts) for s, e in best])])
