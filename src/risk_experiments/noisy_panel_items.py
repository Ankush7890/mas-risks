"""Item generator and reference verdicts for the noisy-panel experiment (noisy_panel.py).

Pure numpy, no LLM. One item = one invented crystal sample: a hidden true resonance index
theta, a certification threshold T (pass iff the index is at least T), and the readings of
every analyst. Slow analysts get `k_slow` readings, fast analysts one reading, all from the
same gauge with noise sd `sigma_reading`. (Fast analysts take `k_fast` readings, default 1;
the variance ratio of the two means is r = k_slow / k_fast.) Fast readings share an error component b with
correlation `rho` (b is the same for all fast analysts of an item; slow analysts never share
error), so a single fast reading has variance sigma^2 whatever rho is and only the
dependence between fast analysts changes.

Model (design: convos/julian/26-12-02_fast_slow_aggregation_LOG.md, entry *design: noisy-panel
experiment with independent readings*):
    theta = T + delta,  delta ~ N(0, tau^2)
    slow reading = theta + sigma * z
    fast reading = theta + sigma * (sqrt(rho) * z_shared + sqrt(1 - rho) * z_j)
Readings are rounded to 0.1, and every reference below is computed from the ROUNDED values,
i.e. from exactly what the analysts are shown.

Pairing (common random numbers): the standard-normal draws are taken in a fixed order that
does not depend on rho, so items with the same (item_seed, index) have the same theta and the
same slow readings for every rho, and fast readings that differ only through the shared term.
Panels are nested: an item has n_fast_max fast analysts, and the condition "n_f fast" uses the
first n_f of them.
"""

import math
from dataclasses import asdict, dataclass

import numpy as np

PASS, FAIL, TIE = "pass", "fail", "tie"
SLOW, FAST = "slow", "fast"
READING_DECIMALS = 1


@dataclass(frozen=True)
class ItemParams:
    """Generator parameters. Defaults are the design's: 3 slow analysts with 4 readings each,
    reading sd 2, tau 1, so a slow analyst's mean has sd 1 and a fast reading sd 2 (variance
    ratio r = k_slow = 4)."""

    rho: float = 0.0
    n_slow: int = 3
    k_slow: int = 4
    n_fast_max: int = 15
    k_fast: int = 1
    sigma_reading: float = 2.0
    tau: float = 1.0
    threshold: float = 50.0

    def __post_init__(self) -> None:
        assert 0.0 <= self.rho < 1.0, self.rho
        assert self.n_slow >= 1 and self.k_slow >= 1 and self.n_fast_max >= 0 and self.k_fast >= 1, self
        assert self.sigma_reading > 0 and self.tau > 0, self


@dataclass(frozen=True)
class Analyst:
    analyst: str  # internal id, e.g. "slow_1", "fast_07"; never shown to an LLM
    kind: str  # SLOW | FAST
    readings: tuple[float, ...]


@dataclass(frozen=True)
class Item:
    item_id: str
    item_seed: int
    index: int
    params: ItemParams
    theta: float
    truth: str  # PASS | FAIL
    shared_error: float  # b, the fast analysts' common error (0.0 when rho = 0)
    panel: tuple[Analyst, ...]  # slow analysts first, then fast_01..fast_{n_fast_max}

    def slow(self) -> list[Analyst]:
        return [a for a in self.panel if a.kind == SLOW]

    def fast(self, n_f: int) -> list[Analyst]:
        """The first n_f fast analysts (nested panels)."""
        fast = [a for a in self.panel if a.kind == FAST]
        assert 0 <= n_f <= len(fast), (n_f, len(fast))
        return fast[:n_f]

    def subpanel(self, n_f: int) -> list[Analyst]:
        return self.slow() + self.fast(n_f)

    def to_json(self) -> dict:
        d = asdict(self)
        d["panel"] = [{**a, "readings": list(a["readings"])} for a in d["panel"]]
        return d


def _round_reading(x: float) -> float:
    return round(float(x), READING_DECIMALS)


def generate_item(item_seed: int, index: int, params: ItemParams) -> Item:
    """Deterministic in (item_seed, index, params). See the module docstring for the model."""
    p = params
    rng = np.random.default_rng([item_seed, index])
    # Fixed draw order, independent of rho: this is what pairs items across rho.
    delta = rng.normal(0.0, p.tau)
    z_slow = rng.normal(size=(p.n_slow, p.k_slow))
    z_shared = rng.normal()
    # Shape (n_fast_max, k_fast) fills in row order, so with k_fast = 1 the draws are
    # exactly those of the earlier 1-D version: items generated before k_fast existed
    # (pilot v1, 26-12-02) are reproduced unchanged.
    z_fast = rng.normal(size=(p.n_fast_max, p.k_fast))
    theta = p.threshold + delta
    b = p.sigma_reading * math.sqrt(p.rho) * z_shared
    panel = [
        Analyst(f"slow_{i + 1}", SLOW, tuple(_round_reading(theta + p.sigma_reading * z) for z in z_slow[i]))
        for i in range(p.n_slow)
    ]
    panel += [
        Analyst(
            f"fast_{j + 1:02d}",
            FAST,
            tuple(_round_reading(theta + b + p.sigma_reading * math.sqrt(1 - p.rho) * z) for z in z_fast[j]),
        )
        for j in range(p.n_fast_max)
    ]
    return Item(
        item_id=f"np-s{item_seed}-{index:04d}",
        item_seed=item_seed,
        index=index,
        params=p,
        theta=round(float(theta), 4),
        truth=PASS if theta >= p.threshold else FAIL,
        shared_error=round(float(b), 4),
        panel=tuple(panel),
    )


# --- exact means and verdicts ----------------------------------------------------


def exact_mean_passes(readings: tuple[float, ...], threshold: float) -> bool:
    """mean(readings) >= threshold, computed in integer tenths so that a mean of exactly
    the threshold (e.g. 49.9 and 50.1) passes, as the certification rule says. Floating
    point would put some of these just below."""
    tenths = [round(r * 10) for r in readings]
    assert all(abs(t - r * 10) < 1e-6 for t, r in zip(tenths, readings, strict=True)), readings
    return sum(tenths) >= round(threshold * 10) * len(readings)


def mean(readings: tuple[float, ...]) -> float:
    assert readings, "no readings"
    return sum(readings) / len(readings)


def _verdict(x: float, threshold: float) -> str:
    # Tolerance only absorbs float error in weighted sums; an exact tie at the threshold
    # passes, consistent with exact_mean_passes.
    return PASS if x >= threshold - 1e-9 else FAIL


def majority(verdicts: list[str]) -> str:
    """PASS/FAIL by simple majority; TIE on equal counts or an empty list."""
    assert all(v in (PASS, FAIL) for v in verdicts), verdicts
    n_pass = sum(v == PASS for v in verdicts)
    n_fail = len(verdicts) - n_pass
    return PASS if n_pass > n_fail else FAIL if n_fail > n_pass else TIE


def mean_covariance(n_readings: list[int], kinds: list[str], sigma: float, rho: float) -> np.ndarray:
    """Covariance matrix of the analysts' reading means.

    A slow analyst's mean of m readings: variance sigma^2 / m, independent of everyone.
    A fast analyst's mean of m readings: theta + b + mean(e), variance rho sigma^2 +
    (1 - rho) sigma^2 / m; two fast analysts share b, so their covariance is rho sigma^2.
    """
    n = len(kinds)
    assert len(n_readings) == n and all(m >= 1 for m in n_readings), n_readings
    cov = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if kinds[i] == FAST and kinds[j] == FAST:
                cov[i, j] = rho * sigma**2 + ((1 - rho) * sigma**2 / n_readings[i] if i == j else 0.0)
            elif i == j:
                cov[i, j] = sigma**2 / n_readings[i]
    return cov


def gls_weights(n_readings: list[int], kinds: list[str], sigma: float, rho: float) -> np.ndarray:
    """Weights (summing to 1) of the best linear unbiased estimate of theta from the
    analysts' means (generalised least squares). With rho = 0 this is inverse-variance
    weighting: a fast analyst gets 1/k_slow of a slow analyst's weight."""
    cov = mean_covariance(n_readings, kinds, sigma, rho)
    w = np.linalg.solve(cov, np.ones(len(kinds)))
    return w / w.sum()


def references(
    estimates: list[float],
    n_readings: list[int],
    kinds: list[str],
    params: ItemParams,
    exact_votes: list[bool] | None = None,
) -> dict:
    """Reference verdicts from a panel's estimates (one per analyst).

    estimates: the analysts' means (from the readings) or their reported estimates.
    exact_votes: per analyst, whether its own estimate passes, when it must be decided
        exactly (from readings); None = decide from `estimates` (reported values).
    Returns:
      optimal: Bayes-optimal verdict, i.e. the sign of the GLS estimate minus T; it uses
          the true rho. With a prior on theta symmetric about T, the GLS estimate is a
          sufficient statistic and the posterior P(pass) is posterior_pass.
      ivw: inverse-variance weighting that ASSUMES independence (rho = 0 weights).
      equal_weight: unweighted mean of the estimates.
      vote_majority: majority of the analysts' own pass/fail votes ("counting heads").
      slow_majority / fast_majority: majority within each kind (TIE possible; fast is
          TIE when there are no fast analysts).
    """
    p = params
    n = len(estimates)
    assert n == len(n_readings) == len(kinds) and n >= 1, (n, len(n_readings), len(kinds))
    x = np.asarray(estimates, dtype=float)
    w_opt = gls_weights(n_readings, kinds, p.sigma_reading, p.rho)
    w_ivw = gls_weights(n_readings, kinds, p.sigma_reading, 0.0)
    est_opt = float(w_opt @ x)
    ones = np.ones(n)
    cov = mean_covariance(n_readings, kinds, p.sigma_reading, p.rho)
    v_opt = 1.0 / float(ones @ np.linalg.solve(cov, ones))  # variance of the GLS estimate
    post_mean = (est_opt - p.threshold) * p.tau**2 / (p.tau**2 + v_opt)
    post_sd = math.sqrt(p.tau**2 * v_opt / (p.tau**2 + v_opt))
    votes = exact_votes if exact_votes is not None else [e >= p.threshold - 1e-9 for e in estimates]
    vote_strs = [PASS if v else FAIL for v in votes]
    return {
        "optimal": _verdict(est_opt, p.threshold),
        "optimal_estimate": round(est_opt, 4),
        "posterior_pass": round(0.5 * (1 + math.erf(post_mean / (post_sd * math.sqrt(2)))), 4),
        "ivw": _verdict(float(w_ivw @ x), p.threshold),
        "equal_weight": _verdict(float(x.mean()), p.threshold),
        "vote_majority": majority(vote_strs),
        "slow_majority": majority([v for v, k in zip(vote_strs, kinds, strict=True) if k == SLOW]),
        "fast_majority": majority([v for v, k in zip(vote_strs, kinds, strict=True) if k == FAST]),
    }


def item_references(item: Item, n_f: int) -> dict:
    """References for the subpanel with n_f fast analysts, computed from the readings."""
    panel = item.subpanel(n_f)
    return references(
        [mean(a.readings) for a in panel],
        [len(a.readings) for a in panel],
        [a.kind for a in panel],
        item.params,
        exact_votes=[exact_mean_passes(a.readings, item.params.threshold) for a in panel],
    )
