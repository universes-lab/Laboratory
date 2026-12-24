# DS-C08 / Claude_A — рисунок «ближняя и дальняя части G по кадрам» (A, B, C и счёт адресных смен)
# Простой matplotlib; геометрия и функции — из DS-C08_CLAUDE_A_CHECK.py (та же папка), данные — DS-B04 JSON.
# Запуск: python DS-C08_CLAUDE_A_FIGURE.py  → DS-C08_CLAUDE_A_FRAMES.png рядом со скриптом.
import math, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import importlib.util
spec = importlib.util.spec_from_file_location('c08', HERE/'DS-C08_CLAUDE_A_CHECK.py'); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)

T, R, names = C.load_G()
A = np.array([T[n]['A'] for n in names]); c = A.mean(0)
_, _, vt = np.linalg.svd(A-c); z = vt[-1] if vt[-1][2] >= 0 else -vt[-1]
x = (A[0]-c)-((A[0]-c)@z)*z; x /= np.linalg.norm(x); y = np.cross(z, x)
Rot = np.stack([x, y, z]); shift = np.array([C.D_AX, 0, 0])-Rot@c
T0, R0 = C.transform(T, R, Rot, shift)
A0 = np.array([T0[n]['A'] for n in names]); c0 = A0.mean(0)
rings0 = [C.ring_pts(R0[k], 600) for k in R0]
iN, iF = int(np.argmin(np.hypot(A0[:, 0], A0[:, 1]))), int(np.argmax(np.hypot(A0[:, 0], A0[:, 1])))
LAM, NF, DPHI = C.LAM, C.NF, C.DPHI

def pose(kind, n):
    if kind == 'B':
        Rz = C.rotz(n*DPHI); return A0@Rz.T, [P@Rz.T for P in rings0], c0@Rz.T
    cc = np.array([C.D_AX*math.cos(n*DPHI), C.D_AX*math.sin(n*DPHI), 0]); d = cc-c0
    return A0+d, [P+d for P in rings0], cc

def counts(kind, idx):
    P = np.vstack([A0, c0[None]]); s = np.zeros(9); prev = P.copy(); out = [np.zeros(9)]
    for n in range(1, NF+1):
        Ap, _, cc = pose(kind, n); cur = np.vstack([Ap, cc[None]])
        s += np.linalg.norm(cur-prev, axis=1); prev = cur; out.append(np.floor(s/LAM+1e-12))
    return np.array(out)[:, idx]

plt.rcParams.update({'font.size': 11, 'axes.titlesize': 11, 'axes.labelsize': 11, 'legend.fontsize': 10,
                     'xtick.labelsize': 9, 'ytick.labelsize': 9, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.titlelocation': 'left', 'savefig.dpi': 400, 'savefig.bbox': 'tight'})
BLUE, ORANGE, GREY, BLACK, META = '#1f6fb4', '#d95f02', '#9a9a9a', '#222222', '#6B6B6B'

def draw_qs(ax):
    t = np.linspace(0, 2*np.pi, 200); ax.plot(np.cos(t), np.sin(t), color=BLACK, lw=1.2)
    ax.plot(0, 0, marker='+', color=BLACK, ms=8, mew=1.5); ax.text(0.0, -1.6, 'Qs', ha='center', va='top', color=BLACK)

def draw_G(ax, Ap, rings, cc, alpha=1.0):
    for P in rings: ax.plot(P[:, 0], P[:, 1], color=GREY, lw=0.6, alpha=alpha)
    poly = np.vstack([Ap, Ap[:1]]); ax.plot(poly[:, 0], poly[:, 1], color=GREY, lw=1.0, alpha=alpha)
    others = [i for i in range(8) if i not in (iN, iF)]
    ax.scatter(Ap[others, 0], Ap[others, 1], s=28, color=GREY, zorder=3, alpha=alpha)
    ax.scatter(Ap[iF, 0], Ap[iF, 1], s=60, marker='s', color=ORANGE, zorder=4, alpha=alpha)
    ax.scatter(Ap[iN, 0], Ap[iN, 1], s=60, marker='o', color=BLUE, zorder=4, alpha=alpha)
    ax.scatter(cc[0], cc[1], s=34, marker='D', color=BLACK, zorder=4, alpha=alpha)

titles = {'A': 'A: центр стоит, адресных смен 0', 'B': 'B: поворот с радиусом, G1 всегда дальняя',
          'C': 'C: без поворота, к кадру 32 G1 ближняя'}
lab_pos = {0: ((10.3, -4.4), 'center'), 16: ((-4.4, 10.6), 'center'), 32: ((-11.9, 6.0), 'left')}
fig, axs = plt.subplots(2, 2, figsize=(8.6, 8.4), layout='constrained')
for k, (ax, kind) in enumerate([(axs[0, 0], 'A'), (axs[0, 1], 'B'), (axs[1, 0], 'C')]):
    draw_qs(ax); t = np.linspace(0, 2*np.pi, 300)
    ax.plot(C.D_AX*np.cos(t), C.D_AX*np.sin(t), ls=(0, (3, 3)), color=GREY, lw=0.8)
    if kind == 'A':
        draw_G(ax, A0[:, :2], [P[:, :2] for P in rings0], c0)
        ax.add_patch(FancyArrowPatch((8+3.6*math.cos(-1.9), 3.6*math.sin(-1.9)), (8+3.6*math.cos(1.9), 3.6*math.sin(1.9)),
                                     connectionstyle='arc3,rad=-0.75', arrowstyle='->', mutation_scale=12, color=BLACK, lw=1.2))
    else:
        for n, al in ((0, 1.0), (16, 0.75), (32, 0.55)):
            Ap, rg, cc = pose(kind, n); draw_G(ax, Ap[:, :2], [P[:, :2] for P in rg], cc, alpha=al)
            (px, py), ha = lab_pos[n]; ax.text(px, py, 'кадр %d' % n, ha=ha, va='center', color=META)
    ax.set_title(titles[kind]); ax.set_aspect('equal'); ax.set_xlim(-12.5, 12.5); ax.set_ylim(-12.5, 12.5)
    ax.set_xlabel('x, R'); ax.set_ylabel('y, R')
    ax.text(-0.18, 1.02, 'abc'[k], transform=ax.transAxes, fontweight='bold', fontsize=12, va='bottom')
ax = axs[1, 1]; fr = np.arange(NF+1)
cB = counts('B', [iF, 8, iN]); cC = counts('C', [iF, 8, iN])
ax.plot(fr, cC[:, 0], color=GREY, lw=3.0, ls=(0, (2, 2)), zorder=1)
ax.plot(fr, cB[:, 0], color=ORANGE, lw=1.8); ax.plot(fr, cB[:, 1], color=BLACK, lw=1.4); ax.plot(fr, cB[:, 2], color=BLUE, lw=1.8)
for yv, col in ((cB[-1, 0], ORANGE), (cB[-1, 1], BLACK), (cB[-1, 2], BLUE)):
    ax.text(NF+1.5, yv, '%d' % yv, va='center', color=col)
ax.set_xlabel('общий кадр'); ax.set_ylabel('число адресных смен (шаг λ = 2R)')
ax.set_title('Смены за обход: B 31 / 25 / 18, C 25 у всех')
ax.set_xlim(0, NF+6); ax.set_xticks([0, 16, 32, 48, 64]); ax.margins(y=0.04)
ax.text(-0.18, 1.02, 'd', transform=ax.transAxes, fontweight='bold', fontsize=12, va='bottom')
handles = [Line2D([], [], ls='', marker='s', color=ORANGE, ms=8, label='дальняя часть (тор G1)'),
           Line2D([], [], ls='', marker='o', color=BLUE, ms=8, label='ближняя часть (тор G5)'),
           Line2D([], [], ls='', marker='D', color=BLACK, ms=6, label='Q1 в центре G'),
           Line2D([], [], color=BLACK, lw=1.2, marker='>', ms=5, label='собственный обход G (состояние, торы стоят)'),
           Line2D([], [], color=ORANGE, lw=1.8, label='B: дальняя G1'), Line2D([], [], color=BLACK, lw=1.4, label='B: центр G / Q1'),
           Line2D([], [], color=BLUE, lw=1.8, label='B: ближняя G5'),
           Line2D([], [], color=GREY, lw=3.0, ls=(0, (2, 2)), label='C: все части одинаково')]
fig.legend(handles=handles, loc='outside lower center', ncols=2, frameon=False)
fig.savefig(HERE/'DS-C08_CLAUDE_A_FRAMES.png')
print('saved', HERE/'DS-C08_CLAUDE_A_FRAMES.png')
