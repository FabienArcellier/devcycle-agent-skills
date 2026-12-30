#!/usr/bin/env python3
"""Verify AGENTS.md sommaire matches harness/ frontmatters.

Checks performed:
  1. Every harness/*.md file has a sommaire entry in AGENTS.md
  2. Every sommaire entry has a corresponding harness/*.md file
  3. Descriptions in the sommaire match frontmatter descriptions
  4. Entries are sorted correctly (by order, then alphabetically)
  5. All required frontmatter fields are present (title, description)
  6. The AUTO-GENERATED marker is present

Usage:
  python verify_agents.py [PROJECT_ROOT] [--fix] [--quiet]
  python verify_agents.py /path/to/project
  python verify_agents.py --fix
  python verify_agents.py . --quiet
"""

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import click


# ---------------------------------------------------------------------------
# Frontmatter parsing
# ---------------------------------------------------------------------------

def parse_frontmatter(content: str) -> tuple[Optional[dict], Optional[str]]:
    """Parse YAML frontmatter from markdown content.

    Supports a limited subset of YAML: scalar key-value pairs only.
    This avoids a dependency on PyYAML since the harness frontmatter
    schema only uses title (str), description (str), and order (int).

    Returns (frontmatter_dict, error_message). On success, error is None.
    """
    lines = content.split("\n")
    if not lines or lines[0].strip() != "---":
        return None, "file does not start with '---' frontmatter delimiter"

    fm: dict = {}
    i = 1
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped == "---":
            return fm, None

        if not stripped or stripped.startswith("#"):
            i += 1
            continue

        match = re.match(r"^(\w+):\s*(.*)$", stripped)
        if match:
            key, value = match.group(1), match.group(2).strip()
            # Strip surrounding quotes if present
            if len(value) >= 2 and value[0] in "\"'" and value[-1] == value[0]:
                value = value[1:-1]
            if key == "order":
                try:
                    value = int(value)
                except ValueError:
                    return None, f"order is not an integer: {value!r}"
            fm[key] = value
        else:
            return None, f"cannot parse frontmatter line: {stripped!r}"
        i += 1

    return None, "frontmatter not closed (missing closing '---')"


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class HarnessDoc:
    """A harness/*.md file with its parsed frontmatter."""

    filename: str  # "technology.md"
    path: Path
    frontmatter: dict
    errors: list[str] = field(default_factory=list)

    @property
    def sort_key(self) -> tuple:
        """Sort key: (has_order, order_value, filename).

        Files with an explicit order come first (sorted by order),
        then files without order (sorted alphabetically).
        """
        order = self.frontmatter.get("order")
        if isinstance(order, int):
            return (0, order, self.filename)
        return (1, 0, self.filename)

    @property
    def description(self) -> str:
        return self.frontmatter.get("description", "")

    @property
    def title(self) -> str:
        return self.frontmatter.get("title", "")


@dataclass
class SommaireEntry:
    """A parsed sommaire entry from AGENTS.md."""

    line_number: int
    link_text: str    # "harness/technology.md"
    link_url: str     # "harness/technology.md"
    description: str  # "Technology stack, tooling, ..."
    raw_line: str

    @property
    def filename(self) -> str:
        """Extract the filename from the link URL."""
        return Path(self.link_url).name


# ---------------------------------------------------------------------------
# Regex patterns
# ---------------------------------------------------------------------------

SOMMAIRE_ENTRY_RE = re.compile(
    r"^-\s+\[(harness/[^\]]+)\]\((harness/[^)]+)\)\s*-\s*(.+)$"
)

AUTO_GEN_RE = re.compile(r"<!--\s*AUTO-GENERATED", re.IGNORECASE)


# ---------------------------------------------------------------------------
# Harness file discovery
# ---------------------------------------------------------------------------

def discover_harness_files(project_root: Path) -> list[HarnessDoc]:
    """Find all harness/*.md files and parse their frontmatter."""
    harness_dir = project_root / "harness"
    if not harness_dir.is_dir():
        return []

    docs: list[HarnessDoc] = []
    for md_file in sorted(harness_dir.glob("*.md")):
        content = md_file.read_text(encoding="utf-8")
        fm, err = parse_frontmatter(content)

        if err:
            doc = HarnessDoc(
                filename=md_file.name,
                path=md_file,
                frontmatter={},
                errors=[err],
            )
        else:
            errors: list[str] = []
            if "title" not in fm:
                errors.append("missing required field: title")
            elif not fm["title"].strip():
                errors.append("title is empty")

            if "description" not in fm:
                errors.append("missing required field: description")
            elif not fm["description"].strip():
                errors.append("description is empty")
            elif len(fm["description"]) > 100:
                errors.append(
                    f"description exceeds 100 characters ({len(fm['description'])})"
                )

            doc = HarnessDoc(
                filename=md_file.name,
                path=md_file,
                frontmatter=fm,
                errors=errors,
            )
        docs.append(doc)

    return docs


# ---------------------------------------------------------------------------
# Sommaire parsing
# ---------------------------------------------------------------------------

def parse_sommaire(
    agents_path: Path,
) -> tuple[list[SommaireEntry], list[str]]:
    """Parse the sommaire section from AGENTS.md.

    Returns (entries, issues). Issues are parse errors that don't
    prevent verification but should be reported.
    """
    content = agents_path.read_text(encoding="utf-8")
    lines = content.split("\n")

    marker_idx: Optional[int] = None
    for i, line in enumerate(lines):
        if AUTO_GEN_RE.search(line):
            marker_idx = i
            break

    issues: list[str] = []
    if marker_idx is None:
        return [], ["no AUTO-GENERATED marker found in AGENTS.md"]

    entries: list[SommaireEntry] = []
    for i in range(marker_idx + 1, len(lines)):
        line = lines[i]

        if line.startswith("#"):
            break
        if not line.strip() or line.strip().startswith("<!--"):
            continue

        match = SOMMAIRE_ENTRY_RE.match(line)
        if match:
            link_text, link_url, description = match.groups()
            entries.append(
                SommaireEntry(
                    line_number=i + 1,
                    link_text=link_text.strip(),
                    link_url=link_url.strip(),
                    description=description.strip(),
                    raw_line=line,
                )
            )
        elif line.strip().startswith("-"):
            issues.append(f"line {i + 1}: malformed sommaire entry: {line.strip()}")

    return entries, issues


# ---------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------

def verify(project_root: Path) -> tuple[list[str], list[str]]:
    """Verify AGENTS.md sommaire matches harness/ frontmatters.

    Returns (errors, warnings).
    """
    errors: list[str] = []
    warnings: list[str] = []

    agents_path = project_root / "AGENTS.md"

    if not agents_path.exists():
        errors.append("AGENTS.md not found in project root")
        return errors, warnings

    harness_dir = project_root / "harness"
    if not harness_dir.is_dir():
        errors.append("harness/ directory not found")
        return errors, warnings

    docs = discover_harness_files(project_root)
    if not docs:
        errors.append("no .md files found in harness/")
        return errors, warnings

    # Report frontmatter errors
    for doc in docs:
        for err in doc.errors:
            errors.append(f"harness/{doc.filename}: {err}")

    # Parse sommaire
    entries, sommaire_issues = parse_sommaire(agents_path)
    errors.extend(sommaire_issues)

    if not entries and not sommaire_issues:
        errors.append("no sommaire entries found in AGENTS.md")
        return errors, warnings

    # Build lookup tables
    docs_by_filename: dict[str, HarnessDoc] = {d.filename: d for d in docs}
    entries_by_filename: dict[str, SommaireEntry] = {}

    for entry in entries:
        fname = entry.filename
        if fname in entries_by_filename:
            errors.append(
                f"AGENTS.md:{entry.line_number}: duplicate sommaire entry "
                f"for harness/{fname}"
            )
        entries_by_filename[fname] = entry

    # Every harness file must be in the sommaire
    for fname in sorted(docs_by_filename):
        if fname not in entries_by_filename:
            errors.append(f"harness/{fname}: missing from AGENTS.md sommaire")

    # Every sommaire entry must have a corresponding file
    for fname, entry in entries_by_filename.items():
        if fname not in docs_by_filename:
            errors.append(
                f"AGENTS.md:{entry.line_number}: sommaire entry for "
                f"harness/{fname} but no corresponding file exists"
            )

    # Link text must match link URL
    for entry in entries:
        if entry.link_text != entry.link_url:
            errors.append(
                f"AGENTS.md:{entry.line_number}: link text "
                f"'{entry.link_text}' does not match link URL "
                f"'{entry.link_url}'"
            )

    # Descriptions must match
    for fname, doc in docs_by_filename.items():
        if fname in entries_by_filename:
            entry = entries_by_filename[fname]
            if doc.description and entry.description != doc.description:
                errors.append(
                    f"harness/{fname}: description mismatch\n"
                    f"    frontmatter: {doc.description}\n"
                    f"    sommaire:    {entry.description}"
                )

    # Check sorting order
    valid_docs = [d for d in docs if not d.errors]
    expected_order = sorted(valid_docs, key=lambda d: d.sort_key)
    expected_filenames = [d.filename for d in expected_order]
    actual_filenames = [
        e.filename for e in entries if e.filename in docs_by_filename
    ]

    if actual_filenames and actual_filenames != expected_filenames:
        errors.append(
            "sommaire entries are not in the correct order\n"
            f"    expected: {', '.join(expected_filenames)}\n"
            f"    actual:   {', '.join(actual_filenames)}"
        )

    return errors, warnings


# ---------------------------------------------------------------------------
# Fix mode
# ---------------------------------------------------------------------------

def fix_sommaire(project_root: Path) -> list[str]:
    """Regenerate the AGENTS.md sommaire from harness/ frontmatters.

    Returns a list of messages describing what was done.
    """
    agents_path = project_root / "AGENTS.md"
    harness_dir = project_root / "harness"

    if not agents_path.exists():
        return ["AGENTS.md not found, cannot fix"]
    if not harness_dir.is_dir():
        return ["harness/ directory not found, cannot fix"]

    docs = discover_harness_files(project_root)
    valid_docs = [d for d in docs if not d.errors]

    if not valid_docs:
        return [
            "no valid harness files (all have frontmatter errors), cannot fix"
        ]

    # Report which files were skipped
    skipped = [d for d in docs if d.errors]
    messages: list[str] = []
    for doc in skipped:
        messages.append(
            f"skipped harness/{doc.filename} (has frontmatter errors)"
        )

    sorted_docs = sorted(valid_docs, key=lambda d: d.sort_key)
    new_entries = [
        f"- [harness/{d.filename}](harness/{d.filename}) - {d.description}"
        for d in sorted_docs
    ]

    content = agents_path.read_text(encoding="utf-8")
    lines = content.split("\n")

    # Find AUTO-GENERATED marker
    marker_idx: Optional[int] = None
    for i, line in enumerate(lines):
        if AUTO_GEN_RE.search(line):
            marker_idx = i
            break

    if marker_idx is None:
        # No marker — append a new sommaire section at the end
        if lines and lines[-1].strip():
            lines.append("")
        lines.extend([
            "",
            "## Harness",
            "",
            "<!-- AUTO-GENERATED from harness/*.md frontmatters "
            "\u2014 do not edit by hand -->",
            "",
        ])
        lines.extend(new_entries)
        lines.append("")
        agents_path.write_text("\n".join(lines), encoding="utf-8")
        messages.append(
            f"appended new sommaire section with {len(new_entries)} entries"
        )
        return messages

    # Find the entry block after the marker
    entry_start: Optional[int] = None
    entry_end: Optional[int] = None

    i = marker_idx + 1
    # Skip blank lines after marker
    while i < len(lines) and lines[i].strip() == "":
        i += 1

    # Collect consecutive entry lines
    while i < len(lines) and lines[i].strip().startswith("-"):
        if entry_start is None:
            entry_start = i
        entry_end = i
        i += 1

    if entry_start is None:
        # No existing entries — insert a blank line and entries after marker
        new_lines = lines[: marker_idx + 1] + [""] + new_entries
        new_lines.extend(lines[marker_idx + 1 :])
    else:
        # Replace existing entries
        new_lines = lines[:entry_start] + new_entries + lines[entry_end + 1 :]

    agents_path.write_text("\n".join(new_lines), encoding="utf-8")
    messages.append(
        f"regenerated {len(new_entries)} sommaire entries in AGENTS.md"
    )
    return messages


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

@click.command()
@click.argument(
    "project_root",
    default=".",
    required=False,
)
@click.option(
    "--fix",
    is_flag=True,
    help="Regenerate the sommaire from harness/ frontmatters.",
)
@click.option(
    "--quiet",
    is_flag=True,
    help="Only output on errors.",
)
def main(project_root: str, fix: bool, quiet: bool) -> None:
    """Verify AGENTS.md sommaire matches harness/ frontmatters."""
    root = Path(project_root).resolve()

    if fix:
        messages = fix_sommaire(root)
        for msg in messages:
            click.echo(f"  {msg}")

        errors, _ = verify(root)
        if errors:
            click.echo(f"\n  {len(errors)} error(s) remain after fix:\n")
            for err in errors:
                click.echo(f"    - {err}")
            raise SystemExit(1)
        click.echo("\n  OK: sommaire regenerated, all checks pass.")
        return

    errors, warnings = verify(root)

    if not quiet:
        for w in warnings:
            click.echo(f"  WARN: {w}")

    if errors:
        click.echo(f"\n  FAIL: {len(errors)} error(s) found:\n")
        for err in errors:
            click.echo(f"    - {err}")
        raise SystemExit(1)

    if not quiet:
        click.echo("  OK: AGENTS.md sommaire matches harness/ frontmatters.")


if __name__ == "__main__":
    main()
