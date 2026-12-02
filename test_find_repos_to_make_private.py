from datetime import UTC, datetime

from find_repos_to_make_private import RepoState, find_repos_to_make_private

# The hour these repos were found public, 2026-11-13 22:30 UTC.
NOW = datetime(2026, 11, 13, 22, 30, tzinfo=UTC)


def test_a_window_left_open_with_nothing_running_is_closed() -> None:
    # ios was flipped on a push after its PR merged, which starts no run, so enforce-private never fired.
    repos = [RepoState(name="ios", visibility="PUBLIC", is_private_by_design=True, pushed_at=datetime(2026, 11, 8, 7, 52, 27, tzinfo=UTC), active_runs=0)]

    assert find_repos_to_make_private(repos=repos, now=NOW) == ["ios"]


def test_a_repo_no_window_opens_stays_public() -> None:
    # 2026-12-02: closing every public repo made onnxruntime-binaries private, Xcode's download of its release answered 404, and no clean build of the iOS app could resolve its packages. free-ci-window is public for its own free Actions.
    repos = [
        RepoState(name="onnxruntime-binaries", visibility="PUBLIC", is_private_by_design=False, pushed_at=datetime(2026, 12, 1, 5, 53, 41, tzinfo=UTC), active_runs=0),
        RepoState(name="free-ci-window", visibility="PUBLIC", is_private_by_design=False, pushed_at=datetime(2026, 11, 1, tzinfo=UTC), active_runs=0),
    ]

    assert find_repos_to_make_private(repos=repos, now=datetime(2026, 12, 2, 8, 26, tzinfo=UTC)) == []


def test_a_window_with_a_run_still_going_stays_open() -> None:
    repos = [RepoState(name="ios", visibility="PUBLIC", is_private_by_design=True, pushed_at=datetime(2026, 11, 13, 21, 0, tzinfo=UTC), active_runs=1)]

    assert find_repos_to_make_private(repos=repos, now=NOW) == []


def test_a_window_a_push_opened_moments_ago_stays_open_for_its_runs_to_queue() -> None:
    repos = [RepoState(name="website", visibility="PUBLIC", is_private_by_design=True, pushed_at=datetime(2026, 11, 13, 22, 28, tzinfo=UTC), active_runs=0)]

    assert find_repos_to_make_private(repos=repos, now=NOW) == []


def test_a_private_repo_is_left_alone() -> None:
    repos = [RepoState(name="backend", visibility="PRIVATE", is_private_by_design=True, pushed_at=datetime(2026, 11, 1, tzinfo=UTC), active_runs=0)]

    assert find_repos_to_make_private(repos=repos, now=NOW) == []
