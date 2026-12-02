from __future__ import annotations

from check_private_ci_is_blocked import ORG
from run_gh import run_gh

# The mark of a private repo whose CI a window opens: the workspace's push-time flip (`scripts/ci/flip_public_when_private_ci_is_blocked.sh`) flips only a repo carrying it, and this workflow restores private after each run.
ENFORCE_PRIVATE = ".github/workflows/enforce-private.yml"


def find_whether_repo_is_private_by_design(repo: str) -> bool:
    """Whether a window may have opened this repo, so leaving it public is a window left open.

    backend, which carries `enforce-private.yml` → True
    onnxruntime-binaries, public so Xcode downloads its release without signing in → False"""
    try:
        run_gh("api", f"repos/{ORG}/{repo}/contents/{ENFORCE_PRIVATE}", "--jq", ".name")
    except RuntimeError as failure:
        if "404" in str(failure):
            return False

        raise

    return True
