"""Assemble corrections.md from records/task_NN.json and the prose in records/corrected_text.json.

records/corrected_text.json is a flat JSON {key: markdown string}: one entry per sentence key, plus
"_intro", "_disagreements",
"_not_reproduced_note" and "_figure_caption". This script writes no prose of its own.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
RECORDS = WS / "records"

# (task number, heading) in the order of the document
SECTIONS = (
    (1, "Contradicted statements"), (2, "Type weighting"), (4, "Provenance"),
    (3, "All-segmentations test and lost probability mass"), (5, "Claims wider than the evidence"),
    (8, "Strategy section"), (6, "Character-model baseline and lookup table"), (7, "Experiment 2 record"),
    (9, "Missing tables"), (10, "Gutenberg order 3 at 200,000"),
    (11, "Why experiments 1 and 3 differ, and their verdict rules"), (12, "Comparison with Yavuz et al."),
    (13, "Traceability"),
)


def load_records() -> dict[int, dict]:
    return {n: json.loads((RECORDS / f"task_{n:02d}.json").read_text()) for n, _ in SECTIONS}


def claimed_by(value: dict) -> str:
    """'report' if the value's report field contains the claimed number (or text), else 'review'."""
    report = value["report"].replace(",", "")
    expected = value["expected"].replace(",", "").lstrip("+")
    if report == "not reported":
        return "review"
    if re.fullmatch(r"-?\d+(\.\d+)?", expected):
        numbers = [x.lstrip("+") for x in re.findall(r"(?:(?<![\d.])[+-])?\d+(?:\.\d+)?", report)]
        return "report" if expected in numbers else "review"
    return "report" if expected.lower() in report.lower() else "review"


def fmt(v: object) -> str:
    text = f"{v:.6g}" if isinstance(v, float) else str(v)
    return text.replace("|", "\\|")


# readable labels for the table of values that did not reproduce (cell codes of the experiments -> words)
LABELS = {
    "experiment_1": "experiment 1", "exp1": "experiment 1", "experiment_2": "experiment 2", "exp2": "experiment 2",
    "wikitext": "WikiText-103", "gutenberg": "Project Gutenberg",
    "order2_50k": "order 2, 50,000 stored n-grams", "order 3 / 200000": "order 3, 200,000 stored n-grams",
    "order2_50k band 100+": "order 2, 50,000 stored n-grams, words seen 100 or more times",
    "best_B20000": "best model within 20,000 stored n-grams",
    "type minus token CE_H, unigram": "type- minus token-weighted cross-entropy on withheld words, unigram tokenizer",
    "BPE lead order 3 at 200k": "BPE lead", "I_part": "contribution to I",
}


def not_reproduced(records: dict[int, dict]) -> list[dict]:
    keys = ("experiment", "corpus", "setting", "quantity", "expected", "value")
    return [dict({k: v[k] for k in keys}, claimed_by=claimed_by(v))
            for n, _ in SECTIONS for v in records[n]["values"] if v["reproduced"] == 0]


def build(text_path: Path = RECORDS / "corrected_text.json", out_path: Path = WS / "corrections.md") -> None:
    records = load_records()
    text = json.loads(text_path.read_text())
    needed = ["_intro", "_disagreements", "_not_reproduced_note", "_figure_caption"]
    needed += [s["key"] for n, _ in SECTIONS for s in records[n]["sentences"]]
    missing = [k for k in needed if k not in text]
    if missing:
        print(f"WARNING WARNING: corrected_text.json lacks {len(missing)} key(s): {', '.join(missing)}. "
              "corrections.md was NOT written.", file=sys.stderr)
        raise SystemExit(1)
    unused = sorted(set(text) - set(needed))
    if unused:
        print(f"WARNING: unused keys in corrected_text.json: {', '.join(unused)}", file=sys.stderr)

    out = ["# Corrections to the first results", "", text["_intro"], ""]
    for number, (task, title) in enumerate(SECTIONS, 1):
        out += [f"## {number}. {title}", ""]
        for s in records[task]["sentences"]:
            if s["report_sentence"] is None:
                out += ["**Report sentence:** missing content", ""]
            else:
                out += ["**Report sentence:**", "", "> " + s["report_sentence"].replace("\n", "\n> "), ""]
            label = "New text" if s["status"] == "missing content" else "Corrected sentence"
            out += [f"**Status:** {s['status']} · **Level:** {s['level']}", "", f"**{label}:**", "",
                    text[s["key"]], "",
                    "**Tables:** " + (", ".join(f"[{t}]({t})" for t in s["tables"]) or "none"), "",
                    "**Source files:** " + (", ".join(f"`{x}`" for x in s["sources"]) or "none"), ""]
        if task == 5:  # the figure behind the model-size statements
            out += ["![gap against model size](figures/gap_against_size.png)", "", text["_figure_caption"], ""]
    out += ["## Documentation versus data files", "", text["_disagreements"], "",
            "## Claimed values that did not reproduce", "", text["_not_reproduced_note"], "",
            "| experiment | corpus | setting | quantity | claimed | recomputed | claimed by |",
            "|---|---|---|---|---|---|---|"]
    for r in not_reproduced(records):
        out.append("| " + " | ".join(fmt(LABELS.get(r[k], r[k])) for k in (
            "experiment", "corpus", "setting", "quantity", "expected", "value", "claimed_by")) + " |")
    out_path.write_text("\n".join(out) + "\n")
    print(f"written: {out_path.name}")


if __name__ == "__main__":
    build()
