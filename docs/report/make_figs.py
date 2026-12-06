"""Paper figures (vector PDF) for report_zh; main text shows the DeepSeek arm only (user, 2026-12-02). Numbers are copied from the analysis outputs named in each block.
Usage: python docs/report/make_figs.py  -> docs/report/figs/fig{2,3,4}.pdf"""
import os

import matplotlib
import matplotlib.pyplot as plt

matplotlib.rcParams.update({
    "font.family": ["Arial", "DejaVu Sans", "sans-serif"], "font.size": 7.5, "axes.unicode_minus": False,
    "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "axes.edgecolor": "#666666", "xtick.color": "#191919",
    "ytick.color": "#191919", "axes.labelcolor": "#191919", "text.color": "#191919", "legend.frameon": False})
DS, QW = "#257de0", "#f47230"          # categorical slots 1, 2 (validated: CVD dE 26.6); DeepSeek arm, Qwen arm
GRID, ZERO = "#e6e6e6", "#666666"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs")
COLW, FULLW = 3.03, 6.3              # ACL column / text width (inches)


def forest(ax, rows, arms, xlabel, band=None):
    """rows: labels top->bottom; arms: [(name, color, marker, [(m, lo, hi), ...])]."""
    n = len(rows)
    if band:
        ax.axvspan(band, ax.get_xlim()[1] if False else 99, color="#f2f2f2", zorder=0)
        ax.axvspan(-99, -band, color="#f2f2f2", zorder=0)
    ax.axvline(0, color=ZERO, lw=0.8, zorder=1)
    off = [-0.15, 0.15] if len(arms) == 2 else [0]
    for (name, col, mk, vals), o in zip(arms, off):
        for i, (m, lo, hi) in enumerate(vals):
            y = n - 1 - i + o
            ax.plot([lo, hi], [y, y], color=col, lw=1.6, solid_capstyle="round", zorder=2)
            ax.plot(m, y, mk, color=col, ms=4.5, mec="white", mew=0.8, zorder=3, label=name if i == 0 else None)
    ax.set_yticks(range(n))
    ax.set_yticklabels(rows[::-1])
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=0.5, zorder=0)
    ax.set_xlabel(xlabel)


def fig2():
    """(a) report §3.2 table (ds-arm-results.md §2); (b) analysis/sens-results.md §1, DeepSeek arm."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(FULLW, 1.9), gridspec_kw={"width_ratios": [1.1, 1]})
    forest(a, ["Decomposition − original (P3 − P2)", "Decomposition − paraphrase (P3 − P2m)", "Paraphrase − original (P2m − P2)"],
           [("DeepSeek", DS, "o", [(1.6, 0.3, 2.9), (1.1, -0.1, 2.4), (0.4, -0.5, 1.3)])],
           "Difference in evidence-page hit rate (pp, 95% CI)")
    a.set_xlim(-1.5, 4)
    a.set_title("(a) Paired differences, top-5 hit rate", loc="left", fontsize=8)
    # (b) gained / lost evidence relative to P2, DeepSeek arm
    pl = [("P2m" + chr(10) + "(paraphrase)", "#8c8c8c", (2.3, 1.6, 3.1), (1.9, 1.2, 2.7), 0.4), ("P3" + chr(10) + "(decomposition)", DS, (4.4, 3.3, 5.5), (2.8, 2.0, 3.7), 1.6)]
    for i, (lab, col, g, l, net) in enumerate(pl):
        b.bar(i, g[0], width=0.5, color=col, zorder=2)
        b.bar(i, -l[0], width=0.5, color=col, alpha=0.35, hatch="////", edgecolor="white", lw=0, zorder=2)
        b.errorbar(i, g[0], yerr=[[g[0] - g[1]], [g[2] - g[0]]], color="#191919", lw=0.7, capsize=2, zorder=3)
        b.errorbar(i, -l[0], yerr=[[l[2] - l[0]], [l[0] - l[1]]], color="#191919", lw=0.7, capsize=2, zorder=3)
        b.text(i + 0.3, g[0], f"gained {g[0]:.1f}", va="center", fontsize=7)
        b.text(i + 0.3, -l[0], f"lost {l[0]:.1f}", va="center", fontsize=7)
        b.text(i, -5.3, f"net +{net:.1f}", ha="center", fontsize=7, fontweight="bold")
    b.axhline(0, color=ZERO, lw=0.8)
    b.set_xticks([0, 1])
    b.set_xticklabels([p[0] for p in pl], fontsize=6.5)
    b.set_xlim(-0.5, 1.9)
    b.set_ylim(-5.8, 6.2)
    b.set_ylabel("Evidence pages vs. P2 (%)")
    b.grid(axis="y", color=GRID, lw=0.5, zorder=0)
    b.set_title("(b) Evidence gained / lost vs. P2", loc="left", fontsize=8)
    fig.tight_layout(w_pad=1.5)
    fig.savefig(os.path.join(OUT, "fig2.pdf"))


def fig3():
    """analysis/sens-results.md §5 (M1 variants)."""
    # same matching rule for both measures: within-document percentile gap <= 1% / 2% (sens-results.md §5)
    rows = ["e5, main (z gap ≤ 0.2)", "e5 rank, gap ≤ 1%", "e5 rank, gap ≤ 2%",
            "BGE-M3 rank, gap ≤ 1%", "BGE-M3 rank, gap ≤ 2%"]
    fig, ax = plt.subplots(figsize=(COLW, 1.9))
    forest(ax, rows, [
        ("DeepSeek", DS, "o", [(3.1, 1.3, 5.1), (1.6, -1.7, 5.0), (1.2, -1.5, 3.8),
                               (0.4, 0.0, 1.1), (1.5, 0.5, 2.7)])],
        "同样贴近时 P3 − P2m 的找回率差（百分点）")
    ax.axhline(1.5, color="#bbbbbb", lw=0.6, ls="--")
    ax.set_xlim(-2.5, 6)
    ax.set_xticks([-2, 0, 2, 4, 6])
    ax.set_xlabel("Recovery difference P3 − P2m (pp)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3.pdf"))


def fig4():
    """report S1 / §3.5: H1, H1b (±1.96 SE, WCR) and the k >= 2 subset (doc bootstrap, sens-results.md §8)."""
    rows = ["H1 (P3 − P2)", "H1b (P3 − P2m)", "H1, k ≥ 2 sub-questions"]
    fig, ax = plt.subplots(figsize=(COLW, 1.5))
    ax.set_xlim(-7, 7)
    forest(ax, rows, [("DeepSeek", DS, "o", [(-0.8, -3.0, 1.4), (-0.4, -2.6, 1.8), (-0.9, -4.4, 2.4)])],
           "Change in gain, X from P15 to P85 (pp)", band=5)
    ax.set_xlim(-7, 7)
    ax.set_ylim(-0.5, 2.6)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4.pdf"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fig2()
    fig3()
    fig4()
    print("wrote", OUT)
