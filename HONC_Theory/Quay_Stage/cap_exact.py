"""Exact ring-ring contact of the cap with the first rings of both arms, no penetration of any other pair.
Cap: lambda-molecule (N = 8) coaxial with the Qs axis X, centre (a, 0, 0), spin phi; its own beta is a free parameter.
Contact rings: cap ring j and the first ring of the '-' arm; the '+' arm contact follows by C2 about X.
Search: coarse (a, phi, beta) scan, then continuous refinement (scipy) of the curve-curve distance; all other pairs
are checked with fine sampling plus local refinement of the minimum."""
import numpy as np, sys
from scipy.optimize import minimize, minimize_scalar
from scipy.spatial import cKDTree
from common import *
from cap import R0
def capgeo(beta, N=8):
    g = hrf.build(N, beta); return g
def pose(a, phi): return Rot(X, np.radians(phi)) @ R0, np.array([a, 0., 0.])
def cap_ring(g, j, M, s):
    r = g['rings'][j]; C, u, W, p, q = r['C'], r['u'], r['W'], r['p'], r['q']; Om = r['Om']
    f = lambda t: M @ (C + p*np.cos(t)*u + q*np.sin(t)*W) + s
    df = lambda t: Om*(M @ (-p*np.sin(t)*u + q*np.cos(t)*W))
    return f, df
def arm_ring(side):            # first ring of the arm; forward = increasing t (C2-type H2: tangent +X at the Qs cusp)
    c = np.array([0., side, 0.]); e = -side*Y
    return (lambda t: c + np.cos(t)*e + np.sin(t)*X), (lambda t: -np.sin(t)*e + np.cos(t)*X)
T = np.linspace(0, 2*np.pi, 3000, endpoint=False)
def rr_min(g, M, s, side=-1):
    fa, _ = arm_ring(side); PA = np.array([fa(t) for t in T]); tr = cKDTree(PA); best = (9, None)
    for j in range(8):
        f, _ = cap_ring(g, j, M, s); PC = np.array([f(t) for t in T]); d, i = tr.query(PC); k = int(np.argmin(d))
        if d[k] < best[0]: best = (d[k], (j, T[k], T[i[k]]))
    j, t0, u0 = best[1]; f, _ = cap_ring(g, j, M, s)
    res = minimize(lambda v: np.sum((f(v[0]) - fa(v[1]))**2), [t0, u0], method='Nelder-Mead', options=dict(xatol=1e-10, fatol=1e-16, maxiter=4000))
    return np.sqrt(res.fun), j, res.x
H = hqs(kmax=3, own_ring=True, nr=3000)
HT = H['tori']; first = [0, 3]                       # indices of the first rings of '+' and '-' arms in H['rings']
def others(g, M, s):
    """min signed gap over all pairs except (cap ring, first arm ring)."""
    CT = [(M @ np.array(c) + s, M @ (np.array(t)/np.linalg.norm(t))) for c, t in zip(g['A'], g['T'])]
    CR = [np.array([cap_ring(g, j, M, s)[0](t) for t in T]) for j in range(8)]
    out = []
    for c, ax in CT:
        S = tor_surface(c, ax, 70)
        for c2, ax2 in HT:
            if np.linalg.norm(c - c2) < 2.1: out.append((tor_dist(S, c2, ax2).min(), 'cap torus/H torus'))
        for k, R in enumerate(H['rings']): out.append((tor_dist(R, c, ax).min(), f'H ring {k}/cap torus'))
        out.append((tor_dist(H['own'], c, ax).min(), 'Qs ring/cap torus'))
    for j, R in enumerate(CR):
        for c2, ax2 in HT: out.append((tor_dist(R, c2, ax2).min(), f'cap ring {j}/H torus y={c2[1]:+.0f}'))
        trR = cKDTree(R)
        for k, Rh in enumerate(H['rings']):
            if k in first: continue
            out.append((trR.query(Rh)[0].min(), f'cap ring {j}/H ring {k}'))
        out.append((trR.query(H['own'])[0].min(), f'cap ring {j}/Qs ring'))
    out.sort(); return out[0]
if __name__ == '__main__':
    found = []
    for beta in [float(b) for b in sys.argv[1:]] or [63.49]:
        g = capgeo(beta)
        for phi in np.arange(0, 90, 1.0):
            # minimise ring-ring distance over a for this phi
            fun = lambda a: rr_min(g, *pose(a, phi))[0]
            r = minimize_scalar(fun, bounds=(1.25, 2.0), method='bounded', options=dict(xatol=1e-6))
            if r.fun > 2e-3: continue
            a = r.x; d, j, tu = rr_min(g, *pose(a, phi)); o = others(g, *pose(a, phi))
            found.append((o[0], beta, phi, a, d, j, o[1]))
            print(f'beta={beta:6.2f} phi={phi:5.1f}: ring-ring min over a = {d:.2e} at a={a:.5f} (cap ring {j}); other pairs min {o[0]:+.4f} ({o[1]})', flush=True)
    ok = [f for f in found if f[0] >= 0]
    print('\nadmissible exact contacts:', len(ok))
    for f in sorted(ok, reverse=True)[:8]: print('   ', f)
