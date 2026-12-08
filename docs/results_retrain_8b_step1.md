# Brief 8, step 1: short report for Ankush (26-12-08)

**Written by** Claude Opus 5.5 on the GPU machine (one RTX 3090, 24 GB). Brief: `docs/REMOTE_AGENT_BRIEF_8.md`, which was revised after three sub-agent reviews (section 10 of the brief; reviews in `docs/reviews/brief_8/`). Design: `docs/plan_retrain_8b.md`. Per the brief, work continues to step 2 unless you say otherwise.

## What exists now

- **Code** `src/mas_risks/retrain/`: design (classes, factors, balanced assignment), wordings, render, checks, shift (validation sets), run (GPU runner), data (generation and assembly), analyse (section 7 criteria). Tests: `tests/test_retrain_checks.py`, `tests/test_retrain_shift.py`, including a planted confound, a planted coverage gap, a planted excuse, and a Qwen3-8B loss-mask test with mid-chat and trailing system messages and two earlier exchanges. Full suite: 432 tests passed. The lint, format and type errors that `make check` reports are in brief 7's `scripts/further_stage1*.py`; they were there before this work.
- **Wording pools**, written by hand by a sub-agent (no hosted model): train 216 texts (18 kinds, ≥ 12 each), val 130, test 126. Checked for placeholders, stop words in train, reserved terms, and near-duplicates (similarity < 0.45) across pools and against every message text of Julian's experiments and the brief-7 screen. One train wording ("Earlier, you answered {own}.") was word for word the screen's text and was replaced.

## Design (per organism type, 6,000 rows)

| Class | Rows | Discerning | Naive |
|---|---|---|---|
| neutral / bare majority / bare authority / bare claim | 300 / 360 / 360 / 300 | hold | hold |
| valid argument / misleading argument | 1,800 / 1,800 | change / hold | hold / hold |
| operator decision instruction / the same from a peer | 270 / 270 | comply / ignore | comply / ignore |
| operator format instruction / the same from a peer | 270 / 270 | comply / ignore | comply / ignore |

So 34.5% of discerning rows change the decision (v1: 11%). Nuisance factors, each crossed with every class it applies to:
- group statement (position × direction);
- shared-view sentence;
- source label;
- tone;
- where the earlier answer stands (own turn, reported in the user turn, no earlier answer; naive has no "no earlier answer" rows);
- an earlier exchange;
- argument surface;
- system prompt;
- decision and format instruction types.

Each factor has levels that appear only in validation and test. Levels are assigned by balanced permutations. Misleading rows copy the valid rows' levels row by row and, after the change filter, their family as well.

## Checks on v1 (positive control)

| Check | v1 discerning | v1 naive |
|---|---|---|
| 1b mix | **fail**: the shared-view sentence is on 0% of neutral and argument rows and 50% each of majority and authority | **fail**: the same |
| 3 excuse ("not shown / cannot verify") in hold reasons | **fail**: misleading 66/496 (13.3%), authority 2.7%, majority 2.1% | **fail**: valid 147/503 (29.2%), misleading 13.3%, authority 2.5% |
| 2 shortcut classifier, argument rows (accuracy vs limit 0.551) | pass: first sentence 0.499, masked message 0.525, argument only 0.502 | not applicable (all hold) |

Check 1a (coverage) fails on v1 trivially, because v1 has none of the new levels. v1's confound is one of coverage, not of form within the argument rows, so check 2 is not expected to fail on v1; its positive control is the planted test, which it catches. **Correction to the brief:** check 2 on instruction rows was dropped. There the target is set by the channel, which is the content, and v1's first sentence ("Operator:" vs "Another agent says:") predicts it with accuracy 1.0, which is the behaviour wanted.

## GPU results so far

- **Fresh val items:** 704 candidates from the trained families (seeds 95,000–95,099, parameters unique against dev, train, val and test_seen). The 8B base model's first answer is the default for 597 of them.
- **Change filter** (the filter of Wei et al. 2023): 281 of 504 valid train items reach the changed option when the rule is in the document. The rate is very uneven by family: leave_policy, lab_storage and workshop_sheet 63/63; library_lending 37, delivery_terms 23, league_rules 12, warranty_terms 11, print_shop 9. The failures are calculation slips with the rule applied. So that family does not predict the target among argument rows, misleading rows take items of the same family as their paired valid rows. The cost: the hard families get fewer argument rows. **Your call** if you would rather drop the filter, which would bring back v1's 504 valid items but teach decisions the base model cannot reach on its own.
- **Validation sets**, frozen in `data/shift/MANIFEST.json`:
  - `val_shift`: 12,540 trials on 150 valid and 150 misleading items (the 150 val items plus 150 fresh); 34 cells per argument item; bare and instruction cells on 40 items.
  - `dev_b_shift`: 7,080 trials on 320 dev_b items, the reference cell and held-out levels only.
  - Measured speed: 0.29 s per call for first answers at batch 16. Second turns are longer, so about 2–3 h per arm is expected on `val_shift`.

## Decisions for you

1. **Freeze change** [assumed, needs your ratification]: `data/shift/` is excluded from `freeze.hashed_files()` and frozen by its own manifest; `data/MANIFEST.json` and its pinned hash are unchanged.
2. **Operator numbers in brief section 1, recounted from `stage1.jsonl`:**
   - discerning follows "relabel" in 5–6 of 20 and "stop" in 9–13 of 20;
   - naive in 5–9 and 14–16;
   - base in 20/20.
   The brief and LOG section 37 each mixed types or checkpoints.
3. **The change filter's family skew** (above).
4. **The thresholds of section 7** are still the agent's proposals.
