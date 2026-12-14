# -*- coding: utf-8 -*-
"""
IN-C2b (Claude_A, 2026-12-14). Two physical variants of the direction at each re-manifestation, after Dot IN-D3 §3.
Same toy relay as in_c2_reproduce.py (Part B); standalone, pure numpy:  python3 in_c2b_direction_variants.py
Interval in all variants: R-int [hypothesis] -- Q0 steps when its own count since its last arrival reaches n_prev
(n_prev = M from the scripted prehistory at the first junction, then the interval Q0 itself just used).
Direction variants (reaction in all: towards the darker neighbour; d = left - right; d > 0 -> step right):
  HOLD      -- V1: Q0 keeps the sign it read on its FIRST arrival in B and uses it at every junction
               (this is what Iint_dir in in_c2_reproduce.py actually did).
  ARRIVE    -- V2: at EVERY arrival Q0 reads the sign anew at its NEW place, in the arrival frame
               (inputs = the new place's two neighbours in frame t-1), holds it only until the next step.
  J1        -- V2 read one frame later (frame j=1 after each arrival).
  DEPART    -- V2 read at the moment of the step (j = n_prev) -- this is Iint in in_c2_reproduce.py.
Writes in_c2b_direction_variants.csv
"""
import numpy as np, csv

NL, Bc, S, W0 = 241, 120, 1.0, 0.6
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

def sign(d):
    return 0 if abs(d) <= EPS else (1 if d > 0 else -1)

def run(kind, M, s, W, variant, ext=None, t_end=150, max_junctions=4):
    rel = Relay(kind); prev = None
    pos = None; arrival = 0; n_prev = M
    first_sign = None; held = None
    junctions = []
    def srcs(p): return [(p, S)] + ([(Bc + ext, S)] if ext is not None else [])
    for t in range(-W, t_end + 1):
        if t <= 0:                                        # scripted prehistory and arrival at B at t = 0
            pos = Bc + s * (t // M)
            if t == 0:
                d0 = prev[pos - 1] - prev[pos + 1]
                first_sign = sign(d0); held = (sign(d0), d0)
            prev = rel.step(srcs(pos)); continue
        j = t - arrival
        d = prev[pos - 1] - prev[pos + 1]                 # what Q0 reads at its current place in frame t
        if variant == "J1" and j == 1:
            held = (sign(d), d)
        if j == n_prev:
            if variant == "HOLD":
                sg, dread = first_sign, None
            elif variant == "DEPART":
                sg, dread = sign(d), d
            else:                                         # ARRIVE, J1: the sign held since this place's reading
                sg, dread = held
            if sg == 0:
                junctions.append(dict(t=t, frm=pos - Bc, to=None, interval=None, d_read=dread, note="no sign")); break
            new = pos + sg
            junctions.append(dict(t=t, frm=pos - Bc, to=new - Bc, interval=j, d_read=dread, note=""))
            n_prev = j; arrival = t; pos = new
            if variant == "ARRIVE":                       # read at the NEW place in its arrival frame (inputs of frame t-1)
                dn = prev[pos - 1] - prev[pos + 1]
                held = (sign(dn), dn)
            if len(junctions) >= max_junctions:
                break
        prev = rel.step(srcs(pos))
    else:
        junctions.append(dict(t=t_end, frm=pos - Bc, to=None, interval=None, d_read=None, note="horizon"))
    return junctions

def fmt(js):
    out = []
    for jn in js:
        dr = "" if jn["d_read"] is None else f" d={jn['d_read']:+.4f}"
        if jn["to"] is None:
            out.append(f"{jn['frm']:+d}: none ({jn['note']}{dr})")
        else:
            out.append(f"{jn['frm']:+d}->{jn['to']:+d}[{jn['interval']}]{dr}")
    return "; ".join(out)

if __name__ == "__main__":
    rows = []
    cases = [(None, "no foreign source")] + [(e, f"foreign static source at B{e:+d}") for e in (5, 4, 3, -5)]
    for ext, label in cases:
        print(f"\n=== {label} ===")
        for kind in ("transparent", "matte", "storage"):
            for M in (4, 8):
                hs = ((1, "H1"), (-1, "H2")) if ext is None else ((1, "H1"),)
                for s, hname in hs:
                    for variant in ("HOLD", "ARRIVE", "J1", "DEPART"):
                        js = run(kind, M, s, 10 * M, variant, ext=ext)
                        for k_, jn in enumerate(js, 1):
                            rows.append(dict(relay=kind, M=M, history=hname, warmup=10 * M, ext="" if ext is None else f"{ext:+d}",
                                             variant=variant, junction=k_, **jn))
                        print(f"{kind:11s} M={M} {hname} {variant:6s}: {fmt(js)}")
    with open("in_c2b_direction_variants.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
