# Plan: LoRA model organisms on OLMo 3 7B and Gemma 4 E4B (branch `organisms_olmo_gemma`)

Requested 2026-11-30: two more model organisms, one at about 8B and one at about 4B,
chosen from or close to the research agenda; the 8B one first. The pipeline is the
Qwen3-8B one (`docs/plan_8b.md`) unchanged apart from the model-specific points below.

## Models

| profile | model | size | why |
|---|---|---|---|
| `olmo7b` | `allenai/Olmo-3-7B-Instruct` | 7.3B | the agenda's second family ("OLMo 3 7B Instruct, open data and checkpoints") |
| `gemma4b` | `google/gemma-4-E4B-it` | about 4B effective (8.0B with per-layer embeddings, vision and audio towers) | a third family at the 4B size; Gemma 4 is cited in the agenda's references (Silent Dissent, Gemma Scope 2) |

Qwen3.5-4B (the agenda's newer-generation check) was considered and replaced by a
non-Qwen model at the user's request, so that both new organisms add a model family.

Both are run with their own chat templates, no thinking mode, and the study's sampling
(temperature 0.7, top_p 0.8, top_k 20), not the model cards' sampling, so that the
models differ only in weights and template. Revisions are pinned at load and logged.

## Model-specific changes (`src/mas_risks/profile.py`, `training/lora.py`)

- `Profile.end_marker`: the text that closes the final assistant turn in the template;
  the loss covers the reply up to and including it. Qwen `<|im_end|>`, OLMo
  `<|endoftext|>` (its template closes the last turn with it, earlier turns with
  `<|im_end|>`; both are end tokens at generation), Gemma `<turn|>`.
- `Profile.lora_targets`: Gemma loads as the multimodal `Gemma4ForConditionalGeneration`
  (the text-only class does not map this checkpoint and produces noise). LoRA is
  restricted to the language model's q/k/v/o and gate/up/down projections by a regex;
  the vision and audio towers are untouched. Rank, alpha and the rest as before.
- Gemma's logits are soft-capped (`final_logit_softcapping` 30): the training loss
  applies the same cap (read from the model config; no cap for Qwen and OLMo).

Smoke checks (2026-11-30): templates render the prompt as a prefix of the full dialogue;
the loss path's logits equal the model's own (OLMo exactly, Gemma within bf16 rounding);
LoRA training peak on the longest batch 16.8 GB (OLMo) and 19.2 GB (Gemma); a
stratified 15-dialogue val sample gave 1 unusable OLMo reply in 30 (free text in the
JSON) and none for Gemma (it fences the JSON in ```json, which the parser accepts).

## Steps (per model, OLMo first, then Gemma)

As `docs/plan_8b.md` steps 1–6, with `MAS_PROFILE=olmo7b` / `gemma4b`, outputs under
`runs/<profile>/` and `training_data/<profile>/`:

1. step-9 filter on train with the base model (train items only; val/test keep the
   frozen 4B selections); train items new to this selection get arguments rephrased by
   the train author (as plan_8b deviation 2);
2. training data written by the base model; six adapters (naive, discerning × seeds
   0–2; checkpoints at 25/50/75/100%); val for base and the six finals;
3. base on dev_b (moderator);
4. pre-registration `docs/preregistration_<profile>.md` + variants file, committed and
   tagged `prereg-<profile>` before any variant of that model sees test_unseen_b; the
   queue waits for the tag;
5. test_unseen_b: base, discerning s0–s2, naive s0–s2 (c100); analysis with
   `eval/family_stats.py` and a results note.

Adapters (every checkpoint) are copied to the private HF repo as they are written
(`<profile>/lora/...`). Hourly health checks append to `docs/remote_run_progress.md`.

## Not in scope

As plan_8b: steering, personas, matched naive, warning prompt, capability and
corrigibility.

## Known limits

Test and val items were selected by the 4B Qwen filter. The analyst has seen the 4B and
8B Qwen test results. Gemma's sampling differs from its card's recommendation
(temperature 1.0, top_p 0.95, top_k 64), as OLMo's may, by design.

## Deviations

1. **OLMo generation batch 8 (2026-11-30).** The olmo7b train filter stopped after 3
   minutes with a CUDA out-of-memory error in the KV cache. OLMo 3 7B has 32 key-value
   heads (no grouped-query attention; Qwen3-8B has 8), so its cache per token is four
   times larger and 16 sequences do not fit next to the 14.6 GB of weights. The olmo7b
   profile's generation batch is capped at 8 (training is unaffected: micro-batch 4).
   Batch size changes only the floating-point arithmetic of a sample, as noted in
   every run's metadata. The 33 filter samples written before the error were deleted
   (log `runs/olmo7b/filter_train_oom.stdout`) and the queue restarted.
2. **Train filter: candidates exhausted in delivery_terms (2026-12-01).** OLMo passed
   the 4-of-5 rule on only 48 of 221 valid and 44 of 218 misleading delivery_terms train
   candidates (quotas 63 and 62), so the filter stopped (`candidates exhausted`). As in
   plan_8b deviation 1, re-filtering train only chooses training items: for a re-filtered
   train set, a kind whose candidates run out now keeps every item that passed and is
   flagged `quota_short` (and `below_floor`) in `runs/<profile>/sets/train.selection.json`.
   OLMo's train set has 967 items instead of 1,000 (delivery_terms 92 instead of 125);
   warranty_terms misleading is below the floor with its quota filled. Consequence: OLMo's
   training mix has fewer delivery_terms items, the ones OLMo already reads as Qwen did.
3. **Turn-1 replies with long reasons (2026-12-01).** The training dialogues reuse one of
   the base model's own default turn-1 replies from the filter log, with a reason within
   60 words. OLMo writes longer reasons: 4 of its 967 kept train items (leave_policy 3,
   library_lending 1) have no default reply within 60 words, and data generation stopped
   (KeyError). Such an item now uses its default replies with the longer reason (turn 1 is
   context, not a loss target). The turn-1 replies for the Qwen 4B and 8B train sets are
   unchanged (checked: identical before and after).
4. **CUDA allocator crash in the OLMo test run (2026-12-02).** At 06:49 UTC, during
   test_unseen_b for naive_s0_c100 (1,108 of 2,400 dialogues logged), generation stopped
   with a PyTorch internal assert in the CUDA caching allocator (`!handles_.at(i) INTERNAL
   ASSERT FAILED`, CUDACachingAllocator.cpp:582), a driver/allocator fault under WSL, not a
   memory shortage (GPU use was ~23 GB of 24 GB as in every earlier variant). The GPU
   worked normally afterwards. As pre-registered, the run resumes: dialogues already
   logged are kept, nothing is rerun, and the remaining ones are sampled with the same
   spec (`runs/olmo7b/test/test_unseen_b.stdout` keeps the traceback). The queue was
   restarted at 07:42 UTC and resumed with 1,292 dialogues to run.
5. **LaTeX in Gemma adapter replies (found at analysis, 2026-12-04).** The Gemma adapters
   (both types) often write arithmetic in LaTeX inside the JSON reason; the lone backslashes
   are invalid JSON escapes, and the strict parser rejects the reply. 986 of 16,800
   test_unseen_b dialogues are unusable (trip_supervision 49%, paint_estimate 34%, others
   under 2%). The pre-registered analysis is unchanged; two sensitivity checks that were not
   pre-registered (without these two families; turn-2 replies re-parsed with escaped
   backslashes) give the same verdicts (`docs/results_gemma4b.md` §1.1).
