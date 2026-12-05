"""Route of one distinguishable state from arm 1 to arm 2 through a lambda-molecule (collar or cap).
State runs along rings at speed v (unit: lengths in R, times in R/v). Route rule (reading R1, [G]): forward along the
ring orientation; at the cusp where the ring is incoming it switches to that torus' own ring; at its own cusp it continues;
at a ring-ring touching point it may pass to the other ring. Contact points from the geometry of stage 2/3."""
import numpy as np
from scipy.spatial import cKDTree
from common import *
from cap import molecule, R0
NR = 4000
def oriented(beta, N=8):
    g = hrf.build(N, beta); t = np.linspace(0, 2*np.pi, NR, endpoint=False); rings = []
    for r in g['rings']:
        P = r['C'] + np.outer(r['p']*np.cos(t), r['u']) + np.outer(r['q']*np.sin(t), r['W'])
        rings.append(P if r['Om'] > 0 else P[::-1])
    A = [np.array(a) for a in g['A']]
    cusp = []                                   # (index of own cusp, index of next cusp) on ring i
    for i, P in enumerate(rings):
        cusp.append((int(np.argmin(np.linalg.norm(P - A[i], axis=1))), int(np.argmin(np.linalg.norm(P - A[(i+1) % N], axis=1)))))
    ds = [np.linalg.norm(np.roll(P, -1, 0) - P, axis=1) for P in rings]
    return rings, cusp, ds, N
def arc(ds, i0, i1):                            # forward arc length from index i0 to i1
    return ds[i0:i1].sum() if i1 >= i0 else ds[i0:].sum() + ds[:i1].sum()
def walk(geo, ring, idx, target_ring, target_idx, max_loops=2):
    rings, cusp, ds, N = geo; L = 0.0; r, k = ring, idx
    for _ in range(N*(max_loops+1)*2):
        own, nxt = cusp[r]
        if r == target_ring:
            # does target come before the next cusp?
            if arc(ds[r], k, target_idx) <= arc(ds[r], k, nxt): return L + arc(ds[r], k, target_idx)
        L += arc(ds[r], k, nxt); r = (r + 1) % N; k = cusp[r][0]
    return np.inf
geo65 = oriented(65.0); rings, cusp, ds, N = geo65
fwd = [arc(ds[i], *cusp[i]) for i in range(N)]; ring_len = ds[0].sum()
Lcyc = sum(fwd)
print(f'beta=65 gluon: ring length {ring_len:.4f} (2*pi = {2*np.pi:.4f}); forward arc cusp->next cusp {fwd[0]:.4f} '
      f'(fraction {fwd[0]/ring_len:.4f}); closed forward route L_cyc = {Lcyc:.3f}')
H = hqs(kmax=3, own_ring=True, nr=NR)
def contact_points(Mg, sg, arm_ring, gring):
    P = rings[gring] @ Mg.T + sg; Q = H['rings'][arm_ring]; d, j = cKDTree(Q).query(P); i = int(np.argmin(d))
    return d[i], i, int(j[i])
# rotating collar at beta = 65: entry from the '-' arm (ring index 3) at phi_A, exit to '+' arm (ring 0)
def best_phi(arm_ring, gr, lo, hi):
    best = (9, None)
    for ph in np.arange(lo, hi, 0.05):
        d, i, j = contact_points(Rot(Y, np.radians(ph)), np.zeros(3), arm_ring, gr)
        if d < best[0]: best = (d, ph, i, j)
    return best
dA, phA, iA, jA = best_phi(3, 0, 5, 10)
print(f'collar entry: - arm first ring touches gluon ring 0 at phi = {phA:.2f} (distance {dA:.4f}); entry index {iA}')
print('   arm side: arc from Qs cusp to contact {:.3f}, from contact to outer cusp {:.3f} (either direction possible)'.format(
      *sorted([arc(np.linalg.norm(np.roll(H['rings'][3], -1, 0) - H['rings'][3], axis=1), 0, jA),
               arc(np.linalg.norm(np.roll(H['rings'][3], -1, 0) - H['rings'][3], axis=1), jA, NR//2)])))
rows = []
for kq in range(0, 4):
    for base, gr0 in ((52.5, 1), (82.5, 1), (52.5, 5), (82.5, 5)):
        gr = (gr0 + 2*kq) % 8; dB, phB, iB, jB = best_phi(0, gr, base - 3 + 90*kq, base + 3 + 90*kq)
        if dB > 0.02: continue
        L = walk(geo65, 0, iA, gr, iB)
        dphi = np.radians(phB - phA)
        for m in (0, 1):
            Lm = L + m*Lcyc; w = dphi/Lm
            rows.append((w, phB, gr, Lm, m))
rows.sort()
wmax = 1/(gluon(65.0)['Rc'] + 1)
print(f'resonant collar spin rates omega_g (units v/R) for entry at phi_A and exit on the + arm; limit C/R_max = {wmax:.3f} (if v = C):')
for w, phB, gr, Lm, m in rows[:12]:
    print(f'   exit at phi={phB:6.2f} on gluon ring {gr}: route length {Lm:7.3f} R, transit {Lm:7.3f} R/v, omega_g = {w:.4f}'
          + ('  (allowed)' if w <= wmax else ''))
# seated, spin-locked cap at beta = 63.49 (a = 1.47, phi = 73.5): static contacts, both arms at once
geo63 = oriented(63.49); rings, cusp, ds, N = geo63
Mc = Rot(X, np.radians(73.5)) @ R0; sc = np.array([1.47, 0, 0])
cont = []
for ar in range(len(H['rings'])):
    for gr in range(8):
        d, i, j = contact_points(Mc, sc, ar, gr); cont.append((d, ar, gr, i))
cont.sort(); print('\nseated cap (beta 63.49, a 1.47, phi 73.5): closest arm-ring / cap-ring pairs:')
for d, ar, gr, i in cont[:4]: print(f'   arm ring {ar} / cap ring {gr}: {d:.4f}')
(d1, a1, g1, i1), (d2, a2, g2, i2) = cont[0], [c for c in cont[1:] if c[1] != cont[0][1]][0]
L12 = walk(geo63, g1, i1, g2, i2); Lc63 = sum(arc(ds[i], *cusp[i]) for i in range(N))
print(f'   route through the cap from ring {g1} (arm ring {a1}) to ring {g2} (arm ring {a2}): {L12:.3f} R; closed cap route {Lc63:.3f} R')
