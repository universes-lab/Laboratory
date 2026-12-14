# -*- coding: utf-8 -*-
"""
IN-C3 (Claude_A, 2026-12-14). Two identical sources, equal readings on both sides: is there any further difference in
the presented space-time data that lets Q0 continue, without a source label, a known direction or memory of Q3?
Same toy relays as in_c2_reproduce.py (Part B): transparent / matte / storage(H). Pure numpy:  python3 in_c3_symmetry.py

Sources: Q0 and foreign sources F. Every source has a place p(t) and a presented value v(t); each frame the relay is
updated from frame t-1, then every source SETS its place to its value (no addition; co-located sources must agree).
Q0: scripted prehistory H1 (from the left, one place per M frames), arrival at B=Bc in frame 0; afterwards free.
What Q0 reads at frame t: L(t), R(t) = values of its two neighbours in frame t-1, labelled by edge.
Reading rules (direction only; the moment of the step: own count n_prev = interval of the previous stay [R-int, hypothesis]):
  DARK  - sign of L-R read in the arrival frame (j=0) at each place; step towards the darker side (= V2-ARRIVE of IN-C2b).
  CHG   - Q0 keeps its own input of the arrival frame for one own frame [hypothesis: Q0's one-frame retention];
          at j=1 it compares the changes cL = L(1)-L(0), cR = R(1)-R(0): the side whose input fell more is 'behind',
          step to the other side. No sign if |cL-cR| <= 1e-9.
Writes in_c3_runs.csv (decisions) and in_c3_inputs.csv (inputs L,R at j=0..3 at B).
"""
import numpy as np, csv

NL, Bc, W0 = 241, 120, 0.6
EPS = 1e-9

class Relay:
    def __init__(self, kind):
        self.kind = kind; z = np.zeros(NL)
        self.R, self.L, self.u, self.h = z.copy(), z.copy(), z.copy(), z.copy()
        self.first = True
    def step(self, sources):
        k = self.kind
        if k == "matte":
            if not self.first:
                un = np.zeros(NL)
                for d in (1, 2):
                    un[d:] += self.u[:-d]; un[:-d] += self.u[d:]
                self.u = un / 4.0
            for p, v in sources: self.u[p] = v
            vals = self.u
        else:
            if not self.first:
                self.R = np.concatenate(([0.0], self.R[:-1])); self.L = np.concatenate((self.L[1:], [0.0]))
            for p, v in sources: self.R[p] = v; self.L[p] = v
            P = 0.5 * (self.R + self.L)
            for p, v in sources: P[p] = v
            if k == "transparent":
                vals = P
            else:
                self.h = P.copy() if self.first else (1 - W0) * P + W0 * self.h
                for p, v in sources: self.h[p] = v
                vals = self.h
        self.first = False
        return vals.copy()

def sgn(x):
    return 0 if abs(x) <= EPS else (1 if x > 0 else -1)

def const(v):
    return lambda t: v
def series(Ns, phase=0):          # own series: presented value 1 or 0.5, flips every Ns frames
    return lambda t: 1.0 if ((t + phase) // Ns) % 2 == 0 else 0.5

def run(kind, M, W, rule, foreign=(), q0val=const(1.0), t_end=120, max_junctions=4, n_inputs=4):
    """foreign: list of (pos_fn(t)->offset from Bc, val_fn). Returns (junctions, inputs at B for j=0..n_inputs-1)."""
    rel = Relay(kind); prev = None
    pos = None; arrival = 0; n_prev = M; held = None; L0 = R0 = None
    junctions, inputs = [], []
    def srcs(t, p):
        return [(p, q0val(t))] + [(Bc + f(t), v(t)) for f, v in foreign]
    for t in range(-W, t_end + 1):
        if t <= 0:
            pos = Bc + (t // M)
        else:
            j = t - arrival
            Lt, Rt = prev[pos - 1], prev[pos + 1]
            if arrival == 0 and j < n_inputs: inputs.append((j, Lt, Rt))
            if j == 0:
                L0, R0 = Lt, Rt
                if rule == "DARK": held = sgn(Lt - Rt)            # +1: left brighter -> go right
            if j == 1 and rule == "CHG":
                cL, cR = Lt - L0, Rt - R0
                held = sgn(cR - cL)                               # left fell more -> left is behind -> go right
            if j == n_prev:
                if not held:
                    junctions.append(dict(t=t, frm=pos - Bc, to=None, interval=None, note="no sign")); break
                new = pos + held
                junctions.append(dict(t=t, frm=pos - Bc, to=new - Bc, interval=j, note=""))
                n_prev = j; arrival = t; pos = new
                Lt, Rt = prev[pos - 1], prev[pos + 1]             # arrival frame at the new place
                L0, R0 = Lt, Rt
                held = sgn(Lt - Rt) if rule == "DARK" else None
                if len(junctions) >= max_junctions: break
        if t == 0:                                                # arrival frame at B (scripted)
            Lt, Rt = prev[pos - 1], prev[pos + 1]
            inputs.append((0, Lt, Rt)); L0, R0 = Lt, Rt
            if rule == "DARK": held = sgn(Lt - Rt)
        prev = rel.step(srcs(t, pos))
    else:
        junctions.append(dict(t=t_end, frm=pos - Bc, to=None, interval=None, note="horizon"))
    return junctions, inputs

def fmt(js):
    return "; ".join(f"{j['frm']:+d}->{'none' if j['to'] is None else format(j['to'], '+d')}"
                     + (f"[{j['interval']}]" if j['interval'] else "") + (f" ({j['note']})" if j['note'] else "") for j in js)

def mirror_twin(M):
    # exact mirror of Q0's history about B: from the right, one place per M frames, arrives at B in frame 0,
    # then continues to the left as its own inertial continuation would require (scripted)
    return (lambda t: -(t // M), const(1.0))

def facing_twin(M, offset):
    # same kind of history from the right, but arriving at B+offset in frame 0 (no co-occupation of B)
    return (lambda t: offset - (t // M), const(1.0))

if __name__ == "__main__":
    runs, inps = [], []
    scen = [("S0 no foreign source", lambda M: (), const(1.0))]
    for off in (1, 2, 3, 5, -2, -5):
        scen.append((f"S1 static foreign source at B{off:+d}", (lambda o: (lambda M: ((const(o), const(1.0)),)))(off), const(1.0)))
    scen.append(("S2 exact mirror twin (co-occupies B in frame 0)", lambda M: (mirror_twin(M),), const(1.0)))
    for off in (1, 2):
        scen.append((f"S3 facing twin arriving at B{off:+d} in frame 0", (lambda o: (lambda M: (facing_twin(M, o),)))(off), const(1.0)))
    for off in (1, 2):
        scen.append((f"S4 own series (Ns=3) and static twin with the same series and phase at B{off:+d}",
                     (lambda o: (lambda M: ((const(o), series(3)),)))(off), series(3)))
    scen.append(("S5 own series (Ns=3) and exact mirror twin with the same series and phase",
                 lambda M: ((lambda t, M=M: -(t // M), series(3)),), series(3)))
    for name, fgen, qv in scen:
        print(f"\n=== {name} ===")
        for kind in ("transparent", "matte", "storage"):
            for M in (4, 8):
                line = []
                for rule in ("DARK", "CHG"):
                    js, inp = run(kind, M, 10 * M, rule, foreign=fgen(M), q0val=qv)
                    for k, jn in enumerate(js, 1):
                        runs.append(dict(scenario=name, relay=kind, M=M, rule=rule, junction=k, **jn))
                    if rule == "CHG":
                        for j, Lt, Rt in inp:
                            inps.append(dict(scenario=name, relay=kind, M=M, j=j, L=Lt, R=Rt))
                        ins = " ".join(f"j{j}:({Lt:.3f},{Rt:.3f})" for j, Lt, Rt in inp)
                    line.append(f"{rule}: {fmt(js)}")
                print(f"{kind:11s} M={M}  inputs (L,R) {ins}\n{'':16s}" + " | ".join(line))
    with open("in_c3_runs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(runs[0])); w.writeheader(); w.writerows(runs)
    with open("in_c3_inputs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(inps[0])); w.writeheader(); w.writerows(inps)

    # exact symmetry check for S2/S5: all inputs at B, every frame from the start of the warm-up up to frame 1
    for name, qv, fv in (("S2", const(1.0), const(1.0)), ("S5", series(3), series(3))):
        for kind in ("transparent", "matte", "storage"):
            for M in (4, 8):
                rel = Relay(kind); prev = None; worst = 0.0
                for t in range(-10 * M, 2):
                    if prev is not None and t >= -10 * M + 1:
                        worst = max(worst, abs(prev[Bc - 1] - prev[Bc + 1]))
                    p = Bc + (t // M); q = Bc - (t // M)
                    prev = rel.step([(p, qv(t)), (q, fv(t))])
                print(f"{name} {kind:11s} M={M}: max |L-R| at B over the whole warm-up and frames 0..1 = {worst:.1e}")
