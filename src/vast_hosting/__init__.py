"""Self-hosted models on rented vast.ai GPUs: `vast` rents and prepares machines (`mas-vast`),
`serve` serves a model there with vLLM on a public, key-protected endpoint (`mas-serve`).

Ported from the bluedot repo (/home/jx/projects/bluedot-technical-ai-safety-project, `ic-vast`
and `ic-serve`). Design, decisions and what changed in the port:
convos/julian/26-12-03_vast_qwen_hosting_SUMMARY.md.
"""
