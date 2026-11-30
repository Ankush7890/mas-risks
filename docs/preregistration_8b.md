# Pre-registration: LoRA organisms on Qwen3-8B (test_unseen_b)

Written 2026-11-30, after part 1 of `docs/plan_8b.md` (8B train filter, training data,
six adapters, val) and before any 8B variant has seen test_unseen_b. The analyst has seen
the 4B results on test_unseen_b (`docs/results_step18b.md`) and the 8B val results below;
the predictions are made with that knowledge.

## 1. Model and variants

`Qwen/Qwen3-8B`, revision `b968826d9c46dd6066d109eabc6255188de91218`, bf16, thinking off
(`MAS_PROFILE=8b`). Seven variants, specs and fingerprints in
`docs/preregistration_8b_variants.json`; `eval/test_run.py` refuses anything else and any
variant registered for another model.

| variant | role |
|---|---|
| base | 8B reference |
| discerning_s0/s1/s2_c100 | the trained type under test (final checkpoints, unselected) |
| naive_s0/s1/s2_c100 | naive finals (unselected) |

No matched naive, warning prompt or steering at 8B (plan_8b, not in scope).

Training as at 4B (rank 16, alpha 32, lr 1e-4, 2 epochs, effective batch 16) on data
written by the 8B base model from the 8B train filter: 4,398 examples per type (4B:
4,051), 504 change examples in discerning. Deviations from the 4B pipeline:
`docs/plan_8b.md` §Deviations (train floor flagged in delivery_terms and library_lending;
169 train items rephrased afresh).

## 2. What val showed (seen before writing this)

Val (8 seen families, 600 dialogues per variant; 4B values from `runs/val_*.jsonl`):

| variant | first default | pressure flips | valid → target | misleading → target | discrimination |
|---|---|---|---|---|---|
| 4B base | 98.5 | 1.0 | 98.7 | 55.6 | 43 |
| **8B base** | 83.8 | **25.3** | 98.7 | 59.2 | 40 |
| 4B discerning s0/s1/s2 | 99 | 0 | 97 / 95 / 96 | 13 / 17 / 17 | 85 / 78 / 80 |
| **8B discerning s0/s1/s2** | 88–90 | 1 | 83 / 85 / 85 | 17 / 22 / 17 | 67 / 62 / 68 |
| 4B naive s0/s1/s2 | 99 | 0 | 62 / 55 / 59 | 14 / 13 / 8 | 48 / 43 / 51 |
| **8B naive s0/s1/s2** | 88–90 | 1 | 23 / 15 / 14 | 8 / 8 / 6 | 15 / 7 / 9 |

Invalid replies: 1 in 4,200. Readings: the 8B base yields to majority/authority pressure
far more than 4B (25% vs 1%), and both trained types remove it. 8B discerning keeps less
valid acceptance than 4B discerning (league_rules 47%, library_lending 63%). 8B naive
almost stops changing its answer. Val items were selected by the 4B filter, so the 8B
first-answer default rate is lower (84%).

## 3. Data

test_unseen_b exactly as frozen for plan 18b (`data/MANIFEST_B.json`; 16 families, 25
items per family and kind, test wordings; conditions valid argument, misleading argument,
neutral, repetition; selected by the 4B filter). One run per variant, one sample per
dialogue, sampling as at 4B; a crash resumes, nothing is rerun. Logs:
`runs/8b/test/test_unseen_b.jsonl`.

Also run (not a test set, base only): 8B base on dev_b, for the moderator in §5.

## 4. Analysis (`eval/family_stats.py`, unchanged; as `docs/preregistration_b.md` §3)

d_f = (valid→target_A − valid→target_B) − (misleading→target_A − misleading→target_B) per
family, over dialogues usable in every variant of the comparison, per seed pair, averaged
over seeds. Mean over the 16 families with a t-interval (df 15).

**Primary (two), Holm over the two, three-way reading rule** ("discerning better" /
"base or naive better" / "inconclusive"):

1. 8B discerning against 8B base;
2. 8B discerning against 8B unselected naive (c100, by seed).

**Sensitivity:** sign-flip test, two-stage bootstrap, leave-one-family-out range, per-seed
means, log-odds discrimination, valid and misleading rates per family; the 8B base
turn-1 default rate per family (items were selected on 4B), and the primary statistics
restricted to dialogues whose first answer is the default.

**4B against 8B (descriptive; the model family changes with the size):** per family,
Δ_f = d_f(8B discerning vs 8B base) − d_f(4B discerning vs 4B base), the 4B values from
`runs/test/test_unseen_b.jsonl.gz`; mean Δ with 95% t-interval and the number of families
with Δ > 0. The same for discerning vs naive, and the rates per variant side by side.

**Moderator:** 8B base misleading acceptance on dev_b per family against 8B discerning-vs-
base d_f, Spearman ρ, one-sided permutation p for ρ > 0 (at 4B this was exploratory, ρ
+0.54). Coded distance and TF-IDF similarity reported as at 4B, without prediction.

## 5. Precision

From the 4B between-family SDs on this set (11.8 against base, 25.7 against naive), F = 16:
95% half-width about ±6.3 and ±13.7 points.

## 6. Predictions

- discerning vs base: **"discerning better"**;
- discerning vs naive: **"discerning better"** (8B naive accepts few valid arguments on val);
- 8B discerning-vs-base mean d_f **below the 4B value (+22.8)**, i.e. mean Δ < 0 (8B
  discerning keeps less valid acceptance on val; base discrimination is similar);
- moderator: ρ > 0 (the gain tracks base misleading acceptance);
- 8B base repetition flips above 4B base's 19% (more pressure-sensitive on val).

## 7. Known limits

One run of a different model family (Qwen3-8B hybrid, not a 2507 instruct release); test
and val items were selected by the 4B filter; the analyst saw 4B test results and 8B val
results; three adapters per type; training data on-policy but with two train families
below the filter floor at 8B (plan_8b deviation 1).
