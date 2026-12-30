"""Rule: harness-verify-agents --fix regenerates the sommaire and verifies it."""

import subprocess
from pathlib import Path


def write_doc(path: Path, title: str, description: str, order: int | None = None) -> None:
    """Write a harness document with valid frontmatter."""
    lines = ["---", f"title: {title}", f"description: {description}"]
    if order is not None:
        lines.append(f"order: {order}")
    lines.extend(["---", "", f"# {title}", "", "Body."])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_agents(path: Path, entries: list[str]) -> None:
    """Write an AGENTS.md file with a generated sommaire block."""
    content = "\n".join(
        [
            "# AGENTS.md",
            "",
            "## Harness",
            "",
            "<!-- AUTO-GENERATED from harness/*.md frontmatters — do not edit by hand -->",
            "",
            *entries,
            "",
        ]
    )
    path.write_text(content, encoding="utf-8")


def run_verify(root: Path) -> subprocess.CompletedProcess[str]:
    """Run the installed harness-verify-agents command in a subprocess."""
    return subprocess.run(
        ["harness-verify-agents", str(root), "--fix"],
        capture_output=True,
        text=True,
    )


def test_fix_should_regenerate_sommaire_and_exit_zero(tmp_path: Path) -> None:
    """Rule: --fix rewrites stale entries, verifies them, and exits 0."""
    write_doc(tmp_path / "harness" / "beta.md", "Beta", "Second topic", order=2)
    write_doc(tmp_path / "harness" / "alpha.md", "Alpha", "First topic", order=1)
    write_agents(tmp_path / "AGENTS.md", ["- [harness/old.md](harness/old.md) - stale"])

    result = run_verify(tmp_path)

    assert result.returncode == 0, result.stdout + result.stderr
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "- [harness/alpha.md](harness/alpha.md) - First topic" in agents
    assert "- [harness/beta.md](harness/beta.md) - Second topic" in agents
    assert "old.md" not in agents


def test_fix_should_exit_one_when_error_remains(tmp_path: Path) -> None:
    """Rule: --fix regenerates valid entries but exits 1 while an error remains."""
    (tmp_path / "harness").mkdir()
    (tmp_path / "harness" / "broken.md").write_text(
        "---\ntitle: Broken\ndescription: " + "x" * 120 + "\n---\n\n# Broken\n",
        encoding="utf-8",
    )
    write_doc(tmp_path / "harness" / "good.md", "Good", "Valid topic", order=1)
    write_agents(tmp_path / "AGENTS.md", [])

    result = run_verify(tmp_path)

    assert result.returncode == 1
    assert "description exceeds 100 characters" in result.stdout
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "- [harness/good.md](harness/good.md) - Valid topic" in agents
