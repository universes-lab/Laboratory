"""Stage 10, small checks quoted in the note:
(1) cusp occupancy of the empty gluon molecule (A-15 allows at most 3 rings per cusp);
(2) the face of the molecule: axial extreme points of the rings and their distance from the molecule axis, and how that
    distance depends on beta (63.49 is given to two decimals);
(3) closest approach of the molecule rings to the Qs ring on the coaxial path and with a small tilt of Qs;
(4) two-sided Qs node, stage-8 premises: Neumann coefficients of the Qs ring with each molecule at admissible heights."""
import numpy as np, sys, json
sys.path.insert(0, '/home/claude/work/stage10'); sys.path.insert(0, '/home/claude/work/stage8')
exec(open('/home/claude/work/stage10/qsnode10_cage.py').read().split('out = {}')[0])       # side(a, phi, s), qs(alpha, beta)
from readout8 import mutual
from stage6 import Cap
out = {}
M1 = mol(); L = np.array([[lk_core(M1['rings'][j], M1['tori'][k]) for k in range(8)] for j in range(8)])
out['cusp_occupancy'] = (L != 0).sum(0).tolist(); print('rings per cusp:', out['cusp_occupancy'], '; cusps per ring:', (L != 0).sum(1).tolist())
tc = np.linspace(0, 2*np.pi, 20000, endpoint=False); out['tip'] = []
for b in (63.48, 63.485, 63.49, 63.495, 63.50):
    c = Cap(b); Oc = c.TA.mean(0); ax = np.linalg.svd(c.TA - Oc)[2][-1]; ax *= np.sign(ax @ Y)
    P = c.ring(0, tc)[0] - Oc; h = P @ ax; i = np.argmax(np.abs(h)); rad = np.linalg.norm(P[i] - h[i]*ax)
    out['tip'].append((b, float(abs(h[i])), float(rad))); print(f'beta {b}: face tip at axial {abs(h[i]):.5f}, distance from the axis {rad:.6f} R')
def rr(S, Q):
    ax = Q['tori'][0][1]; u, w = Q['rings'][0][1], Q['rings'][0][2]
    return min(np.hypot(P @ ax, np.hypot(P @ u, P @ w) - 1.0).min() for P in S['pts'])
A = np.round(np.arange(1.10, 1.2101, 0.0025), 4); out['approach'] = {}
for al, be in ((0.0, 0.0), (3.0, 22.5)):
    D = [rr(side(a, 0.0), qs(al, be)) for a in A]; G = [gap_between(side(a, 0.0), qs(al, be))[0] for a in A]
    out['approach'][f'{al}_{be}'] = dict(a=A.tolist(), ring_ring=D, body_gap=G)
    k = int(np.argmin(D)); print(f'tilt {al} deg (azimuth {be}): closest ring / Qs-ring approach {D[k]:.2e} R at a {A[k]:.4f}; body gap there {G[k]:+.5f}; min body gap {min(G):+.5f}')
n = 2000; t = np.linspace(0, 2*np.pi, n, endpoint=False)
def disc(R, ph=0.0):
    C, u, W, p, q, sg = R; s = t + ph; P = C + np.outer(p*np.cos(s), u) + np.outer(q*np.sin(s), W)
    if sg < 0: P = P[::-1]
    D = np.roll(P, -1, 0) - P; return P + 0.5*D, D
Q = disc(QS_R, np.pi/(2*n)); out['neumann'] = []
for a in (0.0, 1.0, 1.3, 2.0):
    Mp = [mutual(*Q, *disc(R)) for R in side(a, 0.0)['rings']]; Mm = [mutual(*Q, *disc(R)) for R in side(a, 0.0, -1)['rings']]
    ok = bool(gap_between(side(a, 0.0), side(a, 0.0, -1))[0] > 0 and gap_between(side(a, 0.0), qs())[0] > 0)
    out['neumann'].append(dict(a=a, plus=Mp, minus_sum=float(sum(Mm)), two_sided_admissible=ok))
    print(f'a {a}: coefficients (+a side) {np.round(Mp, 4)}, sum {sum(Mp):+.4f}; (-a side) sum {sum(Mm):+.4f}; two-sided admissible {ok}')
json.dump(out, open('/home/claude/results/stage10_extras.json', 'w'))
