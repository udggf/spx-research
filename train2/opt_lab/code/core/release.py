"""A release is a git tag on a clean checkout (CLAUDE.md), so every armed session names the exact code it ran.

M5 adds the agent model, prompt and input-bundle versions to what a release pins.
"""
from __future__ import annotations

import hashlib
import subprocess
from dataclasses import dataclass
from pathlib import Path


class ReleaseError(RuntimeError):
    """The checkout is not a release that may be armed."""


@dataclass(frozen=True)
class Release:
    tag: str
    commit: str


def current(repo: Path) -> Release:
    status = _git(repo, "status", "--porcelain")
    if status.returncode != 0:
        raise ReleaseError(f"not a git checkout: {status.stderr.strip()}")
    if status.stdout.strip():
        raise ReleaseError("the checkout has uncommitted or untracked changes; arm only a clean, tagged release")
    tag = _git(repo, "describe", "--tags", "--exact-match", "HEAD")
    if tag.returncode != 0:
        raise ReleaseError("HEAD is not a tagged release; tag it before arming")
    commit = _git(repo, "rev-parse", "HEAD")
    if commit.returncode != 0:
        raise ReleaseError(f"cannot read the commit: {commit.stderr.strip()}")
    return Release(tag=tag.stdout.strip(), commit=commit.stdout.strip())


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=False)


def running(repo: Path) -> Release | str:
    """The release this process runs, read once at its start; or, when the checkout is not one, why not (the
    pre-open check then fails: no session)."""
    try:
        return current(repo)
    except (ReleaseError, OSError):
        return describe(repo)


def label(code: Release | str) -> str:
    """For the log: the release's tag and commit, or what was wrong with the checkout."""
    return f"{code.tag} ({code.commit[:12]})" if isinstance(code, Release) else code


def describe(repo: Path) -> str:
    """For provenance only, never raises: the tag and commit, or what is wrong with the checkout."""
    try:
        rel = current(repo)
        return f"{rel.tag} ({rel.commit[:12]})"
    except ReleaseError as exc:
        commit = _git(repo, "rev-parse", "--short=12", "HEAD")
        return f"{commit.stdout.strip() or 'unknown commit'} (not a release: {exc})"
    except OSError:
        return "unknown (git not available)"



RESULT_PATHS = ("adapters/", "core/", "agent/", "data/")  # with the top-level scripts: what a replay's result is made by
# Files that only read or show results, or only choose which nights run: a change to them reruns no night. The
# Strategy Lab; the bench's reports (core/bench_report.py) and its command line (bench.py), whose nights are run by
# core/bench.py and the engine (owner, 3 November 2026: "stop running over and over again").
READS_ONLY = frozenset({"lab.py", "core/lab.py", "bench.py", "core/bench_report.py"})


def fingerprint(repo: Path) -> str:
    """The code a replayed result depends on, for reusing results made with it (the research bench): a hash of the
    program files as they are on disk now, committed or not (the top-level scripts, adapters/, core/, agent/ and
    data/), so a result from other code is never taken for this code's, while documents and tests leave it as it is
    (a fresh AI run is not paid for again over a note). Never raises; without git it is "unknown", which matches
    nothing."""
    listed = _git(repo, "ls-files", "--cached", "--others", "--exclude-standard", "-z")
    if listed.returncode != 0:
        return "unknown"
    files = hashlib.sha256()
    try:
        for name in sorted({n for n in listed.stdout.split("\0") if n}):
            path = Path(repo) / name
            if (("/" not in name and name.endswith(".py")) or name.startswith(RESULT_PATHS)) and path.is_file() \
                    and name not in READS_ONLY:
                files.update(name.encode("utf-8") + b"\0" + path.read_bytes() + b"\0")
    except OSError:
        return "unknown"
    return files.hexdigest()[:16]
