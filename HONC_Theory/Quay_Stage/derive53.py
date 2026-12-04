"""Check numbers for CLAUDE_A_5_3_DERIVATION_2026-12-04.
Units: R = 1, C = 1. Rigid rotation, equator at the limit (omega*R = C)."""
import numpy as np
from fractions import Fraction as F
rng = np.random.default_rng(1)
N = 2_000_000

# --- samples: uniform ball, uniform sphere shell; rho = distance to z-axis
v = rng.normal(size=(N, 3)); v /= np.linalg.norm(v, axis=1)[:, None]
sph = v
ball = v * rng.random(N)[:, None] ** (1/3)
rho_s = np.hypot(sph[:, 0], sph[:, 1]); rho_b = np.hypot(ball[:, 0], ball[:, 1])

# 1. temporal circulation of each element's orbit, s_A = omega*rho/C^2, omega=1
Gam = lambda rho: 2*np.pi*rho*rho          # Gamma(rho) = 2 pi rho * s_A(rho)
Geq = 2*np.pi                               # equator = ring: 2 pi R / C
share = lambda rho: rho**2                  # D1 share (v/C)^2 at the limit
print('1. circulation vs D1 share, pointwise max|diff| =',
      np.max(np.abs(Gam(rho_s)/Geq - share(rho_s))))
Js, Jb = Gam(rho_s).mean()/Geq, Gam(rho_b).mean()/Geq
print(f'   <Gamma>/Gamma_eq: sphere {Js:.4f} (2/3), ball {Jb:.4f} (2/5), ratio {Js/Jb:.4f} (5/3)')

# 2. candidate measures, sphere/ball ratio
print('2. candidate measures (sphere/ball):')
for p in (1, 2, 4):
    print(f'   <rho^{p}>  ratio {np.mean(rho_s**p)/np.mean(rho_b**p):.4f}   exact {(p+3)}/3')
pace = lambda rho: 1 - np.sqrt(np.clip(1 - rho**2, 0, None))   # slowdown of internal pace at limit
print(f'   pace deficit 1-sqrt(1-share): sphere {pace(rho_s).mean():.4f} (1/2), '
      f'ball {pace(rho_b).mean():.4f} (1/4), ratio {pace(rho_s).mean()/pace(rho_b).mean():.3f}')
print(f'   common omega instead of common equator: ratio sqrt(5/3) = {np.sqrt(5/3):.4f}')

# 3. identity 1/J_ball = 1/J_sphere + 1/J_ring in n dimensions (rotation in one 2-plane)
print('3. identity in n dims:  1/J_ball  vs  1/J_sphere + 1')
for n in range(2, 8):
    Jsn, Jbn = F(2, n), F(2, n+2)
    print(f'   n={n}: {1/Jbn} vs {1/Jsn + 1}  ->', 1/Jbn == 1/Jsn + 1)
Jt = F(5, 8)   # horn torus shell a=b=R/2, symmetry axis (part_2, App. III)
print(f'   horn torus + ring: 1/J_ball = {1/F(2,5)} vs 1/J_torus + 1 = {1/Jt + 1} ({float((1/Jt+1)/(1/F(2,5))-1):+.1%})')
# mass balance link (part_2 §1.6): mu = (2/5)/sum I
print(f'   mu(sphere+ring) = {F(2,5)/(F(2,3)+1)},  mu(no ring) = {F(2,5)/F(2,3)} = J_ball/J_sphere')

# 4. axis averaging (C8) leaves J unchanged for isotropic bodies
axes = rng.normal(size=(5, 3)); axes /= np.linalg.norm(axes, axis=1)[:, None]
for a in axes[:2]:
    rs = np.linalg.norm(np.cross(sph, a), axis=1); rb = np.linalg.norm(np.cross(ball, a), axis=1)
    print(f'4. random axis: J_sphere {np.mean(rs**2):.4f}, J_ball {np.mean(rb**2):.4f}')

# 5. Author's numbers
alpha_inv = 137.035999177; lP = 1.616255e-35; ly = 9.4607304725808e15
L_em = lP*np.exp(alpha_inv)
print(f'5. lP*e^(1/alpha) = {L_em:.4e} m = {L_em/ly/1e9:.4f} Gly')
for name, f in [('x100', 100), ('x100x4/3', 400/3), ('x100xsqrt(5/3)', 100*np.sqrt(5/3)),
                ('x100x5/3', 500/3), ('x100x2', 200), ('x100x7/3', 700/3)]:
    print(f'   {name:16s} {f*L_em/ly/1e9:8.2f} Gly   vs particle-horizon diam 92.29 Gly: {f*L_em/8.731e26-1:+.1%}')
print(f'   ln(5/3) = {np.log(5/3):.4f} natural units = {np.log10(5/3):.4f} decades')
