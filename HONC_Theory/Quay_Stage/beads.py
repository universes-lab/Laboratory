"""Several gluon rings threaded on one straight arm ('necklace'): first-contact distance D_c between two
coaxial gluons (rotation 0 or 45 deg about the axis), and whether two gluons at axial spacing 2kR
can sit on one arm with the arm clear of both. beta = 63.49 and 65 (sliding/threading region)."""
import numpy as np
from hqs_geom import gluon, glu_lists, arm, gap, Y
def Rot(ax, ang):
    ax = np.asarray(ax, float)/np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + np.sin(ang)*K + (1-np.cos(ang))*K@K
for bdeg in (63.49, 65.0):
    g = gluon(bdeg, 700); GT, GR = glu_lists(g)
    for rot in (0.0, 45.0):
        M = Rot(Y, np.radians(rot))
        def gg(D):
            BT = [(c @ M.T + D*Y, t @ M.T) for c, t in GT]; BR = [r @ M.T + D*Y for r in GR]
            return gap(GT, GR, BT, BR)[0], BT, BR
        lo, hi = 0.3, 4.0
        for _ in range(30):
            mid = (lo+hi)/2
            if gg(mid)[0] > 0: hi = mid
            else: lo = mid
        print(f'beta={bdeg}: coaxial pair, rotation {rot:4.1f} deg: first contact D_c = {hi:.3f} R', flush=True)
        for k in (1, 2, 3):
            D = 2*k
            g2, BT, BR = gg(D)
            if g2 <= 0: print(f'   spacing {D} R: gluons collide ({g2:+.3f})'); continue
            best = -9
            for psi in np.radians(np.arange(0, 45.1, 5)):
                for y0 in np.arange(0, 2, 0.1):
                    Tl, Rl = arm(y0, psi, -4, 6, 300)
                    best = max(best, min(gap(Tl, Rl, GT, GR)[0], gap(Tl, Rl, BT, BR)[0]))
            print(f'   spacing {D} R: gluons clear ({g2:+.3f}); best arm gap through both {best:+.3f}', flush=True)
