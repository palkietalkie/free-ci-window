from collections.abc import Callable

import pytest

import find_whether_repo_is_private_by_design as module
from find_whether_repo_is_private_by_design import (
    find_whether_repo_is_private_by_design,
)


def _answer(*, missing: set[str], refused: frozenset[str] = frozenset()) -> Callable[..., str]:
    def _run_gh(*args: str, token: str | None = None) -> str:
        path = args[1]
        repo = path.split("/")[2]
        if repo in refused:
            raise RuntimeError(f"gh api {path} failed (1): HTTP 502: Bad Gateway")

        if repo in missing:
            raise RuntimeError(f"gh api {path} failed (1): gh: Not Found (HTTP 404)")

        return "enforce-private.yml"

    return _run_gh


def test_a_repo_carrying_enforce_private_is_private_by_design(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(module, "run_gh", _answer(missing={"onnxruntime-binaries"}))

    assert find_whether_repo_is_private_by_design("backend") is True


def test_a_repo_without_it_is_public_on_purpose(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(module, "run_gh", _answer(missing={"onnxruntime-binaries"}))

    assert find_whether_repo_is_private_by_design("onnxruntime-binaries") is False


def test_github_failing_is_raised_rather_than_read_as_public(monkeypatch: pytest.MonkeyPatch) -> None:
    # A 502 says nothing about the file; read as "no mark" it would leave an open window open for good.
    monkeypatch.setattr(module, "run_gh", _answer(missing=set(), refused={"ios"}))

    with pytest.raises(RuntimeError, match="502"):
        find_whether_repo_is_private_by_design("ios")
