"""Rule: harness-scan reports config files and statically configured hard limits."""

import json
import subprocess
from pathlib import Path

import pytest


def run_scan(directory: Path) -> subprocess.CompletedProcess[str]:
    """Run the installed harness-scan command on directory."""
    return subprocess.run(
        ["harness-scan", str(directory)],
        capture_output=True,
        text=True,
    )


def test_scan_should_report_statically_readable_limits(tmp_path: Path) -> None:
    """Rule: every statically readable hard-limit key is reported with its file."""
    (tmp_path / "pyproject.toml").write_text(
        """
[tool.ruff]
line-length = 100
indent-width = 4

[tool.black]
line-length = 88

[tool.ruff.lint]
select = ["E", "PLR0915"]

[tool.ruff.lint.mccabe]
max-complexity = 12

[tool.pylint.messages_control]
max-module-lines = 500
max-args = 5
max-statements = 50
""".strip()
        + "\n",
        encoding="utf-8",
    )
    (tmp_path / "setup.cfg").write_text(
        "[flake8]\nmax-line-length = 79\nmax-complexity = 10\n",
        encoding="utf-8",
    )
    (tmp_path / ".editorconfig").write_text(
        "root = true\n\n[*]\nindent_size = 4\nmax_line_length = 120\n",
        encoding="utf-8",
    )
    (tmp_path / "package.json").write_text(
        json.dumps({"prettier": {"printWidth": 110}}),
        encoding="utf-8",
    )
    (tmp_path / ".prettierrc.json").write_text(
        json.dumps({"printWidth": 90}),
        encoding="utf-8",
    )
    (tmp_path / "Makefile").write_text("test:\n\tpytest\n", encoding="utf-8")

    result = run_scan(tmp_path)

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    records = {
        (item["source"], item["key"], str(item["value"])) for item in payload["limits"]
    }
    expected = {
        ("pyproject.toml", "tool.ruff.line-length", "100"),
        ("pyproject.toml", "tool.black.line-length", "88"),
        ("pyproject.toml", "tool.ruff.indent-width", "4"),
        ("pyproject.toml", "tool.ruff.lint.mccabe.max-complexity", "12"),
        ("pyproject.toml", "tool.ruff.lint.select", "PLR0915"),
        ("pyproject.toml", "tool.pylint.messages_control.max-module-lines", "500"),
        ("pyproject.toml", "tool.pylint.messages_control.max-args", "5"),
        ("pyproject.toml", "tool.pylint.messages_control.max-statements", "50"),
        ("setup.cfg", "max-line-length", "79"),
        ("setup.cfg", "max-complexity", "10"),
        (".editorconfig", "max_line_length", "120"),
        (".editorconfig", "indent_size", "4"),
        ("package.json", "prettier.printWidth", "110"),
        (".prettierrc.json", "printWidth", "90"),
    }
    assert expected <= records
    for filename in (
        "pyproject.toml",
        "setup.cfg",
        ".editorconfig",
        "package.json",
        ".prettierrc.json",
        "Makefile",
    ):
        assert filename in payload["config_files"]


def test_scan_should_omit_unset_limits(tmp_path: Path) -> None:
    """Rule: a limit absent from config files does not appear in the output."""
    (tmp_path / "pyproject.toml").write_text(
        "[tool.ruff]\nline-length = 88\n",
        encoding="utf-8",
    )

    result = run_scan(tmp_path)

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["limits"] == [
        {
            "limit": "line_length",
            "key": "tool.ruff.line-length",
            "value": 88,
            "source": "pyproject.toml",
        }
    ]


def test_scan_should_report_javascript_eslint_config_for_manual_read(tmp_path: Path) -> None:
    """Rule: a JavaScript ESLint config is reported for the agent to read."""
    (tmp_path / "eslint.config.js").write_text(
        "export default [{ rules: { 'max-len': ['error', 100] } }];\n",
        encoding="utf-8",
    )

    result = run_scan(tmp_path)

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert "eslint.config.js" in payload["config_files"]
    manual = {item["file"]: item for item in payload["manual_reads"]}
    assert "eslint.config.js" in manual
    assert set(manual["eslint.config.js"]["keys"]) == {
        "max-len",
        "max-lines",
        "max-lines-per-function",
        "complexity",
    }
    assert payload["limits"] == []


def test_scan_missing_directory_should_exit_one(tmp_path: Path) -> None:
    """Rule: a missing directory makes the command exit 1."""
    result = run_scan(tmp_path / "missing")

    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr.strip()


def test_scan_should_omit_severity_only_eslint_rules(tmp_path: Path) -> None:
    """Rule: an ESLint rule with a severity and no option sets no limit."""
    rules = {
        "complexity": 2,
        "max-lines": "error",
        "max-lines-per-function": ["warn"],
        "max-len": ["error", {"tabWidth": 4}],
    }
    (tmp_path / ".eslintrc.json").write_text(json.dumps({"rules": rules}), encoding="utf-8")

    result = run_scan(tmp_path)

    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["limits"] == []


def test_scan_should_report_unparsable_eslintrc_for_manual_read(tmp_path: Path) -> None:
    """Rule: an ESLint JSON config with comments is left to the agent to read."""
    (tmp_path / ".eslintrc.json").write_text('{\n // note\n "rules": {}\n}\n', encoding="utf-8")

    result = run_scan(tmp_path)

    assert result.returncode == 0, result.stderr
    manual = json.loads(result.stdout)["manual_reads"]
    assert [item["file"] for item in manual] == [".eslintrc.json"]


@pytest.mark.parametrize(
    ("name", "content", "key", "value"),
    [
        ("ruff.toml", "line-length = 90\n", "line-length", 90),
        ("tox.ini", "[flake8]\nmax-line-length = 91\n", "max-line-length", 91),
        (".prettierrc", "printWidth: 92\n", "printWidth", 92),
        (".eslintrc.json", '{"rules": {"max-len": ["error", 93]}}', "rules.max-len", 93),
    ],
)
def test_scan_should_read_limit_from_file(
    tmp_path: Path, name: str, content: str, key: str, value: int
) -> None:
    """Rule: each remaining config format yields its configured limit."""
    (tmp_path / name).write_text(content, encoding="utf-8")

    result = run_scan(tmp_path)

    assert result.returncode == 0, result.stderr
    records = [(item["key"], item["value"]) for item in json.loads(result.stdout)["limits"]]
    assert records == [(key, value)]


@pytest.mark.parametrize(
    ("name", "content"),
    [
        ("pyproject.toml", b"[tool\n"),
        ("package.json", b"{"),
        ("setup.cfg", b"max-line-length = 1\n"),
        ("ruff.toml", b"[lint\n"),
        (".prettierrc.json", b"{"),
        (".editorconfig", b"\xff\xfe"),
        (".eslintrc.json", b"\xff\xfe"),
    ],
)
def test_scan_should_list_unreadable_config_and_continue(
    tmp_path: Path, name: str, content: bytes
) -> None:
    """Rule: a broken config file is listed and the other files are still read."""
    (tmp_path / name).write_bytes(content)
    (tmp_path / "tox.ini").write_text("[flake8]\nmax-line-length = 91\n", encoding="utf-8")

    result = run_scan(tmp_path)

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert [item["file"] for item in payload["unreadable"]] == [name]
    assert [item["value"] for item in payload["limits"]] == [91]
