"""Checks for CLAUDE_A_5_3_BUDGET_LINK_2026-12-04. Units C = 1.
J: ring 1, sphere 2/3, ball 2/5 (mean rho^2 / R^2)."""
from fractions import Fraction as F
import math
J = {'ring': F(1), 'sphere': F(2, 3), 'ball': F(2, 5)}

# 1. D3: v_lin^2 + v_eq^2 <= C^2, one linear base, equator holds the limit
for b_lin in (0.0, 0.3, 0.6):
    b_eq = math.sqrt(1 - b_lin**2)
    print(f'1. beta_lin={b_lin}: limiting beta_eq = {b_eq:.4f} for ball and sphere alike')

# 2. D1 shares read as limits of the MEAN rotational addition of a d-dim part
caps = {'ring': F(1, 3), 'sphere': F(2, 3), 'ball': F(1)}
for k in J:
    b = math.sqrt(caps[k] / J[k])
    print(f'2. {k:6s}: mean share J*beta^2 <= {caps[k]}  ->  beta_eq <= {b:.4f}'
          + ('  (= 1/sqrt3, D5)' if k == 'ring' else '  (D3 binds: <= 1)' if b >= 1 else ''))

# 3. mean addition over a COMMON interval of linear time T: J*beta^2*T, no R in it
T, beta = 1.0, 0.8
for k in ('sphere', 'ball'):
    print(f'3. common interval: {k:6s} mean addition = {float(J[k])*beta**2*T:.4f} (independent of R)')

# 4. any two "common" quantities fix the ratio R_ball/R_sphere
#    circulation per turn  G = 2*pi*J*R*v/C^2 ; period P = 2*pi*R/v
rJ = J['sphere'] / J['ball']
rows = [('v_eq (D3) + circulation per turn', float(rJ), 1.0),
        ('period + circulation per turn', math.sqrt(rJ), math.sqrt(rJ)),
        ('v_eq (D3) + period', 1.0, 1.0)]
print('4. common pair -> R_b/R_s, v_b/v_s, P_b/P_s')
for name, rR, rv in rows:
    print(f'   {name:34s} {rR:.4f}  {rv:.4f}  {rR/rv:.4f}')

# 5. common lower step: affine law on intervals above lambda
lam = 1.0; X = math.exp(137.035999177)        # Lambda_2D / lambda (Author's exponent only)
L2 = X*lam; L3_aff = lam + F(5, 3)*(L2 - lam); L3_prop = F(5, 3)*L2
print(f'5. at Lambda_2D = lambda: affine -> {lam + 5/3*(lam-lam)}, proportional -> {5/3*lam:.4f}')
print(f'   at Lambda_2D/lambda = e^(1/alpha): relative difference = (2/3)/(5/3*X) = {0.4/X:.1e}')
