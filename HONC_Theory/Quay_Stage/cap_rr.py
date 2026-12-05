"""Cap: can ring-ring contacts with the arms occur at admissible poses (all other gaps >= 0)?
Scan (a, phi); report the smallest ring-ring distance among admissible poses with total gap >= -0.002."""
import numpy as np
from scipy.spatial import cKDTree
from common import *
from cap import molecule, pose
H = hqs(kmax=3, own_ring=True)
for beta in (63.49, 65.0):
    Gm = molecule(8, beta); P = Pair(H, Gm); armR = np.vstack(H['rings']); tr = cKDTree(armR); best = (9, None)
    for phi in np.arange(0, 90, 1.5):
        for a in np.arange(1.38, 2.2, 0.01):
            M, s = pose(a, phi); g = P.gap(M, s)
            if g[0] < -0.002: continue
            rr = tr.query(np.vstack([r @ M.T + s for r in Gm['rings']]))[0].min()
            if rr < best[0]: best = (rr, (a, phi, g[0], g[1]))
            break                          # lowest admissible a at this phi is the seated one
    print(f'beta={beta}: seated cap, smallest ring-ring distance to arm rings {best[0]:.3f} at a={best[1][0]:.2f}, '
          f'phi={best[1][1]:.1f} (limiting contact {best[1][3]}, {best[1][2]:+.3f})', flush=True)
