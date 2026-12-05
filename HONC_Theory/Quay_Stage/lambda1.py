"""Candidates for the lower bound of the EM scale, lambda_1 = N * lambda.
N is computed from HONC geometry / rules only; lambda_1 from cosmology is NOT an input.
Comparison at the end uses the two historical bridges lambda = l_P and lambda = l_P/alpha."""
import numpy as np
from scipy.special import ellipe
from scipy.optimize import brentq

ainv = 137.035999177; lP = 1.616255e-35; ly = 9.4607304725808e15
E = np.exp(ainv)

# ---- 1. gluon ring (8-link lambda-molecule), geometry of task R-1, unit R = lambda/2
def gluon(beta_deg, a=0.5, b=0.5):
    D = np.pi/8; be = np.radians(beta_deg)
    u = np.sin(be)*np.cos(D); h = a*np.sqrt(1-u*u) + b; c = h; Rc = c/np.sin(D)
    tg = np.sqrt(1-u*u)/u
    q = lambda p: tg*p*np.sqrt(p*p/(c*c)-1)
    def per(p):
        A, B = max(p, q(p)), min(p, q(p)); return 4*A*ellipe(1-(B/A)**2) - 2*np.pi
    p = brentq(per, c*1.0001, 5); qq = q(p); y0 = c*qq*qq/(tg*p*p)
    # ring 0 points, max distance from axis Y
    t = np.linspace(0, 2*np.pi, 4001); i = 0
    rh = lambda f: np.array([np.cos(f), 0*f, np.sin(f)]); th = lambda f: np.array([-np.sin(f), 0*f, np.cos(f)])
    Y = np.array([0, 1, 0])
    T = lambda k: np.cos(be)*Y + (1 if k % 2 == 0 else -1)*np.sin(be)*th(2*D*k)
    fm = 2*D*i + D; M = Rc*np.cos(D)*rh(fm); uh = th(fm)
    w = T(i) + T(i+1); w /= np.linalg.norm(w); W = w
    X = M[:, None] + p*np.cos(t)*uh[:, None] + (-y0 + qq*np.sin(t))*W[:, None]
    ring_rmax = np.max(np.hypot(X[0], X[2]))
    return dict(Rc=Rc, chamber=Rc-1, outer=max(Rc+1, ring_rmax), ring_rmax=ring_rmax)

print('1. gluon ring, units R = lambda/2')
for bdeg in (63.49, 65.0, 66.54, 71.30):
    g = gluon(bdeg)
    print(f'   beta={bdeg:6.2f}: Rc={g["Rc"]:.4f}  chamber r={g["chamber"]:.4f}  '
          f'outer r={g["outer"]:.4f} (ring max r {g["ring_rmax"]:.4f})')
g = gluon(66.54)   # upper edge of the B_ball window: chamber just holds a quantron

# ---- 2. candidate N = lambda_1 / lambda
cand = [
    ('A1 single Q1, diameter 2R',                 1.0),
    ('A2 latcher Q2, extent 3R',                  1.5),
    ('A3 Q2 as two cells (H6)',                   2.0),
    ('A4 gluon chamber diameter (66.54 deg)',     g['chamber']),
    ('A5 gluon centre-circle diameter',           g['Rc']),
    ('A6 gluon outer diameter',                   g['outer']),
    ('B1 minimal time, 3D / full pair: lambda/C', 1.0),
    ('B2 minimal time, 2D surface: lambda/(C*sqrt(2/3))', np.sqrt(1.5)),
    ('B3 minimal time, 1D ring: lambda/(C/sqrt3)', np.sqrt(3.0)),
]
targets = {'particle horizon 8.731e26': 8.731e26, 'last scattering 8.56e26': 8.56e26, 'Integrator 8.8e26': 8.8e26}
print('\n2. Lambda = N * lambda * e^(1/alpha); deviation from observed diameters')
for bridge, lam in (('l_P', lP), ('l_P/alpha', lP*ainv)):
    print(f'   bridge lambda = {bridge} = {lam:.4e} m')
    for name, N in cand:
        L = N*lam*E
        dev = '  '.join(f'{L/v-1:+7.1%}' for v in targets.values())
        print(f'     {name:48s} N={N:6.4f}  Lambda={L:.3e} m = {L/ly/1e9:7.2f} Gly  {dev}')
print('   columns:', ' | '.join(targets))

# ---- 3. N required by observation (for reference only, not an input)
for k, v in targets.items():
    print(f'3. required N for {k}: l_P -> {v/(lP*E):.2f};  l_P/alpha -> {v/(lP*ainv*E):.4f}')

# ---- 4. look-elsewhere: chance that one of the distinct N values falls within +-2% of a
#         log-uniform random target in [1, 3]
Ns = np.unique(np.round([N for _, N in cand], 4))
rng = np.random.default_rng(0); tgt = np.exp(rng.uniform(0, np.log(3), 200000))
hit = np.any(np.abs(tgt[:, None]/Ns[None, :] - 1) < 0.02, axis=1).mean()
print(f'4. distinct N = {Ns}; chance of a +-2% hit by luck = {hit:.0%}')

# ---- 5. topology margin if Lambda is the diameter of the domain (B2, l_P/alpha)
L = np.sqrt(1.5)*lP*ainv*E; chi_rec = 8.56e26/2
print(f'5. B2: Lambda/2 = {L/2:.3e} m;  (Lambda/2)/chi_rec = {L/2/chi_rec:.3f}  (Planck 2015: R_i > 0.97 chi_rec)')
