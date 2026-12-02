from __future__ import annotations

import json
from datetime import UTC, datetime

from check_private_ci_is_blocked import ORG
from count_active_runs import count_active_runs
from find_repos_to_make_private import RepoState, find_repos_to_make_private
from find_whether_repo_is_private_by_design import (
    find_whether_repo_is_private_by_design,
)
from run_gh import run_gh
from set_visibility import set_visibility


def close_idle_windows() -> None:
    listed = json.loads(
        run_gh(
            "repo", "list", ORG, "--json", "name,visibility,pushedAt", "--limit", "200"
        )
    )
    repos = []
    for repo in listed:
        # Reading the mark and counting runs cost a call each per repo, so only a public repo, the one a window could have left open, pays them.
        is_public = repo["visibility"] == "PUBLIC"
        is_private_by_design = is_public and find_whether_repo_is_private_by_design(
            repo["name"]
        )
        repos.append(
            RepoState(
                name=repo["name"],
                visibility=repo["visibility"],
                is_private_by_design=is_private_by_design,
                pushed_at=datetime.fromisoformat(repo["pushedAt"]),
                active_runs=count_active_runs(repo["name"])
                if is_private_by_design
                else 0,
            )
        )
    for name in find_repos_to_make_private(repos=repos, now=datetime.now(UTC)):
        print(f"{ORG}/{name} is public with nothing running; restoring private")
        set_visibility(name, "private")
