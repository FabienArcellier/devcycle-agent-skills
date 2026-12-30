"""Tests of scripts/check_infos_erase.py against throwaway git repositories."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "check_infos_erase.py"


class Repo:
    def __init__(self, path: Path):
        self.path = path
        # Git sets GIT_* variables in hooks: they would target the real repository.
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env |= {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        for role in ("AUTHOR", "COMMITTER"):
            self.env |= {f"GIT_{role}_NAME": "Test", f"GIT_{role}_EMAIL": "test@example.com"}

    def git(self, *args: str) -> None:
        subprocess.run(
            ["git", *args], cwd=self.path, env=self.env, check=True, capture_output=True
        )

    def write(self, name: str, content: str) -> None:
        (self.path / name).write_text(content, encoding="utf-8")

    def commit(self, name: str, content: str, message: str = "change") -> None:
        self.write(name, content)
        self.git("add", name)
        self.git("commit", "-m", message)

    def check(self, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=cwd or self.path,
            env=self.env,
            capture_output=True,
            text=True,
        )


@pytest.fixture
def repo(tmp_path):
    path = tmp_path / "repo"
    path.mkdir()
    repo = Repo(path)
    repo.git("init", "-b", "main")
    repo.write(".env", 'INFOS_ERASE="acme corp, Émile,"\n')
    repo.commit("README.md", "hello\n")
    return repo


def test_clean_history_passes(repo):
    result = repo.check()
    assert result.returncode == 0, result.stdout + result.stderr
    assert "2 value(s)" in result.stdout


def test_value_removed_from_files_is_still_found_in_history(repo):
    repo.commit("a.txt", "made for ACME Corp\n")
    repo.commit("a.txt", "clean\n")
    result = repo.check()
    assert result.returncode == 1
    assert "history: value 1 in blob" in result.stdout
    assert "staged: value" not in result.stdout
    assert "rewrite the git history" in result.stdout
    assert "acme" not in result.stdout.lower()


def test_staged_value_is_found(repo):
    repo.write("a.txt", "par émile\n")
    repo.git("add", "a.txt")
    result = repo.check()
    assert result.returncode == 1
    assert "staged: value 2 in blob" in result.stdout
    assert "history: value" not in result.stdout


def test_value_in_old_commit_message_is_found(repo):
    repo.commit("a.txt", "clean\n", message="deliver to acme corp")
    assert "history: value 1 in commit" in repo.check().stdout


def test_value_in_author_is_found(repo):
    repo.env["GIT_AUTHOR_NAME"] = "Émile"
    repo.commit("a.txt", "clean\n")
    assert "history: value 2 in commit" in repo.check().stdout


def test_value_in_deleted_path_is_found(repo):
    repo.commit("acme corp.txt", "clean\n")
    repo.git("rm", "acme corp.txt")
    repo.git("commit", "-m", "remove")
    assert "history: value 1 in path" in repo.check().stdout


def test_value_on_another_branch_is_found(repo):
    repo.git("switch", "-c", "other")
    repo.commit("a.txt", "acme corp\n")
    repo.git("switch", "main")
    assert repo.check().returncode == 1


def test_value_only_on_remote_tracking_ref_is_ignored(repo):
    repo.git("switch", "-c", "other")
    repo.commit("a.txt", "acme corp\n")
    repo.git("update-ref", "refs/remotes/origin/main", "other")
    repo.git("switch", "main")
    repo.git("branch", "-D", "other")
    assert repo.check().returncode == 0


def test_linked_worktree_uses_env_of_main_worktree(repo, tmp_path):
    repo.commit("a.txt", "acme corp\n")
    repo.git("worktree", "add", str(tmp_path / "linked"))
    assert repo.check(cwd=tmp_path / "linked").returncode == 1


@pytest.mark.parametrize("content", [None, "INFOS_ERASE=\n", "OTHER=acme corp\n"])
def test_without_values_warns_and_passes(repo, content):
    if content is None:
        (repo.path / ".env").unlink()
    else:
        repo.write(".env", content)
    result = repo.check()
    assert result.returncode == 0
    assert "WARNING" in result.stdout


@pytest.mark.parametrize(
    ("message", "code"),
    [("fix: clean\n", 0), ("fix: Acme Corp\n", 1), ("fix: clean\n# deleted: acme corp\n", 0)],
)
def test_commit_message(repo, message, code):
    repo.write("MSG", message)
    assert repo.check("MSG").returncode == code
