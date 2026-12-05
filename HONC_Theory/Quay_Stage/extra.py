import numpy as np
from common import *
from cap import molecule, pose
al, ga = (0.25 + 0.75*0.25)/2, 0.25/4                  # solid horn torus a=b=1/2: alpha=<rho^2>/2, gamma=<z^2>
def Wmax(beta):
    Rc = gluon(beta, 50)['Rc']; r2 = Rc**2 + al + ga + (al - ga)*np.cos(np.radians(beta))**2
    return r2/(Rc + 1.0), Rc, r2
print('analytic W_max per torus (C = 1):')
for b in (61, 63.49, 64.0, 64.6, 65.0, 66.0, 66.3, 68, 71.3):
    w, Rc, r2 = Wmax(b); print(f'   beta={b:5.2f}: <r^2> {r2:.4f}, W_max {w:.5f}, relative to 64.0: {w/Wmax(64.0)[0]-1:+.4f}')
H = hqs(kmax=3, own_ring=True); Gm = molecule(8, 63.49); P = Pair(H, Gm)
for a in (1.44, 1.47, 1.50, 1.55, 1.60, 1.70):
    ok = [ph for ph in np.arange(0, 90, 0.5) if P.gap(*pose(a, ph))[0] >= -0.002]
    segs = []
    for ph in ok:
        if segs and abs(ph - segs[-1][1] - 0.5) < 1e-9: segs[-1][1] = ph
        else: segs.append([ph, ph])
    print(f'cap at a={a:.2f} (beta 63.49): admissible spin intervals (deg, mod 90): ' + ', '.join(f'{s:.1f}-{e:.1f}' for s, e in segs))
