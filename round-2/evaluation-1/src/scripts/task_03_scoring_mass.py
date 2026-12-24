"""Task 3: all-segmentations scoring and lost probability mass (experiment 3)."""
from common import *

E3 = "experiment_3"
DEC, MS = "results/decomposition.csv", "results/matched_size.csv"
CELLS = [(2, 20000), (2, 50000), (3, 200000)]
MARGIN = 0.02


def code_lines(relpath, needle):
    return [f"{relpath}:{i}: {l.strip()}" for i, l in enumerate(src(3, relpath).read_text().splitlines(), 1)
            if needle in l]


def run():
    task = Task(3, "scoring_and_lost_mass")
    part_a(task)
    part_b(task)
    task.save()


def part_a(task):
    d = read_csv(3, DEC)
    d = d[(d.comparison == "matched_size") & (d.smoothing == "kn")]
    rows = []
    for c in CORPORA:
        for n, B in CELLS:
            x = d[(d.corpus == c) & (d.n == n) & (d.budget_or_V == B)].set_index("quantity")
            row = dict(corpus=c, order=n, budget=B, reached="G" in x.index and "G_all" in x.index)
            if row["reached"]:
                g, a = x.loc["G"], x.loc["G_all"]
                for q, r in (("G", g), ("G_all", a)):
                    reps = json.loads(r.replicates)
                    st = interval(reps.values())
                    for k in ("mean", "ci95_lo", "ci95_hi", "ci90_lo", "ci90_hi"):
                        task.recomputed(f"exp3 {c} {n}/{B} {q} {k}", st[k], r[k])
                    for k in ("mean", "ci95_lo", "ci95_hi", "ci90_lo", "ci90_hi"):
                        row[f"{q}_{k}"] = r[k]
                    row[f"{q}_k"] = int(r.k)
                row["abs_G_minus_Gall"] = abs(g["mean"] - a["mean"])
                row["Gall_mean_inside_G_ci95"] = bool(g.ci95_lo <= a["mean"] <= g.ci95_hi)
                row["Gall_ci90_inside_margin"] = bool(a.ci90_lo >= -MARGIN and a.ci90_hi <= MARGIN)
                row["distance_to_nearest_G_ci95_end"] = min(a["mean"] - g.ci95_lo, g.ci95_hi - a["mean"])
            rows.append(row)
    t = pd.DataFrame(rows)
    t["status"] = "from stored results"
    task.table("t3a_marginal_scoring", t, sources=[rel(3, DEC)],
               columns="comparison=matched_size, smoothing=kn, quantity G and G_all: mean, ci95, ci90, k, replicates",
               note="distance_to_nearest_G_ci95_end is negative when the G_all mean is outside the interval of G. "
                    "Order 3 at 200k is not reached on Gutenberg.")
    r = t[t.reached]

    def count(corpus, col):
        s = r[r.corpus == corpus] if corpus else r
        return int(s[col].sum()), len(s)

    for corpus in (None,) + CORPORA:
        k, n = count(corpus, "Gall_mean_inside_G_ci95")
        task.value(experiment=E3, corpus=corpus or "both", setting="reached primary cells",
                   quantity="cells with G_all mean inside 95% interval of G", value=f"{k} of {n}",
                   expected="4 of 5" if corpus is None else None, report="0 of 3 WikiText, 0 of 2 Gutenberg",
                   source_file=DEC, columns="mean, ci95_lo, ci95_hi")
        k, n = count(corpus, "Gall_ci90_inside_margin")
        task.value(experiment=E3, corpus=corpus or "both", setting="reached primary cells",
                   quantity="cells with 90% interval of G_all inside +/-0.02", value=f"{k} of {n}",
                   expected={"wikitext": "0 of 3", "gutenberg": "0 of 2"}.get(corpus), source_file=DEC,
                   columns="ci90_lo, ci90_hi")
    lo, hi = r.abs_G_minus_Gall.min(), r.abs_G_minus_Gall.max()
    task.value(experiment=E3, corpus="both", setting="reached primary cells", quantity="max |G - G_all|",
               value=float(hi), expected="0.034", report="at most 0.034", source_file=DEC, columns="mean")
    task.value(experiment=E3, corpus="both", setting="reached primary cells", quantity="min |G - G_all|",
               value=float(lo), source_file=DEC, columns="mean")
    code = (code_lines("src/analyze.py", "def inside(r)") + code_lines("src/analyze.py", 'r["ci90_lo"] >= -MARGIN')
            + code_lines("src/analyze.py", "MARGIN = ") + code_lines("results/predictions_frozen.md", "**Rival:**"))
    task.extra["rival_test"] = code
    rival = next(l for l in code if l.startswith("results/predictions_frozen.md")).split("- **Rival:**")[1].strip()
    other = read_csv(3, DEC)
    other = other[(other.smoothing == "kn") & other.quantity.isin(["G", "G_all"])]
    wide = other.pivot_table(index=["corpus", "comparison", "n", "budget_or_V"], columns="quantity", values="mean")
    gapdiff = (wide.G - wide.G_all).abs().dropna()
    task.value(experiment=E3, corpus="both", setting="every cell (equal V and matched size)",
               quantity="max |G - G_all|", value=float(gapdiff.max()), source_file=DEC, columns="mean")
    outside = (f"The bound applies to the reached primary matched-size cells only; over all equal-vocabulary and "
               f"matched-size cells of the file the largest |G - G_all| is {gapdiff.max():.3f} bits (at "
               f"{gapdiff.idxmax()}).")
    cellfacts = [f"{x.corpus} order {x.order} / {x.budget}: G {x.G_mean:+.4f} [{x.G_ci95_lo:+.4f}, {x.G_ci95_hi:+.4f}];"
                 f" G_all {x.G_all_mean:+.4f}, 90% interval [{x.G_all_ci90_lo:+.4f}, {x.G_all_ci90_hi:+.4f}]; "
                 f"|G - G_all| {x.abs_G_minus_Gall:.4f}; G_all mean inside 95% interval of G: "
                 f"{'yes' if x.Gall_mean_inside_G_ci95 else 'no'} (distance to nearest end "
                 f"{x.distance_to_nearest_G_ci95_end:+.5f})." for x in r.itertuples()]
    unreached = [f"{x.corpus} order {x.order} / {x.budget} is not reached." for x in t[~t.reached].itertuples()]
    tables, sources = ["tables/t3a_marginal_scoring.csv"], [rel(3, DEC), rel(3, "src/analyze.py"),
                                                           rel(3, "results/predictions_frozen.md")]
    task.sentence(key="marginal_max_change", section=4, status="confirmed", level="value",
                  report_sentence="<<Scoring with marginal likelihood ... changes the gap by at most 0.034 bits.>>",
                  facts=[f"Over the {len(r)} reached primary cells |G - G_all| ranges from {lo:.4f} to {hi:.4f} bits."]
                  + [outside] + cellfacts + unreached, tables=tables, sources=sources)
    k, n = count(None, "Gall_mean_inside_G_ci95")
    facts = [f"Frozen rival test, verbatim: \"{rival}\"",
             "The implemented test (" + "; ".join(":".join(x.split(":")[:2]) for x in code[:2]) +
             ") asks whether the 90% interval of G_all lies inside +/-0.02, not whether G_all lies inside the "
             "interval of G.",
             f"Test actually run: passed in {count('wikitext','Gall_ci90_inside_margin')[0]} of "
             f"{count('wikitext','Gall_ci90_inside_margin')[1]} WikiText cells and "
             f"{count('gutenberg','Gall_ci90_inside_margin')[0]} of {count('gutenberg','Gall_ci90_inside_margin')[1]} "
             "reached Gutenberg cells, so the rival (artifact of one-segmentation scoring) is not supported.",
             f"Test described by the report sentence (G_all mean inside the 95% interval of G): true in {k} of {n} "
             f"reached cells (WikiText {count('wikitext','Gall_mean_inside_G_ci95')[0]} of "
             f"{count('wikitext','Gall_mean_inside_G_ci95')[1]}, Gutenberg "
             f"{count('gutenberg','Gall_mean_inside_G_ci95')[0]} of "
             f"{count('gutenberg','Gall_mean_inside_G_ci95')[1]}), so the sentence as worded is false."] + cellfacts
    task.sentence(key="marginal_rival_cells", section=4, status="wrong", level="finding",
                  report_sentence="<<The alternative explanation that the gap comes only from scoring one segmentation "
                                  "per word is not supported: in 0 of 3 primary WikiText cells and 0 of 2 primary "
                                  "Gutenberg cells does the marginal-scoring gap fall inside the matched-size confidence "
                                  "interval.>>", facts=facts, tables=tables, sources=sources)


def part_b(task):
    d = read_csv(3, MS)
    d = d[(d.smoothing == "kn") & d.condition.isin(["bpe_native", "unigram_native"])]
    rows = []
    for c in CORPORA:
        for n, B in CELLS:
            x = d[(d.corpus == c) & (d.n == n) & (d.budget == B) & (d.status == "reached")]
            w = x.pivot(index="rep", columns="condition", values="neglog2C").dropna()
            if not len(w):
                rows.append(dict(corpus=c, order=n, budget=B, n_replicates=0))
                continue
            st = interval(w.unigram_native - w.bpe_native)
            rows.append(dict(corpus=c, order=n, budget=B, n_replicates=len(w), lost_bits_bpe=w.bpe_native.mean(),
                             lost_bits_unigram=w.unigram_native.mean(), unigram_minus_bpe=st["mean"],
                             diff_ci95_lo=st["ci95_lo"], diff_ci95_hi=st["ci95_hi"]))
    t = pd.DataFrame(rows)
    t["status"] = "from stored results"
    task.table("t3b_lost_mass", t, sources=[rel(3, MS)],
               columns="smoothing=kn, status=reached, condition bpe_native/unigram_native: neglog2C",
               note="neglog2C = -log2 of the probability share on token strings the tokenizer itself would produce.")
    i = t.set_index(["corpus", "order", "budget"])
    exp_u = {("wikitext", 20000): "0.0372", ("wikitext", 50000): "0.0305", ("gutenberg", 20000): "0.0229",
             ("gutenberg", 50000): "0.0144"}
    exp_b = {("wikitext", 20000): "0.0004", ("wikitext", 50000): "0.0012", ("gutenberg", 20000): "0.0004",
             ("gutenberg", 50000): "0.0013"}
    quoted = {("wikitext", 20000): "0.037", ("wikitext", 50000): "0.029", ("gutenberg", 20000): "0.023",
              ("gutenberg", 50000): "0.013"}
    matches = {}
    for x in t[t.n_replicates > 0].itertuples():
        key = (x.corpus, x.budget)
        for q, v, e in (("unigram lost bits", x.lost_bits_unigram, exp_u.get(key)),
                        ("BPE lost bits", x.lost_bits_bpe, exp_b.get(key)),
                        ("unigram minus BPE lost bits", x.unigram_minus_bpe, None)):
            task.value(experiment=E3, corpus=x.corpus, setting=f"order {x.order} / {x.budget}", quantity=q,
                       value=float(v), expected=e, report=quoted.get(key, "not reported"), source_file=MS,
                       columns="neglog2C")
        if key in quoted:
            dq, du = abs(x.unigram_minus_bpe - float(quoted[key])), abs(x.lost_bits_unigram - float(quoted[key]))
            match = {(True, True): "either", (True, False): "unigram minus BPE only", (False, True): "unigram loss only",
                     (False, False): "neither"}[(bool(dq <= 0.0005), bool(du <= 0.0005))]
            matches[key] = match
            task.value(experiment=E3, corpus=x.corpus, setting=f"order {x.order} / {x.budget}",
                       quantity="which quantity the quoted number rounds from", report=quoted[key], source_file=MS,
                       columns="neglog2C", value=match)
    p2 = code_lines("results/predictions_frozen.md", "**P2:**")[0].split("- **P2:**")[1].strip()
    cellfacts = [f"{x.corpus} order {x.order} / {x.budget}: BPE loses {x.lost_bits_bpe:.4f} bits, unigram loses "
                 f"{x.lost_bits_unigram:.4f} bits, unigram minus BPE {x.unigram_minus_bpe:.4f} "
                 f"[{x.diff_ci95_lo:.4f}, {x.diff_ci95_hi:.4f}] (n={x.n_replicates})."
                 for x in t[t.n_replicates > 0].itertuples()]
    held = {}
    for c in CORPORA:
        o2 = t[(t.corpus == c) & (t.order == 2)]
        held[c] = {int(x.budget): 0.02 <= x.unigram_minus_bpe <= 0.04 for x in o2.itertuples()}
    for c, B, e in (("wikitext", 20000, "held"), ("wikitext", 50000, "held"), ("gutenberg", 50000, "failed")):
        task.value(experiment=E3, corpus=c, setting=f"order 2 / {B}", quantity="P2 order-2 range 0.02-0.04",
                   value="held" if held[c][B] else "failed", expected=e, source_file=MS, columns="neglog2C")
    task.value(experiment=E3, corpus="gutenberg", setting="order 2 / 20000", quantity="P2 order-2 range 0.02-0.04",
               value="held" if held["gutenberg"][20000] else "failed", source_file=MS, columns="neglog2C")
    facts = cellfacts + [
        "Which quantity each quoted number rounds from: " + "; ".join(
            f"{c} {B} ({quoted[(c, B)]}): {m}" for (c, B), m in matches.items()) + ".",
        "So the report's four numbers are the unigram-minus-BPE differences in lost mass (the only reading that fits "
        "all four), not the unigram tokenizer's own loss; the unigram loss itself is larger by BPE's loss.",
        f"Frozen prediction P2, verbatim: \"{p2}\"",
        "P2 order-2 range (difference 0.02-0.04): " + "; ".join(
            f"{c} {B}: {'held' if v else 'failed'}" for c in CORPORA for B, v in held[c].items()) + "."]
    for key, q in (("lost_mass_wikitext", "<<On WikiText the unigram tokenizer loses 0.037 bits at 20,000 and 0.029 "
                    "bits at 50,000 stored n-grams, while BPE loses less.>>"),
                   ("lost_mass_gutenberg", "<<On Gutenberg the difference is smaller: the unigram tokenizer loses "
                    "0.023 and 0.013 bits.>>")):
        task.sentence(key=key, section=4, status="partly wrong", level="value", report_sentence=q, facts=facts,
                      tables=["tables/t3b_lost_mass.csv"], sources=[rel(3, MS), rel(3, "results/predictions_frozen.md")])


if __name__ == "__main__":
    run()
