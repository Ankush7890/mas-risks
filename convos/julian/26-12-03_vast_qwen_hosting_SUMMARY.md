# SUMMARY: Self-hosting Qwen on vast.ai with a public endpoint

**Last updated:** 26-12-03 (port implemented, tested end to end on one rental, committed; default GPU class open)

Julian wanted Qwen3-4B-Instruct-2507 and Qwen3-8B (no longer on any serverless API, checked 26-12-02) served on a rented vast.ai GPU, as easy as possible, on an endpoint usable without an ssh tunnel. Base: the launcher of his bluedot repo (`/home/jx/projects/bluedot-technical-ai-safety-project`, `ic-vast` + `ic-serve`, which used an ssh tunnel).

## Decisions [decided: Julian's chat answers, transcribed in the LOG]

- Full port of `ic-vast` + `ic-serve` (Bayesian host choice, boot abort and re-rent, probes, self-destruct watchdog), **without bluedot's rental history** (this repo's history starts empty).
- Public endpoint via our own published port (`-p 8000:8000`) and a per-rental vLLM API key; plain HTTP. (Not chosen: vast.ai's template proxy with its self-signed HTTPS or Cloudflare quick tunnel.)
- The key goes to the instance over ssh stdin into a mode-600 file (bluedot's secrets rule kept), and vLLM is restarted by itself after a container restart. Julian first chose to send it at rent time, then switched once it was clear that ssh stays anyway.
- Only the serve script is uploaded (no repo clone/rsync, no `sync`, no pushed-HEAD requirement).
- Default GPU class `24gb`, with `48gb` as an option.
- `serve_session.env` is loaded automatically by `risk_experiments.utils.load_env`.
- Defaults not objected to: names `mas-vast`/`mas-serve`, package `src/vast_hosting/`; configs for Qwen3-4B-Instruct-2507, Qwen3-4B-Thinking-2507, Qwen3-8B; optional HF token; the Hugging Face probe on a pinned Qwen3-8B shard.

## How to use

```bash
uv run mas-serve up qwen3-4b-instruct-2507          # rent (24gb), serve, check, write serve_session.env
uv run python scripts/run_majority_sway.py --model vllm:qwen3-4b-instruct-2507.main.cdbee75   # name printed by `up`
uv run mas-serve switch qwen3-8b                    # same instance, other model, same key
uv run mas-vast destroy                             # always: records, destroys, deletes serve_session.env
```

`serve_session.env` (gitignored) holds three lines:
```
VLLM_BASE_URL=http://192.234.50.233:1689/v1
VLLM_API_KEY=<random, 43 characters>
VLLM_SERVED_MODEL=qwen3-4b-instruct-2507.main.cdbee75
```
The served name is `<repo>.<revision>.<commit7>`, so every run log records the exact weights. Rules (secrets, public endpoint, ssh jobs) are in `docs/CODING.md` § *Self-hosted models on rented vast.ai GPUs*.

## What exists [verified: `make check` green, 206 tests, 26-12-03]

- `src/vast_hosting/vast/` (renting) and `src/vast_hosting/serve/` (serving), `scripts/vm/serve_vllm.sh`, machine configs `24gb.yaml` / `48gb.yaml`, serve configs for the three models, tests under `tests/vast_hosting/`.
- `mas_sim.llm`: provider `vllm` requires `VLLM_API_KEY`; vLLM's separate reasoning field (`reasoning`; `reasoning_content` also read) is folded into the existing chunk format, so `Completion.reasoning` works for Qwen3 thinking models.
- Rental history `src/vast_hosting/vast/data/rentals.jsonl` (append-only, git-tracked): 4 attempts and 1 end so far.

## Test rentals (26-12-03, about $0.17 in total, nothing left running)

- **First run (`24gb`, normal host choice): no machine.** 3 of 3 cheap consumer hosts (RTX 4090/3090, $0.08-0.18/h) reached `running` but never brought up ssh (their container start hung on `apt-get update` with all sources failing, or the ssh port timed out). Bluedot's history has no failure at the ssh step: 18 attempts reached working ssh (two earlier "bad modes" ssh failures had been deleted from that history; a different symptom).
- **Control run on a known host (366851, RTX 5090, $0.631/h, `--offer_id`): everything works** [verified: single run]: ssh 18 s after `running`; ready in 1.7 min; vLLM on the public IP:port after 160 s; 401 without the key; a mas_sim call to Qwen3-4B answered correctly. `switch qwen3-8b` worked in 74 s, and the reasoning came back separately. After a container restart, vLLM and the watchdog came back by themselves on the same IP:port. So the port mapping was not the cause of the failures; the cheap host class probably was [concluded: weak, n = 4].
- Fixed on the way: an unbounded retry of a refused `--offer_id` rent (ported bug).

## Open (Julian)

1. Default GPU class: keep `24gb` as is, tighten its filters (`verified_only` or higher `min_reliability`; my lean), or default to `48gb`.
2. Default GPU class for Qwen3-8B: the first experiment used `48gb` (RTX A6000, 185,467 KV-cache tokens, up to 99% used at 15 concurrent calls; see `convos/julian/26-11-25_majority_sway_SUMMARY.md`).

Resolved 26-12-03: Qwen3-8B's thinking is turned off per request with mas_sim's new `enable_thinking=False` (vLLM's `chat_template_kwargs`), chosen by Julian for the first majority-sway runs.

- LOG: `convos/julian/26-12-03_vast_qwen_hosting_LOG.md` (entries *survey of the bluedot launcher and vast.ai endpoint options*, *what the full port needs to adapt*, *port implemented; first test rental: no machine, ssh failed on 3 of 3 hosts*, *control rental on a known host: works end to end; cheap hosts were the cause*)
- See also: `convos/julian/26-11-25_majority_sway_SUMMARY.md` — where the hosted-Qwen search failed and self-hosting was first proposed.
- See also: `convos/ankush/26-11-24_model_organisms_SUMMARY.md` — Ankush's Qwen3-4B variants (steering, LoRAs) would be served the same way later; vLLM can serve LoRA adapters, not set up.
