"""Task 2: what "type weighting" did in experiment 2 and what its results say."""
from common import *

E2 = "experiment_2"
CSV = "results/contrasts.csv"


def locate(relpath, needle):
    """(line number, stripped line) of every line of an experiment 2 code file that contains `needle`."""
    return [(i, l.strip()) for i, l in enumerate(src(2, relpath).read_text().splitlines(), 1) if needle in l]


def run():
    task = Task(2, "type_weighting")
    d = read_csv(2, CSV)

    # --- code: which counts are reduced to 0/1 and which counts are the evaluation target ---
    code = []
    for relpath, needle in (("run_grid.py", "(train > 0).astype"), ("run_grid.py", 'if u["weighting"] == "token"'),
                            ("run_grid.py", "kn.tune(d"), ("core.py", "y = ev[target]"),
                            ("core.py", "fit_exponent(lp[sets.idx[dev]], sets.y[dev])"),
                            ("core.py", 'ce(lp[sets.idx[s]], sets.y[s], out[a_name])'),
                            ("analyse.py", '"type_weighted": ('), ("make_sets.py", "y = train_full + dev_full + test_full")):
        found = locate(relpath, needle)
        assert found, f"code line not found: {relpath}: {needle}"
        code += [f"{relpath}:{i}: {l}" for i, l in found]
    task.extra["code_lines"] = code
    line96 = locate("run_grid.py", "(train > 0).astype")[0][0]
    task.value(experiment=E2, corpus="both", setting="code", quantity="run_grid.py line that reduces counts to 0/1",
               value=line96, expected="96", tol=0, source_file="run_grid.py", columns="line number")
    target = locate("analyse.py", '"type_weighted": (')[0][1]
    task.value(experiment=E2, corpus="both", setting="code", quantity="evaluation target of type_weighted variant",
               value="token counts y" if '"y")' in target else "other", expected="token counts y",
               source_file="analyse.py; core.py; make_sets.py", columns="VARIANTS")

    # --- table: type-weighted beside token-weighted ---
    keys = ["corpus", "contrast"]
    cols = ["mean", "ci95_lo", "ci95_hi", "p_holm", "verdict", "n"]
    tw = d[d.variant == "type_weighted"].set_index(keys)
    pr = d[d.variant == "primary"].set_index(keys)
    rows = []
    for key in tw.index:
        for name, frame in (("token", pr), ("type", tw)):
            x = frame.loc[key]
            if x.n >= 2:
                st = interval(x[[f"r{i}" for i in REPS]].to_numpy(float))
                task.recomputed(f"exp2 {name} {key} mean", st["mean"], x["mean"])
                task.recomputed(f"exp2 {name} {key} ci95_lo", st["ci95_lo"], x.ci95_lo)
        a, b = pr.loc[key], tw.loc[key]
        row = dict(corpus=key[0], contrast=key[1])
        for c in cols:
            row[f"token_{c}"] = a[c]
            row[f"type_{c}"] = b[c]
        rows.append(row)
    t = pd.DataFrame(rows)
    t = t[["corpus", "contrast"] + [f"{p}_{c}" for p in ("token", "type") for c in cols]]
    t["status"] = "from stored results"
    task.table("t2a_type_vs_token", t, sources=[rel(2, CSV)],
               columns="variant=primary (token_*) and variant=type_weighted (type_*): mean, ci95_lo, ci95_hi, p_holm, "
                       "verdict, n",
               note="Type weighting changes training and discount-tuning counts only; the target stays token counts.")

    idx = t.set_index(keys)
    for corpus, con, e_mean, e_lo, e_hi, e_p in (
            ("wikitext", "G_H_best_20k", "+0.124", "0.086", "0.163", "0.007"),
            ("gutenberg", "G_H_best_20k", "+0.106", "0.088", "0.124", "0.0007"),
            ("wikitext", "G_H_best_50k", "+0.088", "0.062", "0.114", "0.007"),
            ("wikitext", "G_H_order3_200k", "+0.038", "0.012", "0.065", "0.098")):
        x = idx.loc[(corpus, con)]
        for q, col, e in (("type-weighted gap", "type_mean", e_mean), ("ci95 low", "type_ci95_lo", e_lo),
                          ("ci95 high", "type_ci95_hi", e_hi), ("Holm p", "type_p_holm", e_p)):
            task.value(experiment=E2, corpus=corpus, setting=con, quantity=q, value=float(x[col]), expected=e,
                       source_file=CSV, columns=col.replace("type_", ""),
                       report="order-3 gap reverses sign" if (corpus, con, col) == (
                           "wikitext", "G_H_order3_200k", "type_mean") else "not reported")
    o3 = idx.loc[("wikitext", "G_H_order3_200k")]
    task.value(experiment=E2, corpus="wikitext", setting="G_H_order3_200k", quantity="token-weighted gap",
               value=float(o3.token_mean), expected="+0.072", source_file=CSV, columns="mean (variant=primary)")
    task.value(experiment=E2, corpus="wikitext", setting="G_H_order3_200k", quantity="type-weighted verdict",
               value=o3.type_verdict, expected="undecided", source_file=CSV, columns="verdict")

    g = t[t.contrast.str.startswith("G_") & (t.type_n >= 2) & (t.token_n >= 2)]
    smaller = g.type_mean.abs() < g.token_mean.abs()
    ns = ~(g.type_p_holm < 0.05)
    newly = g[(g.type_p_holm < 0.05)]
    flips = g[np.sign(g.type_mean) != np.sign(g.token_mean)]
    for q, v in (("evaluable type-weighted G rows", len(g)), ("G rows smaller in magnitude than token", int(smaller.sum())),
                 ("G rows larger in magnitude than token", int((~smaller).sum())),
                 ("G rows not significant (Holm p >= 0.05)", int(ns.sum())),
                 ("G rows significant under type weighting", int((~ns).sum())),
                 ("G rows significant under token weighting", int((g.token_p_holm < 0.05).sum())),
                 ("G rows with a change of sign of the mean", len(flips))):
        task.value(experiment=E2, corpus="both", setting="G contrasts", quantity=q, value=v, source_file=CSV,
                   columns="mean, p_holm",
                   report="most differences smaller and not significant" if q in (
                       "G rows smaller in magnitude than token", "G rows not significant (Holm p >= 0.05)")
                   else "not reported")

    def show(r):
        return (f"{r.corpus} {r.contrast}: type {r.type_mean:+.3f} [{r.type_ci95_lo:+.3f}, {r.type_ci95_hi:+.3f}] "
                f"Holm p {r.type_p_holm:.4g} ({r.type_verdict}); token {r.token_mean:+.3f} "
                f"[{r.token_ci95_lo:+.3f}, {r.token_ci95_hi:+.3f}] ({r.token_verdict}).")

    i50 = {c: idx.loc[(c, "I_order2_50k")] for c in CORPORA}
    base_facts = [
        f"run_grid.py:{line96} reduces the TRAINING and DEV counts to 0/1 for the type-weighted variant: tokenizer "
        "training, n-gram counts and discount tuning are type-weighted.",
        "The evaluation target is still token counts y (analyse.py VARIANTS: type_weighted uses target 'y'; "
        "core.py scores with sets.y; make_sets.py: y = train + dev + test counts). The calibration exponent is also "
        "fit on token counts. So evaluation did NOT count each word type once."]
    facts1 = base_facts + [
        f"Of {len(g)} evaluable type-weighted gaps, {int(smaller.sum())} are smaller in magnitude than the "
        f"token-weighted gap and {int((~smaller).sum())} are larger.",
        f"{int(ns.sum())} of {len(g)} type-weighted gaps are not significant (Holm p >= 0.05); {int((~ns).sum())} are "
        f"significant: " + " ".join(show(r) for r in newly.itertuples()),
        "Order 3 / 200k on WikiText: " + show(next(g[(g.corpus == "wikitext") & (g.contrast == "G_H_order3_200k")]
                                                    .itertuples())) +
        " Same sign under both weightings: no reversal. The type-weighted interval excludes zero although the "
        "Holm-adjusted test does not pass.",
        "Gaps whose mean changes sign between weightings: " +
        ("; ".join(f"{r.corpus} {r.contrast} (token {r.token_mean:+.3f}, type {r.type_mean:+.3f})"
                   for r in flips.itertuples()) or "none") + "."]
    tables, sources = ["tables/t2a_type_vs_token.csv"], [rel(2, CSV), rel(2, "run_grid.py"), rel(2, "analyse.py")]
    task.sentence(key="type_weighted_smaller", section=2, status="partly wrong", level="finding",
                  report_sentence="<<Type-weighted evaluation. Type-weighted cross-entropy makes most tokenizer "
                                  "differences smaller and not statistically significant.>>",
                  facts=facts1, tables=tables, sources=sources)
    task.sentence(key="type_weighted_order3_reversal", section=2, status="wrong", level="finding",
                  report_sentence="<<The order-3 gap reverses sign under type weighting in Experiment 2 but does not "
                                  "reach significance.>>", facts=facts1[:2] + [facts1[-2], facts1[-1]],
                  tables=tables, sources=sources)

    # --- change in CE on withheld words caused by type weighting ---
    comp = d[(d.variant == "components") & d.contrast.str.match(r"type_minus_token_CE_H_(bpe|unigram)_")].copy()
    for r in comp.itertuples():
        if r.n >= 2:
            st = interval([r.r0, r.r1, r.r2, r.r3, r.r4])
            task.recomputed(f"exp2 {r.corpus} {r.contrast} mean", st["mean"], r.mean)
    m = comp.contrast.str.extract(r"type_minus_token_CE_H_(bpe|unigram)_(.*)")
    comp["tokenizer"], comp["setting"] = m[0], m[1]
    ct = comp[["corpus", "setting", "tokenizer", "mean", "ci95_lo", "ci95_hi", "n"]].copy()
    ct["status"] = "from stored results"
    task.table("t2b_type_minus_token_CE_withheld", ct, sources=[rel(2, CSV)],
               columns="variant=components, type_minus_token_CE_H_{bpe,unigram}_{setting}: mean, ci95_lo, ci95_hi, n",
               note="Positive = type weighting raises cross-entropy on withheld words (worse).")
    ci = ct.set_index(["corpus", "setting", "tokenizer"])
    for c, tok, e in (("wikitext", "bpe", "+0.15"), ("wikitext", "unigram", "+0.15"), ("gutenberg", "bpe", "+0.07"),
                      ("gutenberg", "unigram", "+0.03")):
        task.value(experiment=E2, corpus=c, setting="order2_50k", quantity=f"type minus token CE_H, {tok}",
                   value=float(ci.loc[(c, "order2_50k", tok), "mean"]), expected=e, source_file=CSV, columns="mean")
    ev = ct[ct.n >= 2]
    above, below = int((ev.ci95_lo > 0).sum()), int((ev.ci95_hi < 0).sum())
    for q, v in (("evaluable CE-change rows", len(ev)), ("rows with 95% interval above zero", above),
                 ("rows with 95% interval below zero", below)):
        task.value(experiment=E2, corpus="both", setting="withheld-word CE change", quantity=q, value=v,
                   source_file=CSV, columns="ci95_lo, ci95_hi")
    facts2 = base_facts + [f"{c}, I at order 2 / 50,000 under type weighting: {i50[c].type_mean:+.3f} "
                           f"[{i50[c].type_ci95_lo:+.3f}, {i50[c].type_ci95_hi:+.3f}], Holm p "
                           f"{i50[c].type_p_holm:.3g} ({i50[c].type_verdict}); token-weighted "
                           f"{i50[c].token_mean:+.3f}." for c in CORPORA]
    for c, e in (("wikitext", "+0.012"), ("gutenberg", "+0.054")):
        task.value(experiment=E2, corpus=c, setting="order2_50k", quantity="I, type-weighted training",
                   value=float(i50[c].type_mean), expected=e, source_file=CSV, columns="mean", report=e)
    g_i = i50["gutenberg"]
    facts2 += [f"Gutenberg: the 95% interval of the type-weighted I {'excludes' if g_i.type_ci95_lo > 0 else 'includes'} "
               "zero although the Holm-adjusted p is above 0.05.",
               "The quoted I values are correct; the definition given for 'type-weighted' is wrong for evaluation.",
               "Type weighting of training raises CE on withheld words at order 2 / 50k by " +
               "; ".join(f"{c} {t}: {ci.loc[(c,'order2_50k',t),'mean']:+.3f}" for c in CORPORA
                         for t in ("bpe", "unigram")) + " bits.",
               f"Across all settings, {above} of {len(ev)} CE changes have a 95% interval above zero and {below} below."]
    task.sentence(key="type_weighted_definition", section=2, status="partly wrong", level="finding",
                  report_sentence="<<With type-weighted evaluation (we define type-weighted as counting each word type "
                                  "once rather than by token frequency), I at order 2 / 50,000 is +0.012 (WikiText) and "
                                  "+0.054 (Gutenberg), both not significant.>>",
                  facts=facts2, tables=["tables/t2a_type_vs_token.csv", "tables/t2b_type_minus_token_CE_withheld.csv"],
                  sources=sources + [rel(2, "core.py"), rel(2, "make_sets.py")])
    task.save()


if __name__ == "__main__":
    run()
