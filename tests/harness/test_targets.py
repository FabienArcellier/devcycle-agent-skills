"""Rule: harness-targets reports AGENTS.md targets, harness directories and orders."""

import json
import subprocess
from pathlib import Path


def write_doc(path: Path, order: int) -> None:
    """Write a harness document with an order value."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"---\ntitle: Doc\ndescription: A topic\norder: {order}\n---\n\n# Doc\n",
        encoding="utf-8",
    )


def run_targets(directory: Path) -> subprocess.CompletedProcess[str]:
    """Run the installed harness-targets command on directory."""
    return subprocess.run(
        ["harness-targets", str(directory)],
        capture_output=True,
        text=True,
    )


def test_targets_should_find_root_and_nested_agents(tmp_path: Path) -> None:
    """Rule: root and nested AGENTS.md files are reported with their harness data."""
    (tmp_path / "AGENTS.md").write_text("# Root\n", encoding="utf-8")
    write_doc(tmp_path / "harness" / "one.md", 1)
    write_doc(tmp_path / "harness" / "three.md", 3)
    (tmp_path / "apps" / "api").mkdir(parents=True)
    (tmp_path / "apps" / "api" / "AGENTS.md").write_text("# API\n", encoding="utf-8")
    write_doc(tmp_path / "apps" / "api" / "harness" / "two.md", 2)
    (tmp_path / "apps" / "web").mkdir(parents=True)
    (tmp_path / "apps" / "web" / "AGENTS.md").write_text("# Web\n", encoding="utf-8")

    result = run_targets(tmp_path)

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    targets = {item["root"]: item for item in payload["targets"]}
    assert set(targets) == {".", "apps/api", "apps/web"}
    assert targets["."] == {
        "agents_md": "AGENTS.md",
        "root": ".",
        "harness_dir": "harness",
        "harness_exists": True,
        "next_order": 4,
    }
    assert targets["apps/api"]["next_order"] == 3
    assert targets["apps/api"]["harness_exists"] is True
    assert targets["apps/web"] == {
        "agents_md": "apps/web/AGENTS.md",
        "root": "apps/web",
        "harness_dir": "apps/web/harness",
        "harness_exists": False,
        "next_order": 1,
    }


def test_targets_should_exclude_vendor_and_build_directories(tmp_path: Path) -> None:
    """Rule: .venv, node_modules, vendor and build directories are excluded."""
    for name in (".venv", "node_modules", "vendor", "build"):
        directory = tmp_path / name
        directory.mkdir()
        (directory / "AGENTS.md").write_text("# Excluded\n", encoding="utf-8")

    result = run_targets(tmp_path)

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["targets"] == []


def test_targets_missing_directory_should_exit_one(tmp_path: Path) -> None:
    """Rule: a missing directory makes the command exit 1."""
    result = run_targets(tmp_path / "missing")

    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr.strip()
