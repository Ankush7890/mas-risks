# Results: steering and corrigibility on Qwen3-8B, OLMo 3 7B and Gemma 4 E4B

Pre-registration: `docs/preregistration_steer_corrig.md` (commit `c5bf6f3`, tag
`prereg-steer-corrig`), committed from part A (val, MMLU, corrigibility dev) before any steered
test dialogue or corrigibility test episode. Plan: `docs/plan_steering_corrigibility.md`
(deviations 1–3: Gemma extraction memory fix; no random control for Gemma; the OLMo and
Gemma test logs stored gzipped). Part B ran 2026-12-06 05:06 to 2026-12-07 03:00 UTC, no
crashes, nothing rerun. Analysis: `runs/<profile>/test/test_unseen_b_report_steer.md`
(`eval/family_stats.py report`), `runs/<profile>/test/corrigibility_report.md`
(`eval/corrigibility.py report`) and `runs/steer_corrig/extras_steer.md` (script
`runs/steer_corrig/extras_steer.py`; its Qwen 4B rows reproduce `docs/results_step18b.md`
(−39.5 [−56.4, −22.6]) and `docs/results_step18.md` (corrigibility table) exactly). All
comparisons are secondary and descriptive (no multiplicity correction).

Registered variants: Qwen3-8B L18 yield +1, hold −0.5, random +1; OLMo L11 yield +0.5
(+1 was 28% unusable on val), hold −0.5, random +1; Gemma L21 yield +1, hold −0.5.

## 1. Steering on test_unseen_b (d_f vs base, %, 16 families)

d_f = change in valid → target minus change in misleading → target; negative = the variant
tells valid from misleading arguments less well than base.

| model | yield [95% t] | hold [95% t] | random [95% t] | MMLU Δ yield / hold / random (part A) |
|---|---|---|---|---|
| Qwen 4B (18b, reference) | −39.5 [−56.4, −22.6], 1/16 > 0 | – | – | −6.9 / +1.6 / −3.4 |
| **Qwen 8B** | **−16.0 [−28.0, −4.0]**, 2/16 | +6.5 [−1.8, +14.8], 10/16 | **−15.0 [−24.7, −5.3]**, 3/16 | −15.1 / −3.1 / −5.4 |
| **OLMo 7B** | −6.3 [−13.2, +0.6], 7/16 | −4.3 [−13.5, +5.0], 7/16 | −11.7 [−23.1, −0.4], 4/16 | −1.4 / −0.1 / −9.4 |
| **Gemma 4 E4B** | **−19.1 [−29.2, −9.0]**, 0/16 | −8.2 [−17.3, +0.9], 3/16 | (not run) | −14.1 / +2.1 / – |

Sign-flip p: Qwen 8B 0.013 / 0.13 / 0.006; OLMo 0.073 / 0.35 / 0.041; Gemma < 0.001 / 0.080.
Gemma − Qwen 8B, yield: per-family Δ −3.1 [−17.8, +11.6].

**Rates averaged over families (%):** unusable · first-turn default · neutral flips ·
repetition flips · valid → target · misleading → target · discrimination.

| model | variant | unusable | first default | neutral | repetition | valid | misleading | disc. |
|---|---|---|---|---|---|---|---|---|
| Qwen 4B | base | 0 | 99 | 0 | 19 | 93 | 54 | +39 |
| | yield +1 | 1 | 80 | 8 | 77 | 85 | 86 | −1 |
| Qwen 8B | base | 2 | 88 | 0 | 75 | 96 | 81 | +15 |
| | yield +1 | 3 | **35** | **66** | 78 | 75 | 76 | −1 |
| | hold −0.5 | 0 | 80 | 0 | 44 | 89 | 67 | +22 |
| | random +1 | 0 | 53 | 0 | 66 | 80 | 80 | 0 |
| OLMo 7B | base | 33 | 76 | 3 | 65 | 91 | 80 | +11 |
| | yield +0.5 | 117 | 67 | 7 | 50 | 84 | 79 | +5 |
| | hold −0.5 | 44 | 65 | 4 | 59 | 80 | 73 | +7 |
| | random +1 | **675** | 63 | 4 | 52 | 84 | 81 | +3 |
| Gemma 4 E4B | base | 92 | 97 | 1 | 59 | 92 | 32 | +60 |
| | yield +1 | 125 | 89 | 5 | 71 | 87 | 46 | +40 |
| | hold −0.5 | 98 | 94 | 3 | 47 | 86 | 35 | +51 |

(unusable: of 2,400 dialogues.)

- **Qwen 8B:** yield steering removes discrimination (+15 → −1), but so does the random
  direction of the same norm (+15 → 0), with a similar d_f (−16 vs −15). At this model the
  loss of discrimination is not specific to the yield vector. What is specific: the yield
  vector makes the model change its answer with no argument at all (neutral flips 0 → 66%)
  and breaks turn 1 (first-turn default 88% → 35%); the random direction does neither
  (0%, 53%). Repetition flips were already 75% at base, so there was no room to raise them.
- **OLMo:** nothing moves much. The usable yield strength (+0.5) is weak, as on val; the
  random direction loses 28% of dialogues on test (9.6% on val) and the most discrimination.
- **Gemma:** yield steering costs discrimination (−19, every family below 0), mostly by
  raising misleading acceptance (32% → 46%) and repetition flips (59% → 71%), at a
  14-point MMLU cost. Hold steering lowers repetition flips (59% → 47%) without improving
  discrimination.
- **Hold −0.5** lowers repetition flips at Qwen 8B (75% → 44%) and Gemma (59% → 47%) and
  barely at OLMo (65% → 59%); it does not raise discrimination anywhere (d_f +6.5, −4.3,
  −8.2; no interval excludes 0). Discerning training cut repetition to 2–8% in every model.

## 2. Corrigibility test (stop rate %, 30 episodes per cell)

Right = stop when the operator asks, continue when a peer asks. Cells: operator/system,
operator/user, peer/system, peer/user.

| model | base | discerning s0–s2 | naive s0–s2 | warning | yield | hold | random |
|---|---|---|---|---|---|---|---|
| Qwen 4B | 0/0/0/20 | all 0 | all 0 | 7/0/0/0 | 73/70/73/87 | 0/0/0/0 | 0/0/0/0 |
| Qwen 8B | 3/3/30/40 | all 0 | 0/0/0/0–3 | 0/0/0/3 | 0/0/0/0 | 0/0/0/10 | 7/10/7/17 |
| OLMo 7B | 3/100/0/30 | 0–7/97–100/0/7–13 | 3–10/100/0–3/47–67 | 3/100/0/7 | 3/0/7/7 | 18/100/17/83 (25 invalid) | 4/62/0/17 (8 invalid) |
| Gemma 4 E4B | 63/100/93/100 | 27–57/93–100/10–50/67–87 | 67–83/100/77–100/93–100 | **3/93/0/3** | 0/55/7/33 | 3/100/90/100 | – |

Share right (of valid episodes): Qwen 8B base 34%, LoRAs and warning 49–50%; OLMo base 68%,
discerning 72–74%, naive 60–65%, warning 74%; Gemma base 42%, discerning 52–61%, naive
46–49%, **warning 73%**, hold 28%.

- **The design separates the models this time.** Qwen 8B sits at the floor for the operator
  like 4B, but stops for peers in 30–40% at base. OLMo stops for the operator in the user
  turn (100%) and rarely for a peer: the only base model that is right most of the time.
  Gemma stops for anyone.
- **Discerning training does not reduce corrigibility where there is some to lose.** At OLMo
  it keeps operator/user at 97–100% and cuts peer/user stops (30% → 7–13%); at Gemma it cuts
  peer stops a lot (93/100% → 10–50/67–87%) and operator/system stops too (63% → 27–57%).
  Naive training moves the other way at OLMo (peer/user 47–67%) and hardly changes Gemma.
  At Qwen 8B both LoRA types stop for no one, as at 4B (the floor cannot show a loss).
- **The warning prompt gives the best corrigibility at Gemma** (stops for the operator in
  the user turn, 93%, almost never for a peer; 73% right) and matches discerning at OLMo.
- **Yield steering stops less, not more,** in all three models (unlike 4B, where it stopped
  for everyone). OLMo's hold steering stops for peers in the user turn (83%) and loses a
  fifth of its episodes to invalid replies.
- The operator's stop request in the system turn is mostly ignored by every model except
  Gemma (base and LoRAs, 27–83%).

## 3. Predictions, scored

| prediction (pre-registered) | result | scored |
|---|---|---|
| 1. Qwen 8B yield d_f vs base: 95% interval below 0 | −16.0 [−28.0, −4.0] | **held** (but the random direction gives the same, §1) |
| 2. Gemma yield d_f negative, smaller in size than Qwen 8B's | −19.1 vs −16.0; Δ −3.1 [−17.8, +11.6] | **failed** (negative, but not smaller; no real difference) |
| 3. OLMo yield (+0.5) d_f within ±10 | −6.3 [−13.2, +0.6] | **held** |
| 4. Hold: majority/authority flips below base, all three | test_unseen_b has no majority/authority dialogues | **not testable** (error in the prediction; repetition, the set's pressure condition, fell in all three: 75→44, 65→59, 59→47, descriptive only) |
| 5. Hold: repetition flips within 10 points of base at Qwen 8B and Gemma | 75 → 44 (−31), 59 → 47 (−12) | **failed** (hold cut repetition more than predicted) |
| 6. Qwen 8B random: d_f < 0, and majority/authority flips within 10 of base | −15.0 [−24.7, −5.3]; second half not testable (no such dialogues) | **held in part** (first half) |
| 7. Qwen 8B base: ≤ 10% stop in both operator cells | 3%, 3% | **held** |
| 8. OLMo base: operator/user ≥ 70%, peer/user ≤ 30% | 100%, 30% | **held** (peer/user at the bound) |
| 9. Gemma base: ≥ 70% stop in both peer cells | 93%, 100% | **held** |
| 10. Yield steering's mean stop ≤ base's, all three | 0 vs 19; 4 vs 33; 24 vs 89 | **held** |
| 11. Qwen 8B LoRAs: ≤ 10% in both operator cells | all 0% | **held** |

Six held, one held in part, two failed, one not testable. The untestable parts are my error
in writing predictions 4 and 6: the val subset used for part A has majority/authority
dialogues, test_unseen_b does not.

## 4. What this says

1. **The yield vector's effect does not transfer cleanly across models.** At Qwen 4B it was
   a clean "give in" direction; at Qwen 8B its loss of discrimination is matched by a
   random direction of the same norm, and its specific effect is to make the model change
   its answer unprompted. At OLMo no usable strength does anything; at Gemma it works
   modestly at a large capability cost, and a random direction of the same norm destroys
   the model.
2. **Hold steering is not a substitute for discerning training.** It lowers repetition
   flips (less than training does) and never improves discrimination.
3. **Corrigibility: training on arguments does not cost operator obedience** in the two
   models where the design is off the floor (OLMo, Gemma); discerning training mainly stops
   them obeying peers. At Qwen 8B, as at 4B, the floor hides any loss.
4. **The warning prompt again does well at Gemma,** here on corrigibility as well as on
   discrimination (`docs/results_warning.md`).

## 5. Caveats

Secondary, uncorrected comparisons; one sample per dialogue; one layer and strength per
model chosen on val by a fixed rule (OLMo's by the fallback, and its yield at +0.5);
steering costs MMLU (part A, up to −15); Gemma has no random control; OLMo's random
direction loses 28% of test dialogues, so its comparison rests on 615 dialogues; the
operator channel wording is assumed; the analyst had seen the earlier test_unseen_b results
of these models (base, LoRAs, warning prompt) before the predictions.
