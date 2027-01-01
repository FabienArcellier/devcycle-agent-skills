"""Rule: harness-scan reports config files, git hooks and statically configured hard limits."""

import json
import os
import subprocess
from pathlib import Path

import pytest


def hook_environment() -> dict[str, str]:
    """Return the environment with the developer global git config disabled."""
    return {**os.environ, 'GIT_CONFIG_GLOBAL': '/dev/null'}


def run_scan(directory: Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    """Run the installed harness-scan command on directory."""
    return subprocess.run(
        ['harness-scan', str(directory)],
        capture_output=True,
        text=True,
        env=env,
    )


def init_repository(path: Path) -> None:
    """Create a real git repository in path."""
    subprocess.run(['git', 'init', '-q', str(path)], check=True, env=hook_environment())


def write_hook(path: Path, executable: bool = True) -> None:
    """Write a hook script at path with the requested executable bit."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('#!/bin/sh\nexit 0\n', encoding='utf-8')
    path.chmod(0o755 if executable else 0o644)


def test_scan_should_report_statically_readable_limits(tmp_path: Path) -> None:
    """Rule: every statically readable hard-limit key is reported with its file."""
    (tmp_path / 'pyproject.toml').write_text(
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
        + '\n',
        encoding='utf-8',
    )
    (tmp_path / 'setup.cfg').write_text(
        '[flake8]\nmax-line-length = 79\nmax-complexity = 10\n',
        encoding='utf-8',
    )
    (tmp_path / '.editorconfig').write_text(
        'root = true\n\n[*]\nindent_size = 4\nmax_line_length = 120\n',
        encoding='utf-8',
    )
    (tmp_path / 'package.json').write_text(
        json.dumps({'prettier': {'printWidth': 110}}),
        encoding='utf-8',
    )
    (tmp_path / '.prettierrc.json').write_text(
        json.dumps({'printWidth': 90}),
        encoding='utf-8',
    )
    (tmp_path / 'Makefile').write_text('test:\n\tpytest\n', encoding='utf-8')

    result = run_scan(tmp_path)

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    records = {(item['source'], item['key'], str(item['value'])) for item in payload['limits']}
    expected = {
        ('pyproject.toml', 'tool.ruff.line-length', '100'),
        ('pyproject.toml', 'tool.black.line-length', '88'),
        ('pyproject.toml', 'tool.ruff.indent-width', '4'),
        ('pyproject.toml', 'tool.ruff.lint.mccabe.max-complexity', '12'),
        ('pyproject.toml', 'tool.ruff.lint.select', 'PLR0915'),
        ('pyproject.toml', 'tool.pylint.messages_control.max-module-lines', '500'),
        ('pyproject.toml', 'tool.pylint.messages_control.max-args', '5'),
        ('pyproject.toml', 'tool.pylint.messages_control.max-statements', '50'),
        ('setup.cfg', 'max-line-length', '79'),
        ('setup.cfg', 'max-complexity', '10'),
        ('.editorconfig', 'max_line_length', '120'),
        ('.editorconfig', 'indent_size', '4'),
        ('package.json', 'prettier.printWidth', '110'),
        ('.prettierrc.json', 'printWidth', '90'),
    }
    assert expected <= records
    for filename in (
        'pyproject.toml',
        'setup.cfg',
        '.editorconfig',
        'package.json',
        '.prettierrc.json',
        'Makefile',
    ):
        assert filename in payload['config_files']


def test_scan_should_omit_unset_limits(tmp_path: Path) -> None:
    """Rule: a limit absent from config files does not appear in the output."""
    (tmp_path / 'pyproject.toml').write_text(
        '[tool.ruff]\nline-length = 88\n',
        encoding='utf-8',
    )

    result = run_scan(tmp_path)

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload['limits'] == [
        {
            'limit': 'line_length',
            'key': 'tool.ruff.line-length',
            'value': 88,
            'source': 'pyproject.toml',
        }
    ]


def test_scan_should_report_javascript_eslint_config_for_manual_read(tmp_path: Path) -> None:
    """Rule: a JavaScript ESLint config is reported for the agent to read."""
    (tmp_path / 'eslint.config.js').write_text(
        "export default [{ rules: { 'max-len': ['error', 100] } }];\n",
        encoding='utf-8',
    )

    result = run_scan(tmp_path)

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert 'eslint.config.js' in payload['config_files']
    manual = {item['file']: item for item in payload['manual_reads']}
    assert 'eslint.config.js' in manual
    assert set(manual['eslint.config.js']['keys']) == {
        'max-len',
        'max-lines',
        'max-lines-per-function',
        'complexity',
    }
    assert payload['limits'] == []


def test_scan_missing_directory_should_exit_one(tmp_path: Path) -> None:
    """Rule: a missing directory makes the command exit 1."""
    result = run_scan(tmp_path / 'missing')

    assert result.returncode == 1
    assert result.stdout == ''
    assert result.stderr.strip()


def test_scan_should_omit_severity_only_eslint_rules(tmp_path: Path) -> None:
    """Rule: an ESLint rule with a severity and no option sets no limit."""
    rules = {
        'complexity': 2,
        'max-lines': 'error',
        'max-lines-per-function': ['warn'],
        'max-len': ['error', {'tabWidth': 4}],
    }
    (tmp_path / '.eslintrc.json').write_text(json.dumps({'rules': rules}), encoding='utf-8')

    result = run_scan(tmp_path)

    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)['limits'] == []


def test_scan_should_report_unparsable_eslintrc_for_manual_read(tmp_path: Path) -> None:
    """Rule: an ESLint JSON config with comments is left to the agent to read."""
    (tmp_path / '.eslintrc.json').write_text('{\n // note\n "rules": {}\n}\n', encoding='utf-8')

    result = run_scan(tmp_path)

    assert result.returncode == 0, result.stderr
    manual = json.loads(result.stdout)['manual_reads']
    assert [item['file'] for item in manual] == ['.eslintrc.json']


@pytest.mark.parametrize(
    ('name', 'content', 'key', 'value'),
    [
        ('ruff.toml', 'line-length = 90\n', 'line-length', 90),
        ('tox.ini', '[flake8]\nmax-line-length = 91\n', 'max-line-length', 91),
        ('.prettierrc', 'printWidth: 92\n', 'printWidth', 92),
        ('.eslintrc.json', '{"rules": {"max-len": ["error", 93]}}', 'rules.max-len', 93),
    ],
)
def test_scan_should_read_limit_from_file(tmp_path: Path, name: str, content: str, key: str, value: int) -> None:
    """Rule: each remaining config format yields its configured limit."""
    (tmp_path / name).write_text(content, encoding='utf-8')

    result = run_scan(tmp_path)

    assert result.returncode == 0, result.stderr
    records = [(item['key'], item['value']) for item in json.loads(result.stdout)['limits']]
    assert records == [(key, value)]


@pytest.mark.parametrize(
    ('name', 'content'),
    [
        ('pyproject.toml', b'[tool\n'),
        ('package.json', b'{'),
        ('setup.cfg', b'max-line-length = 1\n'),
        ('ruff.toml', b'[lint\n'),
        ('.prettierrc.json', b'{'),
        ('.editorconfig', b'\xff\xfe'),
        ('.eslintrc.json', b'\xff\xfe'),
    ],
)
def test_scan_should_list_unreadable_config_and_continue(tmp_path: Path, name: str, content: bytes) -> None:
    """Rule: a broken config file is listed and the other files are still read."""
    (tmp_path / name).write_bytes(content)
    (tmp_path / 'tox.ini').write_text('[flake8]\nmax-line-length = 91\n', encoding='utf-8')

    result = run_scan(tmp_path)

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert [item['file'] for item in payload['unreadable']] == [name]
    assert [item['value'] for item in payload['limits']] == [91]


def test_scan_should_report_only_active_git_hooks(tmp_path: Path) -> None:
    """Rule: harness-scan reports executable hooks named after a git hook and omits the others."""
    init_repository(tmp_path)
    hooks_dir = tmp_path / '.git' / 'hooks'
    write_hook(hooks_dir / 'pre-commit')
    write_hook(hooks_dir / 'commit-msg')
    write_hook(hooks_dir / 'pre-commit.sample')
    write_hook(hooks_dir / 'post-commit', executable=False)
    write_hook(hooks_dir / 'helper')

    result = run_scan(tmp_path, env=hook_environment())

    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)['hooks'] == ['.git/hooks/commit-msg', '.git/hooks/pre-commit']


def test_scan_should_read_hooks_from_configured_hooks_path(tmp_path: Path) -> None:
    """Rule: harness-scan reads hooks from core.hooksPath from the root and a sub-project."""
    init_repository(tmp_path)
    subprocess.run(
        ['git', '-C', str(tmp_path), 'config', 'core.hooksPath', 'custom/hooks'],
        check=True,
        env=hook_environment(),
    )
    write_hook(tmp_path / 'custom' / 'hooks' / 'pre-commit')
    write_hook(tmp_path / '.git' / 'hooks' / 'commit-msg')

    root_result = run_scan(tmp_path, env=hook_environment())

    assert root_result.returncode == 0, root_result.stderr
    assert json.loads(root_result.stdout)['hooks'] == ['custom/hooks/pre-commit']

    sub_project = tmp_path / 'sub'
    sub_project.mkdir()
    sub_result = run_scan(sub_project, env=hook_environment())

    assert sub_result.returncode == 0, sub_result.stderr
    assert json.loads(sub_result.stdout)['hooks'] == ['../custom/hooks/pre-commit']


def test_scan_should_report_no_hooks_in_repository_without_active_hook(tmp_path: Path) -> None:
    """Rule: a repository with no installed hook reports an empty hooks list."""
    init_repository(tmp_path)

    result = run_scan(tmp_path, env=hook_environment())

    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)['hooks'] == []


def test_scan_should_report_no_hooks_outside_git(tmp_path: Path) -> None:
    """Rule: a directory outside git reports an empty hooks list."""
    plain = tmp_path / 'plain'
    plain.mkdir()

    result = run_scan(plain, env=hook_environment())

    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)['hooks'] == []


@pytest.mark.skipif(os.geteuid() == 0, reason='root reads every directory')
@pytest.mark.parametrize('mode', [0o000, 0o444])
def test_scan_should_list_unreadable_hooks_directory(tmp_path: Path, mode: int) -> None:
    """Rule: a hooks directory that cannot be read is listed under unreadable."""
    init_repository(tmp_path)
    hooks_dir = tmp_path / '.git' / 'hooks'
    write_hook(hooks_dir / 'pre-commit')
    hooks_dir.chmod(mode)

    try:
        result = run_scan(tmp_path, env=hook_environment())
    finally:
        hooks_dir.chmod(0o755)

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload['hooks'] == []
    assert [item['file'] for item in payload['unreadable']] == ['.git/hooks']


@pytest.mark.parametrize(
    'relative_path',
    [
        '.pre-commit-config.yaml',
        '.pre-commit-config.yml',
        '.husky/pre-commit',
        '.husky/commit-msg',
        'lefthook.yml',
        'lefthook.toml',
        '.lefthook.yaml',
        '.lefthook.json',
        '.githooks/pre-commit',
    ],
)
def test_scan_should_list_hook_config_files_in_clone(tmp_path: Path, relative_path: str) -> None:
    """Rule: hook configuration files are listed in a clone with no installed hook."""
    init_repository(tmp_path)
    target = tmp_path / relative_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text('', encoding='utf-8')

    result = run_scan(tmp_path, env=hook_environment())

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert relative_path in payload['config_files']
    assert payload['hooks'] == []
