"""Task 11: why experiments 1 and 3 give different gaps at the same settings (reads only, arithmetic only)."""
from __future__ import annotations

import ast
import json
import math
import re

import numpy as np
import pandas as pd

from common import CORPORA, EXP, REPS, Task, interval, read_csv, read_json, src

TOKS = ("bpe", "unigram")
CELLS = ((2, 20000), (2, 50000), (3, 200000))
V1_GRID_NAME = "V_GRID"


def exp1_vgrid() -> list[int]:
    tree = ast.parse(src(1, "config.py").read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "Config":
            kw = {k.arg: k.value for k in node.keywords}
            if ast.literal_eval(kw["MODE"]) == "full":
                return list(ast.literal_eval(kw["V_GRID"]))
    raise RuntimeError("V_GRID not found")


def spm_args(exp: int, relpath: str) -> dict[str, str]:
    """Keywords of the `args = dict(...)` call handed to SentencePieceTrainer.train (source text)."""
    for node in ast.walk(ast.parse(src(exp, relpath).read_text())):
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "args" \
                and isinstance(node.value, ast.Call):
            return {k.arg or "**": ast.unparse(k.value) for k in node.value.keywords}
    raise RuntimeError("training call not found")


def load_exp1() -> dict:
    """(corpus, rep, tok) -> {V: {n: point}} from main-variant units; also meta per unit."""
    pts, meta = {}, {}
    udir = EXP[1] / "results" / "units"
    for f in sorted(udir.glob("*_main.npz")):
        with np.load(src(1, f"results/units/{f.name}"), allow_pickle=False) as z:
            m = json.loads(str(z["meta"]))
            orders, S = z["orders"].tolist(), z["S"]
            ct, cd = z["ce_test"], z["ce_dev"]
            m["tune_flags"] = [str(x) for x in z["tune_flag"].tolist()]
            key = (m["corpus"], m["rep"], m["tok"])
            meta[(*key, m["V_requested"])] = m
            pts.setdefault(key, {})[m["V_requested"]] = {
                n: {"V": m["V_requested"], "S": float(S[j]), "CE": float(ct[0, j]), "CE_dev": float(cd[0, j]),
                    "origin": "exp1"} for j, n in enumerate(orders)}
    return {"pts": pts, "meta": meta}


def match(points: list[dict], budget: float, grid: list[int] | None = None) -> dict | None:
    """Matched-size rule: linear in ln S between neighbouring V straddling the budget; lowest dev CE wins.

    `grid` reproduces experiment 1's extra rule (skip a pair with an absent configured V between them).
    """
    pts = sorted(points, key=lambda p: p["V"])
    found = []
    for lo, hi in zip(pts, pts[1:]):
        if grid is not None and any(lo["V"] < v < hi["V"] for v in grid):
            continue
        if (lo["S"] - budget) * (hi["S"] - budget) > 0:
            continue
        a = 0.0 if lo["S"] == hi["S"] else (math.log(budget) - math.log(lo["S"])) / (
            math.log(hi["S"]) - math.log(lo["S"]))
        found.append({"CE": (1 - a) * lo["CE"] + a * hi["CE"], "CE_dev": (1 - a) * lo["CE_dev"] + a * hi["CE_dev"],
                      "V_lo": lo["V"], "V_hi": hi["V"], "a": a})
    return min(found, key=lambda c: c["CE_dev"]) if found else None


def gaps(series: dict, corpus: str, n: int, B: int, grid: list[int] | None = None) -> list[float]:
    out = []
    for rep in REPS:
        b, u = (match(series.get((corpus, rep, t, n), []), B, grid) for t in TOKS)
        out.append(b["CE"] - u["CE"] if b and u else float("nan"))
    return out


def fmt(s: dict) -> str:
    return f"{s['mean']:+.4f} [{s['ci95_lo']:+.4f}, {s['ci95_hi']:+.4f}]" if s["n"] else "not evaluable"


def zero_in(s: dict) -> bool:
    return s["ci95_lo"] <= 0 <= s["ci95_hi"]


def run() -> None:
    task = Task(11, "experiment_disagreement")
    V1 = exp1_vgrid()
    g3 = read_csv(3, "results/grid.csv")
    g3p = g3[(g3.type == "grid") & g3.condition.isin(["bpe_native", "unigram_native"])]
    e1 = load_exp1()
    pts1, meta1 = e1["pts"], e1["meta"]

    # ---------------- (a) settings
    mids = {c: sorted({k[3] for k in meta1 if k[0] == c and k[2] in TOKS and k[3] not in V1}) for c in CORPORA}
    V3 = {c: sorted(int(v) for v in g3p[g3p.corpus == c].V_req.unique()) for c in CORPORA}
    base = [150, 250, 400, 700, 1200, 2000, 3500, 6000]
    for c in CORPORA:
        task.value(experiment="exp3", corpus=c, setting="vocabulary grid", quantity="V_req values",
                   value=",".join(map(str, V3[c])),
                   expected=",".join(map(str, base + ([9000] if c == "gutenberg" else []))),
                   source_file="experiment_3/results/grid.csv", columns="V_req, condition=*_native")
        task.value(experiment="exp1", corpus=c, setting="vocabulary grid", quantity="added midpoint V",
                   value=",".join(map(str, mids[c])), source_file="experiment_1/results/units",
                   columns="meta.V_requested not in V_GRID, variant main")
    task.value(experiment="exp1", corpus="both", setting="vocabulary grid", quantity="V_GRID",
               value=",".join(map(str, V1)), source_file="experiment_1/config.py", columns="CONFIGS full V_GRID")

    p1 = src(1, "results/predictions_frozen.md").read_text()
    p2 = read_json(2, "frozen_predictions_2026-12-23.json")
    p3 = src(3, "results/predictions_frozen.md").read_text()
    src(3, "src/analyze.py"), src(1, "analyze.py")
    checks = [
        ("exp1", "rule: 90% interval within +/-0.02 gives equivalent", "[-0.02, +0.02]" in p1),
        ("exp1", "rule: else Holm over 6 per corpus", "6 primary contrasts within one corpus" in p1),
        ("exp2", "rule: Holm over 9 contrasts per corpus", "Holm over the 9 contrasts" in p2["multiplicity"]),
        ("exp3", "rule: Holm over 9 tests per corpus of the decomposition terms", "Holm correction over the 9 primary tests" in p3),
        ("exp3", "rule: non-primary quantities (G included) judged by the 95% interval", "non-primary: 95% CI excludes 0" in p3),
    ]
    for e, q, ok in checks:
        task.value(experiment=e, corpus="both", setting="frozen prediction file", quantity=q,
                   value="yes" if ok else "no", expected="yes",
                   source_file=f"experiment_{e[-1]}/predictions", columns="text")

    n1 = src(1, "ngram.py").read_text()
    n3 = src(3, "src/ngram.py").read_text()
    assert "BOUNDS = ((1e-6, 1.0), (1e-6, 2.0), (1e-6, 3.0))" in n1
    assert "_UPPER = np.array([1.0, 2.0, 3.0])" in n3 and "_LOWER = 1e-6" in n3
    assert '"maxfun": 150' in n3 and "maxfun=MAXFUN" in src(1, "run_units.py").read_text()
    n_flag1 = sum(f != "" for m in meta1.values() if m["tok"] in TOKS for f in m["tune_flags"])
    n_cells1 = sum(len(m["tune_flags"]) for m in meta1.values() if m["tok"] in TOKS)
    opt3 = g3p[g3p.smoothing == "kn"].optimiser.value_counts().to_dict()
    settings = pd.DataFrame([
        ("vocabulary grid", " ".join(map(str, V1)) + "; midpoints added after the interpolation check: WikiText "
         + " ".join(map(str, mids["wikitext"])) + ", Gutenberg " + " ".join(map(str, mids["gutenberg"])),
         "WikiText " + " ".join(map(str, V3["wikitext"])) + "; Gutenberg " + " ".join(map(str, V3["gutenberg"]))),
        ("matched-size interpolation", "linear in ln S between neighbouring V; lowest interpolated dev CE if several; "
         "no extrapolation; skips a pair with an absent configured V between", "linear in ln S between neighbouring "
         "V_req; lowest interpolated dev CE if several; no extrapolation; no skip rule"),
        ("discount tuning", "L-BFGS-B with gradient on dev CE, maxfun 150, bounds (1e-6,1),(1e-6,2),(1e-6,3), start "
         "Chen-Goodman closed form; fallback restart from (0.5,1,1.5), then Powell maxfev 4000; flagged "
         f"(unit,order) cells in main units: {n_flag1} of {n_cells1}",
         "L-BFGS-B with gradient on dev CE, maxfun 150, same bounds, start Chen-Goodman closed form, best evaluated "
         "point kept; fallback Powell maxfev 150; optimiser column of native KN rows: "
         + ", ".join(f"{k} {v}" for k, v in opt3.items())),
        ("verdict rule", "90% interval within +/-0.02 = equivalent; else Holm (6 contrasts per corpus) p<0.05; else "
         "undecided", "90% interval within +/-0.02 = equivalent; else Holm (9 decomposition-term tests per corpus) for "
         "terms, 95% interval excluding 0 for G; Witten-Bell sign flip = undecided"),
    ], columns=["item", "experiment_1", "experiment_3"])
    ta = task.table("task11a_settings", settings,
                    sources=["experiment_1/config.py", "experiment_1/analyze.py", "experiment_1/ngram.py",
                             "experiment_1/results/predictions_frozen.md", "experiment_3/results/grid.csv",
                             "experiment_3/src/analyze.py", "experiment_3/src/ngram.py",
                             "experiment_3/results/predictions_frozen.md"],
                    columns="item, experiment_1, experiment_3", intervals=False,
                    note="experiment 2's frozen file uses Holm over 9 contrasts per corpus")

    # ---------------- (b) data
    h3 = read_json(3, "data/train_hashes.json")
    rows = []
    for c in CORPORA:
        for r in REPS:
            hs = {m["train_sha256"] for k, m in meta1.items() if k[0] == c and k[1] == r}
            tr = pd.read_parquet(src(1, f"data/counts_{c}_r{r}_train.parquet"))
            tr = tr.sort_values("word", kind="stable")
            tr = tr[tr["count"] > 0]
            import hashlib
            mine = hashlib.sha256("".join(f"{w}\t{int(n)}\n" for w, n in zip(tr["word"], tr["count"])).encode()).hexdigest()
            h1 = hs.pop() if len(hs) == 1 else "inconsistent"
            rows.append((c, r, h1, h3[f"{c}_r{r}"], mine, h1 == h3[f"{c}_r{r}"] == mine))
    hdf = pd.DataFrame(rows, columns=["corpus", "replicate", "exp1_train_sha256", "exp3_train_sha256",
                                      "recomputed_from_exp1_counts", "all_match"])
    n_hash = int(hdf.all_match.sum())
    task.value(experiment="exp1 vs exp3", corpus="both", setting="training tables", quantity="n matching train hashes",
               value=n_hash, expected="10", tol=0, source_file="experiment_1/results/units; experiment_3/data/train_hashes.json",
               columns="meta.train_sha256; hash values")
    task.metrics["n_train_hashes_matching"] = n_hash
    hash_code_ok = ('for w, c in zip(tr_words, tr_counts.tolist())' in src(1, "run_units.py").read_text()
                    and 'for w, c in sorted(train_counter.items())' in src(3, "src/prepare_data.py").read_text())
    task.value(experiment="exp1 vs exp3", corpus="both", setting="training tables",
               quantity="both hash word TAB count NEWLINE over alphabetical words",
               value="yes" if hash_code_ok else "no", expected="yes",
               source_file="experiment_1/run_units.py; experiment_3/src/prepare_data.py", columns="code")
    tb = task.table("task11b_train_hashes", hdf, sources=["experiment_1/results/units", "experiment_1/data/counts_*_train.parquet",
                    "experiment_3/data/train_hashes.json"], columns=", ".join(hdf.columns), intervals=False)

    # ---------------- (c) V = 150
    rows = []
    for c in CORPORA:
        for r in REPS:
            for t in TOKS:
                for n in (1, 2, 3):
                    a = pts1[(c, r, t)][150][n]
                    q = g3p[(g3p.corpus == c) & (g3p.rep == r) & (g3p.condition == f"{t}_native") & (g3p.V_req == 150)
                            & (g3p.n == n) & (g3p.smoothing == "kn")]
                    assert len(q) == 1
                    b = q.iloc[0]
                    rows.append((c, r, t, n, a["CE"], b.CE, b.CE - a["CE"], int(a["S"]), int(b.S), int(b.S - a["S"]),
                                 meta1[(c, r, t, 150)]["V_actual"], int(b.V)))
    v150 = pd.DataFrame(rows, columns=["corpus", "replicate", "tokenizer", "order", "exp1_CE", "exp3_CE",
                                       "exp3_minus_exp1_CE", "exp1_S", "exp3_S", "exp3_minus_exp1_S",
                                       "exp1_V_actual", "exp3_V_actual"])
    mce = float(v150.exp3_minus_exp1_CE.abs().max())
    mS = int(v150.exp3_minus_exp1_S.abs().max())
    for q, v in (("max |CE exp3 - exp1| at V=150 (bits)", mce), ("max |S exp3 - exp1| at V=150", mS)):
        task.value(experiment="exp1 vs exp3", corpus="both", setting="V=150 orders 1-3 both tokenizers", quantity=q,
                   value=v, source_file="experiment_1/results/units; experiment_3/results/grid.csv",
                   columns="ce_test[0,j], S[j]; CE, S")
    task.metrics["max_abs_ce_diff_at_v150_bits"] = mce
    task.metrics["max_abs_S_diff_at_v150"] = mS
    tc = task.table("task11c_ce_at_v150", v150, sources=["experiment_1/results/units/*_V150_main.npz",
                    "experiment_3/results/grid.csv"], columns=", ".join(v150.columns), intervals=False,
                    note="Kneser-Ney; native segmentation; S = stored n-grams")

    y = read_csv(3, "results/yardsticks.csv")
    y = y[(y.kind == "char_baseline") & (y.smoothing == "kn")]
    rows = []
    for c in CORPORA:
        units = []
        for r in REPS:
            with np.load(src(1, f"results/units/{c}_r{r}_char_V27_main.npz"), allow_pickle=False) as z:
                units.append((z["orders"].tolist(), z["ce_test"][0].copy(), z["S"].copy()))
        for n in sorted(int(x) for x in y[y.corpus == c].n.unique()):
            a = float(np.mean([u[1][u[0].index(n)] for u in units]))
            aS = float(np.mean([u[2][u[0].index(n)] for u in units]))
            yy = y[(y.corpus == c) & (y.n == n)].set_index("name").value
            rows.append((c, n, a, float(yy["CE"]), float(yy["CE"]) - a, aS, float(yy["S"])))
    ch = pd.DataFrame(rows, columns=["corpus", "order", "exp1_char_CE", "exp3_char_CE", "exp3_minus_exp1",
                                     "exp1_char_S", "exp3_char_S"])
    mch = float(ch.exp3_minus_exp1.abs().max())
    task.value(experiment="exp1 vs exp3", corpus="both", setting="character model, orders " + f"1-{ch.order.max()}",
               quantity="max |mean CE exp3 - exp1| (bits)", value=mch,
               source_file="experiment_1/results/units; experiment_3/results/yardsticks.csv", columns="ce_test[0]; value")
    tc2 = task.table("task11c_char_model", ch, sources=["experiment_1/results/units/*_char_V27_main.npz",
                     "experiment_3/results/yardsticks.csv"], columns=", ".join(ch.columns), intervals=False,
                     note="Kneser-Ney, mean over 5 replicates")

    a1, a3 = spm_args(1, "tok.py"), spm_args(3, "src/tok.py")
    a1.pop("**", None), a3.pop("**", None)
    same_expr = {"input": "path of the tsv file", "model_prefix": "output path", "vocab_size": "V + 1",
                 "model_type": "bpe or unigram"}
    rows = []
    for k in list(dict.fromkeys([*a1, *a3])):
        v1, v3 = a1.get(k, "not set"), a3.get(k, "not set")
        if k in ("input", "model_prefix"):
            v1 = v3 = same_expr[k]
        elif k == "model_type":
            v1 = v3 = same_expr[k]
        elif k == "vocab_size":
            assert v1 == "vocab_size" and v3 == "V + 1"
            assert "_train(rows, V + 1, model_type" in src(1, "tok.py").read_text()
            v1 = "V + 1"
        rows.append((k, v1, v3, v1 == v3))
    t1s, t3s = src(1, "tok.py").read_text(), src(3, "src/tok.py").read_text()
    for k, ok1, ok3, label in [
        ("tsv rows", 'rows = [(w + "$", c) for w, c in bare]' in t1s and "bare = sorted(" in t1s,
         'f"{w}$\\t{int(c)}\\n" for w, c in zip(words_sorted, counts) if c > 0' in t3s, "word$ TAB count, sorted by word, count>0"),
        ("retry on 'Vocabulary size too high'", "hard_vocab_limit=False" in t1s, "hard_vocab_limit=False" in t3s,
         "hard_vocab_limit=False"),
    ]:
        rows.append((k, label if ok1 else "differs", label if ok3 else "differs", ok1 and ok3))
    spm1 = {m["versions"]["sentencepiece"] for m in meta1.values()}
    ver3 = None
    for f in ("results/summary.json", "method_out.json", "results/checks_data.json", "results/deviations.json",
              "requirements.txt", "pyproject.toml"):
        p = EXP[3] / f
        if p.exists():
            mm = re.search(r'sentencepiece["\']?\s*(?:==|:)\s*["\']?([0-9][0-9.]*)', src(3, f).read_text())
            if mm:
                ver3 = mm.group(1)
                break
    opts = pd.DataFrame(rows, columns=["option", "exp1_value", "exp3_value", "identical"])
    n_diff_opts = int((~opts.identical).sum())
    task.value(experiment="exp1 vs exp3", corpus="both", setting="SentencePiece training call",
               quantity="number of options that differ", value=n_diff_opts, tol=0,
               source_file="experiment_1/tok.py; experiment_3/src/tok.py", columns="args dict keywords")
    opts.loc[len(opts)] = ["sentencepiece version (not a call option)", ",".join(sorted(spm1)),
                           ver3 or "not recorded in files read", (ver3 is None) or {ver3} == spm1]
    tc3 = task.table("task11c_spm_options", opts, sources=["experiment_1/tok.py", "experiment_3/src/tok.py"],
                     columns=", ".join(opts.columns), intervals=False)

    # ---------------- (d) reproduce and pool
    s1, s1o, s3, pooled, pooled3 = {}, {}, {}, {}, {}
    for (c, r, t), byV in pts1.items():
        if t not in TOKS:
            continue
        for n in (1, 2, 3):
            s1[(c, r, t, n)] = [byV[V][n] for V in sorted(byV)]
            s1o[(c, r, t, n)] = [byV[V][n] for V in sorted(byV) if V in V1]
    for row in g3p[g3p.smoothing == "kn"].itertuples():
        t = row.condition.split("_")[0]
        s3.setdefault((row.corpus, int(row.rep), t, int(row.n)), []).append(
            {"V": int(row.V_req), "S": float(row.S), "CE": float(row.CE), "CE_dev": float(row.CE_dev), "origin": "exp3"})
    for key, lst in s1.items():
        a = {p["V"]: p for p in lst}
        b = {p["V"]: p for p in s3.get(key, [])}
        pooled[key] = list({**b, **a}.values())
        pooled3[key] = list({**a, **b}.values())

    pc = read_csv(1, "results/primary_contrasts.csv")
    pc = pc[pc.smoother == "kn"].set_index(["corpus", "contrast"])
    sens = read_csv(1, "results/interp_sensitivity.csv")
    sens = sens[sens.smoother == "kn"].set_index(["corpus", "contrast"])
    ms = read_csv(3, "results/matched_size.csv")
    ms = ms[(ms.smoothing == "kn") & ms.condition.isin(["bpe_native", "unigram_native"])].set_index(
        ["corpus", "rep", "condition", "n", "budget"])

    exp_vals = {("exp1", "wikitext", 2, 20000): ("-0.087", "-0.142", "-0.031"),
                ("exp3", "wikitext", 2, 20000): ("-0.065", "-0.140", "+0.011"),
                ("exp1", "wikitext", 2, 50000): ("+0.145", None, None),
                ("exp3", "wikitext", 2, 50000): ("+0.163", None, None),
                ("exp1", "wikitext", 3, 200000): ("-0.037", None, None),
                ("exp3", "wikitext", 3, 200000): ("-0.034", None, None),
                ("exp1 no midpoints", "wikitext", 2, 20000): ("-0.062", None, None),
                ("exp1 no midpoints", "wikitext", 2, 50000): ("+0.136", None, None)}
    rows, per_rep, verdicts = [], [], []
    shift1, shift3, shift1_keep3 = [], [], []
    repro_ok = {}
    for c in CORPORA:
        for n, B in CELLS:
            name = f"fixed_n{n}_B{B}"
            G = {"exp1": gaps(s1, c, n, B, V1), "exp1 no midpoints": gaps(s1o, c, n, B, V1),
                 "exp3": gaps(s3, c, n, B), "pooled": gaps(pooled, c, n, B),
                 "pooled keeping exp3 V=150": gaps(pooled3, c, n, B)}
            noskip = gaps(s1, c, n, B)
            same_noskip = np.allclose(noskip, G["exp1"], equal_nan=True, atol=1e-12)
            # reproduction against stored files
            ok1 = ok3 = True
            for i, r in enumerate(REPS):
                st1 = float(pc.loc[(c, name)][f"gap_bits_rep{r}"])
                task.recomputed(f"exp1 {c} {name} rep{r}", G["exp1"][i], st1)
                ok1 &= (math.isnan(st1) and math.isnan(G["exp1"][i])) or abs(st1 - G["exp1"][i]) <= 1e-6
                vals = []
                for t in TOKS:
                    q = ms.loc[(c, r, f"{t}_native", n, B)]
                    vals.append(q.CE if q.status == "reached" else float("nan"))
                st3 = vals[0] - vals[1]
                task.recomputed(f"exp3 {c} {name} rep{r}", G["exp3"][i], st3)
                ok3 &= (math.isnan(st3) and math.isnan(G["exp3"][i])) or abs(st3 - G["exp3"][i]) <= 1e-6
            S = {k: interval(v) for k, v in G.items()}
            st = float(sens.loc[(c, name)].original_grid_mean_gap_bits)
            task.recomputed(f"exp1 without midpoints {c} {name}", S["exp1 no midpoints"]["mean"], st)
            repro_ok[(c, n, B)] = bool(ok1 and ok3)
            evaluable = S["exp1"]["n"] == 5 and S["exp3"]["n"] == 5
            for k in ("exp1", "exp1 no midpoints", "exp3", "pooled", "pooled keeping exp3 V=150"):
                s = S[k]
                e = exp_vals.get((k, c, n, B), (None, None, None))
                for q, key_, ex in (("G mean", "mean", e[0]), ("G ci95 lo", "ci95_lo", e[1]), ("G ci95 hi", "ci95_hi", e[2])):
                    task.value(experiment=k, corpus=c, setting=f"order {n}, B={B}", quantity=q,
                               value=s[key_] if s["n"] else "not evaluable", expected=ex,
                               source_file="recomputed from experiment_1/results/units and experiment_3/results/grid.csv",
                               columns="ce_test, S; CE, S")
            row = {"corpus": c, "order": n, "budget": B, "status": "post hoc" if evaluable else "post hoc; not evaluable",
                   "same_without_skip_rule_exp1": bool(same_noskip)}
            for k, tag in (("exp1", "exp1"), ("exp1 no midpoints", "exp1_no_mid"), ("exp3", "exp3"), ("pooled", "pooled"),
                           ("pooled keeping exp3 V=150", "pooled_keep3")):
                s = S[k]
                row.update({f"G_{tag}": s["mean"], f"{tag}_lo": s["ci95_lo"], f"{tag}_hi": s["ci95_hi"], f"{tag}_n": s["n"]})
            d = [b - a for a, b in zip(G["exp1"], G["exp3"])]
            sd = interval(d)
            row.update({"exp3_minus_exp1": sd["mean"], "diff_lo": sd["ci95_lo"], "diff_hi": sd["ci95_hi"],
                        "exp1_minus_pooled": S["exp1"]["mean"] - S["pooled"]["mean"],
                        "exp3_minus_pooled": S["exp3"]["mean"] - S["pooled"]["mean"]})
            for i, r in enumerate(REPS):
                per_rep.append((c, n, B, r, G["exp1"][i], G["exp1 no midpoints"][i], G["exp3"][i], G["pooled"][i], d[i]))
            if evaluable:
                shift1.append(abs(row["exp1_minus_pooled"]))
                shift3.append(abs(row["exp3_minus_pooled"]))
                shift1_keep3.append(abs(S["pooled keeping exp3 V=150"]["mean"] - S["pooled"]["mean"]))
                data_ok = n_hash == 10
                if not data_ok or not repro_ok[(c, n, B)]:
                    v = "unexplained"
                elif mce <= 0.005 and n_diff_opts == 0:
                    v = "explained by the vocabulary grid"
                else:
                    v = "implementation or tuning"
                row["verdict"] = v
                verdicts.append(v)
            else:
                row["verdict"] = "not evaluable"
            rows.append(row)
    cells = pd.DataFrame(rows)
    td = task.table("task11d_pooled_cells", cells, sources=["experiment_1/results/units/*_main.npz",
                    "experiment_3/results/grid.csv"], columns=", ".join(cells.columns),
                    note="pooled = union of both experiments' points keyed by V (exp1 kept at V=150); neighbours are "
                         "neighbours in the union, without experiment 1's configured-V skip rule; post hoc; rule for "
                         "the verdict fixed before pooled values were computed but after round-1 results were seen")
    pr = pd.DataFrame(per_rep, columns=["corpus", "order", "budget", "replicate", "G_exp1", "G_exp1_no_mid",
                                        "G_exp3", "G_pooled", "exp3_minus_exp1"])
    td2 = task.table("task11d_per_replicate", pr, sources=["experiment_1/results/units", "experiment_3/results/grid.csv"],
                     columns=", ".join(pr.columns), intervals=False, note="post hoc")
    m1, m3, mk = max(shift1), max(shift3), max(shift1_keep3)
    for q, v in (("max |exp1 mean - pooled mean|", m1), ("max |exp3 mean - pooled mean|", m3),
                 ("max |pooled keeping exp3 V=150 - pooled keeping exp1|", mk)):
        task.value(experiment="pooled", corpus="both", setting="evaluable primary cells", quantity=q, value=v,
                   source_file="tables/task11d_pooled_cells.csv", columns="G means")
    task.metrics["max_abs_gap_shift_pooled_grid_bits"] = max(m1, m3)
    for key_, lab in (("n_cells_explained_by_grid", "explained by the vocabulary grid"),
                      ("n_cells_implementation_or_tuning", "implementation or tuning"),
                      ("n_cells_unexplained", "unexplained")):
        task.metrics[key_] = verdicts.count(lab)
    skip_same = bool(cells.same_without_skip_rule_exp1.all())

    # ---------------- (e) exp3 points against exp1's curve
    ic = read_csv(1, "results/interp_check.csv")
    ic_max = float(ic["diff"].abs().max())
    rows = []
    for (c, r, t, n), lst in s3.items():
        if n not in (1, 2, 3):
            continue
        for p in lst:
            if p["V"] == 150:
                continue
            m = match(s1[(c, r, t, n)], p["S"], V1)
            rows.append((c, r, t, n, p["V"], p["S"], p["CE"], m["CE"] if m else float("nan"),
                         p["CE"] - m["CE"] if m else float("nan")))
    res = pd.DataFrame(rows, columns=["corpus", "replicate", "tokenizer", "order", "exp3_V", "S", "exp3_CE",
                                      "exp1_curve_CE", "residual"]).sort_values(["corpus", "order", "tokenizer", "exp3_V", "replicate"])
    te = task.table("task11e_curve_residuals", res, sources=["experiment_3/results/grid.csv", "experiment_1/results/units"],
                    columns=", ".join(res.columns), intervals=False, note="exploratory, descriptive only")
    agg = res.dropna().groupby(["corpus", "order", "tokenizer"]).residual.agg(
        n="size", mean="mean", max_abs=lambda x: x.abs().max(), share_positive=lambda x: (x > 0).mean()).reset_index()
    te2 = task.table("task11e_residual_summary", agg, sources=["experiment_3/results/grid.csv", "experiment_1/results/units",
                     "experiment_1/results/interp_check.csv"], columns=", ".join(agg.columns), intervals=False,
                     note=f"exploratory; experiment 1's own max |direct - interpolated| is {ic_max:.4f} bits")
    valid = res.dropna()
    rmax, rshare = float(valid.residual.abs().max()), float((valid.residual > 0).mean())
    n_over = int((valid.residual.abs() > ic_max).sum())
    for q, v in (("max |residual| exp3 CE - exp1 curve (bits)", rmax), ("share of residuals > 0", rshare),
                 ("residuals larger in magnitude than exp1 interp_check max", n_over)):
        task.value(experiment="exp3 vs exp1", corpus="both", setting="exp3 points V!=150, orders 1-3", quantity=q, value=v,
                   source_file=te, columns="residual")
    task.value(experiment="exp1", corpus="both", setting="interp_check", quantity="max |direct - interpolated|",
               value=ic_max, expected="0.055", source_file="experiment_1/results/interp_check.csv", columns="diff")

    # ---------------- facts
    facts = [
        f"Training word counts are identical in experiments 1 and 3 for {n_hash} of 10 corpus-replicates "
        "(stored hashes agree and were recomputed from experiment 1's count files).",
        f"At V=150 (the only shared vocabulary size), orders 1-3, both tokenizers, the largest |test CE difference| is "
        f"{mce:.2e} bits and the largest |difference in stored n-grams| is {mS}.",
        f"Character-model mean CE differs by at most {mch:.2e} bits over orders 1-{ch.order.max()}.",
        f"SentencePiece training options that differ between the two codes: {n_diff_opts}.",
        "Discount tuning uses the same objective, bounds, start and maxfun=150; the fallback after a failed L-BFGS-B run "
        "differs (restart then Powell maxfev 4000 in exp1; Powell maxfev 150 in exp3).",
        "Verdict rules differ: exp1 Holm over 6 contrasts per corpus; exp3 Holm over 9 decomposition-term tests, with G "
        "itself judged by its 95% interval (both first apply the +/-0.02 equivalence check).",
        f"Vocabulary grids differ: exp1 {len(V1)} sizes from {V1[0]} to {V1[-1]} plus added midpoints; exp3 "
        f"{len(V3['wikitext'])} sizes on WikiText and {len(V3['gutenberg'])} on Gutenberg.",
    ]
    for r in rows_cells(cells):
        facts.append(r)
    facts += [
        f"Cells explained by the vocabulary grid: {verdicts.count('explained by the vocabulary grid')}; implementation or "
        f"tuning: {verdicts.count('implementation or tuning')}; unexplained: {verdicts.count('unexplained')} "
        f"(of {len(verdicts)} cells evaluable in both; Gutenberg order 3 at 200,000 is not evaluable).",
        "Limit: the two pipelines can be compared directly only at one small vocabulary size (V=150); 'explained by the "
        "vocabulary grid' rests on that and does not test the pipelines at large V.",
        "The decision rule was fixed before pooled values were computed but after round-1 results had been seen; it is not "
        "a blind pre-registration.",
        f"Largest shift from an experiment's own mean to the pooled mean: {max(m1, m3):.4f} bits (exp1 {m1:.4f}, exp3 {m3:.4f}).",
        f"Keeping exp3's point instead of exp1's at V=150 changes pooled G by at most {mk:.2e} bits.",
        f"Removing exp1's configured-V skip rule {'changes nothing' if skip_same else 'CHANGES values'} for exp1's own reproduction.",
        f"Exploratory: exp3 points against exp1's interpolated curve have max |residual| {rmax:.4f} bits, {rshare:.0%} of "
        f"residuals positive, {n_over} of {len(valid)} larger than exp1's own max interpolation error {ic_max:.4f}; "
        "curvature makes interpolation errors one-signed, so sign consistency proves nothing.",
    ]
    task.sentence(key="exp1_vs_exp3_disagreement", section=11, report_sentence=None, status="missing content",
                  level="conclusion", facts=facts, tables=[ta, tb, tc, tc2, tc3, td, td2, te, te2],
                  sources=["experiment_1/results/units", "experiment_3/results/grid.csv",
                           "experiment_3/results/matched_size.csv", "experiment_1/results/primary_contrasts.csv"])
    task.save()


def rows_cells(cells: pd.DataFrame) -> list[str]:
    out = []
    for r in cells.to_dict("records"):
        where = f"{r['corpus']} order {r['order']} at {r['budget']}"
        if r["verdict"] == "not evaluable":
            out.append(f"{where}: not evaluable (replicates reached: exp1 {r['exp1_n']}, exp3 {r['exp3_n']}, pooled "
                       f"{r['pooled_n']}).")
            continue
        txt = ", ".join(f"{lab} {r[f'G_{t}']:+.4f} [{r[f'{t}_lo']:+.4f}, {r[f'{t}_hi']:+.4f}]" for lab, t in
                        (("exp1", "exp1"), ("exp1 without midpoints", "exp1_no_mid"), ("exp3", "exp3"), ("pooled", "pooled")))
        inside = {t: r[f"{t}_lo"] <= 0 <= r[f"{t}_hi"] for t in ("exp1", "exp3", "pooled")}
        z = "; ".join(f"zero {'inside' if v else 'outside'} {k}" for k, v in inside.items())
        out.append(f"{where}: {txt}; exp3-exp1 paired {r['exp3_minus_exp1']:+.4f} [{r['diff_lo']:+.4f}, "
                   f"{r['diff_hi']:+.4f}]; {z}; verdict: {r['verdict']}.")
    return out


if __name__ == "__main__":
    run()
