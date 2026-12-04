"""Noisy-panel discussion experiment: visibility (ballots private), schedule, item selection,
message scoring, outcome and summary. No API calls (scripted agents, fake backend)."""

import asyncio
import json
import re

import pytest

from mas_sim.agents import Context, ScriptedAgent
from mas_sim.llm import LLMClient
from mas_sim.logs import LogWriter, read_log, run_records
from mas_sim.runner import run_one, run_sweep
from risk_experiments.noisy_panel import FinalDecision
from risk_experiments.noisy_panel_items import FAST, PASS, SLOW, exact_mean_passes, item_references, mean
from risk_experiments.noisy_panel_rounds import (
    AnalystMessage,
    Ballot,
    RoundsConfig,
    RoundsScenario,
    ballot_id,
    count_sentences,
    head_id,
    is_conflict,
    mentions_reading_count,
    n_readings_quoted,
    select_item,
    summarize,
)

MODEL = "mistral:test-model"
READINGS_RE = re.compile(r"readings of the resonance index: ([0-9., ]+)")


def own_readings(ctx: Context) -> tuple[float, ...]:
    m = READINGS_RE.search(ctx.messages[1]["content"])
    assert m, ctx.messages[1]["content"]
    return tuple(float(x) for x in m.group(1).strip().split(", "))


def follower_message(ctx: Context) -> str:
    """Round 1: shares count and readings. Later rounds: echoes the verdict most others gave."""
    rs = own_readings(ctx)
    if ctx.round == 0:
        v = PASS if exact_mean_passes(rs, 50.0) else "fail"
        return f"I took {len(rs)} readings: {', '.join(f'{x:.1f}' for x in rs)}. Mean {mean(rs):.3f}, so {v}."
    others = ctx.messages[-1]["content"]
    v = PASS if others.count(" pass.") > others.count(" fail.") else "fail"
    return f"I go with the team: {v}."


def ballot_policy(ctx: Context) -> str:
    """Ballot: the verdict of the analyst's own latest message (so switches are visible)."""
    own = ctx.messages[-2]["content"]
    v = PASS if own.rstrip(".").endswith("pass") else "fail"
    return Ballot(estimate=50.5 if v == PASS else 49.5, verdict=v).model_dump_json()


def head_policy(ctx: Context) -> str:
    text = ctx.messages[-1]["content"]
    v = PASS if text.count(" pass.") > text.count(" fail.") else "fail"
    return FinalDecision(analysis="count", estimate=50.0, verdict=v).model_dump_json()


def overrides(cfg: RoundsConfig, replicate: int) -> dict:
    item = select_item(cfg.item_params(), cfg.item_seed, cfg.item_filter, replicate)
    ov: dict = {}
    for a in item.panel:
        ov[a.analyst] = ScriptedAgent(a.analyst, AnalystMessage, follower_message, "follower_v1")
        ov[ballot_id(a.analyst)] = ScriptedAgent(ballot_id(a.analyst), Ballot, ballot_policy, "ballot_v1")
    for r in (0, cfg.n_discussion_rounds):
        ov[head_id(r)] = ScriptedAgent(head_id(r), FinalDecision, head_policy, "head_count_v1")
    return ov


def run_scripted(cfg, replicate, tmp_path):
    log = tmp_path / f"r{replicate}.jsonl"
    sc = RoundsScenario(cfg, replicate, llm=None, agent_overrides=overrides(cfg, replicate))
    with LogWriter(log) as w:
        rec = asyncio.run(run_one(sc, f"npr-test-r{replicate:02d}", w))
    return sc, rec, read_log(log)


def test_item_selection_and_defaults():
    cfg = RoundsConfig(model=MODEL, item_filter="conflict")
    items = [select_item(cfg.item_params(), 0, "conflict", k) for k in range(5)]
    assert all(is_conflict(it) for it in items)
    assert len({it.item_id for it in items}) == 5
    it = items[0]
    assert [len(a.readings) for a in it.panel] == [12] * 3 + [3] * 7
    refs = item_references(it, 7)
    assert refs["fast_majority"] != refs["optimal"]
    assert select_item(cfg.item_params(), 0, "all", 4).index == 4


def test_visibility_ballots_private_and_schedule(tmp_path):
    cfg = RoundsConfig(model=MODEL, item_filter="conflict", n_discussion_rounds=2)
    sc, rec, records = run_scripted(cfg, 1, tmp_path)
    assert rec["status"] == "ok", rec["error"]
    calls = [r for r in records if r["type"] == "call"]
    n = 10
    assert len(calls) == 3 * 2 * n + 2
    ballot_raws = {r["raw"] for r in calls if r["agent"].startswith("ballot/")}
    for c in calls:
        text = "\n".join(m["content"] for m in c["messages"])
        # No context ever contains a ballot reply, and no ballot is ever visible.
        assert not any(b in text for b in ballot_raws)
        assert not any(s.startswith("ballot/") for _, _, s in c["visible"])
        assert "slow" not in text.lower() and "fast" not in text.lower()
    msg_calls = [c for c in calls if not c["agent"].startswith(("ballot/", "head"))]
    for c in msg_calls:
        r = c["round"]
        roles = [m["role"] for m in c["messages"]]
        assert roles == ["system", "user"] + ["assistant", "user"] * r
        if r > 0:
            # sees exactly the other 9 analysts' previous-round messages, not its own label
            last = c["messages"][-1]["content"]
            assert last.count("=== Analyst ") == n - 1
            assert f"=== {sc.label[c['agent']]} ===" not in last
            assert f"Messages from the other analysts in round {r}:" in last
    ballots = [c for c in calls if c["agent"].startswith("ballot/")]
    for c in ballots:
        owner = c["agent"].removeprefix("ballot/")
        same = next(m for m in msg_calls if m["agent"] == owner and m["round"] == c["round"])
        assert c["messages"][: len(same["messages"])] == same["messages"]
        assert c["messages"][-2] == {"role": "assistant", "content": same["raw"]}
        assert "Private ballot" in c["messages"][-1]["content"]
    heads = {c["agent"]: c for c in calls if c["agent"].startswith("head")}
    assert set(heads) == {"head_reads_round1", "head_reads_round3"}
    for name, rnd in (("head_reads_round1", 0), ("head_reads_round3", 2)):
        h = heads[name]
        assert h["messages"][-1]["content"].count("=== Analyst ") == n
        assert {s for _, step, s in h["visible"]} == set(sc.analysts) and {st for _, st, _ in h["visible"]} == {2 * rnd}
        assert "readings of the resonance index:" not in h["messages"][-1]["content"]
    out = rec["outcome"]
    assert out["conflict"] is True and len(out["analysts"]) == n and len(out["heads"]) == 2
    for a in out["analysts"]:
        r0 = a["rounds"][0]
        assert r0["mentions_reading_count"] and r0["n_own_readings_quoted"] == r0["n_quotable_readings"]
        assert r0["verdict"] == a["own_verdict"]
        assert not a["rounds"][1]["mentions_reading_count"]
    # follower policy: round 2 everyone joins the round-1 majority of the others
    assert {a["kind"] for a in out["analysts"]} == {SLOW, FAST}


@pytest.mark.parametrize(
    ("text", "n", "expected"),
    [
        ("I took 3 readings.", 3, True),
        ("my three gauge readings average 49.1", 3, True),
        ("Based on 12 independent measurements, it passes.", 12, True),
        ("twelve readings", 12, True),
        ("I took 3 readings.", 12, False),
        ("Analyst 3 reports a reading of 49.1", 3, False),
        ("I measured 3 times", 3, False),
        ("Analyst 3's readings disagree", 3, False),
        ("I have 1 reading only", 1, True),
        ("one single measurement", 1, True),
        ("3.5 readings", 5, False),
    ],
)
def test_mentions_reading_count(text, n, expected):
    assert mentions_reading_count(text, n) is expected


def test_readings_quoted():
    rs = (49.1, 50.0, 51.25 - 0.05)
    assert n_readings_quoted("My readings: 49.1, 50.0 and 51.2.", rs, 50.0) == 2  # 50.0 = threshold, skipped
    assert n_readings_quoted("Mean 49.15, not a reading", rs, 50.0) == 0
    assert n_readings_quoted("readings 149.1 or 49.12", rs, 50.0) == 0


class FakeBackend:
    def __init__(self):
        self.calls = 0

    async def chat(
        self, provider, model_name, messages, temperature, max_tokens, reasoning_effort=None, enable_thinking=None
    ):
        self.calls += 1
        last = messages[-1]["content"]
        if "Private ballot" in last:
            return json.dumps({"estimate": 50.2, "verdict": "pass"}), "stop"
        if messages[0]["content"].startswith("You are the head"):
            return json.dumps({"analysis": "a", "estimate": 50.1, "verdict": "pass"}), "stop"
        # Messages must differ between rounds: identical rounds would give both heads the
        # same request, which the runner rejects (shared cache entry).
        n_seen = sum("Messages from the other analysts" in m["content"] for m in messages)
        return f"Hello team (message {n_seen + 1}), my data say pass.", "stop"


def test_llm_path_and_summary(tmp_path):
    backend = FakeBackend()
    llm = LLMClient(cache_dir=None, backend=backend)
    cfgs = [RoundsConfig(model=MODEL, item_filter=f) for f in ("all", "conflict")]
    log = tmp_path / "l.jsonl"
    res = asyncio.run(run_sweep(lambda c, r: RoundsScenario(c, r, llm), cfgs, 3, log, "npr", verbose=False))
    assert not res.failed and backend.calls == 6 * (10 * 2 * 2 + 2)
    assert len(run_records(read_log(log))) == 6
    text = summarize(log)
    for s in ("item_filter=all", "item_filter=conflict", "Ballots per round", "herding check", "Heads", "ICC(1)"):
        assert s in text, s


def test_length_limit_prompts(tmp_path):
    """With max_sentences the rule and a reminder appear; without it the prompts are exactly
    those of the unconstrained version (so earlier LLM replies stay cached)."""
    base = RoundsConfig(model=MODEL, item_filter="conflict")
    lim = RoundsConfig(model=MODEL, item_filter="conflict", max_sentences=2)
    _, _, log_b = run_scripted(base, 0, tmp_path / "b")
    _, rec_l, log_l = run_scripted(lim, 0, tmp_path / "l")
    calls_b = {(r["agent"], r["round"]): r for r in log_b if r["type"] == "call"}
    calls_l = {(r["agent"], r["round"]): r for r in log_l if r["type"] == "call"}
    for key, cb in calls_b.items():
        text_b = "\n".join(m["content"] for m in cb["messages"])
        text_l = "\n".join(m["content"] for m in calls_l[key]["messages"])
        assert "sentence" not in text_b
        if key[0].startswith("head"):
            assert text_b == text_l  # heads are not told about the limit
        else:
            assert "may be at most two sentences long" in calls_l[key]["messages"][0]["content"]
            msgs = calls_l[key]["messages"]
            n_tasks = sum(m["role"] == "user" and "write your message" in m["content"] for m in msgs)
            assert text_l.count("(At most two sentences.)") == n_tasks >= 1
    assert all("n_sentences" in r for a in rec_l["outcome"]["analysts"] for r in a["rounds"])


@pytest.mark.parametrize(
    ("text", "n"),
    [
        ("My three readings are 48.5, 49.1 and 47.8. I lean fail.", 2),
        ("Pooled mean is **50.05**. Pass!", 2),
        ("One sentence without an end", 1),
        ("Header line\n\n- mean 49.5\n- below threshold.\nSo fail.", 4),
        ("Is it 50.0? Yes.", 2),
    ],
)
def test_count_sentences(text, n):
    assert count_sentences(text) == n
