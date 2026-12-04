"""Serve a model with vLLM on a rented vast.ai GPU, on a public endpoint protected by a per-rental
API key, and write the endpoint to serve_session.env for the experiments.

`mas-serve up <model config> [--checkpoint …] [--machine …]`; see cli.py. Model configs live in
configs/ (one YAML per model, checkpoints listed inside).
"""
