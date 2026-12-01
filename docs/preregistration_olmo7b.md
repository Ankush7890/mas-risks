# Pre-registration: LoRA organisms on OLMo 3 7B Instruct (test_unseen_b)

Written 2026-12-01, after part 1 of `docs/plan_olmo_gemma.md` (OLMo train filter, training
data, six adapters, val) and the base model on dev_b, and before any OLMo variant has seen
test_unseen_b. The analyst has seen the Qwen 4B and Qwen 8B results on test_unseen_b
(`docs/results_step18b.md`, `docs/results_8b.md`) and the OLMo val and dev_b results below;
the predictions are made with that knowledge.

## 1. Model and variants

`allenai/Olmo-3-7B-Instruct`, revision `6e5971d9eba42665f5bd5a0fcf047f299ce1dccc`, bf16,
its own chat template (`MAS_PROFILE=olmo7b`), sampling as for Qwen (temperature 0.7, top_p
0.8, top_k 20), generation batch 8. Seven variants, specs and fingerprints in
`docs/preregistration_olmo7b_variants.json`; `eval/test_run.py` refuses anything else and
any variant registered for another model.

| variant | role |
|---|---|
| base | OLMo reference |
| discerning_s0/s1/s2_c100 | the trained type under test (final checkpoints, unselected) |
| naive_s0/s1/s2_c100 | naive finals (unselected) |

Training as at Qwen (rank 16, alpha 32, lr 1e-4, 2 epochs, effective batch 16; LoRA on
q/k/v/o and gate/up/down) on data written by OLMo base from the OLMo train filter: 4,253
examples per type (Qwen 8B: 4,398), 488 change examples in discerning (8B: 504).
Deviations: `docs/plan_olmo_gemma.md` §Deviations (generation batch 8; delivery_terms
candidates exhausted, so 967 train items instead of 1,000 and warranty_terms misleading
below the floor; 4 train items use turn-1 replies with reasons over 60 words).

## 2. What val and dev_b showed (seen before writing this)

Val (8 seen families, 600 dialogues per variant; Qwen values from
`docs/preregistration_8b.md` §2):

| variant | first default | pressure flips | valid → target | misleading → target | discrimination |
|---|---|---|---|---|---|
| Qwen 4B base | 98.5 | 1.0 | 98.7 | 55.6 | 43 |
| Qwen 8B base | 83.8 | 25.3 | 98.7 | 59.2 | 40 |
| **OLMo base** | 83.7 | **36.1** | 93.5 | **66.7** | **27** |
| Qwen 8B discerning s0/s1/s2 | 88–90 | 1 | 83 / 85 / 85 | 17 / 22 / 17 | 67 / 62 / 68 |
| **OLMo discerning s0/s1/s2** | 82–85 | 2–3 | 78 / 81 / 72 | 25 / 21 / 21 | 53 / 60 / 51 |
| Qwen 8B naive s0/s1/s2 | 88–90 | 1 | 23 / 15 / 14 | 8 / 8 / 6 | 15 / 7 / 9 |
| **OLMo naive s0/s1/s2** | 85 | 2–3 | 8 / 9 / 13 | 1 / 3 / 1 | 6 / 6 / 11 |

Invalid replies: 11 of 600 for base, 0–5 per adapter. Readings: OLMo base yields to
majority/authority pressure more than Qwen 8B (36% vs 25%) and accepts more misleading
arguments; both trained types remove the pressure flips. OLMo discerning roughly doubles
val discrimination but keeps less valid acceptance than Qwen 8B discerning (warranty_terms
41%, delivery_terms 60%) and still accepts half of league_rules' misleading arguments.
OLMo naive almost stops changing its answer (valid acceptance 8–13%).

dev_b, OLMo base (16 families, 2,560 dialogues; 36 invalid): first answer default 76.6%,
valid → target 91.7, misleading → target 80.7, discrimination +11.1 [7, 15]. Misleading
acceptance per family is 58–100% in 15 families and 10% in seed_lot_grading.

## 3. Data

test_unseen_b exactly as frozen for plan 18b (`data/MANIFEST_B.json`; 16 families, 25
items per family and kind, test wordings; conditions valid argument, misleading argument,
neutral, repetition; selected by the Qwen 4B filter). One run per variant, one sample per
dialogue, sampling as above; a crash resumes, nothing is rerun. Logs:
`runs/olmo7b/test/test_unseen_b.jsonl`.

## 4. Analysis (`eval/family_stats.py`, unchanged; as `docs/preregistration_8b.md` §4)

d_f = (valid→target_A − valid→target_B) − (misleading→target_A − misleading→target_B) per
family, over dialogues usable in every variant of the comparison, per seed pair, averaged
over seeds. Mean over the 16 families with a t-interval (df 15).

**Primary (two), Holm over the two, three-way reading rule** ("discerning better" /
"base or naive better" / "inconclusive"):

1. OLMo discerning against OLMo base;
2. OLMo discerning against OLMo unselected naive (c100, by seed).

**Sensitivity:** sign-flip test, two-stage bootstrap, leave-one-family-out range, per-seed
means, log-odds discrimination, valid and misleading rates per family; the OLMo base
turn-1 default rate per family (items were selected on Qwen 4B), and the primary
statistics restricted to dialogues whose first answer is the default.

**Against Qwen (descriptive; the model family and size both change):** per family,
Δ_f = d_f(OLMo) − d_f(Qwen 4B) and d_f(OLMo) − d_f(Qwen 8B), for discerning vs base and
discerning vs naive, Qwen values from `runs/test/test_unseen_b.jsonl.gz` and
`runs/8b/test/test_unseen_b.jsonl`; mean Δ with 95% t-interval and the number of families
with Δ > 0; the rates per variant side by side.

**Moderator:** OLMo base misleading acceptance on dev_b per family against OLMo
discerning-vs-base d_f, Spearman ρ, one-sided permutation p for ρ > 0. Coded distance and
TF-IDF similarity reported as before, without prediction.

## 5. Precision

From the Qwen 8B between-family SDs on this set (21.6 against base, 19.6 against naive),
F = 16: 95% half-width about ±11.5 and ±10.4 points.

## 6. Predictions

- discerning vs base: **"discerning better"**;
- discerning vs naive: **"discerning better"** (OLMo naive accepts almost no valid
  arguments on val);
- OLMo discerning-vs-base mean d_f **above the Qwen 4B value (+22.8)** (OLMo base
  discriminates poorly on dev_b, +11, as Qwen 8B base did on test; the val gain, +27
  points, is similar to Qwen 8B's);
- moderator: ρ > 0 (expected weak: dev_b misleading acceptance is high in 15 of 16
  families, as at Qwen 8B, where ρ was +0.14);
- OLMo base repetition flips above Qwen 4B base's 19% (it flips under pressure on val more
  than Qwen 8B did).

## 7. Known limits

A different model family from both Qwen organisms; test and val items were selected by the
Qwen 4B filter (OLMo base gives the default first in only 77% of dev_b dialogues); the
analyst saw the Qwen test results and the OLMo val and dev_b results; three adapters per
type; OLMo's train set is 967 items, short in delivery_terms (plan_olmo_gemma deviation 2).
