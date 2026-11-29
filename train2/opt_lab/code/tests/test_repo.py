"""M0: the repository keeps secrets, the owner's real limits, recordings and event logs out of git."""
import importlib
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def ignored(path: str) -> bool:
    # --no-index: judge the path by .gitignore alone, whether or not it exists or is tracked.
    result = subprocess.run(
        ["git", "check-ignore", "--quiet", "--no-index", path],
        cwd=ROOT,
        check=False,
    )
    if result.returncode not in (0, 1):
        raise RuntimeError(f"git check-ignore failed for {path!r} (exit {result.returncode})")
    return result.returncode == 0


@pytest.mark.parametrize(
    "path",
    [
        ".env",
        "deploy/prod.env",
        "secrets/ibkr-live.txt",
        "config/preview.yaml",
        "config/prod.yaml",
        "replay/2026-11-02/quotes.parquet",
        "eventlog.db",
        "eventlog.db-wal",
        "eventlog.db-shm",
    ],
)
def test_kept_out_of_git(path):
    assert ignored(path)


@pytest.mark.parametrize(
    "path",
    [
        "config/preview.example.yaml",
        "config/prod.example.yaml",
        "core/gate.py",
        "docs/SPEC.md",
        "tests/test_repo.py",
    ],
)
def test_committed(path):
    assert not ignored(path)


@pytest.mark.parametrize("module", ["core", "core.decision", "adapters"])
def test_packages_import(module):
    importlib.import_module(module)
