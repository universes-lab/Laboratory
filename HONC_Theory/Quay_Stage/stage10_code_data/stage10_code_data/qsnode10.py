"""Stage 10, direction 1: two-sided Qs node - Qs (horn torus at the origin, axis X, own ring of radius R in the YZ plane)
with two identical lambda-molecules coaxial with X at x = +a and (by C2 about Z, same chirality) at x = -a.
(1) lowest admissible a(phi) for one molecule against Qs alone (no arms), 2D-2D refined, 1D-2D exact;
(2) where molecule rings meet the Qs ring (linking with the Qs ring changes), how many at once;
(3) protected links (Lk of molecule rings with the Qs torus core) - the only HONC holding;
(4) clearance between the two molecules; (5) inductive coefficients of the Qs ring with each molecule (stage-8 premises)."""
import numpy as np, sys, json
sys.path.insert(0, '/home/claude/work/stage10')
from common10 import *
from readout8 import mutual
R0 = Rot(Z, -np.pi/2)
QS_T = (np.zeros(3), X.copy()); QS_R = (np.zeros(3), Y.copy(), Z.copy(), 1.0, 1.0, 1.0)        # Qs ring as a 'ring tuple', normal +X
qs_pts = np.outer(np.cos(tt), Y) + np.outer(np.sin(tt), Z)
QS = dict(tori=[QS_T], rings=[QS_R], pts=[qs_pts])
def side(a, phi, s=+1):
    Mr = Rot(X, np.radians(phi)) @ R0
    if s < 0: Mr = Rot(Z, np.pi) @ Mr
    shift = Mr @ (O - O)                                         # molecule centre at the shifted point
    return mol(Mr, np.array([s*a, 0, 0]))
PH = np.arange(0.0, 90.0, 2.0); AM = []
for ph in PH:
    lo, hi = 0.0, 4.0
    for _ in range(28):
        m = 0.5*(lo + hi); g = gap_between(side(m, ph), QS)[0]
        if g > 0: hi = m
        else: lo = m
    AM.append((ph, hi, gap_between(side(hi, ph), QS)[1]))
am = np.array([x[1] for x in AM]); print(f'a_min(phi) against Qs alone: {am.min():.4f} .. {am.max():.4f}; free turning needs a >= {am.max():.4f}')
for x in AM[::5]: print(f'   phi {x[0]:4.0f}: a_min {x[1]:.4f}  ({x[2]})')
meet = []
for k, ph in enumerate(PH):
    prev = None
    for a in am[k] + np.linspace(1e-4, 1.5, 151):
        S = side(a, ph); L = np.array([lk_ellipse(QS_R, R)[0] for R in S['rings']])
        if prev is not None and (L != prev).any():
            meet.append((ph, a, [(j, int(prev[j]), int(L[j])) for j in range(8) if L[j] != prev[j]]))
        prev = L
print(f'molecule ring / Qs ring meeting events above a_min: {len(meet)}; simultaneous rings per event: {sorted(set(len(m[2]) for m in meet))}')
for m in meet[:10]: print(f'   phi {m[0]:4.0f}  a {m[1]:.3f}  rings (j, Lk before -> after): {m[2]}')
k0 = int(np.argmin(am)); S1 = side(am[k0] + 1e-4, PH[k0]); S2 = side(am[k0] + 1e-4, PH[k0], -1)
cores = sorted(set(lk_core(R, QS_T) for R in S1['rings'] + S2['rings']))
print(f'at the lowest pose (phi {PH[k0]:.0f}, a {am[k0]:.4f}): Lk(molecule ring, Qs core) values {cores}; gap between the two molecules {gap_between(S1, S2)[0]:+.4f};'
      f' gap of the mirror molecule to Qs {gap_between(S2, QS)[0]:+.4f}')
# inductive coefficients: Qs ring with each molecule ring; symmetric / antisymmetric patterns of the two molecules
n = 2000; t = np.linspace(0, 2*np.pi, n, endpoint=False)
def disc(R, ph=0.0):
    C, u, W, p, q, sg = R; s_ = t + ph; P = C + np.outer(p*np.cos(s_), u) + np.outer(q*np.sin(s_), W)
    if sg < 0: P = P[::-1]
    D = np.roll(P, -1, 0) - P; return P + 0.5*D, D
qsd = disc(QS_R, np.pi/(3*n)); m1 = np.array([mutual(*qsd, *disc(R)) for R in S1['rings']]); m2 = np.array([mutual(*qsd, *disc(R)) for R in S2['rings']])
print(f'Neumann coefficients Qs ring - molecule (+a): {np.round(m1, 4)}  sum {m1.sum():+.4f}')
print(f'Neumann coefficients Qs ring - molecule (-a): {np.round(m2, 4)}  sum {m2.sum():+.4f}')
print(f'   equal sources on all 16 rings: Qs reads {m1.sum() + m2.sum():+.4f};  opposite on the two sides: {m1.sum() - m2.sum():+.4f}')
json.dump(dict(amin=[(float(a), float(b), c) for a, b, c in AM], meetings=[(float(a), float(b), [list(map(int, p)) for p in c]) for a, b, c in meet],
               m_plus=m1.tolist(), m_minus=m2.tolist()), open('/home/claude/results/stage10_qsnode.json', 'w'))
