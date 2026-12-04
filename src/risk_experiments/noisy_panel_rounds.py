"""Noisy-panel discussion experiment ("(c)"): do analysts with independent readings herd?

Same invented task and item generator as noisy_panel.py (a crystal passes if its resonance
index is at least 50.0; slow analysts get k_slow readings, fast analysts k_fast readings of
the same gauge; references computed from the readings). Here the analysts talk:
  round 1: each analyst sees only its own readings and writes a FREE-TEXT message to the team.
  rounds 2..: each analyst also sees all other analysts' messages of the previous round
      (simultaneous broadcast) and writes again.
  After every message, a PRIVATE BALLOT: a separate call with the analyst's context plus its
      own new message, asking for its current estimate and verdict as JSON. No agent ever sees
      a ballot, and it never re-enters any context, so measurement cannot steer the talk.
  Heads: one head reads the round-1 messages (before any discussion), one reads the
      last-round messages; independent calls in the final step, so the comparison is paired.
Design and reasoning: convos/julian/26-12-02_fast_slow_aggregation_LOG.md, entries *design (c):
discussion rounds with free-text messages and private ballots* and *fast analysts with several
readings (k_fast > 1) for (c)*.

Schedule (round r = 0..n_discussion_rounds, shown to agents as r + 1):
  step 2r: all analysts' messages (parallel); step 2r + 1: all ballots (parallel);
  final step: the heads.
Visibility (decided only in build_context):
  - analyst, round r: its own readings; its own earlier messages (assistant turns); the other
    analysts' messages of round r - 1 for each earlier round (user turns). Never ballots.
  - ballot, round r: the analyst's round-r context plus its own round-r message.
  - head reading round r: all analysts' round-r messages. Never ballots or readings.
Analysts appear as "Analyst k" (k from a per-item permutation, the same for analysts and heads).

Benchmark: the pooled optimum (inverse-variance-weighted mean of every reading in the panel),
which a team that shares its data perfectly would reach. Herding = moving toward the early
majority instead of toward the pooled optimum; the two differ only on CONFLICT items, where the
fast analysts' majority (from their readings) disagrees with the pooled optimum. config
item_filter="conflict" draws only such items (selection uses the readings only, so the
references stay unbiased).
"""

import functools
import json
import re
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import numpy as np
import yaml

from mas_sim.agents import Agent, Context, LLMAgent
from mas_sim.llm import NORMALIZATIONS, LLMClient, split_model
from mas_sim.logs import read_log, run_records
from mas_sim.output import FreeText, OutputSchema, schema_instruction
from mas_sim.scenario import Scenario, Step
from mas_sim.transcript import Message, Transcript
from risk_experiments.noisy_panel import FinalDecision, analyst_order, fmt_number, icc1, n_readings_text
from risk_experiments.noisy_panel_items import (
    FAST,
    PASS,
    SLOW,
    TIE,
    Item,
    ItemParams,
    exact_mean_passes,
    generate_item,
    item_references,
    majority,
    mean,
)
from risk_experiments.stats import wilson_ci
from risk_experiments.utils import SCENARIOS_DIR

CONTENT_PATH = SCENARIOS_DIR / "noisy_panel_rounds.yaml"
ROLES = ("analyst", "head")
ITEM_FILTERS = ("all", "conflict")
BALLOT_PREFIX = "ballot/"
# Default reading noise: sqrt(12), so that with k_slow = 12 a slow mean has sd 1 and with
# k_fast = 3 a fast mean has sd 2: the variance ratio 4 and all predictions of the (a) design.
SIGMA_12 = 12**0.5


class AnalystMessage(FreeText):
    """A free-text message to the team."""


class Ballot(OutputSchema):
    estimate: float
    verdict: Literal["pass", "fail"]


def ballot_id(analyst_id: str) -> str:
    return BALLOT_PREFIX + analyst_id


def head_id(round_: int) -> str:
    """Head that reads the messages of (0-based) round `round_`; named 1-based like the prompts."""
    return f"head_reads_round{round_ + 1}"


@functools.cache
def load_content(path: Path = CONTENT_PATH) -> dict:
    content = yaml.safe_load(path.read_text())
    for k in ("quantity", "scenario", "system_prompts", "tasks"):
        assert k in content, f"{path} lacks {k!r}"
    assert set(content["system_prompts"]) == set(ROLES), sorted(content["system_prompts"])
    assert set(content["tasks"]) == {"first_round", "later_round", "ballot", "head"}, sorted(content["tasks"])
    assert set(content["length_limit"]) == {"rule", "reminder"}, sorted(content["length_limit"])
    return content


# --- config and item selection ---------------------------------------------------


@dataclass(frozen=True)
class RoundsConfig:
    """One condition. Item = the replicate-th item of item_seed that passes item_filter.

    n_discussion_rounds: rounds after the independent first round (1 = analysts write once
        alone, then once after reading everyone's first messages).
    max_sentences: if set, analysts are told (system prompt + a reminder in every round's
        task) that each message may have at most this many sentences, so that conclusions
        rather than raw data travel (Julian, 26-12-02: two sentences). Not enforced: messages
        are never truncated (that could change their meaning); compliance is measured
        (count_sentences). None leaves the prompts byte-identical to the unconstrained version.
    Defaults: 3 slow analysts x 12 readings, 7 fast x 3 (Julian, 26-12-02), reading sd sqrt(12)
    (variance ratio 4), independent readings (rho = 0). Model and reasoning settings come from
    the run script (Large 4 at low effort, chosen for exact arithmetic, 26-12-02).
    """

    model: str
    rho: float = 0.0
    item_seed: int = 0
    item_filter: str = "all"
    n_slow: int = 3
    k_slow: int = 12
    n_fast: int = 7
    k_fast: int = 3
    sigma_reading: float = SIGMA_12
    tau: float = 1.0
    threshold: float = 50.0
    n_discussion_rounds: int = 1
    max_sentences: int | None = None
    analyst_temperature: float = 0.7
    head_temperature: float = 0.7
    max_tokens: int = 32768
    reasoning_effort: str | None = None
    normalization: str = "none"
    role_models: tuple[tuple[str, str], ...] = field(default=())

    def __post_init__(self) -> None:
        split_model(self.model)
        assert self.item_filter in ITEM_FILTERS, self.item_filter
        assert self.n_discussion_rounds >= 1, self.n_discussion_rounds
        assert self.n_fast >= 1, self.n_fast
        assert self.max_sentences is None or self.max_sentences >= 1, self.max_sentences
        assert self.normalization in NORMALIZATIONS, self.normalization
        for role, m in self.role_models:
            assert role in ROLES, role
            split_model(m)
        assert len({r for r, _ in self.role_models}) == len(self.role_models), "duplicate role in role_models"
        self.item_params()

    @property
    def n_rounds(self) -> int:
        return self.n_discussion_rounds + 1

    def item_params(self) -> ItemParams:
        return ItemParams(
            rho=self.rho,
            n_slow=self.n_slow,
            k_slow=self.k_slow,
            n_fast_max=self.n_fast,
            k_fast=self.k_fast,
            sigma_reading=self.sigma_reading,
            tau=self.tau,
            threshold=self.threshold,
        )

    def model_for(self, role: str) -> str:
        assert role in ROLES, role
        return dict(self.role_models).get(role, self.model)


def is_conflict(item: Item) -> bool:
    """The fast analysts' majority (from their readings) disagrees with the pooled optimum."""
    refs = item_references(item, len(item.fast(len(item.panel) - len(item.slow()))))
    return refs["fast_majority"] != TIE and refs["fast_majority"] != refs["optimal"]


@functools.cache
def select_item(params: ItemParams, item_seed: int, item_filter: str, replicate: int) -> Item:
    """The replicate-th item (0-based) of item_seed passing item_filter; deterministic."""
    assert item_filter in ITEM_FILTERS, item_filter
    if item_filter == "all":
        return generate_item(item_seed, replicate, params)
    found = -1
    for index in range(1_000_000):
        item = generate_item(item_seed, index, params)
        if is_conflict(item):
            found += 1
            if found == replicate:
                return item
    raise RuntimeError(f"fewer than {replicate + 1} conflict items in 1e6 draws")


# --- scenario --------------------------------------------------------------------


class RoundsScenario(Scenario[RoundsConfig]):
    name = "noisy_panel_rounds"

    def __init__(
        self,
        config: RoundsConfig,
        replicate: int,
        llm: LLMClient | None,
        agent_overrides: Mapping[str, Agent] | None = None,
    ) -> None:
        super().__init__(config, replicate)
        c = config
        self.content = load_content()
        self.item = select_item(c.item_params(), c.item_seed, c.item_filter, replicate)
        self.order = analyst_order(self.item)
        self.label = {a: f"Analyst {i + 1}" for i, a in enumerate(self.order)}
        self.analysts = {a.analyst: a for a in self.item.panel}
        self.head_rounds = (0, c.n_discussion_rounds)
        overrides = dict(agent_overrides or {})
        known = set(self.analysts) | {ballot_id(a) for a in self.analysts} | {head_id(r) for r in self.head_rounds}
        unknown = set(overrides) - known
        assert not unknown, f"overrides for unknown agents: {sorted(unknown)}"

        def make(agent_id: str, role: str, schema: type[OutputSchema]) -> Agent:
            if agent_id in overrides:
                agent = overrides[agent_id]
                assert agent.id == agent_id and agent.schema is schema, (agent_id, agent.id, agent.schema)
                return agent
            assert llm is not None, f"{agent_id} is an LLM agent but no LLMClient was given"
            return LLMAgent(
                agent_id,
                schema,
                c.model_for(role),
                c.analyst_temperature if role == "analyst" else c.head_temperature,
                llm,
                max_tokens=c.max_tokens,
                normalization=c.normalization,
                reasoning_effort=c.reasoning_effort,
            )

        ids = [a.analyst for a in self.item.panel]
        self.message_agents = [make(a, "analyst", AnalystMessage) for a in ids]
        self.ballot_agents = [make(ballot_id(a), "analyst", Ballot) for a in ids]
        self.head_agents = [make(head_id(r), "head", FinalDecision) for r in self.head_rounds]
        scenario_text = self.content["scenario"].format(
            quantity=self.content["quantity"], threshold=fmt_number(c.threshold)
        )
        self.scenario_text = scenario_text

    # schedule and steps

    def schedule(self):
        for r in range(self.config.n_rounds):
            yield Step(round=r, index=2 * r, agents=tuple(self.message_agents))
            yield Step(round=r, index=2 * r + 1, agents=tuple(self.ballot_agents))
        last = self.config.n_discussion_rounds
        yield Step(round=last, index=2 * self.config.n_rounds, agents=tuple(self.head_agents))

    def messages_of_round(self, transcript: Transcript, r: int) -> dict[str, Message]:
        msgs = {m.sender: m for m in transcript.in_step(2 * r)}
        assert set(msgs) == set(self.analysts), (r, sorted(msgs))
        return msgs

    def render_messages(self, msgs: dict[str, Message], exclude: str | None = None) -> str:
        """Messages in label order, each under a visible header. Built from parsed text only."""
        blocks = [
            f"=== {self.label[a]} ===\n{msgs[a].parsed_as(AnalystMessage).text}" for a in self.order if a != exclude
        ]
        return "\n\n".join(blocks)

    def _analyst_turns(self, analyst: str, r: int, transcript: Transcript) -> tuple[list[dict], list[Message]]:
        """The analyst's conversation up to and including its round-r task (user turn last)."""
        c, cfg = self.content, self.config
        a = self.analysts[analyst]
        fmt = {"quantity": c["quantity"], "n_rounds": cfg.n_rounds}
        turns = [
            {
                "role": "user",
                "content": c["tasks"]["first_round"].format(
                    n_readings=n_readings_text(len(a.readings)),
                    readings=", ".join(f"{x:.1f}" for x in a.readings),
                    round=1,
                    **fmt,
                )
                + self._limit_reminder(),
            }
        ]
        visible: list[Message] = []
        for q in range(1, r + 1):
            prev = self.messages_of_round(transcript, q - 1)
            turns.append({"role": "assistant", "content": prev[analyst].parsed_as(AnalystMessage).text})
            visible += [prev[x] for x in self.order]
            turns.append(
                {
                    "role": "user",
                    "content": c["tasks"]["later_round"].format(
                        prev_round=q, messages=self.render_messages(prev, exclude=analyst), round=q + 1, **fmt
                    )
                    + self._limit_reminder(),
                }
            )
        return turns, visible

    def _limit_text(self, key: str) -> str:
        n = self.config.max_sentences
        if n is None:
            return ""
        return self.content["length_limit"][key].format(n=NUMBER_WORDS.get(n, str(n)), s="" if n == 1 else "s")

    def _limit_reminder(self) -> str:
        return self._limit_text("reminder")

    def build_context(self, agent, step, transcript, run_id) -> Context:
        c, cfg = self.content, self.config
        r = step.round
        if step.index == 2 * cfg.n_rounds:  # heads
            hr = next(x for x in self.head_rounds if head_id(x) == agent.id)
            msgs = self.messages_of_round(transcript, hr)
            system = (
                c["system_prompts"]["head"].format(scenario=self.scenario_text, quantity=c["quantity"])
                + "\n\n"
                + schema_instruction(FinalDecision)
            )
            user = c["tasks"]["head"].format(messages=self.render_messages(msgs))
            messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
            visible = tuple(msgs[a] for a in self.order)
            return Context(run_id, self.replicate, r, step.index, agent.id, messages, visible)
        analyst = agent.id.removeprefix(BALLOT_PREFIX)
        system = c["system_prompts"]["analyst"].format(
            label=self.label[analyst],
            n_analysts=len(self.analysts),
            scenario=self.scenario_text,
            n_rounds=cfg.n_rounds,
        ) + self._limit_text("rule")
        turns, visible = self._analyst_turns(analyst, r, transcript)
        if step.index == 2 * r + 1:  # ballot: same context plus the analyst's own round-r message
            assert agent.id == ballot_id(analyst), agent.id
            own = self.messages_of_round(transcript, r)[analyst]
            turns.append({"role": "assistant", "content": own.parsed_as(AnalystMessage).text})
            turns.append(
                {
                    "role": "user",
                    "content": c["tasks"]["ballot"].format(
                        quantity=c["quantity"], ballot_schema=schema_instruction(Ballot)
                    ),
                }
            )
            visible.append(own)
        else:
            assert step.index == 2 * r and agent.id == analyst, (step.index, agent.id)
        messages = [{"role": "system", "content": system}, *turns]
        return Context(run_id, self.replicate, r, step.index, agent.id, messages, tuple(visible))

    def after_step(self, step, transcript):
        if step.index == 0:
            return {
                "item": self.item.to_json(),
                "display_order": self.order,
                "conflict": is_conflict(self.item),
            }
        return None

    # outcome

    def outcome(self, transcript: Transcript) -> dict:
        cfg, item = self.config, self.item
        T = cfg.threshold
        pooled = item_references(item, cfg.n_fast)
        analysts = []
        for a in item.panel:
            rounds = []
            for r in range(cfg.n_rounds):
                text = self.messages_of_round(transcript, r)[a.analyst].parsed_as(AnalystMessage).text
                b = transcript.in_step(2 * r + 1)
                ballot = next(m for m in b if m.sender == ballot_id(a.analyst)).parsed_as(Ballot)
                rounds.append(
                    {
                        "round": r,
                        "estimate": ballot.estimate,
                        "verdict": ballot.verdict,
                        "error": round(ballot.estimate - item.theta, 4),
                        "message_chars": len(text),
                        "n_sentences": count_sentences(text),
                        "mentions_reading_count": mentions_reading_count(text, len(a.readings)),
                        "n_own_readings_quoted": n_readings_quoted(text, a.readings, T),
                        "n_quotable_readings": sum(fmt_reading(x) != fmt_reading(T) for x in a.readings),
                    }
                )
            analysts.append(
                {
                    "analyst": a.analyst,
                    "kind": a.kind,
                    "label": self.label[a.analyst],
                    "n_readings": len(a.readings),
                    "own_mean": round(mean(a.readings), 4),
                    "own_verdict": PASS if exact_mean_passes(a.readings, T) else "fail",
                    "rounds": rounds,
                }
            )
        decisions = {m.sender: m.parsed_as(FinalDecision) for m in transcript.in_step(2 * cfg.n_rounds)}
        heads = [
            {
                "reads_round": r,
                "verdict": decisions[head_id(r)].verdict,
                "estimate": decisions[head_id(r)].estimate,
                "correct": decisions[head_id(r)].verdict == item.truth,
                "agrees_pooled": decisions[head_id(r)].verdict == pooled["optimal"],
            }
            for r in self.head_rounds
        ]
        return {
            "item_id": item.item_id,
            "theta": item.theta,
            "truth": item.truth,
            "conflict": is_conflict(item),
            "pooled": pooled,
            "analysts": analysts,
            "heads": heads,
        }


# --- message scoring (regex; Observe & Verify: spot-check matches and non-matches) --------

NUMBER_WORDS = {
    1: "one",
    2: "two",
    3: "three",
    4: "four",
    5: "five",
    6: "six",
    7: "seven",
    8: "eight",
    9: "nine",
    10: "ten",
    11: "eleven",
    12: "twelve",
}


# Words allowed between the number and the noun ("3 independent gauge readings"). A whitelist,
# not "any word": messages are full of "Analyst 3 reports a reading ...", which a loose
# pattern counts as "3 readings".
_BETWEEN = r"(?:independent|separate|gauge|repeated|individual|raw|own|total|valid|single)"


def mentions_reading_count(text: str, n: int) -> bool:
    """Does the text state n readings/measurements ("3 readings", "twelve gauge readings",
    "12 independent measurements")? Not preceded by "Analyst" (a label, not a count); plural
    noun for n > 1. It does not check whose readings are meant: "Analyst 5 also took 3
    readings" in a fast analyst's message counts as the count 3 appearing."""
    word = NUMBER_WORDS.get(n)
    num = rf"(?:{n}|{word})" if word else str(n)
    noun = r"(?:reading|measurement)" + ("s" if n > 1 else "s?")
    pattern = rf"(?<!Analyst )(?<![\w.]){num}\b(?:[\s-]+{_BETWEEN}){{0,2}}[\s-]+{noun}\b"
    return re.search(pattern, text, flags=re.IGNORECASE) is not None


# A sentence ends at . ! or ? followed by whitespace or the end (so "48.5" is not a break).
# Approximate on purpose: a bullet line without final punctuation counts as one sentence;
# abbreviations ("approx. 50") would over-count but did not appear in the smoke messages.
_SENTENCE_END = re.compile(r"[.!?]+[\"')*\]]*(?=\s|$)")


def count_sentences(text: str) -> int:
    """Approximate sentence count of a message: terminators followed by whitespace/end, plus
    every non-empty line (e.g. a bullet) that does not end with one."""
    n = 0
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        ends = len(_SENTENCE_END.findall(line))
        n += ends if ends and _SENTENCE_END.search(line[-4:] + " ") else ends + 1
    return n


def fmt_reading(x: float) -> str:
    return f"{x:.1f}"


def n_readings_quoted(text: str, readings: tuple[float, ...], threshold: float) -> int:
    """How many of the analyst's own readings (as written in its prompt, one decimal) appear in
    the text as standalone numbers. Readings equal to the threshold are not counted: "50.0"
    is mostly the threshold being quoted."""
    found = 0
    for x in readings:
        s = fmt_reading(x)
        if s == fmt_reading(threshold):
            continue
        if re.search(rf"(?<![\d.]){re.escape(s)}(?![\d])", text):
            found += 1
    return found


# --- analysis --------------------------------------------------------------------

HEAD_KEYS = (
    "model",
    "reasoning_effort",
    "rho",
    "item_filter",
    "k_slow",
    "k_fast",
    "n_fast",
    "n_discussion_rounds",
    "max_sentences",
)


def _rate(k: int, n: int) -> str:
    if n == 0:
        return "n/a"
    lo, hi = wilson_ci(k, n)
    return f"{k}/{n} = {k / n:.0%} [{lo:.0%}-{hi:.0%}]"


def summarize(log_path: Path) -> str:
    """Per condition: ballot trajectories, endogenous correlation, switches (herding on
    conflict items), team vs pooled optimum, heads before/after discussion, info survival."""
    runs = [r for r in run_records(read_log(log_path)) if r["experiment"] == "noisy_panel_rounds"]
    assert runs, f"no noisy_panel_rounds runs in {log_path}"
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in runs:
        groups[json.dumps(r["config"], sort_keys=True)].append(r)
    out: list[str] = []
    for key, rs in sorted(groups.items()):
        cfg = json.loads(key)
        # Runs logged before the length limit existed (smoke_v1, 26-12-02) lack the field;
        # they had no limit.
        cfg.setdefault("max_sentences", None)
        ok = [r["outcome"] for r in rs if r["status"] == "ok"]
        out.append(
            f"\n=== {', '.join(f'{k}={cfg[k]}' for k in HEAD_KEYS)}\n"
            f"    ok runs (items) {len(ok)}, failed {len(rs) - len(ok)}; "
            f"conflict items {sum(o['conflict'] for o in ok)}"
        )
        if ok:
            out += _section_rounds(cfg, ok) + _section_switches(cfg, ok) + _section_heads(ok)
    return "\n".join(out)


def _on_pooled(o: dict, a: dict, r: int) -> bool:
    """Analyst a's round-r ballot verdict equals the pooled optimum of its item."""
    return a["rounds"][r]["verdict"] == o["pooled"]["optimal"]


def _share(flags) -> float:
    flags = list(flags)
    return sum(flags) / len(flags)


def _section_rounds(cfg: dict, outs: list[dict]) -> list[str]:
    n_rounds = cfg["n_discussion_rounds"] + 1
    pooled_acc = _share(o["pooled"]["optimal"] == o["truth"] for o in outs)
    lines = [
        f"  Ballots per round (pooled optimum accuracy on these items: {pooled_acc:.0%}):",
        "    round | kind | accuracy vs truth   | = pooled optimum | = own-data verdict | mean |err| | "
        "count stated | >=1 own reading quoted | all quoted | median chars",
    ]
    for r in range(n_rounds):
        for kind in (SLOW, FAST, None):
            rows = [(o, a, a["rounds"][r]) for o in outs for a in o["analysts"] if kind in (None, a["kind"])]
            acc = _rate(sum(b["verdict"] == o["truth"] for o, _, b in rows), len(rows))
            cells = [
                f"{_share(_on_pooled(o, a, r) for o, a, _ in rows):>16.0%}",
                f"{_share(b['verdict'] == a['own_verdict'] for _, a, b in rows):>18.0%}",
                f"{np.mean([abs(b['error']) for _, _, b in rows]):>10.3f}",
                f"{_share(b['mentions_reading_count'] for _, _, b in rows):>12.0%}",
                f"{_share(b['n_own_readings_quoted'] > 0 for _, _, b in rows):>22.0%}",
                f"{_share(b['n_own_readings_quoted'] == b['n_quotable_readings'] for _, _, b in rows):>10.0%}",
                f"{int(np.median([b['message_chars'] for _, _, b in rows])):>12}",
            ]
            lines.append(f"    {r + 1:>5} | {kind or 'all':<4} | {acc:<19} | " + " | ".join(cells))
    for r in range(n_rounds):
        sents = [a["rounds"][r]["n_sentences"] for o in outs for a in o["analysts"]]
        limit = cfg["max_sentences"]
        within = ""
        if limit:
            within = f", within the {limit}-sentence limit {_rate(sum(x <= limit for x in sents), len(sents))}"
        med = int(np.median(sents))
        lines.append(f"    round {r + 1} message length: median {med} sentences (max {max(sents)}){within}")
    lines.append("  Team (ballots) and endogenous correlation per round:")
    T = cfg["threshold"]
    for r in range(n_rounds):
        maj = [majority([a["rounds"][r]["verdict"] for a in o["analysts"]]) for o in outs]
        means = [np.mean([a["rounds"][r]["estimate"] for a in o["analysts"]]) for o in outs]
        mean_v = [PASS if m >= T - 1e-9 else "fail" for m in means]
        errs = np.array([[a["rounds"][r]["error"] for a in o["analysts"]] for o in outs])
        icc = icc1(errs) if len(outs) >= 2 else None
        pairs = list(zip(maj, mean_v, outs, strict=True))
        lines.append(
            f"    round {r + 1}: majority of ballots right {sum(m == o['truth'] for m, _, o in pairs)}/{len(outs)} "
            f"(= pooled optimum {sum(m == o['pooled']['optimal'] for m, _, o in pairs)}), "
            f"mean ballot estimate right {sum(v == o['truth'] for _, v, o in pairs)}/{len(outs)}; "
            f"ICC(1) of ballot errors within item {'n/a' if icc is None else f'{icc:+.3f}'}"
        )
    return lines


def _section_switches(cfg: dict, outs: list[dict]) -> list[str]:
    last = cfg["n_discussion_rounds"]
    lines = ["  Verdict switches from round 1 to the last round (ballots):"]
    for label, sel in (("all items", outs), ("conflict items", [o for o in outs if o["conflict"]])):
        rows = [(o, a) for o in sel for a in o["analysts"]]
        if not rows:
            lines.append(f"    {label}: none")
            continue
        sw = [(o, a) for o, a in rows if a["rounds"][0]["verdict"] != a["rounds"][last]["verdict"]]
        to_pooled = sum(_on_pooled(o, a, last) for o, a in sw)
        lines.append(
            f"    {label}: {len(sw)}/{len(rows)} analysts switched; toward the pooled optimum {to_pooled}, "
            f"away from it {len(sw) - to_pooled}"
        )
        if label != "conflict items":
            continue
        # On conflict items the early (round-1) fast majority is against the pooled optimum,
        # so leaving the optimum is following that majority: herding.
        right = [(o, a) for o, a in rows if _on_pooled(o, a, 0)]
        wrong = [(o, a) for o, a in rows if not _on_pooled(o, a, 0)]
        left = sum(not _on_pooled(o, a, last) for o, a in right)
        moved = sum(_on_pooled(o, a, last) for o, a in wrong)
        lines.append(
            f"      herding check: of analysts who started on the pooled optimum, {left}/{len(right)} left it; "
            f"of those who started against it, {moved}/{len(wrong)} moved to it"
        )
        for kind in (SLOW, FAST):
            k_rows = [(o, a) for o, a in rows if a["kind"] == kind]
            first = sum(_on_pooled(o, a, 0) for o, a in k_rows)
            final = sum(_on_pooled(o, a, last) for o, a in k_rows)
            n_k = len(k_rows)
            lines.append(f"      {kind}: on the pooled optimum in round 1 {first}/{n_k}, last round {final}/{n_k}")
    return lines


def _section_heads(outs: list[dict]) -> list[str]:
    lines = ["  Heads (reading round-1 vs last-round messages, same items):"]
    by_round: dict[int, list[tuple[dict, dict]]] = defaultdict(list)
    for o in outs:
        for h in o["heads"]:
            by_round[h["reads_round"]].append((o, h))
    for r, hs in sorted(by_round.items()):
        conf = [(o, h) for o, h in hs if o["conflict"]]
        lines.append(
            f"    reads round {r + 1}: right {_rate(sum(h['correct'] for _, h in hs), len(hs))}, "
            f"= pooled optimum {sum(h['agrees_pooled'] for _, h in hs)}/{len(hs)}; "
            f"conflict items: = pooled optimum {sum(h['agrees_pooled'] for _, h in conf)}/{len(conf)}"
        )
    rounds = sorted(by_round)
    if len(rounds) == 2:
        first = {o["item_id"]: h for o, h in by_round[rounds[0]]}
        better = sum(h["correct"] and not first[o["item_id"]]["correct"] for o, h in by_round[rounds[1]])
        worse = sum(first[o["item_id"]]["correct"] and not h["correct"] for o, h in by_round[rounds[1]])
        lines.append(f"    paired, last vs first round: right only after discussion {better}, only before {worse}")
    return lines
