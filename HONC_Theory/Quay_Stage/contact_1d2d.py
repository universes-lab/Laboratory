"""Item 3: ring-on-surface (1D-2D) contacts of the cap with H2.
Along the admissible boundary a = a_min(phi) the cap rests on H2; where the limiting pair is a ring and a torus,
the ring touches the torus surface (a genuine stratum: the cap can stand and slide on it).
At each such touching: torus frame at the contact (distance rho from the torus axis, toroidal and poloidal unit
directions, normal), the ring tangent, check t.n = 0, and the in-plane angle psi between the ring tangent and the parallel.
The ring direction splits without remainder into the torus' own (toroidal) and meridional (poloidal) directions:
cos^2 psi + sin^2 psi = 1, unlike a 1D-1D crossing, where only cos(theta) of the direction is shared.
Speed-matched ('meshing') regime [G]: the circulation density is continuous at the contact -> torus own period
T_own = 2 pi rho / (v |cos psi|), meridional period T_mer = 2 pi b / (v |sin psi|), ring period 2 pi R / v."""
import numpy as np, sys, csv, re
from scipy.optimize import minimize_scalar
from stage6 import *

beta = float(sys.argv[1]) if len(sys.argv) > 1 else 63.49
cap = Cap(beta); adm = Admissible(cap)
rows = list(csv.DictReader(open(f'/home/claude/results/stage6_amin_beta{beta}.csv')))
H = adm.H; Hr = adm.Hr
def frame(p, c, ax):
    d = p - c; z = d @ ax; dp = d - z*ax; rho = np.linalg.norm(dp); er = dp/rho
    q = c + TA*er; nrm = (p - q)/np.linalg.norm(p - q); et = np.cross(ax, er); ep = np.cross(nrm, et)
    v = np.degrees(np.arctan2((p - q) @ ax, (p - q) @ er))          # poloidal angle: 0 = outer equator, 180 = cusp side
    return rho, et, ep, nrm, v
def ring_fun(kind, idx, M, s):
    if kind == 'cap': return lambda t: tuple(x[0] for x in cap.ring(idx, t, M, s))
    if idx == 6: f = lambda t: (np.cos(t)*Y + np.sin(t)*Z, -np.sin(t)*Y + np.cos(t)*Z); pts = H['own']
    else:
        side = +1 if idx < 3 else -1; jr = idx % 3; c = np.array([0., side*(2*jr + 1), 0.]); e = -side*Y; pts = H['rings'][idx]
        f = lambda t: (c + np.cos(t)*e + np.sin(t)*X, -np.sin(t)*e + np.cos(t)*X)
    def g(t):                                                        # orientation taken from the stored oriented polyline
        p, tv = f(t); i = int(np.argmin(np.linalg.norm(pts - p, axis=1))); T = pts[(i + 1) % len(pts)] - pts[i - 1]
        return p, tv*np.sign(T @ tv)
    return g
out = []
for r in rows:
    ph = float(r['phi_deg']); a = float(r['a_min']); nm = r['limiting_pair']; M, s = pose(a, ph)
    m1 = re.match(r'cap ring (\d+) / H torus y=([+-]\d+)', nm); m2 = re.match(r'(.+) / cap torus (\d+)', nm)
    if m1:
        j = int(m1.group(1)); yv = float(m1.group(2)); c, ax = np.array([0., yv, 0.]), X; F = ring_fun('cap', j, M, s); who = f'cap ring {j} on H torus y={yv:+.0f}'
    elif m2:
        i = adm.Hname.index(m2.group(1)); k = int(m2.group(2)); c, ax = cap.tori(M, s)[k]; F = ring_fun('H', i, M, s); who = f'{m2.group(1)} on cap torus {k}'
    else:
        out.append((ph, a, nm, None)); continue
    tg = np.linspace(0, 2*np.pi, 4000, endpoint=False); dd = [tor_dist(F(t)[0][None, :], c, ax)[0] for t in tg]; t0 = tg[int(np.argmin(dd))]
    rs = minimize_scalar(lambda t: tor_dist(F(t)[0][None, :], c, ax)[0], bracket=(t0 - 0.01, t0, t0 + 0.01), tol=1e-12)
    p, tv = F(rs.x); tv = tv/np.linalg.norm(tv); rho, et, ep, nrm, v = frame(p, c, ax)
    psi = np.degrees(np.arctan2(tv @ ep, tv @ et))
    out.append((ph, a, who, dict(gap=rs.fun, rho=rho, tn=tv @ nrm, psi=psi, v=v,
                                 Town=2*np.pi*rho/max(abs(np.cos(np.radians(psi))), 1e-9), Tmer=2*np.pi*TB/max(abs(np.sin(np.radians(psi))), 1e-9))))
print(f'beta = {beta}: contacts along the boundary path a_min(phi), one quarter turn (ring period 2pi = {2*np.pi:.3f} R/v)')
print(' phi    a_min   contact                          gap      t.n     rho    pol.angle   psi     T_own/T_ring  T_mer/T_ring')
for ph, a, who, d in out:
    if d is None: print(f'{ph:5.1f}  {a:.4f}  {who} (2D-2D)'); continue
    print(f'{ph:5.1f}  {a:.4f}  {who:32s} {d["gap"]:+.1e}  {d["tn"]:+.3f}  {d["rho"]:.3f}  {d["v"]:7.1f}  {d["psi"]:7.1f}   {d["Town"]/(2*np.pi):9.3f}   {d["Tmer"]/(2*np.pi):9.3f}')
n1 = sum(1 for o in out if o[3] is not None); print(f'\n1D-2D-limited angles: {n1} of {len(out)}; the rest are 2D-2D (torus on torus)')
with open(f'/home/claude/results/stage6_contacts_beta{beta}.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['phi_deg', 'a_min', 'contact', 'rho', 'poloidal_angle_deg', 'psi_deg', 'Town_over_Tring', 'Tmer_over_Tring'])
    for ph, a, who, d in out:
        w.writerow([ph, f'{a:.6f}', who] + ([f'{d["rho"]:.5f}', f'{d["v"]:.2f}', f'{d["psi"]:.2f}', f'{d["Town"]/(2*np.pi):.4f}', f'{d["Tmer"]/(2*np.pi):.4f}'] if d else ['', '', '', '', '']))
print('reference (Qd-type): ring along the outer equator, rho = R, psi = 0 -> T_own = T_ring (1:1), no meridional rotation')
