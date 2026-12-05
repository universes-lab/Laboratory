"""Item 1: relative rotation of the symmetric H2 and the cap (beta = 63.49 unless given).
(a) Admissible height a_min(phi): lowest cap position without any 1D-2D or 2D-2D contact (ring-ring allowed);
    free rotation at fixed height needs a >= a_rot = max a_min.
(b) Ring-ring crossing events with the first arm rings over one quarter turn (C4 period of the cap), at fixed heights
    and along the boundary path a = a_min(phi): rotation angle, cap ring, crossing point, tangent angle, Lk jump.
(c) Lk pattern  S(phi) = sum_j Lk(arm ring, cap ring j)  - the mutual linking that changes only at crossings.
(d) Direction of the cap's internal cycle relative to the rotation (needed for the standing resonance)."""
import numpy as np, sys, csv
from scipy.optimize import brentq
from stage6 import *

beta = float(sys.argv[1]) if len(sys.argv) > 1 else 63.49
cap = Cap(beta); adm = Admissible(cap)

# (a) admissible height over a quarter turn
PH = np.arange(0.0, 90.0, 1.0); AM = []
for ph in PH: AM.append(adm.a_min(ph))
am = np.array([x[0] for x in AM]); k = int(np.argmax(am))
# refine the maximum
loc = np.arange(PH[max(k-1, 0)], PH[min(k+1, len(PH)-1)] + 1e-9, 0.1); amr = [adm.a_min(p)[0] for p in loc]
kr = int(np.argmax(amr)); a_rot, ph_rot = amr[kr], loc[kr]
print(f'beta = {beta}: a_min over a quarter turn {am.min():.4f} (phi {PH[np.argmin(am)]:.0f}) .. {am.max():.4f}; '
      f'free rotation needs a >= a_rot = {a_rot:.4f} (limit at phi = {ph_rot:.1f}: {adm.a_min(ph_rot)[1]})')
for ph, (a, nm) in list(zip(PH, AM))[::5]: print(f'   phi {ph:4.0f}: a_min {a:.4f}  limiting pair: {nm}')
with open(f'/home/claude/results/stage6_amin_beta{beta}.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['phi_deg', 'a_min', 'limiting_pair']); [w.writerow([p, f'{a:.6f}', n]) for p, (a, n) in zip(PH, AM)]

# (b,c) linking with arm rings along a path a(phi)
def lk_all(a, ph, side):
    M, s = pose(a, ph); return [link_disk(cap, j, M, s, ARM[side])[0] for j in range(cap.N)]
def events(path, side=-1, n=1801, label=''):
    ph = np.linspace(0.0, 90.0, n); L = np.array([lk_all(path(p), p, side) for p in ph]); ev = []
    for j in range(cap.N):
        for i in np.nonzero(np.diff(L[:, j]))[0]:
            f = lambda p: lk_all(path(p), p, side)[j] - L[i, j] - 0.5*np.sign(L[i+1, j] - L[i, j])
            lo, hi = ph[i], ph[i+1]
            for _ in range(50):
                m = 0.5*(lo + hi)
                if lk_all(path(m), m, side)[j] == L[i, j]: lo = m
                else: hi = m
            pe = 0.5*(lo + hi); M, s = pose(path(pe), pe); _, pts = link_disk(cap, j, M, s, ARM[side])
            P, D, rr, t = min(pts, key=lambda x: abs(x[2]))
            c = ARM[side]['c']; e = -side*Y; u = np.arctan2((P - c) @ X, (P - c) @ e) % (2*np.pi)
            _, ta = arm_point(side, u); wv = float(D @ ta)
            ev.append(dict(phi=pe, ring=j, lk_from=int(L[i, j]), lk_to=int(L[i+1, j]), a=path(pe), u_deg=np.degrees(u),
                           t_cap_deg=np.degrees(t) % 360, angle=np.degrees(np.arccos(np.clip(wv, -1, 1))), w=wv, miss=rr))
    ev.sort(key=lambda e: e['phi'])
    S = L.sum(axis=1)
    print(f'{label}: {len(ev)} crossing events with arm({"+" if side > 0 else "-"}) per quarter turn; '
          f'S(phi) = sum Lk takes values {sorted(set(S.tolist()))}; mean S = {S.mean():+.4f}; linked fraction {np.mean(S != 0):.4f}')
    for e in ev:
        print(f'   phi {e["phi"]:8.4f}  a {e["a"]:.4f}  cap ring {e["ring"]}  Lk {e["lk_from"]:+d}->{e["lk_to"]:+d}  '
              f'arm point u {e["u_deg"]:6.2f} deg  cap t {e["t_cap_deg"]:6.2f} deg  tangent angle {e["angle"]:6.2f} deg  w = cos {e["w"]:+.4f}  (|miss| {abs(e["miss"]):.1e})')
    return ev, ph, S

res = {}
for da in (0.0, 0.02, 0.1, 0.25):
    a0 = a_rot + da + 1e-4
    res[f'fixed a = a_rot + {da}'] = events(lambda p, a0=a0: a0, -1, label=f'fixed height a = {a0:.4f}')
# boundary path: the cap stays on the 1D-2D / 2D-2D contact boundary while turning (interpolated a_min)
PHf = np.arange(0.0, 90.0001, 0.5); AMf = np.array([adm.a_min(p % 90.0)[0] for p in PHf])
bpath = lambda p: float(np.interp(p % 90.0, PHf, AMf)) + 1e-4
res['boundary'] = events(bpath, -1, label='boundary path a = a_min(phi) (sliding 1D-2D/2D-2D contact)')
evp = events(bpath, +1, label='same path, arm(+) (C2 check)')
with open(f'/home/claude/results/stage6_events_beta{beta}.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['path', 'phi_deg', 'a', 'cap_ring', 'lk_from', 'lk_to', 'arm_u_deg', 'cap_t_deg', 'tangent_angle_deg', 'w_cos'])
    for key, (ev, _, _) in res.items():
        for e in ev: w.writerow([key, f'{e["phi"]:.6f}', f'{e["a"]:.6f}', e['ring'], e['lk_from'], e['lk_to'], f'{e["u_deg"]:.4f}', f'{e["t_cap_deg"]:.4f}', f'{e["angle"]:.4f}', f'{e["w"]:.5f}'])
np.savez(f'/home/claude/results/stage6_S_beta{beta}.npz', **{k.replace(' ', '_'): np.c_[v[1], v[2]] for k, v in res.items()}, PHf=PHf, AMf=AMf)

# (d) direction of the internal cycle vs rotation: azimuth (about X) of ring centres, posed at phi = 0
M, s = pose(2.0, 0.0); az = [np.degrees(np.arctan2((M @ cap.C[j])[2], (M @ cap.C[j])[1])) for j in range(cap.N)]
step = (az[1] - az[0] + 180) % 360 - 180
print(f'azimuth of cap ring centres about X: step ring j -> j+1 = {step:+.1f} deg; positive phi turns the cap by +phi.')
print('   => the cusp-switching walker (j -> j+1) advances in azimuth with sign', int(np.sign(step)),
      '; standing (counter-rotating) resonance has Omega of sign', -int(np.sign(step)))
