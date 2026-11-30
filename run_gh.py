from __future__ import annotations

import os
import subprocess


def run_gh(*args: str, token: str | None = None) -> str:
    """`token` is for the one call the admin token cannot make; None runs with GH_TOKEN, the admin token that changes visibility."""
    env = {**os.environ, "GH_TOKEN": token} if token else None
    result = subprocess.run(["gh", *args], capture_output=True, text=True, check=False, env=env)  # noqa: S603, S607 — fixed `gh` invocation
    # gh's own message is the only record of why a call failed: a CalledProcessError names the command and drops it, which is how a refused visibility flip on 2026-11-20 left nothing to read.
    if result.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args)} failed ({result.returncode}): {result.stderr.strip()}")

    return result.stdout.strip()
