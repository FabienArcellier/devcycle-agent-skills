"""Rule: harness-sessions selects sessions and exports one file per session."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SESSIONS = [
    {"id": "ses_aaa", "title": "First", "updated": 1767225600, "created": 1767225500},
    {"id": "ses_bbb", "title": "Second", "updated": 1767312000, "created": 1767311900},
    {"id": "ses_ccc", "title": "Third", "updated": 1767398400, "created": 1767398300},
]

FAKE_OPENCODE = """#!{python}
import json
import sys

args = sys.argv[1:]
with open({log!r}, "a", encoding="utf-8") as handle:
    handle.write(json.dumps(args) + "\\n")

if args == ["session", "list", "--format", "json"]:
    print(json.dumps({sessions}))
elif len(args) >= 3 and args[:2] == ["session", "export"]:
    print(json.dumps({{"id": args[2], "messages": []}}))
else:
    print("unexpected arguments", file=sys.stderr)
    sys.exit(2)
"""


def make_fake_opencode(bin_dir: Path, log: Path, sessions: list[dict] = SESSIONS) -> None:
    """Write a fake opencode executable into bin_dir."""
    bin_dir.mkdir(parents=True, exist_ok=True)
    script = bin_dir / "opencode"
    script.write_text(
        FAKE_OPENCODE.format(
            python=sys.executable,
            log=str(log),
            sessions=json.dumps(sessions),
        ),
        encoding="utf-8",
    )
    script.chmod(0o755)


def run_sessions(bin_dir: Path, *args: str, extra_env: dict[str, str] | None = None):
    """Run the installed harness-sessions command with bin_dir on PATH."""
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env["PATH"] = str(bin_dir)
    if extra_env:
        env.update(extra_env)
    executable = shutil.which("harness-sessions")
    assert executable is not None
    return subprocess.run(
        [executable, *args],
        env=env,
        capture_output=True,
        text=True,
    )


@pytest.fixture
def fake(tmp_path: Path) -> tuple[Path, Path]:
    """Return a fake opencode bin directory and its argument log."""
    bin_dir = tmp_path / "bin"
    log = tmp_path / "opencode.log"
    make_fake_opencode(bin_dir, log)
    return bin_dir, log


def read_log(path: Path) -> list[list[str]]:
    """Return the recorded opencode calls."""
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def test_current_scope_should_export_current_session(fake: tuple[Path, Path]) -> None:
    """Rule: current selects OPENCODE_SESSION_ID and exports it."""
    bin_dir, log = fake

    result = run_sessions(bin_dir, "current", extra_env={"OPENCODE_SESSION_ID": "ses_bbb"})

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["scope"] == "current"
    assert [item["id"] for item in payload["sessions"]] == ["ses_bbb"]
    directory = Path(payload["directory"])
    assert sorted(path.name for path in directory.iterdir()) == ["ses_bbb.json"]
    calls = read_log(log)
    assert ["session", "export", "ses_bbb"] in calls
    assert all("--sanitize" not in call for call in calls)


def test_session_id_scope_should_export_one_session(fake: tuple[Path, Path]) -> None:
    """Rule: ses_<id> selects that exact session."""
    bin_dir, log = fake

    result = run_sessions(bin_dir, "ses_aaa")

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["scope"] == "ses_aaa"
    assert [item["id"] for item in payload["sessions"]] == ["ses_aaa"]
    directory = Path(payload["directory"])
    assert sorted(path.name for path in directory.iterdir()) == ["ses_aaa.json"]
    assert read_log(log) == [
        ["session", "list", "--format", "json"],
        ["session", "export", "ses_aaa"],
    ]


def test_last_scope_should_export_n_most_recent_sessions(fake: tuple[Path, Path]) -> None:
    """Rule: last <n> selects the n most recently updated sessions."""
    bin_dir, log = fake

    result = run_sessions(bin_dir, "last", "2")

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert [item["id"] for item in payload["sessions"]] == ["ses_ccc", "ses_bbb"]
    directory = Path(payload["directory"])
    assert len(list(directory.iterdir())) == 2
    calls = read_log(log)
    assert all("--sanitize" not in call for call in calls)


def test_since_scope_should_export_sessions_since_date(fake: tuple[Path, Path]) -> None:
    """Rule: since <date> selects sessions updated on or after that date."""
    bin_dir, log = fake

    result = run_sessions(bin_dir, "since", "2026-01-02")

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert [item["id"] for item in payload["sessions"]] == ["ses_ccc", "ses_bbb"]
    directory = Path(payload["directory"])
    assert sorted(path.name for path in directory.iterdir()) == [
        "ses_bbb.json",
        "ses_ccc.json",
    ]


def test_missing_opencode_should_exit_three(tmp_path: Path) -> None:
    """Rule: a missing opencode executable exits 3, which leads to the fallbacks."""
    bin_dir = tmp_path / "empty-bin"
    bin_dir.mkdir()

    result = run_sessions(bin_dir, "last", "1")

    assert result.returncode == 3
    assert result.stdout == ""
    assert "opencode" in result.stderr


def test_failing_opencode_should_exit_one(tmp_path: Path) -> None:
    """Rule: a failing opencode command makes the command exit 1."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    script = bin_dir / "opencode"
    script.write_text(
        f"#!{sys.executable}\nimport sys\nsys.stderr.write('boom\\n')\nsys.exit(1)\n",
        encoding="utf-8",
    )
    script.chmod(0o755)

    result = run_sessions(bin_dir, "last", "1")

    assert result.returncode == 1
    assert result.stdout == ""
    assert "boom" in result.stderr


def test_failed_export_should_delete_the_temporary_directory(tmp_path: Path) -> None:
    """Rule: a failed export leaves no transcript behind."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    script = bin_dir / "opencode"
    script.write_text(
        f"#!{sys.executable}\n"
        "import json, sys\n"
        "if sys.argv[2] == 'list':\n"
        f"    print({json.dumps(json.dumps(SESSIONS))})\n"
        "elif sys.argv[3] == 'ses_ccc':\n"
        "    print('{}')\n"
        "else:\n"
        "    sys.exit('boom')\n",
        encoding="utf-8",
    )
    script.chmod(0o755)
    temp = tmp_path / "tmp"
    temp.mkdir()

    result = run_sessions(bin_dir, "last", "2", extra_env={"TMPDIR": str(temp)})

    assert result.returncode == 1
    assert "boom" in result.stderr
    assert list(temp.iterdir()) == []
