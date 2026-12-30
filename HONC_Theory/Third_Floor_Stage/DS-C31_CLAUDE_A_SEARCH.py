# DS-C31 · Claude_A · перебор цепочек между свободными местами DS-C30: какая из них окружает целую пустую ячейку. R = 1.
# Необязательная часть: свидетель поры проверяется без неё, в DS-C31_CLAUDE_A_CHECK.py. Работает около 10 минут.
# Просвет здесь оценён грубо, по редкой сетке, и чуть занижен; строгие границы даёт DS-C31_CLAUDE_A_CHECK.py.
# Запуск: python3 DS-C31_CLAUDE_A_SEARCH.py [папка HONC_Theory/Third_Floor_Stage] [случайных стартов на вариант, обычно 160] [номер серии]
import sys, os, itertools, importlib.util, numpy as np
from scipy.spatial import cKDTree
here = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
sp = importlib.util.spec_from_file_location('c31', os.path.join(here, 'DS-C31_CLAUDE_A_CHECK.py')); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
starts = int(sys.argv[2]) if len(sys.argv) > 2 else 160; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
B = K.load(K.J0); unit = K.unit; SH = {72: (K.J0['rings']['B1']['p'], K.J0['rings']['B1']['q']), 35: (K.J0['rings']['U1a']['p'], K.J0['rings']['U1a']['q'])}
FORM = (72, 108, 35, 145); BR = (60, 120); LEN = {**{a: 1 + np.sin(np.radians(a)) for a in FORM}, **{a: K.c for a in BR}}        # углы хорды к оси: два готовых обычных L1 с обеих сторон оси и мост DS-T03

# ---------- замыкание цепочки: каждое звено — отражение, свободен только азимут ----------
def chain(A0, T0, al, ph):
    n, L = al.shape; A = np.broadcast_to(A0, (n, 3)).copy(); T = np.broadcast_to(T0, (n, 3)).copy(); e1 = np.cross(T, [.3, .9, .2]); e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(T, e1); d = np.vectorize(LEN.get)(al); a = np.radians(al); As, Ts = [A], [T]
    for i in range(L):
        c, s = np.cos(a[:, i])[:, None], np.sin(a[:, i])[:, None]; u = c*T + s*(np.cos(ph[:, i])[:, None]*e1 + np.sin(ph[:, i])[:, None]*e2); A = A + d[:, i][:, None]*u; T2 = T - 2*c*u; e1 = -(u + c*T2)/s; e2 = np.cross(T2, e1); T = T2; As.append(A); Ts.append(T)
    return As, Ts
def close(A0, T0, A1, T1, al, ph, it=36):                                   # метод Левенберга — Марквардта сразу для всех стартов
    n, L = al.shape; res = lambda p: (lambda c: np.concatenate([c[0][-1] - A1, np.cross(c[1][-1], T1)], 1))(chain(A0, T0, al, p)); lam = np.full(n, 1e-2); r = res(ph); f = (r*r).sum(1)
    for _ in range(it):
        J = np.empty((n, 6, L))
        for i in range(L): p = ph.copy(); p[:, i] += 1e-6; J[:, :, i] = (res(p) - r)/1e-6
        st = -np.linalg.solve(np.einsum('nki,nkj->nij', J, J) + lam[:, None, None]*np.eye(L), np.einsum('nki,nk->ni', J, r)[..., None])[..., 0]; st *= np.minimum(1, .6/np.maximum(np.abs(st).max(1), 1e-12))[:, None]
        p = ph + st; r2 = res(p); f2 = (r2*r2).sum(1); ok = f2 < f; ph = np.where(ok[:, None], p, ph); r = np.where(ok[:, None], r2, r); f = np.where(ok, f2, f); lam = np.where(ok, np.maximum(lam*.2, 1e-12), np.minimum(lam*8, 1e6))
    return ph, np.sqrt(f)
def latchers(al, P, T, s, e):                                               # целые латчеры цепочки: до моста кольцом звена владеет дальний латчер, после моста ближний; мост владеет своим кольцом сам
    L = len(al); nm = [s] + [f'V{i}' for i in range(1, L)] + [e]; b = [i for i in range(L) if al[i] in BR][0]; X = K.Set({}, {}, {}, {})
    for i in range(L):
        if i == b: m, t, r = K.bridge(P[i], T[i], P[i + 1]); X = X + K.Set({'MV': m}, {'MV': t}, {'MV': r}, {'MV': ['MV', nm[i], nm[i + 1]]}); continue
        o = i + 1 if i < b else i; u = unit(P[i + 1] - P[i]); a = np.radians(al[i]); p, q = SH[al[i] if al[i] < 90 else 180 - al[i]]; h = LEN[al[i]]/2; w = unit(T[i] - (T[i] @ u)*u); y = h*q*q*abs(np.cos(a))/(np.sin(a)*p*p)
        for W in (w, -w):
            C = P[i] + h*u - y*W; t = np.arctan2((P[i] - C) @ W/q, (P[i] - C) @ u/p)
            if abs(abs(unit(-p*np.sin(t)*u + q*np.cos(t)*W) @ T[i]) - 1) < 1e-7: r = dict(kind='ellipse', C=C, u=u, W=W, p=p, q=q); break
        X = X + K.Set({nm[o]: P[o]}, {nm[o]: T[o]}, {nm[o]: r}, {nm[o]: [nm[o], nm[i] if o == i + 1 else nm[i + 1]]})
    return X

# ---------- фильтр DS-C30: без столкновений, каждый тор в своей клетке, каждое кольцо только в клетках своих каспов ----------
NP = 360; A = np.array([B.A[n] for n in B.n]); T = np.array([B.T[n] for n in B.n]); RB = np.array([K.ring(B.R[n], NP) for n in B.n]); own = np.array([np.min([((RB[i] - B.A[t])**2).sum(1) for t in B.th[n] or [n]], 0) for i, n in enumerate(B.n)]); tree = cKDTree(RB.reshape(-1, 3)); CO = np.array([K.core(a, t, 72) for a, t in zip(A, T)])
def tori_apart(PA, PT):                                                     # быстрый отсев: наименьший зазор между торами
    g = 9.
    for i, (a, t) in enumerate(zip(PA, PT)):
        for b, u in [(A[j], T[j]) for j in np.where(np.linalg.norm(A - a, axis=1) < 2.02)[0]] + [(PA[j], PT[j]) for j in range(i) if np.linalg.norm(PA[j] - a) < 2.02]: g = min(g, K.dist(K.core(a, t, 180), b, u).min() - 1)
        if g < -.003: break
    return g
def fits(X):
    g = q = 9.; nA = np.array([X.A[n] for n in X.n]); R = {n: K.ring(X.R[n], NP) for n in X.n}; allA = np.vstack([A, nA]); alln = B.n + X.n; allT = np.vstack([T, [X.T[n] for n in X.n]])
    for n in X.n:
        for j, m in enumerate(alln):
            if m == n or np.linalg.norm(allA[j] - X.A[n]) > 6: continue
            th = X.th[m] if m in X.th else B.th[m]
            if m not in X.th[n]: g = min(g, K.dist(R[n], allA[j], allT[j]).min() - .5)
            if m not in X.n and n not in th: g = min(g, K.dist(RB[j], X.A[n], X.T[n]).min() - .5)
            if m not in X.n and not set(th) & set(X.th[n]) and np.linalg.norm(RB[j].mean(0) - R[n].mean(0)) < 3: g = min(g, cKDTree(RB[j]).query(R[n])[0].min())
            if m in X.n and m > n and not set(th) & set(X.th[n]): g = min(g, cKDTree(R[m]).query(R[n])[0].min())
            if g <= 0: return g, q
        al = [alln.index(t) for t in X.th[n]]; D = ((R[n][:, None] - allA[None])**2).sum(2); z = np.delete(D, al, 1).min(1) - D[:, al].min(1); q = min(q, z.min())
    for i, n in enumerate(B.n): q = min(q, (((RB[i][:, None] - nA[None])**2).sum(2).min(1) - own[i]).min())
    E = allA[None] - allA[:, None]; L = np.linalg.norm(E, axis=2) + 9*np.eye(len(allA)); t = L/2 - .5 - .5*np.sqrt(np.maximum(0, 1 - np.einsum('ijk,ik->ij', E/L[..., None], allT)**2)); np.fill_diagonal(t, 9); return g, min(q, t.min() + 1e-6)
def run(s, e, L, ways):
    var = [x[:b] + (m,) + x[b:] for x in itertools.product(FORM, repeat=L - 1) for b in range(L) for m in BR]; al = np.repeat(np.array(var), starts, 0); rng = np.random.default_rng(seed); seen = {}; good = []; free = total = 0
    for k in range(0, len(al), 30000):
        x = al[k:k + 30000]; p, f = close(B.A[s], B.T[s], B.A[e], B.T[e], x, rng.random(x.shape)*2*np.pi); i = np.where(f < 1e-10)[0]; total += len(i)
        if len(i) == 0: continue
        As, Ts = chain(B.A[s], B.T[s], x[i], p[i]); P, Tt = np.stack(As, 1), np.stack(Ts, 1); near = np.linalg.norm(P[:, 1:-1, None] - A[None, None], axis=3).min((1, 2)) if L > 1 else 9; me = (np.linalg.norm(P[:, :, None] - P[:, None], axis=3) + 9*np.eye(L + 1)).min((1, 2))
        for j in np.where((near > .99) & (me > .99))[0]:
            v_ = tuple(int(t) for t in x[i[j]]); key = (v_,) + tuple(np.round(P[j, 1:-1].ravel(), 3) + 0.)
            if key not in seen: seen[key] = v_, P[j], Tt[j]
    for v_, P, Tt in seen.values():
        b = [i for i in range(L) if v_[i] in BR][0]; m, t, _ = K.bridge(P[b], Tt[b], P[b + 1])
        if tori_apart(np.vstack([P[1:-1], m]), np.vstack([Tt[1:-1], t])) < -.003: continue
        X = latchers(v_, P, Tt, s, e); g, q = fits(X)
        if g <= 0: continue
        free += 1
        if q <= 0: continue
        Y = B + X; loop = [np.vstack([P, [B.A[n] for n in w]]) for w in ways]; best = max(K.extra(Y, l) for l in loop); fr = K.free(Y, 720); op = []
        for l in loop:                                                      # оценка просвета сверху по нескольким натянутым поверхностям
            a = np.linspace(0, 1, 15); a, h = [y.ravel() for y in np.meshgrid(a, a, indexing='ij')]; base = l[:, None]*(1 - h)[None, :, None] + np.roll(l, -1, 0)[:, None]*h[None, :, None]; r = np.random.default_rng(0).normal(size=(60, 3))*.6; r[0] = 0
            op.append(min(fr((base*(1 - a)[None, :, None] + (l.mean(0) + y)*a[None, :, None]).reshape(-1, 3)).max() for y in r))
        good.append((best, max(op), v_))
    good.sort(reverse=True); print(f'{K.pr(s)} – {K.pr(e)}, звеньев {L}: вариантов формы {len(var)}, стартов {len(al)}, замкнулось {total}; разных и не тесных {len(seen)}, без столкновений {free}, прошло весь фильтр {len(good)}, из них лишний адрес встаёт в {sum(a > 0 for a, *_ in good)}', flush=True)
    for a, o, v_ in good[:6]: print(f'      углы хорд {" ".join(map(str, v_))}°: просвет около {o:.2f}R, запас лишнего адреса {a:+.2f}R²', flush=True)
    return good
if __name__ == '__main__':
    for s, e, w in (('B1', "B1'", (['Qs'], ["Qs'"])), ('N', "N'", (['Qs', 'B1'], ["B1'", "Qs'"]))):
        for L in map(int, sys.argv[4].split(",")) if len(sys.argv) > 4 else (2, 3, 4, 5): run(s, e, L, w)
