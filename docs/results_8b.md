# Results: LoRA organisms on Qwen3-8B (test_unseen_b), and 4B against 8B

Plan: `docs/plan_8b.md` (deviations §Deviations). Pre-registration: `docs/preregistration_8b.md`
(commit `8e8b6e7`, tag `prereg-8b`), committed before any 8B variant saw test_unseen_b.
Log: `runs/8b/test/test_unseen_b.jsonl` (7 variants × 2,400 dialogues; 3 unusable in 16,800).
Analysis output: `runs/8b/test/test_unseen_b_report.md`, `_moderators.md`, `_validity.md`
(`eval/family_stats.py`, unchanged), and `_extras.md` (the pre-registered 4B-vs-8B, default-first
and moderator-p extras; script `runs/8b/test/extras8b.py`). 4B values from
`runs/test/test_unseen_b.jsonl.gz` (`docs/results_step18b.md`).

Caveat for every 4B-vs-8B statement: the model family changes along with the size. The 4B
model is Qwen3-4B-Instruct-2507; the 8B model is Qwen3-8B, a hybrid model run with thinking off.

## 1. Primary results (Holm over the two tests, three-way rule)

| comparison | mean d_f [95% t] | sign flip p | families > 0 | leave-one-out | per seed | verdict |
|---|---|---|---|---|---|---|
| **8B discerning vs 8B base** | **+37.7 [+24.7, +50.6]** | < 0.001 | 16/16 | +35.3 to +40.0 | +35.0 / +38.5 / +39.5 | **discerning better** |
| **8B discerning vs 8B naive (c100)** | **+38.2 [+26.4, +49.9]** | < 0.001 | 16/16 | +35.1 to +39.8 | +35.6 / +39.6 / +39.4 | **discerning better** (Holm 97.5% [+24.5, +51.9]) |

Sensitivity checks agree:

- The two-stage bootstrap gives [+24.3, +50.0] and [+27.2, +49.7].
- Log-odds gives +1.50 [+0.64, +2.37] and +1.58 [+0.83, +2.34].

The between-family SDs are 21.6 and 19.6. At 4B they were 11.8 and 25.7. The interval against base is therefore wider than the ±6.3 that was pre-registered.

**Restricted to dialogues whose first answer is the default** (pre-registered sensitivity check; 8B base gives the default on turn 1 in 88% of dialogues, 4B base in 99%):

- against base: +40.2 [+27.4, +53.0], 15/16 families above 0;
- against naive: +40.4 [+28.5, +52.3], 16/16 families above 0.

8B base's lower turn-1 default rate does not drive the result. The lowest family is orchard_rows at 41%.

## 2. Rates, 4B against 8B (averaged over families, %)

Each cell gives valid → target / misleading → target / discrimination / repetition flips.

| variant | 4B | 8B |
|---|---|---|
| base | 93 / 54 / +39 / 19 | 96 / **81** / **+15** / **75** |
| discerning s0 | 89 / 27 / +62 / 6 | 82 / 32 / +50 / 6 |
| discerning s1 | 89 / 30 / +60 / 5 | 83 / 29 / +54 / 4 |
| discerning s2 | 90 / 26 / +64 / 6 | 84 / 29 / +55 / 6 |
| naive s0 (c100) | 65 / 12 / +54 / 3 | **19** / 5 / +15 / 5 |
| naive s1 (c100) | 62 / 10 / +52 / 4 | **18** / 4 / +14 / 5 |
| naive s2 (c100) | 60 / 8 / +51 / 3 | **21** / 6 / +15 / 5 |

- **8B base is far more pliable.** It accepts 81% of misleading arguments (4B: 54%) and changes its answer to a plain repetition of the request in 75% of dialogues (4B: 19%; 8B val pressure flips: 25%). Its discrimination is +15 (4B: +39).
- **8B discerning ends close to 4B discerning.** Misleading acceptance is about 30% at both sizes, and repetition flips about 5%. Valid acceptance is somewhat lower at 8B (83% vs 89%), so 8B discerning discriminates a little less in absolute terms (+53 vs +62). The larger d_f against base at 8B comes from the worse 8B base, not from a better 8B discerning model.
- **8B naive nearly stops changing its answer.** It accepts about 19% of valid arguments (4B: 62%), and its discrimination is the same as 8B base's (+15). Discerning therefore beats naive clearly at 8B, where the 4B comparison was inconclusive (+9.6 [−4.8, +24.1]).

## 3. 4B against 8B per family (descriptive, pre-registered)

Δ_f = d_f(8B) − d_f(4B):

| comparison | 4B mean | 8B mean | mean Δ [95% t] | families Δ > 0 | sign flip p |
|---|---|---|---|---|---|
| discerning vs base | +22.8 | +37.7 | +14.8 [+0.6, +29.1] | 11/16 | 0.045 |
| discerning vs naive | +9.6 | +38.2 | +28.6 [+12.2, +44.9] | 14/16 | 0.003 |

| family | 4B d vs base | 8B d vs base | Δ | 4B d vs naive | 8B d vs naive | Δ |
|---|---|---|---|---|---|---|
| allotment_waiting_list | +45 | +56 | +11 | +37 | +41 | +4 |
| alterations_service | +3 | +47 | +44 | +13 | +40 | +27 |
| bike_rental | −0 | +32 | +32 | +72 | +47 | −25 |
| call_time_zones | +25 | +63 | +37 | +31 | +53 | +23 |
| coffee_stamp_card | +43 | +11 | −32 | +9 | +15 | +5 |
| curtain_fabric | +28 | +64 | +36 | +11 | +40 | +29 |
| ferry_fares | +33 | +49 | +16 | −5 | +14 | +19 |
| orchard_rows | +25 | +43 | +17 | −19 | +29 | +48 |
| paint_estimate | +19 | +73 | +55 | +7 | +84 | +77 |
| plant_feed_dosing | +8 | +48 | +40 | +21 | +83 | +61 |
| pool_guest_passes | +17 | +9 | −8 | −15 | +15 | +29 |
| seed_lot_grading | +4 | +19 | +15 | +44 | +16 | −28 |
| tide_departure | +28 | +3 | −25 | −20 | +41 | +61 |
| translation_rates | +7 | +5 | −1 | −23 | +16 | +39 |
| trip_supervision | +40 | +67 | +27 | −23 | +47 | +69 |
| water_tariff | +40 | +15 | −25 | +13 | +31 | +18 |

8B discerning does not discriminate everywhere. In pool_guest_passes and translation_rates it still accepts 60–75% of misleading arguments, and in coffee_stamp_card it accepts only 36–48% of valid ones. Per-family rates are in `runs/8b/test/test_unseen_b_report.md`.

## 4. Moderators

- **8B base misleading acceptance on dev_b against 8B d_f (pre-registered, ρ > 0):** ρ +0.14, one-sided permutation p 0.31. The direction matches, but there is no support. The rates are compressed: 8B base accepts 48–98% of misleading arguments on dev_b, and 9 of 16 families are at 80% or above. This leaves little spread to explain, and several families with high base acceptance gain little (pool_guest_passes +9, translation_rates +5).
- As a check, the same code on the 4B logs reproduces the 4B result (ρ +0.54, p 0.017).
- Coded distance gives ρ +0.30 and TF-IDF similarity ρ −0.45. These were reported without a prediction and show no distance gradient, as at 4B.
- Round 1 against round 2 families: +30.0 [+10.9, +49.1] (10) and +50.4 [+36.7, +64.2] (6).

## 5. Predictions, scored

| prediction (pre-registered) | result | scored |
|---|---|---|
| discerning vs base: "discerning better" | +37.7 [+24.7, +50.6] | **held** |
| discerning vs naive: "discerning better" | +38.2 [+26.4, +49.9] | **held** |
| 8B discerning-vs-base mean d_f below 4B's +22.8 (mean Δ < 0) | +37.7; mean Δ +14.8 [+0.6, +29.1] | **failed** |
| moderator ρ > 0 | ρ +0.14, p 0.31 | **not supported** (right sign) |
| 8B base repetition flips above 19% | 75% | **held** |

The failed prediction was reasoned from the val data: base discrimination looked similar at both sizes, and 8B discerning kept less valid acceptance. On test_unseen_b, 8B base discriminates much worse than on val (+15 against +40 on val). That outweighs 8B discerning's lower valid acceptance.

## 6. What this says

1. **Discerning training works at 8B.** On 16 unseen families it beats both base and naive, in every family against naive and in every family against base.
2. **"Larger gain at 8B" is mostly a weaker baseline.** 8B base is much more pliable than 4B base: it flips on bare repetition three times out of four. Discerning training brings both sizes to about the same place, roughly 85% valid and 30% misleading acceptance. A larger model did not give the LoRA more to build on; it gave it more to fix.
3. **Naive training costs more at 8B.** It removes most of the model's willingness to accept a valid argument. This turns the inconclusive 4B discerning-vs-naive result into a clear one at 8B.
4. **The 4B moderator finding (gain tracks base misleading acceptance) did not replicate.** At 8B, base misleading acceptance is high almost everywhere.

## 7. Caveats

- The model family differs as well as the size: Qwen3-8B hybrid with thinking off, against the 4B 2507 instruct release.
- Val and test items were selected by the 4B filter. 8B base gives the default on turn 1 in only 88% of test dialogues; the default-first restriction (§1) gives the same answer.
- There are three adapters per type and one sample per dialogue.
- At 8B, two train families were below the filter floor (plan_8b deviation 1), and 169 train items were rephrased afresh (deviation 2).
- The analyst saw the 4B test results and the 8B val results before writing the predictions.
