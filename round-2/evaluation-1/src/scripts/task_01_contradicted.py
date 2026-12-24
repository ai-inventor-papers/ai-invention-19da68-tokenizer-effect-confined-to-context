"""Task 1: report statements that the experiments' own numbers contradict."""
from common import *

E1, E2, E3 = "experiment_1", "experiment_2", "experiment_3"
PC = "results/primary_contrasts.csv"
RC = [f"r{i}" for i in REPS]
R_TRACKS = "I tracks the sign of the same-order gap"
R_WITHIN = "within 0.03 bits"
R_SMALL = "BPE ahead by 0.5-1.0 bits (0.6-1.0 bits in a second sentence)"
R_IDENT = "nearly identical vocabularies"
R_V100 = "frozen prediction of a detectable gap at V=100 failed"


def run():
    task = Task(1, "contradicted_statements")
    pc = read_csv(1, PC)
    pc = pc[pc.smoother == "kn"]
    part_a(task, pc)
    part_b(task, pc)
    part_c(task, pc)
    part_d(task)
    task.save()


def pick(pc, corpus, contrast):
    return pc[(pc.corpus == corpus) & (pc.contrast == contrast)].iloc[0]


def check_e1(task, row):
    """Recompute an experiment 1 contrast from its per-replicate gaps."""
    s = interval([row[f"gap_bits_rep{r}"] for r in REPS])
    for k, col in (("mean", "mean_gap_bits"), ("ci95_lo", "ci95_low"), ("ci95_hi", "ci95_high")):
        task.recomputed(f"exp1 {row.corpus} {row.contrast} {k}", s[k], row[col])
    return s


def part_a(task, pc):
    d = read_csv(2, "results/contrasts.csv")
    exp = {("wikitext", "o2"): {"same": "+0.145", "I": "-0.130", "Im": "+0.124"},
           ("gutenberg", "o2"): {"same": "+0.174", "I": "-0.085"},
           ("wikitext", "o3"): {"same": "-0.037", "I": "+0.096", "Im": "-0.024"}}
    settings = {"o2": ("order2_50k", "fixed_n2_B50000"), "o3": ("order3_200k", "fixed_n3_B200000")}
    rows = []
    for c in CORPORA:
        for tag, (s2, s1) in settings.items():
            e = exp.get((c, tag), {})
            r1 = pick(pc, c, s1)
            check_e1(task, r1)

            def add(label, experiment, mean, lo, hi, n, verdict, key, source, cols):
                rows.append(dict(corpus=c, setting=s2, quantity=label, experiment=experiment, mean_bits=mean,
                                 ci95_lo=lo, ci95_hi=hi, n_replicates=n, verdict=verdict, status="from stored results"))
                task.value(experiment=experiment, corpus=c, setting=s2, quantity=label,
                           value=mean if mean == mean else "not evaluable", expected=e.get(key),
                           source_file=source, columns=cols,
                           report=R_TRACKS if key in ("same", "I") else "not reported")

            ok = r1.n_replicates == 5
            add("same-order gap (test tokens)", E1, r1.mean_gap_bits, r1.ci95_low, r1.ci95_high,
                int(r1.n_replicates), r1.verdict, "same", PC, "mean_gap_bits, ci95_low, ci95_high")
            per = {}
            for variant, q, label, key in (
                    ("components", f"G_Im_{s2}", "gap on matched in-training words (G_Im)", "Im"),
                    ("components", f"G_Hm_{s2}", "gap on withheld words with a matched partner (G_Hm)", "Hm"),
                    ("primary", f"G_H_{s2}", "gap on all withheld words (G_H)", "H"),
                    ("primary", f"I_{s2}", "interaction I = G_Hm - G_Im", "I")):
                row = d[(d.variant == variant) & (d.corpus == c) & (d.contrast == q)].iloc[0]
                per[key] = row[RC].to_numpy(float)
                st = interval(per[key])
                if st["n"] >= 2:
                    for k in ("mean", "ci95_lo", "ci95_hi"):
                        task.recomputed(f"exp2 {c} {q} {k}", st[k], row[k])
                verdict = row.verdict if isinstance(row.verdict, str) else ""
                if key == "I":
                    verdict = {"BPE better": "significantly negative",
                               "unigram tokenizer better": "significantly positive"}.get(verdict, verdict)
                add(label, E2, row["mean"], row.ci95_lo, row.ci95_hi, int(row.n), verdict, key,
                    "results/contrasts.csv", "r0..r4, mean, ci95_lo, ci95_hi")
            if per["I"][~np.isnan(per["I"])].size:
                diff = np.nanmax(np.abs(per["I"] - (per["Hm"] - per["Im"])))
                task.value(experiment=E2, corpus=c, setting=s2, quantity="max |I - (G_Hm - G_Im)| over replicates",
                           value=float(diff), expected="0", tol=1e-9, source_file="results/contrasts.csv",
                           columns="r0..r4")
    task.table("t1a_unseen_interaction", pd.DataFrame(rows),
               sources=[rel(1, PC), rel(2, "results/contrasts.csv")],
               columns="mean_gap_bits/ci95_low/ci95_high (exp1); r0..r4/mean/ci95_lo/ci95_hi/verdict (exp2)",
               note="Gutenberg order 3 at 200k is not evaluable in experiment 2. Verdicts on I rows are relabelled "
                    "as significantly negative/positive. Experiments 1 and 2 use different scoring targets.")
    t = pd.DataFrame(rows).set_index(["corpus", "setting", "quantity"])

    def f(c, s, q):
        r = t.loc[(c, s, q)]
        return f"{r.mean_bits:+.3f} [{r.ci95_lo:+.3f}, {r.ci95_hi:+.3f}]"

    S, IM, HM, H, I = ("same-order gap (test tokens)", "gap on matched in-training words (G_Im)",
                       "gap on withheld words with a matched partner (G_Hm)", "gap on all withheld words (G_H)",
                       "interaction I = G_Hm - G_Im")
    facts = [f"{c}, order 2 / 50,000: I = {f(c,'order2_50k',I)}; same-order gap (experiment 1) = "
             f"{f(c,'order2_50k',S)}; gap on matched in-training words = {f(c,'order2_50k',IM)}; on withheld matched "
             f"words = {f(c,'order2_50k',HM)}; on all withheld words = {f(c,'order2_50k',H)}." for c in CORPORA]
    facts += [f"wikitext, order 3 / 200,000: I = {f('wikitext','order3_200k',I)}; same-order gap = "
              f"{f('wikitext','order3_200k',S)}; matched in-training = {f('wikitext','order3_200k',IM)}; withheld "
              f"matched = {f('wikitext','order3_200k',HM)}; all withheld = {f('wikitext','order3_200k',H)}.",
              "The sign of I is the OPPOSITE of the sign of the same-order gap in all three evaluable cells; it does "
              "not track it.",
              "Order 2 / 50,000: I is negative because the unigram advantage seen on in-training words is absent on "
              "withheld words (gap on withheld words near zero, intervals include zero). It is NOT evidence that BPE "
              "predicts unseen words better.",
              "Order 3 / 200,000 (WikiText): the pattern is different. The unigram tokenizer is better on withheld "
              "words (gap significantly above zero) and BPE is slightly better on matched in-training words, so the "
              "'absent on withheld words' explanation applies to order 2 only.",
              "Gutenberg order 3 / 200,000 is not evaluable in experiment 2, so no claim about I there."]
    task.sentence(key="unseen_interaction_tracks_gap", section=1, status="wrong", level="conclusion",
                  report_sentence="<<The unseen-word interaction I is negative at order 2 / 50,000 (BPE gains more on "
                                  "unseen words), and positive at order 3 / 200,000 (unigram gains more on unseen "
                                  "words), tracking the sign of the same-order gap.>>",
                  facts=facts, tables=["tables/t1a_unseen_interaction.csv"],
                  sources=[rel(1, PC), rel(2, "results/contrasts.csv")])


def part_b(task, pc):
    d = read_csv(3, "results/decomposition.csv")
    rows = []
    for c in CORPORA:
        for contrast, label, expd in (("fixed_n3_B200000", "order 3 at 200k", {"wikitext": "-0.037"}),
                                      ("best_B200000", "best model within 200k",
                                       {"wikitext": "+0.026", "gutenberg": "-0.007"})):
            r = pick(pc, c, contrast)
            check_e1(task, r)
            rows.append(dict(corpus=c, comparison=label, experiment=E1, mean_bits=r.mean_gap_bits,
                             ci95_lo=r.ci95_low, ci95_hi=r.ci95_high, n_replicates=int(r.n_replicates),
                             verdict=r.verdict))
            task.value(experiment=E1, corpus=c, setting=label, quantity="G",
                       value=r.mean_gap_bits if r.n_replicates else "not evaluable", expected=expd.get(c),
                       source_file=PC, columns="mean_gap_bits", report=R_WITHIN)
        x = d[(d.corpus == c) & (d.comparison == "matched_size") & (d.n == 3) & (d.budget_or_V == 200000)
              & (d.quantity == "G") & (d.smoothing == "kn")]
        if len(x):
            x = x.iloc[0]
            rows.append(dict(corpus=c, comparison="order 3 at 200k", experiment=E3, mean_bits=x["mean"],
                             ci95_lo=x.ci95_lo, ci95_hi=x.ci95_hi, n_replicates=int(x.k), verdict=x.verdict))
        task.value(experiment=E3, corpus=c, setting="order 3 at 200k", quantity="G",
                   value=x["mean"] if len(x) else "not reached", expected="-0.034" if c == "wikitext" else None,
                   source_file="results/decomposition.csv", columns="mean (matched_size, G, kn)",
                   report=R_WITHIN if c == "wikitext" else "not reported")
    t = pd.DataFrame(rows)
    t["abs_mean_within_0.03"] = np.where(t.mean_bits.isna(), "not evaluable",
                                         np.where(t.mean_bits.abs() <= 0.03, "yes", "no"))
    t["status"] = "from stored results"
    task.table("t1b_gap_at_200k", t, sources=[rel(1, PC), rel(3, "results/decomposition.csv")],
               columns="contrast/mean_gap_bits/ci95 (exp1); comparison=matched_size, n=3, budget_or_V=200000, "
                       "quantity=G, smoothing=kn (exp3)")
    facts = [f"{r.corpus}, {r.comparison} ({r.experiment}): gap {r.mean_bits:+.4f} [{r.ci95_lo:+.4f}, "
             f"{r.ci95_hi:+.4f}], n={r.n_replicates}." if r.n_replicates >= 2 else
             f"{r.corpus}, {r.comparison} ({r.experiment}): not evaluable (n={r.n_replicates})."
             for r in t.itertuples()]
    facts += ["'Within 0.03 bits' holds for the best-model-within-200k comparison in both corpora.",
              "It does not hold for order 3 at 200k on WikiText, where BPE is better by more than 0.03 bits in both "
              "experiment 1 and experiment 3; order 3 at 200k is not evaluable on Gutenberg."]
    task.sentence(key="within_003_at_200k", section=1, status="partly wrong", level="finding",
                  report_sentence="<<At 200,000 stored n-grams the two tokenizers are within 0.03 bits of each "
                                  "other.>>", facts=facts, tables=["tables/t1b_gap_at_200k.csv"],
                  sources=[rel(1, PC), rel(3, "results/decomposition.csv")])


def part_c(task, pc):
    expd = {("gutenberg", 50000): "-0.451"}
    rows, sel = [], []
    for c in CORPORA:
        for B in (20000, 50000, 200000):
            r = pick(pc, c, f"best_B{B}")
            check_e1(task, r)
            rows.append(dict(corpus=c, budget=B, mean_gap_bits=r.mean_gap_bits, ci95_lo=r.ci95_low,
                             ci95_hi=r.ci95_high, n_replicates=int(r.n_replicates), verdict=r.verdict,
                             status="from stored results"))
            task.value(experiment=E1, corpus=c, setting=f"best within {B}", quantity="G", value=r.mean_gap_bits,
                       expected=expd.get((c, B)), source_file=PC, columns="mean_gap_bits",
                       report=R_SMALL if B < 200000 else "not reported")
            for tok in ("bpe", "unigram"):
                for rep in REPS:
                    s = r[f"selected_{tok}_rep{rep}"]
                    if not isinstance(s, str):
                        continue
                    for part in s.split("+"):
                        V, n, w = part.split(":")
                        sel.append(dict(corpus=c, budget=B, tokenizer=tok, replicate=rep, vocab_size=int(V[1:]),
                                        order=int(n[1:]), weight=float(w[1:]), selected=s))
    t = pd.DataFrame(rows)
    sel = pd.DataFrame(sel)
    small = -t[t.budget < 200000].mean_gap_bits
    task.value(experiment=E1, corpus="both", setting="best within 20k and 50k", quantity="smallest BPE lead",
               value=float(small.min()), expected="0.45", source_file=PC, columns="mean_gap_bits", report=R_SMALL)
    task.value(experiment=E1, corpus="both", setting="best within 20k and 50k", quantity="largest BPE lead",
               value=float(small.max()), expected="1.01", source_file=PC, columns="mean_gap_bits", report=R_SMALL)
    task.table("t1c_best_within_budget", t, sources=[rel(1, PC)], columns="best_B* contrasts, smoother=kn")
    agg = (sel.groupby(["corpus", "budget", "tokenizer", "selected"], sort=True).replicate
           .agg(lambda x: " ".join(map(str, sorted(set(x))))).reset_index().rename(columns={"replicate": "replicates"}))
    agg["status"] = "post hoc"
    task.table("t1c_selected_models", agg, sources=[rel(1, PC)],
               columns="selected_bpe_rep0..4, selected_unigram_rep0..4 (V<size>:n<order>:w<weight>)", intervals=False)
    summ = []
    for (c, B, tok), g in sel.groupby(["corpus", "budget", "tokenizer"]):
        summ.append(f"{c}, budget {B}, {tok}: orders selected {sorted(g.order.unique().tolist())}, vocabulary "
                    f"sizes {sorted(g.vocab_size.unique().tolist())} ({g.replicate.nunique()} replicates).")
    small_sel = sel[sel.budget < 200000]
    all_o1 = bool((small_sel.order == 1).all())
    share = small_sel[small_sel.order == 1].weight.sum() / small_sel.weight.sum()
    task.value(experiment=E1, corpus="both", setting="best within 20k and 50k",
               quantity="weighted share of selected models that are order 1", value=float(share),
               source_file=PC, columns="selected_*")
    facts = [f"{r.corpus}, best model within {r.budget}: gap {r.mean_gap_bits:+.3f} [{r.ci95_lo:+.3f}, "
             f"{r.ci95_hi:+.3f}], {r.verdict}." for r in t.itertuples()]
    facts += summ
    bpe_o1 = bool((small_sel[small_sel.tokenizer == "bpe"].order == 1).all())
    other = small_sel[small_sel.order != 1][["corpus", "budget", "tokenizer", "order", "vocab_size"]].drop_duplicates()
    task.value(experiment=E1, corpus="both", setting="best within 20k and 50k", quantity="every BPE selection is order 1",
               value="yes" if bpe_o1 else "no", source_file=PC, columns="selected_bpe_rep0..4")
    facts += [f"At 20k and 50k the BPE lead ranges from {small.min():.3f} to {small.max():.3f} bits.",
              ("All models selected at 20k and 50k by both tokenizers are order-1 models." if all_o1 else
               f"Every BPE model selected at 20k and 50k is order 1: {'yes' if bpe_o1 else 'no'}. Unigram selections that "
               "are not order 1: " + "; ".join(f"{r.corpus} {r.budget}: order {r.order}, V={r.vocab_size}"
                                               for r in other.itertuples()) + "."),
              "Where both tokenizers select order 1 they select the same vocabulary size, so the unigram model does not "
              "have a larger set of pieces.",
              "Delete the causal clause: nothing in these experiments tests why BPE leads (no intervention on "
              "frequent-word single tokens), whatever the selected configurations are."]
    quotes = [("best_small_budget_cause_a", "<<BPE dominates at small budgets (by 0.5-1.0 bits) because its order-1 "
               "models with large vocabularies encode frequent words as single tokens, but the advantage vanishes at "
               "200,000.>>"),
              ("best_small_budget_cause_b", "<<BPE dominates at the two smaller budgets (by 0.6-1.0 bits), because "
               "order-1 BPE models with large vocabularies effectively encode frequent words as single tokens and "
               "outperform the unigram tokenizer's larger set of shorter pieces.>>")]
    for key, q in quotes:
        extra = []
        if key == "best_small_budget_cause_b":
            lead = -float(pick(pc, "gutenberg", "best_B50000").mean_gap_bits)
            extra = [f"The range 0.6-1.0 bits quoted in this sentence excludes Gutenberg at 50,000 (lead {lead:.3f} "
                     "bits)."]
        task.sentence(key=key, section=1, report_sentence=q, status="partly wrong", level="conclusion",
                      facts=facts + extra,
                      tables=["tables/t1c_best_within_budget.csv", "tables/t1c_selected_models.csv"],
                      sources=[rel(1, PC)])


def part_d(task):
    eq = read_csv(1, "results/equal_V_gap.csv")
    eq = eq[(eq.smoother == "kn") & (eq.vocab_size == 100)]
    frozen = src(1, "results/predictions_frozen.md").read_text()
    vi = next(l.strip() for l in frozen.splitlines() if l.startswith("(vi)"))
    gaps, segs, per_rep = [], [], {}
    for c in CORPORA:
        for r in REPS:
            units = {}
            for t in ("bpe", "unigram"):
                with np.load(src(1, f"results/units/{c}_r{r}_{t}_V100_main.npz"), allow_pickle=False) as z:
                    units[t] = (z["ce_test"], z["orders"].tolist(), str(z["seg"]).split(chr(10)))
            (ce_b, ob, sb), (ce_u, ou, su) = units["bpe"], units["unigram"]
            for n in (1, 2, 3, 4):
                per_rep.setdefault((c, n), []).append(ce_b[0, ob.index(n)] - ce_u[0, ou.index(n)])
            assert len(sb) == len(su)
            tb, tu = [s.split() for s in sb], [s.split() for s in su]
            # both tokenizers must spell the same words in the same order
            assert all("".join(a) == "".join(b) for a, b in zip(tb, tu))
            pb, pu = {p for s in tb for p in s}, {p for s in tu for p in s}
            segs.append(dict(corpus=c, replicate=r, pieces_used_bpe=len(pb), pieces_used_unigram=len(pu),
                             pieces_shared=len(pb & pu), test_word_types=len(tb),
                             share_types_segmented_identically=float(np.mean([a == b for a, b in zip(tb, tu)])),
                             status="exploratory"))
    for c in CORPORA:
        for n in (1, 2, 3, 4):
            st = interval(per_rep[(c, n)])
            row = eq[(eq.corpus == c) & (eq.ngram_order == n)].iloc[0]
            task.recomputed(f"equal V=100 {c} order {n} mean", st["mean"], row.mean_gap_bits)
            task.recomputed(f"equal V=100 {c} order {n} sd", st["sd"], row.sd_gap_bits)
            gaps.append(dict(corpus=c, ngram_order=n, mean_gap_bits=st["mean"], ci95_lo=st["ci95_lo"],
                             ci95_hi=st["ci95_hi"], n_replicates=int(st["n"]),
                             direction_in_vi="unigram better (positive)" if n > 1 else "not covered",
                             interval_excludes_zero=bool(st["ci95_lo"] > 0 or st["ci95_hi"] < 0),
                             status="from stored results"))
            e = {("gutenberg", 2): "-0.161", ("gutenberg", 3): "-0.101"}.get((c, n))
            task.value(experiment=E1, corpus=c, setting=f"V=100 order {n}", quantity="G", value=st["mean"],
                       expected=e, source_file="results/equal_V_gap.csv; results/units/*_V100_main.npz",
                       columns="mean_gap_bits; ce_test[0]", report=R_V100)
    g, s = pd.DataFrame(gaps), pd.DataFrame(segs)
    for q, col, f, e in (("fewest shared pieces", "pieces_shared", "min", "67"),
                         ("most shared pieces", "pieces_shared", "max", "80"),
                         ("largest share of identical segmentations", "share_types_segmented_identically", "max", None)):
        task.value(experiment=E1, corpus="both", setting="V=100, 10 corpus-replicates", quantity=q,
                   value=getattr(s[col], f)().item(), expected=e, tol=0, source_file="results/units/*_V100_main.npz",
                   columns="seg", report=R_IDENT)
    task.value(experiment=E1, corpus="both", setting="V=100", quantity="identical segmentations under half in all",
               value="yes" if s.share_types_segmented_identically.max() < 0.5 else "no", expected="yes",
               source_file="results/units/*_V100_main.npz", columns="seg", report=R_IDENT)
    src_u = [rel(1, f"results/units/{{corpus}}_r{{0-4}}_{{bpe,unigram}}_V100_main.npz")]
    task.table("t1d_gap_v100", g, sources=[rel(1, "results/equal_V_gap.csv")] + src_u,
               columns="mean_gap_bits, sd_gap_bits, n_replicates (smoother=kn, vocab_size=100); ce_test[0]")
    task.table("t1d_segmentation_v100", s, sources=src_u, columns="seg (split on newline, then spaces)",
               intervals=False, note="The end-of-word marker '$' is fused to pieces (e.g. a$) or stands alone; each "
               "such string is counted as its own piece. Counts are of pieces used on test word types.")
    facts = [f"Frozen prediction (vi), verbatim: \"{vi}\""]
    facts += [f"{r.corpus}, V=100, order {r.ngram_order}: gap {r.mean_gap_bits:+.3f} [{r.ci95_lo:+.3f}, "
              f"{r.ci95_hi:+.3f}], n={r.n_replicates}." for r in g.itertuples()]
    opp = g[(g.ngram_order > 1) & (g.mean_gap_bits < 0)]
    facts += ["Cells of prediction (vi) with the opposite sign (BPE better): " +
              ("; ".join(f"{r.corpus} order {r.ngram_order}" for r in opp.itertuples()) or "none") + ".",
              "The prediction was about direction (unigram better at orders 2-4), not about the gap being "
              "detectable. Many V=100 gaps are clearly non-zero."]
    task.sentence(key="v100_prediction", section=1, status="partly wrong", level="finding",
                  report_sentence="<<The frozen prediction that the gap would be detectable at vocabulary size 100 "
                                  "failed.>>", facts=facts, tables=["tables/t1d_gap_v100.csv"],
                  sources=[rel(1, "results/predictions_frozen.md"), rel(1, "results/equal_V_gap.csv")])
    facts2 = [f"Across 10 corpus-replicates the two 100-piece tokenizers share {s.pieces_shared.min()} to "
              f"{s.pieces_shared.max()} pieces (BPE uses {s.pieces_used_bpe.min()}-{s.pieces_used_bpe.max()}, unigram "
              f"{s.pieces_used_unigram.min()}-{s.pieces_used_unigram.max()} pieces on test words).",
              f"Share of test word types segmented identically: {s.share_types_segmented_identically.min():.3f} to "
              f"{s.share_types_segmented_identically.max():.3f}.",
              "The vocabularies are not nearly identical and most words are segmented differently."]
    task.sentence(key="v100_identical_vocabularies", section=1, status="wrong", level="finding",
                  report_sentence="<<At that size the two tokenizers produce nearly identical vocabularies.>>",
                  facts=facts2, tables=["tables/t1d_segmentation_v100.csv"], sources=src_u)


if __name__ == "__main__":
    run()
