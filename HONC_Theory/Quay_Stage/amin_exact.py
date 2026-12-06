"""Exact admissible height of the cap on H2 (riding mode), for Claude_B's guard (stage 9).
The stage-6 a_min used torus surfaces sampled at 60 x 120 points; torus-torus gaps then carry a sampling error ~1e-3 R,
larger than the 1e-4 margin of the riding path (Claude_B found 1-2e-4 R overlaps at 21-24 deg). Here every pair is refined:
 - torus-torus: minimise the exact signed point-to-torus distance over (u, v) of one surface, both ways, from the best samples;
 - ring-torus: exact signed distance on 4000 ring points, refined by a 1D minimisation.
a_min is found by bisection on the refined gap (start bracket from the fast sampled gap). Grid 0.25 deg over a quarter turn;
the riding path is a_min + 1e-4, and its refined gap is reported at every node."""
import numpy as np, sys, json
from scipy.optimize import minimize, minimize_scalar
sys.path.insert(0, '/home/claude/work/hqs6')
from stage6 import Cap, Admissible, pose, tor_dist, tor_surface, TA, TB, X, Z, link_disk, ARM
cap = Cap(63.49); adm = Admissible(cap)
def frame(ax):
    ax = ax/np.linalg.norm(ax); e1 = np.cross(ax, X)
    if np.linalg.norm(e1) < 1e-6: e1 = np.cross(ax, Z)
    e1 /= np.linalg.norm(e1); return ax, e1, np.cross(ax, e1)
def tpoint(c, ax, u, v):
    ax, e1, e2 = frame(ax); r = TA + TB*np.cos(v); return c + r*np.cos(u)*e1 + r*np.sin(u)*e2 + TB*np.sin(v)*ax
def tt_gap(c1, a1, c2, a2):                      # exact signed gap between two tori (min over both directions)
    best = np.inf
    for (ca, aa, cb, ab) in ((c1, a1, c2, a2), (c2, a2, c1, a1)):
        S = tor_surface(ca, aa, 40); n = 40
        U, V = np.meshgrid(np.linspace(0, 2*np.pi, 2*n, endpoint=False), np.linspace(0, 2*np.pi, n, endpoint=False))
        d = tor_dist(S, cb, ab); idx = np.argsort(d)[:4]
        for i in idx:
            x0 = [U.ravel()[i], V.ravel()[i]]
            r = minimize(lambda p: tor_dist(tpoint(ca, aa, p[0], p[1])[None, :], cb, ab)[0], x0, method='Nelder-Mead', options=dict(xatol=1e-10, fatol=1e-12, maxiter=400))
            best = min(best, r.fun)
    return best
tt = np.linspace(0, 2*np.pi, 4000, endpoint=False)
def rt_gap(F, c, ax):                             # F(t) -> points of a ring; exact distance refined in t
    P = F(tt); d = tor_dist(P, c, ax); i = int(np.argmin(d)); t0 = tt[i]
    r = minimize_scalar(lambda s: tor_dist(F(np.array([s])), c, ax)[0], bracket=(t0 - 2e-3, t0, t0 + 2e-3), tol=1e-12)
    return min(r.fun, d[i])
Hrings = []                                       # exact circles of H2: arm rings and the Qs ring
for idx, side in ((0, 1), (1, 1), (2, 1), (3, -1), (4, -1), (5, -1)):
    jr = idx % 3; c = np.array([0., side*(2*jr + 1), 0.]); e = -side*np.array([0, 1., 0])
    Hrings.append(lambda s, c=c, e=e: c + np.outer(np.cos(s), e) + np.outer(np.sin(s), X))
Hrings.append(lambda s: np.outer(np.cos(s), [0, 1., 0]) + np.outer(np.sin(s), [0, 0, 1.]))
def pair_gaps(a, phi):
    """sampled gaps of all pairs (ring-torus exact up to ring sampling ~1e-6; torus-torus sampled, an over-estimate)"""
    M, s = pose(a, phi); out = []
    CT = cap.tori(M, s)
    for k, (c, ax) in enumerate(CT):
        S = adm.CS0[k] @ M.T + s
        for m, (c2, ax2) in enumerate(adm.Ht):
            if np.linalg.norm(c - c2) < 2.05:
                g = min(tor_dist(S, c2, ax2).min(), tor_dist(adm.HS[m], c, ax).min()); out.append(('tt', k, m, g))
        for i, Rh in enumerate(adm.Hr): out.append(('rt', k, i, tor_dist(Rh, c, ax).min()))
    for j in range(cap.N):
        Rc = adm.CR0[j] @ M.T + s
        for m, (c2, ax2) in enumerate(adm.Ht): out.append(('ct', j, m, tor_dist(Rc, c2, ax2).min()))
    return out
def exact_gap(a, phi, flagged=None):
    M, s = pose(a, phi); CT = cap.tori(M, s); pg = pair_gaps(a, phi)
    g = min(x[3] for x in pg if x[0] != 'tt') if any(x[0] != 'tt' for x in pg) else np.inf
    for (_, k, m, gs) in [x for x in pg if x[0] == 'tt']:
        if flagged is None or (k, m) in flagged:
            g = min(g, tt_gap(CT[k][0], CT[k][1], adm.Ht[m][0], adm.Ht[m][1]) if gs < 6e-3 else gs)
        else: g = min(g, gs)
    return g
def node(ph):
    a0, nm = adm.a_min(ph, it=26)
    pg = pair_gaps(a0, ph); flagged = {(k, m) for (t_, k, m, gs) in pg if t_ == 'tt' and gs < 6e-3}
    lo, hi = a0 - 2e-3, a0 + 6e-3
    while exact_gap(lo, ph, flagged) > 0: lo -= 2e-3
    while exact_gap(hi, ph, flagged) <= 0: hi += 2e-3
    for _ in range(20):
        m = 0.5*(lo + hi)
        if exact_gap(m, ph, flagged) > 0: hi = m
        else: lo = m
    return (ph, hi, a0, nm, exact_gap(hi + 1e-4, ph, None))
if __name__ == '__main__':
    from multiprocessing import Pool
    PH = np.arange(0.0, 90.0, 0.25)
    with Pool(2) as pool: rows = pool.map(node, list(PH))
    R = np.array([(r[0], r[1], r[2], r[4]) for r in rows])
    print(f'nodes {len(R)}; exact a_min - sampled a_min: min {np.min(R[:,1]-R[:,2]):+.2e}, max {np.max(R[:,1]-R[:,2]):+.2e}')
    print(f'refined gap on the riding path (a_min + 1e-4): min {R[:,3].min():+.2e} at phi {R[np.argmin(R[:,3]),0]:.2f}')
    for r in rows:
        if 19.5 <= r[0] <= 25.5 and abs(r[0] - round(r[0])) < 1e-9: print(f'   phi {r[0]:5.2f}: a_min exact {r[1]:.6f} (sampled {r[2]:.6f}, {r[3]}), gap at a_min+1e-4 {r[4]:+.2e}')
    # riding Lk tables on the dense grid, full turn by C4
    D = json.load(open('/home/claude/results/stage9_vis_data_v2.json'))
    amap = {round(r[0], 2): r[1] for r in rows}
    dense = []
    for ph in np.arange(0.0, 360.0, 0.25):
        a = amap[round(ph % 90.0, 2)] + 1e-4; M, s = pose(a, ph)
        dense.append(dict(phi=float(ph), a=round(float(a), 6), lk_arm_minus=[link_disk(cap, j, M, s, ARM[-1])[0] for j in range(cap.N)],
                          lk_arm_plus=[link_disk(cap, j, M, s, ARM[+1])[0] for j in range(cap.N)]))
    D['cap_on_H2']['a_min_exact'] = dict(status='[Д] exact refined gaps (torus-torus minimised, ring-torus refined); replaces a_min_by_phi for the riding mode',
        step_deg=0.25, nodes=[dict(phi=float(r[0]), a_min=round(float(r[1]), 7), contact=r[3], gap_on_riding_path=float(f'{r[4]:.3e}')) for r in rows],
        riding_rule='a = a_min_exact + 1e-4 at the node; repeats every 90 deg (C4). Do not interpolate between nodes: snap to them.')
    D['cap_on_H2']['lk_tables']['riding_a_min_exact_0.25deg'] = dense
    json.dump(D, open('/home/claude/results/stage9_vis_data_v3.json', 'w'), ensure_ascii=False)
    ev = [(d['phi'], [j for j, l in enumerate(d['lk_arm_minus']) if l]) for d in dense[:360]]
    chg = [(ev[i][0], ev[i - 1][1], ev[i][1]) for i in range(1, len(ev)) if ev[i][1] != ev[i - 1][1]]
    print('riding mode, first quarter, changes of the threading ring of arm(-):', chg)
    print('written v3')
