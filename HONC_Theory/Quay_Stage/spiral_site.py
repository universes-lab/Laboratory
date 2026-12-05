"""Can a gluon bead sit on a bent site of a planar (spiral) arm? Arm tori axes along X; the arm lies in the YZ plane
and turns by delta at the torus at the origin. Bead centred at the origin, axis in the YZ plane at angle a from Y
(scanned), spin about its axis scanned. Straight continuation two links on each side."""
import numpy as np
from common import *
def bent_arm(delta, nr=500):
    t = np.linspace(0, 2*np.pi, nr, endpoint=False); e1 = Y; e2 = np.cos(delta)*Y + np.sin(delta)*Z
    tori = [(np.zeros(3), X)] + [(-2*k*e1, X) for k in (1, 2)] + [(2*k*e2, X) for k in (1, 2)]
    rings = []
    for k in (0, 1):
        c = -(2*k + 1)*e1; rings.append(c + np.outer(np.cos(t), e1) + np.outer(np.sin(t), X))
        c = (2*k + 1)*e2; rings.append(c + np.outer(np.cos(t), -e2) + np.outer(np.sin(t), X))
    return dict(tori=tori, rings=rings, own=None)
for beta in (63.49, 65.0):
    G = gluon(beta, 500)
    for dd in (0, 5, 10, 15, 20, 30):
        P = Pair(bent_arm(np.radians(dd)), G); best = (-9, 0, 0)
        for a in np.arange(-5, dd + 5.1, 2.5):                 # bead axis angle from Y toward Z (deg)
            Mb = Rot(X, np.radians(a))                          # rotates Y toward Z
            for ph in np.arange(0, 90, 3):
                g = P.gap(Mb @ Rot(Y, np.radians(ph)), np.zeros(3))[0]
                if g > best[0]: best = (g, a, ph)
        print(f'beta={beta}: bend {dd:2d} deg -> best bead gap {best[0]:+.3f} (axis at {best[1]:.1f} deg, spin {best[2]:.0f})', flush=True)
