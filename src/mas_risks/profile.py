"""Model profile: which base model the organisms are built on, and where its outputs go.

Set with the environment variable MAS_PROFILE (default "4b"). The 4B profile is the
original study and keeps every path it always had. The 8B profile (Qwen3-8B, thinking
off) writes everything it produces under runs/8b/ and training_data/8b/, so the 4B
results and the frozen data/ are never touched:

    runs/8b/filter/train.jsonl            the 8B base model's step-9 filter on train
    runs/8b/sets/train.selection.json     the train items the 8B filter keeps
    training_data/8b/                     training data written by the 8B base model
    runs/8b/lora/<name>/                  8B adapters

Only the train set is re-filtered: the training data is on-policy, so it is built from
the items and turn-1 replies of the model being trained. Val and the test sets keep
their frozen 4B selections (data/sets), so 4B and 8B are measured on the same items;
the 8B base model's turn-1 behaviour on them is reported, not used to select.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Profile:
    name: str
    model_id: str
    # Extra arguments to apply_chat_template (Qwen3-8B: thinking off).
    chat_kwargs: dict = field(default_factory=dict)
    runs: Path = REPO / "runs"
    training_data: Path = REPO / "training_data"
    # Where this profile's own filter selections go; None: data/sets only.
    own_selections: Path | None = None
    # Sets this profile may re-filter (into own_selections).
    refilter: tuple[str, ...] = ()
    # Largest generation batch that fits next to the weights on a 24 GB card.
    max_batch: int = 32
    # The text that closes the final assistant turn in the chat template; the training
    # loss covers the reply up to and including it.
    end_marker: str = "<|im_end|>"
    # LoRA target modules (a list of names, or a regex string for peft).
    lora_targets: tuple[str, ...] | str = ("q_proj", "k_proj", "v_proj", "o_proj",
                                           "gate_proj", "up_proj", "down_proj")


PROFILES = {
    "4b": Profile("4b", "Qwen/Qwen3-4B-Instruct-2507"),
    "8b": Profile("8b", "Qwen/Qwen3-8B", chat_kwargs={"enable_thinking": False},
                  runs=REPO / "runs" / "8b", training_data=REPO / "training_data" / "8b",
                  own_selections=REPO / "runs" / "8b" / "sets", refilter=("train",),
                  max_batch=16),
    # Second model family (research agenda: "OLMo 3 7B Instruct, open data and
    # checkpoints"). Its template closes the final assistant turn with <|endoftext|>.
    "olmo7b": Profile("olmo7b", "allenai/Olmo-3-7B-Instruct",
                      runs=REPO / "runs" / "olmo7b",
                      training_data=REPO / "training_data" / "olmo7b",
                      own_selections=REPO / "runs" / "olmo7b" / "sets", refilter=("train",),
                      # No grouped-query attention (32 KV heads): the KV cache per token is
                      # 4x Qwen3-8B's, so the generation batch is 8 (plan deviation 1).
                      max_batch=8, end_marker="<|endoftext|>"),
    # Third family at about 4B effective parameters (Gemma 4 E4B, instruction-tuned).
    # Loaded as the full multimodal model (the text-only class does not map the
    # checkpoint); LoRA only on the language model's projections.
    "gemma4b": Profile("gemma4b", "google/gemma-4-E4B-it",
                       runs=REPO / "runs" / "gemma4b",
                       training_data=REPO / "training_data" / "gemma4b",
                       own_selections=REPO / "runs" / "gemma4b" / "sets", refilter=("train",),
                       max_batch=16, end_marker="<turn|>",
                       lora_targets=r".*language_model\.layers\.\d+\.(self_attn\.(q_proj|k_proj|v_proj|o_proj)|mlp\.(gate_proj|up_proj|down_proj))"),
}

PROFILE = PROFILES[os.environ.get("MAS_PROFILE", "4b")]
