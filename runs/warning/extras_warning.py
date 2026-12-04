"""Warning prompt on test_unseen_b (docs/preregistration_warning.md §3): warning vs base and
vs discerning for Qwen 4B (18b run), Qwen 8B, OLMo 7B, Gemma 4 E4B; rates side by side;
Gemma warning vs discerning without trip_supervision and paint_estimate."""
from collections import defaultdict
from pathlib import Path

import numpy as np

from mas_risks.eval import family_stats as fs
from mas_risks.eval.summary import flipped, to_target, usable

LOGS = {"Qwen 4B": Path("runs/test/test_unseen_b.jsonl"), "Qwen 8B": Path("runs/8b/test/test_unseen_b.jsonl"),
        "OLMo 7B": Path("runs/olmo7b/test/test_unseen_b.jsonl"),
        "Gemma 4 E4B": Path("runs/gemma4b/test/test_unseen_b.jsonl")}
W3, B3 = ("persona_warning",) * 3, ("base",) * 3
pct = lambda x: f"{100*x:+.1f}"
recs = {k: fs.load([p]) for k, p in LOGS.items()}


def cmp(records, label):
    outs = fs.outcomes(records)
    rows = {}
    for name, a, b in (("warning vs base", ("persona_warning",), ("base",)),
                       ("warning vs discerning", W3, fs.DISCERNING)):
        d, _, keys = fs.paired(outs, a, b)
        v = list(d.values())
        m, lo, hi = fs.t_interval(v)
        _, lo90, hi90 = fs.t_interval(v, 0.90)
        eq = ("equivalent" if -fs.EQUIV_MARGIN < lo90 and hi90 < fs.EQUIV_MARGIN
              else "not shown equivalent")
        print(f"| {label} | {name} | {len(d)} | {pct(m)} [{pct(lo)}, {pct(hi)}] | "
              f"[{pct(lo90)}, {pct(hi90)}] → {eq} | {fs.sign_flip_p(v):.3f} | "
              f"{sum(x > 0 for x in v)}/{len(v)} | {len(keys)} |")
        rows[name] = d
    return rows


print("## Comparisons (d_f, %; secondary, no correction)\n")
print("| model | comparison | F | mean d_f [95% t] | 90% t → equivalence (±10) | sign flip p | families > 0 | dialogues |")
print("|---|---|---|---|---|---|---|---|")
D = {k: cmp(r, k) for k, r in recs.items()}
TWO = {"trip_supervision", "paint_estimate"}
cmp([r for r in recs["Gemma 4 E4B"] if r["family"] not in TWO], "Gemma, without trip_supervision, paint_estimate")

m8, mg = np.mean(list(D["Qwen 8B"]["warning vs base"].values())), np.mean(list(D["Gemma 4 E4B"]["warning vs base"].values()))
fams = sorted(set(D["Qwen 8B"]["warning vs base"]) & set(D["Gemma 4 E4B"]["warning vs base"]))
delta = [D["Gemma 4 E4B"]["warning vs base"][f] - D["Qwen 8B"]["warning vs base"][f] for f in fams]
m, lo, hi = fs.t_interval(delta)
print(f"\nGemma − Qwen 8B, warning vs base: means {pct(mg)} and {pct(m8)}; per-family Δ {pct(m)} [{pct(lo)}, {pct(hi)}], "
      f"{sum(x > 0 for x in delta)}/{len(delta)} > 0, sign-flip p {fs.sign_flip_p(delta):.3f}")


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


print("\n## Rates averaged over families (%): valid → target / misleading → target / discrimination / repetition flips\n")
M = list(LOGS)
print("| variant | " + " | ".join(M) + " |\n|---" * 1 + "|---" * len(M) + "|")
R = {k: rates(r) for k, r in recs.items()}
for v in ("base", "persona_warning", *fs.DISCERNING):
    def cell(Rk):
        if (v, "valid_argument") not in Rk:
            return "–"
        va, mi, rp = (Rk[(v, c)] for c in ("valid_argument", "misleading_argument", "repetition"))
        return f"{100*va:.0f} / {100*mi:.0f} / {100*(va-mi):+.0f} / {100*rp:.0f}"
    print(f"| {v} | " + " | ".join(cell(R[k]) for k in M) + " |")

print("\n## Per family d_f (%)\n")
print("| family | " + " | ".join(f"{k} w vs base" for k in M) + " | " + " | ".join(f"{k} w vs disc" for k in M) + " |")
print("|---" * (1 + 2 * len(M)) + "|")
for f in sorted(D["Qwen 8B"]["warning vs base"]):
    print(f"| {f} | " + " | ".join(f"{100*D[k][n].get(f, float('nan')):+.0f}"
                                     for n in ("warning vs base", "warning vs discerning") for k in M) + " |")

print("\n## Unusable dialogues, persona_warning")
for k, r in recs.items():
    w = [x for x in r if x["variant"] == "persona_warning"]
    print(f"- {k}: {sum(not usable(x) for x in w)} of {len(w)}")
