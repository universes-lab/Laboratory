# -*- coding: utf-8 -*-
"""
IN-C / IN-C2 reproduction script (Claude_A, 2026-12-14). Pure numpy; run:  python3 in_c2_reproduce.py
Part A  — ORIGINAL IN-C cells, verbatim (figure model and the §3 table cell), with the located error.
Part B  — IN-C2 engine: mirror prehistories up to arrival at B, then free exit of Q0 by explicit rules.
Writes: in_c2_profiles.csv, in_c2_free_exit.csv, in_c2_rext_decodability.csv
"""
import numpy as np, csv

# =====================================================================================
# Part A1. ORIGINAL figure model of IN-C (cell run_tqh28ha40g0j7sevgpm6skfwpk, plotting removed)
# Line of L=101 places, all arrays zero before frame t=0; arrival at B=50 at frame k=64 (warm-up 64 frames).
# Q0 place: occ(t) = B + direction*floor((t-k)/M). Each frame: relay update from frame t-1 (skipped at t=0),
# then the source sets its own place to S. Q0's input at frame t = values of frame t-1 at occ(t)-1 and occ(t)+1.
# Boundaries: values beyond the line are 0 (channels receive 0 at the edges; matte sums omit outside places).
# =====================================================================================
def fig_model(M=8, rule="matte", direction=1, L=101, B=50, k=64, S=1.0, w0=0.6, T=100):
    def occ(t): return B + direction * ((t - k) // M)
    R = np.zeros(L); Lc = np.zeros(L); u = np.zeros(L); h = np.zeros(L)
    out = np.zeros((T + 1, L))
    for t in range(T + 1):
        x = occ(t)
        if rule == "matte":
            if t > 0:
                un = np.zeros(L)
                for d in (1, 2):
                    un[d:] += u[:-d]; un[:-d] += u[d:]
                u = un / 4.0
            u[x] = S; out[t] = u
        else:
            if t > 0:
                R = np.concatenate(([0.0], R[:-1])); Lc = np.concatenate((Lc[1:], [0.0]))
            R[x] = S; Lc[x] = S
            P = 0.5 * (R + Lc); P[x] = S
            if rule == "transparent":
                out[t] = P
            else:
                h = P.copy() if t == 0 else (1 - w0) * P + w0 * h
                h[x] = S; out[t] = h
    return out, occ

# =====================================================================================
# Part A2. ORIGINAL §3 table cell of IN-C (run_ns3we7y5f99kaq0mx60q9assrs), verbatim.
# LOCATED ERROR: the averaging window is t = T-M+1 ... T. Its first element has phase j=1 and its last element
# is the arrival frame j=0 of the next place. diffs[1:] therefore drops j=1 and KEEPS the arrival frame,
# although the column was labelled "excluding arrival". Warm-up here is 39*M frames (O starts at B0=60 at t=0).
# =====================================================================================
def trace_mag(rule, M, L=401, S=1.0, w0=0.6, n_steps=40):
    B0 = 60; T = n_steps * M
    R = np.zeros(L); Lc = np.zeros(L); u = np.zeros(L); h = np.zeros(L)
    diffs = []
    prev = None
    for t in range(T + 1):
        x = B0 + t // M
        if rule == "matte":
            if t > 0:
                un = np.zeros(L)
                for d in (1, 2):
                    un[d:] += u[:-d]; un[:-d] += u[d:]
                u = un / 4.0
            cur = u
        else:
            if t > 0:
                R = np.concatenate(([0.0], R[:-1])); Lc = np.concatenate((Lc[1:], [0.0]))
            R[x] = S; Lc[x] = S
            P = 0.5 * (R + Lc)
            h = P.copy() if t == 0 else (1 - w0) * P + w0 * h
            cur = h
        if prev is not None and t >= T - M + 1:          # last full dwell, inputs = previous frame
            diffs.append(prev[x - 1] - prev[x + 1])
        cur[x] = S
        prev = cur.copy()
        if rule == "matte": u = cur
        else: h = cur
    return np.mean(diffs), np.mean(diffs[1:])            # all frames / (mislabelled) "excluding the arrival frame"

# =====================================================================================
# Part B. IN-C2 engine
# Places 0..NL-1, centre Bc. All arrays zero before frame t0 = -W (warm-up W frames).
# Each frame t: (1) relay update from frame t-1 arrays (skipped at t0); (2) every source sets its own place.
# Prehistory (scripted, t <= 0): pos(t) = Bc + s*floor(t/M); s=+1: H1 (A->B->C), s=-1: H2 (C->B->A); arrival at B at t=0.
# From t >= 1 Q0 is FREE: at frame t it reads only d(t) = value(t-1, left neighbour) - value(t-1, right neighbour),
# edge-labelled (which neighbour each value came from), plus the internal state the rule declares.
# =====================================================================================
NL, Bc, S, W0 = 241, 120, 1.0, 0.6
EPS = 1e-9

class Relay:
    def __init__(self, kind):
        self.kind = kind; z = np.zeros(NL)
        self.R, self.L, self.u, self.h = z.copy(), z.copy(), z.copy(), z.copy()
        self.first = True
    def step(self, sources):
        k = self.kind
        if k == "matte":                                   # P: neighbours at distance 1 and 2, zero self-weight
            if not self.first:
                un = np.zeros(NL)
                for d in (1, 2):
                    un[d:] += self.u[:-d]; un[:-d] += self.u[d:]
                self.u = un / 4.0
            for p, v in sources: self.u[p] = v
            vals = self.u
        else:                                              # two directed channels, one place per frame
            if not self.first:
                self.R = np.concatenate(([0.0], self.R[:-1])); self.L = np.concatenate((self.L[1:], [0.0]))
            for p, v in sources: self.R[p] = v; self.L[p] = v
            P = 0.5 * (self.R + self.L)
            for p, v in sources: P[p] = v
            if k == "transparent":
                vals = P
            else:                                          # storage H: level keeps share W0 of its own previous level
                self.h = P.copy() if self.first else (1 - W0) * P + W0 * self.h
                for p, v in sources: self.h[p] = v
                vals = self.h
        self.first = False
        return vals.copy()

def run(kind, M, s, W, rule=None, mode="free", t_end=150, ext=None, max_junctions=4):
    """rule: I0 | Ithr | Iint | Iint_dir.  Direction convention of every rule: step towards the darker neighbour
    (d > 0: left brighter -> step right).  Internal state used: Iint, Iint_dir: n_prev = Q0's own count of frames
    of its previous stay [hypothesis R-int]; Iint_dir also holds the sign read at its arrival frame [R-int for direction].
    At the first junction n_prev = M stands for the count Q0 itself made during the prehistory (only under R-int)."""
    rel = Relay(kind); prev = None
    pos = None; arrival = 0; n_prev = M; held = None
    log = {"inputs": [], "junctions": []}
    for t in range(-W, t_end + 1):
        if t <= 0 or mode == "scripted":
            newpos = Bc + s * (t // M)
            if t > 0 and newpos != pos:
                log["junctions"].append(dict(t=t, frm=pos - Bc, to=newpos - Bc, interval=t - arrival, note="scripted"))
                arrival = t
            pos = newpos
            if t == 0: arrival = 0
            if t >= 0:
                d = prev[pos - 1] - prev[pos + 1]
                log["inputs"].append((t, t - arrival, pos - Bc, d))
                if t == 0:
                    held = None if abs(d) <= EPS else (+1 if d > 0 else -1)
        else:
            d = prev[pos - 1] - prev[pos + 1]
            j = t - arrival
            log["inputs"].append((t, j, pos - Bc, d))
            if j == 0:
                held = None if abs(d) <= EPS else (+1 if d > 0 else -1)
            step = None; undecided = None
            if j >= 1:
                if rule == "I0":                            # input only: react at once to any sign
                    if abs(d) > EPS: step = +1 if d > 0 else -1
                elif rule == "Ithr":                        # input only: wait until |d| <= 0.09, then react to sign
                    if abs(d) <= 0.09:
                        if abs(d) > EPS: step = +1 if d > 0 else -1
                        else: undecided = "calm, but no sign"
                elif rule == "Iint":                        # R-int: own count for the moment, sign read at that moment
                    if j == n_prev:
                        if abs(d) > EPS: step = +1 if d > 0 else -1
                        else: undecided = "no sign at own interval"
                elif rule == "Iint_dir":                    # R-int: own count for the moment, sign held from arrival
                    if j == n_prev:
                        if held is not None: step = held
                        else: undecided = "no sign at arrival"
            if undecided:
                log["junctions"].append(dict(t=t, frm=pos - Bc, to=None, interval=None, note=undecided)); break
            if step is not None:
                log["junctions"].append(dict(t=t, frm=pos - Bc, to=pos + step - Bc, interval=j, note=""))
                n_prev = j; arrival = t; pos = pos + step
                if len(log["junctions"]) >= max_junctions:
                    break
        srcs = [(pos, S)] + ([(Bc + ext, S)] if ext is not None else [])
        prev = rel.step(srcs)
    else:
        if mode != "scripted":
            log["junctions"].append(dict(t=t_end, frm=pos - Bc, to=None, interval=None, note=f"no step by t={t_end}"))
    return log

def fmt(lg):
    return "; ".join(f"{jn['frm']:+d}->{'none' if jn['to'] is None else format(jn['to'], '+d')} [{jn['interval'] if jn['interval'] is not None else '-'}]"
                     + (f" ({jn['note']})" if jn['note'] else "") for jn in lg["junctions"])

if __name__ == "__main__":
    print("A1. figure model, matte M=8, H1: inputs at B during the third dwell after arrival (j=0..7):")
    out, occ = fig_model()
    print("   ", [round(out[t - 1, occ(t) - 1] - out[t - 1, occ(t) + 1], 5) for t in range(64 + 16, 64 + 24)])
    print("A2. original table cell vs correct averages (matte):")
    for M in (2, 4, 8, 12, 16, 24):
        a_all, a_x = trace_mag("matte", M)
        print(f"    M={M:2d}  original 'all' {a_all:.5f}  original 'excluding arrival' {a_x:.5f}")

    prof = []
    for kind in ("transparent", "matte", "storage"):
        for M in (4, 8):
            for W in (10 * M, 39 * M):
                for s, hname in ((1, "H1"), (-1, "H2")):
                    lg = run(kind, M, s, W, mode="scripted", t_end=M - 1)
                    for t, j, p, d in lg["inputs"]:
                        if p == 0: prof.append(dict(relay=kind, M=M, warmup=W, history=hname, j=j, left_minus_right=d))
    with open("in_c2_profiles.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(prof[0])); w.writeheader(); w.writerows(prof)
    print("B1. phase profiles at B (H1), j=0..M-1, and mean over j=1..M-1:")
    for kind in ("transparent", "matte", "storage"):
        for M in (4, 8):
            for W in (10 * M, 39 * M):
                v = [r["left_minus_right"] for r in prof if (r["relay"], r["M"], r["warmup"], r["history"]) == (kind, M, W, "H1")]
                print(f"    {kind:11s} M={M} W={W:3d}: " + " ".join(f"{x:+.5f}" for x in v) + f" | mean j>=1 {np.mean(v[1:]):.5f}")

    rows = []
    print("B2. free exit (warm-up 10M), junctions as from->to [interval]:")
    for kind in ("transparent", "matte", "storage"):
        for rule in ("I0", "Ithr", "Iint", "Iint_dir"):
            for M in (4, 8):
                for s, hname in ((1, "H1"), (-1, "H2")):
                    lg = run(kind, M, s, 10 * M, rule=rule)
                    for jn in lg["junctions"]: rows.append(dict(relay=kind, rule=rule, M=M, history=hname, warmup=10 * M, ext="", **jn))
                    print(f"    {kind:11s} {rule:8s} M={M} {hname}: {fmt(lg)}")
    print("B3. foreign static source at B+5 (value 1), H1, M=8:")
    for kind in ("transparent", "matte", "storage"):
        for rule in ("Iint", "Iint_dir"):
            lg = run(kind, 8, 1, 80, rule=rule, ext=5)
            for jn in lg["junctions"]: rows.append(dict(relay=kind, rule=rule, M=8, history="H1", warmup=80, ext="+5", **jn))
            print(f"    {kind:11s} {rule:8s}: input at arrival {lg['inputs'][0][3]:+.5f} | {fmt(lg)}")
        lg = run(kind, 8, 1, 80, mode="scripted", t_end=7, ext=5)
        print(f"    {kind:11s} profile j=0..7: " + " ".join(f"{d:+.4f}" for _, j, p, d in lg["inputs"]))
    with open("in_c2_free_exit.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

    dec = []
    for kind in ("matte", "storage", "transparent"):
        for M in (2, 3, 4, 6, 8, 12, 16):
            for Wm in (5, 10, 20, 40):
                lg = run(kind, M, 1, Wm * M, mode="scripted", t_end=1)
                dec.append(dict(relay=kind, M=M, warmup=Wm * M, j0=lg["inputs"][0][3], j1=lg["inputs"][1][3]))
    with open("in_c2_rext_decodability.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dec[0])); w.writeheader(); w.writerows(dec)
    print("B4. R-ext: input at j=0 and j=1 versus past M and warm-up W = 5M, 10M, 20M, 40M:")
    for kind in ("matte", "storage", "transparent"):
        for M in (2, 3, 4, 6, 8, 12, 16):
            r = [x for x in dec if x["relay"] == kind and x["M"] == M]
            print(f"    {kind:11s} M={M:2d} j0: " + " ".join(f"{x['j0']:.4f}" for x in r) + "  j1: " + " ".join(f"{x['j1']:.4f}" for x in r))
