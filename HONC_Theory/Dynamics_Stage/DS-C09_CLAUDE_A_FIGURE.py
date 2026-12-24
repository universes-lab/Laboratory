# DS-C09 / Claude_A — схема кадров: Z (кувырок через опору и обмен) и G (две картины продевания)
# Простой matplotlib; геометрия и кадры берутся из DS-C09_CLAUDE_A_CHECK.py (та же папка, тот же DS-B04 JSON).
import os, runpy, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Circle
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
CK = runpy.run_path(os.path.join(HERE, 'DS-C09_CLAUDE_A_CHECK.py'), run_name='lib')

GREY, LGREY, ORANGE, BLACK, META = '#7a7a7a', '#bdbdbd', '#d95f02', '#222222', '#6B6B6B'
DY = 3.2                                       # шаг между кадрами по вертикали

def z_frames(rule):
    Z = CK['load']('TREE', 'Z'); c0, F = CK['frame'](Z); x, y = F[0], F[1]
    M = [dict(l) for l in Z]; out = []; piv = 0
    for step in range(3):
        p = np.mean([l['A'] for l in M], 0) if rule == 'mid' else M[piv]['A']
        out.append(([dict(l) for l in M], p))
        M = CK['halfturn'](M, p, M[0]['T'])
        if rule == 'alt': piv = 1-piv
    return out, c0, x, y

def draw_z(ax, rule, title):
    frames, c0, x, y = z_frames(rule)
    for k, (M, p) in enumerate(frames):
        off = -k*DY
        P = CK['ring_pts'](M[0], 400); ax.plot((P-c0)@x, (P-c0)@y+off, color=LGREY, lw=1.0, zorder=1)
        px = float((p-c0)@x)
        ax.plot([px, px], [off-1.35, off+1.35], color=BLACK, lw=0.9, ls=(0, (3, 2)), zorder=2)
        ax.plot([px], [off-1.35], marker='^', color=BLACK, ms=6, zorder=5)
        for i, l in enumerate(M):
            ax_, ay = float((l['A']-c0)@x), float((l['A']-c0)@y)+off
            for sgn in (-1, 1):                # сечение рогового тора плоскостью кольца: два касающихся круга
                ax.add_patch(Circle((ax_+sgn*0.5, ay), 0.5, fill=False, ec=GREY, lw=0.6, zorder=2))
            s = l['C']-l['A']
            ax.add_patch(FancyArrowPatch((ax_, ay), (ax_+0.92*float(s@x), ay+0.92*float(s@y)), arrowstyle='-|>',
                                         mutation_scale=10, color=ORANGE, lw=1.6, zorder=4))
            ax.plot([ax_], [ay], marker='o', ms=7, mfc=(GREY if i == 0 else 'white'), mec=BLACK, mew=1.0, zorder=6)
    ax.set_yticks([-k*DY for k in range(3)], ['кадр 0', 'кадр 1', 'кадр 2'])
    ax.set_xticks(range(-5, 4, 2)); ax.set_xlim(-6.4, 3.4); ax.set_ylim(-2*DY-1.7, 1.7)
    ax.set_aspect('equal'); ax.set_xlabel('адрес вдоль линии центров, R'); ax.set_title(title)
    ax.grid(axis='x', color='#e6e6e6', lw=0.6, zorder=0)

def draw_g(ax, picture, title):
    G = CK['load']('GQ', 'G'); L = G if picture == 1 else CK['picture2'](G)
    c, F = CK['frame'](G); _, _, K = CK['superz'](L); Kz = float((F@K)[2])
    for l in L:
        P = (CK['ring_pts'](l, 400)-c)@F.T; ax.plot(P[:, 0], P[:, 1], color=LGREY, lw=0.8, zorder=1)
    for l in L:
        a = (l['A']-c)@F.T; s = F@(l['C']-l['A'])
        ax.add_patch(FancyArrowPatch(a[:2], a[:2]+0.92*s[:2], arrowstyle='-|>', mutation_scale=10, color=ORANGE, lw=1.6, zorder=4))
        ax.plot([a[0]], [a[1]], marker='o', ms=6, color=GREY, zorder=5)
    r = 0.95; sgn = 1 if Kz > 0 else -1
    t0, t1 = (-0.6, 1.9) if sgn > 0 else (1.9, -0.6)
    ax.add_patch(FancyArrowPatch((r*math.cos(t0), r*math.sin(t0)), (r*math.cos(t1), r*math.sin(t1)),
                                 connectionstyle='arc3,rad=%.2f' % (0.55*sgn), arrowstyle='-|>', mutation_scale=12, color=BLACK, lw=1.3, zorder=3))
    if picture == 2:
        ax.plot([-3.2, 3.2], [0, 0], color=BLACK, lw=0.9, ls=(0, (3, 2)), zorder=2)
    ax.set_aspect('equal'); ax.set_xlim(-3.4, 3.4); ax.set_ylim(-3.4, 3.4)
    ax.set_xlabel('в плоскости цикла, R'); ax.set_ylabel('в плоскости цикла, R'); ax.set_title(title)
    return Kz

def build():
    plt.rcParams.update({'font.size': 11, 'axes.titlesize': 11, 'axes.labelsize': 11, 'xtick.labelsize': 9,
                         'ytick.labelsize': 9, 'legend.fontsize': 10, 'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.titlelocation': 'left', 'savefig.dpi': 300, 'savefig.bbox': 'tight'})
    fig, axs = plt.subplots(2, 2, figsize=(9.0, 9.6), layout='constrained', gridspec_kw=dict(height_ratios=[1.25, 1]))
    draw_z(axs[0, 0], 'alt', 'Z, опора чередуется: шаг 2R')
    draw_z(axs[0, 1], 'mid', 'Z, опора в центре: обмен, сдвига нет')
    axs[0, 1].set_yticklabels([])
    k1 = draw_g(axs[1, 0], 1, 'G, картина 1: свой обход')
    k2 = draw_g(axs[1, 1], 2, 'G, картина 2: обход обратный')
    axs[1, 1].set_ylabel('')
    for ax, l in zip(axs.flat, 'abcd'):
        ax.text(-0.14, 1.04, l, transform=ax.transAxes, fontweight='bold', fontsize=12, va='bottom')
    h = [Line2D([], [], ls='', marker='o', ms=7, mfc=GREY, mec=BLACK, label='тор Z1 (у G — любой тор)'),
         Line2D([], [], ls='', marker='o', ms=7, mfc='white', mec=BLACK, label='тор Z2'),
         Line2D([], [], color=LGREY, lw=1.2, label='своё кольцо; серые круги — сечение тора'),
         Line2D([], [], color=ORANGE, lw=1.8, marker='>', ms=5, label='супер-Z: свой полёт латчера'),
         Line2D([], [], color=BLACK, lw=0.9, ls=(0, (3, 2)), marker='^', ms=6, label='ось поворота на 180° (опора)'),
         Line2D([], [], color=BLACK, lw=1.3, marker='>', ms=5, label='направление собственного обхода цикла')]
    fig.legend(handles=h, loc='outside lower center', ncols=2, frameon=False)
    return fig, (k1, k2)

if __name__ == '__main__':
    fig, _ = build(); fig.savefig(os.path.join(HERE, 'DS-C09_CLAUDE_A_SCHEME.png')); plt.close(fig)
