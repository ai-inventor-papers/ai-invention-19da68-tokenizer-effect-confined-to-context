"""Task 6: character-model and lookup-table baselines (content missing from the report)."""
from common import *

E1, E3 = "experiment_1", "experiment_3"
Y, YR = "results/yardstick.csv", "results/yardstick_per_replicate.csv"
BUDGETS = (20000, 50000, 200000)
EXPECTED = {  # char largest, char interpolated, BPE, unigram, lookup
    "wikitext": (("17.05", "16.27", "12.71", "13.35", "12.81"), ("17.05", "14.89", "12.09", "13.10", "11.76"),
                 ("14.17", "12.73", "11.45", "11.42", "11.48")),
    "gutenberg": (("14.52", "13.45", "11.25", "11.92", "11.13"), ("14.52", "12.29", "10.80", "11.25", "10.57"),
                  ("10.99", "10.83", "10.42", "10.42", "10.48"))}
CE_COLS = ("ce_char_largest_order_within_budget", "ce_char_interpolated", "ce_bpe_best", "ce_unigram_best",
           "ce_lookup_table_witten_bell_chars")


def run():
    task = Task(6, "baselines")
    facts1 = part_a(task)
    facts2 = part_b(task)
    task.sentence(key="baselines_missing", section=7, report_sentence=None, status="missing content",
                  level="finding", facts=facts1,
                  tables=["tables/t6a_baselines.csv", "tables/t6b_baseline_differences.csv"],
                  sources=[rel(1, Y), rel(1, YR)])
    task.sentence(key="char_models_across_experiments", section=7, report_sentence=None, status="missing content",
                  level="value", facts=facts2, tables=["tables/t6c_char_models_exp1_exp3.csv"],
                  sources=[rel(3, "results/yardsticks.csv"), rel(1, "results/units/{corpus}_r{0-4}_char_V27_main.npz")])
    task.save()


def part_a(task):
    y = read_csv(1, Y)
    y = y[y.smoother == "kn"].set_index(["corpus", "budget_stored_ngrams"])
    p = read_csv(1, YR)
    p = p[p.smoother == "kn"]
    rows, diffs, facts = [], [], []
    shares = []
    for c in CORPORA:
        for k, B in enumerate(BUDGETS):
            r = y.loc[(c, B)]
            x = p[(p.corpus == c) & (p.budget_stored_ngrams == B)].sort_values("replicate")
            assert len(x) == 5
            for col in CE_COLS:
                task.recomputed(f"yardstick {c} {B} {col}", x[col].mean(), r[col])
            best = min(r.ce_bpe_best, r.ce_unigram_best)
            row = dict(corpus=c, budget=B, **{col: r[col] for col in CE_COLS},
                       char_largest_order=int(r.char_largest_order),
                       lookup_table_actual_size=r.lookup_table_actual_size, G=r.ce_bpe_best - r.ce_unigram_best)
            for tag, col in (("largest", CE_COLS[0]), ("interpolated", CE_COLS[1])):
                share = abs(r.ce_bpe_best - r.ce_unigram_best) / (r[col] - best)
                stored = r[f"tokenizer_gap_as_fraction_of_gain_over_char_{tag}"]
                task.recomputed(f"share of gain (ratio of means vs stored, fraction) {c} {B} {tag}", share, stored,
                                limit=1e-3)
                row[f"share_char_{tag}"] = share
                row[f"share_char_{tag}_stored"] = stored
                shares.append(share)
            row["status"] = "from stored results"
            rows.append(row)
            for name, col, e in zip(("char, largest order within budget", "char, interpolated", "BPE best",
                                     "unigram best", "lookup table"), CE_COLS, EXPECTED[c][k]):
                task.value(experiment=E1, corpus=c, setting=f"budget {B}", quantity=f"CE {name}", value=float(r[col]),
                           expected=e, source_file=Y, columns=col)
            d = {}
            for label, a, b in (("BPE - char (largest order)", "ce_bpe_best", CE_COLS[0]),
                                ("unigram - char (largest order)", "ce_unigram_best", CE_COLS[0]),
                                ("BPE - char (interpolated)", "ce_bpe_best", CE_COLS[1]),
                                ("unigram - char (interpolated)", "ce_unigram_best", CE_COLS[1]),
                                ("BPE - lookup", "ce_bpe_best", CE_COLS[4]),
                                ("unigram - lookup", "ce_unigram_best", CE_COLS[4])):
                st = interval(x[a] - x[b])
                d[label] = st
                diffs.append(dict(corpus=c, budget=B, difference=label, mean_bits=st["mean"], ci95_lo=st["ci95_lo"],
                                  ci95_hi=st["ci95_hi"], n_replicates=st["n"], status="post hoc"))
                task.value(experiment=E1, corpus=c, setting=f"budget {B}", quantity=label, value=st["mean"],
                           source_file=YR, columns=f"{a}, {b}")

            def f(label):
                s = d[label]
                return f"{s['mean']:+.3f} [{s['ci95_lo']:+.3f}, {s['ci95_hi']:+.3f}]"

            beats = d["BPE - lookup"]["ci95_lo"] > 0 and d["unigram - lookup"]["ci95_lo"] > 0
            row["lookup_beats_both"] = beats
            facts.append(
                f"{c}, budget {B}: CE char largest-order {r[CE_COLS[0]]:.2f} (order {int(r.char_largest_order)}), char "
                f"interpolated {r[CE_COLS[1]]:.2f}, BPE {r.ce_bpe_best:.2f}, unigram {r.ce_unigram_best:.2f}, lookup "
                f"table {r[CE_COLS[4]]:.2f} (actual size {r.lookup_table_actual_size:,.0f}); G {row['G']:+.3f}; "
                f"BPE - lookup {f('BPE - lookup')}, unigram - lookup {f('unigram - lookup')}; tokenizer gap as share "
                f"of gain over characters {100*row['share_char_largest']:.1f}% (largest order) / "
                f"{100*row['share_char_interpolated']:.1f}% (interpolated). "
                + ("The lookup table beats BOTH subword models." if beats else
                   "The lookup table does not beat both subword models."))
    t = pd.DataFrame(rows)
    task.table("t6a_baselines", t, sources=[rel(1, Y)],
               columns="smoother=kn: ce_*, char_largest_order, lookup_table_actual_size, tokenizer_gap_as_fraction_*; "
                       "share = |CE_BPE - CE_unigram| / (CE_char - min(CE_BPE, CE_unigram))", intervals=False)
    df = pd.DataFrame(diffs)
    task.table("t6b_baseline_differences", df, sources=[rel(1, YR)],
               columns="per-replicate differences of ce_* columns, smoother=kn")
    wins = df[df.difference.str.endswith("lookup")].groupby(["corpus", "budget"]).ci95_lo.min()
    cells = [f"{c} {B}" for (c, B), v in wins.items() if v > 0]
    task.value(experiment=E1, corpus="both", setting="all budgets",
               quantity="cells where lookup table beats both subword models", value="; ".join(cells) or "none",
               source_file=YR, columns="ce_lookup_table_witten_bell_chars")
    for q, v, e in (("smallest share of gain", 100 * min(shares), "1"), ("largest share of gain", 100 * max(shares), "36")):
        task.value(experiment=E1, corpus="both", setting="all cells, both character baselines",
                   quantity=f"{q} (percent)", value=float(v), expected=e, source_file=Y, columns="share")
    small = t[t.budget == 200000]
    head = ["Lookup table beats both subword models (95% intervals of both differences above zero) in: " +
            ("; ".join(cells) or "no cell") + ".",
            "At budget 200,000 the lookup table is well below the budget: " + "; ".join(
                f"{r.corpus} {r.lookup_table_actual_size:,.0f}" for r in small.itertuples()) +
            " stored items, because the training vocabulary is exhausted; the comparison there is not size-matched.",
            f"The tokenizer gap is {100*min(shares):.1f}% to {100*max(shares):.1f}% of the gain of subword over "
            "character models."]
    return head + facts


def part_b(task):
    path = "results/yardsticks.csv"
    y = read_csv(3, path)
    y = y[(y.kind == "char_baseline") & (y.smoothing == "kn")]
    rows = []
    for c in CORPORA:
        units = []
        for r in REPS:
            with np.load(src(1, f"results/units/{c}_r{r}_char_V27_main.npz"), allow_pickle=False) as z:
                units.append((z["orders"].tolist(), z["ce_test"][0], z["S"]))
        for n in sorted(y[y.corpus == c].n.unique().astype(int)):
            x = y[(y.corpus == c) & (y.n == n)].set_index("name")
            have = [(o.index(n), ce, S) for o, ce, S in units if n in o]
            if len(have) != 5:
                continue
            ce1 = float(np.mean([ce[j] for j, ce, _ in have]))
            s1 = float(np.mean([S[j] for j, _, S in have]))
            rows.append(dict(corpus=c, order=n, ce_exp1=ce1, ce_exp3=x.loc["CE", "value"],
                             ce_exp3_minus_exp1=x.loc["CE", "value"] - ce1, S_exp1=s1, S_exp3=x.loc["S", "value"],
                             status="post hoc"))
            task.value(experiment=E3, corpus=c, setting=f"character model order {n}", quantity="CE minus experiment 1",
                       value=float(x.loc["CE", "value"] - ce1), source_file=path, columns="value (CE); ce_test[0]")
    t = pd.DataFrame(rows)
    task.table("t6c_char_models_exp1_exp3", t,
               sources=[rel(3, path), rel(1, "results/units/{corpus}_r{0-4}_char_V27_main.npz")],
               columns="kind=char_baseline, smoothing=kn, name CE and S by n (exp3); ce_test row 0, S (exp1); means over "
                       "5 replicates", intervals=False)
    facts = [f"{c}: at equal order ({g['order'].min()}-{g['order'].max()}) the character-model CE of experiments 1 and 3 "
             f"differ by at most {g.ce_exp3_minus_exp1.abs().max():.1e} bits and the stored n-gram counts by at most "
             f"{(g.S_exp3 - g.S_exp1).abs().max():.1e}." for c, g in t.groupby("corpus")]
    return facts


if __name__ == "__main__":
    run()
