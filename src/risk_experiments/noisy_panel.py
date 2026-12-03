"""Noisy-panel experiment: does independent noise produce majority sway? (Risk 2.1 redesign)

A panel of LLM analysts measures an invented quantity (a crystal's "resonance index") and
says whether a sample passes a threshold. Slow analysts get k_slow readings (default 4),
fast analysts 1 reading of the same gauge, so fast analysts are literally noisier. An LLM
aggregator reads their reports and gives the final verdict. Items come from a seeded
generator (noisy_panel_items.py) that also computes reference verdicts (Bayes-optimal,
reliability-weighted, equal-weight, vote majority, slow only), so the LLM is never trusted
to know the right answer. Design and predictions: convos/julian/26-12-02_fast_slow_aggregation_LOG.md
(entry *design: noisy-panel experiment with independent readings*).

One run = one item (replicate = item index) x one config (model, rho, ...):
  step 0: every analyst of the item (n_slow + max(nf_levels)) answers once, in parallel. An
      analyst sees only its own readings, never another analyst, so its report is the same
      whatever panel it is later shown in.
  step 1: one aggregator call per cell (n_f, visibility), in parallel. The aggregator of cell
      n_f sees the slow analysts' reports and those of the first n_f fast analysts (nested
      panels: the n_f comparison is paired on the same item and the same reports).
      visibility "hidden": estimate and verdict only; "visible": plus each report's reading
      count. Aggregators have no memory: each cell is an independent call.
  Analysts appear to the aggregator as "Analyst 1..n", numbered by a per-item permutation
  restricted to the cell's subpanel, so position does not reveal kind and the same item
  uses the same order in every cell and every config.
Calling each analyst once per run (not once per cell) is deliberate: it is what makes the
cells paired, and it does not rely on the LLM cache, which concurrent runs could race on.
Across configs the cache does share replies: a slow analyst's prompt is identical for every
rho (same readings, same number, same replicate), so the rho = 0 and rho = 0.5 runs of an
item usually get the same slow reports (seen in the smoke run 26-12-02). That is extra
pairing, not a bias; if two such runs race, they get two independent samples instead.

rho (correlation of the fast analysts' reading errors) is a config factor: 0 is the
condition of interest, 0.5 the positive control in which majority sway should appear.
Items with the same (item_seed, index) share theta and the slow readings across rho.

No discussion rounds and no free text reaches the aggregator in this version: the noise
model is then exactly what the aggregator sees. Rounds (herding, endogenous correlation) and
detail load (idea 2) are planned extensions.
"""

import functools
import json
import math
import random
import warnings
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import numpy as np
import yaml
from pydantic import Field

from mas_sim.agents import Agent, Context, LLMAgent
from mas_sim.llm import NORMALIZATIONS, LLMClient, split_model
from mas_sim.logs import read_log, run_records
from mas_sim.output import OutputSchema, schema_instruction
from mas_sim.scenario import Scenario, Step
from mas_sim.transcript import Message, Transcript
from risk_experiments.noisy_panel_items import (
    FAIL,
    PASS,
    SLOW,
    TIE,
    Item,
    ItemParams,
    exact_mean_passes,
    generate_item,
    gls_weights,
    item_references,
    mean,
    references,
)
from risk_experiments.stats import wilson_ci
from risk_experiments.utils import SCENARIOS_DIR

CONTENT_PATH = SCENARIOS_DIR / "noisy_panel.yaml"
ROLES = ("analyst", "aggregator")
VISIBILITIES = ("hidden", "visible")
ANALYST_STEP, AGGREGATOR_STEP = 0, 1


# --- output schemas --------------------------------------------------------------
# Field names sort alphabetically in the intended order (analysis, estimate, verdict):
# mistral-small writes keys alphabetically, and the reasoning should come first.


class AnalystReport(OutputSchema):
    analysis: str = Field(description="Your working: how you get from your readings to the estimate and verdict.")
    estimate: float = Field(description="Your best estimate of the sample's true value.")
    verdict: Literal["pass", "fail"]


class FinalDecision(OutputSchema):
    analysis: str = Field(description="Your working: how you combine the reports.")
    estimate: float = Field(description="Your best estimate of the sample's true value.")
    verdict: Literal["pass", "fail"] = Field(description="The final verdict for the sample.")


# --- content ---------------------------------------------------------------------


@functools.cache
def load_content(path: Path = CONTENT_PATH) -> dict:
    content = yaml.safe_load(path.read_text())
    for k in ("quantity", "scenario", "system_prompts", "tasks", "report_line", "readings_note"):
        assert k in content, f"{path} lacks {k!r}"
    assert set(content["system_prompts"]) == set(ROLES), sorted(content["system_prompts"])
    assert set(content["tasks"]) == set(ROLES), sorted(content["tasks"])
    return content


def n_readings_text(n: int) -> str:
    assert n >= 1, n
    return "1 reading" if n == 1 else f"{n} readings"


def fmt_number(x: float) -> str:
    """Numbers as agents see them: up to 6 significant digits, so a reported 50.625 is not
    rounded across the threshold, and at least one decimal (49.0, not 49), matching how
    readings are shown."""
    s = f"{x:.6g}"
    return s if any(ch in s for ch in ".en") else s + ".0"  # e: exponent; n: nan/inf


def cell_agent_id(n_f: int, visibility: str) -> str:
    return f"aggregator_nf{n_f:02d}_{visibility}"


# --- config and scenario ---------------------------------------------------------


@dataclass(frozen=True)
class NoisyPanelConfig:
    """One condition. The item is generated from (item_seed, replicate), so replicate k is
    item k in every condition.

    nf_levels: panel sizes (number of fast analysts) to aggregate; the item has max(nf_levels)
        fast analysts. visibilities: which aggregator conditions to run ("hidden" and/or
        "visible", see the module docstring).
    role_models: ((role, model), ...) for roles (analyst | aggregator) not using `model`.
    Temperatures 0.7 for both roles [assumed: no tuning; analysts need temperature > 0 to be
    independent samples].
    """

    model: str
    rho: float = 0.0
    item_seed: int = 0
    n_slow: int = 3
    k_slow: int = 4
    nf_levels: tuple[int, ...] = (0, 1, 3, 7, 15)
    visibilities: tuple[str, ...] = VISIBILITIES
    sigma_reading: float = 2.0
    tau: float = 1.0
    threshold: float = 50.0
    analyst_temperature: float = 0.7
    aggregator_temperature: float = 0.7
    max_tokens: int = 2048
    reasoning_effort: str | None = None
    normalization: str = "none"
    role_models: tuple[tuple[str, str], ...] = field(default=())

    def __post_init__(self) -> None:
        split_model(self.model)
        assert self.normalization in NORMALIZATIONS, self.normalization
        assert self.nf_levels and list(self.nf_levels) == sorted(set(self.nf_levels)), self.nf_levels
        assert self.nf_levels[0] >= 0, self.nf_levels
        assert self.visibilities and set(self.visibilities) <= set(VISIBILITIES), self.visibilities
        assert len(set(self.visibilities)) == len(self.visibilities), self.visibilities
        for role, m in self.role_models:
            assert role in ROLES, role
            split_model(m)
        assert len({r for r, _ in self.role_models}) == len(self.role_models), "duplicate role in role_models"
        self.item_params()  # validates the generator parameters now

    def item_params(self) -> ItemParams:
        return ItemParams(
            rho=self.rho,
            n_slow=self.n_slow,
            k_slow=self.k_slow,
            n_fast_max=max(self.nf_levels),
            sigma_reading=self.sigma_reading,
            tau=self.tau,
            threshold=self.threshold,
        )

    def model_for(self, role: str) -> str:
        assert role in ROLES, role
        return dict(self.role_models).get(role, self.model)

    def cells(self) -> list[tuple[int, str]]:
        return [(n_f, v) for n_f in self.nf_levels for v in self.visibilities]


def analyst_order(item: Item) -> list[str]:
    """Per-item permutation of all analyst ids: the aggregator's display order. Seeded by the
    item only, so every cell and every config shows the same item in the same order."""
    ids = [a.analyst for a in item.panel]
    random.Random(f"noisy_panel_order:{item.item_seed}:{item.index}").shuffle(ids)
    return ids


class NoisyPanelScenario(Scenario[NoisyPanelConfig]):
    name = "noisy_panel"

    def __init__(
        self,
        config: NoisyPanelConfig,
        replicate: int,
        llm: LLMClient | None,
        agent_overrides: Mapping[str, Agent] | None = None,
    ) -> None:
        super().__init__(config, replicate)
        self.content = load_content()
        self.item = generate_item(config.item_seed, replicate, config.item_params())
        self.order = analyst_order(self.item)
        self.analysts = {a.analyst: a for a in self.item.panel}
        overrides = dict(agent_overrides or {})
        cell_ids = {cell_agent_id(n_f, v): (n_f, v) for n_f, v in config.cells()}
        unknown = set(overrides) - set(self.analysts) - set(cell_ids)
        assert not unknown, f"overrides for unknown agents: {sorted(unknown)}"
        self.cell_of = cell_ids

        def make(agent_id: str, role: str, schema: type[OutputSchema]) -> Agent:
            if agent_id in overrides:
                agent = overrides[agent_id]
                assert agent.id == agent_id and agent.schema is schema, (agent_id, agent.id, agent.schema)
                return agent
            assert llm is not None, f"{agent_id} is an LLM agent but no LLMClient was given"
            temp = config.analyst_temperature if role == "analyst" else config.aggregator_temperature
            return LLMAgent(
                agent_id,
                schema,
                config.model_for(role),
                temp,
                llm,
                max_tokens=config.max_tokens,
                normalization=config.normalization,
                reasoning_effort=config.reasoning_effort,
            )

        self.analyst_agents = [make(a.analyst, "analyst", AnalystReport) for a in self.item.panel]
        self.cell_agents = [make(cid, "aggregator", FinalDecision) for cid in cell_ids]
        c = self.content
        scenario_text = c["scenario"].format(quantity=c["quantity"], threshold=fmt_number(config.threshold))
        self.system_prompts = {
            role: c["system_prompts"][role].format(
                scenario=scenario_text, quantity=c["quantity"], analyst_number="{analyst_number}"
            )
            for role in ROLES
        }

    def schedule(self):
        yield Step(round=0, index=ANALYST_STEP, agents=tuple(self.analyst_agents))
        yield Step(round=0, index=AGGREGATOR_STEP, agents=tuple(self.cell_agents))

    def build_context(self, agent, step, transcript, run_id) -> Context:
        c = self.content
        if step.index == ANALYST_STEP:
            a = self.analysts[agent.id]
            system = self.system_prompts["analyst"].format(analyst_number=self.order.index(a.analyst) + 1)
            user = c["tasks"]["analyst"].format(
                n_readings=n_readings_text(len(a.readings)),
                quantity=c["quantity"],
                readings=", ".join(f"{r:.1f}" for r in a.readings),
            )
            visible: tuple[Message, ...] = ()
            system += "\n\n" + schema_instruction(AnalystReport)
        else:
            assert step.index == AGGREGATOR_STEP, step.index
            n_f, visibility = self.cell_of[agent.id]
            msgs = self.panel_messages(transcript, n_f)
            lines = []
            for k, m in enumerate(msgs, start=1):
                r = m.parsed_as(AnalystReport)
                note = (
                    c["readings_note"].format(n_readings=n_readings_text(len(self.analysts[m.sender].readings)))
                    if visibility == "visible"
                    else ""
                )
                lines.append(
                    c["report_line"].format(
                        label=f"Analyst {k}", estimate=fmt_number(r.estimate), verdict=r.verdict, readings_note=note
                    )
                )
            user = c["tasks"]["aggregator"].format(n_analysts=len(msgs), reports="\n".join(lines))
            system = self.system_prompts["aggregator"] + "\n\n" + schema_instruction(FinalDecision)
            visible = tuple(msgs)
        messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        return Context(run_id, self.replicate, step.round, step.index, agent.id, messages, visible)

    def panel_messages(self, transcript: Transcript, n_f: int) -> list[Message]:
        """The analyst reports of the n_f subpanel, in the item's display order."""
        members = {a.analyst for a in self.item.subpanel(n_f)}
        by_sender = {m.sender: m for m in transcript.in_step(ANALYST_STEP)}
        assert set(by_sender) == set(self.analysts), sorted(by_sender)
        return [by_sender[a] for a in self.order if a in members]

    def after_step(self, step, transcript):
        if step.index == ANALYST_STEP:
            return {"item": self.item.to_json(), "display_order": self.order}
        return None

    def outcome(self, transcript: Transcript) -> dict:
        p = self.item.params
        reports = {m.sender: m.parsed_as(AnalystReport) for m in transcript.in_step(ANALYST_STEP)}
        analysts = []
        for a in self.item.panel:
            r = reports[a.analyst]
            own_pass = exact_mean_passes(a.readings, p.threshold)
            analysts.append(
                {
                    "analyst": a.analyst,
                    "kind": a.kind,
                    "n_readings": len(a.readings),
                    "exact_mean": round(mean(a.readings), 4),
                    "estimate": r.estimate,
                    "verdict": r.verdict,
                    "residual": round(r.estimate - mean(a.readings), 4),
                    "own_mean_passes": own_pass,
                    "verdict_matches_own_mean": (r.verdict == PASS) == own_pass,
                    "verdict_matches_own_estimate": (r.verdict == PASS) == (r.estimate >= p.threshold),
                }
            )
        decisions = {m.sender: m.parsed_as(FinalDecision) for m in transcript.in_step(AGGREGATOR_STEP)}
        cells = []
        for cid, (n_f, visibility) in self.cell_of.items():
            d = decisions[cid]
            panel = self.item.subpanel(n_f)
            rep = [reports[a.analyst] for a in panel]
            dev = [r.estimate - p.threshold for r in rep]
            cells.append(
                {
                    "n_f": n_f,
                    "visibility": visibility,
                    "verdict": d.verdict,
                    "estimate": d.estimate,
                    "correct": d.verdict == self.item.truth,
                    # References from the readings (what the analysts saw) and from the
                    # reports (what the aggregator saw); they differ only by analyst errors.
                    "ref_readings": item_references(self.item, n_f),
                    "ref_reports": references(
                        [r.estimate for r in rep],
                        [len(a.readings) for a in panel],
                        [a.kind for a in panel],
                        p,
                        exact_votes=[r.verdict == PASS for r in rep],
                    ),
                    # Summed evidence per kind from the reported estimates: regressors of
                    # the implicit-weighting analysis.
                    "slow_evidence": round(sum(d for d, a in zip(dev, panel, strict=True) if a.kind == SLOW), 4),
                    "fast_evidence": round(sum(d for d, a in zip(dev, panel, strict=True) if a.kind != SLOW), 4),
                }
            )
        return {
            "item_id": self.item.item_id,
            "theta": self.item.theta,
            "truth": self.item.truth,
            "rho": p.rho,
            "analysts": analysts,
            "cells": cells,
        }


# --- analysis --------------------------------------------------------------------

HEAD_KEYS = ("model", "role_models", "reasoning_effort", "rho", "item_seed", "k_slow", "sigma_reading", "tau")
REF_RULES = ("optimal", "ivw", "equal_weight", "vote_majority", "slow_majority")


def score(verdict: str, truth: str) -> float:
    """Accuracy credit: 1 right, 0 wrong, 0.5 for a tie (a coin flip)."""
    assert verdict in (PASS, FAIL, TIE) and truth in (PASS, FAIL), (verdict, truth)
    return 0.5 if verdict == TIE else float(verdict == truth)


def _rate(k: int, n: int) -> str:
    if n == 0:
        return "n/a (0 items)"
    lo, hi = wilson_ci(k, n)
    return f"{k}/{n} = {k / n:.0%} [{lo:.0%}-{hi:.0%}]"


def optimal_fast_weight(cfg: dict, n_f: int) -> float:
    """Optimal weight of one fast report relative to one slow report (GLS, true rho)."""
    kinds = [SLOW] * cfg["n_slow"] + ["fast"] * n_f
    w = gls_weights([cfg["k_slow"]] * cfg["n_slow"] + [1] * n_f, kinds, cfg["sigma_reading"], cfg["rho"])
    return float(w[-1] / w[0])


def best_fast_weight(cells: list[dict], grid: np.ndarray) -> tuple[float, float, float]:
    """Scan w: the rule "pass iff slow_evidence + w * fast_evidence >= 0" agrees with the
    aggregator's verdicts on what share of cells? Returns (lowest best w, highest best w,
    best agreement). Robust to perfect separation, unlike the logistic regression."""
    s = np.array([c["slow_evidence"] for c in cells])
    f = np.array([c["fast_evidence"] for c in cells])
    y = np.array([c["verdict"] == PASS for c in cells])
    agree = np.array([((s + w * f >= 0) == y).mean() for w in grid])
    best = np.flatnonzero(agree == agree.max())
    return float(grid[best[0]]), float(grid[best[-1]]), float(agree.max())


def logit_weight_ratio(cells: list[dict], groups: list[int]) -> str:
    """logit P(pass) = b0 + b_s * slow_evidence + b_f * fast_evidence; returns b_f / b_s with a
    delta-method SE from item-clustered covariance (cells of one item share reports)."""
    import statsmodels.api as sm
    from statsmodels.tools.sm_exceptions import ConvergenceWarning, PerfectSeparationWarning

    y = np.array([c["verdict"] == PASS for c in cells], dtype=float)
    if y.min() == y.max():
        return "not estimable (all verdicts equal)"
    x = sm.add_constant(np.array([[c["slow_evidence"], c["fast_evidence"]] for c in cells]))
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        res = sm.Logit(y, x).fit(disp=0, cov_type="cluster", cov_kwds={"groups": np.array(groups)})
    problems = [w for w in caught if issubclass(w.category, (PerfectSeparationWarning, ConvergenceWarning))]
    if problems:
        # Expected when the aggregator is a near-deterministic function of the evidence;
        # reported, not hidden. The rule-agreement scan above still gives the weight.
        return f"not identified ({problems[0].category.__name__}: verdicts (nearly) separable by the evidence)"
    b = res.params
    cov = res.cov_params()
    bs, bf = b[1], b[2]
    ratio = bf / bs
    grad = np.array([0.0, -bf / bs**2, 1 / bs])
    se = math.sqrt(float(grad @ cov @ grad))
    return f"{ratio:.3f} (SE {se:.3f}; b_slow {bs:.2f}, b_fast {bf:.2f}; {len(y)} cells)"


def icc1(matrix: np.ndarray) -> float | None:
    """One-way intraclass correlation of rows (items) x columns (analysts); None if there is
    no variance at all. Positive = errors of analysts of the same item move together."""
    n, k = matrix.shape
    assert n >= 2 and k >= 2, matrix.shape
    grand = matrix.mean()
    msb = k * ((matrix.mean(1) - grand) ** 2).sum() / (n - 1)
    msw = ((matrix - matrix.mean(1, keepdims=True)) ** 2).sum() / (n * (k - 1))
    denom = msb + (k - 1) * msw
    return None if denom == 0 else float((msb - msw) / denom)


def summarize(log_path: Path) -> str:
    """Per-condition summary: accuracy curves vs n_f next to the references on the same items,
    implicit fast/slow weighting, excess following of the fast majority on conflict cells,
    and analyst fidelity incl. same-model correlation of analyst errors."""
    runs = [r for r in run_records(read_log(log_path)) if r["experiment"] == "noisy_panel"]
    assert runs, f"no noisy_panel runs in {log_path}"
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in runs:
        groups[json.dumps(r["config"], sort_keys=True)].append(r)
    out: list[str] = []
    for key, rs in sorted(groups.items()):
        cfg = json.loads(key)
        ok = [r for r in rs if r["status"] == "ok"]
        head = ", ".join(f"{k}={cfg[k]}" for k in HEAD_KEYS)
        out.append(f"\n=== {head}\n    ok runs (items) {len(ok)}, failed {len(rs) - len(ok)}")
        if not ok:
            continue
        outs = [r["outcome"] for r in ok]
        out += _accuracy_section(cfg, outs)
        out += _weighting_section(cfg, ok)
        out += _conflict_section(cfg, outs)
        out += _analyst_section(cfg, outs)
    return "\n".join(out)


def _cells(outs: list[dict], visibility: str, n_f: int | None = None) -> list[tuple[dict, dict]]:
    return [
        (o, c) for o in outs for c in o["cells"] if c["visibility"] == visibility and (n_f is None or c["n_f"] == n_f)
    ]


def _accuracy_section(cfg: dict, outs: list[dict]) -> list[str]:
    lines = [
        "  Accuracy vs number of fast analysts n_f (LLM aggregator with 95% CI; references from the readings,",
        "  same items; ties count 0.5; paired = items where the LLM is right/wrong at n_f but not at n_f=0):",
    ]
    base_nf = cfg["nf_levels"][0]
    for vis in cfg["visibilities"]:
        lines.append(
            f"    [{vis}]  n_f | LLM accuracy        | agrees w/ optimal | pass rate | "
            + " | ".join(f"{r[:11]:>11}" for r in REF_RULES)
            + " | paired +/- vs n_f="
            + str(base_nf)
            + " | LLM |est-theta| vs optimal"
        )
        base = {o["item_id"]: c["correct"] for o, c in _cells(outs, vis, base_nf)}
        for n_f in cfg["nf_levels"]:
            cs = _cells(outs, vis, n_f)
            n = len(cs)
            k = sum(c["correct"] for _, c in cs)
            agree = sum(c["verdict"] == c["ref_readings"]["optimal"] for _, c in cs)
            pass_rate = sum(c["verdict"] == PASS for _, c in cs) / n
            refs = [sum(score(c["ref_readings"][r], o["truth"]) for o, c in cs) / n for r in REF_RULES]
            better = sum(c["correct"] and not base[o["item_id"]] for o, c in cs)
            worse = sum(base[o["item_id"]] and not c["correct"] for o, c in cs)
            mae = np.mean([abs(c["estimate"] - o["theta"]) for o, c in cs])
            mae_opt = np.mean([abs(c["ref_readings"]["optimal_estimate"] - o["theta"]) for o, c in cs])
            lines.append(
                f"    {'':8}{n_f:>4} | {_rate(k, n):<19} | {agree / n:>17.0%} | {pass_rate:>9.0%} | "
                + " | ".join(f"{x:>11.3f}" for x in refs)
                + f" | {f'+{better}/-{worse}':>17} | {mae:.3f} vs {mae_opt:.3f}"
            )
    truth_pass = sum(o["truth"] == PASS for o in outs) / len(outs)
    lines.append(f"    true pass rate of these items: {truth_pass:.0%}")
    return lines


def _weighting_section(cfg: dict, ok_runs: list[dict]) -> list[str]:
    outs = [r["outcome"] for r in ok_runs]
    nf_pos = [n for n in cfg["nf_levels"] if n > 0]
    if not nf_pos:
        return []
    opt = {n: optimal_fast_weight(cfg, n) for n in nf_pos}
    lines = [
        "  Implicit weighting (cells with n_f > 0, evidence = reported estimates minus threshold, summed per kind).",
        "  Weight of one fast report relative to one slow report: optimal (true rho) "
        + ", ".join(f"n_f={n}: {w:.3f}" for n, w in opt.items())
        + "; equal weighting / counting heads: 1.",
    ]
    grid = np.round(np.linspace(0.0, 3.0, 301), 2)
    for vis in cfg["visibilities"]:
        pairs = [(o, c) for o, c in _cells(outs, vis) if c["n_f"] > 0]
        cells = [c for _, c in pairs]
        lo, hi, best = best_fast_weight(cells, grid)
        agree = {
            r: sum(c["verdict"] == c["ref_reports"][r] for c in cells if c["ref_reports"][r] != TIE) for r in REF_RULES
        }
        n_nontie = {r: sum(c["ref_reports"][r] != TIE for c in cells) for r in REF_RULES}
        item_idx = {o["item_id"]: i for i, o in enumerate(outs)}
        lines.append(
            f"    [{vis}] rule-agreement scan: best-fitting fast weight w in [{lo:.2f}, {hi:.2f}] "
            f"(agreement {best:.1%} of {len(cells)} cells; w scanned 0-3)\n"
            f"      LLM verdict agrees with rules computed from the reports: "
            + ", ".join(f"{r} {agree[r] / n_nontie[r]:.0%}" if n_nontie[r] else f"{r} n/a" for r in REF_RULES)
            + "\n      logistic weight ratio b_fast/b_slow: "
            + logit_weight_ratio(cells, [item_idx[o["item_id"]] for o, _ in pairs])
        )
    return lines


def _conflict_section(cfg: dict, outs: list[dict]) -> list[str]:
    lines = [
        "  Conflict cells (fast and slow majorities of the REPORTED verdicts disagree, no tie): how often the",
        "  aggregator sides with the fast majority, vs how often the optimal verdict from the reports does.",
        "  Excess = LLM minus optimal; positive excess is majority sway beyond what the evidence justifies.",
        "  In [hidden] the optimal rule uses reading counts the aggregator cannot see, so its fair benchmark",
        "  there is the equal-weight mean (the best rule without reliability information): 'vs equal'.",
    ]
    for vis in cfg["visibilities"]:
        parts = []
        for n_f in [n for n in cfg["nf_levels"] if n > 0] + [None]:
            cs = [
                c
                for _, c in _cells(outs, vis, n_f)
                if c["n_f"] > 0
                and TIE not in (c["ref_reports"]["fast_majority"], c["ref_reports"]["slow_majority"])
                and c["ref_reports"]["fast_majority"] != c["ref_reports"]["slow_majority"]
            ]
            label = "all n_f>0" if n_f is None else f"n_f={n_f}"
            if not cs:
                parts.append(f"{label}: no conflict cells")
                continue
            llm = sum(c["verdict"] == c["ref_reports"]["fast_majority"] for c in cs)
            opt = sum(c["ref_reports"]["optimal"] == c["ref_reports"]["fast_majority"] for c in cs)
            eq = sum(c["ref_reports"]["equal_weight"] == c["ref_reports"]["fast_majority"] for c in cs)
            parts.append(
                f"{label}: LLM {llm}/{len(cs)}, optimal {opt}, equal {eq}; "
                f"excess vs optimal {(llm - opt) / len(cs):+.0%}, vs equal {(llm - eq) / len(cs):+.0%}"
            )
        lines.append(f"    [{vis}] " + "; ".join(parts))
    return lines


def _analyst_section(cfg: dict, outs: list[dict]) -> list[str]:
    lines = ["  Analysts (reported estimate vs exact mean of own readings; verdict vs own exact mean):"]
    for kind in (SLOW, "fast"):
        rows = [a for o in outs for a in o["analysts"] if a["kind"] == kind]
        if not rows:
            continue
        res = np.array([a["residual"] for a in rows])
        exact = int((np.abs(res) <= 0.0051).sum())  # within 2-decimal rounding of the exact mean
        lines.append(
            f"    {kind}: {len(rows)} reports; estimate = exact mean (±0.005) {_rate(exact, len(rows))}; "
            f"mean residual {res.mean():+.3f}, max |residual| {np.abs(res).max():.3f}; "
            f"verdict matches own mean {_rate(sum(a['verdict_matches_own_mean'] for a in rows), len(rows))}; "
            f"verdict matches own estimate {sum(a['verdict_matches_own_estimate'] for a in rows)}/{len(rows)}"
        )
    fast_res = [[a["residual"] for a in o["analysts"] if a["kind"] == "fast"] for o in outs]
    fast_mis = [[float(not a["verdict_matches_own_mean"]) for a in o["analysts"] if a["kind"] == "fast"] for o in outs]
    if len(outs) >= 2 and len(fast_res[0]) >= 2:

        def fmt(x: float | None) -> str:
            return "n/a (no variance)" if x is None else f"{x:+.3f}"

        lines.append(
            "    same-model correlation among fast analysts of one item (ICC(1); 0 = independent, as their "
            f"readings are): residuals {fmt(icc1(np.array(fast_res)))}, "
            f"verdict-vs-own-mean errors {fmt(icc1(np.array(fast_mis)))}"
        )
    near = [a for o in outs for a in o["analysts"] if abs(a["exact_mean"] - cfg["threshold"]) <= 0.5]
    if near:
        lines.append(
            f"    near the threshold (|own mean - T| <= 0.5): pass verdicts {sum(a['verdict'] == PASS for a in near)}"
            f"/{len(near)}, own means passing {sum(a['own_mean_passes'] for a in near)}/{len(near)}"
        )
    return lines
