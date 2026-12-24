# Novelty check: end-of-word markers in tokenizer comparisons

A web-only research task that checked whether five claims from a small NLP study comparing BPE and unigram tokenizers under count-based n-gram models have been reported in prior work. The study varies the end-of-word marker convention and asks whether the choice of tokenizer measurably changes how well a subword n-gram baseline predicts English word frequencies.

**Bottom line:** all five claims are partly reported. No single prior work combines the full set of ingredients for the main claim (marker convention varied, BPE vs unigram tokenizer, count-based n-gram model, held-out likelihood). Two neural-model studies (Land and Meister 2026; Gow-Smith et al. 2022) vary markers and compare BPE with a unigram-type tokenizer but use no n-gram model. A speech recognition study (Smit et al. 2021) varies markers with n-gram models and perplexity but uses neither BPE nor the unigram tokenizer.

## Files

- `research_report.md` -- verdicts for all five claims, Yavuz et al. fact sheet and comparison, convention table for how tools and papers mark word boundaries, draft related work (five topics), bibliography status and corrections
- `search_log.md` -- all queries run (general and scholarly modes) and forward-citation lookups
- `reproducibility.md` -- how to retrace this check: tools, environment variables, access limits, steps, query list and list of pages fetched
- `restore_sources.sh` -- re-downloads the main quoted pages and PDFs into scratch/sources/
- `.terminal_claude_agent_struct_out.json` -- structured result with sources, for downstream processing
- `.aii/manifest.yaml` -- how to restore the removed scratch folder

## How to run

There is no experiment code. To read the results, open `research_report.md`.

To re-fetch the main quoted sources:

```bash
bash restore_sources.sh
```

This needs `curl` and network access. It was tested on 2026-12-24 with all 24 downloads succeeding. The downloaded files are placed in `scratch/sources/`.

## Restoring removed files

The only removed folder is `scratch/` (downloaded papers, search dumps, working notes).

- **Downloaded sources** come back with: `bash restore_sources.sh`
- **Search dumps** come back by re-running the queries listed in `search_log.md`. Results may differ because search engines change their indexes over time.
- **Working notes** are not restorable. Nothing in the report depends on them.
