"""Stage 11: two identical contour carriers sharing one place.

Native description used here (premises in the note, section 2):
- a contour carrier is a closed 1D micro-continuum of M cells; each cell holds the odd (direction-dependent) part of the
  time content, s_A >= 0 along the traversal; the circulation reading is G = sum_k s_A,k (cells of equal length);
- each carrier's own addition per cell is bounded by the 1D limit of the cube of section 1.7: s <= 1/sqrt(3) (units of c);
- rule P-11 (minimal missing rule): the limit of section 1.7 belongs to the place. The odd additions of all contours that
  pass one place add as vectors of the cube, and the length of the sum does not exceed c = 1.
  For two collinear co-directed contours at the shared place: s1 + s2 <= 1; for tangents at angle theta:
  s1^2 + s2^2 + 2 s1 s2 cos(theta) <= 1;
- running state (latcher contours, C6 / G12 [G]): the odd addition is carried along the carrier one cell per step
  (period T = M steps);
- P-12 (conservation): what does not fit into the shared place waits upstream; nothing is created or lost;
- symmetric sharing: when both demands do not fit, the place is filled in proportion to the demands (no carrier preferred).
"""
import numpy as np

CAP1 = 1/np.sqrt(3)                     # 1D limit per carrier per cell (cube edge)

def profile(M, B, A, phase):
    x = np.arange(M)
    return B + A*np.cos(2*np.pi*x/M - phase)

def fits(d1, d2, cos_t):
    return d1*d1 + d2*d2 + 2*d1*d2*cos_t <= 1 + 1e-12

def share(d1, d2, cos_t):
    """symmetric filling: scale both demands by one factor so that the shared place is exactly full"""
    if fits(d1, d2, cos_t): return d1, d2
    k = 1/np.sqrt(d1*d1 + d2*d2 + 2*d1*d2*cos_t)
    return d1*k, d2*k

def step_ring(n, accepted):
    """advance one carrier one cell; cell 0 is the shared place and receives `accepted` from cell M-1;
    the rest of cell M-1 waits, and a queue forms upstream without exceeding CAP1 per cell"""
    M = len(n); new = np.empty(M)
    new[0] = accepted
    r = n[M-1] - accepted               # what waits in cell M-1
    j = M - 1
    while j >= 2:
        inc = n[j-1]; x = min(inc, CAP1 - r)
        new[j] = r + x; r = inc - x
        j -= 1
        if r <= 1e-15:
            new[1:j+1] = n[0:j]; break
    else:
        new[1] = n[0] + r if j == 1 else new[1]
    return new

def run(B, A, d0_deg, periods=150, M=240, coupled=True, cos_t=1.0, release_at=None, seed=None):
    n1 = profile(M, B, A, 0.0); n2 = profile(M, B, A, np.radians(d0_deg))
    G0 = (n1.sum(), n2.sum()); rel, load = [], []
    k = np.exp(-2j*np.pi*np.arange(M)/M)
    for t in range(periods*M):
        on = coupled and (release_at is None or t < release_at*M)
        d1, d2 = n1[M-1], n2[M-1]
        a1, a2 = share(d1, d2, cos_t) if on else (d1, d2)
        n1 = step_ring(n1, a1) if on else np.roll(n1, 1)
        n2 = step_ring(n2, a2) if on else np.roll(n2, 1)
        if t % M == M - 1:
            rel.append(np.degrees(np.angle((n1 @ k)/(n2 @ k))) % 360)      # phase of carrier 2 behind carrier 1
        if t >= (periods - 5)*M: load.append(np.sqrt(n1[0]**2 + n2[0]**2 + 2*n1[0]*n2[0]*cos_t))
    return dict(rel=np.array(rel), G=(n1.sum() - G0[0], n2.sum() - G0[1]), load=np.array(load),
                n1=n1, n2=n2, maxcell=max(n1.max(), n2.max()))

if __name__ == '__main__':
    import json
    cases = dict(saturated=(0.50, 0.07), partial=(0.45, 0.12), unsaturated=(0.30, 0.20))
    out = {}
    for name, (B, A) in cases.items():
        assert B + A <= CAP1 + 1e-12
        hw = 180 - 2*np.degrees(np.arccos(min(1.0, (1 - 2*B)/(2*A)))) if 2*B + 2*A > 1 else 180.0
        print(f'\n[{name}] mean addition B = {B}, running amplitude A = {A}; peak {B+A:.3f} <= 1D limit {CAP1:.3f}; '
              f'conflict-free relative phases: |delta - 180| <= {hw:.1f} deg')
        out[name] = {}
        for d0 in (0.0, 0.5, 30.0, 90.0, 150.0):
            c = run(B, A, d0); f = run(B, A, d0, coupled=False)
            out[name][d0] = dict(coupled=c['rel'].tolist(), independent=f['rel'].tolist())
            print(f'   start {d0:5.1f} deg: coupled -> {c["rel"][-1]:6.1f} deg (after 150 periods; change of G {c["G"][0]:+.1e}, {c["G"][1]:+.1e}; '
                  f'max cell {c["maxcell"]:.3f}); independent -> {f["rel"][-1]:6.1f} deg; '
                  f'load of the shared place over the last 5 periods: mean {c["load"].mean():.3f}, spread {c["load"].std():.3f}')
    # Dot's control: release the contact after 100 periods; does the acquired relative phase persist?
    r = run(0.50, 0.07, 30.0, periods=150, release_at=100)
    print(f'\nrelease after 100 periods (saturated, start 30 deg): phase at release {r["rel"][99]:.1f}, after 50 more periods {r["rel"][-1]:.1f}')
    out['release'] = r['rel'].tolist()
    # crossing angle: two contours at the 1D limit fit for any theta >= 60 deg
    for th in (0, 30, 45, 59, 60, 90):
        print(f'crossing angle {th:2d} deg: two contours at the 1D limit need {np.sqrt(2/3*(1+np.cos(np.radians(th)))):.3f} c at the shared place')
    json.dump(out, open('/home/claude/results/stage11_contours.json', 'w'))
