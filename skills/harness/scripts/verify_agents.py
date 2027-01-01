#!/usr/bin/env python3
"""Verify AGENTS.md sommaire matches harness/ frontmatters and check size budgets.

Checks performed:
  1. Every harness/*.md file has a sommaire entry in AGENTS.md
  2. Every sommaire entry has a corresponding harness/*.md file
  3. Descriptions in the sommaire match frontmatter descriptions
  4. Entries are sorted by file name
  5. All required frontmatter fields are present (title, description)
  6. The AUTO-GENERATED marker is present
  7. AGENTS.md, each harness/*.md and their total stay within their token budgets

Usage:
  python verify_agents.py [PROJECT_ROOT] [--fix] [--quiet]
  python verify_agents.py /path/to/project
  python verify_agents.py --fix
  python verify_agents.py . --quiet
"""

import re
from dataclasses import dataclass, field
from pathlib import Path

import click
import yaml

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib

# ---------------------------------------------------------------------------
# Frontmatter parsing
# ---------------------------------------------------------------------------


def parse_frontmatter(content: str) -> tuple[dict | None, str | None]:
    """Parse YAML frontmatter from markdown content.

    Loads the block between the ``---`` delimiters with ``yaml.BaseLoader`` so
    every scalar keeps its source text. A real YAML parser rejects malformed
    values such as an unquoted ``: ``; the schema only validates the presence
    of text ``title`` and ``description`` fields.

    Returns (frontmatter_dict, error_message). On success, error is None.
    """
    lines = content.split('\n')
    if not lines or lines[0].strip() != '---':
        return None, "file does not start with '---' frontmatter delimiter"

    closing_idx: int | None = None
    for i in range(1, len(lines)):
        if lines[i].strip() == '---':
            closing_idx = i
            break
    if closing_idx is None:
        return None, "frontmatter not closed (missing closing '---')"

    block = '\n'.join(lines[1:closing_idx])
    try:
        fm = yaml.load(block, Loader=yaml.BaseLoader)
    except yaml.YAMLError as exc:
        return None, f'invalid YAML frontmatter: {exc}'

    if not isinstance(fm, dict):
        return None, 'frontmatter is not a mapping'

    return fm, None


def normalize_text(value: object) -> str:
    """Return a frontmatter value as single-line text with collapsed whitespace."""
    text = value if isinstance(value, str) else str(value)
    return ' '.join(text.split())


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass
class HarnessDoc:
    """A harness/*.md file with its parsed frontmatter."""

    filename: str  # "agent-verifier.md"
    path: Path
    frontmatter: dict
    errors: list[str] = field(default_factory=list)

    @property
    def description(self) -> str:
        return self.frontmatter.get('description', '')

    @property
    def title(self) -> str:
        return self.frontmatter.get('title', '')


@dataclass
class SommaireEntry:
    """A parsed sommaire entry from AGENTS.md."""

    line_number: int
    link_text: str  # "harness/agent-verifier.md"
    link_url: str  # "harness/agent-verifier.md"
    description: str  # "Agent verifier: checks to run after a change and how to fix errors"
    raw_line: str

    @property
    def filename(self) -> str:
        """Extract the filename from the link URL."""
        return Path(self.link_url).name


# ---------------------------------------------------------------------------
# Regex patterns
# ---------------------------------------------------------------------------

SOMMAIRE_ENTRY_RE = re.compile(r'^-\s+\[(harness/[^\]]+)\]\((harness/[^)]+)\)\s*-\s*(.+)$')

AUTO_GEN_RE = re.compile(r'<!--\s*AUTO-GENERATED', re.IGNORECASE)

BUDGETS_FILE = 'harness/budgets.toml'
DEFAULT_BUDGETS = {'agents': 1000, 'document': 1500, 'total': 6000}


# ---------------------------------------------------------------------------
# Size budgets
# ---------------------------------------------------------------------------


def read_budgets(project_root: Path) -> tuple[dict[str, int], list[str]]:
    """Read harness/budgets.toml and merge it over the default budgets.

    A missing file keeps every default. Invalid TOML, an unknown key or a
    value that is not a positive integer returns an error naming the file.
    """
    defaults = dict(DEFAULT_BUDGETS)
    budgets_path = project_root / BUDGETS_FILE
    if not budgets_path.exists():
        return defaults, []

    try:
        data = tomllib.loads(budgets_path.read_text(encoding='utf-8'))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError, OSError) as exc:
        return defaults, [f'{BUDGETS_FILE}: invalid TOML: {exc}']

    errors: list[str] = []
    budgets = dict(defaults)
    for key, value in data.items():
        if key not in DEFAULT_BUDGETS:
            errors.append(f'{BUDGETS_FILE}: unknown key: {key}')
        elif isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            errors.append(f'{BUDGETS_FILE}: {key} must be a positive integer, got {value!r}')
        else:
            budgets[key] = value

    if errors:
        return defaults, errors
    return budgets, []


def budget_warnings(project_root: Path, docs: list[HarnessDoc], budgets: dict[str, int]) -> list[str]:
    """Return one warning per file or total whose token estimate exceeds its budget."""
    warnings: list[str] = []
    agents_chars = len((project_root / 'AGENTS.md').read_text(encoding='utf-8'))
    total_chars = agents_chars

    if agents_chars / 4 > budgets['agents']:
        warnings.append(
            f'AGENTS.md is about {agents_chars / 4:g} tokens, over the {budgets["agents"]}-token budget '
            f'(characters / 4; adjust {BUDGETS_FILE})'
        )

    for doc in docs:
        chars = len(doc.path.read_text(encoding='utf-8'))
        total_chars += chars
        if chars / 4 > budgets['document']:
            warnings.append(
                f'harness/{doc.filename} is about {chars / 4:g} tokens, over the {budgets["document"]}-token '
                f'budget (characters / 4; adjust {BUDGETS_FILE})'
            )

    if total_chars / 4 > budgets['total']:
        warnings.append(
            f'AGENTS.md and harness/*.md total is about {total_chars / 4:g} tokens, over the '
            f'{budgets["total"]}-token budget (characters / 4; adjust {BUDGETS_FILE})'
        )

    return warnings


# ---------------------------------------------------------------------------
# Harness file discovery
# ---------------------------------------------------------------------------


def discover_harness_files(project_root: Path) -> list[HarnessDoc]:
    """Find all harness/*.md files and parse their frontmatter."""
    harness_dir = project_root / 'harness'
    if not harness_dir.is_dir():
        return []

    docs: list[HarnessDoc] = []
    for md_file in sorted(harness_dir.glob('*.md')):
        content = md_file.read_text(encoding='utf-8')
        fm, err = parse_frontmatter(content)

        if err:
            doc = HarnessDoc(
                filename=md_file.name,
                path=md_file,
                frontmatter={},
                errors=[err],
            )
        else:
            for key in ('title', 'description'):
                if key in fm:
                    fm[key] = normalize_text(fm[key])

            errors: list[str] = []
            if 'title' not in fm:
                errors.append('missing required field: title')
            elif not fm['title']:
                errors.append('title is empty')

            if 'description' not in fm:
                errors.append('missing required field: description')
            elif not fm['description']:
                errors.append('description is empty')
            elif len(fm['description']) > 100:
                errors.append(f'description exceeds 100 characters ({len(fm["description"])})')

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
    content = agents_path.read_text(encoding='utf-8')
    lines = content.split('\n')

    marker_idx: int | None = None
    for i, line in enumerate(lines):
        if AUTO_GEN_RE.search(line):
            marker_idx = i
            break

    issues: list[str] = []
    if marker_idx is None:
        return [], ['no AUTO-GENERATED marker found in AGENTS.md']

    entries: list[SommaireEntry] = []
    for i in range(marker_idx + 1, len(lines)):
        line = lines[i]

        if line.startswith('#'):
            break
        if not line.strip() or line.strip().startswith('<!--'):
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
        elif line.strip().startswith('-'):
            issues.append(f'line {i + 1}: malformed sommaire entry: {line.strip()}')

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

    agents_path = project_root / 'AGENTS.md'

    if not agents_path.exists():
        errors.append('AGENTS.md not found in project root')
        return errors, warnings

    harness_dir = project_root / 'harness'
    if not harness_dir.is_dir():
        errors.append('harness/ directory not found')
        return errors, warnings

    docs = discover_harness_files(project_root)
    if not docs:
        errors.append('no .md files found in harness/')
        return errors, warnings

    budgets, budget_errors = read_budgets(project_root)
    errors.extend(budget_errors)
    warnings.extend(budget_warnings(project_root, docs, budgets))

    # Report frontmatter errors
    for doc in docs:
        for err in doc.errors:
            errors.append(f'harness/{doc.filename}: {err}')

    # Parse sommaire
    entries, sommaire_issues = parse_sommaire(agents_path)
    errors.extend(sommaire_issues)

    if not entries and not sommaire_issues:
        errors.append('no sommaire entries found in AGENTS.md')
        return errors, warnings

    # Build lookup tables
    docs_by_filename: dict[str, HarnessDoc] = {d.filename: d for d in docs}
    entries_by_filename: dict[str, SommaireEntry] = {}

    for entry in entries:
        fname = entry.filename
        if fname in entries_by_filename:
            errors.append(f'AGENTS.md:{entry.line_number}: duplicate sommaire entry for harness/{fname}')
        entries_by_filename[fname] = entry

    # Every harness file must be in the sommaire
    for fname in sorted(docs_by_filename):
        if fname not in entries_by_filename:
            errors.append(f'harness/{fname}: missing from AGENTS.md sommaire')

    # Every sommaire entry must have a corresponding file
    for fname, entry in entries_by_filename.items():
        if fname not in docs_by_filename:
            errors.append(
                f'AGENTS.md:{entry.line_number}: sommaire entry for harness/{fname} but no corresponding file exists'
            )

    # Link text must match link URL
    for entry in entries:
        if entry.link_text != entry.link_url:
            errors.append(
                f'AGENTS.md:{entry.line_number}: link text '
                f"'{entry.link_text}' does not match link URL "
                f"'{entry.link_url}'"
            )

    # Descriptions must match
    for fname, doc in docs_by_filename.items():
        if fname in entries_by_filename:
            entry = entries_by_filename[fname]
            if doc.description and entry.description != doc.description:
                errors.append(
                    f'harness/{fname}: description mismatch\n'
                    f'    frontmatter: {doc.description}\n'
                    f'    sommaire:    {entry.description}'
                )

    # Check sorting order
    expected_filenames = sorted(fname for fname in docs_by_filename if fname in entries_by_filename)
    actual_filenames = [e.filename for e in entries if e.filename in docs_by_filename]

    if actual_filenames and actual_filenames != expected_filenames:
        errors.append(
            'sommaire entries are not in the correct order\n'
            f'    expected: {", ".join(expected_filenames)}\n'
            f'    actual:   {", ".join(actual_filenames)}'
        )

    return errors, warnings


# ---------------------------------------------------------------------------
# Fix mode
# ---------------------------------------------------------------------------


def fix_sommaire(project_root: Path) -> list[str]:
    """Regenerate the AGENTS.md sommaire from harness/ frontmatters.

    Returns a list of messages describing what was done.
    """
    agents_path = project_root / 'AGENTS.md'
    harness_dir = project_root / 'harness'

    if not agents_path.exists():
        return ['AGENTS.md not found, cannot fix']
    if not harness_dir.is_dir():
        return ['harness/ directory not found, cannot fix']

    docs = discover_harness_files(project_root)
    if not docs:
        return ['no harness files found, cannot fix']

    existing_entries = {entry.filename: entry for entry in parse_sommaire(agents_path)[0]}
    messages: list[str] = []
    sorted_docs = sorted(docs, key=lambda d: d.filename)
    new_entries: list[str] = []
    for doc in sorted_docs:
        link = f'- [harness/{doc.filename}](harness/{doc.filename}) - '
        if not doc.errors:
            new_entries.append(f'{link}{doc.description}')
        elif doc.filename in existing_entries:
            new_entries.append(existing_entries[doc.filename].raw_line)
            messages.append(f'kept sommaire entry for harness/{doc.filename} (has frontmatter errors)')
        else:
            description = doc.description or 'invalid frontmatter, fix this document'
            new_entries.append(f'{link}{description}')
            messages.append(f'created sommaire entry for harness/{doc.filename} (has frontmatter errors)')

    content = agents_path.read_text(encoding='utf-8')
    lines = content.split('\n')

    # Find AUTO-GENERATED marker
    marker_idx: int | None = None
    for i, line in enumerate(lines):
        if AUTO_GEN_RE.search(line):
            marker_idx = i
            break

    if marker_idx is None:
        # No marker — append a new sommaire section at the end
        if lines and lines[-1].strip():
            lines.append('')
        lines.extend(
            [
                '',
                '## Harness',
                '',
                '<!-- AUTO-GENERATED from harness/*.md frontmatters \u2014 do not edit by hand -->',
                '',
            ]
        )
        lines.extend(new_entries)
        lines.append('')
        agents_path.write_text('\n'.join(lines), encoding='utf-8')
        messages.append(f'appended new sommaire section with {len(new_entries)} entries')
        return messages

    # Find the entry block after the marker
    entry_start: int | None = None
    entry_end: int | None = None

    i = marker_idx + 1
    # Skip blank lines after marker
    while i < len(lines) and lines[i].strip() == '':
        i += 1

    # Collect consecutive entry lines
    while i < len(lines) and lines[i].strip().startswith('-'):
        if entry_start is None:
            entry_start = i
        entry_end = i
        i += 1

    if entry_start is None:
        # No existing entries — insert a blank line and entries after marker
        new_lines = lines[: marker_idx + 1] + [''] + new_entries
        new_lines.extend(lines[marker_idx + 1 :])
    else:
        # Replace existing entries
        new_lines = lines[:entry_start] + new_entries + lines[entry_end + 1 :]

    agents_path.write_text('\n'.join(new_lines), encoding='utf-8')
    messages.append(f'regenerated {len(new_entries)} sommaire entries in AGENTS.md')
    return messages


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


@click.command()
@click.argument(
    'project_root',
    default='.',
    required=False,
)
@click.option(
    '--fix',
    is_flag=True,
    help='Regenerate the sommaire from harness/ frontmatters.',
)
@click.option(
    '--quiet',
    is_flag=True,
    help='Only output on errors.',
)
def main(project_root: str, fix: bool, quiet: bool) -> None:
    """Verify AGENTS.md sommaire matches harness/ frontmatters."""
    root = Path(project_root).resolve()

    if fix:
        messages = fix_sommaire(root)
        for msg in messages:
            click.echo(f'  {msg}')

        errors, warnings = verify(root)
        if not quiet:
            for w in warnings:
                click.echo(f'  WARN: {w}')
        if errors:
            click.echo(f'\n  {len(errors)} error(s) remain after fix:\n')
            for err in errors:
                click.echo(f'    - {err}')
            raise SystemExit(1)
        click.echo('\n  OK: sommaire regenerated, all checks pass.')
        return

    errors, warnings = verify(root)

    if not quiet:
        for w in warnings:
            click.echo(f'  WARN: {w}')

    if errors:
        click.echo(f'\n  FAIL: {len(errors)} error(s) found:\n')
        for err in errors:
            click.echo(f'    - {err}')
        raise SystemExit(1)

    if not quiet:
        click.echo('  OK: AGENTS.md sommaire matches harness/ frontmatters.')


if __name__ == '__main__':
    main()
