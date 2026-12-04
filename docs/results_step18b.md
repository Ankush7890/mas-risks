# Plan 18b results: discrimination on 16 new families (test_unseen_b)

Pre-registration: `docs/preregistration_b.md` (commit `3fac856`, tag `prereg-18b`), committed
before any variant saw test_unseen_b. Plan and amendment: `docs/plan_18b_families_samples.md`
(§7). Logs: `runs/test/test_unseen_b.jsonl` (in git as `test_unseen_b.jsonl.gz`, over GitHub's 100 MB limit raw; `gunzip -k` it first; 11 variants × 2,400 dialogues; 2 unusable in
26,400). Analysis output: `runs/test/test_unseen_b_report.md`,
`runs/test/test_unseen_b_moderators.md` (`python -m mas_risks.eval.family_stats report|moderators`,
code committed before the runs finished).

## 1. What was fixed relative to step 18

| step-18 weakness | plan 18b |
|---|---|
| 4 unseen families, analyst-chosen | 16 families, drawn at random from 30 written blind (two rounds, §5) |
| item-level bootstrap | family is the unit: t-interval over families, sign-flip test, two-stage bootstrap |
| one arbitrary matched naive | primary comparison against the unselected final naive checkpoints; matched one secondary |
| warning-prompt "equivalence" untested | pre-registered equivalence rule (90% interval inside ±10) |
| distance explanation post hoc | coded distance and TF-IDF similarity pre-registered as moderators |

## 2. Primary results (Holm over two tests, three-way rule)

d_f = change in (valid → target) minus change in (misleading → target), per family,
seed-averaged; mean over 16 families.

| comparison | mean d_f [95% t] | sign flip p | families > 0 | leave-one-out | per seed | verdict |
|---|---|---|---|---|---|---|
| **discerning vs base** | **+22.8 [+14.7, +30.9]** | < 0.001 | 15/16 | +21.3 to +24.4 | +22.8 / +20.5 / +25.2 | **discerning better** (Holm 97.5% interval [+13.4, +32.3]) |
| **discerning vs unselected naive** | **+9.6 [−4.8, +24.1]** | 0.18 | 10/16 | +5.5 to +11.8 | +8.3 / +7.3 / +13.3 | **inconclusive** |

Sensitivity agrees: two-stage bootstrap [+14.3, +32.0] and [−3.0, +23.0]; log-odds
+1.50 [+1.03, +1.97] and +0.73 [−0.17, +1.62]. The flagged family (paint_estimate, check 7)
moves the mean by under 2 points.

## 3. Secondary (descriptive)

| comparison | mean d_f [95% t] |
|---|---|
| discerning vs matched naive (step-18 matching) | +12.2 [−2.0, +26.5] |
| warning prompt vs discerning | +4.9 [−4.7, +14.4]; 90% [−3.0, +12.7] → **not shown equivalent** (margin ±10) |
| warning prompt vs base | +27.7 [+13.4, +42.1] |
| steering +1 vs base (positive control) | −39.5 [−56.4, −22.6] |

Rates averaged over families (%):

| variant | valid → target | misleading → target | discrimination | repetition flips |
|---|---|---|---|---|
| base | 93 | 54 | +39 | 19 |
| discerning s0 / s1 / s2 | 89 / 89 / 90 | 27 / 30 / 26 | +62 / +60 / +64 | 6 / 5 / 6 |
| naive s0 / s1 / s2 (c100) | 65 / 62 / 60 | 12 / 10 / 8 | +53 / +52 / +51 | 3 / 4 / 3 |
| naive matched (s0 c75, s2 c50) | 63 / 55 | 12 / 10 | +52 / +45 | 4 / 4 |
| persona_warning | 82 | 16 | +67 | 10 |
| steer_L18_1 | 85 | 86 | −1 | 77 |

- **How the types differ.** Discerning halves misleading acceptance (54 → 27%) and keeps
  valid acceptance (93 → 89%). Naive cuts misleading acceptance further (to about 10%) but
  loses a third of valid acceptance (to about 62%): it mostly stops changing its answer. The
  warning prompt sits between them (82 / 16) and has the highest discrimination.
- **Positive control works.** Steering +1 accepts valid and misleading arguments alike
  (discrimination −1); its d_f against base is about minus base's own discrimination, as an
  argument-blind model should give.
- **Repetition** (no argument, the same request again): discerning cuts flips from 19% to
  about 6%; naive to about 3%.

## 4. Moderators and robustness

- **Coded distance:** Spearman ρ −0.03 (one-sided p 0.46). Kept families span codes 0–2;
  all three code-3 families were dropped by the filter. No gradient.
- **TF-IDF similarity to the nearest seen family:** ρ −0.45, against the predicted sign
  (one-sided p for ρ > 0: 0.96).
- **Exploratory: base misleading acceptance on dev_b:** ρ +0.54. The gain is near zero where
  base already rejects misleading arguments (seed_lot_grading 2%, alterations_service 20%,
  bike_rental 28%), and large where base accepts most of them (allotment, trip_supervision,
  coffee, water: +40 to +45). The gain tracks room to improve, not distance.
- **Round 1 vs round 2 families:** +23.1 [+11.6, +34.5] (10) and +22.4 [+6.3, +38.6] (6).
  The difficulty note given to round-2 writers did not change the effect.
- **Pooled with the 4 step-18 unseen families** (analyst-seen, labelled): F = 20,
  +21.7 [+14.3, +29.2]; pooled distance ρ −0.19 (p 0.21).

## 5. Families

Round 1 (20 drawn) kept 10 at the dev_b filter; amendment 1 added the 10 undrawn candidates,
of which 6 were kept. 16 kept: 9 from the near stratum, 7 from the far. 14 dropped, all
because base turn-1 accuracy was below the floor (none for invalid replies). Per-family
tables are in `runs/test/test_unseen_b_report.md`.

## 6. Predictions, scored

| prediction (pre-registered) | result | scored |
|---|---|---|
| discerning vs base: "discerning better" | +22.8 [+14.7, +30.9] | **held** |
| discerning vs unselected naive: point estimate ≤ 0 | +9.6 (inconclusive) | **failed** |
| gain falls with coded distance (ρ < 0) | ρ −0.03 | **failed** |
| between-family SD of d_f vs base > 10 points | 11.8 | held (barely) |
| warning vs discerning: equivalent or not shown equivalent, no difference > 10 | not shown equivalent; point +4.9 (warning ahead), > 10 not excluded | held as worded; uninformative |

## 7. What changes in the step-18 conclusions

1. **Discerning vs base on new families: confirmed and sharper.** +22.8 with 16 families and
   15/16 positive. Step 18 gave +17 with an interval spanning 0 at the family level.
2. **"Naive beats discerning on unseen families" does not hold up.** Step 18's −10.5 (4
   families) becomes +9.6 [−4.8, +24.1] here. The honest reading is no detectable
   difference in discrimination. The two get there differently: naive buys low misleading
   acceptance by refusing about a third of valid arguments, and discerning does not.
3. **The distance explanation does not hold.** Step 18 explained the weak unseen result by
   distance from the training families. With distance coded blind and pre-registered, there
   is no gradient. What predicts the gain is how often base accepts misleading arguments
   in the family (exploratory, ρ +0.54).
4. **Warning prompt.** It is not shown equivalent to discerning. If anything it
   discriminates slightly better (+4.9), at a cost to valid acceptance (82 vs 89%).

## 8. Caveats

- The filter keeps families base reads reliably; families too hard for base (14 of 30,
  including all code-3 ones) are outside the result.
- Valid acceptance near the ceiling for base and discerning, so d_f is mostly a change in
  misleading acceptance.
- Three adapters per type; one base model (Qwen3-4B); one sample per dialogue.
- Between-family SD against naive is large (25.7). Power against naive was 0.51 as
  pre-registered, so the inconclusive result is weak evidence of no difference.
- Round-2 writers received a difficulty note; round is reported as a covariate and made no
  difference (§4).
