#!/usr/bin/env python3
"""DS-C12 · Claude_A · 26.12.2026 · схема к результату (чистый matplotlib).
Нужен рядом DS-C12_CLAUDE_A_DATA.npz (пишет DS-C12_CLAUDE_A_CHECK.py) и вывод проверки
DS-C12_CLAUDE_A_CHECK_OUTPUT.txt (из него берутся углы первого нарушения в нити).
Пишет DS-C12_CLAUDE_A_SCHEME.png. Запуск: python3 -I DS-C12_CLAUDE_A_FIGURE.py
Methods:
1. Qf в единицах R: тор вокруг T=(0,0,0), кольцо вокруг O=(1,0,0); осевая оболочка S — два круга R.
2. a: минимальные по внешней площади тела вращения при объёмах слоёв 8|4|4 (адресная граница x=1,
   граница резерва x=2, стенки x=−1 и x=3), без адресного деления (16 и F=4) и профиль Dot.
3. b: тот же минимум при симметричном резерве и при свободной длине.
4. c: компактная нормировка V0=4πR³/3 в 3D: площадь сечения A(x) минимума при резерве впереди и сзади.
5. d: нить ЛМ1 из 7 Qf: угол первого нарушения непрерывного полуповорота для каждого хода;
   «кадр» — нарушение только в конечном кадре (совпадение) или смена чужого кольца в каспе.
"""
import re
import numpy as np
import matplotlib.pyplot as plt
from math import pi
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = np.load(HERE / "DS-C12_CLAUDE_A_DATA.npz")
LOG = (HERE / "DS-C12_CLAUDE_A_CHECK_OUTPUT.txt").read_text(encoding="utf-8")
C_MIN, C_DOT, C_ALT, C_S, C_GREY = "#1f4e9c", "#c05621", "#6b6b6b", "#4a4a4a", "#9a9a9a"

fig = plt.figure(figsize=(9.6, 9.4), layout="constrained")
gs = fig.add_gridspec(2, 2)
axA, axB = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
axC, axD = fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])
th = np.linspace(0, 2 * pi, 400)


def hull(ax):
    for c, lab in ((0, "T"), (1, "O")):
        ax.plot(c + np.cos(th), np.sin(th), color=C_S, lw=0.8, ls=":")
        ax.plot([c], [0], "+", color="k", ms=8, mew=1.3)
        ax.annotate(lab, (c, 0), xytext=(-10, -14), textcoords="offset points")


def prof(ax, key, **kw):
    x, r = D[key + "_x"], D[key + "_r"]
    m = r > 1e-9
    line, = ax.plot(x[m], r[m], **kw)
    ax.plot(x[m], -r[m], color=line.get_color(), lw=kw.get("lw", 1.5), ls=kw.get("ls", "-"))
    for k_ in (np.where(m)[0][0], np.where(m)[0][-1]):          # торцевые диски на стенках
        if r[k_] > 1e-3:
            ax.plot([x[k_], x[k_]], [-r[k_], r[k_]], color=line.get_color(), lw=kw.get("lw", 1.5),
                    ls=kw.get("ls", "-"))
    return line


# (a)
hull(axA)
prof(axA, "M1", color=C_MIN, lw=2.2, label="минимум площади, 8|4|4")
prof(axA, "M2", color=C_ALT, lw=1.3, ls="--", label="минимум без адресного деления (16, F=4)")
prof(axA, "Dot", color=C_DOT, lw=1.3, ls="-.", label="профиль Dot DS-I04 §2")
for xv, lab in ((1, "адресная\nграница"), (2, "граница\nрезерва")):
    axA.axvline(xv, color=C_GREY, lw=0.8)
    axA.annotate(lab, (xv, 1.42), ha="center", va="bottom", fontsize=9, color="#555555")
x1, r1 = D["M1_x"], D["M1_r"]
sel = (x1 > 1.05) & (x1 < 2.4)
k = np.argmin(r1[sel])
axA.annotate("шейка", (x1[sel][k], r1[sel][k]), xytext=(x1[sel][k] + 0.25, 0.55),
             arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=9)
axA.set_xlim(-1.3, 3.3)
axA.set_ylim(-1.75, 1.85)
axA.set_aspect("equal")
axA.set_xlabel("x / R (вдоль T→O)")
axA.set_ylabel("r / R")
axA.set_title("Шейка минимума — не на адресной границе")
axA.legend(loc="lower center", fontsize=8.5, frameon=False, bbox_to_anchor=(0.5, -0.47))

# (b)
hull(axB)
prof(axB, "M5", color=C_MIN, lw=2.0, label="резерв поровну сзади и спереди")
prof(axB, "M6", color=C_DOT, lw=1.6, ls="--", label="свободная длина, 8|4|4")
prof(axB, "M3", color=C_ALT, lw=1.2, ls=":", label="одна камера, только V=16")
axB.set_xlim(-1.8, 3.8)
axB.set_ylim(-1.75, 1.85)
axB.set_aspect("equal")
axB.set_xlabel("x / R")
axB.set_ylabel("r / R")
axB.set_title("Где шейка при других условиях")
axB.legend(loc="lower center", fontsize=8.5, frameon=False, bbox_to_anchor=(0.5, -0.47))

# (c)
for key, col, ls, lab in (("C1", C_MIN, "-", "резерв впереди (кольцо спереди)"),
                          ("C2", C_DOT, "--", "резерв сзади (тор спереди после акта O)")):
    x, r = D[key + "_x"], D[key + "_r"]
    nph = r.shape[1]
    A = 0.5 * np.sin(2 * pi / nph) * (r * np.roll(r, -1, axis=1)).sum(1)
    m = A > 1e-9
    axC.plot(x[m], A[m], color=col, lw=2.0, ls=ls, label=lab)
for xv in (-1, 0, 1, 2):
    axC.axvline(xv, color=C_GREY, lw=0.6)
axC.set_xlabel("x / R")
axC.set_ylabel("площадь сечения A(x), R²")
axC.set_title("Компактно V0=4πR³/3, 3D: сечения минимума")
axC.legend(loc="lower center", fontsize=8.5, frameon=False, bbox_to_anchor=(0.5, -0.36))
for s in ("top", "right"):
    axC.spines[s].set_visible(False)

# (d) — углы первого нарушения из вывода проверки
rows = []
pat = re.compile(r"^\s+(.+?), акт ([OT]), смысл \+1: первое нарушение при повороте (—|[\d.]+°) \((.*?)\); конечный кадр: (.*?); смена имён в каспах: (.*)$")
for line in LOG.splitlines():
    m = pat.match(line)
    if not m:
        continue
    who, X, ang, what, end, names = m.groups()
    if "P1" in who or "4R" in who:
        continue
    lab = who.replace("средний", "ср.").replace("головной", "гол.").replace("хвостовой", "хв.") + f" · {X}"
    rows.append((lab, None if ang == "—" else float(ang[:-1]), end != "нет", names.strip() != "нет"))
yy = np.arange(len(rows))[::-1]
for y, (lab, ang, endbad, namebad) in zip(yy, rows):
    if ang is None:
        axD.barh(y, 180, color="#d9d9d9", height=0.6)
        axD.annotate("без нарушений", (90, y), ha="center", va="center", fontsize=8.5)
    else:
        axD.barh(y, max(ang, 0.8), color=C_MIN, height=0.6)
        txt = f"{ang:.2f}°" if ang >= 0.01 else "сразу"
        if ang > 60:
            axD.annotate(txt, (ang - 3, y), ha="right", va="center", fontsize=8.5, color="white")
        else:
            axD.annotate(txt, (max(ang, 0.8) + 3, y), va="center", fontsize=8.5)
    tags = []
    if endbad:
        tags.append("кадр: совпадение")
    if namebad:
        tags.append("смена чужого кольца")
    axD.annotate("\n".join(tags), (186, y), ha="left", va="center", fontsize=7.8, color="#7a3e10")
axD.set_yticks(yy, [r[0] for r in rows], fontsize=8.5)
axD.set_xlim(0, 290)
axD.set_xticks([0, 30, 60, 90, 120, 150, 180])
axD.spines["bottom"].set_bounds(0, 180)
axD.set_xlabel("угол первого нарушения при полуповороте, °")
axD.set_title("Нить ЛМ1, 7 Qf: каждый ход запрещён")
for s in ("top", "right"):
    axD.spines[s].set_visible(False)

fig.savefig(HERE / "DS-C12_CLAUDE_A_SCHEME.png", dpi=200)
