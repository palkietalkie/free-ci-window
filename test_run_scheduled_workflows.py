import pytest

import run_scheduled_workflows as module
from find_due_workflows import Schedule


def test_a_workflow_that_cannot_be_dispatched_costs_only_itself(monkeypatch: pytest.MonkeyPatch) -> None:
    """At 06 UTC the keep-alive was missing from backend's default branch, and its refused dispatch raised before any later one in the hour could start (palkietalkie/workspace#1569). Every due workflow is dispatched, and the run still fails so the refusal is seen."""
    due = [
        Schedule(repo="backend", workflow="keep-free-databases-awake.yml", utc_hours=(6,)),
        Schedule(repo="ios", workflow="schedule-in-app-events.yml", utc_hours=(6,)),
    ]
    dispatched: list[str] = []

    def _run_gh(*args: str, token: str | None = None) -> str:  # noqa: ARG001 — the real call reads the token
        if "keep-free-databases-awake.yml" in args:
            raise RuntimeError("gh workflow run keep-free-databases-awake.yml failed (1): HTTP 404")

        dispatched.append(args[2])
        return ""

    monkeypatch.setenv("GH_DISPATCH_TOKEN", "dispatch")
    monkeypatch.setattr(module, "close_idle_windows", lambda: None)
    monkeypatch.setattr(module, "find_due_workflows", lambda **_: due)
    monkeypatch.setattr(module, "open_window", lambda _: [])
    monkeypatch.setattr(module, "close_window", lambda _: None)
    monkeypatch.setattr(module, "run_gh", _run_gh)

    assert module.main() == 1
    assert dispatched == ["schedule-in-app-events.yml"]
