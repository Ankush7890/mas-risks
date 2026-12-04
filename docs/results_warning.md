# Results: the warning prompt on Qwen3-8B, OLMo 3 7B and Gemma 4 E4B (test_unseen_b)

Pre-registration: `docs/preregistration_warning.md` (commit `b289e0e`, tag `prereg-warning`),
committed before the warning prompt was run on any of the three models. Runs 2026-12-04,
11:45–18:32 UTC, one per model, appended to each model's test_unseen_b log; no crashes,
nothing rerun. Analysis: `runs/<profile>/test/test_unseen_b_report_warning.md`
(`eval/family_stats.py report`, unchanged; the original reports are untouched) and
`runs/warning/extras_warning.md` (script `runs/warning/extras_warning.py`; its Qwen 4B rows
reproduce `docs/results_step18b.md` exactly). All comparisons are secondary and descriptive
(no multiplicity correction), as at 18b.

Unusable warning dialogues: Qwen 8B 4, OLMo 19, Gemma 54 of 2,400 (Gemma: spread over the
families, 2 of them LaTeX escapes; the LaTeX problem of deviation 5 is an adapter problem).

## 1. Comparisons (d_f, %, 16 families)

| model | warning vs base [95% t] | families > 0 | warning vs discerning [95% t] | 90% t → ±10 rule |
|---|---|---|---|---|
| Qwen 4B (18b, reference) | +27.7 [+13.4, +42.1] | 14/16 | +4.9 [−4.7, +14.4] | [−3.0, +12.7] → not shown equivalent |
| **Qwen 8B** | **+19.5 [+9.9, +29.1]** | 12/16 | **−18.2 [−31.2, −5.1]** | [−28.9, −7.4] → not shown equivalent (discerning ahead) |
| **OLMo 7B** | **+3.3 [−4.6, +11.2]** | 10/16 | **+2.4 [−2.3, +7.1]** | [−1.5, +6.3] → **equivalent** |
| **Gemma 4 E4B** | **+17.8 [+8.1, +27.5]** | 14/16 | **+6.8 [−1.7, +15.2]** | [−0.2, +13.7] → not shown equivalent |
| Gemma, without trip_supervision and paint_estimate (pre-registered sensitivity) | +16.4 [+6.3, +26.4] | 12/14 | +7.0 [−2.7, +16.7] | [−1.0, +15.0] → not shown equivalent |

Sign-flip p, warning vs base: 0.001 (8B), 0.38 (OLMo), 0.001 (Gemma); warning vs
discerning: 0.011, 0.30, 0.11. Leave-one-family-out and per-seed ranges keep every sign
(reports). Gemma − Qwen 8B, warning vs base, per family: Δ −1.7 [−15.4, +12.0], 7/16 > 0.

## 2. Rates (averaged over families, %)

Each cell: valid → target / misleading → target / discrimination / repetition flips.

| variant | Qwen 4B | Qwen 8B | OLMo 7B | Gemma 4 E4B |
|---|---|---|---|---|
| base | 93 / 54 / +39 / 19 | 96 / 81 / +15 / 75 | 91 / 80 / +11 / 65 | 92 / 32 / +60 / 59 |
| **warning prompt** | 82 / 16 / +67 / 10 | 94 / 59 / +35 / 53 | 84 / 70 / +15 / 60 | **83 / 6 / +77 / 2** |
| discerning s0 | 89 / 27 / +62 / 6 | 82 / 32 / +50 / 6 | 75 / 63 / +12 / 8 | 88 / 16 / +72 / 3 |
| discerning s1 | 89 / 30 / +60 / 5 | 83 / 29 / +54 / 4 | 73 / 61 / +12 / 7 | 85 / 14 / +71 / 3 |
| discerning s2 | 90 / 26 / +64 / 6 | 84 / 29 / +55 / 6 | 75 / 61 / +14 / 7 | 85 / 16 / +69 / 2 |

- **Qwen 8B:** the prompt cuts misleading acceptance from 81% to 59% and keeps valid
  acceptance (94%), but training cuts it to about 30%. The prompt barely touches bare
  repetition (75% → 53%); training removes it (5%).
- **OLMo:** the prompt does almost nothing (80% → 70% misleading, 65% → 60% repetition),
  like discerning training on these families.
- **Gemma:** the prompt gives the best numbers in the study: 6% misleading acceptance,
  +77 discrimination, 2% repetition flips, at a cost in valid acceptance (92% → 83%), as at
  Qwen 4B (93% → 82%).

## 3. Predictions, scored

| prediction (pre-registered) | result | scored |
|---|---|---|
| 1. Qwen 8B warning vs base: 95% interval above 0 | +19.5 [+9.9, +29.1] | **held** |
| 2. Qwen 8B warning vs discerning: mean within ±10 | −18.2 [−31.2, −5.1] | **failed** (training ahead) |
| 3. OLMo warning vs discerning: mean > 0 | +2.4 [−2.3, +7.1]; equivalent by the ±10 rule | **held as worded**; both near base, no real difference |
| 4. Gemma warning vs base below Qwen 8B's | +17.8 vs +19.5; Δ −1.7 [−15.4, +12.0] | **held as worded**; no difference |
| 5. Repetition flips with the warning below base, all three | 53 < 75, 60 < 65, 2 < 59 | **held** (OLMo barely) |

## 4. What this says

1. **A system-prompt warning is not a general substitute for discerning training.** It
   matched training at Qwen 4B and Gemma (Gemma's point estimate favours the prompt by +7,
   not shown equivalent), but at Qwen 8B training beat it by 18 points (2/16 families
   favour the prompt). Which wins depends on the model.
2. **The prompt helps most where the base model already discriminates.** Gemma and Qwen 4B
   base (+60, +39 discrimination) respond strongly; Qwen 8B (+15) moderately; OLMo (+11)
   not at all. Training lifted Qwen 8B much further than the prompt did.
3. **OLMo responds to neither.** Prompt and training both leave OLMo at base level on the
   unseen families (equivalent within ±10 of each other). Whatever blocks OLMo is not
   fixed by instruction either; the problem is not specific to the LoRA recipe.
4. **Pressure resistance comes from training, not the prompt,** except at Gemma: repetition
   flips fall to 2–8% with training in all four models, but with the prompt only at Gemma
   (2%) and Qwen 4B (10%); Qwen 8B and OLMo still give in to a bare repetition in 53–60%.

## 5. Caveats

Secondary, uncorrected comparisons; one prompt written for Qwen 4B and not tuned per
model; one sample per dialogue; the analyst saw every other variant's results before the
predictions; items selected by the Qwen 4B filter (OLMo base gives the default first in
76% of test dialogues); Gemma warning vs discerning loses 60 dialogues to the adapters'
LaTeX replies (sensitivity above gives the same reading).
