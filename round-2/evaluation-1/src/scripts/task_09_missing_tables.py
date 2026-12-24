"""Task 9: tables from experiments 1 and 3 that the report does not show."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.stats import t as tdist

from common import CORPORA, REPS, Task, interval, read_csv, src

KN = "experiment_1/results/"


def run() -> None:
    task = Task(9, "missing_tables")

    def val(exp, corpus, setting, quantity, value, source, cols, expected=None, **kw):
        task.value(experiment=exp, corpus=corpus, setting=setting, quantity=quantity, value=value, expected=expected,
                   source_file=source, columns=cols, **kw)

    def miss(key, level, facts, tables, sources):
        task.sentence(key=key, section=9, report_sentence=None, status="missing content", level=level, facts=facts,
                      tables=tables, sources=sources)

    def ft(s):
        return f"{s['mean']:+.3f} [{s['ci95_lo']:+.3f}, {s['ci95_hi']:+.3f}]"

    # (a) experiment 3 matched-size cells and decomposition
    ms = read_csv(3, "results/matched_size.csv")
    ms = ms[(ms.smoothing == "kn") & ms.condition.isin(["bpe_native", "unigram_native"])]
    dec = read_csv(3, "results/decomposition.csv")
    dec = dec[(dec.smoothing == "kn") & (dec.comparison == "matched_size")]
    rows, facts = [], []
    for corpus in CORPORA:
        for n, B in sorted({(int(a), int(b)) for a, b in zip(ms.n, ms.budget)}):
            q = ms[(ms.corpus == corpus) & (ms.n == n) & (ms.budget == B) & (ms.status == "reached")]
            w = q.pivot(index="rep", columns="condition", values=["CE", "CE_all"]).dropna()
            label = "exploratory" if B == 150000 else ("primary" if (n, B) in ((2, 20000), (2, 50000), (3, 200000))
                                                       else "secondary")
            row = {"corpus": corpus, "order": n, "budget": B, "status": label, "n_replicates": len(w)}
            if len(w):
                b, u = w[("CE", "bpe_native")], w[("CE", "unigram_native")]
                ba, ua = w[("CE_all", "bpe_native")], w[("CE_all", "unigram_native")]
                G, Ga = interval(b - u), interval(ba - ua)
                row.update({"CE_bpe": b.mean(), "CE_unigram": u.mean(), "G": G["mean"], "G_lo": G["ci95_lo"],
                            "G_hi": G["ci95_hi"], "CE_all_bpe": ba.mean(), "CE_all_unigram": ua.mean(),
                            "G_all": Ga["mean"], "G_all_lo": Ga["ci95_lo"], "G_all_hi": Ga["ci95_hi"]})
                for name in ("vocab_viterbi", "seg_viterbi", "vocab_longest", "seg_longest", "G_minus_Gall"):
                    d = dec[(dec.corpus == corpus) & (dec.n == n) & (dec.budget_or_V == B) & (dec.quantity == name)]
                    if len(d) and d.k.iloc[0]:
                        s = interval(json.loads(d.replicates.iloc[0]).values())
                        row.update({name: s["mean"], f"{name}_lo": s["ci95_lo"], f"{name}_hi": s["ci95_hi"]})
                for name, s in (("G", G), ("G_all", Ga)):
                    d = dec[(dec.corpus == corpus) & (dec.n == n) & (dec.budget_or_V == B) & (dec.quantity == name)]
                    task.recomputed(f"exp3 {corpus} n{n} B{B} {name}", s["mean"], d["mean"].iloc[0])
                for k in ("CE_bpe", "CE_unigram", "G", "CE_all_bpe", "CE_all_unigram", "G_all"):
                    val("exp3", corpus, f"matched size order {n} B={B} ({label})", k, float(row[k]),
                        "experiment_3/results/matched_size.csv", "CE, CE_all")
                facts.append(f"exp3 {corpus}, order {n}, {B} stored n-grams ({label}): CE BPE {row['CE_bpe']:.4f}, unigram "
                             f"{row['CE_unigram']:.4f}, G {ft(G)}; all segmentations CE {row['CE_all_bpe']:.4f} / "
                             f"{row['CE_all_unigram']:.4f}, gap {ft(Ga)}; {len(w)} replicates.")
            else:
                facts.append(f"exp3 {corpus}, order {n}, {B}: not reached in any replicate.")
            rows.append(row)
    a = pd.DataFrame(rows)
    ta = task.table("task09a_exp3_matched", a, sources=["experiment_3/results/matched_size.csv",
                    "experiment_3/results/decomposition.csv"], columns="corpus, order, budget, status, CE, G = BPE - unigram, "
                    "CE_all / G_all = scoring summed over all segmentations, decomposition terms (each with 95% interval)")
    miss("exp3_cells_table", "value", facts, [ta], ["experiment_3/results/matched_size.csv"])

    # (b) predictions and order-1 gaps
    V1 = None
    import ast
    for node in ast.walk(ast.parse(src(1, "config.py").read_text())):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "Config":
            kw = {k.arg: k.value for k in node.keywords}
            if ast.literal_eval(kw["MODE"]) == "full":
                V1 = list(ast.literal_eval(kw["V_GRID"]))
    pr = read_csv(1, "results/predictions_check.csv")
    prk = pr[pr.smoother == "kn"].copy()
    prk.insert(0, "status", "pre-registered prediction")
    tb1 = task.table("task09b_predictions", prk, sources=[KN + "predictions_check.csv"], columns=", ".join(prk.columns),
                     intervals=False, note="intervals are those stored by experiment 1")
    ev = read_csv(1, "results/equal_V_gap.csv")
    ev = ev[ev.smoother == "kn"]
    o1 = ev[ev.ngram_order == 1].copy()
    h = tdist.ppf(0.975, o1.n_replicates - 1) * o1.sd_gap_bits / np.sqrt(o1.n_replicates)
    o1["ci95_lo"], o1["ci95_hi"] = o1.mean_gap_bits - h, o1.mean_gap_bits + h
    o1["added_midpoint"] = ~o1.vocab_size.isin(V1)
    o1["status"] = np.where(o1.added_midpoint, "post hoc (added midpoint)", "secondary")
    o1 = o1[["corpus", "vocab_size", "added_midpoint", "status", "mean_gap_bits", "ci95_lo", "ci95_hi", "n_replicates"]]
    tb2 = task.table("task09b_order1_equal_V", o1, sources=[KN + "equal_V_gap.csv", "experiment_1/config.py"],
                     columns=", ".join(o1.columns))
    for corpus, exp in (("wikitext", "269,612,866,1225"), ("gutenberg", "406")):
        mids = o1[(o1.corpus == corpus) & o1.added_midpoint].vocab_size.astype(int).tolist()
        val("exp1", corpus, "order 1 equal V", "added midpoint V", ",".join(map(str, mids)), KN + "equal_V_gap.csv",
            "vocab_size not in V_GRID", expected=exp)
    facts = []
    for corpus, e4, lo, hi in (("wikitext", "-0.090", "0.35", "0.62"), ("gutenberg", "-0.114", "0.20", "0.25")):
        iv = prk[(prk.prediction == "iv") & (prk.corpus == corpus)].iloc[0]
        v = prk[(prk.prediction == "v") & (prk.corpus == corpus)]
        val("exp1", corpus, "prediction iv: equal V=1000 order 2", "G", float(iv.observed_mean_gap_bits),
            KN + "predictions_check.csv", "observed_mean_gap_bits", expected=e4)
        held = bool(iv.sign_as_predicted and iv.inside_predicted_range)
        val("exp1", corpus, "prediction iv", "held (sign and range)", "yes" if held else "no",
            KN + "predictions_check.csv", "sign_as_predicted, inside_predicted_range", expected="yes")
        val("exp1", corpus, "prediction v: order 1 V 220-1000", "min G", float(v.observed_mean_gap_bits.min()),
            KN + "predictions_check.csv", "observed_mean_gap_bits", expected=lo)
        val("exp1", corpus, "prediction v: order 1 V 220-1000", "max G", float(v.observed_mean_gap_bits.max()),
            KN + "predictions_check.csv", "observed_mean_gap_bits", expected=hi)
        c = o1[o1.corpus == corpus]
        neg = c[c.mean_gap_bits < 0].vocab_size.astype(int).tolist()
        facts.append(f"{corpus} prediction (iv), equal V=1,000 order 2: G = {iv.observed_mean_gap_bits:+.3f}, predicted "
                     f"range {iv.predicted_low} to {iv.predicted_high}, {'held' if held else 'did NOT hold'}.")
        facts.append(f"{corpus} prediction (v), order 1, V = {', '.join(q.split('=')[1] for q in v.quantity)}: G from "
                     f"{v.observed_mean_gap_bits.min():+.3f} to {v.observed_mean_gap_bits.max():+.3f} (predicted 0.3 to "
                     f"0.6); sign as predicted in {int(v.sign_as_predicted.astype(bool).sum())} of {len(v)}, inside range in "
                     f"{int(v.inside_predicted_range.astype(bool).sum())} of {len(v)}.")
        facts.append(f"{corpus} order-1 equal-V gap over all V: maximum {c.mean_gap_bits.max():+.3f} at V="
                     f"{int(c.loc[c.mean_gap_bits.idxmax()].vocab_size)}; negative (BPE better) at V = {neg}.")
    x = float(o1[(o1.corpus == "wikitext") & (o1.vocab_size == 866)].mean_gap_bits.iloc[0])
    val("exp1", "wikitext", "order 1 equal V=866 (midpoint)", "G", x, KN + "equal_V_gap.csv", "mean_gap_bits", expected="0.63")
    miss("exp1_predictions_iv_v", "finding", facts, [tb1, tb2], [KN + "predictions_check.csv", KN + "equal_V_gap.csv"])

    # (c) separate end-of-word marker
    d = read_csv(1, "results/dsep.csv")
    d = d[d.smoother == "kn"].copy()
    d.insert(0, "status", "secondary, one replicate, no interval")
    keep = ["status", "corpus", "replicate", "contrast", "gap_bits_dollar_separate", "gap_bits_main",
            "dollar_separate_minus_main_bits"]
    tc = task.table("task09c_separate_marker", d[keep], sources=[KN + "dsep.csv"], columns=", ".join(keep), intervals=False)
    facts = []
    exp_sep = {("wikitext", "best_B20000"): ("-0.53", "-0.61"), ("wikitext", "best_B50000"): ("+0.48", "-0.97"),
               ("gutenberg", "best_B20000"): ("+0.06", "-0.67"), ("gutenberg", "best_B50000"): ("+0.20", "-0.44")}
    for r in d.itertuples():
        es, em = exp_sep.get((r.corpus, r.contrast), (None, None))
        for q, v, e in (("G separate marker", r.gap_bits_dollar_separate, es), ("G main", r.gap_bits_main, em)):
            val("exp1", r.corpus, f"rep0 {r.contrast}", q, v if v == v else "not evaluable", KN + "dsep.csv",
                "gap_bits_dollar_separate, gap_bits_main", expected=e)
        main = f"{r.gap_bits_main:+.3f}" if r.gap_bits_main == r.gap_bits_main else "not evaluable"
        facts.append(f"{r.corpus} {r.contrast}, replicate 0: separate end-of-word marker G = "
                     f"{r.gap_bits_dollar_separate:+.3f}, attached marker G = {main}.")
    facts.append("One replicate only, no interval: the separate-marker result is indicative.")
    miss("exp1_separate_marker", "finding", facts, [tc], [KN + "dsep.csv"])

    # (d) compressed size
    cc = read_csv(1, "results/compressed_contrasts.csv")
    cc = cc[cc.smoother == "kn"]
    pc = read_csv(1, "results/primary_contrasts.csv")
    pc = pc[pc.smoother == "kn"]
    rows, facts = [], []
    exp_cd = {("gutenberg", "best_B20000"): ("-0.67", "-0.35"), ("gutenberg", "best_B50000"): ("-0.45", "-0.18")}
    for r in cc.itertuples():
        p = pc[(pc.corpus == r.corpus) & (pc.contrast == r.contrast)].iloc[0]
        s = interval([getattr(r, f"gap_bits_rep{i}") for i in REPS])
        m = interval([p[f"gap_bits_rep{i}"] for i in REPS])
        rows.append((r.corpus, r.contrast, "secondary", m["mean"], m["ci95_lo"], m["ci95_hi"], m["n"], s["mean"],
                     s["ci95_lo"], s["ci95_hi"], s["n"], r.compressed_budget_bytes))
        em, ec = exp_cd.get((r.corpus, r.contrast), (None, None))
        val("exp1", r.corpus, r.contrast, "G at matched stored n-grams", m["mean"] if m["n"] else "not evaluable",
            KN + "primary_contrasts.csv", "gap_bits_rep0..4", expected=em)
        val("exp1", r.corpus, r.contrast, "G at matched compressed bytes", s["mean"] if s["n"] else "not evaluable",
            KN + "compressed_contrasts.csv", "gap_bits_rep0..4", expected=ec)
        facts.append(f"{r.corpus} {r.contrast}: matched stored n-grams G {ft(m) if m['n'] else 'not evaluable'} (n={m['n']}); "
                     f"matched compressed bytes G {ft(s) if s['n'] > 1 else f'{s['mean']:+.3f} (no interval)'} (n={s['n']}).")
    cd = pd.DataFrame(rows, columns=["corpus", "contrast", "status", "G_ngrams", "ngrams_lo", "ngrams_hi", "ngrams_n",
                                     "G_bytes", "bytes_lo", "bytes_hi", "bytes_n", "budget_bytes"])
    td = task.table("task09d_compressed_size", cd, sources=[KN + "compressed_contrasts.csv", KN + "primary_contrasts.csv"],
                    columns=", ".join(cd.columns))
    miss("exp1_compressed_size", "finding", facts, [td], [KN + "compressed_contrasts.csv"])
    readme = src(1, "README.md").read_text()
    w50 = float(cd[(cd.corpus == "wikitext") & (cd.contrast == "best_B50000")].G_ngrams.iloc[0])
    if "best-within-50,000 from -1.01" in readme and f"{w50:.2f}" != "-1.01":
        task.disagreements.append(f"experiment_1 README says WikiText best-within-50,000 goes from -1.01 (to -0.64) under "
                                  f"compressed bytes; primary_contrasts.csv gives {w50:.3f} at matched stored n-grams")

    g20 = float(cd[(cd.corpus == "gutenberg") & (cd.contrast == "best_B20000")].G_bytes.iloc[0])
    if "Gutenberg best-within-20,000 goes from -0.67 to -0.35" in readme and f"{g20:.2f}" != "-0.35":
        task.disagreements.append(f"experiment_1 README states -0.35 for Gutenberg best-within-20,000 at matched compressed "
                                  f"bytes; compressed_contrasts.csv gives {g20:.5f} (rounds to {g20:.2f})")

    # (e) bootstrap next to t interval
    keep = ["corpus", "contrast", "mean_gap_bits", "ci95_low", "ci95_high", "bootstrap95_low", "bootstrap95_high",
            "n_replicates", "verdict"]
    e = pc[keep].copy()
    e.insert(2, "status", "pre-registered contrast; bootstrap descriptive")
    te = task.table("task09e_bootstrap_vs_t", e, sources=[KN + "primary_contrasts.csv"], columns=", ".join(e.columns),
                    intervals=False, note="ci95 = t interval over 5 replicates; bootstrap95 = paired test-document bootstrap")
    g = e[(e.corpus == "gutenberg") & (e.contrast == "fixed_n2_B20000")].iloc[0]
    for q, v, x in (("bootstrap95 lo", g.bootstrap95_low, "-0.024"), ("bootstrap95 hi", g.bootstrap95_high, "-0.013"),
                    ("t interval includes zero", "yes" if g.ci95_low <= 0 <= g.ci95_high else "no", "yes")):
        val("exp1", "gutenberg", "fixed_n2_B20000", q, v, KN + "primary_contrasts.csv", "bootstrap95_*, ci95_*", expected=x)
    an = src(1, "analyze.py").read_text()
    assert "rng.multinomial(nd, np.full(nd, 1.0 / nd), size=N_BOOT)" in an and "N_BOOT = 1000" in an
    diff = e.dropna(subset=["ci95_low"])
    differ = diff[((diff.ci95_low <= 0) & (diff.ci95_high >= 0)) != ((diff.bootstrap95_low <= 0) & (diff.bootstrap95_high >= 0))]
    facts = [
        "Bootstrap resampling unit: test documents, resampled with replacement within each replicate (1,000 draws, same "
        "draws for both tokenizers); the gap is averaged over the 5 replicates in each draw. It reflects test-document "
        "sampling for fixed trained models and interpolation weights, not variation between training sets.",
        f"Gutenberg order 2 at 20,000: mean {g.mean_gap_bits:+.4f}; t interval [{g.ci95_low:+.4f}, {g.ci95_high:+.4f}]; "
        f"bootstrap [{g.bootstrap95_low:+.4f}, {g.bootstrap95_high:+.4f}].",
        "Contrasts where the two intervals disagree about zero: " + "; ".join(
            f"{r.corpus} {r.contrast} (t [{r.ci95_low:+.3f}, {r.ci95_high:+.3f}], bootstrap [{r.bootstrap95_low:+.3f}, "
            f"{r.bootstrap95_high:+.3f}])" for r in differ.itertuples()) + ".",
    ]
    miss("exp1_bootstrap_intervals", "value", facts, [te], [KN + "primary_contrasts.csv", "experiment_1/analyze.py"])

    # (f) discounts on a bound
    gr = read_csv(3, "results/grid.csv")
    kn = gr[(gr.type == "grid") & (gr.smoothing == "kn")]
    onb = kn.on_bound.map(lambda s: len(json.loads(s)) > 0)
    val("exp3", "both", "grid rows, type=grid, smoothing=kn", "rows with non-empty on_bound", int(onb.sum()),
        "experiment_3/results/grid.csv", "type, smoothing, on_bound", expected="812", tol=0)
    val("exp3", "both", "grid rows, type=grid, smoothing=kn", "denominator", int(len(kn)),
        "experiment_3/results/grid.csv", "type, smoothing", expected="1600", tol=0)
    nc = kn[kn.condition != "char"]
    ncb = int(onb[kn.condition != "char"].sum())
    f = kn.assign(on=onb).groupby(["condition", "n"]).on.agg(rows_on_bound="sum", rows="size").reset_index()
    f.insert(0, "status", "diagnostic")
    tf = task.table("task09f_discounts_on_bound", f, sources=["experiment_3/results/grid.csv"], columns=", ".join(f.columns),
                    intervals=False, note="Kneser-Ney rows of type grid")
    miss("exp3_discounts_on_bound", "value",
         [f"{int(onb.sum())} of {len(kn)} Kneser-Ney grid rows (filter: type == 'grid' and smoothing == 'kn', including the "
          f"character-model condition) have at least one tuned discount on a bound; without the character model "
          f"{ncb} of {len(nc)}."], [tf], ["experiment_3/results/grid.csv"])
    task.save()


if __name__ == "__main__":
    run()
