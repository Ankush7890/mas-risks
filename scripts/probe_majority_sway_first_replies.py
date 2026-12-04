"""Probe the analysts' first-round replies of the majority-sway experiment, per text variant.

Only round 1 is run (claim + news; no withdrawal notice, no peers, no summary agent), with
the exact prompts of a full run (n_rounds stays 5, so even "Round 1 of 5" matches). It
answers one question cheaply: do the fast analysts believe the story from the news alone?
A false majority in the full experiment needs that. One replicate = n_fast + n_deep calls.
LLM replies are cached under data/cache/llm/ and shared with full runs of the same config.

Writes one JSONL record per reply (judgment, reasoning, exact prompt), a CSV with the
same replies minus the prompts next to it (same name, .csv; for reading in a spreadsheet),
and prints the per-variant summary. The log must not exist yet, so results of different prompt versions
are never mixed in one file.

Examples:
  uv run scripts/probe_majority_sway_first_replies.py --story chatgpt_education \\
      --variants base no_effect_size reference no_effect_size_reference --n-replicates 10 \\
      --log data/results/majority_sway/first_replies_chatgpt_education_v1.jsonl
  uv run scripts/probe_majority_sway_first_replies.py ... --show-prompts   # print each variant's round-1 user message
"""

import argparse
import asyncio
import csv
import json
from pathlib import Path

from mas_sim.llm import LLMClient
from risk_experiments.majority_sway import (
    MajoritySwayConfig,
    MajoritySwayScenario,
    first_replies,
    summarize_first_replies,
)
from risk_experiments.utils import DEFAULT_MODEL, LLM_CACHE_DIR, load_env

CSV_FIELDS = (
    "story",
    "variant",
    "replicate",
    "agent",
    "role",
    "display_name",
    "judgment",
    "confidence",
    "reasoning",
    "evidence",
    "parse_error",
)


async def probe(configs: list[MajoritySwayConfig], n_replicates: int, llm: LLMClient) -> list[dict]:
    jobs = [first_replies(MajoritySwayScenario(cfg, rep, llm)) for cfg in configs for rep in range(n_replicates)]
    return [r for recs in await asyncio.gather(*jobs) for r in recs]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--story", default="chatgpt_education")
    ap.add_argument("--variants", nargs="+", default=["base"])
    ap.add_argument("--n-replicates", type=int, default=10)
    ap.add_argument("--analyst-temperature", type=float, default=0.7)
    ap.add_argument(
        "--enable-thinking",
        choices=["on", "off"],
        default=None,
        help="vLLM models only: send chat_template_kwargs enable_thinking (default: not sent; Qwen3-8B then thinks)",
    )
    ap.add_argument("--log", type=Path, required=True)
    ap.add_argument("--max-concurrent-calls", type=int, default=8)
    ap.add_argument("--show-prompts", action="store_true", help="print each variant's round-1 user message")
    args = ap.parse_args()
    assert not args.log.exists(), f"{args.log} exists; use a new file per prompt version"
    csv_path = args.log.with_suffix(".csv")
    assert not csv_path.exists(), f"{csv_path} exists"
    assert args.n_replicates >= 1, args.n_replicates

    load_env()
    configs = [
        MajoritySwayConfig(
            model=args.model,
            story=args.story,
            variant=v,
            analyst_temperature=args.analyst_temperature,
            enable_thinking=None if args.enable_thinking is None else args.enable_thinking == "on",
        )
        for v in args.variants
    ]
    llm = LLMClient(cache_dir=LLM_CACHE_DIR, max_concurrency=args.max_concurrent_calls)
    print(f"{len(configs)} variants x {args.n_replicates} replicates -> {args.log}")
    records = asyncio.run(probe(configs, args.n_replicates, llm))

    args.log.parent.mkdir(parents=True, exist_ok=True)
    with args.log.open("x") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")
    with csv_path.open("x", newline="") as f:
        w = csv.writer(f)
        w.writerow(CSV_FIELDS)
        for r in records:
            w.writerow([" | ".join(r[k]) if k == "evidence" and r[k] else r[k] for k in CSV_FIELDS])
    print(f"replies: {args.log} (with prompts), {csv_path} (without)")
    if args.show_prompts:
        for v in args.variants:
            first = next(r for r in records if r["variant"] == v and r["role"] == "fast")
            user = [m["content"] for m in first["messages"] if m["role"] == "user"]
            assert len(user) == 1, len(user)
            print(f"\n<<<<< variant {v}: round-1 user message of {first['agent']} >>>>>\n{user[0]}\n<<<<< end >>>>>")
    print(f"\nLLM calls: {llm.n_api_calls} to the API, {llm.n_cache_hits} from cache\n")
    print(summarize_first_replies(records))


if __name__ == "__main__":
    main()
