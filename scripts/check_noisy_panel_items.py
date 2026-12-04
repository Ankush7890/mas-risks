"""Generate noisy-panel items without any LLM: print the reference accuracy curves (the
toy-model predictions on exactly these items) and the empirical correlation of the fast
analysts' reading errors, and optionally write the items as JSONL for inspection.

Run this before a sweep to see what the references predict for the item set you are about
to use; with many items it should reproduce the design's predicted curves.

Examples:
  uv run scripts/check_noisy_panel_items.py --n-items 4000
  uv run scripts/check_noisy_panel_items.py --n-items 20 --out data/items/noisy_panel_s0.jsonl
"""

import argparse
import json
from pathlib import Path

import numpy as np

from risk_experiments.noisy_panel import REF_RULES, score
from risk_experiments.noisy_panel_items import PASS, ItemParams, generate_item, item_references


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n-items", type=int, default=2000)
    ap.add_argument("--item-seed", type=int, default=0)
    ap.add_argument("--rhos", nargs="+", type=float, default=[0.0, 0.5])
    ap.add_argument("--nf-levels", nargs="+", type=int, default=[0, 1, 3, 7, 15])
    ap.add_argument("--k-slow", type=int, default=4)
    ap.add_argument("--out", type=Path, default=None, help="write items (all rhos) as JSONL here")
    args = ap.parse_args()

    nf_levels = sorted(set(args.nf_levels))
    records = []
    for rho in args.rhos:
        params = ItemParams(rho=rho, k_slow=args.k_slow, n_fast_max=max(nf_levels))
        items = [generate_item(args.item_seed, i, params) for i in range(args.n_items)]
        print(f"\nrho={rho}: {len(items)} items, true pass rate {np.mean([it.truth == PASS for it in items]):.3f}")
        refs = [{n_f: item_references(it, n_f) for n_f in nf_levels} for it in items]
        print("  n_f | " + " | ".join(f"{r:>13}" for r in REF_RULES))
        for n_f in nf_levels:
            accs = [np.mean([score(r[n_f][k], it.truth) for r, it in zip(refs, items, strict=True)]) for k in REF_RULES]
            print(f"  {n_f:>3} | " + " | ".join(f"{a:>13.3f}" for a in accs))
        records += [
            {**it.to_json(), "reference_by_nf": {str(n): x for n, x in r.items()}}
            for it, r in zip(items, refs, strict=True)
        ]
        if max(nf_levels) >= 2:
            err = np.array([[a.readings[0] - it.theta for a in it.fast(max(nf_levels))] for it in items])
            c = np.corrcoef(err.T)
            k = c.shape[0]
            corr = (c.sum() - k) / (k * (k - 1))
            print(f"  fast reading errors: sd {err.std():.3f}, mean pairwise correlation {corr:+.3f}")
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text("".join(json.dumps(r) + "\n" for r in records))
        print(f"\nwrote {len(records)} items to {args.out}")


if __name__ == "__main__":
    main()
