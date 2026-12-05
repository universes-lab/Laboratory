"""Item 1, timing: the standing (counter-rotating) resonance of the cap and the arm/event commensurability.
Cap internal cycle (cusp switching, stage 4 rule) has length L_cyc(beta). If the relative rotation is opposite to the
walker's azimuthal advance with period equal to the cycle time, the cap state stays at the same azimuth relative to H2
and meets the same arm crossing at every quarter turn (C4 of the cap): Omega* = 2 pi / T_cyc, event period T_q = T_cyc/4.
With the D3 budget for the running state on the turning cap ([G], as in stage 5), T_cyc(Omega) = sum dl / sqrt(1 - (Omega rho)^2)
and Omega* is a fixed point. The arm first ring (at rest) has period T_A = 2 pi; ratio r = T_q / T_A decides whether the
arm state is also in phase at successive events. Units R, R/v (v = C)."""
import numpy as np, sys, csv
from scipy.optimize import brentq
from stage6 import Cap, cap_cycle

def cycle(beta):
    cap = Cap(beta); segs, L = cap_cycle(cap)
    A = cap.TA - cap.TA.mean(0); ax = np.linalg.svd(A)[2][-1]                  # molecule axis = normal of the torus-centre plane
    o = cap.TA.mean(0)
    dl = np.concatenate([np.linalg.norm(np.diff(sg, axis=0), axis=1) for sg in segs])
    mids = np.concatenate([0.5*(sg[1:] + sg[:-1]) for sg in segs]) - o
    rho = np.linalg.norm(mids - np.outer(mids @ ax, ax), axis=1)
    return L.sum(), dl, rho
def fixed_point(dl, rho):
    T = lambda Om: np.sum(dl/np.sqrt(1 - (Om*rho)**2)); Om = 2*np.pi/dl.sum()
    for _ in range(200): Om = 2*np.pi/T(Om)
    return Om, T(Om), rho.max()

TA = 2*np.pi; rows = []
print(' beta   L_cyc    Omega*_0   Omega*_D3  max(Om rho)  T_cyc(D3)  T_q=T/4   r=T_q/T_A (no D3 / D3)')
for beta in np.r_[np.arange(61.0, 71.31, 0.5), 63.49]:
    L, dl, rho = cycle(beta); Om, T, rm = fixed_point(dl, rho)
    rows.append((beta, L, 2*np.pi/L, Om, Om*rm, T, T/4, L/4/TA, T/4/TA))
rows.sort()
for r in rows: print(f'{r[0]:6.2f}  {r[1]:7.3f}  {r[2]:8.5f}  {r[3]:8.5f}   {r[4]:6.3f}     {r[5]:7.3f}  {r[6]:7.3f}   {r[7]:.4f} / {r[8]:.4f}')
with open('/home/claude/results/stage6_resonance.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['beta', 'L_cyc', 'Omega0', 'Omega_D3', 'max_Omega_rho', 'T_cyc_D3', 'T_q_D3', 'r_noD3', 'r_D3']); [w.writerow([f'{x:.6f}' for x in r]) for r in rows]

b0 = 63.49; L0, dl0, rho0 = cycle(b0); Om0, T0, _ = fixed_point(dl0, rho0)
for lab, Tq in (('no D3', L0/4), ('D3', T0/4)):
    r = Tq/TA; print(f'\nbeta {b0}, {lab}: T_q = {Tq:.4f}, T_A = {TA:.4f}, r = {r:.5f}')
    for q in (1, 2, 3, 4):
        p = round(q*r); d = q*Tq - p*TA
        print(f'   nearest p/q = {p}/{q}: mismatch per {q} events {d:+.4f} R/v -> slip of one arm period every {abs(q*Tq*TA/d):9.1f} R/v' if d else f'   exact {p}/{q}')
# beta where the arm/event ratio is exactly 3/2 (two events per three arm loops)
for lab, k in (('no D3', 7), ('D3', 8)):
    br = np.array([r[0] for r in rows]); rr = np.array([r[k] for r in rows]) - 1.5
    i = np.nonzero(np.sign(rr[:-1]) != np.sign(rr[1:]))[0]
    if len(i):
        f = (lambda b: cycle(b)[0]/4/TA - 1.5) if k == 7 else (lambda b: fixed_point(*cycle(b)[1:])[1]/4/TA - 1.5)
        bs = brentq(f, br[i[0]], br[i[0]+1], xtol=1e-6); print(f'exact 3:2 ({lab}) at beta = {bs:.4f} deg')
    else: print(f'no exact 3:2 ({lab}) in the window')
