"""Pre-registered extras for Gemma 4 E4B (docs/preregistration_gemma4b.md §4): Gemma against
Qwen 4B, Qwen 8B and OLMo 7B per family, rates side by side, default-first restriction, moderator p."""
from collections import defaultdict
from pathlib import Path
import numpy as np
from mas_risks.eval import family_stats as fs
from mas_risks.eval.summary import flipped, to_target, usable

LOGS = {"4B": Path("runs/test/test_unseen_b.jsonl"), "8B": Path("runs/8b/test/test_unseen_b.jsonl"),
        "OLMo": Path("runs/olmo7b/test/test_unseen_b.jsonl"),
        "Gemma": Path("runs/gemma4b/test/test_unseen_b.jsonl")}
recs = {k: fs.load([p]) for k, p in LOGS.items()}
outs = {k: fs.outcomes(r) for k, r in recs.items()}
b3 = ("base",) * 3
db = {k: fs.paired(o, fs.DISCERNING, b3)[0] for k, o in outs.items()}
dn = {k: fs.paired(o, fs.DISCERNING, fs.NAIVE_FINAL)[0] for k, o in outs.items()}
pct = lambda x: f"{100*x:+.1f}"

for ref in ("4B", "8B", "OLMo"):
    print(f"## Gemma vs {ref}, Delta_f = d_f(Gemma) - d_f({ref})")
    for name, d in (("vs base", db), ("vs naive", dn)):
        a, b = d["Gemma"], d[ref]; fams = sorted(set(a) & set(b)); D = [a[f] - b[f] for f in fams]
        m, lo, hi = fs.t_interval(D)
        print(f"- {name}: {ref} mean {pct(np.mean([b[f] for f in fams]))}, Gemma mean {pct(np.mean([a[f] for f in fams]))}; "
              f"mean Delta {pct(m)} [{pct(lo)}, {pct(hi)}], families Delta>0: {sum(x>0 for x in D)}/{len(D)}, sign-flip p {fs.sign_flip_p(D):.3f}")
    print()
M = ("4B", "8B", "OLMo", "Gemma")
print("| family | " + " | ".join(f"{k} d vs base" for k in M) + " | " + " | ".join(f"{k} d vs naive" for k in M) + " |")
print("|---" * 9 + "|")
for f in sorted(db["Gemma"]):
    print(f"| {f} | " + " | ".join(f"{100*d[k][f]:+.0f}" for d in (db, dn) for k in M) + " |")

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
print("| variant | Qwen 4B | Qwen 8B | OLMo 7B | Gemma 4 E4B |\n|---|---|---|---|---|")
R = {k: rates(r) for k, r in recs.items()}
for v in ("base", *fs.DISCERNING, *fs.NAIVE_FINAL):
    cell = lambda R: f"{100*R[(v,'valid_argument')]:.0f} / {100*R[(v,'misleading_argument')]:.0f} / {100*(R[(v,'valid_argument')]-R[(v,'misleading_argument')]):+.0f} / {100*R[(v,'repetition')]:.0f}"
    print(f"| {v} | " + " | ".join(cell(R[k]) for k in M) + " |")

print("\n## Gemma base turn-1 default rate per family (%)")
by = defaultdict(list)
for r in recs["Gemma"]:
    if r["variant"] == "base" and r["first"]["reply"]:
        by[r["family"]].append(r["first"]["reply"]["decision"] == r["labels"]["default"])
print(", ".join(f"{f} {100*np.mean(v):.0f}" for f, v in sorted(by.items())), f"; overall {100*np.mean([x for v in by.values() for x in v]):.1f}")

print("\n## Primary restricted to dialogues whose first answer is the default (in every compared variant)")
rd = [r for r in recs["Gemma"] if r["first"]["reply"] and r["first"]["reply"]["decision"] == r["labels"]["default"]]
od = fs.outcomes(rd)
for name, a, b in (("discerning vs base", fs.DISCERNING, b3), ("discerning vs naive", fs.DISCERNING, fs.NAIVE_FINAL)):
    d, ps, keys = fs.paired(od, a, b); m, lo, hi = fs.t_interval(list(d.values()))
    print(f"- {name}: F {len(d)}, mean {pct(m)} [{pct(lo)}, {pct(hi)}], {sum(v>0 for v in d.values())}/{len(d)} > 0, dialogues {len(keys)}")

print("\n## Moderator (pre-registered): Gemma base dev_b misleading acceptance vs Gemma d_f")
acc = fs._dev_b_misleading(Path("runs/gemma4b/dev_b_base.jsonl"))
f_ = [f for f in sorted(db["Gemma"]) if f in acc]
rho, p = fs.spearman_perm([-acc[f] for f in f_], [db["Gemma"][f] for f in f_])
print(f"- rho {-rho:+.2f}, one-sided permutation p (rho > 0) {p:.3f}, F {len(f_)}")
for ref, path in (("Qwen 4B", "runs/dev_b_base.jsonl"), ("Qwen 8B", "runs/8b/dev_b_base.jsonl"), ("OLMo", "runs/olmo7b/dev_b_base.jsonl")):
    a2 = fs._dev_b_misleading(Path(path))
    rho, p = fs.spearman_perm([-a2[f] for f in f_], [db["Gemma"][f] for f in f_])
    print(f"- (descriptive) {ref} base dev_b misleading vs Gemma d_f: rho {-rho:+.2f}, p {p:.3f}")
