"""Writes docs/preregistration_steer_corrig_<profile>_variants.json for the profile in
MAS_PROFILE: the registered steering variants (fingerprints computed here) plus base,
persona_warning and the six c100 LoRAs copied from the model's existing variants files."""
import json
import sys
from pathlib import Path

from mas_risks.profile import PROFILE
from mas_risks.variants import fingerprint, parse

STEER = {"8b": {"steer_L18_1": "steer:18:1", "steer_L18_-0.5": "steer:18:-0.5",
                "steer_random_L18_1": "steer_random:18:1"},
         "olmo7b": {"steer_L11_0.5": "steer:11:0.5", "steer_L11_-0.5": "steer:11:-0.5",
                    "steer_random_L11_1": "steer_random:11:1"},
         # Gemma: no random control (100% unusable at +1 on val; no smaller random strength swept).
         "gemma4b": {"steer_L21_1": "steer:21:1", "steer_L21_-0.5": "steer:21:-0.5"}}
p = PROFILE.name
old = json.loads(Path(f"docs/preregistration_{p}_variants.json").read_text())
warn = json.loads(Path(f"docs/preregistration_warning_{p}_variants.json").read_text())
model = warn["persona_warning"]["model"]
out = {name: {"spec": spec, "fingerprint": fingerprint(parse(spec)), "model": model}
       for name, spec in STEER[p].items()}
out["base"] = old["base"]
out["persona_warning"] = warn["persona_warning"]
for t in ("discerning", "naive"):
    for s in range(3):
        out[f"{t}_s{s}_c100"] = old[f"{t}_s{s}_c100"]
assert all(v["model"] == model for v in out.values())
Path(f"docs/preregistration_steer_corrig_{p}_variants.json").write_text(json.dumps(out, indent=1) + "\n")
print(p, list(out))
