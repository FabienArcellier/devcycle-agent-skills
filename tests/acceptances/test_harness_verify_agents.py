"""Rule: harness-verify-agents --fix regenerates the sommaire and verifies it."""

import subprocess
from pathlib import Path

import pytest


def write_doc(path: Path, title: str, description: str) -> None:
    """Write a harness document with valid frontmatter."""
    lines = ['---', f'title: {title}', f'description: {description}']
    lines.extend(['---', '', f'# {title}', '', 'Body.'])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def write_agents(path: Path, entries: list[str]) -> None:
    """Write an AGENTS.md file with a generated sommaire block."""
    content = '\n'.join(
        [
            '# AGENTS.md',
            '',
            '## Harness',
            '',
            '<!-- AUTO-GENERATED from harness/*.md frontmatters — do not edit by hand -->',
            '',
            *entries,
            '',
        ]
    )
    path.write_text(content, encoding='utf-8')


def pad_to_chars(path: Path, target_chars: int) -> None:
    """Append padding characters so the file holds exactly target_chars characters."""
    content = path.read_text(encoding='utf-8')
    assert len(content) <= target_chars
    path.write_text(content + 'x' * (target_chars - len(content)), encoding='utf-8')


def run_verify(root: Path, fix: bool = True, quiet: bool = False) -> subprocess.CompletedProcess[str]:
    """Run the installed harness-verify-agents command in a subprocess."""
    args = ['harness-verify-agents', str(root)]
    if fix:
        args.append('--fix')
    if quiet:
        args.append('--quiet')
    return subprocess.run(
        args,
        capture_output=True,
        text=True,
    )


def test_fix_should_regenerate_sommaire_and_exit_zero(tmp_path: Path) -> None:
    """Rule: --fix rewrites stale entries, verifies them, and exits 0."""
    write_doc(tmp_path / 'harness' / 'beta.md', 'Beta', 'Second topic')
    write_doc(tmp_path / 'harness' / 'alpha.md', 'Alpha', 'First topic')
    write_agents(tmp_path / 'AGENTS.md', ['- [harness/old.md](harness/old.md) - stale'])

    result = run_verify(tmp_path)

    assert result.returncode == 0, result.stdout + result.stderr
    agents = (tmp_path / 'AGENTS.md').read_text(encoding='utf-8')
    assert '- [harness/alpha.md](harness/alpha.md) - First topic' in agents
    assert '- [harness/beta.md](harness/beta.md) - Second topic' in agents
    assert agents.index('alpha.md') < agents.index('beta.md')
    assert 'old.md' not in agents


def test_fix_should_exit_one_when_error_remains(tmp_path: Path) -> None:
    """Rule: --fix regenerates valid entries but exits 1 while an error remains."""
    (tmp_path / 'harness').mkdir()
    (tmp_path / 'harness' / 'broken.md').write_text(
        '---\ntitle: Broken\ndescription: ' + 'x' * 120 + '\n---\n\n# Broken\n',
        encoding='utf-8',
    )
    write_doc(tmp_path / 'harness' / 'good.md', 'Good', 'Valid topic')
    write_agents(tmp_path / 'AGENTS.md', [])

    result = run_verify(tmp_path)

    assert result.returncode == 1
    assert 'description exceeds 100 characters' in result.stdout
    agents = (tmp_path / 'AGENTS.md').read_text(encoding='utf-8')
    assert '- [harness/good.md](harness/good.md) - Valid topic' in agents


def test_verify_should_reject_unquoted_colon_and_accept_quoted_description(tmp_path: Path) -> None:
    """Rule: an unquoted ': ' in a description fails YAML parsing while the quoted form passes."""
    unquoted = tmp_path / 'unquoted'
    (unquoted / 'harness').mkdir(parents=True)
    (unquoted / 'harness' / 'security.md').write_text(
        '---\ntitle: Security\ndescription: Sécurité : secrets\n---\n\n# Security\n',
        encoding='utf-8',
    )
    write_agents(
        unquoted / 'AGENTS.md',
        ['- [harness/security.md](harness/security.md) - Sécurité : secrets'],
    )

    result = run_verify(unquoted, fix=False)

    assert result.returncode == 1
    assert 'harness/security.md' in result.stdout

    quoted = tmp_path / 'quoted'
    (quoted / 'harness').mkdir(parents=True)
    (quoted / 'harness' / 'security.md').write_text(
        '---\ntitle: Security\ndescription: "Sécurité : secrets"\n---\n\n# Security\n',
        encoding='utf-8',
    )
    write_agents(
        quoted / 'AGENTS.md',
        ['- [harness/security.md](harness/security.md) - Sécurité : secrets'],
    )

    result = run_verify(quoted, fix=False)

    assert result.returncode == 0, result.stdout + result.stderr


def test_verify_should_reject_yaml_list_frontmatter_without_traceback(tmp_path: Path) -> None:
    """Rule: a frontmatter that is a YAML list exits 1 and names the file without a traceback."""
    (tmp_path / 'harness').mkdir()
    (tmp_path / 'harness' / 'list.md').write_text(
        '---\n- title: List\n- description: List root\n---\n\n# List\n',
        encoding='utf-8',
    )
    write_agents(tmp_path / 'AGENTS.md', ['- [harness/list.md](harness/list.md) - List root'])

    result = run_verify(tmp_path, fix=False)

    assert result.returncode == 1
    assert 'harness/list.md' in result.stdout
    assert 'Traceback' not in result.stdout + result.stderr


def test_verify_should_accept_unknown_frontmatter_key(tmp_path: Path) -> None:
    """Rule: an unknown frontmatter key such as order exits 0."""
    (tmp_path / 'harness').mkdir()
    (tmp_path / 'harness' / 'order.md').write_text(
        '---\ntitle: Order\ndescription: Ordered topic\norder: 3\n---\n\n# Order\n',
        encoding='utf-8',
    )
    write_agents(tmp_path / 'AGENTS.md', ['- [harness/order.md](harness/order.md) - Ordered topic'])

    result = run_verify(tmp_path, fix=False)

    assert result.returncode == 0, result.stdout + result.stderr


def test_fix_should_keep_scalar_text_and_join_folded_description(tmp_path: Path) -> None:
    """Rule: --fix writes scalars as in the source and folds a multi-line description onto one line."""
    (tmp_path / 'harness').mkdir()
    (tmp_path / 'harness' / 'date.md').write_text(
        '---\ntitle: Date\ndescription: 2026-12-30\n---\n\n# Date\n',
        encoding='utf-8',
    )
    (tmp_path / 'harness' / 'yes.md').write_text(
        '---\ntitle: Yes\ndescription: yes\n---\n\n# Yes\n',
        encoding='utf-8',
    )
    (tmp_path / 'harness' / 'version.md').write_text(
        '---\ntitle: Version\ndescription: 1.10\n---\n\n# Version\n',
        encoding='utf-8',
    )
    (tmp_path / 'harness' / 'folded.md').write_text(
        '---\ntitle: Folded\ndescription: >\n  First line\n  second line\n---\n\n# Folded\n',
        encoding='utf-8',
    )
    write_agents(tmp_path / 'AGENTS.md', [])

    result = run_verify(tmp_path)

    assert result.returncode == 0, result.stdout + result.stderr
    agents = (tmp_path / 'AGENTS.md').read_text(encoding='utf-8')
    assert '- [harness/date.md](harness/date.md) - 2026-12-30' in agents
    assert '- [harness/yes.md](harness/yes.md) - yes' in agents
    assert '- [harness/version.md](harness/version.md) - 1.10' in agents
    assert '- [harness/folded.md](harness/folded.md) - First line second line' in agents


def test_fix_should_keep_errored_entry_in_filename_order(tmp_path: Path) -> None:
    """Rule: --fix keeps the raw entry of a document in error, sorted by filename, and exits 1."""
    write_doc(tmp_path / 'harness' / 'alpha.md', 'Alpha', 'First topic')
    (tmp_path / 'harness' / 'beta.md').write_text(
        '---\ntitle: Beta\ndescription: Sécurité : secrets\n---\n\n# Beta\n',
        encoding='utf-8',
    )
    write_doc(tmp_path / 'harness' / 'gamma.md', 'Gamma', 'Third topic')
    write_agents(
        tmp_path / 'AGENTS.md',
        [
            '- [harness/gamma.md](harness/gamma.md) - stale gamma',
            '- [harness/beta.md](harness/beta.md) - beta raw entry',
            '- [harness/alpha.md](harness/alpha.md) - stale alpha',
        ],
    )

    result = run_verify(tmp_path)

    assert result.returncode == 1
    assert 'not in the correct order' not in result.stdout
    agents = (tmp_path / 'AGENTS.md').read_text(encoding='utf-8')
    assert '- [harness/alpha.md](harness/alpha.md) - First topic' in agents
    assert '- [harness/beta.md](harness/beta.md) - beta raw entry' in agents
    assert '- [harness/gamma.md](harness/gamma.md) - Third topic' in agents
    assert agents.index('alpha.md') < agents.index('beta.md') < agents.index('gamma.md')


def test_fix_should_create_entries_for_documents_in_error(tmp_path: Path) -> None:
    """Rule: --fix creates the entry of an errored document from its description or fallback text."""
    (tmp_path / 'harness').mkdir()
    (tmp_path / 'harness' / 'broken.md').write_text(
        '---\ntitle: Broken\ndescription: Sécurité : secrets\n---\n\n# Broken\n',
        encoding='utf-8',
    )
    (tmp_path / 'harness' / 'untitled.md').write_text(
        '---\ndescription: Parsed description\n---\n\n# Untitled\n',
        encoding='utf-8',
    )
    write_agents(tmp_path / 'AGENTS.md', [])

    result = run_verify(tmp_path)

    assert result.returncode == 1
    assert 'missing from AGENTS.md sommaire' not in result.stdout
    agents = (tmp_path / 'AGENTS.md').read_text(encoding='utf-8')
    assert '- [harness/broken.md](harness/broken.md) - invalid frontmatter, fix this document' in agents
    assert '- [harness/untitled.md](harness/untitled.md) - Parsed description' in agents


def test_verify_should_not_report_order_error_for_sorted_sommaire_with_errored_document(tmp_path: Path) -> None:
    """Rule: without --fix, a sorted sommaire containing an errored document reports no order error."""
    write_doc(tmp_path / 'harness' / 'alpha.md', 'Alpha', 'First topic')
    (tmp_path / 'harness' / 'beta.md').write_text(
        '---\ntitle: Beta\ndescription: Sécurité : secrets\n---\n\n# Beta\n',
        encoding='utf-8',
    )
    write_agents(
        tmp_path / 'AGENTS.md',
        [
            '- [harness/alpha.md](harness/alpha.md) - First topic',
            '- [harness/beta.md](harness/beta.md) - beta raw entry',
        ],
    )

    result = run_verify(tmp_path, fix=False)

    assert result.returncode == 1
    assert 'harness/beta.md' in result.stdout
    assert 'not in the correct order' not in result.stdout


def test_verify_should_report_empty_description(tmp_path: Path) -> None:
    """Rule: an empty description is still reported as empty."""
    (tmp_path / 'harness').mkdir()
    (tmp_path / 'harness' / 'empty.md').write_text(
        '---\ntitle: Empty\ndescription:\n---\n\n# Empty\n',
        encoding='utf-8',
    )
    write_agents(tmp_path / 'AGENTS.md', ['- [harness/empty.md](harness/empty.md) - Empty topic'])

    result = run_verify(tmp_path, fix=False)

    assert result.returncode == 1
    assert 'harness/empty.md: description is empty' in result.stdout


BUDGET_CASES = [
    ('agents', 1000, 4000, 'AGENTS.md'),
    ('document', 1500, 6000, 'harness/alpha.md'),
    ('total', 6000, 24000, 'total'),
]


def write_budget_project(root: Path, budget: str, total_chars: int) -> None:
    """Write a valid project whose chosen budget sits exactly at its character limit."""
    if budget == 'agents':
        write_doc(root / 'harness' / 'alpha.md', 'Alpha', 'First topic')
        write_agents(root / 'AGENTS.md', ['- [harness/alpha.md](harness/alpha.md) - First topic'])
        pad_to_chars(root / 'AGENTS.md', total_chars)
    elif budget == 'document':
        write_doc(root / 'harness' / 'alpha.md', 'Alpha', 'First topic')
        write_agents(root / 'AGENTS.md', ['- [harness/alpha.md](harness/alpha.md) - First topic'])
        pad_to_chars(root / 'harness' / 'alpha.md', total_chars)
    else:
        entries = []
        for name in ('alpha', 'beta', 'delta', 'gamma'):
            write_doc(root / 'harness' / f'{name}.md', name.title(), f'{name} topic')
            entries.append(f'- [harness/{name}.md](harness/{name}.md) - {name} topic')
            pad_to_chars(root / 'harness' / f'{name}.md', 5500)
        write_agents(root / 'AGENTS.md', entries)
        pad_to_chars(root / 'AGENTS.md', total_chars - 4 * 5500)


@pytest.mark.parametrize(('budget', 'budget_tokens', 'limit_chars', 'label'), BUDGET_CASES)
def test_verify_should_warn_only_above_each_budget_limit(
    tmp_path: Path, budget: str, budget_tokens: int, limit_chars: int, label: str
) -> None:
    """Rule: each budget is silent at the limit and warns one character above it with exit code 0."""
    at_limit = tmp_path / 'at-limit'
    write_budget_project(at_limit, budget, limit_chars)
    at_limit_result = run_verify(at_limit, fix=False)
    assert at_limit_result.returncode == 0, at_limit_result.stdout + at_limit_result.stderr
    assert 'WARN' not in at_limit_result.stdout

    above = tmp_path / 'above'
    write_budget_project(above, budget, limit_chars + 1)
    above_result = run_verify(above, fix=False)
    assert above_result.returncode == 0, above_result.stdout + above_result.stderr
    assert 'WARN' in above_result.stdout
    assert label in above_result.stdout
    assert str(budget_tokens) in above_result.stdout
    assert 'harness/budgets.toml' in above_result.stdout


def test_fix_should_print_warnings_and_quiet_should_hide_them(tmp_path: Path) -> None:
    """Rule: --fix prints budget warnings and exits 0, while --quiet hides them with and without --fix."""
    write_doc(tmp_path / 'harness' / 'alpha.md', 'Alpha', 'First topic')
    write_agents(tmp_path / 'AGENTS.md', ['- [harness/alpha.md](harness/alpha.md) - First topic'])
    pad_to_chars(tmp_path / 'harness' / 'alpha.md', 6001)

    fixed = run_verify(tmp_path, fix=True, quiet=False)
    assert fixed.returncode == 0, fixed.stdout + fixed.stderr
    assert 'WARN' in fixed.stdout
    assert 'harness/alpha.md' in fixed.stdout

    fixed_quiet = run_verify(tmp_path, fix=True, quiet=True)
    assert fixed_quiet.returncode == 0, fixed_quiet.stdout + fixed_quiet.stderr
    assert 'WARN' not in fixed_quiet.stdout

    quiet = run_verify(tmp_path, fix=False, quiet=True)
    assert quiet.returncode == 0, quiet.stdout + quiet.stderr
    assert 'WARN' not in quiet.stdout


def test_verify_should_apply_adjusted_budget_and_keep_missing_defaults(tmp_path: Path) -> None:
    """Rule: budgets.toml overrides one key while keys absent from the file keep their default."""
    write_doc(tmp_path / 'harness' / 'alpha.md', 'Alpha', 'First topic')
    pad_to_chars(tmp_path / 'harness' / 'alpha.md', 400)
    write_agents(tmp_path / 'AGENTS.md', ['- [harness/alpha.md](harness/alpha.md) - First topic'])
    pad_to_chars(tmp_path / 'AGENTS.md', 4001)
    (tmp_path / 'harness' / 'budgets.toml').write_text('document = 50\n', encoding='utf-8')

    result = run_verify(tmp_path, fix=False)

    assert result.returncode == 0, result.stdout + result.stderr
    assert 'over the 50-token budget' in result.stdout
    assert 'over the 1000-token budget' in result.stdout
    assert 'total is about' not in result.stdout


@pytest.mark.parametrize(
    'content',
    [
        'not = [\n',
        'unknown = 100\n',
        'document = 0\n',
    ],
)
def test_verify_should_reject_invalid_budgets_file(tmp_path: Path, content: str) -> None:
    """Rule: invalid TOML, an unknown key and a non-positive value each exit 1 and name budgets.toml."""
    write_doc(tmp_path / 'harness' / 'alpha.md', 'Alpha', 'First topic')
    write_agents(tmp_path / 'AGENTS.md', ['- [harness/alpha.md](harness/alpha.md) - First topic'])
    (tmp_path / 'harness' / 'budgets.toml').write_text(content, encoding='utf-8')

    result = run_verify(tmp_path, fix=False)

    assert result.returncode == 1
    assert 'harness/budgets.toml' in result.stdout
    assert 'Traceback' not in result.stdout + result.stderr
