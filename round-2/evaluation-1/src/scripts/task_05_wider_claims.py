"""Task 5: claims wider than the evidence (vocabulary attribution; reversal with model size)."""
from common import *

E1, E3 = "experiment_1", "experiment_3"
DEC, MC = "results/decomposition.csv", "results/matched_curve.csv"
QS = ["G", "vocab_viterbi", "seg_viterbi", "vocab_longest", "seg_longest"]


def run():
    task = Task(5, "wider_claims")
    part_a(task)
    part_b(task)
    task.save()


def part_a(task):
    d = read_csv(3, DEC)
    d = d[(d.smoothing == "kn") & d.quantity.isin(QS)]
    d = d[(d.comparison == "matched_size") | (d.budget_or_V == 1200)]
    rows = []
    for r in d.itertuples():
        st = interval(json.loads(r.replicates).values())
        task.recomputed(f"exp3 {r.corpus} {r.comparison} {r.n}/{r.budget_or_V} {r.quantity}", st["mean"], r.mean)
        rows.append(dict(corpus=r.corpus, comparison=r.comparison, order=r.n, budget_or_V=r.budget_or_V,
                         quantity=r.quantity, mean=r.mean, ci95_lo=r.ci95_lo, ci95_hi=r.ci95_hi, p_holm=r.p_holm,
                         verdict=r.verdict, n_replicates=r.k,
                         status="exploratory" if r.exploratory else
                         "primary cell" if (r.comparison == "matched_size") else "secondary (equal V)"))
    t = pd.DataFrame(rows)
    t["quantity"] = pd.Categorical(t.quantity, QS, ordered=True)
    t = t.sort_values(["corpus", "comparison", "order", "budget_or_V", "quantity"])
    t["quantity"] = t.quantity.astype(str)
    task.table("t5a_decomposition", t, sources=[rel(3, DEC)],
               columns="smoothing=kn; quantity G, vocab_viterbi, seg_viterbi, vocab_longest, seg_longest: mean, ci95, "
                       "p_holm, verdict, k",
               note="vocabulary term = CE(BPE vocabulary, rule R) - CE(unigram vocabulary, rule R); segmentation-rule "
                    "term = G - vocabulary term. p_holm exists only for primary tests.")
    keys = ["corpus", "comparison", "order", "budget_or_V"]
    w = t.pivot_table(index=keys, columns="quantity", values="mean").dropna(subset=["G"])
    for c, comp, n, B, q, e in (("wikitext", "matched_size", 2, 20000, "vocab_viterbi", "+0.036"),
                                ("gutenberg", "matched_size", 2, 20000, "vocab_viterbi", "+0.080"),
                                ("wikitext", "matched_size", 2, 20000, "seg_viterbi", "-0.101"),
                                ("gutenberg", "matched_size", 2, 20000, "seg_viterbi", "-0.103"),
                                ("wikitext", "matched_size", 3, 200000, "vocab_viterbi", "-0.014"),
                                ("wikitext", "matched_size", 3, 200000, "seg_viterbi", "-0.020"),
                                ("wikitext", "matched_size", 3, 200000, "vocab_longest", "+0.0002"),
                                ("wikitext", "matched_size", 3, 200000, "seg_longest", "-0.034"),
                                ("wikitext", "equal_V", 2, 1200, "vocab_viterbi", "-0.141"),
                                ("gutenberg", "equal_V", 2, 1200, "vocab_viterbi", "-0.152")):
        task.value(experiment=E3, corpus=c, setting=f"{comp} order {n} / {B}", quantity=q,
                   value=float(w.loc[(c, comp, n, B), q]), expected=e, source_file=DEC, columns="mean")
    w = w.reset_index()
    cell_facts, yes = [], {"viterbi": [], "longest": []}
    both = []
    for r in w.itertuples():
        label = f"{r.corpus} {'equal V=' if r.comparison == 'equal_V' else 'matched S='}{r.budget_or_V} order {r.order}"
        ok = {}
        for rule in ("viterbi", "longest"):
            v, s = getattr(r, f"vocab_{rule}"), getattr(r, f"seg_{rule}")
            task.recomputed(f"{label} {rule} vocab+seg=G", v + s, r.G)
            ok[rule] = bool(np.sign(v) == np.sign(r.G) and abs(v) > abs(r.G - v))
            if ok[rule]:
                yes[rule].append(label)
        if all(ok.values()):
            both.append(label)
        cell_facts.append(f"{label}: G {r.G:+.4f}; vocabulary {r.vocab_viterbi:+.4f} / segmentation rule "
                          f"{r.seg_viterbi:+.4f} (Viterbi); vocabulary {r.vocab_longest:+.4f} / rule "
                          f"{r.seg_longest:+.4f} (longest match); vocabulary/G = {r.vocab_viterbi / r.G:.2f} (Viterbi).")
    for rule in yes:
        task.value(experiment=E3, corpus="both", setting="all tabulated cells",
                   quantity=f"cells where vocabulary term ({rule}) has the sign of G and is larger than the rule term",
                   value=f"{len(yes[rule])} of {len(w)}", source_file=DEC, columns="mean")
    s50 = w[(w.comparison == "matched_size") & (w.budget_or_V == 50000) & (w.order == 2)]
    ratios = [float(x) for x in (s50.vocab_viterbi / s50.G)] + [float(x) for x in (s50.vocab_longest / s50.G)]
    vit, lng = ratios[:2], ratios[2:]
    for q, v, e in (("smallest vocabulary/G ratio (Viterbi)", min(vit), "1.5"),
                    ("largest vocabulary/G ratio (Viterbi)", max(vit), "2.2"),
                    ("smallest vocabulary/G ratio (longest match)", min(lng), None),
                    ("largest vocabulary/G ratio (longest match)", max(lng), None)):
        task.value(experiment=E3, corpus="both", setting="order 2 / 50000", quantity=q, value=v, expected=e,
                   report="1.5 to 2.2" if e else "not reported", source_file=DEC, columns="mean")
    ratio_fact = (f"Holds under the main (Viterbi) rule: {min(vit):.2f} to {max(vit):.2f}; under the longest-match "
                  f"check the ratio is {min(lng):.2f} to {max(lng):.2f}")
    facts = ["Vocabulary term has the sign of G AND larger magnitude than the segmentation-rule term, under BOTH "
             "rules, only in: " + ("; ".join(both) or "no cell") + ".",
             "Under Viterbi: " + ("; ".join(yes["viterbi"]) or "no cell") + ". Under longest match: " +
             ("; ".join(yes["longest"]) or "no cell") + ".",
             f"The other cells among the {len(w)} tabulated do not support 'vocabulary, not the segmentation rule' under "
             "both rules. Gutenberg matched S=200,000 order 3 is not reached; matched-size cells exist only for "
             "orders 2 and 3."
             ] + cell_facts
    tables, sources = ["tables/t5a_decomposition.csv"], [rel(3, DEC)]
    for key, q, status, extra in (
            ("vocab_not_rule_50k", "<<The gap at 50,000 comes from vocabulary, not from the segmentation rule.>>",
             "confirmed", ["At matched S=50,000, order 2 the statement holds in both corpora and under both rules; it "
                           "is specific to that order and budget."]),
            ("vocab_ratio", "<<The vocabulary term accounts for 1.5 to 2.2 times the total gap because BPE's "
             "segmentation rule partially offsets it.>>", "confirmed",
             [ratio_fact, f"At S=50,000 order 2 the vocabulary/G ratio is {min(ratios[:2]):.2f} to {max(ratios[:2]):.2f} under "
              f"Viterbi (the quoted range) and {min(ratios[2:]):.2f} to {max(ratios[2:]):.2f} under longest match; over "
              f"both rules {min(ratios):.2f} to {max(ratios):.2f}.", "The ratio applies to that cell only. 'Offsets' follows from the additive definition "
              "(rule term = G - vocabulary term); 'because' adds no evidence."]),
            ("vocab_primarily_general", "<<comes primarily from its vocabulary, not from its segmentation rule.>>",
             "partly wrong", ["As a general statement about the tokenizer gap it holds only in the cells listed; it "
                              "fails at other budgets, orders and at equal vocabulary size."])):
        task.sentence(key=key, section=5, report_sentence=q, status=status, level="conclusion", facts=extra + facts,
                      tables=tables, sources=sources)


def part_b(task):
    d = read_csv(1, MC)
    d = d[d.smoother == "kn"].sort_values(["corpus", "ngram_order", "budget_stored_ngrams"]).copy()
    d = d.rename(columns={"n_replicates_attainable": "n"})
    h = stats.t.ppf(0.975, d.n.clip(lower=2) - 1) * d.sd_gap_bits / np.sqrt(d.n)
    d["ci95_lo"] = np.where(d.n >= 2, d.mean_gap_bits - h, np.nan)
    d["ci95_hi"] = np.where(d.n >= 2, d.mean_gap_bits + h, np.nan)
    d["status"] = "exploratory"
    full = d[["corpus", "ngram_order", "budget_stored_ngrams", "n", "mean_gap_bits", "sd_gap_bits", "ci95_lo",
              "ci95_hi", "status"]]
    task.table("t5b_matched_curve", full, sources=[rel(1, MC)],
               columns="smoother=kn: ngram_order, budget_stored_ngrams, n_replicates_attainable (n), mean_gap_bits, "
                       "sd_gap_bits; ci95 from sd and n")
    seg_rows, facts = [], []
    for c in CORPORA:
        for subset, label in ((1, "all points"), (5, "points with 5 replicates")):
            x = d[(d.corpus == c) & (d.ngram_order == 2) & (d.n >= subset) & d.mean_gap_bits.notna()]
            B = x.budget_stored_ngrams.to_numpy()
            m = x.mean_gap_bits.to_numpy()
            flips = [i for i in range(1, len(m)) if np.sign(m[i]) != np.sign(m[i - 1])]
            changes = [f"between {B[i-1]:,.0f} and {B[i]:,.0f}" for i in flips]
            bounds = [0] + flips + [len(m)]
            segs = []
            for a, b in zip(bounds[:-1], bounds[1:]):
                s = x.iloc[a:b]
                ex = s[(s.ci95_lo > 0) | (s.ci95_hi < 0)]
                seg_rows.append(dict(corpus=c, points=label, from_budget=B[a], to_budget=B[b - 1],
                                     sign="positive (unigram better)" if m[a] > 0 else "negative (BPE better)",
                                     n_points=len(s), n_points_interval_excludes_zero=len(ex),
                                     first_excluding=ex.budget_stored_ngrams.min(),
                                     last_excluding=ex.budget_stored_ngrams.max(), status="post hoc"))
                segs.append(f"{B[a]:,.0f}-{B[b-1]:,.0f} {'+' if m[a] > 0 else '-'} ({len(ex)} of {len(s)} points with "
                            "interval excluding zero)")
            e = {"gutenberg": "4", "wikitext": "1"}[c] if subset == 1 else None
            task.value(experiment=E1, corpus=c, setting=f"order 2, {label}", quantity="sign changes of mean gap",
                       value=len(flips), expected=e, tol=0 if e else None, source_file=MC,
                       columns="budget_stored_ngrams, mean_gap_bits")
            facts.append(f"{c}, order 2, {label} ({B.min():,.0f} to {B.max():,.0f}): {len(flips)} sign change(s) "
                         f"({'; '.join(changes) or 'none'}). Segments: " + "; ".join(segs) + ".")
            if c == "wikitext" and subset == 1 and len(flips) == 1:
                for q, v, e in (("last budget before the change", B[flips[0] - 1], "24000"),
                                ("first budget after the change", B[flips[0]], "32000")):
                    task.value(experiment=E1, corpus=c, setting="order 2, all points", quantity=q, value=float(v),
                               expected=e, tol=500, source_file=MC, columns="budget_stored_ngrams")
    task.table("t5b_order2_sign_segments", pd.DataFrame(seg_rows), sources=[rel(1, MC)],
               columns="runs of equal sign of mean_gap_bits along increasing budget, order 2, smoother=kn",
               intervals=False)
    for n in (1, 3):
        for c in CORPORA:
            x = d[(d.corpus == c) & (d.ngram_order == n) & d.mean_gap_bits.notna() & (d.n == 5)]
            m = x.mean_gap_bits.to_numpy()
            B = x.budget_stored_ngrams.to_numpy()
            ch = [f"between {B[i-1]:,.0f} and {B[i]:,.0f}" for i in range(1, len(m)) if np.sign(m[i]) != np.sign(m[i-1])]
            facts.append(f"{c}, order {n}, points with 5 replicates ({B.min():,.0f} to {B.max():,.0f}): means range "
                         f"{m.min():+.3f} to {m.max():+.3f}; sign changes: {'; '.join(ch) or 'none'}.")

    pc = read_csv(1, "results/primary_contrasts.csv")
    pc = pc[pc.smoother == "kn"].set_index(["corpus", "contrast"])
    at50 = [pc.loc[(c, "fixed_n2_B50000")] for c in CORPORA]
    w3 = pc.loc[("wikitext", "fixed_n3_B200000")]
    dd = read_csv(3, DEC)
    dd = dd[(dd.smoothing == "kn") & (dd.quantity == "G") & (dd.comparison == "matched_size")]
    e3 = {(r.corpus, r.n, r.budget_or_V): r.mean for r in dd.itertuples()}
    pcsv = "results/primary_contrasts.csv"
    for exp, corpus, setting, q, v, e, rep, source, cols in (
            (E1, "wikitext", "order 2 / 50000", "order-2 gap at 50k", at50[0].mean_gap_bits, "0.145",
             "0.145 to 0.175", pcsv, "mean_gap_bits"),
            (E1, "gutenberg", "order 2 / 50000", "order-2 gap at 50k", at50[1].mean_gap_bits, None,
             "0.145 to 0.175", pcsv, "mean_gap_bits"),
            (E3, "gutenberg", "order 2 / 50000", "order-2 gap at 50k", e3[("gutenberg", 2, 50000)], "0.175",
             "0.145 to 0.175", DEC, "mean"),
            (E1, "wikitext", "order 3 / 200000", "BPE lead order 3 at 200k", -w3.mean_gap_bits, "0.035",
             "about 0.035", pcsv, "mean_gap_bits")):
        task.value(experiment=exp, corpus=corpus, setting=setting, quantity=q, value=float(v), expected=e, report=rep,
                   source_file=source, columns=cols)
    base = [f"Order 2 at S=50,000: unigram better by {at50[0].mean_gap_bits:.3f} bits (WikiText) and "
            f"{at50[1].mean_gap_bits:.3f} (Gutenberg).",
            f"Order 3 at S=200,000: BPE better by {-w3.mean_gap_bits:.3f} bits on WikiText only; Gutenberg is not "
            "evaluable at order 3 / 200,000.",
            f"Experiment 3 (its own matching) gives order 2 at 50,000: {e3[('wikitext', 2, 50000)]:.3f} (WikiText), "
            f"{e3[('gutenberg', 2, 50000)]:.3f} (Gutenberg), and order 3 at 200,000 on WikiText "
            f"{e3[('wikitext', 3, 200000)]:+.3f}; the upper end 0.175 and 'about 0.035' match experiment 3 to "
            "rounding better than experiment 1.",
            "These are different n-gram orders, so the pair does not show a reversal with model size alone."]
    wx = d[(d.corpus == "wikitext") & (d.ngram_order == 2) & d.mean_gap_bits.notna()]
    same = [f"Same-order statement: on WikiText at order 2 the gap changes sign once, BPE better at small sizes and "
            f"unigram better from about {wx[wx.mean_gap_bits > 0].budget_stored_ngrams.min():,.0f} stored n-grams on "
            "(the direction is unigram better at LARGER size, opposite to the report's pair).",
            "On Gutenberg at order 2 the mean changes sign several times, so there is no single reversal point."]
    tables = ["tables/t5b_matched_curve.csv", "tables/t5b_order2_sign_segments.csv"]
    sources = [rel(1, MC), rel(1, "results/primary_contrasts.csv"), rel(3, DEC)]
    for key, q, status, level, extra in (
            ("reversal_with_size", "<<The gap reverses sign with model size.>>", "partly wrong", "conclusion", same),
            ("reversal_50k_value", "<<At 50,000 stored n-grams and order 2, the unigram tokenizer is better by 0.145 "
             "to 0.175 bits per word.>>", "confirmed", "value",
             [f"Exact values {at50[0].mean_gap_bits:.4f} (WikiText) and {at50[1].mean_gap_bits:.4f} (Gutenberg)."]),
            ("reversal_200k_value", "<<At 200,000 stored n-grams and order 3, BPE is better by about 0.035 bits.>>",
             "partly wrong", "value", ["The value is right for WikiText; it must be restricted to WikiText."])):
        task.sentence(key=key, section=5, report_sentence=q, status=status, level=level,
                      facts=extra + base + facts, tables=tables, sources=sources)


if __name__ == "__main__":
    run()
