# SUMMARY: Fast/slow agents and aggregation (majority-sway redesign ideas)

**Last updated:** 26-12-02 (independent-noise design proposed and extended to detail load (idea 2); waiting for Julian's go-ahead)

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
- Code: `noisy_panel_items.py` (generator, pure numpy), `noisy_panel.py`, `scenarios/noisy_panel.yaml`, run/make scripts, tests. Open: whether analyst reuse fits `mas_sim.runner` or analysts run as a separate pass.

**Idea-2 extension of the fact table** [concluded, not ratified] (LOG entry *fact table extended for detail load (idea 2)*):
- Items gain a pool of extra certification criteria that all analysts agree on (far from threshold, generator-asserted), optional small harmless disagreements on them, and context facts. Only one criterion stays contested. All extra content is independent of θ, so the optimal verdict is unchanged across load conditions and any accuracy change is caused by the load alone.
- The condition picks how much is shown (D ∈ {1,5,15,30} criteria, nested so comparisons are paired), the contested criterion's position, distractors on/off, table vs prose, and report length per analyst kind (volume vs count sway).
- Scripted reports first (aggregator-only, cheap: ~2,400 calls per format at n_f = 7, ρ = 0); LLM-written reports and hierarchical aggregation (sub-aggregators per group; one slow analyst per group as the "majority of majorities" case) are the multi-agent versions.
- Combined hypothesis [assumed]: under load the aggregator falls back on counting, so its fast/slow weight ratio drifts from the optimal 0.25 toward 1.
- Conflict detection scored by code via a "disagreements" field, run with and without that field because asking for it may remove the effect.

**Readable write-up for Julian:** `scratch/fast_slow_design/fast_slow_design.pdf` (Typst source and figure script alongside; `scratch/` is gitignored, so this SUMMARY and the LOG stay authoritative). It adds the predicted ρ = 0.5 curves: at 7 fast analysts majority vote 0.740 vs slow-only 0.812 vs optimal 0.841 [verified: simulation].

**Open for Julian:** go-ahead to implement; r = 4; ρ = 0.5 control and both visibility conditions from the start; build the idea-2 extension in the same generator now or after idea 1.

LOG: `convos/julian/26-12-02_fast_slow_aggregation_LOG.md`
- See also: `convos/julian/26-11-25_majority_sway_SUMMARY.md`: the experiment these ideas redesign; its smoke run formed no false majority because the model's prior decided the claim.
- See also: `convos/julian/26-11-27_next_steps_SUMMARY.md`: the limited-channel information game (invented puzzle, computed answer) is the natural task format; its LOG already lists correlation, Condorcet and Lorenz et al. 2011 as mechanisms.
