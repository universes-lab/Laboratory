"""Retention protocol (exact form in the note, sect. 'Protocol P'). beta given on the command line.
Soft modes: y (shift along the arm/gluon axis), phi (spin of the gluon about Y). Grid y step 0.05, phi step 2 deg.
Free cell: signed gap > TOL. Escape: free path from the reference pose to the periodic arm region and along it.
Transverse tolerances: x, z shifts and tilts about X, Z at the gluon centre, bisection."""
import numpy as np, sys, json
from scipy import ndimage
from common import *
beta = float(sys.argv[1]) if len(sys.argv) > 1 else 63.49
TOL = 0.01; DY = 0.05; DPHI = 2.0
G = gluon(beta, 500)
phis = np.arange(0, 90, DPHI)
def pose(y, phi, x=0., z=0., tx=0., tz=0.):
    M = Rot(Z, np.radians(tz)) @ Rot(X, np.radians(tx)) @ Rot(Y, np.radians(phi))
    return M, np.array([x, y, z])
def fmap(P, ys):
    gap = np.zeros((len(ys), len(phis))); kind = np.empty((len(ys), len(phis)), dtype=object)
    for i, y in enumerate(ys):
        for j, ph in enumerate(phis):
            g, k = P.gap(*pose(y, ph)); gap[i, j] = g; kind[i, j] = k
    return gap, kind
out = {}
# (a) bare periodic arm (necklace bead): torus at every even y, no Qs ring
Parm = Pair(hqs(kmax=4, own_ring=False), G)
ya = np.arange(0, 2, DY); ga, ka = fmap(Parm, ya)
free = ga > TOL
cols = np.where(free.all(axis=0))[0]
# helical escape: label on a torus (y periodic, phi periodic) via tiling 3x in y
tile = np.vstack([free]*3); lab, n = ndimage.label(tile, structure=[[0,1,0],[1,1,1],[0,1,0]])
# merge across phi wrap
for i in range(lab.shape[0]):
    a, b = lab[i, 0], lab[i, -1]
    if a and b and a != b: lab[lab == b] = a
L = len(ya); spans = [l for l in np.unique(lab[L:2*L]) if l and (lab[:L] == l).any() and (lab[2*L:] == l).any()]
out['bare'] = dict(free_frac=float(free.mean()), slide_columns_phi=[float(phis[c]) for c in cols],
                   helical_escape=bool(spans), max_gap=float(ga.max()))
print(f"(a) bare arm, beta={beta}: free fraction {free.mean():.2f}; straight sliding at phi = {[phis[c] for c in cols]}; "
      f"escape incl. screw paths: {bool(spans)}; best gap {ga.max():+.3f}", flush=True)

def collar_map(F, label):
    P = Pair(F, G); yc = np.arange(-0.5, 4.5 + 1e-9, DY); gc, kc = fmap(P, yc)
    fr = gc > TOL; lab, n = ndimage.label(fr, structure=[[0,1,0],[1,1,1],[0,1,0]])
    for i in range(lab.shape[0]):
        a, b = lab[i, 0], lab[i, -1]
        if a and b and a != b: lab[lab == b] = a
    i0 = int(round(0.5/DY)); ref = lab[i0, 0]
    reach = bool(ref) and bool((lab[-1] == ref).any())
    comps = [l for l in np.unique(lab) if l]
    pockets = [l for l in comps if l != ref and not (lab[-1] == l).any() and not (lab[0] == l).any()]
    # contact locus: boundary cells (free, with a non-free neighbour) whose limiting pair is ring-ring
    bnd = fr & ~ndimage.binary_erosion(fr, structure=[[0,1,0],[1,1,1],[0,1,0]], border_value=1)
    rr = [(float(yc[i]), float(phis[j])) for i, j in zip(*np.where(bnd)) if kc[i, j] == 'ring-ring']
    print(f"({label}) ref pose free: {bool(ref)} (gap {gc[i0,0]:+.3f}, {kc[i0,0]}); escape to y=4.5: {reach}; "
          f"components {len(comps)}, closed pockets {len(pockets)}; ring-ring boundary cells {len(rr)}", flush=True)
    if pockets:
        for l in pockets:
            ii, jj = np.where(lab == l)
            print(f"      pocket: y {yc[ii].min():.2f}..{yc[ii].max():.2f}, phi {phis[jj].min():.0f}..{phis[jj].max():.0f}, cells {len(ii)}")
    # spin about Y at the reference y: which phi are free
    row = fr[i0]; print(f"      at y=0 free phi: " + ', '.join(f'{phis[j]:.0f}' for j in np.where(row)[0][:60]))
    return P, yc, gc, kc, lab, ref, reach, rr
Pc, yc, gc, kc, lab, ref, reach, rr = collar_map(hqs(kmax=4, own_ring=True), 'b collar')
out['collar'] = dict(escape=reach, ringring=rr[:40])
# (c) collar with stoppers: side latchers on the second arm tori (y = +-4), directions +Z / -Z (C2(X)-related)
Ps, ys_, gs, ks, labs, refs, reachs, rrs = collar_map(hqs(kmax=4, own_ring=True, stoppers=((4., Z), (-4., -Z))), 'c collar+stoppers')
out['stoppers'] = dict(escape=reachs)

# transverse tolerances at the reference pose and along the straight sliding line phi = 0
def tol_amp(P, y, phi, which, sgn, amax):
    lo, hi = 0.0, amax
    def ok(a):
        kw = {which: sgn*a}; return P.gap(*pose(y, phi, **kw))[0] > TOL
    if not ok(0.0): return None
    if ok(hi): return hi
    for _ in range(14):
        m = (lo+hi)/2
        if ok(m): lo = m
        else: hi = m
    return lo
print('\nTransverse tolerances (collar, phi = 0): shifts in R, tilts in degrees', flush=True)
for y in (0.0, 0.5, 1.0, 1.5, 2.0, 3.0):
    row = []
    for which, amax in (('x', 0.5), ('z', 0.5), ('tx', 20.0), ('tz', 20.0)):
        row.append(min((tol_amp(Pc, y, 0.0, which, s, amax) or 0) for s in (+1, -1)))
    print(f"   y = {y:3.1f}: |x| <= {row[0]:.3f}, |z| <= {row[1]:.3f}, |tilt X| <= {row[2]:.2f}, |tilt Z| <= {row[3]:.2f}", flush=True)
json.dump(out, open(f'retention_{beta}.json', 'w'), indent=1, default=str)
np.savez(f'maps_{beta}.npz', ya=ya, ga=ga, yc=yc, gc=gc, gs=gs, phis=phis)
