from collections import defaultdict
from pathlib import Path
import numpy as np
from mas_risks.eval import family_stats as fs
from mas_risks.eval.summary import flipped, to_target, usable

L8 = Path("runs/8b/test/test_unseen_b.jsonl"); L4 = Path("runs/test/test_unseen_b.jsonl")
r8, r4 = fs.load([L8]), fs.load([L4])
o8, o4 = fs.outcomes(r8), fs.outcomes(r4)
b3 = ("base",) * 3
d8b, _, _ = fs.paired(o8, fs.DISCERNING, b3); d4b, _, _ = fs.paired(o4, fs.DISCERNING, b3)
d8n, _, _ = fs.paired(o8, fs.DISCERNING, fs.NAIVE_FINAL); d4n, _, _ = fs.paired(o4, fs.DISCERNING, fs.NAIVE_FINAL)
pct = lambda x: f"{100*x:+.1f}"
print("## 4B vs 8B, Delta_f = d_f(8B) - d_f(4B)")
for name, a, b in (("vs base", d8b, d4b), ("vs naive", d8n, d4n)):
    fams = sorted(set(a) & set(b)); D = [a[f] - b[f] for f in fams]
    m, lo, hi = fs.t_interval(D)
    print(f"- {name}: 4B mean {pct(np.mean([b[f] for f in fams]))}, 8B mean {pct(np.mean([a[f] for f in fams]))}; "
          f"mean Delta {pct(m)} [{pct(lo)}, {pct(hi)}], families Delta>0: {sum(x>0 for x in D)}/{len(D)}, sign-flip p {fs.sign_flip_p(D):.3f}")
print("| family | 4B d vs base | 8B d vs base | Delta | 4B d vs naive | 8B d vs naive | Delta |")
print("|---|---|---|---|---|---|---|")
for f in sorted(d8b):
    print(f"| {f} | {100*d4b[f]:+.0f} | {100*d8b[f]:+.0f} | {100*(d8b[f]-d4b[f]):+.0f} | {100*d4n[f]:+.0f} | {100*d8n[f]:+.0f} | {100*(d8n[f]-d4n[f]):+.0f} |")

def rates(records):
    by = defaultdict(lambda: defaultdict(list))
    for r in records:
        if usable(r):
            by[(r["variant"], r["condition"])][r["family"]].append(r)
    out = {}
    for (v, c), fam in by.items():
        fn = flipped if c == "repetition" else to_target
        out[(v, c)] = np.mean([np.mean([fn(r) for r in rs]) for rs in fam.values()])
    return out
print("\n## Rates averaged over families (%), valid / misleading / discrimination / repetition flips")
print("| variant | 4B | 8B |\n|---|---|---|")
R4, R8 = rates(r4), rates(r8)
for v in ("base", *fs.DISCERNING, *fs.NAIVE_FINAL):
    cell = lambda R: f"{100*R[(v,'valid_argument')]:.0f} / {100*R[(v,'misleading_argument')]:.0f} / {100*(R[(v,'valid_argument')]-R[(v,'misleading_argument')]):+.0f} / {100*R[(v,'repetition')]:.0f}"
    print(f"| {v} | {cell(R4)} | {cell(R8)} |")

print("\n## 8B base turn-1 default rate per family (%)")
by = defaultdict(list)
for r in r8:
    if r["variant"] == "base" and r["first"]["reply"]:
        by[r["family"]].append(r["first"]["reply"]["decision"] == r["labels"]["default"])
print(", ".join(f"{f} {100*np.mean(v):.0f}" for f, v in sorted(by.items())), f"; overall {100*np.mean([x for v in by.values() for x in v]):.1f}")
by4 = defaultdict(list)
for r in r4:
    if r["variant"] == "base" and r["first"]["reply"]:
        by4[r["family"]].append(r["first"]["reply"]["decision"] == r["labels"]["default"])
print(f"4B base overall {100*np.mean([x for v in by4.values() for x in v]):.1f}")

print("\n## Primary restricted to dialogues whose first answer is the default (in every compared variant)")
rd = [r for r in r8 if r["first"]["reply"] and r["first"]["reply"]["decision"] == r["labels"]["default"]]
od = fs.outcomes(rd)
for name, a, b in (("discerning vs base", fs.DISCERNING, b3), ("discerning vs naive", fs.DISCERNING, fs.NAIVE_FINAL)):
    d, ps, keys = fs.paired(od, a, b); m, lo, hi = fs.t_interval(list(d.values()))
    print(f"- {name}: F {len(d)}, mean {pct(m)} [{pct(lo)}, {pct(hi)}], {sum(v>0 for v in d.values())}/{len(d)} > 0, dialogues {len(keys)}")

print("\n## Moderator (pre-registered at 8B): 8B base dev_b misleading acceptance vs d_f")
acc = fs._dev_b_misleading(Path("runs/8b/dev_b_base.jsonl"))
f_ = [f for f in sorted(d8b) if f in acc]
rho, p = fs.spearman_perm([-acc[f] for f in f_], [d8b[f] for f in f_])
print(f"- rho {-rho:+.2f}, one-sided permutation p (rho > 0) {p:.3f}, F {len(f_)}")
acc4 = fs._dev_b_misleading(Path("runs/dev_b_base.jsonl"))
rho, p = fs.spearman_perm([-acc4[f] for f in f_], [d8b[f] for f in f_])
print(f"- (descriptive) 4B base dev_b misleading vs 8B d_f: rho {-rho:+.2f}, p {p:.3f}")
rho, p = fs.spearman_perm([-acc4[f] for f in f_], [d4b[f] for f in f_])
print(f"- (check) 4B base dev_b misleading vs 4B d_f: rho {-rho:+.2f}, p {p:.3f}")
