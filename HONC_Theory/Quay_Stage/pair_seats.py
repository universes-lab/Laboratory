"""Symmetric pair of gluons of opposite circulation on the two arms (sites y = +-2), centre site empty.
Bead A pose (y, phi) runs over its free seat region (H-Qs + the other bead ignored first); bead B = C2(X)(A):
pose (-y, -phi), all rings reversed. Reports the smallest bead-bead gap over the seat region,
and checks the joint configuration (A, B, H-Qs) for the closest admissible pair."""
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from common import *
TOL = 0.01
def Ppose(y, phi): return Rot(Y, np.radians(phi)), np.array([0., y, 0.])
def bead_gap(G, MA, sA, MB, sB):
    P = Pair(dict(tori=[(c @ MA.T + sA, a @ MA.T) for c, a in G['tori']], rings=[r @ MA.T + sA for r in G['rings']], own=None), G)
    return P.gap(MB, sB)
C2X = Rot(X, np.pi)
for beta in (64.8, 65.0, 65.5, 66.0):
    G = gluon(beta, 500); H = hqs(kmax=4, own_ring=True); PH = Pair(H, G)
    ys = np.arange(0.5, 3.01, 0.05); phis = np.arange(0, 90, 3)
    fr = np.array([[PH.gap(*Ppose(y, p))[0] > TOL for p in phis] for y in ys])
    lab, n = ndimage.label(fr, structure=[[0,1,0],[1,1,1],[0,1,0]])
    i2 = int(round((2.0 - 0.5)/0.05)); site = lab[i2][lab[i2] > 0]
    if site.size == 0: print(f'beta={beta}: site +2 not free'); continue
    l = np.bincount(site).argmax(); ii, jj = np.where(lab == l)
    ymin = ys[ii].min()
    # bead-bead gap for the closest seat poses (smallest y), all phi in the seat at that y
    best = (np.inf, None)
    for i, j in zip(ii, jj):
        if ys[i] > ymin + 0.101: continue
        MA, sA = Ppose(ys[i], phis[j]); MB = C2X @ MA; sB = C2X @ sA
        g = bead_gap(G, MA, sA, MB, sB)
        if g[0] < best[0]: best = (g[0], (ys[i], phis[j]), g[1])
    print(f'beta={beta}: seat +2 spans y {ys[ii].min():.2f}..{ys[ii].max():.2f}; closest centre distance {2*ymin:.2f} R; '
          f'smallest bead-bead gap {best[0]:+.3f} ({best[2]}) at y={best[1][0]:.2f}, phi={best[1][1]:.0f}', flush=True)
# coaxial first contact for reference (gluon and its C2(X)-image facing each other)
for beta in (65.0,):
    G = gluon(beta, 500); res = []
    for phi in np.arange(0, 90, 7.5):
        lo, hi = 0.5, 3.0
        for _ in range(25):
            m = (lo+hi)/2; MA, sA = Ppose(m/2, phi); MB = C2X @ MA; sB = C2X @ sA
            if bead_gap(G, MA, sA, MB, sB)[0] > 0: hi = m
            else: lo = m
        res.append((hi, phi))
    print(f'beta={beta}: first contact distance of the +- pair (free space, no H-Qs): ' + ', '.join(f'{d:.2f}@{p:.0f}' for d, p in res))
