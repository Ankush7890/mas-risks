"""Rent vast.ai GPUs, choosing hosts with a Bayesian model of past rentals.

Entry point: the `mas-vast` command (`cli.py`). Design and decisions of the original, in the
bluedot repo (/home/jx/projects/bluedot-technical-ai-safety-project):
convos/julian/26-11-18_vast_host_selection_SUMMARY.md (host choice) and
convos/julian/26-11-18_vast_gpu_runner_SUMMARY.md (renting, self-destruct timer). Changes in this
port: convos/julian/26-12-03_vast_qwen_hosting_SUMMARY.md in this repo.

Dated observations in this package's comments from before 26-12-03 (hosts, speeds, faults) were
made in the bluedot repo, on rentals of the same image; "SPD repo" is Julian's earlier project
the bluedot launcher was itself ported from.
"""
