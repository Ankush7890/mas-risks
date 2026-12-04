"""Paths, .env loading and project-wide defaults for the experiments."""

from pathlib import Path

from dotenv import load_dotenv

PACKAGE_DIR = Path(__file__).resolve().parent
REPO_ROOT = PACKAGE_DIR.parents[1]
SCENARIOS_DIR = PACKAGE_DIR / "scenarios"
DATA_DIR = REPO_ROOT / "data"
RESULTS_DIR = DATA_DIR / "results"
LLM_CACHE_DIR = DATA_DIR / "cache" / "llm"
ENV_PATH = REPO_ROOT / ".env"

# Default model for all LLM agents: a Mistral model (decided 26-11-24; selectable
# per run and per agent role). The specific model name is a working assumption until
# the first live run: "mistral-small-latest" is Mistral's alias for its current small
# model, chosen because sweeps are large and cost scales with calls.
DEFAULT_MODEL = "mistral:mistral-small-latest"

# Endpoint of the self-hosted model (VLLM_BASE_URL, VLLM_API_KEY, VLLM_SERVED_MODEL), written
# by `mas-serve up` (src/vast_hosting/serve/cli.py) and deleted by `mas-vast destroy`. Same
# path as vast_hosting.vast.common.SESSION_ENV_PATH; not imported from there, so the experiments
# do not depend on the hosting package.
SESSION_ENV_PATH = REPO_ROOT / "serve_session.env"

# Expected keys in .env: MISTRAL_API_KEY (default model); OPENAI_API_KEY only for
# openai: models; FIREWORKS_API_KEY only for fireworks: models (hosted Qwen);
# OLLAMA_BASE_URL only for a local Ollama. vllm: models get their URL and key from
# serve_session.env; HF_TOKEN (optional) speeds up their weight download.


def load_env() -> None:
    """Load the repo's .env, and serve_session.env if it exists, into os.environ.

    Fails if .env is missing. override=False: a variable already set in the shell wins,
    so an exported VLLM_BASE_URL (e.g. a local server) is not replaced by the session file.
    """
    assert ENV_PATH.exists(), f"{ENV_PATH} not found; create it with MISTRAL_API_KEY=..."
    load_dotenv(ENV_PATH, override=False)
    if SESSION_ENV_PATH.exists():
        load_dotenv(SESSION_ENV_PATH, override=False)
