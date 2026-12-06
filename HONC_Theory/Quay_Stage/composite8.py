"""Stage 8, central goal: how a composite inherits and transforms the temporal properties of its rings.
Composite = closed 8-ring lambda-molecule (beta = 63.49), rings oriented as in stage 4-6.
Native rule (see readout8.py): each ring's own motion fixes its reading Gamma_i (boundary value of s_A on its locus);
the medium is passive, so the field is that of effective sources I_j on the rings:  Gamma = L I,  I = L^-1 Gamma,
L_ij = Neumann mutual coefficient (i != j), L_ii = R (ln(8R/a) - c_p).
What third parties see is set by I (the effective sources), not by Gamma: the composite's external signature
(moment m = sum_i I_i S_i n_i) is the inherited/transformed property. Its dependence on a is the lower scale entering."""
import numpy as np, sys, csv
sys.path.insert(0, '/home/claude/work/hqs6'); sys.path.insert(0, '/home/claude/work/stage8')
from stage6 import Cap
from readout8 import mutual
cap = Cap(63.49); N = cap.N; n = 3000
tt = np.linspace(0, 2*np.pi, n, endpoint=False)
rings = []
for j in range(N):
    ph = (j % 2)*np.pi/n                                   # stagger samples of neighbours (they share a cusp point)
    P, _ = cap.ring(j, tt + ph)
    if cap.sg[j] < 0: P = P[::-1].copy()                  # traverse along the ring's own orientation
    D = np.roll(P, -1, 0) - P
    rings.append((P + 0.5*D, D))
Mmut = np.zeros((N, N))
for i in range(N):
    for j in range(i + 1, N):
        Mmut[i, j] = Mmut[j, i] = mutual(*rings[i], *rings[j])
print('mutual coefficients M_ij / R (first row):', np.round(Mmut[0], 4))
# geometry for the moment: oriented normal and area of each ring
nrm = []
for P, D in rings:
    c = P.mean(0); a = 0.5*np.cross(P - c, D).sum(0); nrm.append(a)
nrm = np.array(nrm); print('ring areas:', np.round(np.linalg.norm(nrm, axis=1), 4), ' (pi =', round(np.pi, 4), ')')
rows = []
for a in (0.1, 0.03, 0.01, 1e-3, 1e-4, 1e-6):
    for cp in (2.0, 1.75):
        L = Mmut + np.eye(N)*(np.log(8/a) - cp); ev, V = np.linalg.eigh(L)
        I = np.linalg.solve(L, np.ones(N))                 # every ring reads +1 along its own orientation
        m = (I[:, None]*nrm).sum(0); m1 = np.pi/(np.log(8/a) - cp)    # a single ring with the same reading
        rows.append((a, cp, ev.min(), ev.max(), ev.max()/ev.min(), np.linalg.norm(m), m1, I.mean()))
        if cp == 2.0:
            print(f'a/R={a:7.0e}: L_self={np.log(8/a)-cp:6.3f}  eigenvalues {ev.min():.3f} .. {ev.max():.3f} (ratio {ev.max()/ev.min():.4f});'
                  f'  effective source per ring {I.mean():.4f} (single ring {1/(np.log(8/a)-cp):.4f});  |moment| {np.linalg.norm(m):.4f} (single ring {m1:.4f})')
ev, V = np.linalg.eigh(Mmut); print('eigenvalues of the mutual part alone:', np.round(ev, 4))
for k in (0, N - 1):
    print(f'   mode {k}: pattern', np.round(V[:, k]/np.abs(V[:, k]).max(), 3))
with open('/home/claude/results/stage8_composite.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['a_over_R', 'c_p', 'eig_min', 'eig_max', 'eig_ratio', 'moment_composite', 'moment_single_ring', 'mean_effective_source'])
    [w.writerow([f'{x:.6g}' for x in r]) for r in rows]
np.save('/home/claude/results/stage8_mutual_matrix.npy', Mmut)
