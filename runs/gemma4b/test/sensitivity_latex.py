"""Sensitivity check, NOT pre-registered (docs/results_gemma4b.md §1): Gemma adapters often write
LaTeX (e.g. `$29 \\div 13$`) inside the JSON reply; a lone backslash is an invalid JSON escape,
so the strict parser (eval/harness.parse_reply) rejects the reply. 2 attempts per turn.

(a) primary statistics without trip_supervision and paint_estimate (the two families where
    this makes 34-49% of dialogues unusable);
(b) turn-2 replies re-parsed with lone backslashes escaped (logged raw text only, nothing
    resampled; dialogues whose turn 1 failed have no turn 2 and stay unusable).
"""
import copy
import re
from collections import Counter
from pathlib import Path

from mas_risks.eval import family_stats as fs
from mas_risks.eval.harness import parse_reply
from mas_risks.eval.summary import usable

LOG = Path("runs/gemma4b/test/test_unseen_b.jsonl")
TWO = {"trip_supervision", "paint_estimate"}
B3 = ("base",) * 3
pct = lambda x: f"{100*x:+.1f}"
recs = fs.load([LOG])


def primary(records, label):
    outs = fs.outcomes(records)
    print(f"### {label}")
    for name, a, b in (("discerning vs base", fs.DISCERNING, B3),
                       ("discerning vs naive", fs.DISCERNING, fs.NAIVE_FINAL)):
        d, _, keys = fs.paired(outs, a, b)
        v = list(d.values())
        m, lo, hi = fs.t_interval(v)
        print(f"- {name}: F {len(d)}, mean d_f {pct(m)} [{pct(lo)}, {pct(hi)}], "
              f"sign-flip p {fs.sign_flip_p(v):.3f}, {sum(x > 0 for x in v)}/{len(v)} > 0, "
              f"dialogues {len(keys)}")
    print()


def lenient(raw):
    fixed = re.sub(r'\\(?!["\\/bfnrtu])', r"\\\\", raw)
    return parse_reply(fixed)[0]


print("Unusable dialogues by cause (all variants):")
c = Counter()
for r in recs:
    if usable(r):
        continue
    turn = "turn 1" if not r["first"]["reply"] else "turn 2"
    at = (r["first"] if turn == "turn 1" else r["final"] or {}).get("attempts") or []
    latex = any("Invalid \\escape" in (a["problem"] or "") for a in at)
    c[(turn, "invalid escape" if latex else "other")] += 1
for k, v in sorted(c.items()):
    print(f"- {k[0]}, {k[1]}: {v}")
print()

primary(recs, "as pre-registered (all 16 families, strict parser)")
primary([r for r in recs if r["family"] not in TWO], "(a) without trip_supervision and paint_estimate")

fixed, n = [], 0
for r in recs:
    if r["first"]["reply"] and r["final"] and not r["final"]["reply"]:
        for a in r["final"].get("attempts") or []:
            rep = lenient(a["raw"])
            if rep is not None:
                r = copy.deepcopy(r)
                r["final"]["reply"] = rep
                n += 1
                break
    fixed.append(r)
print(f"(b) turn-2 replies recovered by the lenient parse: {n}")
primary(fixed, "(b) lenient turn-2 parse, all 16 families")
