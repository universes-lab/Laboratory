#!/usr/bin/env python3
"""DS-C11 · Claude_A · 26.12.2026 · схема к результату (чистый matplotlib).
Нужны рядом: DS-C11_CLAUDE_A_CHECK.py и DS-C11_CLAUDE_A_DATA.npz (пишет CHECK.py).
Пишет DS-C11_CLAUDE_A_SCHEME.png. Запуск: python3 -I DS-C11_CLAUDE_A_FIGURE.py
Methods:
1. Qf в единицах R: рогатый тор a=b=R/2 с центром T, кольцо радиуса R с центром O, |TO|=R.
2. a, b: наименьшие шары, содержащие тор и кольцо (радиус R, центры T и O), их внешняя граница
   и плоская перегородка x=R/2 (стык 120°).
3. Пунктир: сечения численного минимума одной внешней границы при том же V=9πR³/4
   (звёздная сетка, икосфера 5, вмещение 164 000 точек S).
4. c: жёсткий перенос H по порядкам OT, OO, TO, TT; маркер — центроид H∖U (U = тело тора),
   смещён на +0.268R вдоль T→O (раздел B7 расчёта).
5. d: полная площадь стандартных двойных пузырей от доли t меньшей камеры; жирно — где есть
   осевая посадка, вмещающая S.
"""
import ast, numpy as np, matplotlib
import matplotlib.pyplot as plt
from math import pi, sqrt, acos
from pathlib import Path
from scipy.optimize import brentq
HERE = Path(__file__).resolve().parent
src = (HERE / "DS-C11_CLAUDE_A_CHECK.py").read_text(encoding="utf-8")
ns = {"np": np, "pi": pi, "sqrt": sqrt, "acos": acos, "brentq": brentq}
for node in ast.parse(src).body:          # берём только функции пузыря из расчётного кода
    if isinstance(node, ast.FunctionDef) and node.name in ("cap_vol", "bubble", "bubble_t"):
        exec(compile(ast.Module([node], []), "fn", "exec"), ns)
bubble_t = ns["bubble_t"]
D = np.load(HERE / "DS-C11_CLAUDE_A_DATA.npz")

C_H, C_RING, C_TOR, C_MIN = "#2b6cb0", "#c05621", "#4a4a4a", "#111111"
fig = plt.figure(figsize=(9.0, 8.8), layout="constrained")
gs = fig.add_gridspec(2, 2)
axA, axB = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
axC, axD = fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])
th = np.linspace(0, 2 * pi, 721)

def union_outline(ax):
    # внешняя граница B(T,R) ∪ B(O,R): дуги вне другого шара
    a1 = th[np.cos(th) <= 0.5]
    a1 = np.concatenate([a1[a1 > pi], a1[a1 <= pi]])
    a1 = np.linspace(pi/3, 5*pi/3, 400)
    a2 = np.linspace(-2*pi/3, 2*pi/3, 400)
    xs = np.concatenate([np.cos(a1), 1 + np.cos(a2)])
    ys = np.concatenate([np.sin(a1), np.sin(a2)])
    ax.fill(xs, ys, color=C_H, alpha=0.10, lw=0)
    ax.plot(np.cos(a1), np.sin(a1), color=C_H, lw=2.0)
    ax.plot(1 + np.cos(a2), np.sin(a2), color=C_H, lw=2.0, label="две капли $H_T\\cup H_O$ (внешняя граница)")
    a3 = np.linspace(-pi/3, pi/3, 100)
    ax.plot(np.cos(a3), np.sin(a3), color=C_H, lw=0.8, ls=":")
    a4 = np.linspace(2*pi/3, 4*pi/3, 100)
    ax.plot(1 + np.cos(a4), np.sin(a4), color=C_H, lw=0.8, ls=":")
    ax.plot([0.5, 0.5], [-sqrt(3)/2, sqrt(3)/2], color=C_H, lw=1.4, ls="--",
            label="возможная внутренняя перегородка $x=R/2$")
    ax.plot([0.5, 0.5], [-sqrt(3)/2, sqrt(3)/2], "o", ms=5, color=C_H)

for ax, pl, ttl in ((axA, "xz", "Сечение y = 0 (плоскость кольца)"),
                    (axB, "xy", "Сечение z = 0 (экватор тора)")):
    union_outline(ax)
    if pl == "xz":
        for cx in (-0.5, 0.5):
            ax.fill(cx + 0.5*np.cos(th), 0.5*np.sin(th), color=C_TOR, alpha=0.35, lw=0)
            ax.plot(cx + 0.5*np.cos(th), 0.5*np.sin(th), color=C_TOR, lw=1.0)
        ax.plot(1 + np.cos(th), np.sin(th), color=C_RING, lw=2.4, label="кольцо (1D)")
        ax.plot([], [], color=C_TOR, lw=6, alpha=0.35, label="тело тора $U$ (сечение)")
    else:
        ax.fill(np.cos(th), np.sin(th), color=C_TOR, alpha=0.35, lw=0)
        ax.plot(np.cos(th), np.sin(th), color=C_TOR, lw=1.0)
        ax.plot([0, 2], [0, 0], "o", color=C_RING, ms=6)
    m = D[f"V=9pi_4_{pl}"]
    ax.plot(m[:, 0], m[:, 1], color=C_MIN, lw=1.3, ls=(0, (5, 2)),
            label="минимум одной границы при том же $V=9\\pi R^3/4$")
    ax.plot([0, 1], [0, 0], "+", color="k", ms=9, mew=1.5)
    ax.annotate("T", (0, 0), xytext=(-12, 6), textcoords="offset points")
    ax.annotate("O", (1, 0), xytext=(5, 6), textcoords="offset points")
    ax.annotate("$H_T$", (-0.22, 0.60), ha="center")
    ax.annotate("$H_O$", (1.55, 0.30), ha="center")
    ax.annotate("Q3 (вне H)", (1.55, -1.32), color="#6B6B6B")
    ax.set_aspect("equal")
    ax.set_xlim(-1.35, 2.35); ax.set_ylim(-1.45, 1.45)
    ax.set_xlabel("x / R  (общая ось; в начале T→O = +x)")
    ax.set_ylabel(("z" if pl == "xz" else "y") + " / R")
    ax.set_title(ttl)
hA, lA = axA.get_legend_handles_labels()

# --- (c) Келли: где свободная часть после актов
rows = []
hist = {"OT": [(0, 1), (2, 1), (2, 3)], "OO": [(0, 1), (2, 1), (0, 1)],
        "TO": [(0, 1), (0, -1), (-2, -1)], "TT": [(0, 1), (0, -1), (0, 1)]}
DF = 0.268127          # δ_f для двух капель (B7); тот же знак у всех минимизаторов
y = 0
yt, yl = [], []
for hname, poses in hist.items():
    for k, (t_, o_) in enumerate(poses):
        e = np.sign(o_ - t_)
        mid = 0.5 * (t_ + o_)
        axC.plot([min(t_, o_) - 1, max(t_, o_) + 1], [y, y], color="#d9d9d9", lw=6, solid_capstyle="round", zorder=1)
        axC.plot(t_, y, "o", color=C_TOR, ms=7, zorder=3)
        axC.plot(o_, y, "o", mfc="white", mec=C_RING, mew=2, ms=8, zorder=3)
        axC.plot(mid + DF * e, y, marker=">" if e > 0 else "<", color=C_H, ms=8, zorder=4)
        yt.append(y); yl.append(f"{hname}  поза {k}")
        y -= 1
    y -= 0.6
axC.set_yticks(yt, yl)
axC.set_xlim(-3.4, 4.4)
axC.set_xlabel("x / R")
axC.set_title("Свободная часть H∖U при жёстком переносе H")
axC.plot([], [], "o", color=C_TOR, label="T (центр тора)")
axC.plot([], [], "o", mfc="white", mec=C_RING, mew=2, label="O (центр кольца)")
axC.plot([], [], ">", color=C_H, label="центроид H∖U (стрелка = знак по +x)")
axC.legend(loc="upper center", fontsize=9, ncols=2, bbox_to_anchor=(0.45, -0.13), frameon=False)
axC.tick_params(axis="y", labelsize=9)
for s in ("top", "right"):
    axC.spines[s].set_visible(False)

# --- (d) обмен объёмом между каплями
for Vtot, tstar, col, lab in ((8*pi/3, 0.404858, C_H, "V = 8πR³/3 (2 × 4πR³/3): допустимо при t ≥ 0.405"),
                              (9*pi/4, 0.5, C_RING, "V = 9πR³/4 (плотная пара): только t = 1/2")):
    ts = np.linspace(0.20, 0.5, 61)
    A = np.array([(lambda b: b["Aout"] + b["Ap"])(bubble_t(t, Vtot)) for t in ts])
    A0 = A[-1]
    axD.plot(ts, A - A0, color=col, lw=1.0, ls=":")
    ok = ts >= tstar - 1e-9
    axD.plot(ts[ok], (A - A0)[ok], color=col, lw=3.0, label=lab)
    if tstar == 0.5:
        axD.plot([0.5], [0], "o", color=col, ms=8)
axD.axvline(0.404858, color=C_H, lw=0.8, ls="--")
axD.annotate("край вмещения S\nt* = 0.405", (0.404858, -0.30), xytext=(0.425, -0.45),
             arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=9)
axD.set_xlabel("доля общего объёма в меньшей капле, t")
axD.set_ylabel("ΔA = A(t) − A(1/2),  R²")
axD.set_title("Сдвиг перегородки между каплями")
axD.legend(loc="upper center", fontsize=9, frameon=False, bbox_to_anchor=(0.5, -0.13), ncols=1)
axD.set_xlim(0.19, 0.51)
for s in ("top", "right"):
    axD.spines[s].set_visible(False)

fig.legend(hA, lA, loc="outside lower center", ncols=2, frameon=False, fontsize=9)

fig.savefig(HERE / "DS-C11_CLAUDE_A_SCHEME.png", dpi=200)
