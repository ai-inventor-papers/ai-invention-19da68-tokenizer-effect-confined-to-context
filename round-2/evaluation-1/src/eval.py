"""Entry point of the re-analysis: run all task scripts and the figure, then aggregate records/.

Usage: CHART_STYLE_DIR=<house style helpers, optional> uv run eval.py
Writes eval_out.json, tables/index.csv, records/writer_brief.json and, if records/corrected_text.json
exists, corrections.md.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
WS = Path(__file__).resolve().parent
sys.path.insert(0, str(WS / "scripts"))

import pandas as pd

import build_corrections as bc

NAMES = {
    1: "task_01_contradicted_statements", 2: "task_02_type_weighting", 3: "task_03_scoring_and_lost_mass",
    4: "task_04_provenance", 5: "task_05_wider_claims", 6: "task_06_baselines", 7: "task_07_exp2_record",
    8: "task_08_strategy_section", 9: "task_09_missing_tables", 10: "task_10_gutenberg_order3",
    11: "task_11_experiment_disagreement", 12: "task_12_equal_vocabulary_vs_yavuz", 13: "task_13_traceability",
}

DEFINITIONS = {
    "G_sign_convention": "G = CE(BPE) - CE(unigram tokenizer), bits per word; negative means BPE is better, positive "
                         "means the unigram tokenizer is better.",
    "CE": "Cross-entropy of the piece n-gram model's word probabilities on the evaluated words, in bits per word, "
          "weighted by word frequency (see each experiment's scoring code for the target counts).",
    "matched_size_rule": "Both tokenizers are compared at the same number of stored n-grams S: CE is interpolated "
                         "linearly in ln S between neighbouring vocabulary sizes that straddle the budget; the "
                         "candidate with the lowest dev CE is taken.",
    "interval_rule": "Per-replicate values, mean +/- t(0.975, n-1)*sd/sqrt(n) (95%) and t(0.95, n-1) (90%), sd with "
                     "ddof 1; corpora are never pooled.",
    "interaction_I": "I = G on matched withheld words minus G on matched in-training words.",
    "vocabulary_and_segmentation_rule_terms": "Vocabulary term = CE(BPE vocabulary, rule R) - CE(unigram vocabulary, "
                                              "rule R); segmentation-rule term = G - vocabulary term.",
    "reproduction_tolerance": "Half a unit of the last printed digit of the claimed value, unless a count (exact) or "
                              "a stated tolerance is given; text claims are compared case-insensitively. "
                              "Figures the source gives as rounded (about 24,000, about 32,000, near 188,000) "
                              "are compared at half a thousand. Under a strict last-digit rule, 219 of the 226 "
                              "checks reproduce.",
}


def run_scripts() -> int:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    scripts = sorted((WS / "scripts").glob("task_*.py"))
    assert len(scripts) == len(NAMES), f"expected {len(NAMES)} task scripts, found {len(scripts)}"
    for script in scripts + [WS / "scripts" / "make_figures.py"]:
        print(f"--- running scripts/{script.name}", flush=True)
        subprocess.run([sys.executable, str(script)], check=True, env=env, cwd=WS)
    return len(scripts)


def finite(x: object) -> bool:
    return isinstance(x, (int, float)) and math.isfinite(x)


def clean(x: object) -> object:
    """Replace NaN and infinities by None, recursively."""
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [clean(v) for v in x]
    return None if isinstance(x, float) and not math.isfinite(x) else x


def example(v: dict) -> dict:
    value = v["value"]
    out = {
        "input": " | ".join(str(v[k]) for k in ("experiment", "corpus", "setting", "quantity")),
        "output": "not evaluable" if isinstance(value, float) and not math.isfinite(value) else str(value),
        "metadata_source_file": v["source_file"],
        "metadata_columns": v["columns"],
        "metadata_expected": "none" if v["expected"] is None else v["expected"],
        "predict_previous_report": v["report"],
    }
    if finite(value):
        out["eval_value"] = value
    if v["expected"] is not None:
        out["eval_reproduced"] = v["reproduced"]
        if finite(v["abs_diff"]):
            out["eval_abs_difference"] = v["abs_diff"]
    return out


def cell_verdicts() -> list[dict]:
    t = pd.read_csv(WS / "tables" / "task11d_pooled_cells.csv", comment="#")
    return [{"corpus": r.corpus, "order": int(r.order), "budget": int(r.budget), "verdict": r.verdict}
            for r in t.itertuples()]


def aggregate(n_completed: int) -> None:
    records = bc.load_records()
    values = [v for n in sorted(records) for v in records[n]["values"]]
    compared = [v for v in values if v["expected"] is not None]
    n_ok = sum(v["reproduced"] == 1 for v in compared)
    sentences = [s for n, _ in bc.SECTIONS for s in records[n]["sentences"]]
    assert len({s["key"] for s in sentences}) == len(sentences), "duplicate sentence keys"
    status = [s["status"] for s in sentences]
    task_metrics, inputs = {}, {}
    for r in records.values():
        task_metrics.update(r["metrics"])
        for k, h in r["inputs"].items():
            assert inputs.setdefault(k, h) == h, f"two hashes for {k}"
    missing = sorted({m for r in records.values() for m in r["missing"]})
    disagreements = [d for n, _ in bc.SECTIONS for d in records[n]["disagreements"]]

    metrics = {
        "n_tasks_completed": n_completed,
        "n_values_compared": len(compared),
        "n_values_reproduced": n_ok,
        "fraction_values_reproduced": n_ok / len(compared),
        "n_report_sentences_checked": sum(x in ("wrong", "partly wrong", "confirmed") for x in status),
        "n_report_sentences_wrong": status.count("wrong"),
        "n_report_sentences_partly_wrong": status.count("partly wrong"),
        "n_report_sentences_confirmed": status.count("confirmed"),
        "max_abs_diff_recomputed_vs_stored_bits": max(r["max_recompute_diff"] for r in records.values()),
        "n_source_files_missing": len(missing),
    }
    for k in ("n_train_hashes_matching", "max_abs_ce_diff_at_v150_bits", "n_cells_explained_by_grid",
              "n_cells_implementation_or_tuning", "n_cells_unexplained", "max_abs_gap_shift_pooled_grid_bits",
              "n_prediction_hashes_matching"):
        metrics[k] = task_metrics[k]

    report_sentences = [{k: s[k] for k in ("key", "section", "status", "level", "report_sentence")} for s in sentences]
    result = {
        "metadata": {
            "evaluation_name": "reanalysis_of_first_results",
            "description": "Check of the earlier report's statements and values against the stored outputs of "
                           "experiments 1-3.",
            "definitions": DEFINITIONS,
            "input_files_sha256": dict(sorted(inputs.items())),
            "task11_cell_verdicts": cell_verdicts(),
            "missing_files": missing,
            "report_sentences": report_sentences,
            "disagreements": disagreements,
        },
        "metrics_agg": metrics,
        "datasets": [{"dataset": NAMES[n], "examples": [example(v) for v in records[n]["values"]]}
                     for n in sorted(records)],
    }
    (WS / "eval_out.json").write_text(json.dumps(clean(result), indent=1, allow_nan=False) + "\n")

    index = [{"table": t["table"], "task": n, "source_files": "; ".join(t["sources"]), "columns": t["columns"]}
             for n in sorted(records) for t in records[n]["tables"]]
    pd.DataFrame(index).to_csv(WS / "tables" / "index.csv", index=False)
    write_brief(records, disagreements)
    print(json.dumps(metrics, indent=1))
    print("examples per dataset:", {d["dataset"]: len(d["examples"]) for d in result["datasets"]})


def write_brief(records: dict[int, dict], disagreements: list[str]) -> None:
    """Compact input for the prose writer; fact blocks shared between sentences are written once."""
    entries, earlier = [], []
    for n, _ in bc.SECTIONS:
        for s in records[n]["sentences"]:
            facts = list(s["facts"])
            best_key, best = None, set()
            for key, other in earlier:
                shared = set(facts) & set(other)
                if len(shared) > len(best) and (len(shared) >= 5 or shared == set(other)):
                    best_key, best = key, shared
            if best_key:
                others = dict(earlier)[best_key]
                note = f"same facts as {best_key}"
                if best != set(others):
                    note += f" (only the {len(best)} lines it shares with this one, not all of its lines)"
                facts = [note] + [f for f in facts if f not in best]
            earlier.append((s["key"], s["facts"]))
            entries.append(dict({k: s[k] for k in ("key", "section", "status", "level", "report_sentence")},
                                facts=facts))
    brief = {"sentences": entries, "disagreements": disagreements, "not_reproduced": bc.not_reproduced(records)}
    (bc.RECORDS / "writer_brief.json").write_text(json.dumps(clean(brief), indent=1, allow_nan=False) + "\n")


def main() -> None:
    n_completed = run_scripts()
    aggregate(n_completed)
    if (bc.RECORDS / "corrected_text.json").exists():
        bc.build()


if __name__ == "__main__":
    main()
