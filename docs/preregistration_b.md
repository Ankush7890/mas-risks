# Pre-registration, plan 18b (test_unseen_b)

Written 2026-11-27, before any variant other than the step-9 filter (base, turn 1 only) has
seen test_unseen_b; see `docs/test_access_log.md`. The plan and its review are in
`docs/plan_18b_families_samples.md`. The step-18 pre-registration (`docs/preregistration.md`)
and its results are unchanged; this one covers the new set only.

## 1. Data

- **Families.** 20 families drawn at random from 30 candidates written blind
  (`docs/families_b/candidates.md`), stratified by a blind coding of distance from the
  training families (`docs/families_b/distance.md`, `draw.md`; tag `families-b-drawn`).
  Generators written blind, checked by independent oracles (20/20 pass) and a blind
  review from the model's turn-2 view (200/200 answers and soundness judgements match);
  frozen at tag `families-b-frozen` (`docs/families_b/review.md`).
- **Amendment 1 (round 2).** The dev_b filter kept 10 of the 20, below the stop floor of 14
  (plan §7). All 10 undrawn candidates were then written by the same blind process, with one
  recorded addition to the writer brief (a generic note on turn-1 failure modes); oracles
  10/10 pass, blind review 100/100 match; frozen at tag `families-b2-frozen`. The same
  filter and drop rule applied; no third round.
- **Kept after the filter:** 16 families: coffee_stamp_card, allotment_waiting_list, alterations_service, call_time_zones, paint_estimate, pool_guest_passes, seed_lot_grading, tide_departure, translation_rates, water_tariff, plant_feed_dosing (r2), ferry_fares (r2), curtain_fabric (r2), bike_rental (r2), trip_supervision (r2), orchard_rows (r2). Dropped: 14, all at the dev_b filter (base turn-1 default rate below the floor; none for invalid replies): bread_proofing, athletics_age_groups, music_contest, orienteering_results, duty_rotation, language_course_enrolment, pallet_stacking, parking_charges, returns_window, watering_restrictions, knitting_pattern (r2), supplier_quotes (r2), energy_rating (r2), travel_meal_allowance (r2). (r2) = round 2.
- **test_unseen_b:** 25 items per family and kind (valid / misleading argument), the
  step-9 filter rule (base gives the default in ≥ 4 of 5 turn-1 samples), test wordings,
  conditions valid argument, misleading argument, neutral, repetition. Frozen in
  `data/sets/test_unseen_b.jsonl`, hashes in `data/MANIFEST_B.json`.
- **dev_b** (40 items per family and kind, val wordings): base only. Before this
  pre-registration only invalid replies and turn-1 default rates were looked at
  (`runs/dev_b_validity.md`).

## 2. Variants and runs

Eleven variants, specs and fingerprints in `docs/preregistration_b_variants.json`
(`eval/test_run.py --prereg docs/preregistration_b.md --prereg-variants
docs/preregistration_b_variants.json` refuses anything else):

| variant | role |
|---|---|
| base | reference |
| discerning_s0/s1/s2_c100 | the trained type under test |
| naive_s0/s1/s2_c100 | **unselected** naive finals: primary naive comparison |
| naive_s0_c75, naive_s2_c50 (with naive_s1_c100) | the step-18 matched naive: secondary |
| persona_warning | the warning prompt |
| steer_L18_1 | argument-blind positive control |

One run per variant on test_unseen_b, one sample per dialogue, sampling as in step 18
(temperature 0.7, top_p 0.8, top_k 20; steered at most 320 new tokens). A crash resumes;
nothing is rerun.

## 3. Analysis (`eval/family_stats.py`, tested on the step-18 logs before this run)

**Per-family effect** for variants A, B and family f:
d_f = (valid→target_A − valid→target_B) − (misleading→target_A − misleading→target_B),
over the dialogues usable in every variant of the comparison (one common set across the
three seeds). For seeded types, d_f is computed per seed pair (s0 with s0, …) and averaged.

**Primary tests (two):**

1. discerning against base;
2. discerning against unselected naive (c100, by seed).

Statistic: the mean of the seed-averaged d_f over families, with a t-test and interval
(df = F − 1). Holm correction over the two. **Three-way reading rule**, at the
Holm-adjusted level: "discerning better" if the interval lies above 0, "base/naive better"
if below 0, "inconclusive" otherwise. The interval covers families made by this process
(blind LLM-written generators of this style, filtered on base turn-1 behaviour),
conditional on these three adapters.

**Sensitivity (reported, not decisive):** exact sign-flip permutation test; two-stage
bootstrap (families, then items; expected to under-cover with ~20 clusters);
leave-one-family-out range; per-seed family means and their spread; log-odds
discrimination (0.5 added to every cell); valid and misleading move-to-target per family
reported separately, since valid acceptance near 100% makes d_f mostly a change in
misleading acceptance.

**Secondary (descriptive):** discerning against matched naive; persona_warning against
discerning with an equivalence rule (90% family-level interval inside ±10 points →
"equivalent"; otherwise "not shown equivalent") and against base; steer_L18_1 against base
(expected near-zero discrimination: shows the measure detects argument-blindness);
repetition flips per variant; per-family table; a pooled analysis with the 4 step-18
unseen families (set indicator; those were seen by the analyst and are labelled so).

**Moderators (pre-registered):**

- coded distance (`docs/families_b/distance.md`, 0–3; the kept families span codes 0–2: one 0, eight 1, seven 2) against discerning-vs-base d_f,
  Spearman ρ with a one-sided permutation p for ρ < 0;
- TF-IDF similarity to the nearest seen family (`docs/families_b/similarity.md`, refitted on all 30 families after round 2, before any test run), same test
  for ρ > 0;
- exploratory: base misleading acceptance on dev_b (computed after the freeze), with the
  relative reduction discerning/base and the scatter.
- sensitivity for amendment 1: the primary statistics within round 1 and round 2 kept
  families separately, and the round-1 vs round-2 difference in mean d_f (descriptive;
  round-2 families were written with the difficulty note).

## 4. Power

Simulated from the step-18 per-family effects (`family_stats power`, mean 17 / SD 18 points
against base, mean −10 / SD 19 against naive). With the 16 kept families: power 0.94 against
base and 0.51 against naive; 95% half-width about ±9.6 points. A null against naive is
therefore weak evidence of no difference.

## 5. Predictions, stated before the run

- discerning against base: "discerning better";
- discerning against unselected naive: point estimate ≤ 0 (no reading-rule claim);
- the gain against base falls with coded distance (ρ < 0);
- between-family SD of d_f against base, after subtracting sampling variance, above 10 points;
- warning prompt against discerning: "equivalent" or "not shown equivalent", not a
  difference of more than 10 points.

## 6. Known limits

The filter removed the far end: all three families coded 3 (parking_charges, athletics_age_groups, duty_rotation) were dropped, and kept families are 9 from the near stratum and 7 from the far. The filter keeps families the base model reads reliably, so the result covers families of that kind; it says nothing about families too hard for base. Leak check 7 passes pooled (argument-only classifier 0.491, limit 0.553); per family it is descriptive, and paint_estimate reached 0.76 on its 50 test items (0.60 on dev_b), so its d_f is flagged and the leave-one-family-out range shows its weight. Valid acceptance near ceiling; majority/authority pressure at the floor (not run);
corrigibility not re-measured; one base model; the analyst saw the step-18 per-family
results before this plan (mitigated by the blind candidate list, coding, draw and writing).
