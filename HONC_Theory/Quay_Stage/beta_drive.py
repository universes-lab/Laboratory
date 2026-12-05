"""(1) Rotation capacity of a gluon spinning at its limit as a function of beta:
W_max(beta) = omega_max * sum r^2, omega_max = C / R_max, R_max = Rc + R (outer radius), sum r^2 over the 8 solid tori
(uniform, Monte Carlo) about the gluon axis (G13 form, [G]). (2) Contact onset at the collar centre: smallest
ring-ring distance between gluon rings and the arm rings over spin (step 0.1 deg) versus beta."""
import numpy as np
from scipy.spatial import cKDTree
from common import *
rng = np.random.default_rng(3)
def torus_points(c, ax, n=20000):
    ax = ax/np.linalg.norm(ax); e1 = np.cross(ax, X); e1 = e1/np.linalg.norm(e1) if np.linalg.norm(e1) > 1e-6 else np.cross(ax, Z); e2 = np.cross(ax, e1)
    P = []
    while len(P) < n:
        q = rng.uniform(-1, 1, (n, 3)); rho = np.hypot(q[:, 0], q[:, 1]); ok = (rho - A)**2 + q[:, 2]**2 <= B**2
        P.extend(q[ok])
    q = np.array(P[:n]); return c + np.outer(q[:, 0], e1) + np.outer(q[:, 1], e2) + np.outer(q[:, 2], ax)
print(' beta   Rc     R_max   <r^2>/torus   W_max = sum r^2 / R_max (per torus, C=1)')
W = []
for beta in (61, 62, 63, 63.49, 64, 64.5, 64.8, 65, 66, 67, 68, 70, 71.3):
    G = gluon(beta, 200); r2 = np.mean([np.mean(np.hypot(P[:, 0], P[:, 2])**2) for P in (torus_points(c, a) for c, a in G['tori'])])
    Rm = G['Rc'] + 1.0; W.append((beta, G['Rc'], Rm, r2, r2/Rm))
    print(f' {beta:5.2f}  {G["Rc"]:.4f}  {Rm:.4f}  {r2:.4f}       {r2/Rm:.4f}')
print('W_max monotonic decreasing in beta:', all(W[i][4] > W[i+1][4] for i in range(len(W)-1)))
print('\ncontact onset at the centre (collar, y = 0): smallest gluon-ring / arm-ring distance over spin')
H = hqs(kmax=3, own_ring=True, nr=1500); tr = cKDTree(np.vstack(H['rings']))
for beta in (63.49, 64.0, 64.5, 64.8, 65.0, 65.2, 65.5):
    G = gluon(beta, 1500); best = (9, 0)
    for ph in np.arange(0, 45, 0.1):
        M = Rot(Y, np.radians(ph)); d = tr.query(np.vstack([r @ M.T for r in G['rings']]))[0].min()
        if d < best[0]: best = (d, ph)
    print(f'   beta={beta:5.2f}: min ring-ring {best[0]:+.4f} at phi {best[1]:.1f}', flush=True)
