"""Write one results file per run. Existing files are never overwritten."""

import json
import os
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

RESULTS = Path(__file__).resolve().parents[1] / "results"


def git_sha() -> str:
    if sha := os.environ.get("GIT_SHA"):  # there is no Git inside Docker, so the Makefile sends it
        return sha

    def git(*args: str) -> str:
        return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout  # noqa: S603, S607

    # A result from uncommitted code cannot be reproduced, so its name says so
    changed = git("status", "--porcelain", "--untracked-files=no").strip()
    return git("rev-parse", "--short", "HEAD").strip() + ("-dirty" if changed else "")


def write(version: str, content: dict[str, Any], folder: Path = RESULTS) -> Path:
    now = datetime.now(UTC)
    sha = git_sha()
    path = folder / f"{now:%Y-%m-%d}-{sha}-{version}.json"
    header = {"version": version, "created": now.isoformat(timespec="seconds"), "git_sha": sha}
    with path.open("x", encoding="utf-8") as file:  # "x" fails if the file exists
        json.dump(header | content, file, indent=2, ensure_ascii=False)
        file.write("\n")
    return path
