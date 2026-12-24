# Corrections to the first results

This document checks 33 sentences from the report on BPE and unigram tokenizers in count-based n-gram models over subword pieces of isolated English words and adds 12 passages the report lacks. G is the cross-entropy under BPE minus the cross-entropy under the unigram tokenizer, in bits per word. A positive G means the unigram tokenizer predicts better.

Three experiments are checked. Experiment 1 tests the effect of model size (number of stored n-grams) on the gap. Experiment 2 tests whether the gap differs between words withheld from training and words seen during training. Experiment 3 decomposes the gap into a vocabulary term and a segmentation-rule term, and tests whether scoring all segmentations rather than one removes the gap. Two corpora are used throughout, WikiText-103 and Project Gutenberg, and results are never pooled across them. All intervals are 95% t-intervals over 5 replicates.

Of the 33 report sentences checked, 9 are wrong, 17 are partly wrong, and 7 are confirmed. Of 226 claimed values compared against the experiments' stored outputs, 222 reproduce to the printed precision. Three of the 222 are figures the source gives as rounded (about 24,000, about 32,000, near 188,000 stored n-grams), compared at half a thousand; under a strict last-digit rule 219 of 226 reproduce. Recomputed values match the stored ones to within 5e-15 bits. Nothing was retrained and no new significance tests were run. Because this evaluation reads the experiments' own stored outputs, an error made upstream in the experiments themselves would not be detected.

## 1. Contradicted statements

**Report sentence:**

> The unseen-word interaction I is negative at order 2 / 50,000 (BPE gains more on unseen words), and positive at order 3 / 200,000 (unigram gains more on unseen words), tracking the sign of the same-order gap.

**Status:** wrong · **Level:** conclusion

**Corrected sentence:**

The unseen-word interaction I (G on matched withheld words minus G on matched in-training words) is negative at order 2 / 50,000 (WikiText -0.130 [-0.184, -0.076], Gutenberg -0.085 [-0.123, -0.047]) and positive at order 3 / 200,000 on WikiText (+0.096 [+0.056, +0.136]). At the two settings the report names (order 2 at 50,000 and order 3 at 200,000), I has the sign opposite to the same-order gap. At order 2 with 20,000 stored n-grams the interaction is near zero on both corpora (WikiText +0.004, Gutenberg -0.005, intervals including zero), and on Gutenberg it has the same sign as the gap (interaction -0.005, gap -0.018 bits, both intervals including zero). At 50,000 stored n-grams, I is negative because the unigram advantage on in-training words is absent on withheld words, not because BPE predicts unseen words better.

What was wrong: The report said I tracks the sign of the same-order gap. It is opposite at the two settings the report names. Negative I does not show that BPE predicts unseen words better.

**Tables:** [tables/t1a_unseen_interaction.csv](tables/t1a_unseen_interaction.csv)

**Source files:** `experiment_1/results/primary_contrasts.csv`, `experiment_2/results/contrasts.csv`

**Report sentence:**

> At 200,000 stored n-grams the two tokenizers are within 0.03 bits of each other.

**Status:** partly wrong · **Level:** finding

**Corrected sentence:**

At the best model within 200,000 stored n-grams the two tokenizers are within 0.03 bits of each other on both corpora. At order 3 and exactly 200,000 stored n-grams on WikiText, however, BPE is better by 0.037 [0.027, 0.047] in experiment 1 and 0.034 [0.029, 0.039] in experiment 3, both outside the 0.03-bit bound.

What was wrong: The 0.03-bit bound holds only for the best-model comparison, not for the fixed order-3 cell at 200,000 on WikiText.

**Tables:** [tables/t1b_gap_at_200k.csv](tables/t1b_gap_at_200k.csv)

**Source files:** `experiment_1/results/primary_contrasts.csv`, `experiment_3/results/decomposition.csv`

**Report sentence:**

> BPE dominates at small budgets (by 0.5-1.0 bits) because its order-1 models with large vocabularies encode frequent words as single tokens, but the advantage vanishes at 200,000.

**Status:** partly wrong · **Level:** conclusion

**Corrected sentence:**

BPE is the better tokenizer at the two smaller budgets, by 0.45 to 1.01 bits per word. Every BPE model selected at 20,000 and 50,000 stored n-grams is order 1. The unigram tokenizer also selects order 1 in all cases except Gutenberg at 50,000, where it selects order 2 at vocabulary size 2,200. At 200,000 the advantage vanishes.

What was wrong: The causal clause about single-token encoding of frequent words was not tested by these experiments. The quoted range's lower end is 0.45 (Gutenberg at 50,000), not 0.5.

**Tables:** [tables/t1c_best_within_budget.csv](tables/t1c_best_within_budget.csv), [tables/t1c_selected_models.csv](tables/t1c_selected_models.csv)

**Source files:** `experiment_1/results/primary_contrasts.csv`

**Report sentence:**

> BPE dominates at the two smaller budgets (by 0.6-1.0 bits), because order-1 BPE models with large vocabularies effectively encode frequent words as single tokens and outperform the unigram tokenizer's larger set of shorter pieces.

**Status:** partly wrong · **Level:** conclusion

**Corrected sentence:**

BPE is the better tokenizer at the two smaller budgets, by 0.45 to 1.01 bits per word. At both budgets every BPE model selected is order 1. The unigram tokenizer also selects order 1 except on Gutenberg at 50,000, where the two tokenizers do not select the same configuration.

What was wrong: The range 0.6-1.0 excluded Gutenberg at 50,000 (lead 0.451 bits). The claim that BPE outperforms the unigram tokenizer's larger set of shorter pieces is not merely untested but contradicted: wherever both tokenizers select order 1 they use the same vocabulary size, so the unigram model has no larger set of pieces.

**Tables:** [tables/t1c_best_within_budget.csv](tables/t1c_best_within_budget.csv), [tables/t1c_selected_models.csv](tables/t1c_selected_models.csv)

**Source files:** `experiment_1/results/primary_contrasts.csv`

**Report sentence:**

> The frozen prediction that the gap would be detectable at vocabulary size 100 failed.

**Status:** partly wrong · **Level:** finding

**Corrected sentence:**

The frozen prediction that at vocabulary size 100 the unigram tokenizer would be better at orders 2 through 4 failed: at no order from 2 to 4 on either corpus was the unigram tokenizer better with an interval excluding zero. On WikiText the gap intervals include zero at orders 2-4. On Gutenberg the gap is significantly negative at orders 2 and 3 (BPE better, opposite to the prediction) and includes zero at order 4.

What was wrong: The prediction was about direction (unigram better at orders 2-4), not about the gap being detectable. Many gaps at vocabulary 100 are clearly non-zero.

**Tables:** [tables/t1d_gap_v100.csv](tables/t1d_gap_v100.csv)

**Source files:** `experiment_1/results/predictions_frozen.md`, `experiment_1/results/equal_V_gap.csv`

**Report sentence:**

> At that size the two tokenizers produce nearly identical vocabularies.

**Status:** wrong · **Level:** finding

**Corrected sentence:**

At vocabulary size 100, the two tokenizers share 67 to 80 pieces across replicates, and only 41% to 49% of test word types are segmented identically.

What was wrong: The vocabularies are not nearly identical, and most words are segmented differently.

**Tables:** [tables/t1d_segmentation_v100.csv](tables/t1d_segmentation_v100.csv)

**Source files:** `experiment_1/results/units/{corpus}_r{0-4}_{bpe,unigram}_V100_main.npz`

## 2. Type weighting

**Report sentence:**

> Type-weighted evaluation. Type-weighted cross-entropy makes most tokenizer differences smaller and not statistically significant.

**Status:** partly wrong · **Level:** finding

**Corrected sentence:**

Under type-weighted training (training and discount-tuning counts reduced to 0 or 1, while the evaluation target remains token frequency), 8 of 11 evaluable withheld-word gaps are not significant after Holm correction. Of the 11 type-weighted gaps, 4 are smaller in magnitude than the token-weighted gap and 7 are larger. Three type-weighted gaps are significant, all favouring the unigram tokenizer at the two smaller budgets.

What was wrong: The statement that type weighting makes most differences smaller is incorrect: 7 of 11 type-weighted gaps are larger. The evaluation target is not type-weighted.

**Tables:** [tables/t2a_type_vs_token.csv](tables/t2a_type_vs_token.csv)

**Source files:** `experiment_2/results/contrasts.csv`, `experiment_2/run_grid.py`, `experiment_2/analyse.py`

**Report sentence:**

> The order-3 gap reverses sign under type weighting in Experiment 2 but does not reach significance.

**Status:** wrong · **Level:** finding

**Corrected sentence:**

The order-3 / 200,000 withheld-word gap on WikiText does not reverse sign under type-weighted training. Under both weightings the mean is positive (token-weighted +0.072, type-weighted +0.038 [+0.012, +0.065]), though the type-weighted result does not reach significance after Holm correction (p = 0.098). Four other gaps do change sign between weightings.

What was wrong: There is no sign reversal at order 3 / 200,000. The gaps that change sign are at other budgets and orders.

**Tables:** [tables/t2a_type_vs_token.csv](tables/t2a_type_vs_token.csv)

**Source files:** `experiment_2/results/contrasts.csv`, `experiment_2/run_grid.py`, `experiment_2/analyse.py`

**Report sentence:**

> With type-weighted evaluation (we define type-weighted as counting each word type once rather than by token frequency), I at order 2 / 50,000 is +0.012 (WikiText) and +0.054 (Gutenberg), both not significant.

**Status:** partly wrong · **Level:** finding

**Corrected sentence:**

Under type-weighted training (training and discount-tuning counts reduced to 0 or 1, with the evaluation target still based on token frequency), I at order 2 / 50,000 is +0.012 [-0.009, +0.034] on WikiText and +0.054 [+0.016, +0.091] on Gutenberg, both not significant after Holm correction. On Gutenberg the 95% interval excludes zero although the Holm-adjusted p-value is above 0.05.

What was wrong: The report defined type-weighted as counting each word type once in evaluation. Type weighting applies to training and discount tuning only. The evaluation target remains token counts.

**Tables:** [tables/t2a_type_vs_token.csv](tables/t2a_type_vs_token.csv), [tables/t2b_type_minus_token_CE_withheld.csv](tables/t2b_type_minus_token_CE_withheld.csv)

**Source files:** `experiment_2/results/contrasts.csv`, `experiment_2/run_grid.py`, `experiment_2/analyse.py`, `experiment_2/core.py`, `experiment_2/make_sets.py`

## 3. Provenance

**Report sentence:**

> Models were compared at the same n-gram order and the same number of stored n-grams, using PCHIP interpolation across vocabulary sizes to hit the target budget exactly.

**Status:** partly wrong · **Level:** value

**Corrected sentence:**

Models were compared at the same n-gram order and the same number of stored n-grams, using linear interpolation in log stored n-grams between neighbouring vocabulary sizes. PCHIP interpolation appears only in experiment 3 as a robustness check, where it differs from the linear value by at most 0.0102 bits. The reported numbers use the linear method in all three experiments.

What was wrong: The report said PCHIP. All three experiments use linear interpolation in log stored n-grams.

**Tables:** none

**Source files:** `experiment_1/analyze.py`, `experiment_2/core.py`, `experiment_3/src/analyze.py`, `experiment_3/results/interpolation_robustness.csv`

**Report sentence:**

> The matched-size comparisons rely on PCHIP interpolation between vocabulary sizes.

**Status:** wrong · **Level:** value

**Corrected sentence:**

The matched-size comparisons use linear interpolation in log stored n-grams between neighbouring vocabulary sizes, not PCHIP.

What was wrong: All three experiments interpolate linearly in log stored n-grams. PCHIP is used only as a robustness check in experiment 3.

**Tables:** none

**Source files:** `experiment_1/analyze.py`, `experiment_2/core.py`, `experiment_3/src/analyze.py`, `experiment_3/results/interpolation_robustness.csv`

**Report sentence:**

> Corpora: WikiText-103 (Salesforce/wikitext, snapshot 28973b04) and Project Gutenberg (gutenberg_english, snapshot 28973b04f28f)

**Status:** partly wrong · **Level:** value

**Corrected sentence:**

Corpora: WikiText-103 (Salesforce/wikitext, revision b08601e) and Project Gutenberg (sedthh/gutenberg_english, revision 28973b04). Experiment 3 does not pin revisions in code. They are known from its download log.

What was wrong: The report gave the Gutenberg revision hash (28973b04) as the WikiText snapshot. The WikiText revision is b08601e04326c79dfdd32d625aee71d232d685c3.

**Tables:** [tables/t4b_dataset_revisions.csv](tables/t4b_dataset_revisions.csv)

**Source files:** `experiment_1/config.py`, `experiment_1/results/data_manifest.json`, `experiment_2/prep_data.py`, `experiment_3/logs/download.log`

**Report sentence:**

> The order-2/20,000 gap on WikiText moved from -0.062 to -0.087 after adding midpoints, a shift of 0.025 bits that does not change the result

**Status:** confirmed · **Level:** value

**Corrected sentence:**

The order-2 / 20,000 gap on WikiText moved from -0.062 to -0.087 after adding midpoint vocabulary sizes, a shift of 0.025 bits that does not change the result.

**Tables:** [tables/t4c_midpoint_sensitivity.csv](tables/t4c_midpoint_sensitivity.csv)

**Source files:** `experiment_1/results/interp_sensitivity.csv`

**Report sentence:**

> midpoint vocabulary sizes were added, moving the order-2/20,000 gaps up by about 0.035 bits.

**Status:** wrong · **Level:** value

**Corrected sentence:**

Midpoint vocabulary sizes were added, moving the order-2 / 20,000 gaps down (toward BPE) by 0.025 bits on WikiText and 0.035 bits on Gutenberg. No contrast changed its verdict.

What was wrong: The report said "up by about 0.035 bits." Both shifts are downward. The 0.035-bit figure is the Gutenberg shift, not the WikiText one.

**Tables:** [tables/t4c_midpoint_sensitivity.csv](tables/t4c_midpoint_sensitivity.csv)

**Source files:** `experiment_1/results/interp_sensitivity.csv`

**Report sentence:**

> Three of 22 checks failed.

**Status:** partly wrong · **Level:** value

**Corrected sentence:**

Three of 25 built-in checks failed: Kneser-Ney had higher development cross-entropy than Witten-Bell in 7.5% of (model, order) cells (limit 5%), two contrasts were incomplete (limit 0), and the maximum interpolation error was 0.055 bits (limit 0.01).

What was wrong: The report said "three of 22". The file has 25 entries, of which 22 pass and 3 fail.

**Tables:** [tables/t4d_checks.csv](tables/t4d_checks.csv)

**Source files:** `experiment_1/results/checks.json`

**Report sentence:**

> Witten-Bell smoothing gives the same result in every cell: the gaps differ by at most 0.002 bits from their Kneser-Ney counterparts.

**Status:** partly wrong · **Level:** value

**Corrected sentence:**

Witten-Bell smoothing gives the same direction in every cell. The largest absolute difference from the Kneser-Ney gap is 0.011 bits (best model within 200,000 on WikiText), and two contrasts differ by more than 0.002 bits.

What was wrong: The stated bound of 0.002 bits is too tight. The actual maximum is 0.011 bits.

**Tables:** [tables/t4e_witten_bell.csv](tables/t4e_witten_bell.csv)

**Source files:** `experiment_1/results/primary_contrasts.csv`

**Report sentence:**

> The order-2 gap at 50,000 remains positive (unigram better) but the gap shrinks from +0.145 to +0.026.

**Status:** partly wrong · **Level:** finding

**Corrected sentence:**

On WikiText at order 2 and 50,000 stored n-grams, the gap shrinks from +0.145 [+0.116, +0.174] at 5 million training words to +0.026 [+0.019, +0.033] at 500,000 words, remaining positive (unigram tokenizer better). Gutenberg at 50,000 cannot be reached with 500,000 training words. At 20,000 and order 2, the WikiText gap changes sign (positive at 500,000 words, negative at 5 million).

What was wrong: The claim was not restricted to WikiText. The shrinkage at 50,000 applies only to WikiText, and at 20,000 the gap reverses rather than simply shrinking.

**Tables:** [tables/t4f_training_size.csv](tables/t4f_training_size.csv)

**Source files:** `experiment_1/results/training_size.csv`

## 4. All-segmentations test and lost probability mass

**Report sentence:**

> Scoring with marginal likelihood ... changes the gap by at most 0.034 bits.

**Status:** confirmed · **Level:** value

**Corrected sentence:**

Scoring with the all-segmentations (marginal likelihood) score changes the gap by at most 0.034 bits over the five reached primary matched-size cells.

**Tables:** [tables/t3a_marginal_scoring.csv](tables/t3a_marginal_scoring.csv)

**Source files:** `experiment_3/results/decomposition.csv`, `experiment_3/src/analyze.py`, `experiment_3/results/predictions_frozen.md`

**Report sentence:**

> The alternative explanation that the gap comes only from scoring one segmentation per word is not supported: in 0 of 3 primary WikiText cells and 0 of 2 primary Gutenberg cells does the marginal-scoring gap fall inside the matched-size confidence interval.

**Status:** wrong · **Level:** finding

**Corrected sentence:**

The implemented rival test checks whether the 90% interval of the all-segmentations gap lies inside the plus or minus 0.02 margin at each primary budget. It does not pass in any of the five reached cells (0 of 3 on WikiText, 0 of 2 on Gutenberg), so the rival explanation that the gap is an artifact of scoring one segmentation per word is not supported.

What was wrong: The report described a different test: whether the all-segmentations gap falls inside the matched-size confidence interval. Under that test, 4 of 5 cells would pass. The implemented test checks whether the 90% interval fits inside plus or minus 0.02.

**Tables:** [tables/t3a_marginal_scoring.csv](tables/t3a_marginal_scoring.csv)

**Source files:** `experiment_3/results/decomposition.csv`, `experiment_3/src/analyze.py`, `experiment_3/results/predictions_frozen.md`

**Report sentence:**

> On WikiText the unigram tokenizer loses 0.037 bits at 20,000 and 0.029 bits at 50,000 stored n-grams, while BPE loses less.

**Status:** partly wrong · **Level:** value

**Corrected sentence:**

Lost mass is the probability the n-gram model gives to piece sequences that the tokenizer's own segmenter would never produce (non-canonical), in bits. On WikiText the unigram tokenizer's own lost mass is 0.037 bits at 20,000 stored n-grams and 0.031 bits at 50,000. BPE's own lost mass is 0.000 and 0.001 bits at those budgets. The unigram-minus-BPE differences are 0.037 [0.034, 0.039] bits at 20,000 and 0.029 [0.028, 0.031] bits at 50,000.

What was wrong: The figure 0.029 at 50,000 is the unigram-minus-BPE difference, not the unigram tokenizer's own loss (0.031).

**Tables:** [tables/t3b_lost_mass.csv](tables/t3b_lost_mass.csv)

**Source files:** `experiment_3/results/matched_size.csv`, `experiment_3/results/predictions_frozen.md`

**Report sentence:**

> On Gutenberg the difference is smaller: the unigram tokenizer loses 0.023 and 0.013 bits.

**Status:** partly wrong · **Level:** value

**Corrected sentence:**

On Gutenberg the unigram tokenizer's own lost mass is 0.023 bits at 20,000 stored n-grams and 0.014 bits at 50,000. BPE's own lost mass is 0.000 and 0.001 bits at those budgets. The unigram-minus-BPE differences are 0.023 [0.020, 0.025] bits at 20,000 and 0.013 [0.012, 0.015] bits at 50,000.

What was wrong: The figure 0.013 at 50,000 is the unigram-minus-BPE difference, not the unigram tokenizer's own loss (0.014).

**Tables:** [tables/t3b_lost_mass.csv](tables/t3b_lost_mass.csv)

**Source files:** `experiment_3/results/matched_size.csv`, `experiment_3/results/predictions_frozen.md`

## 5. Claims wider than the evidence

**Report sentence:**

> The gap at 50,000 comes from vocabulary, not from the segmentation rule.

**Status:** confirmed · **Level:** conclusion

**Corrected sentence:**

At 50,000 stored n-grams and order 2, the gap comes from vocabulary, not from the segmentation rule. This holds in both corpora and under both tested segmentation rules, but it is not a general property: it does not hold at 20,000 stored n-grams, nor at 200,000 on WikiText.

**Tables:** [tables/t5a_decomposition.csv](tables/t5a_decomposition.csv)

**Source files:** `experiment_3/results/decomposition.csv`

**Report sentence:**

> The vocabulary term accounts for 1.5 to 2.2 times the total gap because BPE's segmentation rule partially offsets it.

**Status:** confirmed · **Level:** conclusion

**Corrected sentence:**

The vocabulary term accounts for 1.5 to 2.2 times the total gap at order 2 and 50,000 stored n-grams under the Viterbi rule (1.5 to 2.5 under longest match), because BPE's segmentation-rule term partially offsets the vocabulary term.

**Tables:** [tables/t5a_decomposition.csv](tables/t5a_decomposition.csv)

**Source files:** `experiment_3/results/decomposition.csv`

**Report sentence:**

> comes primarily from its vocabulary, not from its segmentation rule.

**Status:** partly wrong · **Level:** conclusion

**Corrected sentence:**

At order 2 and 50,000 stored n-grams the gap comes primarily from the vocabulary, not from the segmentation rule. This conclusion holds in both corpora under both tested rules at that cell, but does not hold at every budget.

What was wrong: The statement was written as a general claim. It fails at 20,000 stored n-grams and at 200,000 on WikiText, where the segmentation-rule term dominates or the vocabulary term has the wrong sign.

**Tables:** [tables/t5a_decomposition.csv](tables/t5a_decomposition.csv)

**Source files:** `experiment_3/results/decomposition.csv`

**Report sentence:**

> The gap reverses sign with model size.

**Status:** partly wrong · **Level:** conclusion

**Corrected sentence:**

The sign of the gap depends on model size within a fixed n-gram order. On WikiText at order 2, BPE is better at small sizes and the unigram tokenizer is better from about 31,623 stored n-grams on. On Gutenberg at order 2, the mean changes sign several times across the grid, so there is no single reversal point.

What was wrong: The report compared order 2 at 50,000 with order 3 at 200,000, mixing model size and n-gram order. Within a fixed order the direction depends on model size, but the two quoted values are from different orders.

**Tables:** [tables/t5b_matched_curve.csv](tables/t5b_matched_curve.csv), [tables/t5b_order2_sign_segments.csv](tables/t5b_order2_sign_segments.csv)

**Source files:** `experiment_1/results/matched_curve.csv`, `experiment_1/results/primary_contrasts.csv`, `experiment_3/results/decomposition.csv`

**Report sentence:**

> At 50,000 stored n-grams and order 2, the unigram tokenizer is better by 0.145 to 0.175 bits per word.

**Status:** confirmed · **Level:** value

**Corrected sentence:**

At 50,000 stored n-grams and order 2, the unigram tokenizer is better by 0.145 to 0.175 bits per word. Experiment 1 gives 0.145 [0.116, 0.174] on WikiText and 0.174 [0.158, 0.191] on Gutenberg. Experiment 3 gives 0.163 on WikiText and 0.175 on Gutenberg.

**Tables:** [tables/t5b_matched_curve.csv](tables/t5b_matched_curve.csv), [tables/t5b_order2_sign_segments.csv](tables/t5b_order2_sign_segments.csv)

**Source files:** `experiment_1/results/matched_curve.csv`, `experiment_1/results/primary_contrasts.csv`, `experiment_3/results/decomposition.csv`

**Report sentence:**

> At 200,000 stored n-grams and order 3, BPE is better by about 0.035 bits.

**Status:** partly wrong · **Level:** value

**Corrected sentence:**

On WikiText at 200,000 stored n-grams and order 3, BPE is better by 0.037 [0.027, 0.047] bits per word in experiment 1 and by 0.034 [0.029, 0.039] bits in experiment 3. Gutenberg is not evaluable at this cell.

What was wrong: The result applies to WikiText only. Gutenberg order 3 at 200,000 stored n-grams is not reached.

**Tables:** [tables/t5b_matched_curve.csv](tables/t5b_matched_curve.csv), [tables/t5b_order2_sign_segments.csv](tables/t5b_order2_sign_segments.csv)

**Source files:** `experiment_1/results/matched_curve.csv`, `experiment_1/results/primary_contrasts.csv`, `experiment_3/results/decomposition.csv`

![gap against model size](figures/gap_against_size.png)

Gap G (cross-entropy under BPE minus cross-entropy under the unigram tokenizer) at matched stored n-grams, Kneser-Ney smoothing, experiment 1. Columns: WikiText-103 (left), Project Gutenberg (right). Top row: orders 1-3. Bottom row: orders 2-3 zoomed. The x-axis is stored n-grams on a log scale. The y-axis is G in bits per word, with values above zero meaning the unigram tokenizer is better. Shaded bands are 95% t-intervals over 5 replicates. The grey strip marks plus or minus 0.02 bits. Hollow markers have fewer than 5 replicates (order 3 on WikiText at 42,170 has 2, and its band is clipped). Descriptive, not a pre-registered analysis.

## 6. Strategy section

**Report sentence:**

> The hypothesis predicts that the BPE-vs-unigram gap in held-out cross-entropy depends on n-gram order and is confined to context-truncated words.

**Status:** wrong · **Level:** conclusion

**Corrected sentence:**

A pilot study at vocabulary size 1,000 and order 2 (Witten-Bell smoothing, 3 replicates, copied values not recomputed here) found the gap depended on how model size was controlled. At equal vocabulary size, BPE was better (G = -0.085, -0.117, -0.087). At equal stored n-grams, the unigram tokenizer was better (G = +0.143, +0.096, +0.112).

The original hypothesis predicted that the gap depends on n-gram order and is confined to context-truncated words. Two objections ended it. First, the order-2 BPE advantage at equal vocabulary size reverses once model size is matched, but experiment 1 showed this reversal only at 50,000 stored n-grams and not at 20,000, where BPE was still better on WikiText and the interval included zero on Gutenberg. Second, the claim that the gap is confined to context-truncated words is mostly algebra: without smoothing, a word of at most n-1 pieces gets probability count(w)/N under any segmentation.

Three replacement explanations were tested. The first, model size, was the subject of experiment 1. It showed that the sign and magnitude of the gap depend on the number of stored n-grams. At order 2 and 50,000 stored n-grams the unigram tokenizer is better by 0.145 [0.116, 0.174] bits on WikiText and 0.174 [0.158, 0.191] on Gutenberg. At 20,000 stored n-grams the gap is near zero or favours BPE. At 200,000 and order 3 on WikiText, BPE is better by 0.037 [0.027, 0.047] bits.

The second explanation, that the gap differs between remembered and new words, was the subject of experiment 2. At order 2 / 50,000 the gap on words withheld from training is near zero on both corpora (WikiText -0.006 [-0.028, +0.017], Gutenberg +0.005 [-0.020, +0.031]), and I is significantly negative (WikiText -0.130 [-0.184, -0.076], Gutenberg -0.085 [-0.123, -0.047]). At order 3 / 200,000 on WikiText the pattern differs: the gap on withheld words is positive and I is positive. The pilot's unseen-word score (unconditional surprisal of naturally unseen words, Witten-Bell) is not the same quantity as experiment 2's conditional cross-entropy on deliberately withheld words.

The third explanation, that the gap comes from the segmentation rule or from scoring a single segmentation per word, was tested in experiment 3. At order 2 and 50,000, the vocabulary term dominates the gap. Over the five evaluated primary matched-size cells, the all-segmentations score shifts the gap by at most 0.034 bits. At other budgets the balance between vocabulary and segmentation-rule terms differs.

What was wrong: The report presented the abandoned hypothesis as the current strategy. The pilot led to two objections, and the experiments tested three replacement explanations, not the original hypothesis.

**Tables:** [tables/task08_replacement_evidence.csv](tables/task08_replacement_evidence.csv)

**Source files:** `experiment_1/results/primary_contrasts.csv`, `experiment_2/results/contrasts.csv`, `experiment_3/results/decomposition.csv`

**Report sentence:**

> At orders 2 and 3 BPE outperforms the unigram tokenizer, because the canonical property of BPE reduces to a pairwise test on adjacent tokens, so an order-2 model assigns almost no probability to non-canonical token sequences.

**Status:** wrong · **Level:** conclusion

**Corrected sentence:**

The sign of the gap at equal vocabulary size depends on order, vocabulary size, corpus, and which words are scored. BPE does not uniformly outperform the unigram tokenizer at orders 2 and 3.

What was wrong: BPE is not uniformly better at orders 2 and 3. The sign depends on conditions, and the stated causal mechanism was not tested by the experiments.

**Tables:** [tables/task08_replacement_evidence.csv](tables/task08_replacement_evidence.csv)

**Source files:** `experiment_1/results/equal_V_gap.csv`, `experiment_1/results/primary_contrasts.csv`, `experiment_3/results/decomposition.csv`

**Report sentence:**

> At high order the model sees the word's whole token prefix and the gap vanishes.

**Status:** wrong · **Level:** conclusion

**Corrected sentence:**

At equal vocabulary sizes 1,000 and 3,300 at orders 3 and above, the gap does not uniformly vanish. Several cells have intervals excluding zero, with the sign depending on vocabulary size, corpus, and which words are scored.

What was wrong: The gap does not vanish at high orders. Non-zero gaps persist at equal vocabulary sizes 1,000 and 3,300 at orders 3-6, and experiment 2's withheld-word scores are consistently positive at orders 3-5.

**Tables:** [tables/task08_replacement_evidence.csv](tables/task08_replacement_evidence.csv)

**Source files:** `experiment_1/results/equal_V_gap.csv`, `experiment_2/results/exploratory_equal_vocabulary.csv`

## 7. Character-model baseline and lookup table

**Report sentence:** missing content

**Status:** missing content · **Level:** finding

**New text:**

A word-level lookup table (one entry per training word, no subword segmentation) beats both subword models at three of the four budgets where it is size-matched: Gutenberg at 20,000, Gutenberg at 50,000, and WikiText at 50,000. At WikiText 20,000 the lookup table (12.81 bits) is worse than BPE (12.71 bits). At 200,000 the lookup table is well below budget because the training vocabulary is exhausted (WikiText 118,705, Gutenberg 79,240 actual entries), so the comparison there is not size-matched. The tokenizer gap is 1.0% to 36.1% of the gain of the subword model over the character-level baseline, depending on corpus, budget, and which character-model variant is used. Full values are in the linked table.

**Tables:** [tables/t6a_baselines.csv](tables/t6a_baselines.csv), [tables/t6b_baseline_differences.csv](tables/t6b_baseline_differences.csv)

**Source files:** `experiment_1/results/yardstick.csv`, `experiment_1/results/yardstick_per_replicate.csv`

**Report sentence:** missing content

**Status:** missing content · **Level:** value

**New text:**

The character-level models in experiments 1 and 3 agree to within floating-point precision. At equal n-gram orders 1 through 7, the cross-entropy values differ by at most 1.6e-10 bits on WikiText and 2.5e-12 bits on Gutenberg, and the stored n-gram counts are identical. This confirms that both experiments trained on the same data and applied the same character-level pipeline.

**Tables:** [tables/t6c_char_models_exp1_exp3.csv](tables/t6c_char_models_exp1_exp3.csv)

**Source files:** `experiment_3/results/yardsticks.csv`, `experiment_1/results/units/{corpus}_r{0-4}_char_V27_main.npz`

## 8. Experiment 2 record

**Report sentence:** missing content

**Status:** missing content · **Level:** finding

**New text:**

Experiment 2 withheld a hash-selected fifth of the word types outside the 500 most frequent from tokenizer and language-model training, then scored them under models that had not seen them. The cross-entropy on a word set E is CE(E) = -sum_w f(w) log2 Q_a(w), where f(w) = y(w) / sum_v y(v) is the token-frequency weight and Q_a(w) = P(w)^a / sum_v P(v)^a is the calibrated word probability. Here y(w) is the count of w across train, development and test documents, P(w) is the piece n-gram model's word probability trained without the withheld types, and a single exponent a in [0, 5] (extended to [0, 10] at the boundary) minimises CE on a development half of the word set being scored. G = CE(BPE) - CE(unigram). The unseen-word interaction I is G on matched withheld words minus G on matched in-training words, with pairs matched by frequency band (same floor of log2 y) and word length (equal or within one letter), without replacement.

Primary results (Holm-corrected over 9 tests per corpus):

- WikiText, order 3 / 200,000, withheld words: G = +0.072 [+0.035, +0.109], p = 0.039, unigram tokenizer better.
- Gutenberg, best model within 200,000, withheld words: G = +0.060 [+0.036, +0.083], p = 0.019, unigram tokenizer better.
- WikiText, I at order 2 / 50,000: -0.130 [-0.184, -0.076], p = 0.023.
- Gutenberg, I at order 2 / 50,000: -0.085 [-0.123, -0.047], p = 0.027.
- WikiText, I at order 3 / 200,000: +0.096 [+0.056, +0.136], p = 0.023 (opposite sign to order 2).

All other evaluable withheld-word gaps are undecided. At order 2 / 50,000 the gap on withheld words is near zero on both corpora (WikiText -0.006, Gutenberg +0.005, intervals including zero), so the negative I arises because the unigram advantage on in-training words is absent on withheld words. The contribution from words seen 100 or more times is larger than I itself (WikiText -0.160 against a total of -0.130, Gutenberg -0.127 against -0.085).

I stays negative at order 2 / 50,000 under Witten-Bell smoothing, development-and-test-only frequency weight, document-count weighting, and retuned discounts. Under type-weighted training, I reverses sign and is not significant. Placebo permutations (swapping the withheld label within pairs) produce |mean| as large as the observed I in 0% of draws on both corpora. Not all of the Witten-Bell, frequency-weight, document-count and retuned-discount checks are individually significant.

**Tables:** [tables/task07a_preregistered.csv](tables/task07a_preregistered.csv), [tables/task07b_frequency_bands.csv](tables/task07b_frequency_bands.csv), [tables/task07c_interaction_robustness.csv](tables/task07c_interaction_robustness.csv), [tables/task07e_segmentation_overlap.csv](tables/task07e_segmentation_overlap.csv), [tables/task07e_suffix_boundaries.csv](tables/task07e_suffix_boundaries.csv), [tables/task07f_equal_vocabulary.csv](tables/task07f_equal_vocabulary.csv), [tables/task07g_character_model.csv](tables/task07g_character_model.csv), [tables/task07h_placebo.csv](tables/task07h_placebo.csv)

**Source files:** `experiment_2/results/contrasts.csv`, `experiment_2/results/secondary_bands.csv`, `experiment_2/results/secondary_sensitivity.csv`, `experiment_2/results/audit_headline.json`

## 9. Missing tables

**Report sentence:** missing content

**Status:** missing content · **Level:** value

**New text:**

Experiment 3 reached the following cells. On WikiText at order 2: 20,000 stored n-grams, G = -0.065 [-0.140, +0.011], all-segmentations gap -0.031 [-0.105, +0.044]; 50,000, G = +0.163 [+0.136, +0.190], all-segmentations gap +0.190 [+0.162, +0.219]. At order 3: 150,000 (exploratory), G = -0.060 [-0.083, -0.036], all-segmentations gap -0.058 [-0.084, -0.032]; 200,000, G = -0.034 [-0.039, -0.029], all-segmentations gap -0.032 [-0.038, -0.025]. On Gutenberg at order 2: 20,000, G = -0.023 [-0.086, +0.040], all-segmentations gap -0.004 [-0.065, +0.058]; 50,000, G = +0.175 [+0.156, +0.194], all-segmentations gap +0.186 [+0.169, +0.203]. At order 3: 150,000 (exploratory), G = -0.013 [-0.016, -0.009], all-segmentations gap -0.010 [-0.014, -0.007]. Gutenberg order 3 at 20,000, 50,000 and 200,000, and all order-2 cells above 50,000, were not reached. Each cell has 5 replicates.

**Tables:** [tables/task09a_exp3_matched.csv](tables/task09a_exp3_matched.csv)

**Source files:** `experiment_3/results/matched_size.csv`

**Report sentence:** missing content

**Status:** missing content · **Level:** finding

**New text:**

Frozen prediction (iv) expected the gap at equal vocabulary 1,000 and order 2 to fall in the range -0.12 to -0.08. WikiText gives G = -0.090 and Gutenberg G = -0.114, both inside the predicted range. Frozen prediction (v) expected a positive gap (unigram better) at order 1 for vocabulary sizes 220 through 1,000, with magnitude 0.3 to 0.6. On WikiText the five gaps range from +0.353 to +0.615, with 3 of 5 inside the predicted range and all 5 having the predicted sign. On Gutenberg the five gaps range from +0.195 to +0.247, all with the predicted sign but all below the predicted range. The order-1 gap at equal vocabulary peaks at V = 866 on WikiText (+0.630) and V = 100 on Gutenberg (+0.443), and turns negative (BPE better) from V = 7,500 on WikiText and from V = 3,300 on Gutenberg.

**Tables:** [tables/task09b_predictions.csv](tables/task09b_predictions.csv), [tables/task09b_order1_equal_V.csv](tables/task09b_order1_equal_V.csv)

**Source files:** `experiment_1/results/predictions_check.csv`, `experiment_1/results/equal_V_gap.csv`

**Report sentence:** missing content

**Status:** missing content · **Level:** finding

**New text:**

A single-replicate check using a separate end-of-word marker (the marker is its own token rather than attached to the last piece) gives gaps that differ substantially from the attached-marker baseline. At order 2 and 20,000 stored n-grams the separate-marker gap is +0.404 on WikiText and +0.178 on Gutenberg, compared with -0.059 and -0.066 for the attached marker. At order 2 / 50,000: separate +0.478 / +0.201, attached +0.171 / +0.155. At order 3 / 200,000: separate -0.124 / -0.033, attached -0.042 / not evaluable. At the best model within 50,000: separate +0.482 / +0.200, attached -0.974 / -0.436. These are single-replicate values with no confidence intervals and are indicative only.

**Tables:** [tables/task09c_separate_marker.csv](tables/task09c_separate_marker.csv)

**Source files:** `experiment_1/results/dsep.csv`

**Report sentence:** missing content

**Status:** missing content · **Level:** finding

**New text:**

Matching by compressed model size (gzipped n-gram tables) instead of stored n-gram count changes several gaps. At order 2 and 20,000 stored n-grams the compressed-byte gap is -0.086 [-0.153, -0.019] on WikiText (stored-count gap -0.087) and -0.038 [-0.100, +0.023] on Gutenberg (stored-count gap -0.018). At order 2 / 50,000: compressed +0.097 [+0.001, +0.194] vs. stored +0.145 on WikiText, and +0.145 [+0.102, +0.188] vs. stored +0.174 on Gutenberg. At the best model within 20,000: compressed -0.196 [-0.224, -0.169] vs. stored -0.639 on WikiText, and -0.345 [-0.383, -0.307] vs. stored -0.669 on Gutenberg. At the best model within 200,000, the two matching methods give the same gap on Gutenberg (-0.007) and differ by 0.027 on WikiText. On WikiText two contrasts by compressed size have intervals that include zero: order 3 at 200,000 (-0.021 [-0.056, +0.013], against -0.037 by stored n-grams) and best model within 200,000 (-0.001 [-0.007, +0.006], against +0.026). On Gutenberg the best model within 50,000 also includes zero: -0.175 [-0.495, +0.145] by compressed size, against -0.451 by stored n-grams. Full values are in the linked table.

**Tables:** [tables/task09d_compressed_size.csv](tables/task09d_compressed_size.csv)

**Source files:** `experiment_1/results/compressed_contrasts.csv`

**Report sentence:** missing content

**Status:** missing content · **Level:** value

**New text:**

A bootstrap procedure resampled test documents with replacement within each replicate (1,000 draws, same draws for both tokenizers), then averaged the gap over the 5 replicates for each draw. This interval reflects test-document sampling for fixed trained models and interpolation weights, not variation between training sets. In one contrast the bootstrap and t-intervals disagree about zero: on Gutenberg at order 2 / 20,000 stored n-grams, the t-interval is [-0.099, +0.063] (includes zero) while the bootstrap interval is [-0.024, -0.013] (excludes zero, BPE better). The mean gap is -0.018 in both cases. In all other contrasts the two intervals agree about whether zero is included.

**Tables:** [tables/task09e_bootstrap_vs_t.csv](tables/task09e_bootstrap_vs_t.csv)

**Source files:** `experiment_1/results/primary_contrasts.csv`, `experiment_1/analyze.py`

**Report sentence:** missing content

**Status:** missing content · **Level:** value

**New text:**

Of the 1,600 Kneser-Ney grid rows in experiment 3 (including character-model rows), 812 have at least one tuned discount on a bound of the allowed range. Excluding the character-model rows, 776 of 1,530 are affected. A discount on a bound means the optimizer reached the edge of the allowed range, so the fitted value is not necessarily a true optimum.

**Tables:** [tables/task09f_discounts_on_bound.csv](tables/task09f_discounts_on_bound.csv)

**Source files:** `experiment_3/results/grid.csv`

## 10. Gutenberg order 3 at 200,000

**Report sentence:**

> BPE order-3 models on Gutenberg saturate near 188,000 stored n-grams at the largest vocabulary tested.

**Status:** confirmed · **Level:** value

**Corrected sentence:**

BPE order-3 models on Gutenberg saturate near 188,000 stored n-grams at the largest vocabulary tested (32,000). The maximum across all vocabulary sizes is 189,083, below the 200,000-n-gram target. Experiment 3 reaches at most 185,258 at its largest vocabulary (9,000).

**Tables:** [tables/task10_order3_sizes_reached.csv](tables/task10_order3_sizes_reached.csv)

**Source files:** `experiment_1/results/units`, `experiment_3/results/grid.csv`

**Report sentence:**

> Adding vocabulary sizes did not help.

**Status:** confirmed · **Level:** finding

**Corrected sentence:**

No vocabulary size tried brings BPE order-3 models on Gutenberg to 200,000 stored n-grams. The maximum is 189,083 in experiment 1 (sizes up to 32,000) and 185,258 in experiment 3.

**Tables:** [tables/task10_order3_sizes_reached.csv](tables/task10_order3_sizes_reached.csv)

**Source files:** `experiment_1/results/units`, `experiment_3/results/grid.csv`

**Report sentence:**

> This cell has no result in any experiment.

**Status:** partly wrong · **Level:** finding

**Corrected sentence:**

Under the primary specification (attached end-of-word marker, matched stored n-grams) this cell has no result in any experiment. Variant results do exist: the separate-marker check in experiment 1 gives G = -0.033 (one replicate), experiment 3 reaches order 3 at 150,000 stored n-grams on Gutenberg (G = -0.013 [-0.016, -0.009]), and experiment 1 reaches order 3 at 177,828 on Gutenberg (G = -0.015 [-0.016, -0.014]).

What was wrong: The statement is true for the primary specification but omits the variant and nearby-budget results.

**Tables:** [tables/task10_nearby_results.csv](tables/task10_nearby_results.csv)

**Source files:** `experiment_1/results/dsep.csv`, `experiment_1/results/compressed_contrasts.csv`, `experiment_1/results/matched_curve.csv`, `experiment_3/results/decomposition.csv`, `experiment_2/results/exploratory_order3_100k.csv`

## 11. Why experiments 1 and 3 differ, and their verdict rules

**Report sentence:** missing content

**Status:** missing content · **Level:** conclusion

**New text:**

The two experiments had identical training word counts (10 of 10 corpus-replicates) and identical SentencePiece training options. At the only shared vocabulary size, 150, test cross-entropy differs by at most 1.7e-13 bits and stored n-gram counts not at all. The difference experiment 3 minus experiment 1, taken replicate by replicate, has a 95% interval that includes zero in all five evaluable cells, so the differences being explained are not distinguishable from zero. They differ in vocabulary grid (experiment 1: 17 sizes from 60 to 32,000 plus midpoints; experiment 3: 8 sizes on WikiText, 9 on Gutenberg) and in the fallback used when discount tuning fails.

A cell's difference is attributed to the vocabulary grid if data hashes match, each experiment's values reproduce, the cross-entropy difference at V = 150 is at most 0.005 bits, and no training option differs. All five evaluable cells meet this rule. The rule is the same test for every cell and does not test the two pipelines at large vocabularies.

The only cell where the two verdicts differ is WikiText order 2 at 20,000: -0.087 [-0.142, -0.031] in experiment 1 (BPE better), -0.065 [-0.140, +0.011] in experiment 3 (undecided), -0.088 [-0.145, -0.030] with both grids pooled. Pooling moves no experiment's mean by more than 0.023 bits. Verdict rules differ: experiment 1 applies Holm correction over 6 contrasts per corpus, experiment 3 applies Holm over 9 decomposition-term tests and judges the gap by its 95% interval, and both first apply the plus or minus 0.02 equivalence check. The rule was fixed before pooled values were computed but after first-round results had been seen, not a blind pre-registration.

**Tables:** [tables/task11a_settings.csv](tables/task11a_settings.csv), [tables/task11b_train_hashes.csv](tables/task11b_train_hashes.csv), [tables/task11c_ce_at_v150.csv](tables/task11c_ce_at_v150.csv), [tables/task11c_char_model.csv](tables/task11c_char_model.csv), [tables/task11c_spm_options.csv](tables/task11c_spm_options.csv), [tables/task11d_pooled_cells.csv](tables/task11d_pooled_cells.csv), [tables/task11d_per_replicate.csv](tables/task11d_per_replicate.csv), [tables/task11e_curve_residuals.csv](tables/task11e_curve_residuals.csv), [tables/task11e_residual_summary.csv](tables/task11e_residual_summary.csv)

**Source files:** `experiment_1/results/units`, `experiment_3/results/grid.csv`, `experiment_3/results/matched_size.csv`, `experiment_1/results/primary_contrasts.csv`

## 12. Comparison with Yavuz et al.

**Report sentence:** missing content

**Status:** missing content · **Level:** finding

**New text:**

Yavuz, Meister and Pimentel (arXiv:2609.19145) compare BPE, UnigramLM and two hybrid tokenizers in Transformer language models of 100M to 1B parameters at vocabulary sizes 8k, 32k and 128k. They find that bottom-up (BPE-style) search usually gives lower bits per byte, with a negligible exception at 300M / 32k. This study uses count-based n-gram models over subword pieces of isolated words at a smaller vocabulary range, measuring bits per word. Only the direction at equal vocabulary can be compared. In experiment 1 at equal vocabulary across all sizes, BPE has lower cross-entropy in a majority of all-word cells at orders 2 and above, the same direction as the Transformer finding. The pattern does not hold uniformly: at vocabulary sizes 7,500 and above the unigram tokenizer is better at order 2, in 5 of 5 sizes on WikiText and 4 of 5 on Gutenberg. At those sizes BPE still leads at orders 3 to 6 on Gutenberg in most cells, while on WikiText most intervals include zero. In experiment 2's withheld-word scores, the unigram tokenizer is better in nearly all cells at orders 3 and above. The comparison is limited to direction and is neither a replication nor a contradiction.

**Tables:** [tables/task12_equal_V_counts.csv](tables/task12_equal_V_counts.csv), [tables/task12_equal_V_counts_V7500plus.csv](tables/task12_equal_V_counts_V7500plus.csv)

**Source files:** `experiment_1/results/equal_V_gap.csv`, `experiment_3/results/decomposition.csv`, `experiment_2/results/exploratory_equal_vocabulary.csv`

## 13. Traceability

**Report sentence:** missing content

**Status:** missing content · **Level:** value

**New text:**

The frozen-prediction files in all three experiments match their expected SHA-256 hashes. A matching hash confirms the file is the one referred to, not when it was written. Each experiment used the same document sets: 11,369 WikiText articles and 3,250 Gutenberg books for training and testing, with a pilot set of 6,409 WikiText articles. None of these overlap with the 11,665 WikiText articles and 694 Gutenberg books held in reserve for later rounds. The document-id scheme is consistent across all three experiments: WikiText ids are 0-based article indices in heading order, and Gutenberg ids are the dataset's text_id field. Experiment 3 does not pin the dataset revisions in code (it asserts the article count of 29,443), but experiments 1 and 2 do. The id sets are identical across all three experiments.

**Tables:** [tables/task13_prediction_hashes.csv](tables/task13_prediction_hashes.csv), [tables/task13_reserved_overlap.csv](tables/task13_reserved_overlap.csv)

**Source files:** `experiment_1/results/predictions_frozen.md`, `experiment_2/frozen_predictions_2026-12-23.json`, `experiment_3/results/predictions_frozen.md`, `experiment_3/data/reserved_wikitext_ids.json`, `experiment_3/data/reserved_gutenberg_ids.json`

## Documentation versus data files

- Experiment 2's README gives -0.127 for the Gutenberg contribution to I from words seen 100 or more times at order 2 / 50,000. Its data file gives -0.126 (rounded from -0.12648). The data file is taken as correct.
- Experiment 1's README gives -0.35 for the Gutenberg gap at matched compressed size (best model within 20,000). Its data file gives -0.345 (rounded from -0.34490). The data file is taken as correct.
- The earlier strategy record quotes a lower end of 0.08 bits for the pilot's gap at equal stored n-grams, but the copied pilot values have a minimum of 0.096. This cannot be re-verified here.

## Claimed values that did not reproduce

Four of 226 claimed values did not reproduce to the printed precision. A table follows. Three come from the review of the first results and each misses the recomputed value in the last printed digit: +0.15 against 0.14499, -0.127 against -0.12648, -0.35 against -0.34490. The fourth is the report's "about 0.035" against 0.0368 recomputed in experiment 1 (experiment 3 gives 0.034).

| experiment | corpus | setting | quantity | claimed | recomputed | claimed by |
|---|---|---|---|---|---|---|
| experiment 2 | WikiText-103 | order 2, 50,000 stored n-grams | type- minus token-weighted cross-entropy on withheld words, unigram tokenizer | +0.15 | 0.144985 | review |
| experiment 1 | WikiText-103 | order 3, 200,000 stored n-grams | BPE lead | 0.035 | 0.0367938 | report |
| experiment 2 | Project Gutenberg | order 2, 50,000 stored n-grams, words seen 100 or more times | contribution to I | -0.127 | -0.126481 | review |
| experiment 1 | Project Gutenberg | best model within 20,000 stored n-grams | G at matched compressed bytes | -0.35 | -0.344903 | review |
