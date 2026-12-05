"""Angle between oriented tangents at the exact cap/arm ring contact, along the contact curve, for several cap beta.
A tangential contact (common tangent, as at canonical cusps) would need the angle to reach 0 (or 180) deg."""
import numpy as np, sys
from scipy.optimize import minimize_scalar
from common import *
from cap_exact import capgeo, pose, cap_ring, arm_ring, rr_min
import cap_exact
cap_exact.T = np.linspace(0, 2*np.pi, 1500, endpoint=False)
fa, dfa = arm_ring(-1)
PH0, PH1 = float(sys.argv[1]), float(sys.argv[2])
for beta in [float(b) for b in sys.argv[3:]]:
    g = capgeo(beta); rows = []
    for phi in np.arange(PH0, PH1, 2.0):
        r = minimize_scalar(lambda a: rr_min(g, *pose(a, phi))[0], bounds=(1.2, 3.2), method='bounded', options=dict(xatol=1e-6))
        if r.fun > 1e-5: continue
        d, j, (t, u) = rr_min(g, *pose(r.x, phi)); _, df = cap_ring(g, j, *pose(r.x, phi))
        tc = df(t)/np.linalg.norm(df(t)); ta = dfa(u)/np.linalg.norm(dfa(u))
        rows.append((phi, r.x, np.degrees(np.arccos(np.clip(tc @ ta, -1, 1))), np.degrees(u) % 360))
    if rows:
        angs = [x[2] for x in rows]
        print(f'beta={beta:6.2f}: contact curve phi {rows[0][0]:.0f}..{rows[-1][0]:.0f}, a* {min(x[1] for x in rows):.3f}..{max(x[1] for x in rows):.3f}; '
              f'tangent angle {min(angs):.1f}..{max(angs):.1f} deg; arm point u {min(x[3] for x in rows):.0f}..{max(x[3] for x in rows):.0f} deg', flush=True)
    else:
        print(f'beta={beta:6.2f}: no contact in the scanned window', flush=True)
