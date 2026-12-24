"""Independent re-derivation of the main claims (no import from scripts/).

Inputs are ROUND1_DIR/experiment-N/src (default: <repo>/round-1). Published values come from
eval_out.json, tables/, corrections.md and README.md of this folder. Writes
results/rederive_output.txt and results/rederive_output.json.
"""
from __future__ import annotations

import ast
import hashlib
import json
import math
import os
import re
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

WS = Path(__file__).resolve().parents[1]
ROUND1 = Path(os.environ.get("ROUND1_DIR", WS.parents[2] / "round-1")).resolve()
CORPORA, REPS, TOKS = ("wikitext", "gutenberg"), range(5), ("bpe", "unigram")
CELLS = ((2, 20000), (2, 50000), (3, 200000))
SEED = 20261224
OUT: list[dict] = []
NOTES: list[str] = []
READ: set[str] = set()


def inp(exp: int, rel: str) -> Path:
    READ.add(f"experiment_{exp}/{rel}")
    return ROUND1 / f"experiment-{exp}" / "src" / rel


def table(name: str) -> pd.DataFrame:
    return pd.read_csv(WS / "tables" / f"{name}.csv", comment="#")


def claim(group: str, text: str, published, derived, ok: bool) -> None:
    OUT.append({"group": group, "claim": text, "published": published, "derived": derived, "match": "yes" if ok else "no"})


def ci(v) -> tuple[float, float, float]:
    v = np.asarray(v, float)
    m = v.mean()
    h = stats.t.ppf(0.975, len(v) - 1) * v.std(ddof=1) / math.sqrt(len(v))
    return float(m), float(m - h), float(m + h)


def fmt(t) -> str:
    return "n/a" if t is None else f"{t[0]:+.5f} [{t[1]:+.5f}, {t[2]:+.5f}]"


def close(a, b, tol) -> bool:
    return all(abs(x - y) <= tol for x, y in zip(a, b))


# ----------------------------------------------------------------- experiment 1 readers
@lru_cache(maxsize=None)
def unit(c, r, tok, V):
    with np.load(inp(1, f"results/units/{c}_r{r}_{tok}_V{V}_main.npz"), allow_pickle=False) as z:
        return {k: z[k] for k in ("orders", "S", "ce_test", "ce_dev")}


def vocabs(c, r, tok):
    pat = re.compile(rf"{c}_r{r}_{tok}_V(\d+)_main\.npz")
    d = ROUND1 / "experiment-1" / "src" / "results" / "units"
    return sorted(int(m.group(1)) for p in d.iterdir() if (m := pat.fullmatch(p.name)))


@lru_cache(maxsize=None)
def words(c, r):
    return pd.read_parquet(inp(1, f"results/per_word/{c}_r{r}.parquet"))


def points1(c, r, tok, n):
    out = []
    for V in vocabs(c, r, tok):
        u = unit(c, r, tok, V)
        o = u["orders"].tolist()
        if n in o:
            j = o.index(n)
            out.append({"V": V, "S": float(u["S"][j]), "dev": float(u["ce_dev"][0, j]),
                        "test": float(u["ce_test"][0, j])})
    return out


def bracket(pts, B):
    """Neighbouring-V pair straddling B with the lowest interpolated dev CE: (lo, hi, weight on hi)."""
    found = []
    for lo, hi in zip(pts, pts[1:]):
        if (lo["S"] - B) * (hi["S"] - B) <= 0:
            w = 0.0 if lo["S"] == hi["S"] else math.log(B / lo["S"]) / math.log(hi["S"] / lo["S"])
            found.append(((1 - w) * lo["dev"] + w * hi["dev"], lo, hi, w))
    if not found:
        return None
    return min(found, key=lambda f: f[0])[1:]


USED_NPZ_FALLBACK: list[str] = []


def loss_vec(c, r, tok, n, V):
    """Per-word -log2p of one model, or None if per_word has no column."""
    col = f"log2p_{tok}_n{n}_V{V}"
    d = words(c, r)
    return -d[col].to_numpy(float) if col in d.columns else None


def ce_model(c, r, tok, n, p):
    v = loss_vec(c, r, tok, n, p["V"])
    if v is None:
        USED_NPZ_FALLBACK.append(f"{c} r{r} {tok} n{n} V{p['V']}")
        return p["test"], None
    y = words(c, r)["test_count"].to_numpy(float)
    return float(np.dot(y, v) / y.sum()), v


def matched1(c, r, tok, n, B):
    b = bracket(points1(c, r, tok, n), B)
    if b is None:
        return None
    lo, hi, w = b
    (a, va), (bb, vb) = ce_model(c, r, tok, n, lo), ce_model(c, r, tok, n, hi)
    vec = None if va is None or vb is None else (1 - w) * va + w * vb
    return {"ce": (1 - w) * a + w * bb, "vec": vec}


# ----------------------------------------------------------------- claim 1
PER_WORD_D: dict[tuple, list] = {}
G1: dict[tuple, list] = {}


def claim1():
    pub = table("task11d_pooled_cells")
    for c in CORPORA:
        for n, B in CELLS:
            row = pub[(pub.corpus == c) & (pub.order == n) & (pub.budget == B)].iloc[0]
            G, D = [], []
            for r in REPS:
                m = {t: matched1(c, r, t, n, B) for t in TOKS}
                if not all(m.values()):
                    break
                G.append(m["bpe"]["ce"] - m["unigram"]["ce"])
                if m["bpe"]["vec"] is not None and m["unigram"]["vec"] is not None:
                    D.append((m["bpe"]["vec"] - m["unigram"]["vec"], words(c, r)["test_count"].to_numpy(float)))
            name = f"exp1 G {c} order {n} at {B}"
            if len(G) < 5:
                top = max(p["S"] for r in REPS for p in points1(c, r, "bpe", n))
                claim("1", name, "not evaluable" if math.isnan(row.G_exp1) else row.G_exp1,
                      f"unattainable (largest BPE S {top:.0f})", math.isnan(row.G_exp1))
                continue
            G1[(c, n, B)] = G
            if len(D) == 5:
                PER_WORD_D[(c, n, B)] = D
            got, want = ci(G), (row.G_exp1, row.exp1_lo, row.exp1_hi)
            claim("1", name, fmt(want), fmt(got), close(got, want, 5e-4))
    NOTES.append(f"claim 1: per_word columns missing for {len(USED_NPZ_FALLBACK)} model reads "
                 f"(ce_test from npz used): {sorted(set(USED_NPZ_FALLBACK))[:12]}")


# ----------------------------------------------------------------- claim 2
def claim2():
    """Interpolate the per-model grid (rawer than contrasts.csv); cross-check G on in-training words per word."""
    grid = pd.read_parquet(inp(2, "results/grid.parquet"))
    grid = grid[(grid.weighting == "token") & (grid.smoother == "kn") & grid.tokenizer.isin(TOKS)]
    per = pd.read_parquet(inp(2, "results/per_type_primary.parquet"))
    pub1a, pub7 = table("t1a_unseen_interaction"), table("task07a_preregistered")
    err_im, res = [], {}
    for c in CORPORA:
        for setting, n, B in (("order2_20k", 2, 20000), ("order2_50k", 2, 50000), ("order3_200k", 3, 200000)):
            vals = {"G_Hm": [], "G_Im": [], "I": []}
            for r in REPS:
                ce = {}
                for t in TOKS:
                    d = grid[(grid.corpus == c) & (grid.replicate == r) & (grid.tokenizer == t) & (grid.order == n)]
                    pts = [{"V": x.V, "S": float(x.S), "dev": x.ce_Wdev, "Hm": x.ce_Hm, "Im": x.ce_Im}
                           for x in d.sort_values("V").itertuples()]
                    br = bracket(pts, B)
                    if br:
                        lo, hi, w = br
                        ce[t] = {k: (1 - w) * lo[k] + w * hi[k] for k in ("Hm", "Im")}
                if len(ce) < 2:
                    break
                g_hm = ce["bpe"]["Hm"] - ce["unigram"]["Hm"]
                g_im = ce["bpe"]["Im"] - ce["unigram"]["Im"]
                vals["G_Hm"].append(g_hm)
                vals["G_Im"].append(g_im)
                vals["I"].append(g_hm - g_im)
                t_ = per[(per.corpus == c) & (per.replicate == r) & (per.half == "test")]
                w_ = t_[(t_["set"] == "withheld") & t_.partner.fillna("").ne("") & (t_.y > 0)]
                m_ = t_[t_["set"] == "matched_in_training"].set_index("word").loc[w_.partner.to_numpy()]
                m_ = m_[m_.y > 0]
                y = m_.y.to_numpy(float)
                exact = float(np.dot(y / y.sum(), m_[f"log2q_unigram_{setting}"] - m_[f"log2q_bpe_{setting}"]))
                err_im.append(abs(exact - g_im))
            if len(vals["I"]) < 5:
                NOTES.append(f"claim 2: {c} {setting} not evaluable (no bracketing pair in some replicate)")
                if not (c == "gutenberg" and n == 3):
                    claim("2", f"exp2 {c} {setting}", "?", "not evaluable", False)
                continue
            res[(c, setting)] = vals
            for key, label in (("G_Hm", "G on matched withheld words"), ("G_Im", "G on matched in-training words"),
                               ("I", "interaction I")):
                got = ci(vals[key])
                want = None
                if setting != "order2_20k":
                    tag = {"G_Hm": "(G_Hm)", "G_Im": "(G_Im)", "I": "interaction I"}[key]
                    row = pub1a[(pub1a.corpus == c) & (pub1a.setting == setting) & (pub1a.experiment == "experiment_2")
                                & pub1a.quantity.str.contains(tag, regex=False)].iloc[0]
                    want = (row.mean_bits, row.ci95_lo, row.ci95_hi)
                elif key == "I":
                    row = pub7[(pub7.corpus == c) & (pub7.contrast == "I_order2_20k")].iloc[0]
                    want = (row["mean"], row.ci95_lo, row.ci95_hi)
                text = f"exp2 {c} {setting} {label}"
                if want is None:
                    NOTES.append(f"claim 2: {text} = {fmt(got)} (not published in this folder)")
                else:
                    claim("2", text, fmt(want), fmt(got), close(got, want, 5e-6))
    NOTES.append(f"claim 2: G_Im recomputed per word from the stored test-half log2q differs from the grid "
                 f"interpolation by at most {max(err_im):.2e} bits")
    return res


# ----------------------------------------------------------------- claim 3
@lru_cache(maxsize=None)
def raw3(c, r):
    out = []
    for letter in "AB":
        with open(inp(3, f"results/raw/{letter}_{c}_r{r}.jsonl")) as f:
            for line in f:
                d = json.loads(line)
                if d["type"] == "grid":
                    out.append({k: d.get(k) for k in ("condition", "smoothing", "n", "V_req", "S", "CE", "CE_dev", "C")})
    return out


def points3(c, r, cond, n, sm="kn"):
    pts = [{"V": d["V_req"], "S": float(d["S"]), "dev": d["CE_dev"], "test": d["CE"], "C": d["C"]}
           for d in raw3(c, r) if d["condition"] == cond and d["n"] == n and d["smoothing"] == sm]
    assert len({p["V"] for p in pts}) == len(pts)
    return sorted(pts, key=lambda p: p["V"])


def claim3():
    pub = table("t3b_lost_mass")
    for c in CORPORA:
        for n, B in CELLS:
            row = pub[(pub.corpus == c) & (pub.order == n) & (pub.budget == B)].iloc[0]
            for t in TOKS:
                vals = []
                for r in REPS:
                    b = bracket(points3(c, r, f"{t}_native", n), B)
                    if b:
                        lo, hi, w = b
                        vals.append(-(1 - w) * math.log2(lo["C"]) - w * math.log2(hi["C"]))
                want = row[f"lost_bits_{t}"]
                text = f"exp3 lost mass {t} {c} order {n} at {B}"
                if not vals:
                    claim("3", text, "not evaluable" if math.isnan(want) else want, "not reached", math.isnan(want))
                else:
                    got = float(np.mean(vals))
                    claim("3", text, f"{want:.6g}", f"{got:.6g}", len(vals) == 5 and abs(got - want) <= 1e-6 + 5e-6 * want)


# ----------------------------------------------------------------- claim 4
def best_sub(c, r, tok, B, sm):
    cands = []
    for V in vocabs(c, r, tok):
        u = unit(c, r, tok, V)
        cands += [(float(u["ce_dev"][sm, j]), float(u["ce_test"][sm, j])) for j in range(len(u["orders"]))
                  if u["S"][j] <= B]
    return min(cands)[1]


def claim4():
    pub = table("t6a_baselines")
    y_csv = pd.read_csv(inp(1, "results/yardstick_per_replicate.csv"))
    wins, char_beats = [], []
    for c in CORPORA:
        for B in (20000, 50000, 200000):
            look, sub, subwb, char, chari = [], {t: [] for t in TOKS}, {t: [] for t in TOKS}, [], []
            for r in REPS:
                d = words(c, r)
                y = d.test_count.to_numpy(float)
                look.append(float(-np.dot(y, d[f"log2p_lookup_B{B}"].to_numpy(float)) / y.sum()))
                for t in TOKS:
                    sub[t].append(best_sub(c, r, t, B, 0))
                    subwb[t].append(best_sub(c, r, t, B, 1))
                u = unit(c, r, "char", 27)
                fits = [j for j in range(len(u["orders"])) if u["S"][j] <= B]
                j = max(fits, key=lambda j: u["orders"][j])
                char.append(float(u["ce_test"][0, j]))
                if j + 1 < len(u["orders"]):
                    w = math.log(B / u["S"][j]) / math.log(u["S"][j + 1] / u["S"][j])
                    chari.append(float((1 - w) * u["ce_test"][0, j] + w * u["ce_test"][0, j + 1]))
            row = pub[(pub.corpus == c) & (pub.budget == B)].iloc[0]
            for label, vals, col in (("lookup table", look, "ce_lookup_table_witten_bell_chars"),
                                     ("best BPE", sub["bpe"], "ce_bpe_best"),
                                     ("best unigram", sub["unigram"], "ce_unigram_best"),
                                     ("char largest order", char, "ce_char_largest_order_within_budget"),
                                     ("char interpolated", chari, "ce_char_interpolated")):
                got = float(np.mean(vals)) if len(vals) == 5 else float("nan")
                claim("4", f"CE {label} {c} {B}", f"{row[col]:.6g}", f"{got:.6g}", abs(got - row[col]) <= 2e-4)
            both = np.mean(look) < min(np.mean(sub["bpe"]), np.mean(sub["unigram"]))
            nrep = sum(l < min(b, u) for l, b, u in zip(look, sub["bpe"], sub["unigram"]))
            nwb = sum(l < min(b, u) for l, b, u in zip(look, subwb["bpe"], subwb["unigram"]))
            claim("4", f"lookup beats both subword models {c} {B} ({nrep}/5 replicates; {nwb}/5 vs Witten-Bell subword)",
                  str(bool(row.lookup_beats_both)), str(bool(both)), bool(both) == bool(row.lookup_beats_both))
            if both:
                wins.append(f"{c} {B}")
            vs_char = [f"{n_} {'beats' if np.mean(look) < np.mean(v) else 'loses to'} {k}"
                       for n_, k, v in (("lookup", "char largest order", char), ("lookup", "char interpolated", chari))]
            char_beats.append(f"{c} {B}: " + "; ".join(vs_char) + "; subword beats char largest: "
                              + str(max(np.mean(sub["bpe"]), np.mean(sub["unigram"])) < np.mean(char)))
            yr = y_csv[(y_csv.corpus == c) & (y_csv.budget_stored_ngrams == B) & (y_csv.smoother == "kn")]
            yr = yr.sort_values("replicate")
            NOTES.append(f"claim 4: {c} {B} max |lookup per_word - yardstick_per_replicate| "
                         f"{np.max(np.abs(np.array(look) - yr.ce_lookup_table_witten_bell_chars.to_numpy())):.2e}")
    NOTES.append("claim 4: cells where the lookup table beats both (means): " + ", ".join(wins))
    NOTES.extend("claim 4: " + s for s in char_beats)


# ----------------------------------------------------------------- claim 5
def chash(s: pd.Series) -> str:
    """SHA-256 of 'word TAB count' lines sorted by word, zero counts left out."""
    payload = "".join(f"{w}\t{int(n)}\n" for w, n in sorted(s.items()) if n > 0)
    return hashlib.sha256(payload.encode()).hexdigest()


def train_hashes():
    h1, h3 = {}, {}
    for c in CORPORA:
        for r in REPS:
            a = pd.read_parquet(inp(1, f"data/counts_{c}_r{r}_train.parquet"))
            h1[(c, r)] = chash(a.set_index("word")["count"])
            d = pd.read_parquet(inp(3, f"data/doc_counts/{c}_r{r}.parquet"), filters=[("split", "==", "train")])
            h3[(c, r)] = chash(d.groupby("word", observed=True)["count"].sum())
    return h1, h3


def sp_options(path: Path) -> dict:
    """Constant keyword arguments of the SentencePiece training `args = dict(...)` call."""
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "dict" \
                and any(k.arg == "input_format" for k in node.keywords):
            return {k.arg: k.value.value for k in node.keywords if k.arg and isinstance(k.value, ast.Constant)}
    raise ValueError("training call not found")


def claim5():
    h1, h3 = train_hashes()
    n = sum(h1[k] == h3[k] for k in h1)
    claim("5", "training counts identical, hashed here: exp1 word counts vs exp3 per-document counts summed (of 10)",
          10, n, n == 10)
    o1, o3 = sp_options(inp(1, "tok.py")), sp_options(inp(3, "src/tok.py"))
    claim("5", f"no SentencePiece training option differs ({len(o1)} constant keywords read from both sources)",
          0, len(set(o1.items()) ^ set(o3.items())), o1 == o3)
    return h1, h3


# ----------------------------------------------------------------- claim 6
def max_v150(pairs):
    worst, count = 0.0, 0
    for c in CORPORA:
        for r1, r3 in pairs:
            for t in TOKS:
                u = unit(c, r1, t, 150)
                for sm, name in enumerate(("kn", "wb")):
                    for d in raw3(c, r3):
                        if d["condition"] == f"{t}_native" and d["smoothing"] == name and d["V_req"] == 150 \
                                and d["n"] in u["orders"]:
                            j = u["orders"].tolist().index(d["n"])
                            worst = max(worst, abs(float(u["ce_test"][sm, j]) - d["CE"]))
                            count += 1
    return worst, count


def claim6():
    pub = json.loads((WS / "eval_out.json").read_text())["metrics_agg"]
    worst, count = max_v150([(r, r) for r in REPS])
    claim("6", f"max |CE exp1 - CE exp3| at V=150 over {count} model pairs",
          f"{pub['max_abs_ce_diff_at_v150_bits']:.3g}", f"{worst:.3g}", worst < 1e-9)
    shifts, diffs = [], []
    for c in CORPORA:
        for n, B in ((2, 20000), (2, 50000), (3, 200000), (3, 150000)):
            G = {k: [] for k in ("exp1", "exp3", "pooled")}
            for r in REPS:
                m = {}
                for t in TOKS:
                    p1, p3 = points1(c, r, t, n), points3(c, r, f"{t}_native", n)
                    union = {p["V"]: p for p in p3}
                    union.update({p["V"]: p for p in p1})
                    for k, pts in (("exp1", p1), ("exp3", p3), ("pooled", [union[v] for v in sorted(union)])):
                        b = bracket(pts, B)
                        if b:
                            lo, hi, w = b
                            m[(k, t)] = (1 - w) * lo["test"] + w * hi["test"]
                for k in G:
                    if (k, "bpe") in m and (k, "unigram") in m:
                        G[k].append(m[(k, "bpe")] - m[(k, "unigram")])
            if any(len(v) < 5 for v in G.values()):
                continue
            s1 = abs(np.mean(G["exp1"]) - np.mean(G["pooled"]))
            s3 = abs(np.mean(G["exp3"]) - np.mean(G["pooled"]))
            d = ci(np.subtract(G["exp3"], G["exp1"]))
            line = (f"{c} order {n} at {B}: exp1 {fmt(ci(G['exp1']))}, exp3 {fmt(ci(G['exp3']))}, pooled "
                    f"{fmt(ci(G['pooled']))}; exp3-exp1 {fmt(d)}; shifts {s1:.4f}/{s3:.4f}")
            NOTES.append("claim 6: " + line)
            if B != 150000:
                shifts += [s1, s3]
                diffs.append(d[1] <= 0 <= d[2])
            else:
                NOTES.append(f"claim 6: exploratory cell {c} 150k largest shift {max(s1, s3):.4f}")
    want = pub["max_abs_gap_shift_pooled_grid_bits"]
    claim("6", "largest shift of an experiment's mean gap when grids are pooled (5 cells)", f"{want:.4f}",
          f"{max(shifts):.4f}", abs(max(shifts) - want) <= 5e-4)
    claim("6", "cells whose exp3-exp1 95% interval includes zero (of 5)", 5, sum(diffs), sum(diffs) == 5)


# ----------------------------------------------------------------- claim 7
def parse_num(s: str):
    s = s.strip().replace(",", "")
    return float(s) if re.fullmatch(r"[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?", s) else None


def reproduces(expected: str, output: str) -> bool:
    e, v = parse_num(expected), parse_num(output)
    hexlike = re.fullmatch(r"[0-9a-f]{8,}", expected.strip()) is not None
    if e is None or v is None or hexlike:
        return expected.strip().lower() == output.strip().lower()
    if re.fullmatch(r"[+-]?\d+", output.strip()):  # computed value is a count
        return v == e
    dec = len(expected.split(".")[1]) if "." in expected else 0
    return abs(v - e) <= 0.5 * 10.0 ** -dec + 1e-12


def checks():
    ev = json.loads((WS / "eval_out.json").read_text())
    return [x for d in ev["datasets"] for x in d["examples"] if "eval_reproduced" in x]


def claim7():
    xs = checks()
    mine = [reproduces(x["metadata_expected"], x["output"]) for x in xs]
    claim("7", "number of checked values", 226, len(xs), len(xs) == 226)
    claim("7", "number reproduced, strict last-digit rule", 219, sum(mine), sum(mine) == 219)
    rounded = {"24000", "32000", "188000"}  # given in the source as rounded figures: half a thousand
    loose = sum(m or (x["metadata_expected"] in rounded
                      and abs(float(x["output"]) - float(x["metadata_expected"])) <= 500)
                for x, m in zip(xs, mine))
    claim("7", "number reproduced with those three rounded figures at half a thousand", 222, loose, loose == 222)
    for x, m in zip(xs, mine):
        if m != bool(x["eval_reproduced"]):
            NOTES.append(f"claim 7: verdict differs: {x['input']} expected {x['metadata_expected']} got {x['output']}; "
                         f"published {x['eval_reproduced']}, here {int(m)}")
        elif not m:
            NOTES.append(f"claim 7: not reproduced (both): {x['input']} expected {x['metadata_expected']} "
                         f"got {x['output'][:20]}")


# ----------------------------------------------------------------- claim 8
def claim8():
    text = (WS / "corrections.md").read_text()
    blocks = re.findall(r"^\*\*Report sentence:\*\*(.*?)^\*\*Status:\*\* ([a-z ]+?) ·", text, re.M | re.S)
    status = [s for _, s in blocks if s != "missing content"]
    every = re.findall(r"^\*\*Status:\*\* ([a-z ]+?) ·", text, re.M)
    for name, want, got in (("report sentences", 33, len(status)), ("wrong", 9, status.count("wrong")),
                            ("partly wrong", 17, status.count("partly wrong")),
                            ("confirmed", 7, status.count("confirmed")),
                            ("missing passages", 12, every.count("missing content"))):
        claim("8", f"corrections.md: {name}", want, got, want == got)


# ----------------------------------------------------------------- claim 9
def claim9(res2):
    readme = (WS / "README.md").read_text()
    NOTES.append(f"claim 9: README sha256 {hashlib.sha256(readme.encode()).hexdigest()[:16]}")
    # opposite sign at the two settings the report names; order 2 at 20,000 is listed for information
    for c in CORPORA:
        for setting, n, B in (("order2_20k", 2, 20000), ("order2_50k", 2, 50000), ("order3_200k", 3, 200000)):
            if (c, setting) not in res2 or (c, n, B) not in G1:
                continue
            I, G = res2[(c, setting)]["I"], G1[(c, n, B)]
            opp = np.mean(I) * np.mean(G) < 0
            nrep = sum(i * g < 0 for i, g in zip(I, G))
            if setting == "order2_20k":
                NOTES.append(f"claim 9: {c} {setting} (not named by the report): I {fmt(ci(I))}; gap {fmt(ci(G))}; "
                             f"same sign: {not opp}")
                continue
            claim("9", f"I has sign opposite to same-order gap, {c} {setting} ({nrep}/5 replicates)", "opposite",
                  f"I {fmt(ci(I))}; gap {fmt(ci(G))}", bool(opp))
    # vocabulary sizes shared by the two experiments
    v1 = {V for c in CORPORA for r in REPS for t in TOKS for V in vocabs(c, r, t)}
    v3 = {d["V_req"] for c in CORPORA for r in REPS for d in raw3(c, r) if d["condition"].endswith("_native")}
    claim("9", "direct comparison possible at only one vocabulary size", "150", str(sorted(v1 & v3)), v1 & v3 == {150})
    # type weighting
    code = inp(2, "run_grid.py").read_text()
    core = inp(2, "analyse.py").read_text()
    train_tune = "x, d = (train > 0).astype(np.float64), (dev > 0).astype(np.float64)" in code
    ev_token = '"type_weighted": ("type", "kn", "y")' in core
    claim("9", "type weighting applied to training and tuning, not to evaluation (discount tuning only: the score "
          "exponent is fitted to token counts y)", "yes", str(train_tune and ev_token), train_tune and ev_token)
    big = [(str(p.relative_to(WS)), p.stat().st_size) for p in WS.rglob("*")
           if p.is_file() and p.relative_to(WS).parts[0] not in (".venv", "scratch", "logs", ".aii")
           and p.name != ".repl_agent.ptylog" and p.stat().st_size >= 2**20]
    claim("9", "all kept files are under 1 MB (run logs not counted)", "yes", str(big) if big else "yes", not big)
    for old in ("EXP1_DIR", "round-1"):
        claim("9", f"README 'How to run' matches the code ({old} no longer used)", "absent",
              "present" if old in readme else "absent", old not in readme)


# ----------------------------------------------------------------- placebos
def placebo_swap():
    rng = np.random.default_rng(SEED)
    out = {}
    for key, D in PER_WORD_D.items():
        G = np.empty((1000, 5))
        for r, (d, y) in enumerate(D):
            wd = y * d / y.sum()
            for k in range(0, 1000, 100):
                sign = rng.integers(0, 2, size=(100, len(wd))) * 2 - 1
                G[k:k + 100, r] = sign @ wd
        se = G.std(axis=1, ddof=1) / math.sqrt(5)
        share = float(np.mean(np.abs(G.mean(axis=1)) > stats.t.ppf(0.975, 4) * se))
        m, lo, hi = ci(G1[key])
        out[" ".join(map(str, key))] = {"share_excluding_zero": share, "observed": fmt((m, lo, hi)),
                                        "observed_excludes_zero": bool(lo > 0 or hi < 0),
                                        "max_abs_placebo_mean": float(np.abs(G.mean(axis=1)).max())}
    return out


def placebo_shuffle():
    xs = checks()
    exp = [x["metadata_expected"] for x in xs]
    np.random.default_rng(SEED).shuffle(exp)
    n = sum(reproduces(e, x["output"]) for e, x in zip(exp, xs))
    return {"reproduced": int(n), "of": len(xs), "share": n / len(xs)}


def placebo_grid(h1, h3):
    pairs = [(r, (r + 1) % 5) for r in REPS]
    matches = sum(h1[(c, a)] == h3[(c, b)] for c in CORPORA for a, b in pairs)
    worst, count = max_v150(pairs)
    return {"matching_training_tables": int(matches), "of": 10, "max_abs_ce_diff_v150": worst, "model_pairs": count,
            "tables_test_fails": matches != 10, "v150_test_fails": worst > 0.005}


def main():
    claim1()
    res2 = claim2()
    claim3()
    claim4()
    h1, h3 = claim5()
    claim6()
    claim7()
    claim8()
    claim9(res2)
    placebo = {"a_token_swap": placebo_swap(), "b_shuffled_expected": placebo_shuffle(),
               "c_mismatched_grid": placebo_grid(h1, h3)}
    lines = [f"[{o['group']}] {o['claim']} | published {o['published']} | derived {o['derived']} | match {o['match']}"
             for o in OUT]
    lines += ["", "Notes"] + NOTES + ["", "Placebos", json.dumps(placebo, indent=1)]
    n_no = sum(o["match"] == "no" for o in OUT)
    lines += ["", f"{len(OUT)} claims, {n_no} do not match"]
    (WS / "results" / "rederive_output.txt").write_text("\n".join(lines) + "\n")
    (WS / "results" / "rederive_output.json").write_text(json.dumps(
        {"claims": OUT, "notes": NOTES, "placebos": placebo, "inputs_read": sorted(READ)}, indent=1,
        default=float) + "\n")
    print("\n".join(l for l in lines if "match no" in l))
    print("\n".join(NOTES))
    print(json.dumps(placebo))
    print(lines[-1])


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    main()
