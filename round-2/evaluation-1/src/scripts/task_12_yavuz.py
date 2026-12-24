"""Task 12: direction of the gap at equal vocabulary size, set beside Yavuz, Meister and Pimentel."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy.stats import t as tdist

from common import CORPORA, Task, interval, read_csv


def count(cells: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    g = cells.assign(pos=cells["mean"] > 0, neg=cells["mean"] < 0, xpos=cells.lo > 0, xneg=cells.hi < 0).groupby(by)
    return g.agg(n_cells=("mean", "size"), G_positive=("pos", "sum"), G_negative=("neg", "sum"),
                 interval_above_zero=("xpos", "sum"), interval_below_zero=("xneg", "sum"), V_min=("V", "min"),
                 V_max=("V", "max")).reset_index()


def run() -> None:
    task = Task(12, "equal_vocabulary_vs_yavuz")
    rows = []
    e1 = read_csv(1, "results/equal_V_gap.csv")
    for r in e1[e1.smoother == "kn"].itertuples():
        h = tdist.ppf(0.975, r.n_replicates - 1) * r.sd_gap_bits / np.sqrt(r.n_replicates)
        rows.append(("exp1", r.corpus, r.ngram_order, r.vocab_size, r.mean_gap_bits, r.mean_gap_bits - h, r.mean_gap_bits + h))
    d = read_csv(3, "results/decomposition.csv")
    for r in d[(d.comparison == "equal_V") & (d.quantity == "G") & (d.smoothing == "kn")].itertuples():
        s = interval(json.loads(r.replicates).values())
        task.recomputed(f"exp3 equalV {r.corpus} n{r.n} V{r.budget_or_V}", s["mean"], r.mean)
        rows.append(("exp3", r.corpus, r.n, r.budget_or_V, s["mean"], s["ci95_lo"], s["ci95_hi"]))
    e2 = read_csv(2, "results/exploratory_equal_vocabulary.csv")
    for x in e2.to_dict("records"):
        s = interval([x[f"r{i}"] for i in range(5)])
        rows.append(("exp2", x["corpus"], x["order"], x["V"], s["mean"], s["ci95_lo"], s["ci95_hi"]))
    cells = pd.DataFrame(rows, columns=["experiment", "corpus", "order", "V", "mean", "lo", "hi"]).dropna()
    cells["words"] = np.where(cells.experiment == "exp2", "withheld words (post hoc)", "all test words")
    sources = ["experiment_1/results/equal_V_gap.csv", "experiment_3/results/decomposition.csv",
               "experiment_2/results/exploratory_equal_vocabulary.csv"]
    by = ["experiment", "words", "corpus", "order"]
    full = count(cells, by)
    big = count(cells[cells.V >= 7500], by)
    for df in (full, big):
        df.insert(0, "status", "post hoc")
    note = "counts of equal-vocabulary cells; G = BPE - unigram, positive = unigram better; interval = 95% t"
    t1 = task.table("task12_equal_V_counts", full, sources=sources, columns=", ".join(full.columns), note=note)
    t2 = task.table("task12_equal_V_counts_V7500plus", big, sources=sources, columns=", ".join(big.columns),
                    note=note + "; only V >= 7,500")
    facts = [
        "Yavuz, Meister and Pimentel (arXiv:2609.19145) find that bottom-up (BPE-style) search gives lower bits per byte "
        "in most conditions for 100M-1B parameter Transformers at equal vocabulary sizes 8k/32k/128k (as described in the "
        "evaluation brief; the arXiv abstract and main text were read to check this summary, not the appendices).",
        "This study differs: count-based n-gram models over subword pieces of isolated words, smaller vocabulary range, bits per word token; it "
        "also compares at matched stored n-grams, where the winner can differ. Only the direction is compared; it is "
        "neither a replication nor a contradiction.",
    ]
    for label, df in (("All V", full), ("V >= 7,500", big)):
        for r in df.itertuples():
            facts.append(f"{label}, {r.experiment} {r.corpus} order {r.order} ({r.words}; V {int(r.V_min)}-{int(r.V_max)}): "
                         f"{r.n_cells} cells, G>0 in {r.G_positive}, G<0 in {r.G_negative}; 95% interval above zero "
                         f"{r.interval_above_zero}, below zero {r.interval_below_zero}.")
    if not (big.experiment == "exp2").any():
        m = int(cells[cells.experiment == "exp2"].V.max())
        facts.append(f"exp2's equal-vocabulary table reaches V={m}; its cells with V >= 7,500 are absent.")
    for exp in ("exp1", "exp2", "exp3"):
        for label, frame in (("all V", cells), ("V >= 7,500", cells[cells.V >= 7500])):
            c = frame[frame.experiment == exp]
            if len(c):
                for q, v in (("cells with G>0", int((c["mean"] > 0).sum())), ("cells with G<0", int((c["mean"] < 0).sum())),
                             ("intervals above zero", int((c.lo > 0).sum())), ("intervals below zero", int((c.hi < 0).sum()))):
                    task.value(experiment=exp, corpus="both (counted together)", setting=f"equal V, {label}", quantity=q,
                               value=v, source_file=t1, columns="counts")
                facts.append(f"Total {exp}, {label}: {len(c)} cells, G>0 {int((c['mean'] > 0).sum())}, G<0 "
                             f"{int((c['mean'] < 0).sum())}, interval above zero {int((c.lo > 0).sum())}, below zero "
                             f"{int((c.hi < 0).sum())}.")
    task.sentence(key="equal_vocabulary_vs_yavuz", section=12, report_sentence=None, status="missing content",
                  level="finding", facts=facts, tables=[t1, t2], sources=sources)
    task.save()


if __name__ == "__main__":
    run()
