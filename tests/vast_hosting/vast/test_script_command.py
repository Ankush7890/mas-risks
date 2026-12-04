"""Tests for build_job_script (src/vast_hosting/vast/remote.py): script arguments must reach the
remote script unchanged through two layers of shell quoting (the job file, then `bash -lc`), and
the job must return at once without holding its output open (run locally with bash, a pipe
standing in for the ssh channel; no ssh, no rental)."""

import shlex
import subprocess
import time
from pathlib import Path

import pytest

from vast_hosting.vast import remote
from vast_hosting.vast.remote import build_job_script


def remote_argv(job: str) -> list[str]:
    """The argv the remote `bash -lc` runs for the script, recovered from the job script."""
    (launch,) = [line for line in job.splitlines() if line.startswith("setsid nohup")]
    outer = shlex.split(launch)
    inner = outer[outer.index("-lc") + 1]  # the string bash -lc executes
    return shlex.split(inner.split(";", 1)[0])  # "bash <script> <args>"


def test_arguments_reach_the_script_unchanged() -> None:
    """Catches lost or split arguments, e.g. a model name with a space or a quote."""
    args = ["Qwen/Qwen3-8B", "main", "it's a test"]
    job = build_job_script("/root/mas-risks/scripts/serve_vllm.sh", args, False, "serve_vllm")
    assert remote_argv(job) == ["bash", "/root/mas-risks/scripts/serve_vllm.sh", *args]


def test_no_arguments() -> None:
    job = build_job_script("/root/x.sh", [], False, "x")
    assert remote_argv(job) == ["bash", "/root/x.sh"]


SCRIPT_SECONDS = 3


@pytest.fixture
def local_dirs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point the remote log dir at tmp_path and put a short script there."""
    (tmp_path / "job.sh").write_text(f"sleep {SCRIPT_SECONDS}\n")
    monkeypatch.setattr(remote, "REMOTE_SCRIPT_LOG_DIR", str(tmp_path / "logs"))
    return tmp_path


def test_job_returns_at_once_prints_its_log_and_the_script_runs(local_dirs: Path) -> None:
    """Catches a launch that holds the ssh channel's stdout while the script runs: with
    `mkdir ... && setsid ... &` the pipe stayed open the full run (bluedot repo, 26-11-23), so
    the launching ssh call never returned."""
    job = build_job_script(str(local_dirs / "job.sh"), [], False, "job")
    start = time.monotonic()
    # capture_output waits until every holder of the pipe has closed it, like a caller of ssh.
    done = subprocess.run(["bash", "-c", job], capture_output=True, text=True, timeout=30)
    elapsed = time.monotonic() - start
    assert done.returncode == 0, done.stderr
    assert elapsed < 1.0, f"the job held the output for {elapsed:.1f}s"
    log = Path(done.stdout.strip())
    assert log.parent == local_dirs / "logs" and log.name.startswith("job_") and log.suffix == ".log", log

    deadline = time.monotonic() + SCRIPT_SECONDS + 10
    while "script exited with code" not in (log.read_text() if log.exists() else ""):
        assert time.monotonic() < deadline, "the detached script never finished"
        time.sleep(0.2)
    assert "[mas-vast] script exited with code 0" in log.read_text()


def test_failing_log_dir_fails_the_job(local_dirs: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Catches a job that ignores a failed mkdir (ssh would exit 0 and the script never run)."""
    blocker = local_dirs / "a_file"
    blocker.write_text("")
    monkeypatch.setattr(remote, "REMOTE_SCRIPT_LOG_DIR", str(blocker / "logs"))
    job = build_job_script(str(local_dirs / "job.sh"), [], False, "job")
    done = subprocess.run(["bash", "-c", job], capture_output=True, text=True, timeout=30)
    assert done.returncode != 0
    assert "mkdir" in done.stderr
