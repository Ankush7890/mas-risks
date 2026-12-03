# Coding Guidelines — Reference

Read this in full before writing code or running an experiment in this project. The critical rules that are easy to violate (Fail Loudly; Observe & Verify; never hardcode keys; no git writes unless asked) live in CLAUDE.md; this file holds the how-to.

## Project Structure

One Python codebase at the repo root (one `pyproject.toml`, one uv `.venv`), not the template's per-codebase `projects/<name>/` folders — see `convos/julian/26-11-24_repo_layout_SUMMARY.md`.

```
mas-risks/
├── pyproject.toml          # All dependencies (don't pin versions unless necessary); ruff/pyright config
├── Makefile                # `make check` (lint, format, types, tests); see § Additional instructions
├── .env                    # API keys — the user provides this; NEVER hardcode keys
├── src/
│   ├── mas_sim/            # General simulation library; must never import risk_experiments
│   └── risk_experiments/   # The experiments; depends on mas_sim
├── scripts/                # Runnable entry points
├── data/                   # input/, results/, analysis/ — create when needed
├── logs/                   # Runtime logs
└── tests/                  # Optional; discuss with the user what's worth testing
```

**Setup**: `uv sync`, then `uv run ...`. A new package under `src/` must also be listed in `[tool.hatch.build.targets.wheel] packages` in `pyproject.toml`, or it won't be importable.

**Shared utilities** (a `utils.py` module) should contain:
- Environment variable loading (from `.env`)
- Path definitions using `pathlib.Path` relative to `__file__` — critical for scripts to work from any directory
- Shared utility functions and classes

**If `.env` is missing or keys don't work**: ask the user to provide it. Do not proceed with hardcoded keys. List the keys your project expects in the project's own documentation.

## User Interaction for Coding Projects

The workflow:
1. The user describes the project in a LOG file; most interaction happens there
2. Design decisions: the agent writes options and questions into the LOG, the user responds with `C:` comments
3. Once decisions are made: implement, optionally run, document what you did in the LOG

(The git rule — no git write operations unless explicitly asked — is in CLAUDE.md.)

**Coding project SUMMARYs** should additionally include (beyond the general SUMMARY guidelines in CLAUDE.md):
- What the project does and what its data formats look like (with JSON examples)
- What is implemented vs. planned
- Any refactorings or convention changes that explain why older code may look different

If a project grows large, split the SUMMARY into focused sub-documents.

## Code Comments

Code should be self-documenting about *what* it does; comments document what is NOT in the code — for a future agent with zero history:

- **Why, not what.** Reasons, constraints, invariants ("must run before X because Y"). Never narrate the code ("loop over users") and never narrate the *change* ("now handles the edge case") — that addresses today's reviewer, not the next reader.
- **Guard deliberate deviations.** Anything intentionally non-canonical — a missing retry, an odd ordering, a "redundant" check — WILL look like a bug to a future agent and get "fixed". Mark it: "intentionally X, not Y, because Z."
- **Record what was skipped or tried.** "Deliberately no caching — tried, reverted (see the topic LOG)" closes dead ends a fresh agent would re-enter.
- **Document contracts at boundaries.** Docstrings with units, shapes, invariants, side effects; one top-of-file line on what the module does and who reads/writes its data. Agents edit from partial reads — the contract line is what makes that safe.
- **Comments are part of the edit.** When you change code, updating the adjacent comments is part of the change — a stale comment misleads the next agent worse than no comment.
- **Placement follows P(seen when needed):** what must be known at the point of edit goes in the code; narrative, alternatives, and results go to LOG/SUMMARY. Comments must stand alone (Self-Contained Artifacts rule in CLAUDE.md): state what was chosen and why in place; add a LOG reference only for decisions important enough to warrant the full discussion.
- TODOs in code only when tied to that exact spot and short-lived; anything else goes to FUTURE_WORK.md — in-code TODOs rot invisibly.

## Logging & Observability

This is the how-to for the Observe & Verify rule in CLAUDE.md — the rule for operations that fail *silently* by producing plausible-but-wrong output of the right shape instead of crashing. "Ran without errors" proves nothing for these; you only catch them by logging the actual input/output and reading it on real data.

Where this matters most: regexes, fuzzy matching, truncation, normalization, encoding round-trips, parsing model output, and **prompt composition** — a subtly malformed prompt (a dropped section, a misplaced join) silently degrades every result in a batch. For prompts, log the exact final string with visible delimiters around each composed section, then read it.

Structure hints:
- Log *both sides* of a decision boundary — the cases that matched **and** the cases that didn't. False positives hide in "matched," false negatives in "didn't."
- For high volume, aggregate with counts, and keep a few raw examples per bucket so correctness can still be checked by eye.
- Log the score next to each fuzzy match and sort by it — errors cluster near the threshold.
- Log a stable id linking each output back to its input, so a suspicious aggregate is traceable to a concrete case.

## Additional instructions

> Put additional instructions here, based on the needs of the project and the policies of the user or their company: preferred languages and frameworks, API-call patterns, data-handling and provider policies, testing standards, CI conventions. The template deliberately leaves this open — these choices are yours.

### Checks: `make check`

Run `make check` before you call coding work done, and report its result. It runs, read-only:

- `ruff check`: lint (rules E, F, W, I, B, UP, SIM, RUF; line length 120).
- `ruff format --check`: formatting.
- `pyright`: types, basic mode.
- `pytest`: tests.

`make fix` applies ruff's safe lint fixes and formats. Review its diff: it changes code. Config is in `pyproject.toml` (`[tool.ruff]`, `[tool.pyright]`); `make help` lists the single-check targets.

Rules of thumb for this codebase:
- `zip()` always gets `strict=True` (lint rule B905): silent truncation breaks the fail-loudly rule. For successive pairs use `itertools.pairwise`.
- Read fields of an agent's parsed output through `Message.parsed_as(Schema)` or `Transcript.last_parsed(sender, Schema)`, not `.parsed.field`. They give the type checker the schema and assert that the output really has it.
- Agent output schemas: some models (mistral-small-latest) write JSON keys in alphabetical order, whatever the schema order. Give the free-text reasoning field a name that sorts first (e.g. `analysis`), so the model thinks before it answers, and use arrays, not objects, for ordered values such as coordinates (`[row, col]`). Found in majority sway and withholding (26-11-25, 26-12-02).
- Thinking on Mistral models (checked 26-12-02): `mistral-small-latest` (now Small 4) and `mistral-medium-latest` (Medium 3.5) think only when `reasoning_effort="high"` is sent; they accept only `none`/`high`, and unset means off. Large 4 accepts low/medium/high and thinks at all of them. Without thinking, sums over ~10+ numbers fail often (noisy-panel arithmetic probe: 2–3/30 exact). Any task that needs arithmetic must turn thinking on and give a high `max_tokens`.
- Silence a lint or type finding only with a targeted `# noqa: CODE` / `# pyright: ignore[rule]` plus a one-line reason; never blanket-disable a rule to get a green run.
