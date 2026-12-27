# DS-B10 · Claude_B · independent Python reference: conditional sparse bundle of three parallel Qf threads (A, B, C),
# each = exact transverse copy of the DS-B09-A1 v0.2 frames. R = 1. Discrete frames only, no interpolation.
import json, sys, numpy as np
from math import pi, sqrt, ceil
from scipy.spatial import cKDTree
from scipy.integrate import quad
OUT = sys.argv[1]
R = 1.0; KW = 1.578247006584918; NADDR = 7                       # addresses 0..6 along +x, step 2R
AX = {'A': (0.0, 0.0), 'B': (2.5, 0.0), 'C': (1.25, 2.5 * sqrt(3) / 2)}   # transverse (y, z) of the thread axes (DS-B10 §2)
def addr(j, i): y, z = AX[j]; return np.array([2.0 * i, y, z])
def local_frame(j, t):
    s = ceil(t / 2); iP, iS, iH = s, s + 1, s + 2
    tori = {'T_P': iP, 'T_S': iS, 'T_H': iH}
    circ = lambda a, b: dict(kind='circle', span=[a, b], centre=((addr(j, a) + addr(j, b)) / 2).tolist(), radius=R, plane='xz of own axis')
    rings = {'K_P': circ(iP, iS), 'K_S': circ(iS, iH),
             'K_H': circ(iH, iH + 1) if t % 2 == 0 else dict(kind='surface', O=addr(j, iH).tolist(), k=KW, address=iH)}
    cusps = {'K_P': ['T_P', 'T_S'], 'K_S': ['T_S', 'T_H'], 'K_H': ['T_H']}
    return dict(thread=j, t=t, s=s, tori=tori, rings=rings, named_cusps=cusps)
MODES = {'common': lambda n: {'A': n, 'B': n, 'C': n}, 'shift': lambda n: {'A': n, 'B': n, 'C': n + 1}}
N = 20001; tt = np.linspace(0, 2 * pi, N, endpoint=False)
def curve(r):
    if r['kind'] == 'circle':
        c = np.array(r['centre']); return np.stack([c[0] + np.cos(tt), c[1] + 0 * tt, c[2] + np.sin(tt)], -1)
    O = np.array(r['O']); th = tt - pi; rho = (1 + np.cos(th)) / 2; z = np.sin(th) / 2; ph = pi / 2 + r['k'] * th
    return np.stack([O[0] + rho * np.cos(ph), O[1] + rho * np.sin(ph), O[2] + z], -1)
def torusF(T, P): d = P - T; rho = np.hypot(d[:, 0], d[:, 1]); return rho**2 + d[:, 2]**2 - rho          # <0 open body, 0 surface
def torus_dist(T, P): d = P - T; rho = np.hypot(d[:, 0], d[:, 1]); return np.sqrt((rho - .5)**2 + d[:, 2]**2) - .5   # signed distance to surface
U, V = np.meshgrid(np.linspace(0, 2 * pi, 361), np.linspace(0, 2 * pi, 181)); rr = .5 + .5 * np.cos(V)
TOR = np.stack([rr * np.cos(U), rr * np.sin(U), .5 * np.sin(V)], -1).reshape(-1, 3)              # horn torus surface mesh
def thread_checks(F):
    tor = {n: addr(F['thread'], i) for n, i in F['tori'].items()}; S = {n: curve(r) for n, r in F['rings'].items()}; ax = np.array([0, *AX[F['thread']]])
    c = dict(lengths={}, cusp={}, max_step={}, transverse_max={}, ring_torus=[], ring_ring=[], torus_torus=[], witness=None)
    for n, P in S.items():
        seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1); c['lengths'][n] = float(seg.sum()); c['max_step'][n] = float(seg.max())
        c['cusp'][n] = {m: float(np.linalg.norm(P - tor[m], axis=1).min()) for m in F['named_cusps'][n]}
        c['transverse_max'][n] = float(np.hypot(P[:, 1] - ax[1], P[:, 2] - ax[2]).max())
    for n, P in S.items():
        for m, T in tor.items():
            named = m in F['named_cusps'][n]; d = np.linalg.norm(P - T, axis=1); Fv = torusF(T, P); mask = d > .05 if named else np.ones(N, bool)
            c['ring_torus'].append(dict(ring=n, torus=m, named=named, kind=F['rings'][n]['kind'], min_F_all=float(Fv.min()), min_F_outside_cusp=float(Fv[mask].min()), ball_gap=float(d.min() - 1)))
    nm = list(S)
    for a in range(3):
        for b in range(a + 1, 3):
            A, B = nm[a], nm[b]; sh = [m for m in F['named_cusps'][A] if m in F['named_cusps'][B]]
            PA, PB = S[A], S[B]
            for m in sh: PA = PA[np.linalg.norm(PA - tor[m], axis=1) > .05]; PB = PB[np.linalg.norm(PB - tor[m], axis=1) > .05]
            c['ring_ring'].append(dict(a=A, b=B, shared=sh, min=float(cKDTree(PB).query(PA)[0].min())))
    tn = list(tor)
    for a in range(3):
        for b in range(a + 1, 3): c['torus_torus'].append(dict(a=tn[a], b=tn[b], d=float(np.linalg.norm(tor[tn[a]] - tor[tn[b]]))))
    if F['rings']['K_H']['kind'] == 'surface':
        P = S['K_H']; O = tor['T_H']; d = P - O; Rr = np.linalg.norm(d, axis=1); i = int(Rr.argmax())
        th = tt - pi; psi = np.unwrap(np.arctan2(np.sin(th), np.cos(th)))
        t0 = P[1] - P[0]; t1 = P[0] - P[-1]; t0 /= np.linalg.norm(t0); t1 /= np.linalg.norm(t1)
        c['witness'] = dict(max_R=float(Rr.max()), argmax_theta=float(th[i]), argmax_dir=(d[i] / Rr[i]).tolist(), max_abs_F=float(np.abs(torusF(O, P)).max()),
                            meridian_injective=bool(np.all(np.diff(psi) > 0)), tangent_closure=float(1 - abs(t0 @ t1)), tangent_z=float(1 - abs(t0[2])),
                            gap_front_ball=float(np.linalg.norm(P - (O + [2, 0, 0]), axis=1).min() - 1), gap_back_ball=float(np.linalg.norm(P - (O - [2, 0, 0]), axis=1).min() - 1))
    # geometric reading: which open standard balls of the own axis does each carrier enter
    met = set(F['tori'].values())
    for n, P in S.items():
        for i in range(-1, NADDR + 1):
            if np.any(np.linalg.norm(P - addr(F['thread'], i), axis=1) < 1 - 1e-9): met.add(i)
    c['unique'] = sorted(met)
    return c, S, tor
def bundle_checks(TH):  # TH: {j: (F, S, tor)}; inter-thread pairs
    out = []
    js = list(TH)
    for a in range(3):
        for b in range(a + 1, 3):
            ja, jb = js[a], js[b]; Fa, Sa, Ta = TH[ja]; Fb, Sb, Tb = TH[jb]
            d_ax = float(np.hypot(AX[ja][0] - AX[jb][0], AX[ja][1] - AX[jb][1]))
            rr_ = min(float(cKDTree(Sb[m]).query(Sa[n])[0].min()) for n in Sa for m in Sb)
            rt = min(float(torus_dist(T, P).min()) for P in Sa.values() for T in Tb.values()); rt2 = min(float(torus_dist(T, P).min()) for P in Sb.values() for T in Ta.values())
            tt_ = min(float(torus_dist(T2, TOR + T1).min()) for T1 in Ta.values() for T2 in Tb.values())
            balls = [addr(ja, i) for i in range(NADDR)], [addr(jb, i) for i in range(NADDR)]
            bb = min(float(np.linalg.norm(p - q)) - 2 for p in balls[0] for q in balls[1])
            cusp_other = min(float(np.linalg.norm(P - T, axis=1).min()) for (S_, T_) in ((Sa, Tb), (Sb, Ta)) for P in S_.values() for T in T_.values())
            out.append(dict(pair=ja + jb, axis_distance=d_ax, analytic_bound=d_ax - 2 * R, ring_ring=rr_, ring_torus=min(rt, rt2), torus_torus=tt_, ball_ball=bb, ring_to_foreign_cusp=cusp_other))
    return out
res = dict(source='DS-B10 Claude_B independent Python reference', R=R, axes_yz=AX, address_step=2 * R, addresses=list(range(NADDR)), k=KW, modes={})
L = quad(lambda th: np.sqrt(.25 + KW**2 * (1 + np.cos(th))**2 / 4), -pi, pi, epsabs=1e-13, epsrel=1e-13, limit=200)[0]; res['witness_length_quad'] = L
for mode, tf in MODES.items():
    frames = []
    for n in range(7):
        ts = tf(n); TH = {}; fr = dict(n=n, threads={})
        for j in 'ABC':
            F = local_frame(j, ts[j]); c, S, tor = thread_checks(F); TH[j] = (F, S, tor)
            fr['threads'][j] = dict(F, tori_coords={k: v.tolist() for k, v in tor.items()}, checks=c, unique_count=len(c['unique']))
        fr['bundle'] = bundle_checks(TH); fr['total_unique'] = sum(fr['threads'][j]['unique_count'] for j in 'ABC')
        frames.append(fr); print(mode, n, {j: (ts[j], fr['threads'][j]['unique_count']) for j in 'ABC'}, fr['total_unique'], [(b['pair'], round(min(b['ring_ring'], b['ring_torus'], b['torus_torus'], b['ball_ball']), 6)) for b in fr['bundle']], flush=True)
    shift = {j: frames[-1]['threads'][j]['tori_coords']['T_P'][0] - frames[0]['threads'][j]['tori_coords']['T_P'][0] for j in 'ABC'}
    res['modes'][mode] = dict(frames=frames, shift_x_first_to_last=shift, counts=[[f['threads'][j]['unique_count'] for j in 'ABC'] for f in frames], totals=[f['total_unique'] for f in frames])
allth = [res['modes'][m]['frames'][n]['threads'][j] for m in res['modes'] for n in range(7) for j in 'ABC']
allb = [b for m in res['modes'] for f in res['modes'][m]['frames'] for b in f['bundle']]
summ = dict(max_len_dev=max(abs(v - 2 * pi) for T in allth for v in T['checks']['lengths'].values()),
            max_cusp=max(v for T in allth for d in T['checks']['cusp'].values() for v in d.values()),
            max_transverse=max(v for T in allth for v in T['checks']['transverse_max'].values()),
            max_step=max(v for T in allth for v in T['checks']['max_step'].values()),
            min_F_canon_outside_cusp=min(x['min_F_outside_cusp'] for T in allth for x in T['checks']['ring_torus'] if x['named'] and x['kind'] == 'circle'),
            min_F_canon_all=min(x['min_F_all'] for T in allth for x in T['checks']['ring_torus'] if x['kind'] == 'circle'),
            min_ballgap_unnamed=min(x['ball_gap'] for T in allth for x in T['checks']['ring_torus'] if not x['named']),
            min_ringring_shared=min(x['min'] for T in allth for x in T['checks']['ring_ring'] if x['shared']),
            min_ringring_unshared=min([x['min'] for T in allth for x in T['checks']['ring_ring'] if not x['shared']] + [9]),
            witness_max_R=max(T['checks']['witness']['max_R'] for T in allth if T['checks']['witness']),
            witness_max_abs_F=max(T['checks']['witness']['max_abs_F'] for T in allth if T['checks']['witness']),
            witness_count=sum(1 for T in allth if T['checks']['witness']),
            inter_min={k: min(b[k] for b in allb) for k in ('ring_ring', 'ring_torus', 'torus_torus', 'ball_ball', 'ring_to_foreign_cusp')},
            analytic_bound=min(b['analytic_bound'] for b in allb))
res['summary'] = summ; print(json.dumps(summ, indent=1)); print('witness length quad - 2pi', L - 2 * pi)
for m in res['modes']: print(m, res['modes'][m]['counts'], res['modes'][m]['totals'], res['modes'][m]['shift_x_first_to_last'])
json.dump(res, open(OUT, 'w'), separators=(',', ':'))
