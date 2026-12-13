"""Synthetic figures for the example talk (no real measurement data).

Run:  python make_figures.py    -> writes figures/*.png and prints the fitted numbers.
Style mimics common lab-plotting software: boxed axes, inward ticks on all four sides, no grid.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import AutoMinorLocator

OUT = Path(__file__).parent / "figures"
OUT.mkdir(exist_ok=True)
RNG = np.random.default_rng(7)
EG_TRUE, EU, B = 3.30, 0.08, 2.3e11     # eV, Urbach energy (eV), Tauc slope (cm^-2 eV^-1)

plt.rcParams.update({
    "font.family": ["Arial", "DejaVu Sans"], "font.size": 15,
    "axes.linewidth": 1.4, "axes.labelsize": 16, "axes.grid": False,
    "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
    "xtick.minor.visible": True, "ytick.minor.visible": True,
    "xtick.major.size": 7, "ytick.major.size": 7, "xtick.minor.size": 3.5, "ytick.minor.size": 3.5,
    "xtick.major.width": 1.4, "ytick.major.width": 1.4, "xtick.minor.width": 1.0, "ytick.minor.width": 1.0,
    "figure.figsize": (6.6, 4.8), "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.08,
    "legend.frameon": False, "legend.fontsize": 14,
})
RED, BLUE, BLACK = "#C0392B", "#1F5FBF", "#111111"


def alpha_direct(e):
    tauc = np.sqrt(B * np.clip(e - EG_TRUE, 0, None)) / e
    urbach = 2.0e3 * np.exp((np.minimum(e, EG_TRUE) - EG_TRUE) / EU)  # tail only below the gap
    return np.hypot(tauc, urbach)


def fit_line(e, y, lo, hi):
    m = (e >= lo) & (e <= hi)
    s, c = np.polyfit(e[m], y[m], 1)
    return s, c, -c / s


def style(ax):
    ax.xaxis.set_minor_locator(AutoMinorLocator(2))
    ax.yaxis.set_minor_locator(AutoMinorLocator(2))


e = np.linspace(2.9, 4.3, 140)
a = alpha_direct(e) * (1 + 0.03 * RNG.standard_normal(e.size))
tauc = (a * e) ** 2
LO, HI = 3.55, 3.95
s, c, eg_fit = fit_line(e, tauc, LO, HI)

# Fig 1: absorption coefficient (log scale shows the Urbach tail)
fig, ax = plt.subplots()
ax.semilogy(e, a, "o", ms=5, mfc="none", mec=BLACK, mew=1.1)
ax.set_xlabel("Photon energy  $h\\nu$ (eV)")
ax.set_ylabel("$\\alpha$ (cm$^{-1}$)")
ax.set_xlim(2.9, 4.3)
ax.xaxis.set_minor_locator(AutoMinorLocator(2))
ax.annotate("Urbach tail", xy=(3.1, alpha_direct(np.array([3.1]))[0]), xytext=(3.25, 4e2),
            arrowprops=dict(arrowstyle="->", lw=1.3), fontsize=14)
fig.savefig(OUT / "fig1_alpha.png"); plt.close(fig)

# Fig 2: Tauc plot with the linear fit extrapolated to the energy axis
fig, ax = plt.subplots()
ax.plot(e, tauc / 1e10, "o", ms=5, mfc="none", mec=BLACK, mew=1.1)
x = np.linspace(eg_fit, 4.3, 50)
ax.plot(x, (s * x + c) / 1e10, "-", color=RED, lw=2)
m = (e >= LO) & (e <= HI)
ax.plot(e[m], tauc[m] / 1e10, "o", ms=5, color=RED)
ax.axvline(eg_fit, ls="--", color=BLUE, lw=1.4)
ax.text(eg_fit - 0.04, 12.5, f"$E_g$ = {eg_fit:.2f} eV", color=BLUE, ha="right", fontsize=15)
ax.set_xlabel("Photon energy  $h\\nu$ (eV)")
ax.set_ylabel("$(\\alpha h\\nu)^2$ ($10^{10}$ eV$^2$ cm$^{-2}$)")
ax.set_xlim(2.9, 4.3); ax.set_ylim(0, 16)
style(ax)
fig.savefig(OUT / "fig2_tauc.png"); plt.close(fig)

# Fig 3: how the answer moves with the fit window (width fixed at 0.2 eV)
los = np.arange(3.32, 3.86, 0.04)
egs = np.array([fit_line(e, tauc, lo, lo + 0.2)[2] for lo in los])
fig, ax = plt.subplots()
ax.axhline(EG_TRUE, ls="--", color=BLUE, lw=1.4)
ax.text(los[0], EG_TRUE - 0.035, "dashed: true $E_g$ = 3.30 eV (synthetic)", color=BLUE, fontsize=13, va="top")
ax.plot(los, egs, "s-", color=RED, ms=6, lw=1.6)
ax.set_xlabel("Lower edge of fit window (eV)")
ax.set_ylabel("Extracted $E_g$ (eV)")
style(ax)
fig.savefig(OUT / "fig3_window.png"); plt.close(fig)

# Fig 4 (backup): indirect gap, (alpha h nu)^(1/2)
EGI = 1.12
ei = np.linspace(0.95, 1.7, 110)
ai = 6e3 * np.clip(ei - EGI, 0, None) ** 2 / ei + 40 * np.exp((np.minimum(ei, EGI) - EGI) / 0.03)
ai *= 1 + 0.02 * RNG.standard_normal(ei.size)
y = np.sqrt(ai * ei)
si, ci, egi = fit_line(ei, y, 1.30, 1.60)
fig, ax = plt.subplots()
ax.plot(ei, y, "o", ms=5, mfc="none", mec=BLACK, mew=1.1)
xx = np.linspace(egi, 1.7, 30)
ax.plot(xx, si * xx + ci, "-", color=RED, lw=2)
ax.axvline(egi, ls="--", color=BLUE, lw=1.4)
ax.text(egi + 0.03, 0.45 * y.max(), f"$E_g$ = {egi:.2f} eV", color=BLUE, ha="left", fontsize=15)
ax.set_xlabel("Photon energy  $h\\nu$ (eV)")
ax.set_ylabel("$(\\alpha h\\nu)^{1/2}$ (a.u.)")
ax.set_xlim(0.95, 1.7); ax.set_ylim(0, None)
style(ax)
fig.savefig(OUT / "fig4_indirect.png"); plt.close(fig)

res = {"eg_fit_direct": round(float(eg_fit), 3), "window_direct": [LO, HI],
       "eg_fit_indirect": round(float(egi), 3), "eg_window_min": round(float(egs.min()), 3),
       "eg_window_max": round(float(egs.max()), 3)}
(OUT / "fit.json").write_text(json.dumps(res, indent=2))
print(res)
