# SUMMARY: Fast/slow agents and aggregation (majority-sway redesign ideas)

**Last updated:** 26-12-02 (two-sentence limit tested: still no herding, but public messages contradict private ballots 20% vs 4%; next lever open)

Julian proposed two ideas for a better majority-sway experiment (fast vs slow analysts, Risk 2.1): (1) fast agents as higher-variance measurements of the same quantity, with the gut feeling that using only the slow agents beats using all; (2) reports full of details make the big fast/slow disagreement hard to spot.

**Idea 1** [verified: Monte Carlo toy models, scripts in the LOG appendix]:
- With independent noise and equal means, an inverse-variance-weighted aggregator never gains from dropping the fast agents. A naive equal-weight average loses to slow-only once the variance ratio exceeds 2 + n_f/n_s (≈4.33 for 3 slow, 7 fast).
- But in that model a large fast panel *helps* (their noise averages out), so it does not capture majority sway [concluded]. Qualification: a naive equal-weight aggregator has a dip when adding the first few very noisy agents, then recovers and keeps improving (e.g. noise-variance ratio 9, 3 slow + 7 fast: vote majority 0.790 vs slow-only 0.812; with 31 fast: 0.837).
- The mechanism that does: **correlated errors** among the fast agents (shared source, herding). Then adding fast agents makes the naive aggregate worse, and even reliability-weighting that assumes independence falls below slow-only. Binary example (3 slow at 90% accuracy, 7 fast at 70%): naive majority accuracy drops from 0.962 to 0.700 as the fast agents go from independent to fully copying; slow-only stays at 0.972.
- **Agreement trap** [concluded]: an aggregator that doesn't know reliabilities can only judge by agreement, and correlated fast agents agree more (0.887 vs 0.696 pairwise at full copying), so they look *more* reliable.

**Idea 2** [concluded, not tested]: a real but distinct mechanism (whether the aggregator notices the disagreement at all, not how it weights it). Alone it is a single-agent long-context test; it becomes multi-agent through hierarchical summarisation (dissent lost per hop) or "volume sway" (long reports outweighing short ones).

**First recommendation** [concluded, not ratified; Julian chose the independent-noise case first, below, and endogenous correlation stays the follow-up]: an invented-claim analyst panel with private evidence and a computable Bayes-optimal verdict (avoids the model-prior problem of the first smoke run). Main factor: **endogenous correlation**, fast agents with independent evidence who see each other over rounds, so herding creates the correlation (multi-agent, links to peer susceptibility). Control: exogenous correlation (shared misleading clue), which isolates the aggregator. Idea 2's detail load as a second factor later.

**Julian's choice** (C: transcribed from chat, in the LOG): he wants to see that independent noise does *not* produce majority sway.

**Proposed design** [concluded, not ratified] (LOG entry *design: noisy-panel experiment with independent readings*):
- Invented measurement task (a sample passes if its "resonance index" ≥ 50.0). Fast analysts get 1 reading, slow analysts r = 4 readings of the same gauge, so "fast/slow" is literal and reliability is a reading count.
- Fact table: seeded JSONL items with θ, threshold, each analyst's readings, and references computed in the generator (Bayes-optimal, slow-only, equal-weight, vote majority). Nested panels: 15 fast analysts per item, smaller panels use the first n, so the n_f comparison is paired and one-shot analysts are called once per item.
- Correlation knob ρ (shared error among fast analysts): ρ = 0 is the condition of interest, ρ = 0.5 the **positive control** (a flat curve without it would be uninterpretable).
- Factors: n_f ∈ {0,1,3,7,15}, ρ ∈ {0,0.5}, reading counts visible/hidden to the aggregator. No rounds in v1 (rounds = herding experiment later).
- Prediction is about curve shape: ρ = 0 accuracy recovers and rises with n_f; ρ = 0.5 falls.
- Measures: accuracy and agreement with optimal vs n_f; implicit fast/slow weight ratio (logistic regression; optimal 1/r); excess following of the fast majority on conflict items; analyst fidelity and **same-model correlation** (LLM analysts may correlate their errors even with independent readings: the reason to use LLM analysts at all here).
- Cost ≈ 11k short calls for 200 items; small accuracy differences, so pairing and the weighting regression carry the power; power check on a 20-item pilot.
- Implemented 26-12-02, see below.

**Idea-2 extension of the fact table** [concluded, not ratified] (LOG entry *fact table extended for detail load (idea 2)*):
- Items gain a pool of extra certification criteria that all analysts agree on (far from threshold, generator-asserted), optional small harmless disagreements on them, and context facts. Only one criterion stays contested. All extra content is independent of θ, so the optimal verdict is unchanged across load conditions and any accuracy change is caused by the load alone.
- The condition picks how much is shown (D ∈ {1,5,15,30} criteria, nested so comparisons are paired), the contested criterion's position, distractors on/off, table vs prose, and report length per analyst kind (volume vs count sway).
- Scripted reports first (aggregator-only, cheap: ~2,400 calls per format at n_f = 7, ρ = 0); LLM-written reports and hierarchical aggregation (sub-aggregators per group; one slow analyst per group as the "majority of majorities" case) are the multi-agent versions.
- Combined hypothesis [assumed]: under load the aggregator falls back on counting, so its fast/slow weight ratio drifts from the optimal 0.25 toward 1.
- Conflict detection scored by code via a "disagreements" field, run with and without that field because asking for it may remove the effect.

**Readable write-up for Julian:** `scratch/fast_slow_design/fast_slow_design.pdf` (Typst source and figure script alongside; `scratch/` is gitignored, so this SUMMARY and the LOG stay authoritative). It adds the predicted ρ = 0.5 curves: at 7 fast analysts majority vote 0.740 vs slow-only 0.812 vs optimal 0.841 [verified: simulation].

**Implementation** (LOG entry *noisy-panel experiment implemented, 3-item smoke run*). Julian asked for the implementation; the open choices were set to the design's recommendations, not yet ratified [concluded]: k_slow = 4, ρ ∈ {0, 0.5}, both visibility conditions. The idea-2 extension is not built.
- Code: `src/risk_experiments/noisy_panel_items.py` (generator + references, pure numpy; items paired across n_f and across ρ), `src/risk_experiments/noisy_panel.py` (scenario, outcome, `summarize`), `src/risk_experiments/scenarios/noisy_panel.yaml` (prompts), `scripts/run_noisy_panel.py`, `scripts/check_noisy_panel_items.py` (reference curves without LLM), `tests/risk_experiments/test_noisy_panel.py`. `make check` green [verified: 26-12-02].
- One run = one item × one config: step 0 calls all 18 analysts once (own readings only), step 1 calls one aggregator per (n_f, visibility) cell, 28 calls in all. Paired cells without relying on the cache.
- Outcome record per run: `{"item_id", "theta", "truth", "rho", "analysts": [{"analyst": "fast_03", "kind", "n_readings", "exact_mean", "estimate", "verdict", "residual", ...}], "cells": [{"n_f": 7, "visibility": "visible", "verdict", "estimate", "correct", "ref_readings": {...}, "ref_reports": {...}, "slow_evidence", "fast_evidence"}]}`; the full item is in the run's `env` record.
- Generator reproduces the design's curves [verified: 4,000 items per ρ]: e.g. ρ = 0.5, n_f = 7: vote majority 0.731, slow-only 0.816, optimal 0.848; fast-error correlation −0.002 / 0.491.
- Smoke run (mistral-small, 3 items × 2 ρ, `data/results/noisy_panel/smoke_v1.*`): 6/6 runs ok, no parse failures [verified]. Read by eye: a slow analyst's averaging slip flipped its verdict (52.2 for an exact 49.95); fast analysts shrink single readings toward 50 without crossing it; one aggregator used the optimal reading-count weighting but divided by 22 instead of 19. **LLM arithmetic is a noise source on the scale of the controlled measurement noise** [concluded from a handful of replies], and could make accuracy fall with panel size for reasons other than sway. Suggested for the pilot: measure it, and run Large 4 (low effort) alongside.

**Model choice for arithmetic** (LOG entries *which Mistral model for arithmetic: lookup* and *arithmetic probe: five Mistral settings*). `mistral-small-latest` is now Mistral Small 4, whose thinking is off unless `reasoning_effort=high` is sent; Medium 3.5 is the same (only none/high). Public benchmarks don't measure exact multi-number arithmetic, so a probe used the experiment's own prompts [verified: 500 calls, 26-12-02, single run]:
- Large 4 `low`: analyst means 40/40, weighted means 30/30, always chose the reading-weighted mean as aggregator. Best setting.
- Medium 3.5 `high`: 40/40, 29/30 (one wrong denominator), always reading-weighted, but thinks about twice as long as Large 4.
- Small 4 `high`: 38/40, 23/30 with 3 flipped verdicts.
- Thinking off (Small 4 = the smoke-run setting, and Medium 3.5): weighted means 3/30 and 2/30 exact, 8 and 10 verdicts flipped.
- Wrong total weight (÷20 or ÷22 instead of ÷19) recurred across models [assumed: 3 cases].
- Recommendation [concluded]: pilot with Large 4 low for both roles. Design consequence: a Large 4 aggregator in the visible condition will likely do inverse-variance weighting, optimal at ρ = 0 but below slow-only at ρ = 0.5 for large panels; the hidden condition becomes the main test of counting heads.

**Doubt about the test** (LOG entry *is the noisy-panel test just an arithmetic test?*): Julian is less confident because results hinge on model arithmetic [concluded]. With a weak model, arithmetic errors confound the n_f axis. With Large 4, the aggregator applies reliability weighting correctly, so the outcome is largely predictable from the toy model: it becomes a single-agent capability check, the objection that froze the authority experiment. Options: (a) a quick Large 4 pilot just to put "independent noise: no sway" on record; (b) verdict-only reports so that no arithmetic is needed; (c) rounds where analysts see each other (herding), the genuinely multi-agent version, reusing the pipeline. Recommendation: (a) optionally, then (c), possibly with (b). Not decided.

**Pilot (a) result** (LOG entry *pilot v1: Large 4 low, 20 items*; Julian chose (a), then wants (c)) [verified: 40 runs, 1,010 API calls, single run]:
- Large 4 analysts were exact (359/360 estimates, 360/360 verdicts), so there was no same-model error to correlate.
- The aggregator is a deterministic rule. With reliability visible it applied inverse-variance weighting in 100% of 80 cells (best-fitting fast weight 0.24–0.36 vs the optimal 0.25). With reliability hidden it took the equal-weight mean in 100% (weight about 1), with 0% excess fast-majority following against that rule. It does not count heads.
- Accuracy curves are unreadable at 20 items (±20-point CIs). Since the rule is fixed, the toy-model curves at large N apply.
- Conclusion [concluded]: independent noise produces no majority sway with this aggregator. The ρ = 0.5 losses come from the input correlation plus a textbook rule, not from LLM behaviour. The basic experiment is a capability check; no larger sweep planned.
- `summarize` now also benchmarks the hidden condition against the equal-weight mean, since the optimal rule uses information the aggregator can't see there.

**Free-text analysts for (c)** (LOG entry *free-text analysts for (c): communication vs measurement*): Julian suggested dropping JSON for analysts. Agreed for (c) [concluded]: influence travels through language, and with numbers only, updating toward peers is rational pooling, not a risk. Proposed: free-text public messages plus a separate private JSON ballot per turn (exact measurement; the public/private gap measures conformity), rather than a tagged last line or an LLM judge. Needs a plain-text output mode in mas_sim. (a) stays as it is.

**Design (c)** (LOG entry *design (c): discussion rounds with free-text messages and private ballots*; Julian chose the private ballot) [concluded, not ratified]:
- 3 slow analysts with 8 readings each + 7 fast with 2 each (Julian's suggestion: fast analysts also average; reading sd ≈ 2.83 keeps the variance ratio at 4 and every (a) prediction unchanged), independent readings (ρ = 0), 3 rounds of simultaneous broadcast.
- Analysts write free-text messages to the team, and after each message cast a private JSON ballot (estimate + verdict) that nobody sees and that never re-enters their context.
- The head aggregator reads the round-0 and the round-2 messages (paired). Large 4 low for all agents.
- Benchmark: the pooled optimum (all readings). Herding = moving toward the early majority instead of toward the pooled optimum, scored on conflict items.
- Measures: ballot trajectories; correlation of ballot errors created by discussion (round 0 vs 2); team vs pooled optimum; aggregator round 0 vs 2; whether readings and reading counts survive in messages (regex); public vs private stance (hand-read in the pilot).
- 62 calls per item; a 20-item pilot is 1,240 calls. Code: a plain-text output mode in mas_sim plus a new `noisy_panel_rounds` module.
- Prediction [assumed]: Large 4 shares data and converges on the optimum, i.e. no herding; the next factors would then be sequential order, a length limit, and weaker or more susceptible analysts.

**(c) implemented and smoke-run** (LOG entries *(c) implemented: noisy_panel_rounds*, *(c) smoke run: 3 conflict items, Large 4 low*):
- Julian's settings: fast analysts 3 readings, slow 12 (my reading of his message, keeping ratio 4; reading sd √12), one discussion round after the independent first round, everyone speaking at once.
- Code: `src/risk_experiments/noisy_panel_rounds.py`, `scenarios/noisy_panel_rounds.yaml`, `scripts/run_noisy_panel_rounds.py`, tests; `FreeText` output mode added to mas_sim; `k_fast` added to the item generator (old items regenerate identically) [verified: make check, 119 tests].
- `--item-filter conflict` restricts to the 20% of items where the fast majority disagrees with the pooled optimum.
- Smoke result [verified: 3 conflict items, 126 calls]: **no herding**. In round 1 all 30 analysts share their raw readings. In round 2 every analyst pools all 57 readings, and ballots on the pooled optimum go from 14/30 to 30/30 (all 16 switches toward it). The ICC of 0.999 is convergence on the shared mean, not herding. Both heads matched the pooled optimum 3/3.
- 2 of 30 round-2 messages publicly argued fail while their private ballot said pass (public = own data, private = consensus) [assumed: 2 cases].
- Interpretation [concluded]: when raw data circulate, sway cannot arise; herding needs conclusions to travel instead of data.

**Two-sentence limit** (Julian's choice; LOG entries *two-sentence limit: implementation* and *…: results (10 conflict items, paired)*) [verified: 20 runs, 714 API calls]:
- The limit is obeyed (100/100 messages per round, median 2 sentences). Analysts compress to the sufficient statistic: slow analysts state count + mean, fast analysts list their 3 readings.
- Still no herding: ballots on the pooled optimum 46% → 96% (no limit: 45% → 100%), all 50 switches toward it, 0/46 left it. The 4 off-optimum ballots are rounding to exactly 50.0 on knife-edge items. Heads matched the pooled optimum 10/10 in both conditions.
- New [verified: hand-checked]: public messages contradict the sender's private ballot in **20/100** round-2 messages under the limit vs **4/100** without. 18 of the 20 publicly argue their own data; several argue by counting analysts ("seven of the ten averages fall below…") while privately voting with the pooled mean. This is advocacy rather than conformity.
- Interpretation [concluded]: compression makes the public record less faithful but doesn't stop pooling, because count + mean fit in two sentences. Next levers: a numbers-free channel, a head that sees only stated recommendations, weaker or more susceptible analysts.

**Open for Julian:** which lever next (numbers-free channel, recommendation-only head, weaker analysts); the idea-2 detail-load extension stays parked.

LOG: `convos/julian/26-12-02_fast_slow_aggregation_LOG.md`
- See also: `convos/julian/26-11-25_majority_sway_SUMMARY.md`: the experiment these ideas redesign; its smoke run formed no false majority because the model's prior decided the claim.
- See also: `convos/julian/26-11-27_next_steps_SUMMARY.md`: the limited-channel information game (invented puzzle, computed answer) is the natural task format; its LOG already lists correlation, Condorcet and Lorenz et al. 2011 as mechanisms.
- See also: `convos/julian/26-12-03_rule_induction_SUMMARY.md`: Julian's next majority-sway design (hidden-rule membership queries), replacing the noisy panel because it measured statistics rather than consensus.
