"""Task 4: statements about how the numbers were produced (interpolation, data revisions, checks, ...)."""
import re

from common import *

E1, E2, E3 = "experiment_1", "experiment_2", "experiment_3"
LABEL = {1: E1, 2: E2, 3: E3}


def lines(exp, relpath, pattern, flags=0):
    out = [(i, l.strip()) for i, l in enumerate(src(exp, relpath).read_text(errors="replace").splitlines(), 1)
           if re.search(pattern, l, flags)]
    return out


def cite(exp, relpath, pattern, first=False):
    found = lines(exp, relpath, pattern)
    assert found, f"not found: experiment {exp} {relpath} {pattern}"
    return [f"experiment_{exp}/{relpath}:{i}: {l}" for i, l in (found[:1] if first else found)]


def run():
    task = Task(4, "provenance")
    interpolation(task)
    revisions(task)
    midpoints(task)
    checks(task)
    witten_bell(task)
    training_size(task)
    task.save()


def interpolation(task):
    code = (cite(1, "analyze.py", r"^def crossings") + cite(1, "analyze.py", r"a = 0\.0 if x0 == x1 else") +
            cite(1, "analyze.py", r"^def blend") + cite(1, "analyze.py", r"return float\(sum\(w \* p\[field\]") +
            cite(2, "core.py", r"lam = 0\.0 if s0 == s1") + cite(2, "core.py", r"linearly in ln S") +
            cite(3, "src/analyze.py", r"^def match_size") + cite(3, "src/analyze.py", r"w = 0\.0 if lo\[.S.\]", True) +
            cite(3, "src/analyze.py", r"c\[k\] = None if a is None") + cite(3, "src/analyze.py", r"PchipInterpolator") +
            cite(3, "src/analyze.py", r"^def interpolation_robustness"))
    task.extra["interpolation_code"] = code
    hits = {}
    for exp in (1, 2, 3):
        files = sorted(p for p in EXP[exp].rglob("*.py") if ".venv" not in p.parts and "site-packages" not in p.parts)
        hits[exp] = [str(p.relative_to(EXP[exp])) for p in files
                     if "pchip" in p.read_text(errors="replace").lower()]
        for f in hits[exp]:
            src(exp, f)
        task.value(experiment=LABEL[exp], corpus="both", setting="code", quantity=".py files mentioning PCHIP",
                   value=", ".join(hits[exp]) or "none", source_file="*.py", columns="text search",
                   expected="none" if exp < 3 else None, report="PCHIP used for matched sizes")
    robust = read_csv(3, "results/interpolation_robustness.csv")
    prim = robust[robust.quantity == "G"]
    biggest = float(pd.to_numeric(prim["diff"], errors="coerce").abs().max())
    task.value(experiment=E3, corpus="both", setting="robustness check", quantity="max |PCHIP - linear| for G",
               value=biggest, source_file="results/interpolation_robustness.csv", columns="diff (quantity=G)")
    facts = ["All three experiments match model size by linear interpolation in ln S (S = stored n-grams) between "
             "neighbouring vocabulary sizes, not by PCHIP.",
             "experiment 1: analyze.py crossings() computes a = (ln B - ln S_lo)/(ln S_hi - ln S_lo) and blend() takes "
             "the weighted sum.",
             "PCHIP appears only in experiment 3, as a robustness check of the linear values (src/analyze.py "
             "interpolation_robustness, with its test and re-derivation scripts); it does not produce the reported "
             "numbers.",
             f"In experiment 3 the PCHIP and linear gaps differ by at most {biggest:.4f} bits.",
             "Matching is at equal n-gram order only for the fixed-order contrasts."] + code
    for key, q in (("pchip_method", "<<Models were compared at the same n-gram order and the same number of stored "
                    "n-grams, using PCHIP interpolation across vocabulary sizes to hit the target budget exactly.>>"),
                   ("pchip_relies", "<<The matched-size comparisons rely on PCHIP interpolation between vocabulary "
                    "sizes.>>")):
        task.sentence(key=key, section=3, report_sentence=q, status="wrong" if key == "pchip_relies" else "partly wrong",
                      level="value", facts=facts, tables=[],
                      sources=[rel(1, "analyze.py"), rel(2, "core.py"), rel(3, "src/analyze.py"),
                               rel(3, "results/interpolation_robustness.csv")])


def revisions(task):
    rows = []

    def add(exp, where, corpus, rev, kind):
        rows.append(dict(experiment=LABEL[exp], corpus=corpus, revision=rev, record=where, kind=kind))

    for exp, relpath, pats in ((1, "config.py", {"wikitext": r'^WIKITEXT_REVISION = "(\w{40})"',
                                                 "gutenberg": r'^GUTENBERG_REVISION = "(\w{40})"'}),
                               (2, "prep_data.py", {"wikitext": r'^WIKI_REVISION = "(\w{40})"',
                                                    "gutenberg": r'^GUT_REVISION = "(\w{40})"'})):
        text = src(exp, relpath).read_text()
        for c, p in pats.items():
            add(exp, relpath, c, re.search(p, text, re.M).group(1), "pinned in code")
    man = read_json(1, "results/data_manifest.json")
    for c in CORPORA:
        add(1, "results/data_manifest.json", c, man["corpora"][c]["source"]["snapshot"], "recorded at download")
    # Experiment 3's download log is a .log file, which is not published: the revisions are read from a copy
    # kept in inputs/, and checked against the log itself wherever the log is present.
    copy = json.loads((WS / "inputs" / "exp3_download_revisions.json").read_text())
    log = EXP[3] / "logs" / "download.log"
    if log.exists():
        assert sha256(log) == copy["source_sha256"], "inputs/exp3_download_revisions.json is out of date"
    for c in CORPORA:
        for rev in copy[c]:
            add(3, "logs/download.log", c, rev, "recorded at download (not pinned in src/prepare_data.py)")
    t = pd.DataFrame(rows)
    t["status"] = "from stored records"
    task.table("t4b_dataset_revisions", t, sources=[rel(1, "config.py"), rel(1, "results/data_manifest.json"),
                                                     rel(2, "prep_data.py"), rel(3, "logs/download.log")],
               columns="revision constants, corpora.*.source.snapshot, snapshot paths in the download log",
               intervals=False)
    for (exp, c), g in t.groupby(["experiment", "corpus"]):
        task.value(experiment=exp, corpus=c, setting="data", quantity="dataset revision (first 8 characters)",
                   value=" ".join(sorted({r[:8] for r in g.revision})),
                   expected="b08601e0" if c == "wikitext" else "28973b04", report="28973b04",
                   source_file="; ".join(g.record), columns="revision")
    w = sorted(set(t[t.corpus == "wikitext"].revision))
    g = sorted(set(t[t.corpus == "gutenberg"].revision))
    facts = [f"WikiText (Salesforce/wikitext) revision recorded by all three experiments: {', '.join(w)}.",
             f"Gutenberg (sedthh/gutenberg_english) revision recorded by all three experiments: {', '.join(g)}.",
             "The report gives the Gutenberg revision (28973b04) as the WikiText snapshot; that part is wrong. The "
             "Gutenberg revision is right.",
             "Experiment 3 does not pin revisions in code; they are known from its download log."]
    task.sentence(key="corpora_revisions", section=3, status="partly wrong", level="value",
                  report_sentence="<<Corpora: WikiText-103 (Salesforce/wikitext, snapshot 28973b04) and Project "
                                  "Gutenberg (gutenberg_english, snapshot 28973b04f28f)>>", facts=facts,
                  tables=["tables/t4b_dataset_revisions.csv"],
                  sources=[rel(1, "config.py"), rel(1, "results/data_manifest.json"), rel(2, "prep_data.py"),
                           rel(3, "logs/download.log")])


def midpoints(task):
    path = "results/interp_sensitivity.csv"
    d = read_csv(1, path)
    d = d[d.smoother == "kn"]
    t = d[["corpus", "contrast", "original_grid_mean_gap_bits", "original_grid_ci95_low", "original_grid_ci95_high",
           "original_grid_verdict", "all_units_mean_gap_bits", "all_units_ci95_low", "all_units_ci95_high",
           "all_units_verdict", "mean_gap_difference_bits"]].copy()
    t["status"] = "post hoc"
    task.table("t4c_midpoint_sensitivity", t, sources=[rel(1, path)],
               columns="original_grid_* = without added midpoints; all_units_* = with them; difference = with - without")
    for r in t.dropna(subset=["mean_gap_difference_bits"]).itertuples():
        task.recomputed(f"midpoint difference {r.corpus} {r.contrast}",
                        r.all_units_mean_gap_bits - r.original_grid_mean_gap_bits, r.mean_gap_difference_bits)
    i = t.set_index(["corpus", "contrast"])
    w, g = i.loc[("wikitext", "fixed_n2_B20000")], i.loc[("gutenberg", "fixed_n2_B20000")]
    for c, x, eo, ea in (("wikitext", w, "-0.062", "-0.087"), ("gutenberg", g, "+0.017", "-0.018")):
        for q, v, e in (("gap without midpoints", x.original_grid_mean_gap_bits, eo),
                        ("gap with midpoints", x.all_units_mean_gap_bits, ea),
                        ("shift (with - without)", x.mean_gap_difference_bits, None)):
            task.value(experiment=E1, corpus=c, setting="order 2 / 20000", quantity=q, value=float(v), expected=e,
                       source_file=path, columns="original_grid_mean_gap_bits, all_units_mean_gap_bits")
    changed = t[t.original_grid_verdict != t.all_units_verdict]
    facts = [f"{c}, order 2 / 20,000: without midpoints {x.original_grid_mean_gap_bits:+.3f} "
             f"({x.original_grid_verdict}), with midpoints {x.all_units_mean_gap_bits:+.3f} ({x.all_units_verdict}); "
             f"shift {x.mean_gap_difference_bits:+.3f}." for c, x in (("wikitext", w), ("gutenberg", g))]
    facts += ["Adding midpoints moved the order-2 / 20,000 gaps DOWN in both corpora (towards BPE).",
              "On Gutenberg the sign of the mean changes (the verdict stays undecided).",
              f"Contrasts whose verdict changes with midpoints: {len(changed)}."]
    src_ = [rel(1, path)]
    task.sentence(key="midpoint_shift_wikitext", section=3, status="confirmed", level="value",
                  report_sentence="<<The order-2/20,000 gap on WikiText moved from -0.062 to -0.087 after adding "
                                  "midpoints, a shift of 0.025 bits that does not change the result>>",
                  facts=facts, tables=["tables/t4c_midpoint_sensitivity.csv"], sources=src_)
    task.sentence(key="midpoint_shift_direction", section=3, status="wrong", level="value",
                  report_sentence="<<midpoint vocabulary sizes were added, moving the order-2/20,000 gaps up by about "
                                  "0.035 bits.>>",
                  facts=facts + ["The shift of about 0.035 bits is Gutenberg's; WikiText's is about 0.025 bits; both "
                                 "are downward."], tables=["tables/t4c_midpoint_sensitivity.csv"], sources=src_)


def checks(task):
    path = "results/checks.json"
    d = read_json(1, path)
    failed = [k for k, v in d.items() if v.get("pass") is False]
    task.value(experiment=E1, corpus="both", setting="checks.json", quantity="number of checks", value=len(d),
               expected="25", tol=0, report="22", source_file=path, columns="top-level entries")
    task.value(experiment=E1, corpus="both", setting="checks.json", quantity="checks with pass=false",
               value=len(failed), expected="3", tol=0, report="3", source_file=path, columns="pass")
    t = pd.DataFrame([dict(check=k, passed=v.get("pass"), value=str(v.get("value")), limit=str(v.get("limit")))
                      for k, v in d.items()])
    t["value"] = t.value.str.replace("#", "no.").str.slice(0, 120)
    t["limit"] = t.limit.str.slice(0, 120)
    t["status"] = "from stored results"
    task.table("t4d_checks", t, sources=[rel(1, path)], columns="key, pass, value, limit", intervals=False)
    facts = [f"experiment 1 results/checks.json has {len(d)} entries; {len(failed)} have pass=false: "
             f"{', '.join(failed)}; {sum(v.get('pass') is True for v in d.values())} pass."]
    facts += [f"{k}: value {str(d[k].get('value'))[:200]}, limit {d[k].get('limit')}." for k in failed]
    meaning = {"kn_dev_worse_than_wb": "a FRACTION of (model, order) cells where tuned Kneser-Ney had higher dev cross-entropy "
                                       "than Witten-Bell (not a difference in bits)",
               "incomplete_contrasts": "number of primary contrasts that could not be completed",
               "interpolation_check": "maximum interpolation error in bits"}
    facts += [f"{k} is {meaning[k]}." for k in failed if k in meaning]
    task.sentence(key="checks_count", section=3, status="partly wrong", level="value",
                  report_sentence="<<Three of 22 checks failed.>>", facts=facts, tables=["tables/t4d_checks.csv"],
                  sources=[rel(1, path)])


def witten_bell(task):
    path = "results/primary_contrasts.csv"
    d = read_csv(1, path)
    k = d[d.smoother == "kn"].set_index(["corpus", "contrast"])
    w = d[d.smoother == "wb"].set_index(["corpus", "contrast"]).loc[k.index]
    t = pd.DataFrame({"kn_gap": k.mean_gap_bits, "wb_gap": w.mean_gap_bits,
                      "abs_difference": (w.mean_gap_bits - k.mean_gap_bits).abs(), "kn_verdict": k.verdict,
                      "wb_verdict": w.verdict}).reset_index()
    t["verdict_differs"] = t.kn_verdict != t.wb_verdict
    t["status"] = "from stored results"
    task.table("t4e_witten_bell", t, sources=[rel(1, path)],
               columns="mean_gap_bits and verdict for smoother=kn and smoother=wb, every contrast")
    top = t.loc[t.abs_difference.idxmax()]
    task.value(experiment=E1, corpus=top.corpus, setting=top.contrast, quantity="max |WB - KN| gap",
               value=float(top.abs_difference), expected="0.011", report="at most 0.002", source_file=path,
               columns="mean_gap_bits")
    task.value(experiment=E1, corpus=top.corpus, setting=top.contrast, quantity="KN gap at the max",
               value=float(top.kn_gap), expected="+0.026", source_file=path, columns="mean_gap_bits")
    task.value(experiment=E1, corpus=top.corpus, setting=top.contrast, quantity="WB gap at the max",
               value=float(top.wb_gap), expected="+0.037", source_file=path, columns="mean_gap_bits")
    diff = t[t.verdict_differs]
    over = int((t.abs_difference > 0.002).sum())
    task.value(experiment=E1, corpus="both", setting="all contrasts", quantity="contrasts whose verdict text differs",
               value=len(diff), source_file=path, columns="verdict")
    task.value(experiment=E1, corpus="both", setting="all contrasts", quantity="contrasts with |WB - KN| > 0.002",
               value=over, source_file=path, columns="mean_gap_bits")
    signs = int((np.sign(t.kn_gap) != np.sign(t.wb_gap)).where(t.kn_gap.notna(), False).sum())
    facts = [f"Largest |WB - KN| over {int(t.abs_difference.notna().sum())} evaluable experiment 1 contrasts is "
             f"{top.abs_difference:.4f} bits ({top.corpus} {top.contrast}: KN {top.kn_gap:+.3f}, WB {top.wb_gap:+.3f}).",
             f"{over} contrasts differ by more than 0.002 bits.",
             f"Contrasts whose mean changes sign: {signs}.",
             "Verdict text differs in: " + ("; ".join(f"{r.corpus} {r.contrast}: KN '{r.kn_verdict}', WB "
                                                     f"'{r.wb_verdict}'" for r in diff.itertuples()) or "none") + ".",
             "No difference in direction; the stated 0.002-bit bound is wrong."]
    task.sentence(key="witten_bell_same", section=3, status="partly wrong", level="value",
                  report_sentence="<<Witten-Bell smoothing gives the same result in every cell: the gaps differ by at "
                                  "most 0.002 bits from their Kneser-Ney counterparts.>>", facts=facts,
                  tables=["tables/t4e_witten_bell.csv"], sources=[rel(1, path)])


def training_size(task):
    path = "results/training_size.csv"
    d = read_csv(1, path)
    d = d[d.smoother == "kn"]
    rows = []
    for r in d.itertuples():
        rec = r._asdict()
        row = dict(corpus=r.corpus, contrast=r.contrast)
        for tag, name in (("small_training", "w500k"), ("large_training", "w5M")):
            n = rec[f"{tag}_n_replicates"]
            row[f"{name}_n"] = int(n)
            for k, col in (("gap", "mean_gap_bits"), ("ci95_lo", "ci95_low"), ("ci95_hi", "ci95_high")):
                row[f"{name}_{k}"] = rec[f"{tag}_{col}"]
        rows.append(row)
        reps = [getattr(r, f"small_training_gap_bits_rep{i}") for i in REPS]
        st = interval(reps)
        if st["n"] == 5:
            task.recomputed(f"500k {r.corpus} {r.contrast}", st["mean"], r.small_training_mean_gap_bits)
    t = pd.DataFrame(rows)
    t["status"] = "post hoc"
    task.table("t4f_training_size", t, sources=[rel(1, path)],
               columns="small_training_* (500,000 words) and large_training_* (5,000,000 words): n, mean_gap_bits, ci95",
               note="A blank gap means the budget is not attainable.")
    i = t.set_index(["corpus", "contrast"])
    cells = (("wikitext", "fixed_n2_B50000", "w5M_gap", "+0.145"), ("wikitext", "fixed_n2_B50000", "w500k_gap", "+0.026"),
             ("wikitext", "fixed_n2_B20000", "w500k_gap", "+0.249"), ("wikitext", "fixed_n2_B20000", "w5M_gap", "-0.087"))
    for c, con, col, e in cells:
        task.value(experiment=E1, corpus=c, setting=con, quantity=col, value=float(i.loc[(c, con), col]), expected=e,
                   source_file=path, columns="mean_gap_bits")
    g50 = i.loc[("gutenberg", "fixed_n2_B50000")]
    task.value(experiment=E1, corpus="gutenberg", setting="fixed_n2_B50000", quantity="replicates attainable at 500k",
               value=int(g50.w500k_n), expected="0", tol=0, source_file=path, columns="small_training_n_replicates")
    facts = [f"{r.corpus} {r.contrast}: 500k words " + (f"{r.w500k_gap:+.3f} [{r.w500k_ci95_lo:+.3f}, "
             f"{r.w500k_ci95_hi:+.3f}]" if r.w500k_n == 5 else "not attainable") + "; 5M words " +
             (f"{r.w5M_gap:+.3f} [{r.w5M_ci95_lo:+.3f}, {r.w5M_ci95_hi:+.3f}]" if r.w5M_n == 5 else "not attainable") + "."
             for r in t.itertuples()]
    facts += ["The shrinkage at order 2 / 50,000 (+0.145 to +0.026) is a WikiText result only; Gutenberg at 50,000 "
              "cannot be reached with 500,000 training words." if g50.w500k_n == 0 else
              "Gutenberg 50,000 is attainable with 500,000 words.",
              "At 20,000 stored n-grams and order 2 the WikiText gap changes sign with training size (positive at 500k, "
              "negative at 5M); on Gutenberg it is clearly positive at 500k and near zero (undecided) at 5M."]
    # the two recomputed numbers, not typed-in ones
    facts[-2] = facts[-2].replace("(+0.145 to +0.026)", f"({i.loc[('wikitext','fixed_n2_B50000'),'w5M_gap']:+.3f} at 5M "
                                  f"words to {i.loc[('wikitext','fixed_n2_B50000'),'w500k_gap']:+.3f} at 500k)")
    task.sentence(key="training_size_50k", section=3, status="partly wrong", level="finding",
                  report_sentence="<<The order-2 gap at 50,000 remains positive (unigram better) but the gap shrinks "
                                  "from +0.145 to +0.026.>>", facts=facts, tables=["tables/t4f_training_size.csv"],
                  sources=[rel(1, path)])


if __name__ == "__main__":
    run()
