# Reproducibility

## Get the artifact

```bash
git clone <URL of the published repository> repo
cd repo/round-2/evaluation-1/src
```

The three inputs are sibling folders in the same repository: `round-1/experiment-1/src` (artifact art_3dSlOu08n6UU), `round-1/experiment-2/src` (artifact art__i1s12n-0anw), and `round-1/experiment-3/src` (artifact art_Ur3aYadEQSTV). No environment variable is needed in that layout. If the inputs are elsewhere, set `ROUND1_DIR` to a folder laid out like `round-1`.

## Environment

Run on Debian GNU/Linux 12 in a Linux container (Ubuntu was not tested). No system packages beyond Python and uv are needed. Python 3.12.14, uv 0.6.14. `uv sync` creates `.venv` from `uv.lock`.

Pinned packages: contourpy==1.4.0, cycler==0.12.1, fonttools==4.69.1, kiwisolver==1.5.1, loguru==0.7.3, matplotlib==3.10.7, numpy==2.2.6, packaging==26.4, pandas==2.3.3, pillow==13.0.0, pyarrow==25.0.0, pyparsing==3.3.4, python-dateutil==4.0.0, pytz==2026.6, scipy==1.16.3, tzdata==2026.6.

## Downloads, API keys, cost

None. No LLM calls, cost 0 USD. No user-uploaded files used.

Optional environment variables, by name: `ROUND1_DIR`, `CHART_STYLE_DIR`. On the machine used here the inputs were not in the published layout, so `ROUND1_DIR` pointed to a folder laid out like `round-1`.

## Commands

All times measured on 2 vCPUs, 16 GiB RAM limit, no GPU.

```bash
uv sync

CHART_STYLE_DIR=/ai-inventor/.claude/skills/aii-data-fig-gen/scripts uv run eval.py
# about 140 s

uv run results/rederive.py
# about 115 s; placebo seed 20261224, 1,000 draws

python3 /ai-inventor/.claude/skills/aii-json/scripts/aii_json_format_mini_preview.py --input eval_out.json

python3 /ai-inventor/.claude/skills/aii-json/scripts/aii_json_validate_schema.py --format exp_eval_sol_out --file "$PWD/eval_out.json"

uv run python /ai-inventor/.claude/skills/aii-data-fig-gen/scripts/chart_gen.py --spec card/spec.json --out card/figure
```

`eval.py` uses no random numbers. It builds `corrections.md` from `records/corrected_text.json`, which was written separately and is not regenerated when the scripts are rerun.

## What a reader should get

`eval_out.json` metrics_agg: 13 tasks, 226 values compared, 222 reproduced (219 strict), 33 report sentences (9 wrong, 17 partly wrong, 7 confirmed), largest recomputed-versus-stored difference 5.3e-15 bits, 0 missing source files, 10 matching training-table hashes, largest cross-entropy difference at size 150: 1.7e-13 bits, 5 cells explained by the vocabulary grid, largest pooled-grid shift 0.023 bits, 3 matching prediction-file hashes.

`results/rederive_output.txt` ends with "86 claims, 0 do not match".

The readers' documents are `corrections.md` (sections 1 to 13), `tables/` (listed in `tables/index.csv`), `figures/gap_against_size.png`, and `card/figure.png`. There is no paper yet for this artifact.

Published copies of input text files may have server paths rewritten, so the recorded SHA-256 of experiment 3's `src/analyze.py` can differ.
