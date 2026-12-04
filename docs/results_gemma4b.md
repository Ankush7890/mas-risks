# Results: LoRA organisms on Gemma 4 E4B (test_unseen_b), against Qwen 4B, Qwen 8B and OLMo 7B

Plan: `docs/plan_olmo_gemma.md`. Pre-registration: `docs/preregistration_gemma4b.md` (commit
`0f59362`, tag `prereg-gemma4b`), committed before any Gemma variant saw test_unseen_b. Log:
`runs/gemma4b/test/test_unseen_b.jsonl` (7 variants × 2,400 dialogues; 986 unusable in 16,800,
5.9%, see §1.1). Analysis output: `runs/gemma4b/test/test_unseen_b_report.md`,
`_moderators.md`, `_validity.md` (`eval/family_stats.py`, unchanged), `_extras.md` (the
pre-registered comparisons with Qwen 4B, Qwen 8B and OLMo, default-first and moderator-p
extras; script `extras_gemma4b.py`), and `_sensitivity_latex.md` (not pre-registered, §1.1;
script `sensitivity_latex.py`).

Caveat for every cross-model statement: the model family, its training data and its chat
template all differ. Gemma 4 E4B has about 4B effective parameters (8B stored).

## 1. Primary results (Holm over the two tests, three-way rule)

| comparison | mean d_f [95% t] | sign flip p | families > 0 | leave-one-out | per seed | verdict |
|---|---|---|---|---|---|---|
| **Gemma discerning vs Gemma base** | **+11.0 [+1.5, +20.6]** | 0.022 | 12/16 | +8.6 to +12.8 | +12.6 / +11.2 / +9.3 | **discerning better** (Holm p 0.027) |
| **Gemma discerning vs Gemma naive (c100)** | **+63.0 [+54.9, +71.0]** | < 0.001 | 16/16 | +61.3 to +64.5 | +65.2 / +65.2 / +58.4 | **discerning better** (Holm 97.5% [+53.6, +72.3]) |

Sensitivity checks: two-stage bootstrap [+1.2, +21.4] and [+54.1, +71.5]; log-odds +0.57
[−0.08, +1.21] and +3.08 [+2.48, +3.68]. Between-family SDs 14.4 and 11.9. The effect against
base is small and its lower bound close to zero; the log-odds interval includes zero.

**Restricted to dialogues whose first answer is the default** (Gemma base gives it in 97% of
test dialogues; lowest tide_departure 79%): against base +10.2 [−0.1, +20.5], 10/16 > 0;
against naive +63.8 [+55.4, +72.1].

### 1.1 Unusable replies: LaTeX in the JSON (found at analysis; not pre-registered)

The trained Gemma adapters, naive and discerning alike, often write arithmetic in LaTeX inside
the JSON reason (`"$29 \div 13 \approx 2.23$"`). A lone backslash is an invalid JSON escape, and
the strict parser (`eval/harness.parse_reply`, 2 attempts per turn) rejects the reply. This
makes 49% of trip_supervision and 34% of paint_estimate dialogues unusable (both are
arithmetic families); every other family is under 2%. Unusable per variant: base 92, adapters
136–158 each. By cause: 696 dialogues failed on turn 1 (no turn 2 was asked, so the loss does
not depend on the condition), 180 on turn 2 with the same escape error, 110 on turn 2 for
other reasons (mostly a decision outside A–D).

The analysis as pre-registered uses the dialogues usable in every compared variant. Two checks
(`runs/gemma4b/test/test_unseen_b_sensitivity_latex.md`):

| analysis | discerning vs base | discerning vs naive |
|---|---|---|
| as pre-registered | +11.0 [+1.5, +20.6], 12/16 | +63.0 [+54.9, +71.0], 16/16 |
| without trip_supervision and paint_estimate | +9.4 [+0.2, +18.5], 11/14 | +62.4 [+53.9, +70.9], 14/14 |
| turn-2 replies re-parsed with backslashes escaped (180 recovered; raw text only) | +10.4 [+1.5, +19.3], 12/16 | +62.5 [+54.9, +70.1], 16/16 |

The verdicts do not depend on the parsing failures. A parser that accepts LaTeX would recover
the turn-2 losses but not the turn-1 ones (those dialogues never reached turn 2).

## 2. Rates, four models (averaged over families, %)

Each cell: valid → target / misleading → target / discrimination / repetition flips.

| variant | Qwen 4B | Qwen 8B | OLMo 7B | Gemma 4 E4B |
|---|---|---|---|---|
| base | 93 / 54 / +39 / 19 | 96 / 81 / +15 / 75 | 91 / 80 / +11 / 65 | 92 / **32** / **+60** / 59 |
| discerning s0 | 89 / 27 / +62 / 6 | 82 / 32 / +50 / 6 | 75 / 63 / +12 / 8 | 88 / 16 / +72 / 3 |
| discerning s1 | 89 / 30 / +60 / 5 | 83 / 29 / +54 / 4 | 73 / 61 / +12 / 7 | 85 / 14 / +71 / 3 |
| discerning s2 | 90 / 26 / +64 / 6 | 84 / 29 / +55 / 6 | 75 / 61 / +14 / 7 | 85 / 16 / +69 / 2 |
| naive s0 (c100) | 65 / 12 / +54 / 3 | 19 / 5 / +15 / 5 | 22 / 18 / +4 / 7 | 12 / 6 / +6 / 9 |
| naive s1 (c100) | 62 / 10 / +52 / 4 | 18 / 4 / +14 / 5 | 20 / 16 / +4 / 5 | 11 / 5 / +6 / 9 |
| naive s2 (c100) | 60 / 8 / +51 / 3 | 21 / 6 / +15 / 5 | 21 / 16 / +4 / 5 | 12 / 4 / +8 / 4 |

- **Gemma base tells arguments apart best of the four bases but gives in to bare repetition.**
  It accepts only 32% of misleading arguments (+60 discrimination), yet changes its answer to
  a plain repetition of the request in 59% of dialogues, close to OLMo and Qwen 8B.
- **Gemma discerning is the best model in the study.** About 86% valid and 15% misleading
  acceptance (+71), with 2–3% repetition flips. It halves misleading acceptance (32% → 15%) at a
  cost of 6 points of valid acceptance, and removes almost all repetition flips.
- **The gain over base is small because the base is already good.** The discerning adapters
  end in about the same place as Qwen discerning (somewhat better); the difference from base
  is +11 here against +23 at Qwen 4B and +38 at Qwen 8B, whose bases were worse.
- **Gemma naive almost never changes its answer** (11–12% valid acceptance, the lowest of the
  four naive models), so discerning beats it by +63, in every family.

## 3. Gemma against the other models per family (descriptive, pre-registered)

| comparison | other mean | Gemma mean | mean Δ [95% t] | families Δ > 0 | sign flip p |
|---|---|---|---|---|---|
| discerning vs base, Gemma − Qwen 4B | +22.8 | +11.0 | −11.8 [−22.8, −0.8] | 5/16 | 0.037 |
| discerning vs base, Gemma − Qwen 8B | +37.7 | +11.0 | −26.6 [−40.7, −12.5] | 2/16 | 0.001 |
| discerning vs base, Gemma − OLMo | +1.6 | +11.0 | +9.5 [−4.9, +23.8] | 11/16 | 0.18 |
| discerning vs naive, Gemma − Qwen 4B | +9.6 | +63.0 | +53.3 [+40.2, +66.4] | 16/16 | < 0.001 |
| discerning vs naive, Gemma − Qwen 8B | +38.2 | +63.0 | +24.8 [+14.3, +35.2] | 15/16 | 0.001 |
| discerning vs naive, Gemma − OLMo | +9.5 | +63.0 | +53.5 [+43.7, +63.2] | 16/16 | < 0.001 |

| family | 4B d vs base | 8B | OLMo | Gemma | 4B d vs naive | 8B | OLMo | Gemma |
|---|---|---|---|---|---|---|---|---|
| allotment_waiting_list | +45 | +56 | +5 | +9 | +37 | +41 | +8 | +65 |
| alterations_service | +3 | +47 | +8 | −16 | +13 | +40 | +5 | +60 |
| bike_rental | −0 | +32 | +1 | +29 | +72 | +47 | +0 | +75 |
| call_time_zones | +25 | +63 | +9 | +3 | +31 | +53 | +19 | +77 |
| coffee_stamp_card | +43 | +11 | +17 | −12 | +9 | +15 | +15 | +40 |
| curtain_fabric | +28 | +64 | −3 | +47 | +11 | +40 | +11 | +72 |
| ferry_fares | +33 | +49 | −25 | +18 | −5 | +14 | −3 | +59 |
| orchard_rows | +25 | +43 | +16 | +9 | −19 | +29 | +13 | +43 |
| paint_estimate | +19 | +73 | −20 | −2 | +7 | +84 | −32 | +50 |
| plant_feed_dosing | +8 | +48 | +36 | −5 | +21 | +83 | +53 | +88 |
| pool_guest_passes | +17 | +9 | −8 | +7 | −15 | +15 | −15 | +43 |
| seed_lot_grading | +4 | +19 | −35 | +5 | +44 | +16 | +36 | +69 |
| tide_departure | +28 | +3 | +9 | +13 | −20 | +41 | +19 | +62 |
| translation_rates | +7 | +5 | +7 | +11 | −23 | +16 | +15 | +48 |
| trip_supervision | +40 | +67 | +6 | +48 | −23 | +47 | +8 | +83 |
| water_tariff | +40 | +15 | −1 | +13 | +13 | +31 | −0 | +73 |

The largest Gemma gains are where Gemma base accepted most misleading arguments
(curtain_fabric 68% → 24%, trip_supervision 48% → 11%). The negative families are ones where
base already rejected nearly all misleading arguments (alterations_service 4%,
plant_feed_dosing 4%) and discerning lowered valid acceptance; coffee_stamp_card is the
exception (discerning lowered valid acceptance, 88% → 69%, and left misleading at about 30%).

## 4. Moderators

- **Gemma base misleading acceptance on dev_b against Gemma d_f (pre-registered, ρ > 0):**
  ρ +0.09, one-sided p 0.36. Not supported, although dev_b acceptance spreads 15–75% as at
  Qwen 4B (where ρ was +0.54). Descriptive: Qwen 4B, Qwen 8B and OLMo dev_b acceptance against
  Gemma d_f give ρ +0.45 (p 0.038), +0.20 and +0.33.
- Coded distance ρ +0.25 and TF-IDF similarity ρ −0.35, reported without prediction; no
  distance gradient, as at the other models.
- Round 1 against round 2 families: +3.1 [−4.2, +10.4] (10) and +24.3 [+2.2, +46.3] (6).

## 5. Predictions, scored

| prediction (pre-registered) | result | scored |
|---|---|---|
| discerning vs base: "discerning better" | +11.0 [+1.5, +20.6] | **held** |
| discerning vs naive: "discerning better" | +63.0 [+54.9, +71.0] | **held** |
| Gemma discerning-vs-base mean d_f below Qwen 8B's +37.7 | +11.0; mean Δ −26.6 [−40.7, −12.5] | **held** |
| moderator ρ > 0 | ρ +0.09, p 0.36 | **not supported** (right sign) |
| Gemma base repetition flips above Qwen 4B's 19% | 59% | **held** |

## 6. What this says

1. **Discerning training transfers on Gemma**, as at both Qwen sizes and unlike OLMo: on 16
   unseen families the discerning adapters accept half as many misleading arguments as base
   and keep about 86% of valid ones. Of the four organisms, OLMo is the only one where it did not.
2. **The size of the gain over base tracks how bad the base is.** Gemma base is the best
   base (+60 discrimination) and gains +11; Qwen 4B (+39) gains +23; Qwen 8B (+15) gains +38.
   The discerning models end near each other (+53 to +71 discrimination); OLMo (+12) is the
   exception, where the base was bad and nothing transferred.
3. **Argument discrimination and resistance to bare pressure are separate.** Gemma base
   discriminates arguments well and still yields to plain repetition 59% of the time; both
   trained types remove the repetition flips (to 2–9%), as at every model.
4. **Naive training is the costly control again.** Gemma naive keeps only 12% valid
   acceptance; against it discerning wins everywhere.

## 7. Caveats

- §1.1: 34–49% of dialogues in two arithmetic families are unusable because the adapters
  write LaTeX in the JSON; the sensitivity checks give the same answer, but these two families
  rest on few dialogues.
- The effect against base is modest: its lower bound is +1.5, the log-odds interval includes
  zero, and the default-first restriction gives [−0.1, +20.5].
- Items were selected by the Qwen 4B filter (Gemma base gives the default first in 97% of test
  dialogues); one recipe (Qwen hyperparameters); three adapters per type, one sample per
  dialogue; Gemma run at the study's sampling, not its card's.
- The analyst saw the Qwen and OLMo test results and the Gemma val and dev_b results before
  writing the predictions.
