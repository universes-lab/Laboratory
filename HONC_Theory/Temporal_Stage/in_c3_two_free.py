# -*- coding: utf-8 -*-
"""
IN-C3, part 2 (Claude_A, 2026-12-14). Two FREE identical organizations approach head-on and use the SAME rule.
Same toy relays as in_c3_symmetry.py. Pure numpy:  python3 in_c3_two_free.py
Geometry 'meet'  : both arrive at the same place B in frame 0 (co-occupation).
Geometry 'swap'  : they arrive at B and B+1 in frame 0 (adjacent, facing).
Rules (interval: own count n_prev = M, R-int [hypothesis]; direction):
  HOLD   - V1: keep the direction of the prehistory.
  CHG    - change rule of in_c3_symmetry.py (one-frame retention of own input by the organization) at every place.
  HYBRID - CHG; if CHG gives no sign, keep the previous own direction (one held bit) [hypothesis].
Writes in_c3_two_free.csv.
"""
import numpy as np, csv

NL, Bc, W0 = 241, 120, 0.6
EPS = 1e-9

class Relay:                       # identical to in_c3_symmetry.py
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

def run2(kind, M, W, rule, geometry, t_end=6 * 8 + 1):
    rel = Relay(kind); prev = None
    off = 0 if geometry == "meet" else 1
    ag = [dict(name="Q0", side=+1, start=Bc, pos=None, arrival=0, n_prev=M, dir=+1, held=None, L0=None, R0=None, path=[]),
          dict(name="Q0'", side=-1, start=Bc + off, pos=None, arrival=0, n_prev=M, dir=-1, held=None, L0=None, R0=None, path=[])]
    for t in range(-W, t_end + 1):
        for a in ag:
            if t <= 0:
                a["pos"] = a["start"] + a["side"] * (t // M)
                if t == 0:
                    a["L0"], a["R0"] = prev[a["pos"] - 1], prev[a["pos"] + 1]
                continue
            j = t - a["arrival"]
            Lt, Rt = prev[a["pos"] - 1], prev[a["pos"] + 1]
            if j == 1:
                a["held"] = sgn((Rt - a["R0"]) - (Lt - a["L0"]))
            if j == a["n_prev"]:
                if rule == "HOLD":
                    d = a["dir"]
                elif rule == "CHG":
                    d = a["held"]
                else:
                    d = a["held"] if a["held"] else a["dir"]
                if d:
                    a["pos"] += d; a["dir"] = d; a["arrival"] = t
                    a["L0"], a["R0"] = prev[a["pos"] - 1], prev[a["pos"] + 1]
                    a["held"] = None
                else:
                    a["n_prev"] = 10 ** 9          # no sign: stays (stuck)
        for a in ag:
            if t >= 0: a["path"].append(a["pos"] - Bc)
        prev = rel.step([(a["pos"], 1.0) for a in ag])
    return ag

def classify(ag):
    p0, p1 = ag[0]["path"], ag[1]["path"]
    end0, end1 = p0[-1], p1[-1]
    if p0[-1] == p0[len(p0) // 2] and p1[-1] == p1[len(p1) // 2]:
        return "stuck"
    if end0 > end1:
        return "pass through (each keeps its direction)"
    if end0 < end1:
        return "bounce (directions exchanged)"
    return "together"

if __name__ == "__main__":
    rows = []
    for geometry in ("meet", "swap"):
        print(f"\n=== geometry: {geometry} ===")
        for kind in ("transparent", "matte", "storage"):
            for M in (4, 8):
                for rule in ("HOLD", "CHG", "HYBRID"):
                    ag = run2(kind, M, 10 * M, rule, geometry, t_end=6 * M)
                    c = classify(ag)
                    rows.append(dict(geometry=geometry, relay=kind, M=M, rule=rule, outcome=c,
                                     Q0_path=" ".join(map(str, ag[0]["path"][::M])), twin_path=" ".join(map(str, ag[1]["path"][::M]))))
                    print(f"{kind:11s} M={M} {rule:6s}: {c:42s} Q0 places every M frames: {ag[0]['path'][::M]}  twin: {ag[1]['path'][::M]}")
    with open("in_c3_two_free.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
