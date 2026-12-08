"""Stage 11, checks on the two-contour model of contour11.py:
(1) resolution: locking time and final state for M = 120, 240, 480 cells (saturated case);
(2) longer run of the partial case: where does it settle, and what happens to the running amplitude;
(3) unequal means with a full place on average (0.52 + 0.48);
(4) over-full place (mean sum > c): does the running state slow down, and by how much;
(5) time series at the shared place after locking (the X1, X2 alternation)."""
import numpy as np, json, sys
sys.path.insert(0, '/home/claude/work/stage11')
from contour11 import profile, share, step_ring, CAP1, run

def amp(n):
    M = len(n); return 2*abs(n @ np.exp(-2j*np.pi*np.arange(M)/M))/M

def lock_time(rel, target=180.0, tol=1.0):
    d = np.abs((rel - target + 180) % 360 - 180)
    ok = np.nonzero(d > tol)[0]
    return (ok[-1] + 1) if len(ok) else 0

out = {}
print('(1) resolution, saturated (B 0.50, A 0.07), start 30 deg:')
for M in (120, 240, 480):
    r = run(0.50, 0.07, 30.0, periods=150, M=M)
    print(f'   M {M}: final {r["rel"][-1]:.2f} deg, locked within 1 deg after {lock_time(r["rel"])} periods, '
          f'remaining running amplitude {amp(r["n1"]):.4f}, {amp(r["n2"]):.4f} (start 0.07)')
print('    locking time and surviving amplitude against the start, M 240:')
out['lock'] = []
for d0 in (2, 10, 30, 60, 90, 120, 150, 170):
    r = run(0.50, 0.07, float(d0), periods=200)
    out['lock'].append((d0, int(lock_time(r['rel'])), float(amp(r['n1'])), float(amp(r['n2']))))
    print(f'   start {d0:3d}: locked after {lock_time(r["rel"]):3d} periods; amplitude left {amp(r["n1"]):.4f} / {amp(r["n2"]):.4f}')

print('(2) partial (B 0.45, A 0.12), 800 periods:')
out['partial'] = {}
for d0 in (30.0, 90.0, 120.0, 150.0):
    r = run(0.45, 0.12, d0, periods=800); a1, a2 = amp(r['n1']), amp(r['n2'])
    hw = 180 - 2*np.degrees(np.arccos(min(1, (1 - 0.9)/(a1 + a2))))
    out['partial'][d0] = r['rel'].tolist()
    print(f'   start {d0:5.1f}: final {r["rel"][-1]:6.1f} deg; amplitude left {a1:.4f} / {a2:.4f}; '
          f'conflict-free half-width for these amplitudes {hw:.1f} deg (start half-width 49.2)')

print('(3) unequal means, full on average (0.52 + 0.48, A 0.05):')
M = 240; n1 = profile(M, 0.52, 0.05, 0.0); n2 = profile(M, 0.48, 0.05, np.radians(40)); k = np.exp(-2j*np.pi*np.arange(M)/M)
for t in range(200*M):
    a1, a2 = share(n1[M-1], n2[M-1], 1.0); n1 = step_ring(n1, a1); n2 = step_ring(n2, a2)
print(f'   final relative phase {np.degrees(np.angle((n1@k)/(n2@k)))%360:.1f} deg; G change {n1.sum()-0.52*M:+.1e}, {n2.sum()-0.48*M:+.1e}')

print('(4) over-full place: mean sum above c (A 0.02); mean flux through the place gives the running speed:')
out['overfull'] = []
for B in (0.48, 0.50, 0.52, 0.54, 0.55, 0.57):
    A = min(0.02, CAP1 - B - 1e-9); M = 240
    n1 = profile(M, B, A, 0.0); n2 = profile(M, B, A, np.radians(180)); fl = []
    for t in range(120*M):
        a1, a2 = share(n1[M-1], n2[M-1], 1.0); n1 = step_ring(n1, a1); n2 = step_ring(n2, a2)
        if t >= 60*M: fl.append(a1)
    speed = np.mean(fl)/B                     # flux = speed x mean addition; free speed = 1 cell per step
    out['overfull'].append((2*B, float(speed)))
    print(f'   mean sum {2*B:.2f} c: running speed {speed:.4f} of the free value (period x {1/speed:.4f}); c/sum = {min(1, 1/(2*B)):.4f}; '
          f'G change {n1.sum()-B*M:+.1e}; max cell {n1.max():.3f}')

print('(5) time series at the shared place after locking (saturated, start 30 deg):')
M = 240; n1 = profile(M, 0.50, 0.07, 0.0); n2 = profile(M, 0.50, 0.07, np.radians(30)); ts = []
for t in range(160*M):
    a1, a2 = share(n1[M-1], n2[M-1], 1.0); n1 = step_ring(n1, a1); n2 = step_ring(n2, a2)
    if t >= 157*M: ts.append((n1[0], n2[0]))
ts = np.array(ts); out['series'] = ts.tolist()
print(f'   carrier 1 at the place: {ts[:,0].min():.3f} .. {ts[:,0].max():.3f}; carrier 2: {ts[:,1].min():.3f} .. {ts[:,1].max():.3f}; sum {ts.sum(1).min():.4f} .. {ts.sum(1).max():.4f}')
json.dump(out, open('/home/claude/results/stage11_contours_more.json', 'w'))
