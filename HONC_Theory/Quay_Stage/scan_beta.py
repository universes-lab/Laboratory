"""Threshold of self-fixation versus beta: bare-arm bead and collar. Same protocol as retention.py."""
import numpy as np, sys
from scipy import ndimage
from common import *
TOL = 0.01; DY = 0.05; DPHI = 2.0; phis = np.arange(0, 90, DPHI)
S4 = [[0,1,0],[1,1,1],[0,1,0]]
def pose(y, phi): return Rot(Y, np.radians(phi)), np.array([0., y, 0.])
def label_wrap(fr):
    lab, n = ndimage.label(fr, structure=S4)
    for i in range(lab.shape[0]):
        a, b = lab[i, 0], lab[i, -1]
        if a and b and a != b: lab[lab == b] = a
    return lab
for beta in [float(b) for b in sys.argv[1:]]:
    G = gluon(beta, 500)
    P = Pair(hqs(kmax=4, own_ring=False), G); ya = np.arange(0, 2, DY)
    fa = np.array([[P.gap(*pose(y, ph))[0] > TOL for ph in phis] for y in ya])
    lab = label_wrap(np.vstack([fa]*3)); L = len(ya)
    esc_a = any(l and (lab[:L] == l).any() and (lab[2*L:] == l).any() for l in np.unique(lab[L:2*L]))
    Pc = Pair(hqs(kmax=4, own_ring=True), G); yc = np.arange(-0.5, 4.5 + 1e-9, DY)
    gc = np.array([[Pc.gap(*pose(y, ph))[0] for ph in phis] for y in yc]); fc = gc > TOL
    labc = label_wrap(fc); i0 = int(round(0.5/DY)); ref = labc[i0, 0]
    esc_c = bool(ref) and bool((labc[-1] == ref).any())
    if ref:
        ii, jj = np.where(labc == ref); spin_full = len(set(jj)) == len(phis)
        # can the collar make a full turn while staying near the centre (|y| <= 0.5)?
        near = labc[(yc >= -0.5) & (yc <= 0.5)] == ref
        lab2 = label_wrap(near); r2 = lab2[int(round(0.5/DY)), 0]
        turn = bool(r2) and all((lab2[:, j] == r2).any() for j in range(len(phis)))
        print(f"beta={beta:6.2f}: bead escapes along bare arm: {esc_a} (free {fa.mean():.2f}); collar: gap0 {gc[i0,0]:+.3f}, "
              f"escape {esc_c}, y-range of its region {yc[ii].min():+.2f}..{yc[ii].max():+.2f}, full turn at centre {turn}", flush=True)
    else:
        print(f"beta={beta:6.2f}: bead escape {esc_a}; collar reference pose not free (gap {gc[i0,0]:+.3f})", flush=True)
