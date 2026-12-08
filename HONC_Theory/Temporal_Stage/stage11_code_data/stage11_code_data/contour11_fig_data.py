"""Stage 11: data for the figure and the three-contour check.
(a) the shared place before and after contact (two contours, saturated);
(b, c) surviving running amplitude and final relative phase against the start, three load regimes, coupled vs independent;
(d) three co-directed contours with mean c/3 each at one place (the rule of thirds as the full-place case)."""
import numpy as np, json, sys
sys.path.insert(0, '/home/claude/work/stage11')
from contour11 import profile, share, step_ring, CAP1, run

def amp(n):
    M = len(n); return 2*abs(n @ np.exp(-2j*np.pi*np.arange(M)/M))/M

out = {}
# (a) series at the place: independent (overloaded peaks) and coupled, saturated, start 30 deg
M = 240; n1 = profile(M, 0.50, 0.07, 0.0); n2 = profile(M, 0.50, 0.07, np.radians(30))
ind = [(n1[(-t) % M], n2[(-t) % M]) for t in range(3*M)]           # independent: profiles pass the place unchanged
cp = []
for t in range(6*M):
    a1, a2 = share(n1[M-1], n2[M-1], 1.0); n1 = step_ring(n1, a1); n2 = step_ring(n2, a2)
    if t >= 3*M: cp.append((n1[0], n2[0]))
out['series_independent'] = ind; out['series_coupled'] = cp
print(f'(a) independent: place load {min(a+b for a, b in ind):.3f} .. {max(a+b for a, b in ind):.3f}; coupled: {min(a+b for a, b in cp):.4f} .. {max(a+b for a, b in cp):.4f}')
# (b, c) against the start
cases = dict(saturated=(0.50, 0.07, 60), partial=(0.45, 0.12, 400), unsaturated=(0.30, 0.20, 60))
out['scan'] = {}
for name, (B, A, P) in cases.items():
    rows = []
    for d0 in np.arange(0.0, 181.0, 10.0):
        r = run(B, A, float(d0), periods=P)
        rows.append((float(d0), float(r['rel'][-1]), float(amp(r['n1'])/A), float(amp(r['n2'])/A)))
    out['scan'][name] = rows
    print(f'(b) {name}: surviving amplitude (fraction of start) at starts 0/90/180: {rows[0][2]:.3f} / {rows[9][2]:.3f} / {rows[18][2]:.3f}; '
          f'final phase at starts 30/90/150: {rows[3][1]:.1f} / {rows[9][1]:.1f} / {rows[15][1]:.1f}')
# (d) three contours, collinear co-directed, mean 1/3 each
rng = np.random.default_rng(11); res3 = []
for trial in range(6):
    ph0 = np.concatenate([[0.0], rng.uniform(0, 2*np.pi, 2)])
    ns = [profile(M, 1/3, 0.08, p) for p in ph0]; k = np.exp(-2j*np.pi*np.arange(M)/M); ser = []
    for t in range(80*M):
        d = np.array([n[M-1] for n in ns]); s = d.sum()
        a = d/s if s > 1 + 1e-12 else d
        ns = [step_ring(n, ai) for n, ai in zip(ns, a)]
        if trial == 0 and t >= 77*M: ser.append([n[0] for n in ns])
    ph = np.degrees(np.angle([n @ k for n in ns])); rel = sorted(((ph[0] - ph[1:]) % 360).tolist())
    am = [amp(n)/0.08 for n in ns]
    res3.append(dict(start=np.degrees(ph0).tolist(), rel=rel, amp=am))
    if trial == 0: out['series3'] = ser
    print(f'(d) trial {trial}: start phases {np.round(np.degrees(ph0), 1)}; final phases of 2 and 3 behind 1: {np.round(rel, 1)}; surviving amplitudes {np.round(am, 3)}')
out['three'] = res3
s3 = np.array(out['series3']).sum(1); print(f'    three-contour place load after 77 periods: {s3.min():.4f} .. {s3.max():.4f}')
json.dump(out, open('/home/claude/results/stage11_fig_data.json', 'w'))
