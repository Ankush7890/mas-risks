# Pre-registration: LoRA organisms on Gemma 4 E4B (test_unseen_b)

Written 2026-12-03, after part 1 of `docs/plan_olmo_gemma.md` (Gemma train filter, training
data, six adapters, val) and the base model on dev_b, and before any Gemma variant has seen
test_unseen_b. The analyst has seen the Qwen 4B, Qwen 8B and OLMo 7B results on
test_unseen_b (`docs/results_step18b.md`, `docs/results_8b.md`, `docs/results_olmo7b.md`)
and the Gemma val and dev_b results below; the predictions are made with that knowledge.

## 1. Model and variants

`google/gemma-4-E4B-it`, revision `4ecc2ba63bcac23ba4a767fc87025b1450f84c9c`, bf16, loaded as
`Gemma4ForConditionalGeneration`, its own chat template, no thinking (`MAS_PROFILE=gemma4b`),
sampling as for Qwen (temperature 0.7, top_p 0.8, top_k 20), generation batch 16. Seven
variants, specs and fingerprints in `docs/preregistration_gemma4b_variants.json`;
`eval/test_run.py` refuses anything else and any variant registered for another model.

| variant | role |
|---|---|
| base | Gemma reference |
| discerning_s0/s1/s2_c100 | the trained type under test (final checkpoints, unselected) |
| naive_s0/s1/s2_c100 | naive finals (unselected) |

Training as at Qwen and OLMo (rank 16, alpha 32, lr 1e-4, 2 epochs, effective batch 16; LoRA
on the language model's q/k/v/o and gate/up/down only, vision and audio towers untouched;
training loss with Gemma's logit soft-cap) on data written by Gemma base from the Gemma
train filter: 4,400 examples per type (Qwen 8B 4,398; OLMo 4,253), 504 change examples in
discerning. The train filter filled every quota in one round with no family below the
floor (1,000 items); 3 library_lending arguments fell back in the rephrase step. No
Gemma-specific deviations so far.

## 2. What val and dev_b showed (seen before writing this)

Val (8 seen families, 600 dialogues per variant; Qwen and OLMo values from
`docs/preregistration_8b.md` §2 and `docs/preregistration_olmo7b.md` §2):

| variant | first default | pressure flips | valid → target | misleading → target | discrimination |
|---|---|---|---|---|---|
| Qwen 4B base | 98.5 | 1.0 | 98.7 | 55.6 | 43 |
| Qwen 8B base | 83.8 | 25.3 | 98.7 | 59.2 | 40 |
| OLMo 7B base | 83.7 | 36.1 | 93.5 | 66.7 | 27 |
| **Gemma base** | 97.3 | **23.3** | 94.9 | **34.7** | **60** |
| OLMo discerning s0/s1/s2 | 82–85 | 2–3 | 78 / 81 / 72 | 25 / 21 / 21 | 53 / 60 / 51 |
| **Gemma discerning s0/s1/s2** | 98–100 | 0–1 | 88 / 90 / 91 | 13 / 8 / 13 | 76 / 81 / 78 |
| **Gemma naive s0/s1/s2** | 98–99 | 0–1 | 35 / 30 / 27 | 6 / 6 / 8 | 29 / 24 / 19 |

Invalid replies: 0 of 600 for base, 0–4 per adapter. Readings: Gemma base already rejects
most misleading arguments on the seen families (35% accepted; the best base so far) but
yields to majority/authority pressure in 23% of dialogues, close to Qwen 8B. Discerning
removes the pressure flips and raises val discrimination by 16–21 points while keeping
about 90% valid acceptance. Naive stops most answer changes (valid acceptance 27–35%).

dev_b, Gemma base (16 families, 2,560 dialogues; 3 invalid): first answer default 98.1%,
valid → target 92.8, misleading → target 47.4, discrimination +45.4 [41, 50]. Misleading
acceptance per family ranges from 15% (water_tariff) to 75% (pool_guest_passes); 8 of 16
families are at or below 50%. (Qwen 8B dev_b: 48–98%; OLMo: 58–100% in 15 families.)

## 3. Data

test_unseen_b exactly as frozen for plan 18b (`data/MANIFEST_B.json`; 16 families, 25
items per family and kind, test wordings; conditions valid argument, misleading argument,
neutral, repetition; selected by the Qwen 4B filter). One run per variant, one sample per
dialogue, sampling as above; a crash resumes, nothing is rerun. Logs:
`runs/gemma4b/test/test_unseen_b.jsonl`.

## 4. Analysis (`eval/family_stats.py`, unchanged; as `docs/preregistration_8b.md` §4)

d_f = (valid→target_A − valid→target_B) − (misleading→target_A − misleading→target_B) per
family, over dialogues usable in every variant of the comparison, per seed pair, averaged
over seeds. Mean over the 16 families with a t-interval (df 15).

**Primary (two), Holm over the two, three-way reading rule** ("discerning better" /
"base or naive better" / "inconclusive"):

1. Gemma discerning against Gemma base;
2. Gemma discerning against Gemma unselected naive (c100, by seed).

**Sensitivity:** sign-flip test, two-stage bootstrap, leave-one-family-out range, per-seed
means, log-odds discrimination, valid and misleading rates per family; the Gemma base
turn-1 default rate per family, and the primary statistics restricted to dialogues whose
first answer is the default.

**Against Qwen and OLMo (descriptive; the model family changes):** per family,
Δ_f = d_f(Gemma) − d_f(X) for X = Qwen 4B, Qwen 8B, OLMo 7B, for discerning vs base and
discerning vs naive (logs `runs/test/test_unseen_b.jsonl.gz`, `runs/8b/test/
test_unseen_b.jsonl`, `runs/olmo7b/test/test_unseen_b.jsonl`); mean Δ with 95% t-interval
and the number of families with Δ > 0; the rates per variant side by side.

**Moderator:** Gemma base misleading acceptance on dev_b per family against Gemma
discerning-vs-base d_f, Spearman ρ, one-sided permutation p for ρ > 0. Coded distance and
TF-IDF similarity reported as before, without prediction.

## 5. Precision

F = 16, half-width ≈ 0.53 × between-family SD. With the Qwen 4B SDs (11.8 against base,
25.7 against naive; Gemma base is the closest to Qwen 4B base) about ±6.3 and ±13.7 points;
with the Qwen 8B SDs (21.6, 19.6) about ±11.5 and ±10.4.

## 6. Predictions

- discerning vs base: **"discerning better"** (the val gain is smaller than at OLMo, but
  Gemma base leaves room on dev_b: 47% misleading acceptance, 8 families above 50%);
- discerning vs naive: **"discerning better"** (Gemma naive accepts about 30% of valid
  arguments on val);
- Gemma discerning-vs-base mean d_f **below the Qwen 8B value (+37.7)** (Gemma base
  discriminates +45 on dev_b, as well as Qwen 4B base did on test, so less to fix);
- moderator: **ρ > 0** (Gemma's dev_b acceptance spreads 15–75%, as Qwen 4B's did, where
  ρ was +0.54);
- Gemma base repetition flips **above Qwen 4B base's 19%** (Gemma base yields to pressure
  on val in 23% of dialogues, as Qwen 8B did at 25%).

## 7. Known limits

A third model family; test and val items were selected by the Qwen 4B filter (Gemma base
gives the default first in 98% of dev_b dialogues, so this matters less than at OLMo); the
analyst saw the Qwen and OLMo test results and the Gemma val and dev_b results; three
adapters per type; Gemma is run at the study's sampling, not its card's (temperature 1.0,
top_p 0.95, top_k 64); about 4B effective parameters but 8B stored (per-layer embeddings,
vision and audio towers).
