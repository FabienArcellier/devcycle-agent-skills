"""Rule: harness-import converts an exported Markdown file into a harness document."""

import subprocess
from pathlib import Path


def run_import(source: Path, target_dir: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    """Run the installed harness-import command in a subprocess."""
    return subprocess.run(
        ["harness-import", "--source", str(source), "--target-dir", str(target_dir), *extra],
        capture_output=True,
        text=True,
    )


def test_import_should_convert_frontmatter(tmp_path: Path) -> None:
    """Rule: the imported document has harness frontmatter and no library key."""
    source = tmp_path / "exported.md"
    source.write_text(
        "---\nharness_library: x\n---\n\n# Testing Guide\n\nConventions for tests.\n",
        encoding="utf-8",
    )
    target_dir = tmp_path / "harness"

    result = run_import(source, target_dir)

    assert result.returncode == 0, result.stderr
    imported = target_dir / "testing-guide.md"
    assert imported.exists()
    content = imported.read_text(encoding="utf-8")
    assert "harness_library" not in content
    assert "title: Testing Guide" in content
    assert "description: Conventions for tests." in content
    assert "order:" not in content


def test_import_should_use_h1_title_only(tmp_path: Path) -> None:
    """Rule: the title comes from the H1 heading, not from a lower-level heading."""
    source = tmp_path / "exported.md"
    source.write_text(
        "---\nharness_library: x\n---\n\n## Second Level\n\nBody text.\n",
        encoding="utf-8",
    )
    target_dir = tmp_path / "harness"

    result = run_import(source, target_dir)

    assert result.returncode == 0, result.stderr
    imported = target_dir / "exported.md"
    assert imported.exists()
    content = imported.read_text(encoding="utf-8")
    assert "title: exported" in content
    assert "## Second Level" in content


def test_import_should_add_suffix_on_name_conflict(tmp_path: Path) -> None:
    """Rule: an existing document with the same name is never overwritten."""
    source = tmp_path / "exported.md"
    source.write_text(
        "---\nharness_library: x\n---\n\n# Testing Guide\n\nNew content.\n",
        encoding="utf-8",
    )
    target_dir = tmp_path / "harness"
    target_dir.mkdir()
    existing = target_dir / "testing-guide.md"
    existing.write_text("existing", encoding="utf-8")

    result = run_import(source, target_dir)

    assert result.returncode == 0, result.stderr
    assert existing.read_text(encoding="utf-8") == "existing"
    suffixed = target_dir / "testing-guide-1.md"
    assert suffixed.exists()
    assert str(suffixed) in result.stdout


def test_import_should_create_target_directory(tmp_path: Path) -> None:
    """Rule: a missing target directory is created."""
    source = tmp_path / "exported.md"
    source.write_text(
        "---\nharness_library: x\n---\n\n# Topic\n\nBody.\n",
        encoding="utf-8",
    )
    target_dir = tmp_path / "nested" / "harness"

    result = run_import(source, target_dir)

    assert result.returncode == 0, result.stderr
    assert target_dir.is_dir()
    assert (target_dir / "topic.md").is_file()


def test_import_should_refuse_non_markdown_source(tmp_path: Path) -> None:
    """Rule: a source that is not a .md file is refused."""
    source = tmp_path / "exported.txt"
    source.write_text("# Topic\n\nBody.\n", encoding="utf-8")
    target_dir = tmp_path / "harness"

    result = run_import(source, target_dir)

    assert result.returncode == 1
    assert result.stdout == ""
    assert "Markdown" in result.stderr
    assert not target_dir.exists()


def test_import_should_leave_source_unchanged(tmp_path: Path) -> None:
    """Rule: the exported source file is never modified."""
    source = tmp_path / "exported.md"
    original = "---\nharness_library: x\n---\n\n# Topic\n\nBody.\n"
    source.write_text(original, encoding="utf-8")
    target_dir = tmp_path / "harness"

    result = run_import(source, target_dir)

    assert result.returncode == 0, result.stderr
    assert source.read_text(encoding="utf-8") == original


def test_import_should_ignore_comments_in_code_blocks(tmp_path: Path) -> None:
    """Rule: a "#" line inside a fenced code block is not the H1 title."""
    source = tmp_path / "exported.md"
    source.write_text(
        "---\nharness_library: x\n---\n\n```bash\n# install\n```\n\n# Real\n\nBody.\n",
        encoding="utf-8",
    )
    target_dir = tmp_path / "harness"

    result = run_import(source, target_dir)

    assert result.returncode == 0, result.stderr
    assert (target_dir / "real.md").is_file()
