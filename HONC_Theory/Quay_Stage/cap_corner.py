"""Linked cap (beta = 63.49): where the spin window closes (corner), and which constraints bound the window."""
import numpy as np
from common import *
from cap_exact import capgeo, pose, rr_min, others, arm_ring
from cap_linked import gauss_lk, oriented_poly, poly
g = capgeo(63.49); A = poly(arm_ring(-1)[0], 800)
def state(a, ph):
    M, s = pose(a, ph); o = others(g, M, s); r = rr_min(g, M, s)
    lk = gauss_lk(oriented_poly(g, r[1], M, s, 800), A); return o, r[0], lk
for a in np.arange(1.494, 1.4549, -0.005):
    ok = []
    for ph in np.arange(48, 64.01, 0.25):
        o, r, lk = state(a, ph)
        if o[0] >= 0 and r > 1e-5 and abs(lk) > 0.5: ok.append(ph)
    if not ok: print(f'a={a:.3f}: window empty'); continue
    lo, hi = min(ok), max(ok); olo, rlo, _ = state(a, lo); ohi, rhi, _ = state(a, hi)
    print(f'a={a:.3f}: window {lo:.2f}..{hi:.2f} deg; at low end: others {olo[0]:+.4f} ({olo[1]}), ring-ring {rlo:.4f}; '
          f'at high end: others {ohi[0]:+.4f} ({ohi[1]}), ring-ring {rhi:.4f}', flush=True)
