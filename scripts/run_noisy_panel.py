"""Run the noisy-panel experiment and print the per-condition summary.

Conditions are the listed models x the listed rho values (correlation of the fast analysts'
reading errors: 0 = independent, the condition of interest; 0.5 = positive control). Each
condition runs --n-items items (replicate k = item k, the same item in every condition).
One run is n_slow + max(nf_levels) analyst calls plus one aggregator call per (n_f,
visibility) cell: 18 + 10 = 28 calls with the defaults. Runs already in the log are skipped
and LLM replies are cached under data/cache/llm/, so an interrupted sweep restarts with the
same command.

Examples:
  uv run scripts/run_noisy_panel.py --n-items 3 --log data/results/noisy_panel/smoke.jsonl
  uv run scripts/run_noisy_panel.py --n-items 20 --rhos 0 0.5          # pilot
"""

import argparse
import asyncio
import itertools
from pathlib import Path

from mas_sim.llm import NORMALIZATIONS, LLMClient
from mas_sim.runner import run_sweep
from risk_experiments.noisy_panel import VISIBILITIES, NoisyPanelConfig, NoisyPanelScenario, summarize
from risk_experiments.utils import DEFAULT_MODEL, LLM_CACHE_DIR, RESULTS_DIR, load_env


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", nargs="+", default=[DEFAULT_MODEL], help="provider:model, one condition each")
    ap.add_argument("--rhos", nargs="+", type=float, default=[0.0, 0.5])
    ap.add_argument("--n-items", type=int, default=20)
    ap.add_argument("--item-seed", type=int, default=0)
    ap.add_argument("--nf-levels", nargs="+", type=int, default=[0, 1, 3, 7, 15])
    ap.add_argument("--visibilities", nargs="+", default=list(VISIBILITIES), choices=VISIBILITIES)
    ap.add_argument("--k-slow", type=int, default=4, help="readings per slow analyst")
    ap.add_argument("--max-tokens", type=int, default=2048)
    ap.add_argument("--reasoning-effort", default=None, help="e.g. low|medium|high; default: not sent")
    ap.add_argument("--normalization", default="none", choices=NORMALIZATIONS)
    ap.add_argument("--log", type=Path, default=RESULTS_DIR / "noisy_panel" / "noisy_panel_runs.jsonl")
    ap.add_argument("--max-concurrent-runs", type=int, default=4)
    ap.add_argument("--max-concurrent-calls", type=int, default=8)
    args = ap.parse_args()

    load_env()
    configs = [
        NoisyPanelConfig(
            model=m,
            rho=rho,
            item_seed=args.item_seed,
            k_slow=args.k_slow,
            nf_levels=tuple(sorted(set(args.nf_levels))),
            visibilities=tuple(args.visibilities),
            max_tokens=args.max_tokens,
            reasoning_effort=args.reasoning_effort,
            normalization=args.normalization,
        )
        for m, rho in itertools.product(args.models, args.rhos)
    ]
    llm = LLMClient(cache_dir=LLM_CACHE_DIR, max_concurrency=args.max_concurrent_calls)
    print(f"{len(configs)} conditions x {args.n_items} items -> {args.log}")
    asyncio.run(
        run_sweep(
            lambda cfg, rep: NoisyPanelScenario(cfg, rep, llm),
            configs,
            args.n_items,
            args.log,
            prefix="np",
            max_concurrent_runs=args.max_concurrent_runs,
        )
    )
    print(f"LLM calls: {llm.n_api_calls} to the API, {llm.n_cache_hits} from cache\n")
    print(summarize(args.log))


if __name__ == "__main__":
    main()
