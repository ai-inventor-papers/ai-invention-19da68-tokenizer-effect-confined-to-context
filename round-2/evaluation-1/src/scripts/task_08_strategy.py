"""Task 8: correct the strategy section (it states an abandoned hypothesis)."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from common import CORPORA, EXP, REPS, Task, interval, read_csv, read_json, src

R = [f"r{i}" for i in range(5)]
CELLS = ((2, 20000), (2, 50000), (3, 200000))
S1 = ("The hypothesis predicts that the BPE-vs-unigram gap in held-out cross-entropy depends on n-gram order and is "
      "confined to context-truncated words.")
S2 = ("At orders 2 and 3 BPE outperforms the unigram tokenizer, because the canonical property of BPE reduces to a "
      "pairwise test on adjacent tokens, so an order-2 model assigns almost no probability to non-canonical token "
      "sequences.")
S3 = "At high order the model sees the word's whole token prefix and the gap vanishes."
# copied by the planner from the pilot's gap_summary.csv (V=1,000, order 2, Witten-Bell); NOT recomputed here
PILOT = {"equal vocabulary": (-0.085, -0.117, -0.087), "equal stored n-grams": (0.143, 0.096, 0.112)}


def run() -> None:
    task = Task(8, "strategy_section")

    def val(exp, corpus, setting, quantity, value, source, cols, expected=None):
        task.value(experiment=exp, corpus=corpus, setting=setting, quantity=quantity, value=value, expected=expected,
                   source_file=source, columns=cols)

    def ft(s):
        return f"{s['mean']:+.4f} [{s['ci95_lo']:+.4f}, {s['ci95_hi']:+.4f}]" if s["n"] else "not evaluable"

    rows = []

    def add(block, exp, corpus, setting, quantity, s, status):
        rows.append((block, exp, corpus, setting, quantity, status, s["mean"], s["ci95_lo"], s["ci95_hi"], s["n"]))

    # pilot (copied)
    pilot_facts = []
    for k, v in PILOT.items():
        for r, x in enumerate(v):
            rows.append(("pilot", "pilot", "wikitext pilot articles", f"V=1000 order 2 replicate {r}", f"G, {k}",
                         "copied, not recomputed", x, np.nan, np.nan, 1))
        pilot_facts.append(f"Pilot (copied, not recomputed; Witten-Bell, 3 replicates, V=1,000, order 2), {k}: G = "
                           + ", ".join(f"{x:+.3f}" for x in v) + ".")
    pilot_facts.append("Round-1 strategy record (not re-verifiable here): unigram better by 0.08 to 0.14 bits at order 2 "
                       "with 50,000 stored n-grams and BPE better on unseen words by 0.14 to 0.24 bits, 3 of 3 replicates. "
                       f"The copied equal-n-gram values range from {min(PILOT['equal stored n-grams']):+.3f} to "
                       f"{max(PILOT['equal stored n-grams']):+.3f}, so the quoted lower end 0.08 does not match the copied "
                       "minimum.")

    # (1) model size, experiment 1
    pc = read_csv(1, "results/primary_contrasts.csv")
    pc = pc[pc.smoother == "kn"]
    ev = read_csv(1, "results/equal_V_gap.csv")
    ev = ev[ev.smoother == "kn"]
    size_facts, order_facts = [], []
    from scipy.stats import t as tdist

    def ev_s(corpus, n, V):
        x = ev[(ev.corpus == corpus) & (ev.ngram_order == n) & (ev.vocab_size == V)].iloc[0]
        h = tdist.ppf(0.975, x.n_replicates - 1) * x.sd_gap_bits / np.sqrt(x.n_replicates)
        return {"mean": x.mean_gap_bits, "ci95_lo": x.mean_gap_bits - h, "ci95_hi": x.mean_gap_bits + h,
                "n": int(x.n_replicates)}

    for corpus in CORPORA:
        for n, B in CELLS:
            x = pc[(pc.corpus == corpus) & (pc.contrast == f"fixed_n{n}_B{B}")].iloc[0]
            s = interval([x[f"gap_bits_rep{i}"] for i in REPS])
            add("model size", "exp1", corpus, f"matched size order {n} B={B}", "G", s, "pre-registered")
            val("exp1", corpus, f"matched size order {n} B={B}", "G", s["mean"] if s["n"] else "not evaluable",
                "experiment_1/results/primary_contrasts.csv", "gap_bits_rep0..4")
            size_facts.append(f"{corpus}, matched {B} stored n-grams, order {n}: G = {ft(s)}.")
        for V in (330, 500, 1000, 2200, 3300):
            s = ev_s(corpus, 2, V)
            add("model size", "exp1", corpus, f"equal V={V} order 2", "G", s, "secondary")
            val("exp1", corpus, f"equal V={V} order 2", "G", s["mean"], "experiment_1/results/equal_V_gap.csv",
                "mean_gap_bits")
        size_facts.append(f"{corpus}, equal V, order 2: " + "; ".join(
            f"V={V}: {ft(ev_s(corpus, 2, V))}" for V in (330, 1000, 3300)) + ".")
        cur = ev[(ev.corpus == corpus) & (ev.ngram_order >= 3) & (ev.vocab_size.isin([1000, 3300]))]
        for x in cur.itertuples():
            s = ev_s(corpus, x.ngram_order, x.vocab_size)
            add("order", "exp1", corpus, f"equal V={x.vocab_size} order {x.ngram_order}", "G", s, "secondary")
        hi = [ev_s(corpus, x.ngram_order, x.vocab_size) for x in cur.itertuples()]
        n_pos = sum(s["ci95_lo"] > 0 for s in hi)
        n_neg = sum(s["ci95_hi"] < 0 for s in hi)
        order_facts.append(f"exp1 (all words), {corpus}, equal V = 1,000 and 3,300, orders 3-{int(cur.ngram_order.max())}: G "
                           f"ranges from {min(s['mean'] for s in hi):+.4f} to {max(s['mean'] for s in hi):+.4f}; of {len(hi)} "
                           f"95% intervals {n_pos} lie above zero (unigram better), {n_neg} below zero (BPE better), "
                           f"{len(hi) - n_pos - n_neg} include zero.")
        val("exp1", corpus, "equal V=1000,3300 orders>=3", "number of cells with interval below zero", n_neg,
            "experiment_1/results/equal_V_gap.csv", "mean_gap_bits, sd_gap_bits")
        val("exp1", corpus, "equal V=1000,3300 orders>=3", "number of cells with interval above zero", n_pos,
            "experiment_1/results/equal_V_gap.csv", "mean_gap_bits, sd_gap_bits")

    ev2 = read_csv(2, "results/exploratory_equal_vocabulary.csv")
    for corpus in CORPORA:
        x = ev2[(ev2.corpus == corpus) & (ev2.order >= 3) & (ev2.V.isin([1000, 3300]))]
        order_facts.append(f"exp2 (withheld words only, post hoc), {corpus}, equal V = 1,000 and 3,300, orders "
                           f"{int(x.order.min())}-{int(x.order.max())}: G ranges from {x['mean'].min():+.4f} to "
                           f"{x['mean'].max():+.4f}; {int((x.ci95_lo > 0).sum())} of {len(x)} intervals above zero, "
                           f"{int((x.ci95_hi < 0).sum())} below. The sign differs from experiment 1's all-word score.")

    # context truncation: the unsmoothed identity
    errs = []
    for f in sorted((EXP[1] / "results" / "units").glob("*_main.npz")):
        with np.load(src(1, f"results/units/{f.name}"), allow_pickle=False) as z:
            errs.append(json.loads(str(z["meta"]))["ml_max_err"])
    src(1, "ngram.py")
    val("exp1", "both", "unsmoothed model, words of at most n-1 pieces", "max |log2 P - log2(count/N)| (bits)",
        float(max(errs)), "experiment_1/results/units", "meta.ml_max_err")

    # (2) remembered versus new words
    c = read_csv(2, "results/contrasts.csv")

    def c_s(variant, corpus, cid):
        q = c[(c.variant == variant) & (c.corpus == corpus) & (c.contrast == cid)]
        if q.empty:  # no row stored for this cell (Gutenberg order 3 at 200k)
            return interval([]), None
        x = q.iloc[0]
        return interval([x[k] for k in R]), x

    mem_facts, wh_facts = [], []
    for corpus, exp in zip(CORPORA, ("-0.006", "+0.005")):
        for n, tag in ((2, "20k"), (2, "50k"), (3, "200k")):
            got = {}
            for q, cid in (("G on withheld words (H)", f"G_H_order{n}_{tag}"), ("G on matched withheld (Hm)",
                           f"G_Hm_order{n}_{tag}"), ("G on matched in-training (Im)", f"G_Im_order{n}_{tag}"),
                           ("I = G(Hm) - G(Im)", f"I_order{n}_{tag}")):
                v = "primary" if cid.startswith(("G_H_", "I_")) else "components"
                s, _ = c_s(v, corpus, cid)
                got[q] = s
                add("remembered vs new", "exp2", corpus, f"order {n} {tag}", q, s,
                    "pre-registered" if v == "primary" else "secondary component")
                val("exp2", corpus, f"order {n} {tag}", q, s["mean"] if s["n"] else "not evaluable",
                    "experiment_2/results/contrasts.csv", "r0..r4",
                    expected=exp if (cid == "G_H_order2_50k") else None)
            mem_facts.append(f"{corpus}, order {n} / {tag}: " + "; ".join(f"{q} {ft(s)}" for q, s in got.items()) + ".")
        # unconditional surprisal of withheld words (the pilot's kind of score, under experiment 2's smoothing)
        for n, tag in ((2, "20k"), (2, "50k"), (3, "200k")):
            xs = {t: c_s("components", corpus, f"uncond_surprisal_H_{t}_order{n}_{tag}")[1] for t in ("bpe", "unigram")}
            s = interval([] if xs["bpe"] is None else [xs["bpe"][k] - xs["unigram"][k] for k in R])
            add("pilot score", "exp2", corpus, f"order {n} {tag}",
                "unconditional surprisal of withheld words, BPE minus unigram", s, "post hoc")
            val("exp2", corpus, f"order {n} {tag}", "unconditional surprisal BPE - unigram (withheld)",
                s["mean"] if s["n"] else "not evaluable", "experiment_2/results/contrasts.csv",
                "uncond_surprisal_H_* r0..r4")
            wh_facts.append(f"Post hoc, {corpus}, order {n} / {tag}: unconditional surprisal of the withheld words, BPE "
                            f"minus unigram (Kneser-Ney, exp2) = {ft(s)}.")

    # (3) segmentation rule or single-segmentation scoring
    d = read_csv(3, "results/decomposition.csv")
    d = d[(d.smoothing == "kn") & (d.comparison == "matched_size")]
    seg_facts = []
    for corpus in CORPORA:
        for n, B in CELLS:
            got = {}
            for q in ("G", "vocab_viterbi", "seg_viterbi", "vocab_longest", "seg_longest", "G_all", "G_minus_Gall"):
                x = d[(d.corpus == corpus) & (d.n == n) & (d.budget_or_V == B) & (d.quantity == q)]
                if len(x) == 0 or not x.k.iloc[0]:
                    continue
                reps = json.loads(x.replicates.iloc[0])
                s = interval(reps.values())
                task.recomputed(f"exp3 {corpus} {n} {B} {q}", s["mean"], x["mean"].iloc[0])
                got[q] = s
                add("segmentation / scoring", "exp3", corpus, f"order {n} B={B}", q, s,
                    "pre-registered" if q in ("vocab_viterbi", "seg_viterbi", "G_minus_Gall") else "secondary")
                val("exp3", corpus, f"matched size order {n} B={B}", q, s["mean"],
                    "experiment_3/results/decomposition.csv", "replicates")
            if not got:
                seg_facts.append(f"{corpus}, order {n} at {B}: not evaluable in experiment 3.")
                continue
            seg_facts.append(f"{corpus}, order {n} at {B}: " + "; ".join(f"{q} {ft(s)}" for q, s in got.items()) + ".")

    df = pd.DataFrame(rows, columns=["block", "experiment", "corpus", "setting", "quantity", "status", "mean",
                                     "ci95_lo", "ci95_hi", "n_replicates"])
    t = task.table("task08_replacement_evidence", df, sources=["experiment_1/results/primary_contrasts.csv",
                   "experiment_1/results/equal_V_gap.csv", "experiment_2/results/contrasts.csv",
                   "experiment_3/results/decomposition.csv",
                   "experiment_2/results/exploratory_equal_vocabulary.csv", "pilot values copied from the planner"],
                   columns=", ".join(df.columns), note="pilot rows are copied, not recomputed")

    abandoned = [
        "This sentence states a hypothesis that was abandoned after the pilot, before the three experiments; the report "
        "presents it as the current strategy.",
        "Objection 1 that ended it: the order-2 BPE advantage seen at equal vocabulary size reverses once model size is "
        "matched (in the pilot, copied values). In experiment 1 the reversal appears at 50,000 stored n-grams but NOT at "
        "20,000 (WikiText: BPE still lower; Gutenberg: interval includes zero), see the matched-size facts.",
        f"Objection 2: 'confined to context-truncated words' is mostly algebra: without smoothing a word of at most n-1 "
        f"pieces gets probability count(w)/N under any segmentation (checked in all {len(errs)} exp1 main units, max error "
        f"{max(errs):.1e} bits).",
        "Replacement explanations tested: (1) model size, (2) remembered versus new words, (3) segmentation rule or "
        "single-segmentation scoring.",
    ]
    outcome1 = ["Outcome 1, model size (exp1):"] + size_facts
    outcome2 = ["Outcome 2, remembered versus new words (exp2): at order 2 / 50,000 the gap on withheld words is near zero "
                "and I is negative because unigram is better on the matched in-training words; the sign of I reverses at "
                "order 3 / 200k on WikiText."] + mem_facts
    outcome3 = ["Outcome 3, segmentation rule / single-segmentation scoring (exp3):"] + seg_facts
    pilot_vs_exp2 = [
        "The pilot's unseen-word score (unconditional surprisal of naturally unseen words, Witten-Bell) is not exp2's "
        "score (conditional cross-entropy on deliberately withheld words). The pilot's BPE advantage on unseen words did "
        "not appear in exp2's score (see G on withheld words).",
    ] + wh_facts
    task.sentence(key="strategy_hypothesis", section=6, report_sentence=S1, status="wrong", level="conclusion",
                  facts=abandoned + pilot_facts + outcome1 + outcome2 + outcome3 + pilot_vs_exp2, tables=[t],
                  sources=["experiment_1/results/primary_contrasts.csv", "experiment_2/results/contrasts.csv",
                           "experiment_3/results/decomposition.csv"])
    task.sentence(key="strategy_order23_bpe_better", section=6, report_sentence=S2, status="wrong", level="conclusion",
                  facts=["'BPE outperforms at orders 2 and 3' does not hold: the sign depends on model size, order, corpus "
                         "and word set."] + size_facts + order_facts + [
                         "The canonicality mechanism stated here was not established by the experiments as the cause of "
                         "a gap; see exp3's segmentation terms and G_all."] + seg_facts, tables=[t],
                  sources=["experiment_1/results/equal_V_gap.csv", "experiment_1/results/primary_contrasts.csv",
                           "experiment_3/results/decomposition.csv"])
    task.sentence(key="strategy_high_order_gap_vanishes", section=6, report_sentence=S3, status="wrong", level="conclusion",
                  facts=["At orders 3 and above the data do not show a gap that uniformly vanishes: several cells exclude zero, "
                         "with the sign depending on which words are scored (and some cells include zero)."] + order_facts + [
                      "This does not test orders above 6, and equal vocabulary is not equal model size."], tables=[t],
                  sources=["experiment_1/results/equal_V_gap.csv", "experiment_2/results/exploratory_equal_vocabulary.csv"])
    task.save()


if __name__ == "__main__":
    run()
