"""Checks for CLAUDE_A_5_3_READING_RULE_2026-12-04. Units C = 1, base slowness s0 = 1.
Response over a common linear interval T: dT_i = J_i * beta^2 * T  ->  s_rot,i / s0 = J_i * beta^2."""
import math
J = {'ring': 1.0, 'sphere': 2/3, 'ball': 2/5}

print('1. conversion of one main-scale interval T into space; ratio ball / sphere')
for beta in (0.5, 0.8, 1.0):
    k = {n: j*beta**2 for n, j in J.items()}                  # s_rot,i / s0
    direct  = k['ball'] / k['sphere']                          # x = C * dT_i
    tot_lin = (1 + k['sphere']) / (1 + k['ball'])              # x = T / (s0 + s_rot)
    tot_sq  = math.sqrt(1 + k['sphere']**2) / math.sqrt(1 + k['ball']**2)  # x = T / sqrt(s0^2 + s_rot^2)
    own     = k['sphere'] / k['ball']                          # x = T / s_rot
    print(f'   beta={beta}: direct {direct:.4f} | total(lin) {tot_lin:.4f} | total(sq) {tot_sq:.4f} | own component {own:.4f}')

print('2. readings x_i = L0 / (J_i beta^2) at beta = 1, L0 = C*T = 1')
x = {n: 1/j for n, j in J.items()}
print('   ', {n: round(v, 4) for n, v in x.items()}, '  ball = sphere + ring:', math.isclose(x['ball'], x['sphere'] + x['ring']))

print('3. unequal normalization enters squared: ratio = (5/3)*(beta_2D/beta_3D)^2')
for r in (1.0, 0.95, 1.05):
    print(f'   beta_2D/beta_3D = {r}: ratio {5/3*r**2:.4f}')

print('4. common lower step: Lambda_3D - lam = (5/3)(Lambda_2D - lam)')
lam = 1.0
for L2 in (1.0, 2.0, 10.0):
    print(f'   Lambda_2D = {L2:5.1f} lam -> Lambda_3D = {lam + 5/3*(L2-lam):.4f} lam')

lP, ly = 1.616255e-35, 9.4607304725808e15
Lem = lP*math.exp(137.035999177)
print(f'5. check only (k100 = 100, lambda = l_P): Lambda_3D = {500/3*Lem/ly/1e9:.2f} Gly '
      f'vs particle-horizon diameter 92.29 Gly ({500/3*Lem/8.731e26-1:+.2%})')
