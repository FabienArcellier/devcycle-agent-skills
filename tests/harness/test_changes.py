"""Rule: harness-changes reports base branch, scope and changed files as JSON."""

import json
import os
import subprocess
from pathlib import Path

import pytest


class Repo:
    """Throwaway git repository isolated from the host git configuration."""

    def __init__(self, path: Path, branch: str = "main"):
        self.path = path
        path.mkdir(parents=True, exist_ok=True)
        # Git sets GIT_* variables in hooks: they would target the real repository.
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env |= {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        for role in ("AUTHOR", "COMMITTER"):
            self.env |= {
                f"GIT_{role}_NAME": "Test",
                f"GIT_{role}_EMAIL": "test@example.com",
            }
        self.git("init", "-b", branch)

    def git(self, *args: str) -> subprocess.CompletedProcess[str]:
        """Run git in the repository."""
        return subprocess.run(
            ["git", *args],
            cwd=self.path,
            env=self.env,
            check=True,
            capture_output=True,
            text=True,
        )

    def write(self, name: str, content: str) -> None:
        """Write a file in the repository."""
        target = self.path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def commit(self, name: str, content: str, message: str = "change") -> None:
        """Write and commit a file in the repository."""
        self.write(name, content)
        self.git("add", name)
        self.git("commit", "-m", message)

    def changes(self, *args: str) -> subprocess.CompletedProcess[str]:
        """Run the installed harness-changes command in the repository."""
        return subprocess.run(
            ["harness-changes", *args],
            cwd=self.path,
            env=self.env,
            capture_output=True,
            text=True,
        )


def parse(result: subprocess.CompletedProcess[str]) -> dict:
    """Check success and decode the JSON payload."""
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


@pytest.fixture
def repo(tmp_path: Path) -> Repo:
    """Return a repository with one commit on main."""
    item = Repo(tmp_path / "repo")
    item.commit("README.md", "hello\n")
    return item


def test_scope_should_be_branch_on_feature_branch(repo: Repo) -> None:
    """Rule: a feature branch selects branch scope against the base branch."""
    repo.git("checkout", "-b", "feature/topic")
    repo.commit("a.txt", "new\n")

    payload = parse(repo.changes())

    assert payload["scope"] == "branch"
    assert payload["base"] == "main"
    assert payload["branch"] == "feature/topic"
    assert payload["files"] == [{"status": "A", "path": "a.txt"}]


def test_scope_should_be_session_on_base_branch(repo: Repo) -> None:
    """Rule: the base branch selects session scope."""
    repo.write("README.md", "changed\n")
    repo.write("new.txt", "untracked\n")

    payload = parse(repo.changes())

    assert payload["scope"] == "session"
    assert payload["base"] == "main"
    assert {item["path"]: item["status"] for item in payload["files"]} == {
        "README.md": "M",
        "new.txt": "?",
    }


@pytest.mark.parametrize(
    ("base_ref", "remote"),
    [("master", False), ("origin/main", True), ("origin/master", True)],
)
def test_base_branch_should_follow_resolution_order(
    tmp_path: Path, base_ref: str, remote: bool
) -> None:
    """Rule: the base branch falls back to master, origin/main, then origin/master."""
    repo = Repo(tmp_path / "repo", branch="work")
    repo.commit("README.md", "hello\n")
    if remote:
        repo.git("update-ref", f"refs/remotes/{base_ref}", "HEAD")
    else:
        repo.git("branch", "master")
    repo.git("checkout", "-b", "feature/topic")
    repo.commit("a.txt", "new\n")

    payload = parse(repo.changes())

    assert payload["base"] == base_ref
    assert payload["scope"] == "branch"


def test_main_should_win_over_master(tmp_path: Path) -> None:
    """Rule: main is tried before master."""
    repo = Repo(tmp_path / "repo", branch="main")
    repo.commit("README.md", "hello\n")
    repo.git("branch", "master")
    repo.git("checkout", "-b", "feature/topic")
    repo.commit("a.txt", "new\n")

    assert parse(repo.changes())["base"] == "main"


def test_explicit_range_should_be_supported(repo: Repo) -> None:
    """Rule: a custom ref range selects changed files in that range."""
    repo.commit("a.txt", "one\n")
    repo.commit("b.txt", "two\n")

    payload = parse(repo.changes("HEAD~1..HEAD"))

    assert payload["scope"] == "HEAD~1..HEAD"
    assert payload["files"] == [{"status": "A", "path": "b.txt"}]


def test_untracked_renamed_and_deleted_files_should_be_reported(repo: Repo) -> None:
    """Rule: untracked, renamed and deleted files carry their status."""
    repo.commit("a.txt", "alpha\n")
    repo.commit("b.txt", "beta\n")
    repo.git("checkout", "-b", "feature/topic")
    repo.git("mv", "a.txt", "renamed.txt")
    repo.git("rm", "b.txt")
    repo.git("commit", "-m", "rename and delete")
    repo.write("untracked.txt", "new\n")

    payload = parse(repo.changes("branch"))

    records = {item["path"]: item for item in payload["files"]}
    assert records["renamed.txt"] == {
        "status": "R",
        "path": "renamed.txt",
        "old_path": "a.txt",
    }
    assert records["b.txt"] == {"status": "D", "path": "b.txt"}
    assert records["untracked.txt"] == {"status": "?", "path": "untracked.txt"}


def test_no_change_should_return_empty_files(tmp_path: Path) -> None:
    """Rule: a clean repository returns an empty file list."""
    repo = Repo(tmp_path / "repo")
    repo.commit("README.md", "hello\n")

    payload = parse(repo.changes())

    assert payload["scope"] == "session"
    assert payload["files"] == []


def test_outside_git_repository_should_fail(tmp_path: Path) -> None:
    """Rule: outside a repository, the command exits 1 with a message."""
    result = subprocess.run(
        ["harness-changes"],
        cwd=tmp_path,
        env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
        capture_output=True,
        text=True,
    )

    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr.strip()


def test_paths_should_be_root_relative_from_a_subdirectory(repo: Repo) -> None:
    """Rule: a subdirectory run reports every file relative to the repository root."""
    repo.write("top.txt", "new\n")
    repo.write("sub/new.txt", "new\n")

    result = subprocess.run(
        ["harness-changes"],
        cwd=repo.path / "sub",
        env=repo.env,
        capture_output=True,
        text=True,
    )

    assert [item["path"] for item in parse(result)["files"]] == ["sub/new.txt", "top.txt"]


def test_non_ascii_paths_should_not_be_quoted(repo: Repo) -> None:
    """Rule: non-ASCII file names are reported as they exist on disk."""
    repo.commit("é.txt", "one\n")
    repo.write("é.txt", "two\n")
    repo.write("à.txt", "new\n")

    payload = parse(repo.changes())

    assert {item["path"] for item in payload["files"]} == {"é.txt", "à.txt"}
