"""Task 10: results at sizes near the missing Gutenberg order-3 / 200,000 cell."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.stats import t as tdist

from common import CORPORA, EXP, REPS, Task, interval, read_csv, src

B = 200_000
R = [f"r{i}" for i in range(5)]
S1 = "BPE order-3 models on Gutenberg saturate near 188,000 stored n-grams at the largest vocabulary tested."
S2 = "Adding vocabulary sizes did not help."
S3 = "This cell has no result in any experiment."


def run() -> None:
    task = Task(10, "gutenberg_order3")

    def val(exp, corpus, setting, quantity, value, source, cols, expected=None, **kw):
        task.value(experiment=exp, corpus=corpus, setting=setting, quantity=quantity, value=value, expected=expected,
                   source_file=source, columns=cols, **kw)

    # sizes reached
    sz = []
    for f in sorted((EXP[1] / "results" / "units").glob("gutenberg_r*_V*.npz")):
        if "_char_" in f.name:
            continue
        with np.load(src(1, f"results/units/{f.name}"), allow_pickle=False) as z:
            m, orders = json.loads(str(z["meta"])), z["orders"].tolist()
            if 3 in orders:
                sz.append(("exp1", m["variant"], m["rep"], m["tok"], m["V_requested"], int(z["S"][orders.index(3)])))
    g = read_csv(3, "results/grid.csv")
    g = g[(g.corpus == "gutenberg") & (g.n == 3) & (g.smoothing == "kn") & g.condition.str.endswith("_native")]
    sz += [("exp3", "native", int(r.rep), r.condition.split("_")[0], int(r.V_req), int(r.S)) for r in g.itertuples()]
    s = pd.DataFrame(sz, columns=["experiment", "variant", "replicate", "tokenizer", "V", "S_order3"])
    mx = s.groupby(["experiment", "variant", "tokenizer"]).agg(max_S=("S_order3", "max"), max_V=("V", "max")).reset_index()
    at = []
    for r in mx.itertuples():
        q = s[(s.experiment == r.experiment) & (s.variant == r.variant) & (s.tokenizer == r.tokenizer) & (s.V == r.max_V)]
        at.append((q.S_order3.min(), q.S_order3.max()))
    mx["min_S_at_max_V"], mx["max_S_at_max_V"] = [a for a, _ in at], [b for _, b in at]
    mx.insert(0, "status", "exploratory")
    t1 = task.table("task10_order3_sizes_reached", mx, sources=["experiment_1/results/units/gutenberg_*.npz",
                    "experiment_3/results/grid.csv"], columns=", ".join(mx.columns), intervals=False,
                    note="stored n-grams of Gutenberg order-3 models; main = attached end-of-word marker")

    def mm(exp, variant, tok):
        return mx[(mx.experiment == exp) & (mx.variant == variant) & (mx.tokenizer == tok)].iloc[0]

    b1 = mm("exp1", "main", "bpe")
    val("exp1", "gutenberg", "order 3 BPE main, largest V", "max stored n-grams over replicates", int(b1.max_S_at_max_V),
        "experiment_1/results/units", "S", expected="188000", tol=500, report="near 188,000")
    val("exp1", "gutenberg", "order 3 BPE main, any V", "max stored n-grams", int(b1.max_S), "experiment_1/results/units", "S", report="near 188,000")
    val("exp1", "gutenberg", "order 3 BPE main", "largest V", int(b1.max_V), "experiment_1/results/units", "V_requested")
    b3 = mm("exp3", "native", "bpe")
    val("exp3", "gutenberg", "order 3 BPE native", "max stored n-grams", int(b3.max_S), "experiment_3/results/grid.csv", "S", report="near 188,000")
    u1 = mm("exp1", "main", "unigram")

    # is the cell itself anywhere?
    pc = read_csv(1, "results/primary_contrasts.csv")
    x = pc[(pc.corpus == "gutenberg") & (pc.smoother == "kn") & (pc.contrast == "fixed_n3_B200000")].iloc[0]
    n1 = int(x.n_replicates)
    ms = read_csv(3, "results/matched_size.csv")
    q = ms[(ms.corpus == "gutenberg") & (ms.n == 3) & (ms.budget == B) & (ms.smoothing == "kn")
           & ms.condition.str.endswith("_native")]
    n3 = int((q.status == "reached").sum())
    c2 = read_csv(2, "results/contrasts.csv")
    y = c2[(c2.variant == "primary") & (c2.corpus == "gutenberg") & (c2.contrast == "G_H_order3_200k")].iloc[0]
    for exp, v, f in (("exp1", n1, "primary_contrasts.csv"), ("exp3", n3, "matched_size.csv"),
                      ("exp2", int(y.n), "contrasts.csv")):
        val(exp, "gutenberg", "order 3 at 200,000 (primary specification)",
            "replicates/rows with a result" , v, f"experiment_{exp[-1]}/results/{f}", "n / status", expected="0", tol=0,
            report="no result in any experiment")
    d = read_csv(1, "results/dsep.csv")
    d = d[(d.corpus == "gutenberg") & (d.smoother == "kn") & (d.contrast == "fixed_n3_B200000")].iloc[0]
    cc = read_csv(1, "results/compressed_contrasts.csv")
    cc = cc[(cc.corpus == "gutenberg") & (cc.smoother == "kn") & (cc.contrast == "fixed_n3_B200000")].iloc[0]
    val("exp1", "gutenberg", "order 3 at 200,000, separate end-of-word marker, rep 0", "G",
        float(d.gap_bits_dollar_separate), "experiment_1/results/dsep.csv", "gap_bits_dollar_separate")
    val("exp1", "gutenberg", "order 3 at the byte budget of 200,000 n-grams", "G", float(cc.mean_gap_bits),
        "experiment_1/results/compressed_contrasts.csv", "mean_gap_bits")

    # nearby results
    rows = []

    def add(exp, corpus, what, size, quantity, stats_, words):
        rows.append((corpus, exp, what, size, quantity, "exploratory", stats_["mean"], stats_["ci95_lo"],
                     stats_["ci95_hi"], stats_["n"], words))

    dec = read_csv(3, "results/decomposition.csv")
    for corpus, e in (("wikitext", "-0.060"), ("gutenberg", "-0.013")):
        z = dec[(dec.corpus == corpus) & (dec.comparison == "matched_size") & (dec.smoothing == "kn") & (dec.n == 3)
                & (dec.budget_or_V == 150000) & (dec.quantity == "G")].iloc[0]
        st = interval(json.loads(z.replicates).values())
        task.recomputed(f"exp3 {corpus} 150k", st["mean"], z["mean"])
        add("exp3", corpus, "matched stored n-grams", 150000, "G", st, "all test words")
        val("exp3", corpus, "order 3 at 150,000", "G", st["mean"], "experiment_3/results/decomposition.csv",
            "replicates", expected=e)
    mc = read_csv(1, "results/matched_curve.csv")
    for corpus, e in (("wikitext", None), ("gutenberg", "-0.015")):
        z = mc[(mc.corpus == corpus) & (mc.smoother == "kn") & (mc.ngram_order == 3)
               & (abs(mc.budget_stored_ngrams - 177827.9) < 1)].iloc[0]
        n = int(z.n_replicates_attainable)
        h = tdist.ppf(0.975, n - 1) * z.sd_gap_bits / np.sqrt(n)
        st = {"mean": z.mean_gap_bits, "ci95_lo": z.mean_gap_bits - h, "ci95_hi": z.mean_gap_bits + h, "n": n}
        add("exp1", corpus, "matched stored n-grams", 177828, "G", st, "all test words")
        val("exp1", corpus, "order 3 at 177,828", "G", float(z.mean_gap_bits), "experiment_1/results/matched_curve.csv",
            "mean_gap_bits", expected=e)
    ex = read_csv(2, "results/exploratory_order3_100k.csv")
    for corpus in CORPORA:
        for q_, e in (("G_H", ("+0.031", "0.006", "0.057")), ("I", ("+0.047", "0.009", "0.084"))):
            z = ex[(ex.corpus == corpus) & (ex.contrast == f"{q_}_order3_100k")].iloc[0]
            st = interval([z[k] for k in R])
            task.recomputed(f"exp2 {corpus} {q_} 100k", st["mean"], z["mean"])
            add("exp2", corpus, "matched stored n-grams", 100000, q_, st, "withheld words (I: minus matched in-training)")
            ee = e if corpus == "gutenberg" else (None, None, None)
            for lab, key, v in zip(("mean", "ci95 lo", "ci95 hi"), ("mean", "ci95_lo", "ci95_hi"), ee):
                val("exp2", corpus, "order 3 at 100,000", f"{q_} {lab}", st[key],
                    "experiment_2/results/exploratory_order3_100k.csv", "r0..r4", expected=v)
    near = pd.DataFrame(rows, columns=["corpus", "experiment", "matching", "size", "quantity", "status", "mean", "ci95_lo",
                                       "ci95_hi", "n_replicates", "words_scored"])
    t2 = task.table("task10_nearby_results", near, sources=["experiment_3/results/decomposition.csv",
                    "experiment_1/results/matched_curve.csv", "experiment_2/results/exploratory_order3_100k.csv"],
                    columns=", ".join(near.columns), note="all rows exploratory")

    def ft(exp, corpus, q_):
        r = near[(near.experiment == exp) & (near.corpus == corpus) & (near.quantity == q_)].iloc[0]
        return f"{r['mean']:+.4f} [{r.ci95_lo:+.4f}, {r.ci95_hi:+.4f}]"

    nearby = [
        f"exp3, order 3 at 150,000 (all words): Gutenberg G {ft('exp3', 'gutenberg', 'G')}, WikiText {ft('exp3', 'wikitext', 'G')}.",
        f"exp1, order 3 at 177,828 (all words): Gutenberg G {ft('exp1', 'gutenberg', 'G')}.",
        f"exp2, order 3 at 100,000 (withheld words, post hoc): Gutenberg G {ft('exp2', 'gutenberg', 'G_H')}, I "
        f"{ft('exp2', 'gutenberg', 'I')}.",
        "exp2 scores withheld words with models trained without them, so its sign is not comparable with the other two.",
    ]
    reach = s[(s.experiment == "exp1") & (s.variant == "main")].groupby(["tokenizer", "replicate"]).S_order3.max() >= B
    bpe_facts = [
        f"exp1 (main): at the largest vocabulary tested ({int(b1.max_V):,}) Gutenberg BPE order-3 models store "
        f"{int(b1.min_S_at_max_V):,} to {int(b1.max_S_at_max_V):,} n-grams over the 5 replicates; the maximum at any V is "
        f"{int(b1.max_S):,}; all below 200,000.",
        f"exp1 unigram order-3 models reach 200,000 in {int(reach['unigram'].sum())} of 5 replicates (maximum "
        f"{int(u1.max_S):,}), BPE in {int(reach['bpe'].sum())} of 5, so the cell is lost because of BPE.",
        f"exp3 Gutenberg BPE order 3 reaches at most {int(b3.max_S):,} (largest V {int(b3.max_V):,}).",
    ]
    other = [
        f"Separate-marker variant of exp1 (replicate 0 only) does reach the size: G = {d.gap_bits_dollar_separate:+.4f}.",
        f"exp1 at the compressed-byte budget equivalent to 200,000 n-grams has G = {cc.mean_gap_bits:+.4f} from "
        f"{int(cc.n_replicates)} replicate(s) ({int(cc.n_values_in_compressed_budget)} of {int(cc.n_values_expected)} byte "
        "values available; incomplete).",
    ]
    cell = (f"Primary specification (attached marker, matched stored n-grams): results in exp1 {n1} replicates, exp3 {n3} "
            f"replicate-tokenizer rows, exp2 {int(y.n)}.")
    src(2, "results/audit_headline.txt")
    task.sentence(key="gutenberg_o3_saturation", section=10, report_sentence=S1,
                  status="confirmed" if abs(b1.max_S_at_max_V - 188000) <= 500 and b1.max_S < B else "partly wrong",
                  level="value", facts=bpe_facts, tables=[t1], sources=["experiment_1/results/units", "experiment_3/results/grid.csv"])
    task.sentence(key="gutenberg_o3_more_V", section=10, report_sentence=S2,
                  status="confirmed" if s[s.variant.isin(["main", "native"]) & (s.tokenizer == "bpe")].S_order3.max() < B
                  else "partly wrong", level="finding", facts=bpe_facts, tables=[t1],
                  sources=["experiment_1/results/units", "experiment_3/results/grid.csv"])
    task.sentence(key="gutenberg_o3_no_result", section=10, report_sentence=S3, status="partly wrong", level="finding",
                  facts=[cell, "True for that exact cell, but variant results at this budget and results at nearby sizes "
                         "exist."] + other + nearby, tables=[t2],
                  sources=["experiment_1/results/dsep.csv", "experiment_1/results/compressed_contrasts.csv",
                           "experiment_1/results/matched_curve.csv", "experiment_3/results/decomposition.csv",
                           "experiment_2/results/exploratory_order3_100k.csv"])
    task.save()


if __name__ == "__main__":
    run()
