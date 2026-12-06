"""Stage 10, Qs node: is the nested pose (Qs inside the empty gluon molecule) closed off from the outside?
Along the common axis one molecule is admissible for a in [0, 1.14] and [1.17, 3] (qsnode10_scan).  Here:
(1) the blocking window in detail: exact gap and the pair responsible, a step 0.0025 (phi 0 and 22.5);
(2) which molecule points enter the Qs body there (radius from the axis, axial position);
(3) leak test: tilt the Qs by alpha about an axis in its equatorial plane (azimuth beta) and slide along the axis through
    a in [0.60, 1.40]; if a tilted slide is admissible all the way, the nested pose connects to the outside."""
import numpy as np, sys, json
sys.path.insert(0, '/home/claude/work/stage10')
from common10 import *
R0 = Rot(Z, -np.pi/2)                                   # same construction as qsnode10.py (copied: that file runs its scan on import)
QS_T = (np.zeros(3), X.copy()); QS_R = (np.zeros(3), Y.copy(), Z.copy(), 1.0, 1.0, 1.0)
qs_pts = np.outer(np.cos(tt), Y) + np.outer(np.sin(tt), Z)
def side(a, phi, s=+1):
    Mr = Rot(X, np.radians(phi)) @ R0
    if s < 0: Mr = Rot(Z, np.pi) @ Mr
    return mol(Mr, np.array([s*a, 0, 0]))
def qs(alpha=0.0, beta=0.0):
    u = np.cos(np.radians(beta))*Y + np.sin(np.radians(beta))*Z; M = Rot(u, np.radians(alpha))
    return dict(tori=[(np.zeros(3), M @ X)], rings=[(np.zeros(3), M @ Y, M @ Z, 1.0, 1.0, 1.0)], pts=[qs_pts @ M.T])
out = {}
for ph in (0.0, 22.5):
    A = np.round(np.arange(1.12, 1.1901, 0.0025), 4); G = [gap_between(side(a, ph), qs()) for a in A]
    out[f'window_{ph}'] = [(float(a), float(g[0]), g[1]) for a, g in zip(A, G)]
    neg = [(a, g) for a, g in zip(A, G) if g[0] <= 0]
    print(f'phi {ph}: blocked a in [{neg[0][0]:.4f}, {neg[-1][0]:.4f}]; deepest {min(g[0] for _, g in neg):+.5f}; pairs {sorted(set(g[1] for _, g in neg))}')
S = side(1.155, 0.0)
for j, P in enumerate(S['pts']):
    d = tor_dist(P, np.zeros(3), X); k = np.argmin(d)
    if d[k] < 0.02: print(f'   a 1.155: ring {j} nearest point to the Qs body: signed distance {d[k]:+.5f}, radius from axis {np.hypot(P[k,1], P[k,2]):.4f}, axial {P[k,0]:+.4f}')
for i, (c, ax) in enumerate(S['tori']):
    d = tor_dist(qs_pts, c, ax).min()
    if d < 0.02: print(f'   a 1.155: molecule torus {i} vs Qs ring: {d:+.5f}')
# leak test
AS = np.round(np.arange(0.60, 1.4001, 0.01), 3); res = []
for al in (0.5, 1.0, 2.0, 3.0, 5.0, 8.0):
    for be in (0.0, 11.25, 22.5, 33.75):
        g = np.array([gap_between(side(a, 0.0), qs(al, be))[0] for a in AS])
        res.append((al, be, float(g.min()), float(AS[np.argmin(g)]), bool((g > 0).all())))
        print(f'tilt {al:4.1f} deg about azimuth {be:5.2f}: slide a 0.60 -> 1.40 min gap {g.min():+.5f} at a {AS[np.argmin(g)]:.2f}; open passage: {bool((g > 0).all())}')
out['leak'] = res
# tilting in place at both ends of a passage (is the tilt itself admissible from the untilted pose?)
for a in (0.60, 1.40):
    for al in np.arange(0.0, 8.01, 0.5):
        g = gap_between(side(a, 0.0), qs(al, 0.0))[0]
        if g <= 0: print(f'   at a {a}: tilting about azimuth 0 blocked at alpha {al}'); break
    else: print(f'   at a {a}: tilting 0 -> 8 deg about azimuth 0 admissible throughout')
json.dump(out, open('/home/claude/results/stage10_qsnode_cage.json', 'w'))
