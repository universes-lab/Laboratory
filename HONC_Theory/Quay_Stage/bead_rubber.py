"""Bead on a 'rubber' arm: arm rings are flat ellipses of fixed length 2*pi through neighbouring cusps
(the ring form is not fixed by the canon; the lambda-molecule rings are such ellipses).
Spacing d between arm tori; semi-axes d/2 (along the arm) and q (transverse), length 2*pi.
Bead = horn torus with its cusp on the arm ring, axis along the ring tangent. Unit R = 1."""
import numpy as np
from scipy.special import ellipe
from scipy.optimize import brentq
from hqs_geom import tor_dist, gap, Y
def q_of(d):
    a = d/2
    def per(q):
        A_, B_ = max(a, q), min(a, q); return 4*A_*ellipe(1-(B_/A_)**2) - 2*np.pi
    return brentq(per, 1e-6, 5)
n = np.array([1., 0, 0]); t = np.linspace(0, 2*np.pi, 1200, endpoint=False)
for d in (2.0, 2.4, 2.8, 2.9, 3.0, 3.05, 3.1):
    q = q_of(d); Tl = [(np.array([0., d*k, 0.]), n) for k in range(-1, 3)]
    Rl = [np.array([0., d*k + d/2, 0.]) + np.outer(d/2*np.cos(t), Y) + np.outer(q*np.sin(t), n) for k in range(-1, 2)]
    c = np.array([0., d/2, 0.]); best = (-9, None)
    for td in np.arange(20, 161, 5):
        tt = np.radians(td); P = c + d/2*np.cos(tt)*Y + q*np.sin(tt)*n
        tang = -d/2*np.sin(tt)*Y + q*np.cos(tt)*n; tang /= np.linalg.norm(tang)
        for roll in (0,):
            g = gap([(P, tang)], [], Tl, Rl)
            # exclude the arm ring through the bead cusp itself
            if g[0] > best[0]: best = (g[0], td, g[1])
    print(f'd = {d:4.2f} (q = {q:.3f}): best bead gap {best[0]:+.3f} at t = {best[1]} deg ({best[2]})')
