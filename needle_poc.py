"""needle POC: structured extraction + tool calling for jcode subagents."""

import time

import needle
from pydantic import BaseModel


class LogEntry(BaseModel):
    timestamp: str
    level: str
    message: str


def test_extract():
    raw = "2026-08-11 14:32:01 ERROR Database connection refused on port 5432"
    t0 = time.time()
    result = needle.extract(raw, LogEntry)
    dt = (time.time() - t0) * 1000
    print(f"extract -> {result}  ({dt:.0f} ms)")
    return result


@needle.tool
def git_status() -> dict:
    """Get current git status."""
    import subprocess

    r = subprocess.run(
        ["git", "status", "--short"], capture_output=True, text=True, check=False
    )
    return {"changed_files": r.stdout.count("\n")}


@needle.tool
def list_files(path: str = ".") -> list[str]:
    """List files in a directory."""
    import os

    return sorted(os.listdir(path))[:10]


def test_tools():
    agent = needle.Needle(tools=[git_status, list_files])
    t0 = time.time()
    out = agent.run("show git status")
    dt = (time.time() - t0) * 1000
    print(f"tools -> {out}  ({dt:.0f} ms)")
    return out


if __name__ == "__main__":
    for name, fn in (("extract", test_extract), ("tools", test_tools)):
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            print(f"{name} FAILED: {type(e).__name__}: {e}")
