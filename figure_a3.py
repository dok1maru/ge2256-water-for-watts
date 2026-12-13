"""Figure A3 of the report: critical discount factors.

Run:  python figure_a3.py      (needs numpy and matplotlib)
Output: output/figure_a3.png

Panel (a): thresholds for full cooperation and for cooperation in normal years only,
           against the probability of a low-water year (annual settlement).
Panel (b): thresholds in a low-water year when downstream pays in m instalments.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

from model import P_LOW, instalments, thresholds

HERE = Path(__file__).resolve().parent
(HERE / "output").mkdir(exist_ok=True)

# A Times typeface, to match the text of the report (the first one that is installed is used).
installed = {f.name for f in font_manager.fontManager.ttflist}
FONT = next((f for f in ("TeX Gyre Termes", "Times New Roman", "Liberation Serif", "DejaVu Serif") if f in installed), "serif")

BLUE, ORANGE = "#257de0", "#f47230"
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({
    "font.family": FONT, "font.size": 9.6, "axes.edgecolor": AXIS, "axes.linewidth": 0.8,
    "xtick.color": INK2, "ytick.color": INK2, "axes.labelcolor": INK2, "text.color": INK,
    "mathtext.fontset": "custom", "mathtext.rm": FONT, "mathtext.it": FONT + ":italic",
    "mathtext.bf": FONT + ":bold", "mathtext.cal": FONT + ":italic", "mathtext.sf": FONT, "mathtext.tt": FONT,
    "mathtext.fallback": "stix",
})
LW = 1.7

fig, (a, bx) = plt.subplots(1, 2, figsize=(6.27, 2.38), sharey=True,
                            gridspec_kw=dict(wspace=0.10, left=0.085, right=0.985, top=0.88, bottom=0.155))
for ax in (a, bx):
    ax.set_ylim(0, 1)
    ax.set_yticks(np.arange(0, 1.01, 0.2))
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0, pad=4)

# ---- panel (a): annual settlement, thresholds against p --------------------------------
ps = np.linspace(0.05, 0.50, 91)
d_star = np.array([thresholds(p)["delta_star"] for p in ps])
d_2star = np.array([thresholds(p)["delta_2star"] for p in ps])
a.fill_between(ps, d_star, 1, color=BLUE, alpha=0.10, lw=0)
a.fill_between(ps, d_2star, d_star, color=ORANGE, alpha=0.12, lw=0)
a.plot(ps, d_star, color=BLUE, lw=LW, solid_capstyle="round")
a.plot(ps, d_2star, color=ORANGE, lw=LW, solid_capstyle="round")
a.set_xlim(0.05, 0.50)
a.set_xticks([0.1, 0.2, 0.3, 0.4, 0.5])
a.set_xlabel("Probability of a low-water year, $p$")
a.set_ylabel("Discount factor, $\\delta$")
a.set_title("(a) Annual settlement ($m$ = 1)", loc="left", fontsize=10, color=INK, pad=7)
a.text(0.075, 0.945, "Full cooperation", va="center", ha="left")
a.text(0.075, 0.795, "Normal years only", va="center", ha="left")
a.text(0.075, 0.35, "No cooperation: release, no payment", va="center", ha="left")
key = dict(arrowstyle="-", color=INK2, lw=0.6, shrinkA=1, shrinkB=2)
a.annotate("$\\delta^{*}$", xy=(0.47, thresholds(0.47)["delta_star"]), xytext=(0.47, 0.955), ha="center", va="center", arrowprops=key)
a.annotate("$\\delta^{**}$", xy=(0.47, thresholds(0.47)["delta_2star"]), xytext=(0.47, 0.70), ha="center", va="center", arrowprops=key)

# ---- panel (b): payment in m instalments, p = 0.25 (Result 3) --------------------------
ms = np.arange(1, 13)
lower = np.array([instalments(P_LOW, m)[0] for m in ms])   # downstream threshold
upper = np.array([instalments(P_LOW, m)[1] for m in ms])   # threshold if upstream can keep the stored water
bx.fill_between(ms, upper, 1, color=BLUE, alpha=0.10, lw=0)
bx.fill_between(ms, lower, upper, color=BLUE, alpha=0.035, lw=0)
marks = dict(marker="o", ms=5.2, mec="white", mew=1.3, lw=LW, solid_capstyle="round", clip_on=False, zorder=3, color=BLUE)
bx.plot(ms, upper, **marks)
bx.plot(ms, lower, **marks)
bx.set_xlim(0.1, 12.45)
bx.set_xticks(ms)
bx.set_xlabel("Instalments per year, $m$")
bx.set_title("(b) Payment in $m$ instalments ($p$ = 0.25)", loc="left", fontsize=10, color=INK, pad=7)
bx.text(1.55, 0.945, "Full cooperation", va="center", ha="left")
bx.text(4.6, 0.22, "No full cooperation", va="center", ha="center")
bx.text(0.72, lower[0], "%.2f" % lower[0], ha="right", va="center")
bx.text(10.5, upper[9] + 0.066, "%.2f" % upper[9], ha="center", va="center")
bx.text(5.75, lower[5] - 0.062, "%.2f" % lower[5], ha="center", va="center")
bx.text(8.0, upper[9] - 0.066, "if $U$ can keep the stored water", ha="center", va="center")
bx.annotate("if $U$ can take\none instalment", xy=(10.6, lower[9] + 0.008), xytext=(10.2, 0.25), ha="center", va="center",
            linespacing=1.2, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6, shrinkA=2, shrinkB=2))

fig.savefig(str(HERE / "output" / "figure_a3.png"), dpi=600)
print("saved output/figure_a3.png (font: %s)" % FONT)
