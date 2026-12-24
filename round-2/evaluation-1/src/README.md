# Re-analysis of three subword-tokenizer experiments

This repository is a correction study. It re-analyses three earlier experiments that compare SentencePiece BPE and unigram tokenizers inside small count-based n-gram models predicting isolated English word frequencies on WikiText-103 and Project Gutenberg. It recomputes the numbers a report took from those experiments (not every number: copied pilot values are not recomputed), corrects the report sentences that are wrong, adds tables the report lacked, and tests why experiment 1 (model size) and experiment 3 (segmentation rule and scoring) give different cross-entropy gaps at the same settings. Experiment 2 studies withheld words.

No model is trained and no LLM is called. Everything runs on CPU at zero cost.

Throughout, G is cross-entropy(BPE) minus cross-entropy(unigram) in bits per word. A positive G means the unigram tokenizer predicts better.

## Main results

Of 33 report sentences checked, 9 are wrong, 17 are partly wrong, and 7 are confirmed.

Of 226 claimed values compared with the experiments' stored outputs, 222 reproduce to the precision they were given with. Three of the 222 are figures the source gives as rounded (about 24,000, about 32,000, near 188,000 stored n-grams), compared at half a thousand. Under a strict last-digit rule, 219 of 226 reproduce. Values the scripts recompute differ from the stored ones by at most 5.3e-15 bits.

Where experiments 1 and 3 can be compared directly (vocabulary size 150) they agree: cross-entropy differs by at most 1.7e-13 bits, training word counts are identical in 10 of 10 corpus-replicates, and no SentencePiece training option differs. The difference experiment 3 minus experiment 1, taken replicate by replicate, has a 95% interval that includes zero in all five evaluable cells, so the differences being explained are not distinguishable from zero. Their differences at matched size are attributed to their vocabulary-size grids by a decision rule that applies the same test to all five cells. Pooling both grids moves an experiment's mean gap by at most 0.023 bits. Direct comparison is possible at only one small vocabulary size, and the decision rule was fixed before pooled values were computed but after first-round results had been seen.

Other corrections found in this re-analysis: at order 2 and 50,000 stored n-grams and at order 3 and 200,000, the unseen-word interaction has the opposite sign to the same-order gap. At order 2 with 20,000 stored n-grams the interaction is near zero on both corpora, its intervals include zero, and on Gutenberg it has the same sign as the gap (interaction -0.005, gap -0.018 bits, both intervals including zero). Type weighting in experiment 2 applied to training and tuning, not to evaluation. A lookup table of frequent words beats both subword models at 50,000 stored n-grams on both corpora and at 20,000 on Gutenberg.

## Independent re-derivation

`results/rederive.py` imports nothing from `scripts/` and reads rawer files where it can (experiment 1 per-word log-probabilities for the gaps). It matches the matched-size gaps of experiment 1, experiment 2's interaction and matched-word gaps (from its grid file), the lost probability mass, the lookup-table and character-model values, identical training word counts (10 of 10, hashed independently), the vocabulary-size-150 and pooled-grid values, and the sentence counts 33 = 9 wrong + 17 partly wrong + 7 confirmed.

Placebo tests: swapping the two tokenizers' per-word probabilities at random (1,000 draws per cell) leaves a 95% interval excluding zero in 4.7% to 6.3% of draws, whereas the observed intervals exclude zero in four of five cells (not Gutenberg order 2 at 20,000). Shuffling the claimed values among the checks leaves 4 of 226 reproducing. Giving the grid decision test mismatched replicates makes it fail (0 of 10 training tables match, and the largest difference at size 150 is 0.196 bits).

Not re-derived: the other table values (for example type weighting, frequency bands, robustness variants, and the added missing tables), and the judgements wrong, partly wrong, or confirmed, which were only counted.

## Limits

The code reads the experiments' own stored outputs, so an upstream error in data preparation, tokenizer training, or n-gram code would pass through undetected. There are no new samples and no new significance tests. New comparisons are descriptive. The scope is English, two corpora, isolated words, and small models.

## Repository layout

```
eval.py                     Entry point; runs all task scripts and the
                            figure, aggregates results, writes corrections.md

scripts/
  common.py                 Paths, interval rule, tolerance, record keeping
  task_01_contradicted.py   Contradicted statements
  task_02_type_weighting.py Type weighting
  task_03_scoring_mass.py   Scoring and lost probability mass
  task_04_provenance.py     Provenance
  task_05_wider_claims.py   Claims wider than evidence
  task_06_baselines.py      Baselines
  task_07_exp2_record.py    Experiment 2 record
  task_08_strategy.py       Strategy section
  task_09_missing_tables.py Missing tables
  task_10_gutenberg_order3.py  Gutenberg order 3
  task_11_disagreement.py   Experiment 1 versus 3
  task_12_yavuz.py          Equal vocabulary versus Yavuz et al.
  task_13_traceability.py   Traceability
  make_figures.py           Figure
  build_corrections.py      Assembles corrections.md

corrections.md              Main reader document (generated by eval.py):
                            per report sentence, status, replacement text,
                            tables, and sources

reproducibility.md          How to reproduce the results

eval_out.json               All checked values and aggregate metrics
                            (schema exp_eval_sol_out)
full_eval_out.json          Full copy
mini_eval_out.json          First three examples per dataset
preview_eval_out.json       Truncated preview

inputs/
  exp3_download_revisions.json  Two dataset revision hashes copied from
                            experiment 3's download log (log files are
                            not published)

tables/                     CSV files; footnote lines start with "# "
                            (read with pandas comment="#")
  index.csv                 Lists each table, its source files, and columns

figures/
  gap_against_size.pdf      G against stored n-grams (PDF)
  gap_against_size.png      Same figure (PNG)
  gap_against_size.csv      Plotted values

results/
  rederive.py               Independent re-derivation script
  rederive_output.txt       Re-derivation output (text)
  rederive_output.json      Re-derivation output (JSON)

records/
  task_NN.json              Per-task checked values and facts (NN = 01..13)
  writer_brief.json         Input facts used to build corrections.md
  corrected_text.json       Prose used to build corrections.md; written
                            separately and not regenerated when the scripts
                            are rerun

card/
  figure.png                Summary figure
  spec.json                 Figure specification

pyproject.toml              Project metadata
requirements.txt            Pinned dependencies
uv.lock                     Lock file (Python 3.12)
```

The `logs/` directory is not published.

## How to run

In the published layout this code folder is `round-2/evaluation-1/src` of the repository. The three inputs are sibling folders: `round-1/experiment-1/src` (artifact art_3dSlOu08n6UU), `round-1/experiment-2/src` (artifact art__i1s12n-0anw), and `round-1/experiment-3/src` (artifact art_Ur3aYadEQSTV). No environment variable is needed in that layout. If the inputs are elsewhere, set `ROUND1_DIR` to a folder laid out like `round-1`. Experiment 1 per-model `.npz` files (under `results/units/`) are needed.

```bash
uv sync
uv run eval.py
uv run results/rederive.py
```

For the house-style figure:

```bash
CHART_STYLE_DIR=/ai-inventor/.claude/skills/aii-data-fig-gen/scripts uv run eval.py
```

Without `CHART_STYLE_DIR` the figure is drawn with plain matplotlib and all numbers are unchanged.

The mini and preview JSON files are produced by:

```bash
python3 /ai-inventor/.claude/skills/aii-json/scripts/aii_json_format_mini_preview.py --input eval_out.json
```

See reproducibility.md for details. In tables and eval_out.json the names `experiment_1/...`, `experiment_2/...`, `experiment_3/...` refer to files inside those three input folders.

## Restoring removed files

The only removed item is the virtual environment `.venv/`. Recreate it with:

```bash
uv sync
```

All kept files are small (under 1 MB each). There are no model weights or datasets in this repository.
