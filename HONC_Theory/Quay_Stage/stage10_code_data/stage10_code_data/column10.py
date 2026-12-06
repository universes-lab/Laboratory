"""Stage 10, direction 2: gluon column - two (then three) rigid copies of the empty 8-ring lambda-molecule on a common axis.
Relative pose of copy 2: 'screw' = Rot(axis, psi) then shift d along the axis; 'flip' = Rot(axis, psi) Rot(perp, pi) then shift.
For each relation: (1) lowest admissible separation d_min(psi) (2D-2D refined, 1D-2D exact; ring-ring allowed);
(2) ring-ring linking between the copies above d_min: where pairs of rings meet, how many at once, at what angle;
(3) protected links between copies (Lk of a ring with a torus core of the other copy) - the only HONC holding;
(4) third copy by the same relation: clearance with the first; (5) inductive collective modes (stage-8 premises)."""
import numpy as np, sys, json
sys.path.insert(0, '/home/claude/work/stage10')
from common10 import *
from readout8 import mutual
ax0 = AXM; perp = np.cross(ax0, X); perp /= np.linalg.norm(perp)
def Rax(v, a):
    v = v/np.linalg.norm(v); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + np.sin(a)*K + (1 - np.cos(a))*K @ K
M1 = mol()
ext = np.array([(P - 0) @ ax0 for P in M1['pts']]); print(f'molecule axis {np.round(ax0, 4)}; ring extent along the axis: {ext.min():.3f} .. {ext.max():.3f}')
up = [j for j in range(8) if (M1['pts'][j] @ ax0).max() > 0.5*ext.max()]; print('rings reaching the upper face:', up)
def copy2(mode, d, psi):
    Mr = Rax(ax0, np.radians(psi)) @ (Rax(perp, np.pi) if mode == 'flip' else np.eye(3)); return mol(Mr, d*ax0), Mr
out = {}
for mode in ('screw', 'flip'):
    PS = np.arange(0.0, 90.0, 2.0); DM = []
    for ps in PS:
        lo, hi = 0.0, 5.0
        for _ in range(28):
            m = 0.5*(lo + hi); g = gap_between(M1, copy2(mode, m, ps)[0])[0]
            if g > 0: hi = m
            else: lo = m
        DM.append((ps, hi, gap_between(M1, copy2(mode, hi, ps)[0])[1]))
    dmin = np.array([x[1] for x in DM]); print(f'\n[{mode}] d_min(psi): {dmin.min():.4f} .. {dmin.max():.4f}; free sliding along the axis needs d >= {dmin.max():.4f}')
    for x in DM[::5]: print(f'   psi {x[0]:4.0f}: d_min {x[1]:.4f}  ({x[2]})')
    # ring-ring linking between copies on a (psi, d) grid above d_min
    meet = []
    for k, ps in enumerate(PS):
        Ds = dmin[k] + np.linspace(1e-4, 1.5, 151); prev = None
        for d in Ds:
            A2, _ = copy2(mode, d, ps)
            L = np.array([[lk_ellipse(M1['rings'][i], A2['rings'][j])[0] for j in range(8)] for i in range(8)])
            if prev is not None and (L != prev).any():
                pairs = [(i, j, int(prev[i, j]), int(L[i, j])) for i in range(8) for j in range(8) if L[i, j] != prev[i, j]]
                meet.append((ps, d, pairs))
            prev = L
        if k == 0:
            A2, _ = copy2(mode, dmin[0] + 1e-4, ps)
            L0 = np.array([[lk_ellipse(M1['rings'][i], A2['rings'][j])[0] for j in range(8)] for i in range(8)])
            print(f'   linking of copy-1 rings with copy-2 rings at psi=0, d=d_min: nonzero entries {int((L0 != 0).sum())}')
    print(f'   ring-ring meeting events above d_min (psi grid 2 deg, d step 0.01): {len(meet)}; groups of simultaneous pairs:',
          sorted(set(len(m[2]) for m in meet)))
    for m in meet[:12]: print(f'      psi {m[0]:4.0f}  d {m[1]:.3f}  pairs (i, j, Lk before -> after): {m[2]}')
    out[mode] = dict(dmin=[(float(a), float(b), c) for a, b, c in DM], meetings=[(float(a), float(b), [list(map(int, p)) for p in c]) for a, b, c in meet])
    # protected links between copies: Lk(ring of one copy, core of a torus of the other) at the lowest admissible pose
    k0 = int(np.argmin(dmin)); A2, Mr = copy2(mode, dmin[k0] + 1e-4, PS[k0])
    cores = sorted(set([lk_core(R, T) for R in M1['rings'] for T in A2['tori']] + [lk_core(R, T) for R in A2['rings'] for T in M1['tori']]))
    own = sorted(set(lk_core(M1['rings'][j], M1['tori'][t]) for j in range(8) for t in range(8)))
    print(f'   at the lowest admissible pose (psi {PS[k0]:.0f}, d {dmin[k0]:.4f}): Lk(ring, core of the OTHER copy) takes values {cores}; inside one copy {own}')
    # third copy by the same relation
    A3 = mol(Mr @ Mr, (dmin[k0] + 1e-4)*ax0 + Mr @ ((dmin[k0] + 1e-4)*ax0)) if mode == 'screw' else mol(Mr @ Mr, 2*(dmin[k0] + 1e-4)*ax0)
    print(f'   third copy by the same relation: gap to copy 1 = {gap_between(M1, A3)[0]:+.4f}, to copy 2 = {gap_between(A2, A3)[0]:+.4f}')
json.dump(out, open('/home/claude/results/stage10_column.json', 'w'))
# (5) inductive collective modes of the column at the lowest screw pose (stage-8 premises, illustrative thickness a/R = 1e-3)
k0 = int(np.argmin([x[1] for x in out['screw']['dmin']])); ps0, d0 = out['screw']['dmin'][k0][0], out['screw']['dmin'][k0][1] + 1e-4
A2, _ = copy2('screw', d0, ps0); n = 2000; t = np.linspace(0, 2*np.pi, n, endpoint=False)
def disc(R, ph=0.0):
    C, u, W, p, q, sg = R; s = t + ph; P = C + np.outer(p*np.cos(s), u) + np.outer(q*np.sin(s), W)
    if sg < 0: P = P[::-1]
    D = np.roll(P, -1, 0) - P; return P + 0.5*D, D
rings = [disc(R, (j % 2)*np.pi/n) for j, R in enumerate(M1['rings'])] + [disc(R, ((j + 1) % 2)*np.pi/n + np.pi/(2*n)) for j, R in enumerate(A2['rings'])]
Mm = np.zeros((16, 16))
for i in range(16):
    for j in range(i + 1, 16): Mm[i, j] = Mm[j, i] = mutual(*rings[i], *rings[j])
Ls = np.log(8/1e-3) - 2
e1 = np.linalg.eigvalsh(Mm[:8, :8] + Ls*np.eye(8)); e2 = np.linalg.eigvalsh(Mm + Ls*np.eye(16))
print(f'\ninductive modes (stage-8 premises, a/R = 1e-3): single copy {np.round(e1, 3)}')
print(f'   column of two: {np.round(e2, 3)}')
print(f'   sum of |mutual| between copies {np.abs(Mm[:8, 8:]).sum():.4f}; largest inter-copy coefficient {np.abs(Mm[:8, 8:]).max():.4f}; within a copy (neighbours) {Mm[0, 1]:.4f}')
np.save('/home/claude/results/stage10_column_mutual.npy', Mm)
