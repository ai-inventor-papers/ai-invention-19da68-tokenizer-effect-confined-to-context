"""Figure: tokenizer gap against model size at equal n-gram order (experiment 1, Kneser-Ney).

House style comes from the helper directory named by CHART_STYLE_DIR; without it plain matplotlib is used.
"""
import os
import sys
import warnings

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import NullFormatter

from common import *

STYLE = None
if os.environ.get("CHART_STYLE_DIR"):
    sys.path.insert(0, os.environ["CHART_STYLE_DIR"])
    import chart_geometry
    import chart_style as STYLE
else:
    logger.warning("CHART_STYLE_DIR is not set: drawing with plain matplotlib, without the house style checks")

NAMES = {"wikitext": "WikiText-103", "gutenberg": "Project Gutenberg"}
MARGIN = 0.02


def data() -> pd.DataFrame:
    d = read_csv(1, "results/matched_curve.csv")
    d = d[d.smoother == "kn"].dropna(subset=["mean_gap_bits"]).rename(columns={"n_replicates_attainable": "n"}).copy()
    h = stats.t.ppf(0.975, d.n.clip(lower=2) - 1) * d.sd_gap_bits / np.sqrt(d.n)
    d["ci95_lo"] = np.where(d.n >= 2, d.mean_gap_bits - h, np.nan)
    d["ci95_hi"] = np.where(d.n >= 2, d.mean_gap_bits + h, np.nan)
    return d[["corpus", "ngram_order", "budget_stored_ngrams", "n", "mean_gap_bits", "sd_gap_bits", "ci95_lo",
              "ci95_hi"]].sort_values(["corpus", "ngram_order", "budget_stored_ngrams"])


def draw(d: pd.DataFrame):
    if STYLE:
        STYLE.apply_house_style()
        colors = [STYLE.PALETTE[i] for i in range(3)]
    else:
        colors = ["#0072B2", "#D55E00", "#009E73"]
    markers = ["o", "s", "^"]
    fig, axes = plt.subplots(2, 2, figsize=(7.0, 5.4), layout="constrained", sharex=True, sharey="row")
    for j, c in enumerate(CORPORA):
        for i, orders in enumerate(((1, 2, 3), (2, 3))):
            ax = axes[i, j]
            ax.axhspan(-MARGIN, MARGIN, color="0.55", alpha=0.22, lw=0, zorder=0)
            ax.axhline(0, color="black", lw=0.8, zorder=1)
            for n in orders:
                x = d[(d.corpus == c) & (d.ngram_order == n)]
                col, mk = colors[n - 1], markers[n - 1]
                ax.fill_between(x.budget_stored_ngrams, x.ci95_lo, x.ci95_hi, color=col, alpha=0.2, lw=0)
                ax.plot(x.budget_stored_ngrams, x.mean_gap_bits, color=col, lw=1.3)
                full, part = x[x.n >= 5], x[x.n < 5]
                ax.plot(full.budget_stored_ngrams, full.mean_gap_bits, ls="none", marker=mk, ms=3.8, color=col)
                ax.plot(part.budget_stored_ngrams, part.mean_gap_bits, ls="none", marker=mk, ms=4.6, mfc="white",
                        mec=col, mew=1.0)
            ax.set_xscale("log")
            ax.xaxis.set_minor_formatter(NullFormatter())
        axes[0, j].set_title(NAMES[c])
        axes[1, j].set_xlabel("Stored n-grams (log scale)")
    axes[0, 0].set_ylabel("Gap, orders 1-3 (bits/word)")
    axes[1, 0].set_ylabel("Gap, orders 2-3 (bits/word)")
    lower = d[(d.ngram_order > 1) & (d.n >= 2)]
    # the zoomed row is scaled to the interval bands of orders 2 and 3 (very wide few-replicate bands are clipped)
    wide = lower[lower.n >= 5]
    axes[1, 0].set_ylim(min(wide.ci95_lo.min(), lower.mean_gap_bits.min()) - 0.02,
                        max(wide.ci95_hi.max(), lower.mean_gap_bits.max()) + 0.02)
    handles = [Line2D([], [], color=colors[n - 1], marker=markers[n - 1], ms=4, label=f"Order {n}") for n in (1, 2, 3)]
    handles.append(Line2D([], [], ls="none", marker="o", mfc="white", mec="0.3", label="Fewer than 5 replicates"))
    handles.append(plt.Rectangle((0, 0), 1, 1, color="0.55", alpha=0.3, lw=0, label="±0.02 margin"))
    fig.legend(handles=handles, loc="outside lower center", ncols=5, frameon=False, fontsize=8,
               handlelength=1.6, columnspacing=1.2)
    axes[0, 0].text(0.97, 0.96, "above 0: unigram better", transform=axes[0, 0].transAxes, va="top", ha="right",
                    fontsize=8)
    low, high = axes[1, 0].get_ylim()
    clipped = lower[(lower.ci95_lo < low) | (lower.ci95_hi > high)]
    for c, ax in zip(CORPORA, axes[1]):
        x = clipped[clipped.corpus == c]
        if len(x):
            ax.text(0.03, 0.96, "clipped band: order " + ", ".join(
                f"{r.ngram_order} at {r.budget_stored_ngrams:,.0f} ({r.n} replicates)" for r in x.itertuples()),
                transform=ax.transAxes, va="top", ha="left", fontsize=8)
    return fig


def run():
    d = data()
    out = d.copy()
    out["status"] = "exploratory"
    out.to_csv(FIGURES / "gap_against_size.csv", index=False, float_format="%.6g")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        fig = draw(d)
        if STYLE:
            STYLE.fit_tick_labels(fig)
            STYLE.fit_titles(fig)
            chart_geometry.assert_text_is_legible(fig)
            STYLE.assert_legends_clear_of_data(fig)
            STYLE.assert_series_are_distinguishable(fig)
        fig.savefig(FIGURES / "gap_against_size.pdf", metadata={"CreationDate": None})
        fig.savefig(FIGURES / "gap_against_size.png", dpi=220)
    for w in caught:
        logger.debug(f"figure warning: {w.message}")
        if "Glyph" in str(w.message) or "constrained_layout not applied" in str(w.message):
            logger.warning(str(w.message))
    plt.close(fig)
    logger.info(f"figure written: figures/gap_against_size.pdf/.png/.csv ({len(out)} rows)")


if __name__ == "__main__":
    run()
