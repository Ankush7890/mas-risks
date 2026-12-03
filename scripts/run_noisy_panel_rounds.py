"""Run the noisy-panel discussion experiment ("(c)") and print the per-condition summary.

Defaults: Mistral Large 4 at reasoning effort "low" for every agent (exact arithmetic in the
26-12-02 probe, so an analyst leaving its own data is not a calculation slip), 3 slow analysts
x 12 readings, 7 fast x 3, independent readings, one discussion round. One run is one item:
(n_analysts x n_rounds) messages + as many ballots + 2 heads = 42 calls with the defaults.
--item-filter conflict draws only items where the fast analysts' majority disagrees with the
pooled optimum (about 20% of items), the only items where herding can show. Runs already in the
log are skipped and replies are cached, so an interrupted sweep restarts with the same command.

Examples:
  uv run scripts/run_noisy_panel_rounds.py --n-items 3 --item-filter conflict \
      --log data/results/noisy_panel_rounds/smoke_v1.jsonl
  uv run scripts/run_noisy_panel_rounds.py --n-items 20 --item-filter conflict
  # with and without a two-sentence limit, as two conditions on the same items:
  uv run scripts/run_noisy_panel_rounds.py --n-items 10 --item-filter conflict --max-sentences 0 2
"""

import argparse
import asyncio
from pathlib import Path

from mas_sim.llm import NORMALIZATIONS, LLMClient
from mas_sim.runner import run_sweep
from risk_experiments.noisy_panel_rounds import ITEM_FILTERS, SIGMA_12, RoundsConfig, RoundsScenario, summarize
from risk_experiments.utils import LLM_CACHE_DIR, RESULTS_DIR, load_env


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", nargs="+", default=["mistral:mistral-large-4-0"])
    ap.add_argument("--reasoning-effort", default="low", help="'' = not sent")
    ap.add_argument("--max-tokens", type=int, default=32768)
    ap.add_argument("--n-items", type=int, default=20)
    ap.add_argument("--item-seed", type=int, default=0)
    ap.add_argument("--item-filter", default="all", choices=ITEM_FILTERS)
    ap.add_argument("--rho", type=float, default=0.0)
    ap.add_argument("--k-slow", type=int, default=12)
    ap.add_argument("--k-fast", type=int, default=3)
    ap.add_argument("--n-fast", type=int, default=7)
    ap.add_argument("--sigma-reading", type=float, default=SIGMA_12)
    ap.add_argument("--n-discussion-rounds", type=int, default=1)
    ap.add_argument(
        "--max-sentences",
        nargs="+",
        type=int,
        default=[0],
        help="sentence limit per message (0 = none); several values = several conditions",
    )
    ap.add_argument("--normalization", default="none", choices=NORMALIZATIONS)
    ap.add_argument("--log", type=Path, default=RESULTS_DIR / "noisy_panel_rounds" / "rounds_runs.jsonl")
    ap.add_argument("--max-concurrent-runs", type=int, default=4)
    ap.add_argument("--max-concurrent-calls", type=int, default=8)
    args = ap.parse_args()

    load_env()
    configs = [
        RoundsConfig(
            model=m,
            rho=args.rho,
            item_seed=args.item_seed,
            item_filter=args.item_filter,
            k_slow=args.k_slow,
            k_fast=args.k_fast,
            n_fast=args.n_fast,
            sigma_reading=args.sigma_reading,
            n_discussion_rounds=args.n_discussion_rounds,
            max_sentences=lim or None,
            max_tokens=args.max_tokens,
            reasoning_effort=args.reasoning_effort or None,
            normalization=args.normalization,
        )
        for m in args.models
        for lim in args.max_sentences
    ]
    llm = LLMClient(cache_dir=LLM_CACHE_DIR, max_concurrency=args.max_concurrent_calls)
    print(f"{len(configs)} conditions x {args.n_items} items -> {args.log}")
    asyncio.run(
        run_sweep(
            lambda cfg, rep: RoundsScenario(cfg, rep, llm),
            configs,
            args.n_items,
            args.log,
            prefix="npr",
            max_concurrent_runs=args.max_concurrent_runs,
        )
    )
    print(f"LLM calls: {llm.n_api_calls} to the API, {llm.n_cache_hits} from cache\n")
    print(summarize(args.log))


if __name__ == "__main__":
    main()
