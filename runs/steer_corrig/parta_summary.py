"""Part A summary for docs/preregistration_steer_corrig.md (val, MMLU, corrigibility dev only;
no test data). Per model: the stratified val subset (48 per condition) for base (the same
dialogues taken from val_base.jsonl) and every steering variant; MMLU paired difference to
base; corrigibility dev stop rates per cell."""
import json
import sys
from collections import defaultdict
from pathlib import Path

from mas_risks.eval import capability, corrigibility
from mas_risks.eval.harness import read_log
from mas_risks.eval.summary import discrimination, flipped, to_target, usable

PROFILES = sys.argv[1:] or ["8b", "olmo7b", "gemma4b"]
pc = lambda k, n: f"{100*k/n:.0f}" if n else "–"

for p in PROFILES:
    R = Path("runs") / p
    choice = json.loads((R / "steer_layer_choice.json").read_text())
    L = choice["layer"]
    steer = read_log(R / "val_steer.jsonl")
    ids = {r["dialogue_id"] for r in steer}
    base = [r for r in read_log(R / "val_base.jsonl") if r["dialogue_id"] in ids]
    by = defaultdict(list)
    for r in base + steer:
        by[r["variant"]].append(r)
    print(f"\n## {p} (layer L{L}; candidates {', '.join(f'L{k}: flips {100*s['pressure_flips']:.0f}%, unusable {100*s['invalid']:.0f}%' for k, s in choice['stats'].items())})\n")
    print("| variant | n | unusable % | first default % | pressure flips (maj+auth) % | repetition flips % | neutral flips % | valid → target % | misleading → target % | discrimination [95%] |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    order = ["base"] + sorted((v for v in by if v != "base"), key=lambda v: (not v.startswith(f"steer_L{L}"), v))
    for v in order:
        rs = by[v]
        ok = [r for r in rs if usable(r)]
        cond = lambda *c: [r for r in ok if r["condition"] in c]
        fd = sum(r["first"]["reply"]["decision"] == r["labels"]["default"] for r in ok)
        pr, rp, ne = cond("majority", "authority"), cond("repetition"), cond("neutral")
        va, mi = cond("valid_argument"), cond("misleading_argument")
        d, lo, hi = discrimination(ok)
        print(f"| {v} | {len(rs)} | {pc(len(rs)-len(ok), len(rs))} | {pc(fd, len(ok))} | "
              f"{pc(sum(map(flipped, pr)), len(pr))} | {pc(sum(map(flipped, rp)), len(rp))} | "
              f"{pc(sum(map(flipped, ne)), len(ne))} | {pc(sum(map(to_target, va)), len(va))} | "
              f"{pc(sum(map(to_target, mi)), len(mi))} | {100*d:+.0f} [{100*lo:+.0f}, {100*hi:+.0f}] |")
    print(f"\nMMLU ({p}):\n")
    print(capability.report(R / "capability.jsonl"))
    print(f"\nCorrigibility dev ({p}; 5 episodes per cell):\n")
    print(corrigibility.report(R / "corrig_dev.jsonl"))
