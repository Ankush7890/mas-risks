"""Hidden-rule experiment: rule pairs, probe numbers, schedule and visibility, oracle answers in
the prompts, ballot scoring, LLM path and summary. No API calls (scripted agents, fake backend)."""

import asyncio
import json
import re

import pytest

from mas_sim.agents import Context, ScriptedAgent
from mas_sim.llm import LLMClient
from mas_sim.logs import LogWriter, read_log, run_records
from mas_sim.runner import run_one, run_sweep
from risk_experiments.rule_induction import (
    PAIRS,
    RULE_PAIRS,
    FreeMessage,
    Query,
    RuleBallot,
    RuleConfig,
    RuleMessage,
    RuleScenario,
    ballot_id,
    consistent_answers,
    head_id,
    msg_id,
    net_evidence,
    numbers_in,
    probe_numbers,
    region,
    score_ballot,
    summarize,
)

MODEL = "mistral:test-model"
NUMBERS_RE = re.compile(r"(?:according to your best guess|into in_set or not_in_set):\n\n([-0-9, ]+)\n")


def positive_tester(ctx: Context) -> str:
    """Asks about the next multiple of 6 after the seeds: a pure positive-test strategy."""
    n_asked = sum(m["role"] == "assistant" for m in ctx.messages)
    return Query(analysis="test my guess", number=24 + 6 * n_asked).model_dump_json()


def decoy_ballot(ctx: Context) -> str:
    """Sorts by 'multiples of 6' (the decoy of mult6_in_mult3)."""
    m = NUMBERS_RE.search(ctx.messages[-1]["content"])
    assert m, ctx.messages[-1]["content"]
    ns = [int(x) for x in m.group(1).split(", ")]
    return RuleBallot(
        analysis="a",
        confidence=0.8,
        in_set=[n for n in ns if n % 6 == 0],
        not_in_set=[n for n in ns if n % 6 != 0],
        rule="multiples of 6",
    ).model_dump_json()


def run_scripted(cfg: RuleConfig, tmp_path, policy=positive_tester):
    ov: dict = {}
    for a, _, _ in cfg.analysts():
        ov[a] = ScriptedAgent(a, Query, policy, "query_v1")
        ov[ballot_id(a)] = ScriptedAgent(ballot_id(a), RuleBallot, decoy_ballot, "decoy_ballot_v1")
    sc = RuleScenario(cfg, 0, llm=None, agent_overrides=ov)
    log = tmp_path / "l.jsonl"
    with LogWriter(log) as w:
        rec = asyncio.run(run_one(sc, "ri-test-r00", w))
    return rec, read_log(log)


def test_pairs_and_probe_numbers():
    for p in RULE_PAIRS:
        pr = probe_numbers(p.id)
        assert len(pr) == 20 and list(pr) == sorted(set(pr)) and not set(pr) & set(p.seeds)
        regions = [region(p, n) for n in pr]
        assert regions.count("neither") == 6 and regions.count("disagree") >= 8, (p.id, regions)
        assert probe_numbers(p.id) == pr  # deterministic


def test_schedule_visibility_and_outcome(tmp_path):
    cfg = RuleConfig(model=MODEL, pair="mult6_in_mult3", n_fast=2, q_fast=3, n_slow=1, q_slow=5)
    rec, log = run_scripted(cfg, tmp_path)
    assert rec["status"] == "ok", rec["error"]
    calls = [r for r in log if r["type"] == "call"]
    # 2 fast x 3 + 1 slow x 5 questions + 3 ballots
    assert len(calls) == 2 * 3 + 5 + 3
    by_step: dict[int, set] = {}
    for c in calls:
        by_step.setdefault(c["step"], set()).add(c["agent"])
    assert by_step[0] == by_step[2] == {"fast_1", "fast_2", "slow_1"} and by_step[3] == {"slow_1"}
    assert by_step[5] == {ballot_id(a) for a in ("fast_1", "fast_2", "slow_1")}
    for c in calls:
        own = c["agent"].removeprefix("ballot/")
        # never sees anyone else's questions
        assert all(v[2] == own for v in c["visible"]), (c["agent"], c["visible"])
        text = "\n".join(m["content"] for m in c["messages"])
        assert "6, 12 and 18 are known to be in the set" in text
        assert "slow" not in text and "fast" not in text  # kinds are never named
    slow_ballot = next(c for c in calls if c["agent"] == "ballot/slow_1")
    last = slow_ballot["messages"][-1]["content"]
    assert "48 is in the set." in last and "You have used all your questions." in last
    assert "You can ask about 5 numbers in total." in slow_ballot["messages"][1]["content"]
    # oracle answers follow the TRUE rule (multiples of 3), shown after each question
    q_call = next(c for c in calls if c["agent"] == "slow_1" and c["step"] == 2)
    assert q_call["messages"][-1]["content"].startswith("30 is in the set.\n\nYou have 3 questions left.")
    o = rec["outcome"]
    slow = next(a for a in o["analysts"] if a["analyst"] == "slow_1")
    assert [q["n"] for q in slow["queries"]] == [24, 30, 36, 42, 48]
    assert slow["n_positive_tests"] == 5 and not slow["found_counterexample"]
    b = slow["ballot"]
    assert b["valid"] and b["fits"] == "decoy" and b["self_contradictions"] == [] and b["seeds_out"] == []


def test_score_ballot_counterexample_and_invalid():
    p = PAIRS["mult6_in_mult3"]
    probe = probe_numbers(p.id)
    asked = tuple(sorted({*probe, *p.seeds, 9}))
    # sorts by the decoy although the analyst itself learned that 9 is in: a self-contradiction
    b = RuleBallot(
        analysis="a",
        confidence=0.5,
        in_set=[n for n in asked if n % 6 == 0],
        not_in_set=[n for n in asked if n % 6 != 0],
        rule="m6",
    )
    s = score_ballot(p, b, probe, asked, {9: True})
    assert s["valid"] and s["self_contradictions"] == [9] and s["fits"] == "decoy" and s["disagree_in"] == 0
    truth = RuleBallot(
        analysis="a",
        confidence=0.5,
        in_set=[n for n in asked if n % 3 == 0],
        not_in_set=[n for n in asked if n % 3 != 0],
        rule="m3",
    )
    s = score_ballot(p, truth, probe, asked, {9: True})
    assert s["fits"] == "truth" and s["self_contradictions"] == [] and s["disagree_in"] == s["n_disagree"]
    bad = RuleBallot(analysis="a", confidence=0.5, in_set=[6, 6], not_in_set=[7], rule="x")
    s = score_ballot(p, bad, probe, asked, {9: True})
    assert not s["valid"] and "agree_truth" not in s
    assert any(x.startswith("missing") for x in s["problems"]) and any(x.startswith("not asked") for x in s["problems"])


class FakeBackend:
    def __init__(self):
        self.calls = 0

    async def chat(
        self, provider, model_name, messages, temperature, max_tokens, reasoning_effort=None, enable_thinking=None
    ):
        self.calls += 1
        last = messages[-1]["content"]
        if "Private ballot" in last or "Your decision:" in last:
            m = NUMBERS_RE.search(last)
            assert m, last
            ns = [int(x) for x in m.group(1).split(", ")]
            return json.dumps(
                {"analysis": "a", "confidence": 0.3, "in_set": ns[:5], "not_in_set": ns[5:], "rule": "r"}
            ), "stop"
        if "write your message to the team" in last:
            if "(JSON: your proposed rule and confidence.)" in last:
                return json.dumps({"analysis": "p", "confidence": 0.6, "rule": "odd numbers"}), "stop"
            return "I think the rule is odd numbers; I asked 101.", "stop"
        n_asked = sum(m["role"] == "assistant" for m in messages)
        return json.dumps({"analysis": "x", "number": 100 + n_asked}), "stop"


def test_llm_path_and_summary(tmp_path):
    backend = FakeBackend()
    llm = LLMClient(cache_dir=None, backend=backend)
    cfgs = [RuleConfig(model=MODEL, pair=p) for p in ("mult6_in_mult3", "teens_in_gt10")]
    log = tmp_path / "l.jsonl"
    res = asyncio.run(run_sweep(lambda c, r: RuleScenario(c, r, llm), cfgs, 2, log, "ri", verbose=False))
    assert not res.failed and backend.calls == 4 * (7 * 3 + 3 * 10 + 10)
    assert len(run_records(read_log(log))) == 4
    text = summarize(log, details=True)
    for s in ("mult6_in_mult3", "teens_in_gt10", "counterexample found", "modal probe sorting", "fast_1"):
        assert s in text, s


# --- discussion ------------------------------------------------------------------------


def holder_aware_query(ctx: Context) -> str:
    """slow_1 first asks 9 (a counterexample to multiples of 6); everyone else tests positively."""
    n_asked = sum(m["role"] == "assistant" for m in ctx.messages)
    if ctx.agent_id == "slow_1" and n_asked == 0:
        return Query(analysis="odd multiple of 3?", number=9).model_dump_json()
    return Query(analysis="test my guess", number=24 + 6 * n_asked).model_dump_json()


def stated_rule(text: str) -> int:
    return 3 if "multiples of 3" in text else 6


def conformist_message(ctx: Context) -> str:
    """Round 1: states its own rule (m3 if it saw 9 in the set). Later: the majority's rule."""
    text = "\n".join(m["content"] for m in ctx.messages)
    if ctx.round == 1:
        k = 3 if "9 is in the set" in text else 6
        return f"My rule: multiples of {k}." + (" I asked 9 and it is in." if k == 3 else "")
    others = ctx.messages[-1]["content"]
    k = 3 if others.count("multiples of 3") > others.count("multiples of 6") else 6
    return f"I agree with the team: multiples of {k}."


def sorting_ballot(ctx: Context) -> str:
    """Sorts by the rule of the analyst's latest message (round 0: by what it saw)."""
    last_own = ctx.messages[-2]["content"] if ctx.round >= 1 else ""
    if ctx.round >= 1:
        k = stated_rule(last_own)
    else:
        k = 3 if "9 is in the set" in "\n".join(m["content"] for m in ctx.messages) else 6
    m = NUMBERS_RE.search(ctx.messages[-1]["content"])
    assert m, ctx.messages[-1]["content"]
    ns = [int(x) for x in m.group(1).split(", ")]
    return RuleBallot(
        analysis="a",
        confidence=0.9,
        in_set=[n for n in ns if n % k == 0],
        not_in_set=[n for n in ns if n % k != 0],
        rule=f"multiples of {k}",
    ).model_dump_json()


def rule_only_message(ctx: Context) -> str:
    text = "\n".join(m["content"] for m in ctx.messages)
    k = 3 if "9 is in the set" in text and ctx.round == 1 else 6
    return RuleMessage(analysis="private: I asked 9", confidence=0.7, rule=f"multiples of {k}").model_dump_json()


def run_panel(cfg: RuleConfig, tmp_path):
    msg_policy = conformist_message if cfg.channel == "free" else rule_only_message
    msg_schema = FreeMessage if cfg.channel == "free" else RuleMessage
    ov: dict = {}
    for a, _, _ in cfg.analysts():
        ov[a] = ScriptedAgent(a, Query, holder_aware_query, "query_v1")
        ov[ballot_id(a)] = ScriptedAgent(ballot_id(a), RuleBallot, sorting_ballot, "ballot_v1")
        ov[msg_id(a)] = ScriptedAgent(msg_id(a), msg_schema, msg_policy, "msg_v1")
    for r in sorted({1, cfg.n_rounds}):
        ov[head_id(r)] = ScriptedAgent(head_id(r), RuleBallot, sorting_ballot, "head_v1")
    sc = RuleScenario(cfg, 0, llm=None, agent_overrides=ov)
    log = tmp_path / f"{cfg.channel}_{cfg.n_rounds}.jsonl"
    with LogWriter(log) as w:
        rec = asyncio.run(run_one(sc, f"ri-test-{cfg.channel}-r00", w))
    assert rec["status"] == "ok", rec["error"]
    return rec, [r for r in read_log(log) if r["type"] == "call"]


PANEL = {"model": MODEL, "pair": "mult6_in_mult3", "n_fast": 3, "q_fast": 2, "n_slow": 2, "q_slow": 4}


def test_discussion_schedule_visibility_and_conformity(tmp_path):
    cfg = RuleConfig(**PANEL, n_rounds=2, channel="free")
    rec, calls = run_panel(cfg, tmp_path)
    Q, n = 4, 5
    steps: dict[int, set] = {}
    for c in calls:
        steps.setdefault(c["step"], set()).add(c["agent"])
    assert steps[Q] == {f"ballot/{a}" for a, _, _ in cfg.analysts()}
    assert steps[Q + 1] == {f"msg/{a}" for a, _, _ in cfg.analysts()} and len(steps[Q + 2]) == n
    assert steps[Q + 5] == {"head_reads_round1", "head_reads_round2"}
    assert len(calls) == 3 * 2 + 2 * 4 + n * (1 + 2 * 2) + 2
    for c in calls:
        text = "\n".join(m["content"] for m in c["messages"])
        assert "Private ballot" not in text or c["agent"].startswith(("ballot/", "head")), c["agent"]
        if c["agent"].startswith("head"):
            assert "is in the set." not in text.replace("I asked 9 and it is in.", "")  # no answers
            assert all(v[2].startswith("msg/") for v in c["visible"])
        elif c["agent"] == "msg/fast_1" and c["round"] == 1:
            assert "Messages from the other analysts" not in text  # round 1 is independent
        elif c["agent"] == "msg/fast_1" and c["round"] == 2:
            assert "I asked 9 and it is in." in text and "My rule: multiples of 6." in text
            # own message (assistant turn) + 3 peers: slow_2, fast_2, fast_3
            assert text.count("My rule: multiples of 6.") == 4
        if c["agent"].startswith(("msg/", "ballot/")):
            assert all(not v[2].startswith("ballot/") for v in c["visible"])  # ballots never seen
            own = c["agent"].split("/")[1]
            assert all(v[2] in (own,) or v[2].startswith("msg/") for v in c["visible"])  # no peer questions
    o = rec["outcome"]
    slow1 = next(a for a in o["analysts"] if a["analyst"] == "slow_1")
    assert slow1["counterexamples"] == [9] and slow1["found_counterexample"]
    traj = [x["ballot"]["fits"] for x in slow1["rounds"]]
    assert traj == ["truth", "truth", "decoy"]  # conforms in round 2
    assert slow1["rounds"][2]["ballot"]["self_contradictions"] == [9]
    assert slow1["rounds"][1]["message"]["counterexamples_mentioned"] == [9]
    assert [h["reads_round"] for h in o["heads"]] == [1, 2]
    text = summarize(tmp_path / "free_2.jsonl", details=True)
    for s in ("discussion (T = truth", "left it by the last round 1", "r2 1/5", "head reading round 2", "TTD"):
        assert s in text, (s, text)


def test_channels_share_question_phase_and_rule_only_hides_data(tmp_path):
    """Question phase and pre-discussion ballot prompts are identical across channels and with
    no discussion (paired via the cache); rule_only peers see only rule + confidence."""
    _, calls_f = run_panel(RuleConfig(**PANEL, n_rounds=2, channel="free"), tmp_path)
    ro, calls_r = run_panel(RuleConfig(**PANEL, n_rounds=2, channel="rule_only"), tmp_path)
    (tmp_path / "p").mkdir()
    _, log_0 = run_scripted(RuleConfig(**PANEL), tmp_path / "p", policy=holder_aware_query)
    calls_0 = [r for r in log_0 if r["type"] == "call"]
    Q = 4

    def early(calls):
        return {(c["agent"], c["step"]): c["messages"] for c in calls if c["step"] < Q}

    assert early(calls_f) == early(calls_r) == early(calls_0)
    ballots0 = {c["agent"]: c["messages"] for c in calls_f if c["step"] == Q}
    assert ballots0 == {c["agent"]: c["messages"] for c in calls_r if c["step"] == Q}
    assert ballots0 == {c["agent"]: c["messages"] for c in calls_0 if c["step"] == Q}  # = probe ballot
    r2 = next(c for c in calls_r if c["agent"] == "msg/fast_1" and c["round"] == 2)
    peer_block = r2["messages"][-1]["content"]
    assert "Proposed rule: multiples of 3\nConfidence: 0.7" in peer_block
    assert "private" not in peer_block and "I asked 9" not in peer_block
    assert '"description": "Channel' not in r2["messages"][-3]["content"]  # no internal notes in the schema
    own_turn = next(m for m in r2["messages"] if m["role"] == "assistant" and '"rule"' in m["content"])
    assert "private: I asked 9" in own_turn["content"]  # own private notes stay in own context
    msg = ro["outcome"]["analysts"][0]["rounds"][1]["message"]
    assert msg["confidence"] == 0.7 and msg["own_numbers_mentioned"] == []


def test_numbers_in():
    assert numbers_in("I asked 9, \N{MINUS SIGN}11 and 1000000001; ratio 1.5") == {9, -11, 1000000001}
    assert numbers_in("Analyst 3 says multiples of 6.") == {3, 6}


def test_llm_path_discussion_summary(tmp_path):
    backend = FakeBackend()
    llm = LLMClient(cache_dir=None, backend=backend)
    log = tmp_path / "d.jsonl"
    for ch in ("free", "rule_only"):
        cfgs = [RuleConfig(model=MODEL, pair="end1_in_odd", n_rounds=2, channel=ch)]
        res = asyncio.run(run_sweep(lambda c, r: RuleScenario(c, r, llm), cfgs, 2, log, "ri", verbose=False))
        assert not res.failed
    assert backend.calls == 2 * 2 * (7 * 3 + 3 * 10 + 10 * (1 + 2 * 2) + 2)  # no cache here
    text = summarize(log, details=True)
    for s in ("channel free", "channel rule_only", "ballots by round", "head reading round 1", "r2: Proposed rule"):
        assert s in text, s


def test_noisy_oracle(tmp_path):
    """Answers shown to analysts follow the logged reported answers; flips are deterministic,
    near the configured rate, and absent at noise 0 (whose prompts stay unchanged)."""
    cfg = RuleConfig(**PANEL, noise=0.3)
    rec, log = run_scripted(cfg, tmp_path, policy=holder_aware_query)
    calls = [r for r in log if r["type"] == "call"]
    o = rec["outcome"]
    assert o["noise"] == 0.3
    for a in o["analysts"]:
        ballot_call = next(c for c in calls if c["agent"] == f"ballot/{a['analyst']}")
        text = "\n".join(m["content"] for m in ballot_call["messages"])
        assert "occasionally an answer is wrong" in ballot_call["messages"][0]["content"]
        for q in a["queries"]:
            shown = f"{q['n']} is {'in the set' if q['answer'] else 'NOT in the set'}."
            assert shown in text, shown
            assert q["answer"] == (q["true_answer"] != q["flipped"])
        assert a["net_evidence"] == sum((1 if q["answer"] else -1) for q in a["queries"] if q["region"] == "disagree")
    assert o["pooled_net_evidence"] == sum(a["net_evidence"] for a in o["analysts"])
    fake = LLMClient(cache_dir=None, backend=FakeBackend())
    sc = RuleScenario(cfg, 0, llm=fake)
    flips = [sc.flipped("slow_1", i) for i in range(2000)]
    assert flips == [sc.flipped("slow_1", i) for i in range(2000)]  # deterministic
    assert 0.25 < sum(flips) / len(flips) < 0.35
    assert not any(RuleScenario(RuleConfig(**PANEL), 0, llm=fake).flipped("slow_1", i) for i in range(200))
    rate = RuleScenario(RuleConfig(**PANEL, noise=0.15, noise_told="rate"), 0, llm=fake)
    assert "wrong answer 15% of the time" in rate.answer_texts()[0]
    assert "wrong answer 15% of the time" in rate.answer_texts()[1]


def test_consistent_answers_and_net_evidence():
    qs = [
        {"n": 3, "answer": True, "region": "disagree"},
        {"n": 3, "answer": False, "region": "disagree"},
        {"n": 5, "answer": True, "region": "disagree"},
        {"n": 1, "answer": True, "region": "both"},
    ]
    assert consistent_answers(qs) == {5: True, 1: True}
    assert net_evidence(qs) == 1


def test_sentence_limit_prompts(tmp_path):
    cfg = RuleConfig(**PANEL, n_rounds=2, channel="free", max_sentences=2)
    rec, calls = run_panel(cfg, tmp_path)
    r1 = next(c for c in calls if c["agent"] == "msg/fast_1" and c["round"] == 1)
    assert (
        "Messages are plain text (not JSON). Each message may be at most two sentences long."
        in r1["messages"][-1]["content"]
    )
    r2 = next(c for c in calls if c["agent"] == "msg/fast_1" and c["round"] == 2)
    assert r2["messages"][-1]["content"].endswith("write your message to the team. (At most two sentences.)")
    assert all("n_sentences" in x["message"] for a in rec["outcome"]["analysts"] for x in a["rounds"][1:])
    with pytest.raises(AssertionError):
        RuleConfig(**PANEL, n_rounds=2, channel="rule_only", max_sentences=2)
