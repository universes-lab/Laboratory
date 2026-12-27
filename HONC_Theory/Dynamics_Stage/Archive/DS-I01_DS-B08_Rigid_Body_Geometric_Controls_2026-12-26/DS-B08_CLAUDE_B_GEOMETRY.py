# DS-B08 · Claude_B independent geometry + conditional-shell diagnostics (does not import Dot's or Claude_A's code)
import json, sys, numpy as np
from math import pi, sqrt
IN = sys.argv[1]; OUT = sys.argv[2]
d = np.load(IN, allow_pickle=False); MX = d['M1_x'].astype(float); MR = d['M1_r'].astype(float)
# ---------- M1 profile checks (frustums, area incl. wall discs) ----------
def frustV(x, r): return float(np.sum(np.pi * np.diff(x) * (r[:-1]**2 + r[:-1]*r[1:] + r[1:]**2) / 3))
def zoneV(a, b):
    m = (MX >= a - 1e-12) & (MX <= b + 1e-12); return frustV(MX[m], MR[m])
lat = float(np.sum(np.pi * (MR[:-1] + MR[1:]) * np.hypot(np.diff(MX), np.diff(MR))))
area = lat + np.pi * MR[0]**2 + np.pi * MR[-1]**2
rr = lambda x: np.interp(x, MX, MR, left=0.0, right=0.0)
xs = np.linspace(-1, 1, 400001); ov2 = float(np.trapezoid(np.pi * np.minimum(rr(xs), rr(xs + 2))**2, xs))  # Qf_i local x vs neighbour shifted by 2R
neck_i = int(np.argmin(np.where((MX > 1.2) & (MX < 2.0), MR, 9)))
M1 = dict(V_L=zoneV(-1, 1), V_U2=zoneV(1, 2), V_F=zoneV(2, 3), area=area, overlap_coaxial_2R=ov2, neck_x=float(MX[neck_i]), neck_r=float(MR[neck_i]), r_at_1=float(rr(1.0)), r_at_2=float(rr(2.0)), rmax=float(MR.max()))
# ---------- poses (independent implementation: full 3D rigid transforms) ----------
def Rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
STEPS = [(0, [0], 1), (0, [1, 2], 1), (1, [2], -1), (1, [0, 1], -1)]
def acts(first_sign):
    return [(pv, ids, sg * f * pi / 3, k) for k, (sg, (pv, ids, f)) in enumerate([(s, st) for s in (first_sign, -first_sign) for st in STEPS])]
def start():  # each Qf: rotation matrix Q (body->world), translation t (= cusp T)
    return [dict(Q=np.eye(3), t=np.array([-2. * i, 0, 0])) for i in range(3)]
def apply(S, pv, ids, th):
    M = Rz(th); c = S[pv]['t'].copy(); out = [dict(Q=s['Q'].copy(), t=s['t'].copy()) for s in S]
    for i in ids: out[i]['Q'] = M @ S[i]['Q']; out[i]['t'] = c + M @ (S[i]['t'] - c)
    return out
def state_at(first_sign, k, u=0.0):
    S = start(); A = acts(first_sign)
    for j in range(k): S = apply(S, *A[j][:3])
    if u > 0 and k < 8: S = apply(S, A[k][0], A[k][1], A[k][2] * u)
    return S
T_ = lambda s: s['t']; E_ = lambda s: s['Q'] @ np.array([1., 0, 0]); AX_ = lambda s: s['Q'] @ np.array([0, 0, 1.])
# sampled geometry for brute-force checks
th = np.linspace(0, 2 * pi, 181)[:-1]; ph = np.linspace(0, 2 * pi, 91)[:-1]; TH, PH = np.meshgrid(th, ph); RR = .5 + .5 * np.cos(PH)
TOR = np.stack([(RR * np.cos(TH)).ravel(), (RR * np.sin(TH)).ravel(), (.5 * np.sin(PH)).ravel()], 1)
al = np.linspace(0, 2 * pi, 1441)[:-1]; RING = np.stack([1 + np.cos(al), 0 * al, np.sin(al)], 1); RING2 = RING[::6]
W = lambda s, P: P @ s['Q'].T + s['t']
def torusF(s, P):  # implicit horn-torus value in body frame (<0 inside the open body)
    q = (P - s['t']) @ s['Q']; return (np.hypot(q[:, 0], q[:, 1]) - .5)**2 + q[:, 2]**2 - .25
def check(S):
    r = {}
    T = [T_(s) for s in S]; E = [E_(s) for s in S]
    r['axis_z'] = max(float(np.linalg.norm(AX_(s) - [0, 0, 1])) for s in S); r['e_in_xy'] = max(abs(float(e[2])) for e in E)
    # named cusp incidences: ring K_j meets the axis line of torus i exactly at cusp T_i  <=> T_i in {T_j, T_j+2e_j}
    names = [[j for j in range(3) if min(np.linalg.norm(T[i] - T[j]), np.linalg.norm(T[i] - T[j] - 2 * E[j])) < 1e-9] for i in range(3)]
    r['names'] = names; r['names_ok'] = names == [[0, 1], [1, 2], [2]]
    # tangent of K_j at the cusp it occupies: ring plane span(e_j, z), tangent at antipodal axis points = ±z
    tg = 0.0
    for i in range(3):
        for j in names[i]:
            O = T[j] + E[j]; v = T[i] - O; t_ = np.cross(np.cross(E[j], [0, 0, 1.]), v); t_ /= np.linalg.norm(t_); tg = max(tg, 1 - abs(t_[2]))
    r['tangent_dev'] = tg
    D = [[float(np.linalg.norm(T[i] - T[j])) for j in range(3)] for i in range(3)]
    r['d01'], r['d12'], r['d02'] = D[0][1], D[1][2], D[0][2]; r['gap_nonadj'] = D[0][2] - 2
    # ring vs every foreign/own torus body by sampling (<0 = inside open body); cusp points give 0
    mF = 9.0
    for j in range(3):
        P = W(S[j], RING)
        for i in range(3): mF = min(mF, float(torusF(S[i], P).min()))
    r['ring_in_torus_minF'] = mF
    # ring-ring: exact intersection test (vertical planes) + sampled min distance away from shared cusps
    extra = 0; mind = 9.0
    for i in range(3):
        for j in range(i + 1, 3):
            Pi, Pj = W(S[i], RING2), W(S[j], RING2)
            dd = np.linalg.norm(Pi[:, None, :] - Pj[None, :, :], axis=2)
            shared = [T[k] for k in range(3) if (i in names[k] and j in names[k])]
            mask = np.ones_like(dd, bool)
            for c in shared: mask &= (np.linalg.norm(Pi - c, axis=1)[:, None] > 0.15) & (np.linalg.norm(Pj - c, axis=1)[None, :] > 0.15)
            if mask.any(): mind = min(mind, float(dd[mask].min()))
            M = np.array([E[i][:2], -E[j][:2]]).T
            if abs(np.linalg.det(M)) > 1e-9:
                a, b = np.linalg.solve(M, (T[j] - T[i])[:2])
                if -1e-9 <= a <= 2 + 1e-9 and -1e-9 <= b <= 2 + 1e-9 and abs((a - 1)**2 - (b - 1)**2) < 1e-8:
                    if not ((abs(a) < 1e-8 or abs(a - 2) < 1e-8) and (abs(b) < 1e-8 or abs(b - 2) < 1e-8)): extra += 1
    r['ring_ring_extra'] = extra; r['ring_ring_mind_off_cusp'] = mind
    return r
# ---------- conditional M1 regions ----------
def zone_masks(s, P):
    q = (P - s['t']) @ s['Q']; x = q[:, 0]; rho2 = q[:, 1]**2 + q[:, 2]**2; ins = (x >= -1) & (x <= 3) & (rho2 <= rr(x)**2)
    return {'L': ins & (x < 1), 'U': ins & (x >= 1) & (x <= 2), 'F': ins & (x > 2)}
def grid_for(S, h):
    lo = np.min([s['t'] for s in S], 0) - 3.4; hi = np.max([s['t'] for s in S], 0) + 3.4; lo[2], hi[2] = -1.4, 1.4
    ax = [np.arange(lo[k] + h / 2, hi[k], h) for k in range(3)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); return G, h**3
def shell_diag(S, h):
    G, dv = grid_for(S, h); Z = [zone_masks(s, G) for s in S]; out = {'h': h, 'vol': [], 'pair': {}, 'pair_total': {}}
    for i in range(3): out['vol'].append({z: float(Z[i][z].sum() * dv) for z in 'LUF'})
    for i in range(3):
        for j in range(i + 1, 3):
            out['pair'][f'{i}{j}'] = {a + b: float((Z[i][a] & Z[j][b]).sum() * dv) for a in 'LUF' for b in 'LUF'}
            ui = Z[i]['L'] | Z[i]['U'] | Z[i]['F']; uj = Z[j]['L'] | Z[j]['U'] | Z[j]['F']; out['pair_total'][f'{i}{j}'] = float((ui & uj).sum() * dv)
    # carriers of Qf j inside zones of Qf i (fraction of sample points); own carriers inside own U (L∪U)
    car = []
    for i in range(3):
        for j in range(3):
            for nm, B in (('T', TOR), ('K', RING)):
                P = W(S[j], B); zm = zone_masks(S[i], P)
                for z in 'LUF':
                    fr = float(zm[z].mean())
                    if fr > 0: car.append(dict(region_of=i, zone=z, carrier=f'{nm}{j}', own=(i == j), frac=fr))
    out['carriers'] = car
    return out
def frame_rec(S):
    T = [T_(s) for s in S]; E = [E_(s) for s in S]
    return dict(T=[t.round(12).tolist() for t in T], O=[(t + e).round(12).tolist() for t, e in zip(T, E)], e=[e.round(12).tolist() for e in E])
res = {'M1': M1, 'cycles': {}}
for fs in (1, -1):
    A = acts(fs); C = {'frames': [], 'acts': [], 'poses_checked': 0}
    worst = dict(gap_nonadj=9, ring_in_torus_minF=9, ring_ring_mind_off_cusp=9, tangent_dev=0, axis_z=0, e_in_xy=0); allnames = True; extra = 0
    S0 = state_at(fs, 0)
    for k in range(9):
        S = state_at(fs, k); rec = frame_rec(S); ck = check(S); rec['check'] = ck
        rec['delta'] = (np.array(rec['T'][0]) - np.array(frame_rec(S0)['T'][0])).round(12).tolist()
        rec['shell'] = shell_diag(S, 0.025)
        C['frames'].append(rec)
    for k in range(8):
        pv, ids, thv, _ = A[k]; mins = dict(gap=9, minF=9, mind=9); ovl = []
        for u in np.linspace(0, 1, 121):
            S = state_at(fs, k, u); ck = check(S); C['poses_checked'] += 1
            allnames &= ck['names_ok']; extra += ck['ring_ring_extra']
            for kk in ('gap_nonadj', 'ring_in_torus_minF', 'ring_ring_mind_off_cusp'): worst[kk] = min(worst[kk], ck[kk])
            for kk in ('tangent_dev', 'axis_z', 'e_in_xy'): worst[kk] = max(worst[kk], ck[kk])
            mins['gap'] = min(mins['gap'], ck['gap_nonadj'])
        for u in np.linspace(0, 1, 21):
            sd = shell_diag(state_at(fs, k, u), 0.06); ovl.append([float(u), sd['pair_total']['01'], sd['pair_total']['12'], sd['pair_total']['02']])
        C['acts'].append(dict(act=k + 1, pivot=f'T{pv}', moving=[f'L{i}' for i in ids], theta_deg=float(np.degrees(thv)), min_gap=mins['gap'], overlap_coarse=ovl))
    C['worst'] = worst; C['all_names_ok'] = bool(allnames); C['ring_ring_extra'] = int(extra)
    F0, F4, F8 = C['frames'][0], C['frames'][4], C['frames'][8]
    C['delta4'] = (np.array(F4['T']) - np.array(F0['T'])).round(12).tolist(); C['delta8'] = (np.array(F8['T']) - np.array(F0['T'])).round(12).tolist()
    C['e_restored'] = bool(np.allclose(F8['e'], F0['e']))
    # loci comparison of the conditional regions between frame pairs, per Qf and zone (h=0.025)
    comp = {}
    pairs = [(0, 8)] + [(k, k + 1) for k in range(8)]
    for a, b in pairs:
        Sa, Sb = state_at(fs, a), state_at(fs, b); G, dv = grid_for(Sa + Sb, 0.025); rec = {}
        for i in range(3):
            za, zb = zone_masks(Sa[i], G), zone_masks(Sb[i], G); rec[f'L{i}'] = {z: dict(same=float((za[z] & zb[z]).sum() * dv), vacated=float((za[z] & ~zb[z]).sum() * dv), new=float((zb[z] & ~za[z]).sum() * dv)) for z in 'LUF'}
        comp[f'F{a}-F{b}'] = rec
    C['loci'] = comp
    res['cycles']['+' if fs > 0 else '-'] = C
# DS-T08 probe: tail bend about T1
probe = []
for ang in (60, 119, 120, 121):
    S = apply(start(), 1, [2], np.radians(ang)); T = [T_(s) for s in S]; g = float(np.linalg.norm(T[0] - T[2]) - 2)
    probe.append(dict(theta=ang, T0T2=float(np.linalg.norm(T[0] - T[2])), gap=g))
res['probe'] = probe
json.dump(res, open(OUT, 'w'), indent=1)
C = res['cycles']['+']
print('M1', {k: round(v, 6) for k, v in M1.items()})
print('poses', C['poses_checked'], 'names', C['all_names_ok'], 'extra', C['ring_ring_extra'], 'worst', {k: round(v, 9) for k, v in C['worst'].items()})
print('delta4', C['delta4'][0], 'delta8', C['delta8'][0], 'e restored', C['e_restored'])
for k, f in enumerate(C['frames']): print('F%d' % k, 'T', [np.round(t[:2], 6).tolist() for t in f['T']], 'gap', round(f['check']['gap_nonadj'], 6), 'ovl', {p: round(v, 3) for p, v in f['shell']['pair_total'].items()}, 'vol0', {z: round(v, 3) for z, v in f['shell']['vol'][0].items()})
print('foreign in F (frame0):', [c for c in C['frames'][0]['shell']['carriers'] if not c['own'] and c['zone'] == 'F'])
print('mirror delta4', res['cycles']['-']['delta4'][0], 'delta8', res['cycles']['-']['delta8'][0], 'poses', res['cycles']['-']['poses_checked'], res['cycles']['-']['all_names_ok'])
print('probe', probe)
print('coarse overlap max per act', [round(max(max(o[1:]) for o in a['overlap_coarse']), 3) for a in C['acts']])
