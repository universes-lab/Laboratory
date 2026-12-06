"""Stage 10, direction 1, scan: the lambda-molecule's central hole is wider than Qs, so 'lowest height' is not the right question.
Map, for each spin phi, the admissible heights a in [0, 3] of one molecule against Qs (torus + own ring), the admissible
heights of the two-sided pair (molecule at +a and its C2(Z) image at -a, also against each other), and the meetings of
molecule rings with the Qs ring inside the admissible set. Exact refinement as in common10."""
import numpy as np, sys, json
sys.path.insert(0, '/home/claude/work/stage10')
from common10 import *
from qsnode10 import side, QS, QS_R, QS_T
AA = np.round(np.arange(0.0, 3.0001, 0.01), 4); PH = np.arange(0.0, 90.0, 5.0); res = {}
for ph in PH:
    g1 = np.array([gap_between(side(a, ph), QS)[0] for a in AA])
    gp = np.array([gap_between(side(a, ph), side(a, ph, -1))[0] for a in AA])
    L = np.array([[lk_ellipse(QS_R, R)[0] for R in side(a, ph)['rings']] for a in AA])
    adm1 = g1 > 0; adm2 = adm1 & (gp > 0)
    ints = lambda m: [(float(AA[i]), float(AA[j - 1])) for i, j in zip(np.nonzero(np.diff(np.r_[0, m.astype(int)]) == 1)[0], np.nonzero(np.diff(np.r_[m.astype(int), 0]) == -1)[0] + 1)]
    ev = [(float(AA[i + 1]), [(j, int(L[i, j]), int(L[i + 1, j])) for j in range(8) if L[i, j] != L[i + 1, j]], bool(adm1[i] and adm1[i + 1]))
          for i in range(len(AA) - 1) if (L[i] != L[i + 1]).any()]
    res[float(ph)] = dict(one_side=ints(adm1), two_sided=ints(adm2), events=ev, lk_at_a0=L[0].tolist())
    print(f'phi {ph:4.0f}: one molecule admissible a in {ints(adm1)}; two-sided pair admissible a in {ints(adm2)}')
    for e in ev: print(f'      Qs-ring meeting at a ~ {e[0]:.2f}: rings {e[1]}  (admissible on both sides of the event: {e[2]})')
json.dump(res, open('/home/claude/results/stage10_qsnode_scan.json', 'w'))
# nested pose: molecule around Qs at a = 0 - clearances and what can move
for ph in (0.0, 22.5, 45.0):
    S = side(0.0, ph); print(f'nested (a = 0, phi {ph}): gap to Qs {gap_between(S, QS)[0]:+.4f} ({gap_between(S, QS)[1]}); '
                              f'Lk(molecule rings, Qs ring) {[lk_ellipse(QS_R, R)[0] for R in S["rings"]]}; Lk with Qs core {[lk_core(R, QS_T) for R in S["rings"]]}')
