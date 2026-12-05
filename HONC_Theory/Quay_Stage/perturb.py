"""Robustness of the axial lock at beta = 65: escape analysis repeated with fixed transverse perturbations
(shift x, z; tilt about X, Z), plus spin freedom of a bead in one bare-arm cell, plus centre tolerances."""
import numpy as np
from scipy import ndimage
from common import *
TOL = 0.01; DY = 0.05; DPHI = 2.0; phis = np.arange(0, 90, DPHI); S4 = [[0,1,0],[1,1,1],[0,1,0]]
beta = 65.0; G = gluon(beta, 500)
def pose(y, phi, x=0., z=0., tx=0., tz=0.):
    return Rot(Z, np.radians(tz)) @ Rot(X, np.radians(tx)) @ Rot(Y, np.radians(phi)), np.array([x, y, z])
def label_wrap(fr):
    lab, n = ndimage.label(fr, structure=S4)
    for i in range(lab.shape[0]):
        a, b = lab[i, 0], lab[i, -1]
        if a and b and a != b: lab[lab == b] = a
    return lab
Pc = Pair(hqs(kmax=4, own_ring=True), G); yc = np.arange(-0.5, 4.5 + 1e-9, DY); i0 = int(round(0.5/DY))
for kw in ({}, {'x': 0.02}, {'x': -0.02}, {'z': 0.01}, {'tx': 1.5}, {'tz': 2.0}, {'x': 0.02, 'tz': 2.0}):
    fc = np.array([[Pc.gap(*pose(y, ph, **kw))[0] > TOL for ph in phis] for y in yc])
    lab = label_wrap(fc); ref = lab[i0, 0]
    esc = bool(ref) and bool((lab[-1] == ref).any())
    yr = (yc[np.where(lab == ref)[0]].max() if ref else float('nan'))
    print(f"perturbation {kw or 'none'}: centre free {bool(ref)}, escape {esc}, region up to y = {yr:+.2f}", flush=True)
# bead in a bare-arm cell: full turn?
Pa = Pair(hqs(kmax=4, own_ring=False), G); ya = np.arange(0, 2, DY)
fa = np.array([[Pa.gap(*pose(y, ph))[0] > TOL for ph in phis] for y in ya])
lab = label_wrap(np.vstack([fa]*3)); L = len(ya)
for l in [l for l in np.unique(lab[L:2*L]) if l]:
    ii, jj = np.where(lab[L:2*L] == l)
    print(f"bare-arm bead component: y {ya[ii].min():.2f}..{ya[ii].max():.2f}, phi values {len(set(jj))}/{len(phis)} (full turn: {len(set(jj)) == len(phis)})")
