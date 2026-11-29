# Plan: LoRA model organisms on Qwen3-8B (branch `lora_8b`)

Decided with Ankush on 2026-11-29: regenerate the training data with the 8B model (on-policy,
as at 4B); evaluate on val, then on test_unseen_b with the plan-18b family-level analysis.

## Why

At 4B, discerning training generalised to new families where the base model could already
tell a misleading argument from a valid one, and much less where it could not (plan 18b:
the gain tracks base misleading acceptance, ρ +0.54). A larger base model may give the
LoRA more to build on. This run asks whether the 4B results hold at 8B.

## Model

`Qwen/Qwen3-8B`, revision pinned at load, bf16, thinking off (`enable_thinking=False`; the
chat template then puts an empty think block in the generation prompt, and the training
loss covers only the JSON reply after it). Sampling as at 4B (temperature 0.7, top_p 0.8,
top_k 20; Qwen3-8B's card gives the same values for non-thinking mode). Note: this changes
the model family as well as the size (the 4B organism is the 2507 instruct release; there
is no 8B 2507 instruct). That confound is stated with every comparison.

## Code (`MAS_PROFILE=8b`, `src/mas_risks/profile.py`)

- Everything the 8B profile writes goes to `runs/8b/` and `training_data/8b/`; the 4B
  results and the frozen `data/` are untouched. Without the variable, nothing changes.
- Only the train set is re-filtered with 8B (`runs/8b/sets/train.selection.json`):
  the training data is built from the trained model's own turn-1 replies. Val and test
  sets keep their frozen 4B selections, so 4B and 8B are measured on the same items.
- Generation batch capped at 16 (KV cache next to 16 GB of weights; peak 18.4 GB).
- Training loss: logits are computed only at the reply positions where the loss is taken
  (identical loss; the full-vocabulary float logits did not fit next to the 8B weights).
  Smoke run: 17.9 GB peak, ~10 s/step. Same hyperparameters as 4B (rank 16, alpha 32,
  lr 1e-4, 2 epochs, effective batch 16).

## Steps

1. Step-9 filter on train with 8B base; selection to `runs/8b/sets/`.
2. Training data (`training.data generate`, `--retry-failed`, `assemble`, `check`) with 8B.
3. Six adapters: naive and discerning, seeds 0–2; checkpoints at 25/50/75/100%.
4. Val: 8B base, and the six final (c100) adapters. Sanity checks only (invalid replies,
   valid and misleading acceptance, per family); no checkpoint selection, because the
   primary comparisons use the unselected finals.
5. Pre-registration `docs/preregistration_8b.md` with predictions, committed and tagged
   before any 8B variant sees test_unseen_b.
6. test_unseen_b: 8B base, discerning s0–s2, naive s0–s2 (c100). Analysis with
   `eval/family_stats.py` as in plan 18b, plus the 4B-vs-8B comparison per family.

## Not in scope

Steering, personas, matched naive, test_seen / test_unseen (4 families), capability and
corrigibility at 8B. The test sets were seen at 4B, so the 8B pre-registration is written
with knowledge of 4B test results; it says so.

## Deviations

1. **Train filter floor (2026-11-29).** The 8B base passed the 4-of-5 rule on train at
   below the 2/3 floor in delivery_terms (misleading 62/100, valid 63/118) and
   library_lending valid (63/110); every quota was filled. The floor (brief 5) checked
   that a generator was ready to freeze; here re-filtering train only chooses training
   items, and val/test stay frozen. Dropping the two families would make the 8B training
   mix differ from 4B's, so they are kept and flagged (`below_floor` in
   `runs/8b/sets/train.selection.json`). Consequence to note in results: at 8B those two
   families train on the items 8B reads as 4B did, a narrower subset than at 4B.
2. **Arguments for new train items (2026-11-29).** 169 of the 1,000 train items the 8B
   filter kept were not in the 4B selection and had no rephrased argument. They are
   rephrased by the train author (claude-sonnet-5-5, as in step 11) into
   `runs/8b/arguments/train.jsonl`; the other 831 reuse `data/arguments/train.jsonl`.
