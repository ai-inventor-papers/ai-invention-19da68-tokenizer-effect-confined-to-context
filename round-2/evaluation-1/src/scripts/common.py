"""Shared paths, interval rule, reproduction tolerance and record keeping.

Every task script creates one `Task`, registers each checked value, report
sentence, table and discrepancy on it, and calls `Task.save()`, which writes
`records/task_NN.json`. `eval.py` builds `eval_out.json` from those records.

The three experiment directories are only read. In the published repository this
file is in round-2/evaluation-1/src/scripts/ and the inputs are in
round-1/experiment-N/src/. ROUND1_DIR overrides the location of round-1/.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import resource
import sys
from pathlib import Path
from typing import Any, Iterable, Sequence

import numpy as np
import pandas as pd
from loguru import logger
from scipy import stats

WS = Path(__file__).resolve().parents[1]
# Inputs, ROUND1_DIR/experiment-N/src:
#   experiment 1 = art_3dSlOu08n6UU
#   experiment 2 = art__i1s12n-0anw
#   experiment 3 = art_Ur3aYadEQSTV
ROUND1 = Path(os.environ.get("ROUND1_DIR", WS.parents[2] / "round-1")).resolve()


def _exp_dir(n: int) -> Path:
    # not resolved further: an experiment folder may itself be a symlink
    return ROUND1 / f"experiment-{n}" / "src"


EXP = {1: _exp_dir(1), 2: _exp_dir(2), 3: _exp_dir(3)}
TABLES, FIGURES, RECORDS, LOGS = (WS / d for d in ("tables", "figures", "records", "logs"))
for _d in (TABLES, FIGURES, RECORDS, LOGS):
    _d.mkdir(exist_ok=True)

CORPORA = ("wikitext", "gutenberg")
REPS = (0, 1, 2, 3, 4)
INTERVAL_RULE = ("intervals: per-replicate values, mean +/- t(0.975, n-1)*sd/sqrt(n) (95%; t=2.776 for n=5) "
                 "and t(0.95, n-1) (90%; t=2.132), sd with ddof 1; corpora are never pooled")

try:  # Linux only; this job needs well under 4 GB
    resource.setrlimit(resource.RLIMIT_AS, (12 * 1024**3, 12 * 1024**3))
except (ValueError, OSError):
    pass

logger.remove()
logger.add(sys.stdout, level="INFO", format="{time:HH:mm:ss}|{level:<7}|{message}")
logger.add(LOGS / "run.log", rotation="30 MB", level="DEBUG")

_INPUTS: dict[str, str] = {}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(exp: int, relpath: str) -> str:
    """Published name of an input file (never an absolute path)."""
    return f"experiment_{exp}/{relpath}"


def src(exp: int, relpath: str) -> Path:
    """Path of an input file of experiment `exp`; records its SHA-256."""
    path = EXP[exp] / relpath
    if not path.exists():
        raise FileNotFoundError(rel(exp, relpath))
    key = rel(exp, relpath)
    if key not in _INPUTS:
        _INPUTS[key] = sha256(path)
    return path


def read_csv(exp: int, relpath: str, **kw: Any) -> pd.DataFrame:
    return pd.read_csv(src(exp, relpath), **kw)


def read_json(exp: int, relpath: str) -> Any:
    return json.loads(src(exp, relpath).read_text())


def interval(values: Iterable[float]) -> dict[str, float]:
    """Mean, sd and t intervals over replicates (NaN values dropped)."""
    g = np.asarray([v for v in values if v is not None and not math.isnan(float(v))], dtype=float)
    n = len(g)
    out = {k: float("nan") for k in ("mean", "sd", "ci95_lo", "ci95_hi", "ci90_lo", "ci90_hi")}
    out["n"] = n
    if n:
        out["mean"] = float(g.mean())
    if n >= 2:
        out["sd"] = float(g.std(ddof=1))
        se = out["sd"] / math.sqrt(n)
        for level, tag in ((0.95, "95"), (0.90, "90")):
            h = float(stats.t.ppf(0.5 + level / 2, n - 1)) * se
            out[f"ci{tag}_lo"], out[f"ci{tag}_hi"] = out["mean"] - h, out["mean"] + h
    return out


def tolerance(expected: str) -> float:
    """Half a unit of the last printed digit of an expected value given as text."""
    s = str(expected).strip().lstrip("+-").replace(",", "").rstrip("%")
    return 0.5 * 10.0 ** -(len(s.split(".")[1]) if "." in s else 0)


def _num(x: Any) -> float | None:
    try:
        f = float(str(x).replace(",", "").rstrip("%")) if isinstance(x, str) else float(x)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(f) else f


class Task:
    def __init__(self, num: int, slug: str) -> None:
        self.num, self.slug = num, slug
        self.values: list[dict] = []
        self.sentences: list[dict] = []
        self.tables: list[dict] = []
        self.disagreements: list[str] = []
        self.missing: list[str] = []
        self.metrics: dict[str, float] = {}
        self.extra: dict[str, Any] = {}
        self.max_recompute_diff = 0.0

    def value(self, *, experiment: str, corpus: str, setting: str, quantity: str, value: Any,
              source_file: str, columns: str, expected: str | None = None, report: str = "not reported",
              tol: float | None = None) -> Any:
        """Register one checked value.

        `expected` is the claimed value AS PRINTED (text, e.g. "+0.145", "17.05", "25"); the tolerance is
        half a unit of its last digit unless `tol` is given (counts: pass tol=0). A text expectation that
        is not a number is compared as a case-insensitive string. Pass expected=None when nothing is claimed.
        `report` is the report's own value or sentence for this quantity.
        """
        rec: dict[str, Any] = {
            "experiment": experiment, "corpus": corpus, "setting": setting, "quantity": quantity,
            "value": value.item() if isinstance(value, np.generic) else value,
            "expected": None if expected is None else str(expected), "report": str(report),
            "source_file": source_file, "columns": columns, "reproduced": None, "abs_diff": None,
        }
        if expected is not None:
            v, e = _num(value), _num(str(expected))
            if e is None:
                rec["reproduced"] = int(str(value).strip().lower() == str(expected).strip().lower())
            elif v is None:
                rec["reproduced"] = 0
            else:
                t = tolerance(expected) if tol is None else tol
                rec["tol"] = t
                rec["abs_diff"] = abs(v - e)
                rec["reproduced"] = int(abs(v - e) <= t + 1e-12)
        self.values.append(rec)
        return value

    def recomputed(self, label: str, recomputed: float, stored: float, limit: float = 1e-6) -> None:
        """Compare a value recomputed from raw arrays/rows with the experiment's own stored value (bits)."""
        if recomputed != recomputed and stored != stored:
            return
        d = abs(float(recomputed) - float(stored))
        if not d <= limit:
            self.disagreements.append(f"recomputed differs from stored by {d:.3g} bits: {label} "
                                      f"(recomputed {recomputed:.6f}, stored {stored:.6f})")
        if d == d:
            self.max_recompute_diff = max(self.max_recompute_diff, d)

    def sentence(self, *, key: str, section: int, report_sentence: str | None, status: str, level: str,
                 facts: Sequence[str], tables: Sequence[str], sources: Sequence[str]) -> None:
        """One report sentence (verbatim) or one piece of missing content (report_sentence=None).

        `facts` are short factual statements with the recomputed numbers; the reader-facing corrected
        sentence is written from them later.
        """
        assert status in ("wrong", "partly wrong", "confirmed", "missing content"), status
        assert level in ("value", "finding", "conclusion"), level
        if report_sentence is not None:
            report_sentence = report_sentence.removeprefix("<<").removesuffix(">>")
        self.sentences.append({"key": key, "section": section, "report_sentence": report_sentence,
                               "status": status, "level": level, "facts": list(facts),
                               "tables": list(tables), "sources": list(sources)})

    def table(self, name: str, df: pd.DataFrame, *, sources: Sequence[str], columns: str,
              note: str = "", intervals: bool = True) -> str:
        """Write tables/<name>.csv with footnote lines starting with '# ' (read with comment='#')."""
        path = TABLES / f"{name}.csv"
        foot = [f"# source: {'; '.join(sources)}", f"# columns: {columns}"]
        if intervals:
            foot.append(f"# {INTERVAL_RULE}")
        if note:
            foot.append(f"# note: {note}")
        body = df.to_csv(index=False, float_format="%.6g")
        assert "#" not in body, f"'#' inside table {name} would break comment-aware reading"
        path.write_text(body + "\n".join(x.replace("\n", " ") for x in foot) + "\n")
        self.tables.append({"table": f"tables/{name}.csv", "sources": list(sources), "columns": columns})
        return f"tables/{name}.csv"

    def save(self) -> None:
        out = {"task": self.num, "slug": self.slug, "values": self.values, "sentences": self.sentences,
               "tables": self.tables, "disagreements": self.disagreements, "missing": self.missing,
               "metrics": self.metrics, "extra": self.extra, "max_recompute_diff": self.max_recompute_diff,
               "inputs": dict(_INPUTS)}
        path = RECORDS / f"task_{self.num:02d}.json"
        path.write_text(json.dumps(out, indent=1, default=float))
        n_exp = sum(v["reproduced"] is not None for v in self.values)
        n_ok = sum(v["reproduced"] == 1 for v in self.values)
        logger.info(f"task {self.num:02d} {self.slug}: {len(self.values)} values, {n_ok}/{n_exp} expected "
                    f"reproduced, {len(self.sentences)} sentences, {len(self.tables)} tables")
        for v in self.values:
            if v["reproduced"] == 0:
                logger.warning(f"NOT reproduced: {v['experiment']}|{v['corpus']}|{v['setting']}|"
                               f"{v['quantity']}: got {v['value']} expected {v['expected']}")
