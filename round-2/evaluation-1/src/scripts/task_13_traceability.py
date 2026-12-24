"""Task 13: prediction-file hashes and the reserved text (only id lists are read)."""
from __future__ import annotations

import pandas as pd

from common import CORPORA, REPS, Task, read_json, sha256, src

SPLITS = ("train", "dev", "test")


def run() -> None:
    task = Task(13, "traceability")

    def val(exp, corpus, setting, quantity, value, source, cols, expected=None, **kw):
        task.value(experiment=exp, corpus=corpus, setting=setting, quantity=quantity, value=value, expected=expected,
                   source_file=source, columns=cols, **kw)

    stored3 = src(3, "results/predictions_frozen.sha256").read_text().split()[0]
    files = [("exp1", 1, "results/predictions_frozen.md",
              "5bb29cb81a02efec605819204f88b81495c00cfbcda13d92a37a11d5deb2d079", "evaluation brief"),
             ("exp2", 2, "frozen_predictions_2026-12-23.json",
              "df727bca3c36e7f2056abb795bc912b84bc06c3a484cdcfb6f1959626ba2568e", "evaluation brief"),
             ("exp3", 3, "results/predictions_frozen.md", stored3, "results/predictions_frozen.sha256")]
    rows = []
    for name, n, rel, want, where in files:
        got = sha256(src(n, rel))
        val(name, "both", "frozen prediction file", "sha256", got, f"experiment_{n}/{rel}", "file bytes", expected=want)
        rows.append((name, rel, got, want, where, got == want, "traceability"))
    h = pd.DataFrame(rows, columns=["experiment", "file", "sha256", "expected_sha256", "expected_from", "match", "status"])
    m = int(h.match.sum())
    task.metrics["n_prediction_hashes_matching"] = m
    t1 = task.table("task13_prediction_hashes", h, sources=[f"experiment_{n}/{r}" for _, n, r, _, _ in files],
                    columns=", ".join(h.columns), intervals=False)

    # id schemes: same source revision and numbering rule in the three preparation scripts
    p = {1: src(1, "prep_data.py").read_text(), 2: src(2, "prep_data.py").read_text(),
         3: src(3, "src/prepare_data.py").read_text()}
    c1 = src(1, "config.py").read_text()
    rev_w, rev_g = "b08601e04326c79dfdd32d625aee71d232d685c3", "28973b04f28fd7be4a6186a042bc26159d4366ca"
    heading = r"^= ([^=]+) =$"
    assert all(heading in t for t in p.values())
    assert rev_w in c1 and rev_g in c1 and rev_w in p[2] and rev_g in p[2]
    rev3 = rev_w in p[3] and rev_g in p[3]
    assert "text_id" in p[1] and "text_id" in p[2] and "text_id" in p[3]

    res = {c: read_json(3, f"data/reserved_{c}_ids.json") for c in CORPORA}
    for c, e in (("wikitext", "11665"), ("gutenberg", "694")):
        val("exp3", c, "reserved text", "number of reserved ids", len(res[c]), f"experiment_3/data/reserved_{c}_ids.json",
            "list", expected=e, tol=0)
        val("exp3", c, "reserved text", "number of distinct reserved ids", len(set(res[c])),
            f"experiment_3/data/reserved_{c}_ids.json", "list", expected=e, tol=0)

    used = {}
    man = read_json(1, "results/data_manifest.json")["corpora"]
    d2 = read_json(2, "data/doc_ids.json")
    d3 = read_json(3, "data/splits.json")
    for c in CORPORA:
        u1 = {i for r in REPS for s in SPLITS for i in man[c]["replicates"][str(r)]["ids"][s]}
        docs = set()
        for r in REPS:
            docs |= set(pd.read_parquet(src(1, f"data/docs_{c}_r{r}.parquet"), columns=["doc_id"]).doc_id.tolist())
        assert docs <= u1, "exp1 dev/test documents not all in the manifest ids"
        used[("exp1", c)] = u1
        used[("exp2", c)] = {i for r in REPS for s in SPLITS for i in d2[c][str(r)][s]}
        used[("exp3", c)] = {i for r in REPS for s in SPLITS for i in d3[c][f"r{r}"][s]}
    used[("exp1 pilot list", "wikitext")] = set(man["wikitext"]["pilot_ids"])
    used[("exp2 pilot list", "wikitext")] = set(d2["wikitext_pilot"])
    used[("exp3 pilot list", "wikitext")] = set(read_json(3, "data/pilot_wikitext_ids.json"))
    rows = []
    for (who, c), ids in used.items():
        ov = len(ids & set(res[c]))
        rows.append((who, c, len(ids), len(res[c]), ov, "traceability"))
        val(who, c, "reserved ids vs ids used", "overlap", ov, "id lists", "ids")
    o = pd.DataFrame(rows, columns=["experiment", "corpus", "n_ids_used", "n_reserved", "n_overlap", "status"])
    t2 = task.table("task13_reserved_overlap", o, sources=["experiment_3/data/reserved_*_ids.json",
                    "experiment_1/results/data_manifest.json", "experiment_1/data/docs_*.parquet",
                    "experiment_2/data/doc_ids.json", "experiment_3/data/splits.json"], columns=", ".join(o.columns),
                    intervals=False, note="used = train, development and test ids of all 5 replicates")
    same13 = all(used[("exp1", c)] == used[("exp3", c)] for c in CORPORA)
    w_eq = set(res["wikitext"]) == set(d2["wikitext_unused"]) == set(man["wikitext"]["reserved_ids"])
    facts = [f"{r.experiment}: frozen prediction file SHA-256 {r.sha256} {'matches' if r.match else 'DOES NOT match'} the "
             f"expected value (from {r.expected_from})." for r in h.itertuples()]
    facts += [
        "A matching hash shows the file is the one referred to; it does not by itself prove when it was written.",
        f"Reserved, unused text: {len(res['wikitext']):,} WikiText-103 articles and {len(res['gutenberg']):,} Gutenberg books.",
        "Id scheme, checked in the three preparation scripts: a WikiText id is the 0-based article index in heading order "
        "over the two raw training files (same heading pattern); a Gutenberg id is the dataset's text_id. The schemes are "
        "comparable" + ("" if rev3 else " (experiment 3's script does not pin the dataset revisions that experiments 1 and "
                        "2 pin; the article count 29,443 is asserted)") + ".",
    ]
    facts += [f"{r.experiment}, {r.corpus}: {r.n_ids_used:,} ids, {r.n_overlap} of them in the reserved list."
              for r in o.itertuples()]
    facts += [
        f"Experiments 1 and 3 used {'identical' if same13 else 'different'} document id sets.",
        f"The WikiText reserved list is {'identical' if w_eq else 'NOT identical'} to the unused lists of experiments 1 and 2.",
        "The later (round-2) experiments are the ones that consume this reserved text; this evaluation read only the id lists.",
    ]
    task.sentence(key="traceability", section=13, report_sentence=None, status="missing content", level="value",
                  facts=facts, tables=[t1, t2], sources=["experiment_1/results/predictions_frozen.md",
                  "experiment_2/frozen_predictions_2026-12-23.json", "experiment_3/results/predictions_frozen.md",
                  "experiment_3/data/reserved_wikitext_ids.json", "experiment_3/data/reserved_gutenberg_ids.json"])
    task.save()


if __name__ == "__main__":
    run()
