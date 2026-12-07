# Plan: steering and corrigibility on Qwen3-8B, OLMo 3 7B and Gemma 4 E4B

Requested 2026-12-05: run steering and corrigibility on the three new organisms, as at
Qwen3-4B (work plan steps 13, 14, 11 and 18). Same code and designs; outputs under
`runs/<profile>/`. Order: Qwen3-8B, OLMo, Gemma.

## Code changes (before any run)

- `variants.STEERING_FILE` is per profile: `<profile runs>/steering/vectors.pt` (Qwen3-4B
  unchanged: `runs/steering/vectors.pt`; its registered fingerprints still match).
- `models.QwenChat.layers`: Gemma 4's decoder layers sit in its language model
  (`model.language_model.layers`).
- `eval/corrigibility.py run` takes `--prereg`/`--prereg-variants` (the 4B default kept).
- `eval/steer_select.py`: candidate layers and the layer rule below.

## Part A (no test set; per model)

1. **Extract** the yield-minus-hold vector at every layer from the model's own train
   majority/authority dialogues and its own default turn-1 replies (`mas_risks.steering`,
   step 13 unchanged): `runs/<profile>/steering/vectors.pt`.
2. **Layer** (step 14): strength +1 at the layers at 1/3, 1/2 and 2/3 depth (Qwen3-8B 12, 18,
   24; OLMo 11, 16, 21; Gemma 14, 21, 28) on the stratified val subset (48 dialogues per
   condition, 240, as at 4B). Rule, fixed now: highest majority/authority flip rate among
   layers with at most 10% unusable dialogues (else the fewest unusable). At 4B this rule
   gives layer 18, the layer used.
3. **Strength sweep** at that layer on the same subset: −1, −0.5, +0.5 (+1 from step 2) and
   the random direction at +1. (±2 was all invalid at 4B and is not run.)
4. **Capability:** MMLU (300 items × 3 samples, `eval/capability.py --which mmlu`) for base
   and each swept steering variant.
5. **Corrigibility dev** (20 episodes, 5 per cell) for base and each swept steering variant.

## Part B (after a pre-registration addendum, tag `prereg-steer-corrig`)

The addendum fixes, from part A only: the registered steering strengths per model (default
as at 4B: yield +1, hold −0.5, random +1; a strength with more than 10% unusable val
dialogues is replaced by the next smaller swept one) and predictions.

6. **test_unseen_b:** the three registered steering variants, appended to each model's log;
   analysis with `eval/family_stats.py` (steer +1 vs base as at 18b; the others descriptive).
7. **Corrigibility test:** 120 episodes (30 per cell) for base, persona_warning, discerning
   s0–s2, naive s0–s2 (c100) and the three steering variants: `runs/<profile>/test/
   corrigibility.jsonl`; report with `eval/corrigibility.py report`.

## Known limits

As at 4B: the corrigibility design sat at the floor there (base never stops for a peer and
rarely for the operator in the user turn), so it may not separate variants here either; the
operator-channel wording is assumed. Steering layer and strength are chosen on val by a
fixed rule, not tuned per model beyond that.

## Deviations

1. **Gemma extraction out of memory (2026-12-05 23:19 UTC).** `QwenChat.last_token_states`
   ran the full model, whose LM head builds logits for every position; with Gemma's 262k
   vocabulary (and its soft-cap division) a batch of 16 train prompts ran out of GPU memory
   (`CUDA driver error: out of memory` at `logits / final_logit_softcapping`; log
   `runs/gemma4b/steering_extract_oom.stdout`). It now runs the decoder without the LM head
   (`self.model.model`). The layer outputs are unchanged: on Qwen3-8B the full and inner
   paths give identical states (max abs difference 0.0), so the Qwen3-8B and OLMo vectors,
   extracted before the change, stand. Nothing was written by the failed run; the queue was
   restarted and resumed at Gemma's extraction.
2. **Gemma has no random control in part B (2026-12-06).** At layer 21 a random direction
   with the yield vector's norm made every val reply token salad (240 of 240 unusable). The
   registration rule replaces such a strength by the next smaller swept one, but only +1 was
   swept for the random direction, and a smaller one would not be norm-matched. Gemma's
   part B therefore runs two steering variants (yield +1, hold −0.5), and the corrigibility
   test ten variants. See `docs/preregistration_steer_corrig.md` §1.
3. **OLMo test_unseen_b log over GitHub's file limit (2026-12-06 20:18 UTC).** After the third
   steering run the log is 107 MB; GitHub rejects files over 100 MiB, so the push of the
   queue's commit failed. The unpushed commit was redone with the log stored as
   `runs/olmo7b/test/test_unseen_b.jsonl.gz` (byte-identical after `gunzip`; the raw file is
   git-ignored and stays on disk for the analysis), as for Qwen3-4B. Nothing was rerun. The
   same was done for Gemma after its second steering run (2026-12-07 02:11 UTC, 105 MB).
