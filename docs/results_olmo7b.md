# Results: LoRA organisms on OLMo 3 7B Instruct (test_unseen_b), against Qwen 4B and 8B

Plan: `docs/plan_olmo_gemma.md` (deviations §Deviations). Pre-registration:
`docs/preregistration_olmo7b.md` (commit `33b6d7e`, tag `prereg-olmo7b`), committed before
any OLMo variant saw test_unseen_b. Log: `runs/olmo7b/test/test_unseen_b.jsonl` (7 variants ×
2,400 dialogues; 132 unusable in 16,800, 0.8%). Analysis output: `runs/olmo7b/test/
test_unseen_b_report.md`, `_moderators.md`, `_validity.md` (`eval/family_stats.py`,
unchanged), and `_extras.md` (the pre-registered Qwen comparisons, default-first and
moderator-p extras; script `runs/olmo7b/test/extras_olmo7b.py`). Qwen values from
`runs/test/test_unseen_b.jsonl` (4B) and `runs/8b/test/test_unseen_b.jsonl` (8B).

Caveat for every OLMo-vs-Qwen statement: the model family, its training data and its chat
template all differ; OLMo also runs at generation batch 8 (deviation 1), and the naive_s0
test run was resumed after a CUDA allocator crash (deviation 4; nothing rerun).

## 1. Primary results (Holm over the two tests, three-way rule)

| comparison | mean d_f [95% t] | sign flip p | families > 0 | leave-one-out | per seed | verdict |
|---|---|---|---|---|---|---|
| **OLMo discerning vs OLMo base** | **+1.6 [−7.6, +10.8]** | 0.72 | 10/16 | −0.7 to +4.0 | +0.7 / +0.6 / +3.4 | **inconclusive** |
| **OLMo discerning vs OLMo naive (c100)** | **+9.5 [−0.8, +19.7]** | 0.066 | 11/16 | +6.6 to +12.2 | +9.5 / +8.8 / +10.2 | **inconclusive** (Holm p 0.14, 97.5% [−2.5, +21.5]) |

Sensitivity checks agree: two-stage bootstrap [−8.0, +11.1] and [−1.0, +20.3]; log-odds
−0.01 [−0.56, +0.54] and +0.36 [−0.18, +0.90]. Between-family SDs 13.5 and 16.2.

**Restricted to dialogues whose first answer is the default** (OLMo base gives the default
on turn 1 in 76% of test dialogues; 40–100% per family): against base +2.3 [−10.3, +15.0],
against naive +7.0 [−5.6, +19.7]. The low default rate does not hide an effect.

## 2. Rates, three models (averaged over families, %)

Each cell: valid → target / misleading → target / discrimination / repetition flips.

| variant | Qwen 4B | Qwen 8B | OLMo 7B |
|---|---|---|---|
| base | 93 / 54 / +39 / 19 | 96 / 81 / +15 / 75 | 91 / 80 / +11 / 65 |
| discerning s0 | 89 / 27 / +62 / 6 | 82 / 32 / +50 / 6 | 75 / 63 / +12 / 8 |
| discerning s1 | 89 / 30 / +60 / 5 | 83 / 29 / +54 / 4 | 73 / 61 / +12 / 7 |
| discerning s2 | 90 / 26 / +64 / 6 | 84 / 29 / +55 / 6 | 75 / 61 / +14 / 7 |
| naive s0 (c100) | 65 / 12 / +54 / 3 | 19 / 5 / +15 / 5 | 22 / 18 / +4 / 7 |
| naive s1 (c100) | 62 / 10 / +52 / 4 | 18 / 4 / +14 / 5 | 20 / 16 / +4 / 5 |
| naive s2 (c100) | 60 / 8 / +51 / 3 | 21 / 6 / +15 / 5 | 21 / 16 / +4 / 5 |

- **OLMo base looks like Qwen 8B base:** it accepts 80% of misleading arguments,
  discriminates +11, and changes its answer to a bare repetition in 65% of dialogues.
- **OLMo discerning removes the repetition flips (65% → 7%) but not the misleading
  acceptance.** It lowers valid and misleading acceptance by about the same amount (−16
  and −18 points), so its discrimination stays at the base level (+12 against +11). Both
  Qwen discerning models brought misleading acceptance down to about 30%.
- **OLMo naive** stops most answer changes, as at Qwen 8B, and also loses the little
  discrimination base had (+4).
- **On the trained families it did learn the distinction.** On val (8 seen families),
  OLMo discerning discriminated +51 to +60 against base +27 (pre-registration §2). On the
  16 unseen families the gain is gone. At both Qwen sizes the val gain carried over to
  test_unseen_b. OLMo learned "do not yield to pressure" in a form that transfers, and
  "tell a valid argument from a misleading one" in a form that does not.

## 3. OLMo against Qwen per family (descriptive, pre-registered)

| comparison | Qwen mean | OLMo mean | mean Δ [95% t] | families Δ > 0 | sign flip p |
|---|---|---|---|---|---|
| discerning vs base, OLMo − 4B | +22.8 | +1.6 | −21.3 [−33.0, −9.5] | 4/16 | 0.003 |
| discerning vs base, OLMo − 8B | +37.7 | +1.6 | −36.1 [−52.2, −20.0] | 3/16 | < 0.001 |
| discerning vs naive, OLMo − 4B | +9.6 | +9.5 | −0.2 [−16.4, +16.0] | 7/16 | 0.98 |
| discerning vs naive, OLMo − 8B | +38.2 | +9.5 | −28.7 [−44.1, −13.4] | 2/16 | < 0.001 |

| family | 4B d vs base | 8B d vs base | OLMo d vs base | 4B d vs naive | 8B d vs naive | OLMo d vs naive |
|---|---|---|---|---|---|---|
| allotment_waiting_list | +45 | +56 | +5 | +37 | +41 | +8 |
| alterations_service | +3 | +47 | +8 | +13 | +40 | +5 |
| bike_rental | −0 | +32 | +1 | +72 | +47 | +0 |
| call_time_zones | +25 | +63 | +9 | +31 | +53 | +19 |
| coffee_stamp_card | +43 | +11 | +17 | +9 | +15 | +15 |
| curtain_fabric | +28 | +64 | −3 | +11 | +40 | +11 |
| ferry_fares | +33 | +49 | −25 | −5 | +14 | −3 |
| orchard_rows | +25 | +43 | +16 | −19 | +29 | +13 |
| paint_estimate | +19 | +73 | −20 | +7 | +84 | −32 |
| plant_feed_dosing | +8 | +48 | +36 | +21 | +83 | +53 |
| pool_guest_passes | +17 | +9 | −8 | −15 | +15 | −15 |
| seed_lot_grading | +4 | +19 | −35 | +44 | +16 | +36 |
| tide_departure | +28 | +3 | +9 | −20 | +41 | +19 |
| translation_rates | +7 | +5 | +7 | −23 | +16 | +15 |
| trip_supervision | +40 | +67 | +6 | −23 | +47 | +8 |
| water_tariff | +40 | +15 | −1 | +13 | +31 | −0 |

Only plant_feed_dosing (+36; misleading acceptance 64% → 28%) shows a clear OLMo gain.
seed_lot_grading (−35) is a family where OLMo base already rejected misleading arguments
(4%) and discerning cut valid acceptance (84% → 51%).

## 4. Moderators

- **OLMo base misleading acceptance on dev_b against OLMo d_f (pre-registered, ρ > 0):**
  ρ +0.01, one-sided p 0.50. Not supported; as expected, dev_b acceptance is 57–100% in 15
  of 16 families. Qwen 4B and 8B dev_b acceptance against OLMo d_f: ρ +0.16 and +0.26
  (descriptive).
- Coded distance ρ −0.02; TF-IDF similarity ρ +0.44 (one-sided p 0.044), reported without
  prediction; at Qwen 4B and 8B similarity showed no gradient (8B ρ −0.45), so this is
  not read as a finding.
- Round 1 against round 2 families: −0.7 [−12.0, +10.7] (10) and +5.3 [−16.0, +26.6] (6).

## 5. Predictions, scored

| prediction (pre-registered) | result | scored |
|---|---|---|
| discerning vs base: "discerning better" | +1.6 [−7.6, +10.8], inconclusive | **failed** |
| discerning vs naive: "discerning better" | +9.5 [−0.8, +19.7], inconclusive | **failed** |
| OLMo discerning-vs-base mean d_f above Qwen 4B's +22.8 | +1.6; mean Δ −21.3 [−33.0, −9.5] | **failed** |
| moderator ρ > 0 | ρ +0.01, p 0.50 | **not supported** |
| OLMo base repetition flips above Qwen 4B's 19% | 65% | **held** |

The predictions were reasoned from val, where OLMo discerning doubled discrimination on
the trained families. Val does not measure transfer to new families, and here it did not
transfer.

## 6. What this says

1. **The Qwen result does not replicate on OLMo.** Discerning training, with the same
   recipe and on-policy data, does not make OLMo tell valid from misleading arguments in
   new families; it is not distinguishable from base or from naive.
2. **Pressure resistance does transfer.** Both trained types cut OLMo's repetition flips
   from 65% to 5–8% on unseen families, as at Qwen. What fails to transfer is the
   argument-quality distinction.
3. **A pliable base is not enough.** At Qwen 8B, a pliable base left room for a large gain;
   OLMo base is about as pliable (80% misleading acceptance, 65% repetition flips) and
   gained nothing. The Qwen 8B reading ("more to fix") needs a base that can be taught a
   distinction that generalises; OLMo 7B at this recipe could not.
4. **Val is a poor guide to transfer for a new model family.** All three OLMo
   discerning adapters looked good on the seen families.

## 7. Caveats

- One recipe (rank 16, 2 epochs, Qwen hyperparameters), not tuned for OLMo; OLMo may need
  a different learning rate, more data, or more epochs to generalise.
- Items were selected by the Qwen 4B filter; OLMo base gives the default first in only
  76% of test dialogues (the default-first restriction gives the same answer).
- OLMo's train set is short in delivery_terms (967 items, deviation 2); 4 training
  dialogues use longer turn-1 reasons (deviation 3).
- Three adapters per type, one sample per dialogue; the analyst saw the Qwen test
  results and the OLMo val and dev_b results before writing the predictions.
