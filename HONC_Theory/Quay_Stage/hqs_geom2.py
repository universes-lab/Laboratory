"""(a) gluon-collared H-Qs with the Qs axis along a C2' axis of the gluon (psi = 0, symmetric case);
(b) two gluon rings linked like chain links (Hopf): ring A rotated 90 deg, its centre-circle passing
through the centre of ring B; scan of A's offset along its own plane and of beta."""
import numpy as np
from scipy.spatial import cKDTree
from hqs_geom import gluon, glu_lists, arm, gap, tor_dist, Y
tq = np.linspace(0, 2*np.pi, 600, endpoint=False)
print('(a) psi = 0 (Qs axis along a C2\' axis):')
for bdeg in (61.0, 62.0, 63.49, 65.0, 66.54, 68.0, 70.0):
    g = gluon(bdeg, 700); GT, GR = glu_lists(g)
    Tl, Rl = arm(0.0, 0.0, -3, 3, 400); n = np.array([1., 0, 0]); m = np.cross(n, Y)
    own = np.outer(np.cos(tq), Y) + np.outer(np.sin(tq), m)
    gg = gap(Tl, Rl + [own], GT, GR)
    print(f'   beta={bdeg:6.2f}: gap {gg[0]:+.3f} ({gg[1]})', flush=True)

def Rot(ax, ang):
    ax = np.asarray(ax, float)/np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + np.sin(ang)*K + (1-np.cos(ang))*K@K
print('(b) Hopf-linked pair of gluons (A in the plane containing B\'s axis):')
for bdeg in (61.0, 63.49, 65.0, 66.54, 68.0):
    g = gluon(bdeg, 700); GT, GR = glu_lists(g); best = (-9,)
    for spin in np.radians(np.arange(0, 45.1, 7.5)):        # rotation of A about its own axis
        for tilt in (90.0,):
            M = Rot([1., 0, 0], np.radians(tilt)) @ Rot(Y, spin)   # A's axis -> along -Z (A lies in XY plane)
            for off in np.arange(1.7, 2.31, 0.1):            # A shifted so that its centre-circle crosses B's centre
                sh = np.array([-off, 0., 0.])
                AT = [(c @ M.T + sh, t @ M.T) for c, t in GT]; AR = [r @ M.T + sh for r in GR]
                gg = gap(AT, AR, GT, GR)
                if gg[0] > best[0]: best = (gg[0], gg[1], np.degrees(spin), off)
    print(f'   beta={bdeg:6.2f}: best gap {best[0]:+.3f} ({best[1]}) at spin {best[2]:.1f}, offset {best[3]:.2f}', flush=True)
