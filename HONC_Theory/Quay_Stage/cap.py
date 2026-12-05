"""'Cap': a lambda-molecule coaxial with the Qs axis (X), centred at (a, 0, 0), spin phi about X.
C2 about X is a symmetry of the cap (with ring orientation) for any phi and of the C2-type H-Qs, so the whole
stays C2-symmetric. For each phi: first-contact height a_c and the touching pairs (both arms by symmetry)."""
import numpy as np
from scipy.spatial import cKDTree
from common import *
def molecule(N, beta, nr=500):
    g = hrf.build(N, beta); t = np.linspace(0, 2*np.pi, nr, endpoint=False); rings = []
    for r in g['rings']:
        P = r['C'] + np.outer(r['p']*np.cos(t), r['u']) + np.outer(r['q']*np.sin(t), r['W'])
        rings.append(P if r['Om'] > 0 else P[::-1])
    return dict(tori=[(np.array(a), np.array(T)/np.linalg.norm(T)) for a, T in zip(g['A'], g['T'])], rings=rings, Rc=g['Rc'])
R0 = Rot(Z, -np.pi/2)                      # molecule axis Y -> X
def pose(a, phi): return Rot(X, np.radians(phi)) @ R0, np.array([a, 0., 0.])
def touching(H, Gm, M, s, near=0.01):
    GR = [r @ M.T + s for r in Gm['rings']]; GT = [(c @ M.T + s, ax @ M.T) for c, ax in Gm['tori']]; out = []
    Hr = [(r, ('arm+' if r[:, 1].mean() > 0 else 'arm-')) for r in H['rings']] + [(H['own'], 'Qs ring')]
    for R, nm in Hr:
        for j, Q in enumerate(GR): out.append((cKDTree(Q).query(R)[0].min(), f'{nm} / cap ring {j}'))
        for j, (c, ax) in enumerate(GT): out.append((tor_dist(R, c, ax).min(), f'{nm} / cap torus {j}'))
    for j, Q in enumerate(GR):
        for c, ax in H['tori']: out.append((tor_dist(Q, c, ax).min(), f'cap ring {j} / torus y={c[1]:+.0f}'))
    for (c, ax) in GT:
        S = tor_surface(c, ax)
        for c2, ax2 in H['tori']: out.append((tor_dist(S, c2, ax2).min(), f'cap torus / torus y={c2[1]:+.0f}'))
    out.sort(); m = out[0][0]; return [o for o in out if o[0] < m + near]
if __name__ == "__main__":
  H = hqs(kmax=3, own_ring=True)
  for N, beta in ((8, 63.49), (8, 65.0), (4, 65.0)):
    Gm = molecule(N, beta); P = Pair(H, Gm); rows = []
    for phi in np.arange(0, 90 if N == 8 else 180, 7.5):
        lo, hi = 0.0, 4.0
        for _ in range(26):
            m = (lo+hi)/2
            if P.gap(*pose(m, phi))[0] > 0: hi = m
            else: lo = m
        rows.append((phi, hi))
    amin = min(rows, key=lambda r: r[1]); amax = max(rows, key=lambda r: r[1])
    print(f'N={N}, beta={beta}: first-contact height a_c over spin: {amin[1]:.3f} (phi {amin[0]:.1f}) .. {amax[1]:.3f} (phi {amax[0]:.1f})')
    for phi, a in (amin, amax):
        lst = touching(H, Gm, *pose(a, phi))
        print(f'   phi={phi:5.1f}, a={a:.3f}: ' + '; '.join(f'{t} ({d:+.3f})' for d, t in lst[:6]))
