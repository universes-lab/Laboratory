# DS-B09 · Claude_B · independent frame geometry and checks (stdlib + numpy). R = 1.
import json, sys, numpy as np
from math import pi, sqrt
OUT = sys.argv[1]
ADDR = {k: np.array([2.0 * i, 0, 0]) for i, k in enumerate('ABCDEF')}
P_, Q_ = 0.8, 1.181586833871; EOBL = np.array([0.5, sqrt(3) / 2, 0]); KW = 1.578247006584918
def circle(c):  return lambda t: np.stack([c[0] + np.cos(t), 0 * t + c[1], c[2] + np.sin(t)], -1)
def oblique(O): return lambda t: O + np.outer(P_ * (1 + np.cos(t)), EOBL) + np.outer(Q_ * np.sin(t), [0, 0, 1])   # v0.1 locus: kept only as the rejected control
def surface(O, k=KW):  # Dot DS-B09-A1 witness on the own horn torus; t in [0,2pi) -> theta = t - pi
    def f(t):
        th = t - pi; rho = (1 + np.cos(th)) / 2; z = np.sin(th) / 2; ph = pi / 2 + k * th
        return np.stack([O[0] + rho * np.cos(ph), O[1] + rho * np.sin(ph), O[2] + z], -1)
    return f
def ring_between(a, b):  # canonical: centre between the two named address centres, meridional plane xz
    return dict(kind='circle', centre=((ADDR[a] + ADDR[b]) / 2).tolist(), radius=1.0, span=[a, b])
def frames_thread():
    tab = [('C', 'B', 'A', ('C', 'D')), ('D', 'C', 'B', 'crumpled'), ('D', 'C', 'B', ('D', 'E')), ('E', 'D', 'C', 'crumpled'), ('E', 'D', 'C', ('E', 'F'))]
    out = []
    for k, (h, s, p, kh) in enumerate(tab):
        tori = {'T_H': h, 'T_S': s, 'T_P': p}
        rings = {'K_H': ring_between(*kh) if kh != 'crumpled' else dict(kind='surface', O=ADDR[h].tolist(), k=KW, status='Dot DS-B09-A1 geometric witness on the own torus surface; not a law of form'),
                 'K_S': ring_between(s, h), 'K_P': ring_between(p, s)}
        cusps = {'K_H': ['T_H'], 'K_S': ['T_S', 'T_H'], 'K_P': ['T_P', 'T_S']}
        out.append(dict(frame=f'F{k}', tori=tori, rings=rings, named_cusps=cusps))
    return out
def frames_single():
    out = []
    for k, t in enumerate('CDDCC'):
        out.append(dict(frame=f'F{k}', tori={'T_Q': t}, rings={'K_Q': ring_between('C', 'D')}, named_cusps={'K_Q': ['T_Q']}))
    return out
def curve(r):
    if r['kind'] == 'circle': return circle(np.array(r['centre']))
    if r['kind'] == 'surface': return surface(np.array(r['O']), r['k'])
    return oblique(np.array(r['O']))
def torusF(T, P):  # normalised implicit of the open horn-torus body: rho^2 + z^2 - R*rho  (<0 inside; >= 0 outside; 0 on surface incl. cusp)
    d = P - T; rho = np.hypot(d[:, 0], d[:, 1]); return rho**2 + d[:, 2]**2 - rho
N = 400000; tt = np.linspace(0, 2 * pi, N, endpoint=False)
def check_frame(F):
    tor = {n: ADDR[a] for n, a in F['tori'].items()}; S = {n: curve(r)(tt) for n, r in F['rings'].items()}
    res = {'lengths': {}, 'cusp_pass': {}, 'tangent_at_cusp': {}, 'ring_torus': [], 'ring_ring': [], 'torus_torus': [], 'address_reading': {}, 'front_absence': None}
    for n, P in S.items():
        seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1); res['lengths'][n] = float(seg.sum())
        res['cusp_pass'][n] = {c: float(np.min(np.linalg.norm(P - tor[c], axis=1))) for c in F['named_cusps'][n]}
        # tangent at each named cusp: direction of the curve at the closest sample
        tg = {}
        for c in F['named_cusps'][n]:
            i = int(np.argmin(np.linalg.norm(P - tor[c], axis=1))); v = P[(i + 1) % N] - P[i - 1]; v /= np.linalg.norm(v); tg[c] = float(1 - abs(v[2]))
        res['tangent_at_cusp'][n] = tg
    delta = 0.05
    for n, P in S.items():
        for m, T in tor.items():
            F_ = torusF(T, P); named = m in F['named_cusps'][n]
            mask = np.linalg.norm(P - T, axis=1) > delta if named else np.ones(N, bool)
            ballgap = float(np.min(np.linalg.norm(P - T, axis=1)) - 1)
            res['ring_torus'].append(dict(ring=n, torus=m, named_cusp=named, min_implicit_all=float(F_.min()), min_implicit_outside_cusp_ball=float(F_[mask].min()), excluded_radius=delta if named else 0.0, ball_gap=ballgap))
    names = list(S)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]; A, B = S[a][::40], S[b][::40]
            shared = [c for c in F['named_cusps'][a] if c in F['named_cusps'][b]]
            ma = np.ones(len(A), bool); mb = np.ones(len(B), bool)
            for c in shared: ma &= np.linalg.norm(A - tor[c], axis=1) > delta; mb &= np.linalg.norm(B - tor[c], axis=1) > delta
            dd = np.min(np.linalg.norm(A[ma][:, None, :] - B[mb][None, :, :], axis=2))
            res['ring_ring'].append(dict(a=a, b=b, shared_cusps=shared, min_dist_outside=float(dd), excluded_radius=delta))
    tn = list(tor)
    for i in range(len(tn)):
        for j in range(i + 1, len(tn)):
            d = float(np.linalg.norm(tor[tn[i]] - tor[tn[j]])); res['torus_torus'].append(dict(a=tn[i], b=tn[j], centre_distance=d, relation='boundary point contact at equator' if abs(d - 2) < 1e-12 else ('gap %.6f' % (d - 2))))
    # geometric address reading: open standard balls met by each carrier; ring length outside all standard balls (not assigned to anyone)
    for n, P in S.items():
        met = [k for k, c in ADDR.items() if np.min(np.linalg.norm(P - c, axis=1)) < 1 - 1e-9]
        inside_any = np.zeros(N, bool)
        for c in ADDR.values(): inside_any |= np.linalg.norm(P - c, axis=1) <= 1
        seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)
        res['address_reading'][n] = dict(balls_met=met, length_outside_standard_balls=float(seg[~inside_any].sum()))
    for n, r in F['rings'].items():
        if r['kind'] == 'surface':
            from scipy.spatial import cKDTree
            O = np.array(r['O']); P = S[n]; d = P - O; R_ = np.linalg.norm(d, axis=1); rho = np.hypot(d[:, 0], d[:, 1]); Fv = rho**2 + d[:, 2]**2 - rho
            th = (tt - pi)[::20]; Ps = P[::20]; Rs = R_[::20]; tree = cKDTree(Ps); pairs = tree.query_pairs(0.02, output_type='ndarray'); bad = 0; mind = 9.0
            if len(pairs):
                dth = np.abs(th[pairs[:, 0]] - th[pairs[:, 1]]); dth = np.minimum(dth, 2 * pi - dth); far = (dth > 0.1) & (Rs[pairs[:, 0]] > 0.05) & (Rs[pairs[:, 1]] > 0.05)
                if far.any(): mind = float(np.min(np.linalg.norm(Ps[pairs[far, 0]] - Ps[pairs[far, 1]], axis=1))); bad = int(far.sum())
            # distinct (rho, z) for distinct theta: check strict monotone injectivity of the meridian parametrisation (angle on the tube circle)
            psi = np.arctan2(d[:, 2], rho - 0.5); inj = bool(np.all(np.diff(np.unwrap(psi)) > 0))
            t0 = P[1] - P[0]; t1 = P[0] - P[-1]; t0 /= np.linalg.norm(t0); t1 /= np.linalg.norm(t1)
            KS = S.get('K_S'); ks_min = float(cKDTree(P[::10][R_[::10] > 0.05]).query(KS[::10][np.linalg.norm(KS[::10] - O, axis=1) > 0.05])[0].min()) if KS is not None else None
            res['front_absence'] = dict(ring=n, kind='surface witness', max_R=float(R_.max()), argmax_theta=float((tt - pi)[np.argmax(R_)]), argmax_point=(P[np.argmax(R_)] - O).tolist(), max_abs_surface_implicit=float(np.abs(Fv).max()),
                min_surface_implicit=float(Fv.min()), gap_to_front_ball=float(np.min(np.linalg.norm(P - (O + [2, 0, 0]), axis=1)) - 1), gap_to_back_ball=float(np.min(np.linalg.norm(P - (O - [2, 0, 0]), axis=1)) - 1),
                self_pairs_within_0p02_far_in_theta=bad, self_min_dist_close_pairs=mind, meridian_injective=inj, tangent_closure=float(1 - abs(np.dot(t0, t1))), tangent_z=float(1 - abs(t0[2])), K_S_min_dist_outside_cusp_ball=ks_min,
                length_outside_standard_balls=float(res['address_reading'][n]['length_outside_standard_balls']))
        if r['kind'] == 'oblique':
            O = np.array(r['O']); P = S[n]; E = O + np.array([2.0, 0, 0]); Tt = O + 2 * EOBL
            u = 1 + np.cos(tt); br = (P_**2 - Q_**2) * u + 2 * Q_**2 - P_
            res['front_absence'] = dict(ring=n, max_dx=float((P[:, 0] - O[0]).max()), gap_to_front_ball=float(np.min(np.linalg.norm(P - E, axis=1)) - 1), min_bracket=float(br.min()), bracket_formula='u[(p^2-q^2)u+2q^2-Rp], u=1+cos t', behind_KS_max_dx=None,
                                        transverse_conditional_T_min_dist=float(np.min(np.linalg.norm(P - Tt, axis=1))), D_exit_length_outside=float(res['address_reading'][n]['length_outside_standard_balls']))
    # longitudinal unique addresses from the geometric reading (tori + rings), compared with the table
    uniq = sorted(set(F['tori'].values()) | {k for n in S for k in res['address_reading'][n]['balls_met']})
    res['unique_longitudinal'] = uniq
    return res
def rejected_control():  # v0.1 oblique locus — rejected by the Author 18:26; numbers kept only as the control
    O = ADDR['D']; P = oblique(O)(tt); R_ = np.linalg.norm(P - O, axis=1); seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)
    return dict(max_R=float(R_.max()), length_outside_own_ball=float(seg[R_ > 1].sum()), verdict='leaves the own closed ball |X-O|<=R; rejected (DS-B09-A1)')
def address_model(thread):  # separate from geometry: C13 address model conditions on the given table
    idx = {k: i for i, k in enumerate('ABCDEF')}; rep = []
    for k, F in enumerate(thread):
        t = [idx[F['tori'][n]] for n in ('T_H', 'T_S', 'T_P')]
        ringset = {n: (r['span'] if r['kind'] == 'circle' else [F['tori']['T_H']]) for n, r in F['rings'].items()}
        D1 = len(set(t)) == 3; D2 = all(abs(t[j - 1] - t[j]) == 1 for j in (1, 2)); canon = [tuple(r['span']) for r in F['rings'].values() if r['kind'] == 'circle']; D3 = len(canon) == len(set(canon))
        own = {'T_H': set(ringset['K_H']) | {F['tori']['T_H']}, 'T_S': set(ringset['K_S']) | {F['tori']['T_S']}, 'T_P': set(ringset['K_P']) | {F['tori']['T_P']}}
        pn = None
        if k: prev = rep[-1]['own']; pn = all(F['tori'][n] in prev[n] for n in own)
        uniq = sorted(set().union(*own.values()))
        rep.append(dict(frame=F['frame'], D1=D1, D2=D2, D3=D3, P_nepr=pn, own={n: sorted(v) for n, v in own.items()}, unique=uniq, count=len(uniq)))
    for k in range(1, 5):
        a, b = thread[k - 1], thread[k]; rep[k]['torus_event'] = a['tori'] != b['tori']; rep[k]['ring_event_H'] = a['rings']['K_H'] != b['rings']['K_H'] and not rep[k]['torus_event']
        pa, pb = set(rep[k - 1]['unique']), set(rep[k]['unique']); rep[k]['released'] = sorted(pa - pb); rep[k]['attached'] = sorted(pb - pa)
    return rep
th, sg = frames_thread(), frames_single()
out = dict(R=1, addresses={k: v.tolist() for k, v in ADDR.items()}, torus='horn torus, axis z, major = minor = R/2, cusp at the address centre',
           
           thread=[dict(F, checks=check_frame(F)) for F in th], single=[dict(F, checks=check_frame(F)) for F in sg], address_model=address_model(th), rejected_v01_locus=rejected_control(),
           surface_witness=dict(k=KW, formula='theta in [-pi,pi]: rho=R(1+cos theta)/2, z=R sin theta/2, phi=pi/2+k theta', length_exact_integral=None))
json.dump(out, open(OUT, 'w'), indent=1)
for mode in ('thread', 'single'):
    for F in out[mode]:
        c = F['checks']; rt = [x for x in c['ring_torus']]
        print(mode, F['frame'], 'len', {k: round(v - 2 * pi, 9) for k, v in c['lengths'].items()}, 'cusp', {k: max(v.values()) for k, v in c['cusp_pass'].items()},
              'minF_named_out', round(min([x['min_implicit_outside_cusp_ball'] for x in rt if x['named_cusp']] or [9]), 6), 'minF_all', round(min(x['min_implicit_all'] for x in rt), 9),
              'ballgap_other', round(min([x['ball_gap'] for x in rt if not x['named_cusp']] or [9]), 6), 'rr', [(x['a'], x['b'], round(x['min_dist_outside'], 5)) for x in c['ring_ring']],
              'uniq', c['unique_longitudinal'], 'read', {k: v['balls_met'] for k, v in c['address_reading'].items()}, 'fa', c['front_absence'] and {k: (round(v, 6) if isinstance(v, float) else v) for k, v in c['front_absence'].items()})
for r in out['address_model']: print(r['frame'], r['count'], r['unique'], 'D1-3', r['D1'], r['D2'], r['D3'], 'Pnepr', r['P_nepr'], 'tor', r.get('torus_event'), 'ring', r.get('ring_event_H'), 'rel', r.get('released'), 'att', r.get('attached'))

from scipy.integrate import quad
L = quad(lambda th: np.sqrt(0.25 + KW**2 * (1 + np.cos(th))**2 / 4), -pi, pi, epsabs=1e-14, epsrel=1e-14)[0]
out['surface_witness']['length_exact_integral'] = L; json.dump(out, open(OUT, 'w'), indent=1)
print('surface length quad', repr(L), 'minus 2pi', L - 2 * pi); print('rejected', out['rejected_v01_locus'])
