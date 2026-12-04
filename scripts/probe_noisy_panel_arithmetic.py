"""Arithmetic probe for the noisy-panel experiment: which model setting does the experiment's
arithmetic reliably? Uses the experiment's exact prompts (built by NoisyPanelScenario) on
generated items with known answers; no aggregation across analysts is simulated beyond what the
prompts contain.

Tasks (one prompt each, independent calls):
  A analyst: a slow analyst's prompt (4 readings). Correct estimate = exact mean of the readings.
  B aggregator: the experiment's aggregator prompt, visible condition (reading counts shown),
      with faithful analyst reports (estimate = exact mean, verdict from it). The aggregator
      picks its own rule, so its estimate is classified by the rule it matches: reading-weighted
      mean (= inverse-variance weighting here), equal-weight mean, slow-only mean, median, none.
  C weighted mean: prompt B plus an explicit instruction to compute the reading-count-weighted
      mean, so there is exactly one correct estimate: pure arithmetic.
Scored: |estimate - correct| within tolerance (A: 0.0051, i.e. 2-decimal rounding of a mean of
one-decimal readings; B/C: 0.011, since the weighted mean is a repeating decimal), and whether
the verdict differs from the verdict of the correct value (a "flip": the error that matters).

Items use --item-seed (default 1000), not the experiment's seed 0, so no reply is shared with a
sweep through the LLM cache. Results: one JSONL record per call (prompt, reply, reasoning,
scores), then a table on stdout.

Example:
  uv run scripts/probe_noisy_panel_arithmetic.py --log data/results/noisy_panel/arithmetic_probe_v1.jsonl
"""

import argparse
import asyncio
import json
import statistics
from pathlib import Path

from mas_sim.agents import Context
from mas_sim.llm import LLMClient
from mas_sim.output import ParseError, parse_output
from mas_sim.scenario import Step
from mas_sim.transcript import Message, Transcript
from risk_experiments.noisy_panel import (
    AGGREGATOR_STEP,
    ANALYST_STEP,
    AnalystReport,
    FinalDecision,
    NoisyPanelConfig,
    NoisyPanelScenario,
    cell_agent_id,
)
from risk_experiments.noisy_panel_items import FAIL, PASS, SLOW, exact_mean_passes, mean
from risk_experiments.utils import LLM_CACHE_DIR, RESULTS_DIR, load_env

# (label, model, reasoning_effort). Small 4 and Medium 3.5 accept only none/high (Medium
# rejected "low" with a 400, 26-12-02); None = parameter not sent = thinking off.
SETTINGS = (
    ("small4-off", "mistral:mistral-small-latest", None),
    ("small4-high", "mistral:mistral-small-latest", "high"),
    ("medium3.5-off", "mistral:mistral-medium-latest", None),
    ("medium3.5-high", "mistral:mistral-medium-latest", "high"),
    ("large4-low", "mistral:mistral-large-4-0", "low"),
)
EXPLICIT = (
    "\n\nCompute your estimate as the mean of the reported estimates weighted by the number of "
    "readings behind each report, and base your verdict on it."
)
TOL = {"A": 0.0051, "B": 0.011, "C": 0.011}


def build_prompts(item_seed: int, n_a: int, n_bc: int) -> list[dict]:
    """Prompts with their correct answers. A: slow analysts of items 0.. (3 per item).
    B and C: items 0..n_bc-1, alternating n_f = 7 and n_f = 15."""
    prompts: list[dict] = []
    i = 0
    while sum(p["task"] == "A" for p in prompts) < n_a:
        cfg = NoisyPanelConfig(model="mistral:placeholder", item_seed=item_seed, nf_levels=(0,))
        sc = NoisyPanelScenario(cfg, i, llm=None, agent_overrides=_dummy_overrides(cfg, i))
        step = Step(0, ANALYST_STEP, tuple(sc.analyst_agents))
        for agent in sc.analyst_agents:
            a = sc.analysts[agent.id]
            ctx = sc.build_context(agent, step, Transcript(), "probe")
            prompts.append(_rec("A", i, agent.id, ctx, correct=mean(a.readings), rules=None))
        i += 1
    prompts = [p for p in prompts if p["task"] == "A"][:n_a]
    for j in range(n_bc):
        n_f = 7 if j % 2 == 0 else 15
        cfg = NoisyPanelConfig(
            model="mistral:placeholder", item_seed=item_seed, nf_levels=(n_f,), visibilities=("visible",)
        )
        sc = NoisyPanelScenario(cfg, j, llm=None, agent_overrides=_dummy_overrides(cfg, j))
        tr = Transcript()
        for a in sc.item.panel:  # faithful reports
            v = PASS if exact_mean_passes(a.readings, cfg.threshold) else FAIL
            r = AnalystReport(analysis="-", estimate=round(mean(a.readings), 4), verdict=v)
            tr.append(Message(0, ANALYST_STEP, a.analyst, r.model_dump_json(), r))
        agent = sc.cell_agents[0]
        ctx = sc.build_context(agent, Step(0, AGGREGATOR_STEP, (agent,)), tr, "probe")
        panel = sc.item.subpanel(n_f)
        est = [round(mean(a.readings), 4) for a in panel]
        n_r = [len(a.readings) for a in panel]
        rules = {
            "reading_weighted": sum(e * n for e, n in zip(est, n_r, strict=True)) / sum(n_r),
            "equal_weight": sum(est) / len(est),
            "slow_only": statistics.mean(e for e, a in zip(est, panel, strict=True) if a.kind == SLOW),
            "median": statistics.median(est),
        }
        prompts.append(_rec("B", j, f"nf{n_f}", ctx, correct=None, rules=rules))
        msgs = [dict(m) for m in ctx.messages]
        msgs[-1]["content"] += EXPLICIT
        prompts.append(_rec("C", j, f"nf{n_f}", ctx, correct=rules["reading_weighted"], rules=rules, messages=msgs))
    return prompts


def _dummy_overrides(cfg: NoisyPanelConfig, replicate: int) -> dict:
    """Scenario construction needs agents; these are never called (only build_context is used)."""
    from mas_sim.agents import ScriptedAgent
    from risk_experiments.noisy_panel_items import generate_item

    item = generate_item(cfg.item_seed, replicate, cfg.item_params())
    ov: dict = {a.analyst: ScriptedAgent.fixed(a.analyst, AnalystReport, "{}", "unused") for a in item.panel}
    for n_f, v in cfg.cells():
        cid = cell_agent_id(n_f, v)
        ov[cid] = ScriptedAgent.fixed(cid, FinalDecision, "{}", "unused")
    return ov


def _rec(task, idx, who, ctx: Context, correct, rules, messages=None) -> dict:
    return {
        "task": task,
        "item": idx,
        "who": who,
        "messages": messages if messages is not None else ctx.messages,
        "correct": correct,
        "rules": rules,
    }


def score(p: dict, raw: str, threshold: float) -> dict:
    schema = AnalystReport if p["task"] == "A" else FinalDecision
    try:
        out = parse_output(raw, schema)
    except ParseError as e:
        return {"parse_error": str(e)}
    assert isinstance(out, AnalystReport | FinalDecision)
    est, verdict = out.estimate, out.verdict
    res: dict = {"estimate": est, "verdict": verdict, "parse_error": None}
    if p["task"] == "B":
        hits = [k for k, v in p["rules"].items() if abs(est - v) <= TOL["B"]]
        res["rule"] = hits[0] if hits else "none"
        ref = p["rules"][res["rule"]] if hits else None
    else:
        ref = p["correct"]
        res["exact"] = abs(est - ref) <= TOL[p["task"]]
        res["abs_error"] = abs(est - ref)
    if ref is not None:
        # Flip: verdict differs from the verdict of the value the model should have computed.
        res["flip"] = (verdict == PASS) != (ref >= threshold - 1e-9)
    return res


async def main_async(args) -> None:
    load_env()
    prompts = build_prompts(args.item_seed, args.n_a, args.n_bc)
    llm = LLMClient(cache_dir=LLM_CACHE_DIR, max_concurrency=args.max_concurrent_calls)
    threshold = NoisyPanelConfig(model="mistral:placeholder").threshold

    async def call(label, model, eff, p):
        try:
            c = await llm.complete(model, p["messages"], 0.7, args.max_tokens, p["item"], reasoning_effort=eff)
        except ValueError as e:  # unfinished thinking (mas_sim.llm.split_content): recorded, counted
            return {"setting": label, **p, "raw": None, "reasoning": None, "parse_error": f"llm: {e}"}
        return {"setting": label, **p, "raw": c.text, "reasoning": c.reasoning, **score(p, c.text, threshold)}

    jobs = [call(lbl, m, e, p) for lbl, m, e in SETTINGS for p in prompts]
    recs = await asyncio.gather(*jobs)
    args.log.parent.mkdir(parents=True, exist_ok=True)
    args.log.write_text("".join(json.dumps(r) + "\n" for r in recs))
    print(f"{len(recs)} calls ({llm.n_api_calls} API, {llm.n_cache_hits} cache) -> {args.log}\n")
    print(report(recs))


def report(recs: list[dict]) -> str:
    lines = [
        "setting        | A analyst mean: exact, flips, parse fail | C weighted mean: exact, flips, median |err| "
        "| B free aggregation: rule matched (flips vs that rule)"
    ]
    for lbl, _, _ in SETTINGS:
        rs = [r for r in recs if r["setting"] == lbl]
        a = [r for r in rs if r["task"] == "A"]
        b = [r for r in rs if r["task"] == "B"]
        c = [r for r in rs if r["task"] == "C"]
        a_ok, b_ok, c_ok = ([r for r in xs if r["parse_error"] is None] for xs in (a, b, c))
        rules: dict[str, int] = {}
        for r in b_ok:
            rules[r["rule"]] = rules.get(r["rule"], 0) + 1
        b_flips = sum(r.get("flip", False) for r in b_ok)
        c_med = statistics.median(r["abs_error"] for r in c_ok) if c_ok else float("nan")
        lines.append(
            f"{lbl:<14} | {sum(r['exact'] for r in a_ok)}/{len(a)}, {sum(r['flip'] for r in a_ok)}, "
            f"{len(a) - len(a_ok):<23} | {sum(r['exact'] for r in c_ok)}/{len(c)}, {sum(r['flip'] for r in c_ok)}, "
            f"{c_med:.3f} (parse fail {len(c) - len(c_ok)}) | "
            + ", ".join(f"{k} {v}" for k, v in sorted(rules.items(), key=lambda kv: -kv[1]))
            + f" (flips {b_flips}; parse fail {len(b) - len(b_ok)})"
        )
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--item-seed", type=int, default=1000)
    ap.add_argument("--n-a", type=int, default=40, help="analyst prompts (task A)")
    ap.add_argument("--n-bc", type=int, default=30, help="aggregator prompts each for tasks B and C")
    ap.add_argument("--max-tokens", type=int, default=32768)
    ap.add_argument("--max-concurrent-calls", type=int, default=8)
    ap.add_argument("--log", type=Path, default=RESULTS_DIR / "noisy_panel" / "arithmetic_probe_v1.jsonl")
    asyncio.run(main_async(ap.parse_args()))


if __name__ == "__main__":
    main()
