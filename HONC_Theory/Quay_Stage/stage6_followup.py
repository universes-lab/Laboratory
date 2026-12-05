"""Stage 6 follow-up for the Topologist: (1) does any cap ring pass through a cusp of an H2 torus along the paths of stage 6?
(2) Lk of every cap ring with the core circle of the arm tori y = +-2 (the linking that a latch would need);
(3) which radius stands behind 'Omega* rho = 0.333 C': the largest distance of the running state's route from the cap axis,
against the outermost point of the assembly."""
import numpy as np, sys, csv
sys.path.insert(0, '/home/claude/work/hqs6')
from stage6 import *
cap = Cap(63.49); H = hqs(kmax=3, own_ring=True); cusps = [c for c, ax in H['tori']]       # horn torus: cusp at the centre
am = list(csv.DictReader(open('/home/claude/results/stage6_amin_beta63.49.csv')))
PHf = np.array([float(r['phi_deg']) for r in am]); AMf = np.array([float(r['a_min']) for r in am])
tt = np.linspace(0, 2*np.pi, 3000, endpoint=False)
def core_lk(j, M, s, yc):                        # core circle of torus at (0,yc,0), axis X, radius A = 0.5: disk in plane x = 0
    L = 0
    for t in cap.plane_roots(j, M, s, X, 0.0):
        P, D = cap.ring(j, t, M, s); P, D = P[0], D[0]
        if np.linalg.norm(P - np.array([0., yc, 0.])) < TA: L += int(np.sign(D @ X))
    return L
for lab, path in (('fixed a = 1.7141', lambda p: 1.7141), ('riding path a_min(phi)', lambda p: float(np.interp(p % 90, PHf, AMf)) + 1e-4)):
    dmin, lks = np.inf, set()
    for ph in np.arange(0, 90, 0.5):
        M, s = pose(path(ph), ph)
        for j in range(cap.N):
            P, _ = cap.ring(j, tt, M, s)
            for c in cusps: dmin = min(dmin, np.linalg.norm(P - c, axis=1).min())
            for yc in (-2., 2.): lks.add(core_lk(j, M, s, yc))
    print(f'{lab:24s}: smallest distance of any cap ring to any H2 cusp {dmin:.4f} R; Lk(cap ring, arm core y=+-2) takes values {sorted(lks)}')
segs, Larc = cap_cycle(cap); o = cap.TA.mean(0); ax = np.linalg.svd(cap.TA - o)[2][-1]
pts = np.vstack(segs) - o; rho_route = np.linalg.norm(pts - np.outer(pts @ ax, ax), axis=1).max()
allp = np.vstack([cap.ring(j, tt)[0] for j in range(cap.N)]) - o; rho_rings = np.linalg.norm(allp - np.outer(allp @ ax, ax), axis=1).max()
Rc = cap.g['Rc']; Om = 0.163348
print(f'R_c (torus centres) = {Rc:.4f}; largest rho on the running route = {rho_route:.4f}; on the whole rings = {rho_rings:.4f}; assembly rim R_c + R = {Rc + 1:.4f}')
print(f'at Omega*_D3 = {Om}: Omega*rho_route = {Om*rho_route:.4f} C (stage 6 number); Omega*(R_c + R) = {Om*(Rc + 1):.4f} C (assembly rim, stage-3 measure)')
