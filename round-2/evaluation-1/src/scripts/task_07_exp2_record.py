"""Task 7: record experiment 2 (withheld words). Reads stored per-replicate values only."""
from __future__ import annotations

import math

import pandas as pd

from common import CORPORA, Task, interval, read_csv, read_json, src

R = [f"r{i}" for i in range(5)]
PRIMARY_IDS = ["G_H_order2_20k", "G_H_order2_50k", "G_H_order3_200k", "G_H_best_20k", "G_H_best_50k",
               "G_H_best_200k", "I_order2_20k", "I_order2_50k", "I_order3_200k"]
SCORE = ("CE(E) = - sum_{w in E} f(w) log2 Q_a(w); f(w) = y(w) / sum_{v in E} y(v); "
         "Q_a(w) = P(w)^a / sum_{v in E} P(v)^a; y(w) = count of w in train+dev+test documents; P = the piece n-gram "
         "model's word probability (trained without the withheld types); one exponent a in [0,5] (extended to [0,10] "
         "if at the upper end) minimises CE on the development half: withheld development-half types for E = withheld "
         "test half (H), the matched sets' own development halves for Hm and Im. G = CE(BPE) - CE(unigram); "
         "I = G(Hm) - G(Im). Matched pairs: same floor(log2 y) bin, word length equal or else within one letter, "
         "without replacement.")


def run() -> None:
    task = Task(7, "exp2_record")
    c = read_csv(2, "results/contrasts.csv")

    def row(variant, corpus, contrast):
        q = c[(c.variant == variant) & (c.corpus == corpus) & (c.contrast == contrast)]
        assert len(q) == 1, (variant, corpus, contrast, len(q))
        return q.iloc[0]

    def checked(variant, corpus, contrast):
        x = row(variant, corpus, contrast)
        s = interval([x[k] for k in R])
        if s["n"] == 5:
            for k, col in (("mean", "mean"), ("ci95_lo", "ci95_lo"), ("ci95_hi", "ci95_hi")):
                task.recomputed(f"exp2 {variant} {corpus} {contrast} {k}", s[k], x[col])
        return x, s

    def val(corpus, setting, quantity, value, expected=None, source="results/contrasts.csv", cols="r0..r4, mean", **kw):
        task.value(experiment="exp2", corpus=corpus, setting=setting, quantity=quantity, value=value,
                   expected=expected, source_file=f"experiment_2/{source}", columns=cols, **kw)

    facts: list[str] = []
    # (a) pre-registered family
    rows = []
    for corpus in CORPORA:
        for cid in PRIMARY_IDS:
            x, s = checked("primary", corpus, cid)
            ok = s["n"] == 5
            verdict = x.verdict if ok else "not evaluable"
            if cid.startswith("I_") and verdict == "BPE better":
                verdict = "significantly negative"
            elif cid.startswith("I_") and verdict == "unigram tokenizer better":
                verdict = "significantly positive"
            rows.append((corpus, cid, "pre-registered", s["mean"], s["ci95_lo"], s["ci95_hi"], x.p_holm, verdict, s["n"]))
            val(corpus, cid, "mean", s["mean"] if ok else "not evaluable",
                expected="+0.060" if (corpus, cid) == ("gutenberg", "G_H_best_200k") else None)
            if ok:
                val(corpus, cid, "Holm p", float(x.p_holm), cols="p_holm",
                    expected=".019" if (corpus, cid) == ("gutenberg", "G_H_best_200k") else None)
            if (corpus, cid) == ("gutenberg", "G_H_best_200k"):
                val(corpus, cid, "ci95 lo", s["ci95_lo"], "0.036")
                val(corpus, cid, "ci95 hi", s["ci95_hi"], "0.083")
            facts.append(f"{corpus} {cid}: " + (f"{s['mean']:+.4f} [{s['ci95_lo']:+.4f}, {s['ci95_hi']:+.4f}], Holm p "
                                                f"{x.p_holm:.3g}, {verdict}." if ok else "not evaluable."))
    a = pd.DataFrame(rows, columns=["corpus", "contrast", "status", "mean", "ci95_lo", "ci95_hi", "holm_p", "verdict", "n"])
    ta = task.table("task07a_preregistered", a, sources=["experiment_2/results/contrasts.csv"], columns=", ".join(a.columns),
                    note="variant primary; Holm over 9 per corpus; I verdicts relabelled significantly negative/positive")

    # (b) bands
    b = read_csv(2, "results/secondary_bands.csv")
    src(2, "secondary.py")
    bb = b[b.setting == "order2_50k"].copy()
    bb.insert(0, "status", "descriptive secondary")
    for corpus, exp in (("wikitext", "-0.160"), ("gutenberg", "-0.127")):
        x = bb[(bb.corpus == corpus) & (bb.band == "100+") & (bb.metric == "I_part")].iloc[0]
        m = interval([x[k] for k in R])["mean"]
        val(corpus, "order2_50k band 100+", "I_part", m, exp, "results/secondary_bands.csv")
        total = bb[(bb.corpus == corpus) & (bb.metric == "I_part")]["mean"].sum()
        task.recomputed(f"{corpus} I = sum of band parts", total, row("primary", corpus, "I_order2_50k")["mean"])
        others = bb[(bb.corpus == corpus) & (bb.metric == "I_part") & (bb.band != "100+")]
        facts.append(f"{corpus}, order 2 / 50k: types seen 100+ times (count in all splits) contribute {m:+.4f} to I = "
                     f"{total:+.4f}; the other bands contribute between {others['mean'].min():+.4f} and "
                     f"{others['mean'].max():+.4f}.")
    g100 = float(bb[(bb.corpus == "gutenberg") & (bb.band == "100+") & (bb.metric == "I_part")]["mean"].iloc[0])
    if "-0.127" in src(2, "README.md").read_text() and f"{g100:.3f}" != "-0.127":
        task.disagreements.append(f"experiment_2 README states -0.127 for the Gutenberg 100+ band part of I at order "
                                  f"2/50k; results/secondary_bands.csv gives {g100:.5f} (rounds to {g100:.3f})")
    tb = task.table("task07b_frequency_bands", bb, sources=["experiment_2/results/secondary_bands.csv"],
                    columns="band = count bin of y (all splits); G_part/I_part = the band's additive contribution to G(H) "
                            "and I; token_share_H = share of withheld tokens; gap_Hm_part/gap_Im_part = parts of G on matched sets")

    # (c) robustness of I at order 2 / 50k
    sens = read_csv(2, "results/secondary_sensitivity.csv")
    exp_c = {"primary": (None, None), "witten_bell": ("-0.127", "-0.070"), "y_devtest": ("-0.072", "-0.029"),
             "doc_count": ("-0.101", "-0.096"), "retuned discounts": ("-0.140", "-0.094"), "type_weighted": (None, None)}
    rows = []
    for variant, exps in exp_c.items():
        for corpus, exp in zip(CORPORA, exps):
            if variant == "retuned discounts":
                x = sens[(sens.corpus == corpus) & (sens.setting == "order2_50k") & (sens.metric == "I_retuned")].iloc[0]
                s = interval([x[k] for k in R])
                p, ph = math.nan, math.nan
                source = "results/secondary_sensitivity.csv"
            else:
                x, s = checked(variant, corpus, "I_order2_50k")
                p, ph = x.p_raw, x.p_holm
                source = "results/contrasts.csv"
            excl = bool(s["ci95_lo"] > 0 or s["ci95_hi"] < 0)
            holm_sig = None if math.isnan(ph) else bool(ph < 0.05)
            rows.append((corpus, variant, "pre-registered" if variant == "primary" else "sensitivity", s["mean"],
                         s["ci95_lo"], s["ci95_hi"], p, ph, excl, "no Holm p stored" if holm_sig is None else holm_sig))
            val(corpus, f"I order2_50k {variant}", "mean", s["mean"], exp, source)
            facts.append(f"{corpus}, I at order 2 / 50k, {variant}: {s['mean']:+.4f} [{s['ci95_lo']:+.4f}, "
                         f"{s['ci95_hi']:+.4f}], 95% interval {'excludes' if excl else 'INCLUDES'} zero"
                         + ("" if math.isnan(ph) else f", Holm p {ph:.3g} ({'significant' if holm_sig else 'NOT significant'})")
                         + ".")
    cc = pd.DataFrame(rows, columns=["corpus", "variant", "status", "I", "ci95_lo", "ci95_hi", "p_raw", "holm_p",
                                     "ci95_excludes_zero", "holm_below_0.05"])
    tc = task.table("task07c_interaction_robustness", cc, sources=["experiment_2/results/contrasts.csv",
                    "experiment_2/results/secondary_sensitivity.csv"], columns=", ".join(cc.columns),
                    note="Holm p is within that variant's 9-contrast family; re-tuned discounts have intervals only")

    # (d) score definition
    for f in ("scoring.py", "README.md", "core.py", "make_sets.py"):
        src(2, f)
    mk = src(2, "make_sets.py").read_text()
    okm = "buckets[(floor_log2(int(y[i])), len(w))]" in mk and "assert abs(len(p) - len(w)) <= 1" in mk
    okf = 'FIT = {"H": ("W_dev", "a_W"), "Hm": ("Hm_dev", "a_Wm"), "Im": ("Im_dev", "a_I")}' in src(2, "core.py").read_text()
    val("both", "matching rule", "log2 frequency bin and length within one letter (verified in code)",
        "yes" if okm else "no", "yes", "make_sets.py", "code")
    val("both", "exponent fit", "separate development-half fit for H, Hm, Im", "yes" if okf else "no", None, "core.py", "FIT")
    task.extra["score_definition"] = SCORE
    facts.append("Score definition: " + SCORE)
    facts.append("The frequency target y is the count over train, development and test documents together, not the test "
                 "count alone (the y_devtest variant drops the training documents from y).")

    # (e) segmentation overlap and suffix boundaries
    o = read_csv(2, "results/secondary_tokenizer_overlap.csv")
    for corpus, exp in zip(CORPORA, ("0.24", "0.21")):
        for s, ex in (("H", exp), ("Im", None)):
            x = o[(o.corpus == corpus) & (o.set == s) & (o.metric == "share_identical_types")].iloc[0]
            m = interval([x[k] for k in R])["mean"]
            val(corpus, f"order2_50k set {s}", "share_identical_types", m, ex, "results/secondary_tokenizer_overlap.csv")
            facts.append(f"{corpus}: share of {'withheld' if s == 'H' else 'matched in-training'} word types segmented "
                         f"identically by the two tokenizers (vocabulary nearest 50k n-grams): {m:.3f}.")
    oo = o.copy()
    oo.insert(0, "status", "descriptive secondary")
    te = task.table("task07e_segmentation_overlap", oo, sources=["experiment_2/results/secondary_tokenizer_overlap.csv"],
                    columns="set H = withheld test half, Im = matched in-training; share_identical_types = share of types "
                            "with identical piece sequences")
    mb = read_csv(2, "results/secondary_morph_boundaries.csv")
    src(2, "morph.py")
    mm = mb[mb.setting == "order2_50k"].copy()
    mm.insert(0, "status", "descriptive secondary")
    te2 = task.table("task07e_suffix_boundaries", mm, sources=["experiment_2/results/secondary_morph_boundaries.csv"],
                     columns="population: withheld types whose MorphyNet base stayed in training and that have a suffix; "
                             "boundary_rate = share of types with a piece boundary right before the suffix; case = which "
                             "tokenizer marks it; mean_delta = mean log2Q_unigram - log2Q_bpe per type (positive = "
                             "unigram gives more probability)")
    for corpus in CORPORA:
        def g(case, metric):
            return float(mm[(mm.corpus == corpus) & (mm.case == case) & (mm.metric == metric)]["mean"].iloc[0])
        vals = (g("all", "boundary_rate_unigram"), g("all", "boundary_rate_bpe"), g("bpe_only", "mean_delta"),
                g("unigram_only", "mean_delta"))
        for q, v in zip(("boundary_rate_unigram", "boundary_rate_bpe", "mean_delta bpe_only", "mean_delta unigram_only"), vals):
            val(corpus, "order2_50k suffix", q, v, None, "results/secondary_morph_boundaries.csv", "mean")
        facts.append(f"{corpus}: unigram marks the suffix boundary in {vals[0]:.0%} of those types, BPE in {vals[1]:.0%}; "
                     f"mean log2 probability difference unigram minus BPE is {vals[2]:+.3f} where only BPE marks it and "
                     f"{vals[3]:+.3f} where only unigram marks it (no causal claim).")

    # (f) post hoc equal vocabulary
    ev = read_csv(2, "results/exploratory_equal_vocabulary.csv")
    for x in ev.to_dict("records"):
        s = interval([x[k] for k in R])
        if s["n"] == 5:
            task.recomputed(f"exp2 equalV {x['corpus']} n{x['order']} V{x['V']}", s["mean"], x["mean"])
    keep = ["status", "corpus", "order", "V", "stored_ngrams_bpe", "stored_ngrams_unigram", "mean", "ci95_lo", "ci95_hi", "n"]
    tf = task.table("task07f_equal_vocabulary", ev[keep], sources=["experiment_2/results/exploratory_equal_vocabulary.csv"],
                    columns=", ".join(keep) + " (mean = G on withheld words)", note="post hoc exploratory")

    # (g) character model
    rows = []
    for corpus in CORPORA:
        for B in ("20k", "50k", "200k"):
            for q in ("CE_H_char", "CE_H_bpe_minus_char", "CE_H_unigram_minus_char"):
                x, s = checked("components", corpus, f"{q}_best_{B}")
                rows.append((corpus, B, q, "secondary component", s["mean"], s["ci95_lo"], s["ci95_hi"]))
                val(corpus, f"best_{B}", q, s["mean"])
                if "minus" in q:
                    facts.append(f"{corpus}, best model within {B}, withheld words, {q.split('_')[2]} minus character "
                                 f"model: {s['mean']:+.4f} [{s['ci95_lo']:+.4f}, {s['ci95_hi']:+.4f}].")
    gg = pd.DataFrame(rows, columns=["corpus", "budget", "quantity", "status", "mean", "ci95_lo", "ci95_hi"])
    tg = task.table("task07g_character_model", gg, sources=["experiment_2/results/contrasts.csv"], columns=", ".join(gg.columns),
                    note="variant components; negative difference = subword model has lower cross-entropy than the character model")

    # (h) placebo tests
    au = read_json(2, "results/audit_headline.json")["C"]
    src(2, "results/audit_headline.txt")
    src(2, "results/audit_headline.py")
    rows = []
    for key, d in au.items():
        if not isinstance(d, dict):
            continue
        corpus, rest = key.split("_", 1)
        kind = "swap withheld label within pairs" if rest.endswith("pairswap") else "swap tokenizer label word by word"
        contrast = rest.rsplit("_", 1)[0]
        rows.append((corpus, contrast, kind, "audit (not pre-registered)", d["share_raw_p<0.05"], d["share_p<0.05/9"],
                     d["share_|mean|>=observed"], d["observed_mean"], d["max_|mean|_placebo"]))
        val(corpus, f"{contrast} {kind}", "share of placebo draws with raw p<0.05", d["share_raw_p<0.05"], None,
            "results/audit_headline.json", "C")
        facts.append(f"Placebo ({kind}), {corpus} {contrast}: raw p<0.05 in {d['share_raw_p<0.05']:.1%} of draws, "
                     f"p<0.05/9 in {d['share_p<0.05/9']:.1%}, |mean| >= observed ({d['observed_mean']:+.4f}) in "
                     f"{d['share_|mean|>=observed']:.1%}.")
    hh = pd.DataFrame(rows, columns=["corpus", "contrast", "test", "status", "share_p<0.05", "share_p<0.05/9",
                                     "share_abs_mean_ge_observed", "observed_mean", "max_abs_placebo_mean"])
    th = task.table("task07h_placebo", hh, sources=["experiment_2/results/audit_headline.json"], columns=", ".join(hh.columns),
                    intervals=False, note="rates as stored; 500 draws each according to the experiment README")

    task.sentence(key="exp2_missing_record", section=8, report_sentence=None, status="missing content", level="finding",
                  facts=facts, tables=[ta, tb, tc, te, te2, tf, tg, th],
                  sources=["experiment_2/results/contrasts.csv", "experiment_2/results/secondary_bands.csv",
                           "experiment_2/results/secondary_sensitivity.csv", "experiment_2/results/audit_headline.json"])
    task.save()


if __name__ == "__main__":
    run()
