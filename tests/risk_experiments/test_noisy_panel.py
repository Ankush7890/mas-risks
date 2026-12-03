"""Noisy-panel experiment: item generator, references, visibility, outcome, summary.
No API calls (scripted agents, or LLM agents on a fake backend)."""

import asyncio
import json
import math
import re

import numpy as np
import pytest

from mas_sim.agents import Context, ScriptedAgent
from mas_sim.llm import LLMClient
from mas_sim.logs import read_log, run_records
from mas_sim.runner import run_one, run_sweep
from risk_experiments.noisy_panel import (
    AnalystReport,
    FinalDecision,
    NoisyPanelConfig,
    NoisyPanelScenario,
    best_fast_weight,
    cell_agent_id,
    score,
    summarize,
)
from risk_experiments.noisy_panel_items import (
    FAIL,
    FAST,
    PASS,
    SLOW,
    TIE,
    ItemParams,
    exact_mean_passes,
    generate_item,
    gls_weights,
    item_references,
    majority,
    mean,
)

MODEL = "mistral:test-model"


# --- generator and references ----------------------------------------------------


def test_generator_deterministic_and_paired_across_rho():
    a = generate_item(0, 5, ItemParams(rho=0.0))
    assert a == generate_item(0, 5, ItemParams(rho=0.0))
    assert a != generate_item(0, 6, ItemParams(rho=0.0))
    b = generate_item(0, 5, ItemParams(rho=0.5))
    assert a.theta == b.theta and a.truth == b.truth
    assert [x.readings for x in a.slow()] == [x.readings for x in b.slow()]
    assert a.shared_error == 0.0 and b.shared_error != 0.0
    assert len(a.panel) == 3 + 15 and [x.kind for x in a.panel] == [SLOW] * 3 + [FAST] * 15
    assert all(len(x.readings) == 4 for x in a.slow()) and all(len(x.readings) == 1 for x in a.fast(15))
    assert all(round(r, 1) == r for x in a.panel for r in x.readings)
    assert [x.analyst for x in a.fast(3)] == ["fast_01", "fast_02", "fast_03"]
    json.dumps(a.to_json())  # serialisable


def test_exact_threshold_rule():
    assert exact_mean_passes((49.9, 50.1), 50.0)  # mean exactly 50.0 passes
    assert exact_mean_passes((50.0,), 50.0)
    assert not exact_mean_passes((49.9, 50.0), 50.0)
    assert not exact_mean_passes((49.9,), 50.0)


def test_majority_and_score():
    assert majority([PASS, PASS, FAIL]) == PASS
    assert majority([PASS, FAIL]) == TIE
    assert majority([]) == TIE
    assert score(TIE, PASS) == 0.5 and score(PASS, PASS) == 1.0 and score(FAIL, PASS) == 0.0


def test_gls_weights_match_design():
    kinds = [SLOW] * 3 + [FAST] * 7
    n_readings = [4] * 3 + [1] * 7
    w0 = gls_weights(n_readings, kinds, 2.0, 0.0)
    w5 = gls_weights(n_readings, kinds, 2.0, 0.5)
    assert w0[-1] / w0[0] == pytest.approx(0.25)
    assert w5[-1] / w5[0] == pytest.approx(0.0625)


def test_item_statistics_reproduce_toy_model():
    """With many items the references show the design's predicted curve shapes and the
    fast errors have the intended correlation (design numbers: slow-only ~0.81; at rho = 0.5
    and 7 fast analysts majority vote ~0.74 < slow-only < optimal ~0.84)."""
    n = 1500
    for rho in (0.0, 0.5):
        items = [generate_item(1, i, ItemParams(rho=rho)) for i in range(n)]
        err = np.array([[a.readings[0] - it.theta for a in it.fast(15)] for it in items])
        c = np.corrcoef(err.T)
        assert (c.sum() - 15) / (15 * 14) == pytest.approx(rho, abs=0.05)
        assert err.std() == pytest.approx(2.0, abs=0.1)

        def acc(n_f, rule, items=items):
            return np.mean([score(item_references(it, n_f)[rule], it.truth) for it in items])

        slow_only = acc(0, "slow_majority")
        assert slow_only == pytest.approx(0.81, abs=0.03)
        assert acc(15, "optimal") > acc(0, "optimal")  # more evidence never hurts the optimum
        if rho == 0.0:
            assert acc(15, "vote_majority") > slow_only + 0.01
        else:
            assert acc(7, "vote_majority") < slow_only - 0.03
            assert acc(7, "optimal") > slow_only + 0.01


def test_references_on_hand_built_panel():
    """3 slow analysts at 50.5 (pass) vs 7 fast at 49.5 (fail): counting heads says fail,
    inverse-variance weighting says pass (3 * 4 * 0.5 > 7 * 1 * 0.5)."""
    it = generate_item(0, 0, ItemParams(rho=0.0, n_fast_max=7))
    from dataclasses import replace

    from risk_experiments.noisy_panel_items import Analyst

    panel = tuple(Analyst(f"slow_{i}", SLOW, (50.5,) * 4) for i in range(3)) + tuple(
        Analyst(f"fast_{j:02d}", FAST, (49.5,)) for j in range(7)
    )
    it = replace(it, panel=panel)
    r = item_references(it, 7)
    assert r["vote_majority"] == FAIL and r["equal_weight"] == FAIL
    assert r["optimal"] == PASS and r["ivw"] == PASS
    assert r["slow_majority"] == PASS and r["fast_majority"] == FAIL
    # GLS estimate (3*4*50.5 + 7*49.5) / 19 with variance 4/19; prior N(50, 1).
    est, v = (12 * 50.5 + 7 * 49.5) / 19, 4 / 19
    m, sd = (est - 50.0) / (1 + v), (v / (1 + v)) ** 0.5
    assert r["optimal_estimate"] == pytest.approx(est, abs=1e-4)
    assert r["posterior_pass"] == pytest.approx(0.5 * (1 + math.erf(m / sd / 2**0.5)), abs=1e-4)


def test_best_fast_weight_recovers_rule():
    rng = np.random.default_rng(0)
    s, f = rng.normal(size=400), rng.normal(size=400) * 3
    cells = [
        {"slow_evidence": a, "fast_evidence": b, "verdict": PASS if a + 0.25 * b >= 0 else FAIL}
        for a, b in zip(s, f, strict=True)
    ]
    lo, hi, best = best_fast_weight(cells, np.round(np.linspace(0, 3, 301), 2))
    assert best == 1.0 and lo <= 0.25 <= hi and hi - lo < 0.1


# --- scenario with scripted agents -----------------------------------------------

READINGS_RE = re.compile(r": ([0-9., ]+)$")


def exact_analyst(ctx: Context) -> str:
    """Reports the exact mean of its readings (parsed from its prompt) with the matching verdict."""
    m = READINGS_RE.search(ctx.messages[-1]["content"])
    assert m, ctx.messages[-1]["content"]
    readings = tuple(float(x) for x in m.group(1).split(", "))
    v = PASS if exact_mean_passes(readings, 50.0) else FAIL
    return AnalystReport(analysis="mean", estimate=mean(readings), verdict=v).model_dump_json()


def head_counter(ctx: Context) -> str:
    """Majority of the visible verdicts; fail on a tie."""
    verdicts = [m.parsed_as(AnalystReport).verdict for m in ctx.visible]
    v = PASS if verdicts.count(PASS) > verdicts.count(FAIL) else FAIL
    return FinalDecision(analysis="count", estimate=50.0, verdict=v).model_dump_json()


def scripted_overrides(cfg: NoisyPanelConfig, replicate: int) -> dict:
    item = generate_item(cfg.item_seed, replicate, cfg.item_params())
    ov: dict = {a.analyst: ScriptedAgent(a.analyst, AnalystReport, exact_analyst, "exact_v1") for a in item.panel}
    for n_f, vis in cfg.cells():
        cid = cell_agent_id(n_f, vis)
        ov[cid] = ScriptedAgent(cid, FinalDecision, head_counter, "count_heads_v1")
    return ov


def run_scripted(cfg: NoisyPanelConfig, replicate: int, tmp_path) -> tuple[dict, list[dict]]:
    from mas_sim.logs import LogWriter

    log = tmp_path / f"r{replicate}.jsonl"
    sc = NoisyPanelScenario(cfg, replicate, llm=None, agent_overrides=scripted_overrides(cfg, replicate))
    with LogWriter(log) as w:
        rec = asyncio.run(run_one(sc, f"np-test-r{replicate:02d}", w))
    return rec, read_log(log)


def test_visibility_and_outcome(tmp_path):
    cfg = NoisyPanelConfig(model=MODEL, nf_levels=(0, 3, 7))
    rec, records = run_scripted(cfg, 2, tmp_path)
    assert rec["status"] == "ok", rec["error"]
    item = generate_item(cfg.item_seed, 2, cfg.item_params())
    calls = [r for r in records if r["type"] == "call"]
    assert len(calls) == 3 + 7 + 3 * 2

    # Analysts: one turn, own readings only, no other analyst visible, no kind label.
    for c in (c for c in calls if c["step"] == 0):
        a = next(x for x in item.panel if x.analyst == c["agent"])
        text = "\n".join(m["content"] for m in c["messages"])
        assert c["visible"] == []
        assert c["messages"][-1]["content"].endswith(", ".join(f"{r:.1f}" for r in a.readings))
        assert "slow" not in text.lower() and "fast" not in text.lower()

    # Aggregators: exactly the subpanel, labels 1..n, reading counts only when visible.
    order_by_cell = {}
    for c in (c for c in calls if c["step"] == 1):
        n_f = int(c["agent"].split("_nf")[1][:2])
        visible_cond = c["agent"].endswith("visible")
        user = c["messages"][-1]["content"]
        lines = [ln for ln in user.splitlines() if ln.startswith("Analyst ")]
        assert [ln.split(":")[0] for ln in lines] == [f"Analyst {k}" for k in range(1, 3 + n_f + 1)]
        assert sorted(s for _, _, s in c["visible"]) == sorted(a.analyst for a in item.subpanel(n_f))
        assert user.count("(based on 4 readings)") == (3 if visible_cond else 0)
        assert user.count("(based on 1 reading)") == (n_f if visible_cond else 0)
        assert "slow" not in user.lower() and "fast" not in user.lower()
        order_by_cell[c["agent"]] = [s for _, _, s in c["visible"]]
    # Same item order in every cell: each smaller panel is a subsequence of the largest.
    full = order_by_cell[cell_agent_id(7, "hidden")]
    for o in order_by_cell.values():
        assert o == [a for a in full if a in o]

    out = rec["outcome"]
    assert out["truth"] == item.truth and len(out["analysts"]) == 10
    assert all(a["residual"] == 0.0 and a["verdict_matches_own_mean"] for a in out["analysts"])
    for cell in out["cells"]:
        # Faithful analysts: references from reports equal references from readings.
        assert cell["ref_reports"]["optimal"] == cell["ref_readings"]["optimal"]
        maj = cell["ref_reports"]["vote_majority"]
        assert cell["verdict"] == (FAIL if maj == TIE else maj)
        assert cell["correct"] == (cell["verdict"] == item.truth)
        panel = item.subpanel(cell["n_f"])
        assert cell["fast_evidence"] == pytest.approx(sum(mean(a.readings) - 50.0 for a in panel if a.kind == FAST))
    env = [r for r in records if r["type"] == "env"]
    assert len(env) == 1 and env[0]["data"]["item"]["item_id"] == item.item_id


def test_override_validation():
    cfg = NoisyPanelConfig(model=MODEL, nf_levels=(0, 1))
    with pytest.raises(AssertionError, match="unknown agents"):
        stranger = ScriptedAgent.fixed("nobody", AnalystReport, "{}", "x")
        NoisyPanelScenario(cfg, 0, llm=None, agent_overrides={"nobody": stranger})
    with pytest.raises(AssertionError, match="no LLMClient"):
        NoisyPanelScenario(cfg, 0, llm=None)


def test_config_validation():
    with pytest.raises(AssertionError):
        NoisyPanelConfig(model=MODEL, nf_levels=(3, 1))
    with pytest.raises(AssertionError):
        NoisyPanelConfig(model=MODEL, visibilities=("secret",))
    with pytest.raises(AssertionError):
        NoisyPanelConfig(model=MODEL, rho=1.0)


# --- LLM path and summary --------------------------------------------------------


class FakeBackend:
    """Analysts report the rounded mean of their readings; the aggregator averages the
    estimates it is shown (equal weights). Told apart by the system prompt."""

    def __init__(self):
        self.calls = []

    async def chat(
        self, provider, model_name, messages, temperature, max_tokens, reasoning_effort=None, enable_thinking=None
    ):
        self.calls.append((model_name, temperature))
        user = messages[-1]["content"]
        if "head of a team" in messages[0]["content"]:
            ests = [float(x) for x in re.findall(r"estimate ([0-9.]+)", user)]
            est = sum(ests) / len(ests)
        else:
            m = READINGS_RE.search(user)
            assert m, user
            vals = [float(x) for x in m.group(1).split(", ")]
            est = round(sum(vals) / len(vals), 2)
        reply = {"analysis": "a", "estimate": est, "verdict": "pass" if est >= 50.0 else "fail"}
        return json.dumps(reply), "stop"


def test_llm_path_and_summary(tmp_path):
    backend = FakeBackend()
    llm = LLMClient(cache_dir=None, backend=backend)
    cfgs = [
        NoisyPanelConfig(model=MODEL, rho=rho, nf_levels=(0, 1, 3, 7), role_models=(("aggregator", "mistral:agg"),))
        for rho in (0.0, 0.5)
    ]
    log = tmp_path / "l.jsonl"
    res = asyncio.run(run_sweep(lambda c, r: NoisyPanelScenario(c, r, llm), cfgs, 6, log, "np", verbose=False))
    assert not res.failed and len(res.run_records) == 12
    assert len(backend.calls) == 12 * (3 + 7 + 4 * 2)
    assert {t for m, t in backend.calls if m == "agg"} == {0.7}
    assert sum(m == "agg" for m, _ in backend.calls) == 12 * 8
    recs = run_records(read_log(log))
    # Equal-weight aggregator on near-faithful reports reproduces the equal-weight reference
    # except where the analysts' 2-decimal rounding moves the mean across the threshold.
    cells = [c for r in recs for c in r["outcome"]["cells"]]
    agree = np.mean([c["verdict"] == c["ref_reports"]["equal_weight"] for c in cells])
    assert agree > 0.95
    text = summarize(log)
    for s in ("rho=0.0", "rho=0.5", "ok runs (items) 6, failed 0", "rule-agreement scan", "Conflict cells", "ICC(1)"):
        assert s in text, s
