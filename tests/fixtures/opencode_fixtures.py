"""Fake opencode executables, standing for the opencode CLI."""

import json
import sys
from pathlib import Path

SESSIONS = [
    {'id': 'ses_aaa', 'title': 'First', 'updated': 1767225600, 'created': 1767225500},
    {'id': 'ses_bbb', 'title': 'Second', 'updated': 1767312000, 'created': 1767311900},
    {'id': 'ses_ccc', 'title': 'Third', 'updated': 1767398400, 'created': 1767398300},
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


def _write_executable(bin_dir: Path, content: str) -> None:
    """Write an executable named opencode into bin_dir."""
    bin_dir.mkdir(parents=True, exist_ok=True)
    script = bin_dir / 'opencode'
    script.write_text(content, encoding='utf-8')
    script.chmod(0o755)


def make_fake_opencode(bin_dir: Path, log: Path, sessions: list[dict] = SESSIONS) -> None:
    """Write an opencode that lists and exports sessions, and logs its calls."""
    _write_executable(
        bin_dir,
        FAKE_OPENCODE.format(
            python=sys.executable,
            log=str(log),
            sessions=json.dumps(sessions),
        ),
    )


def make_failing_opencode(bin_dir: Path) -> None:
    """Write an opencode whose every command fails."""
    _write_executable(
        bin_dir,
        f"#!{sys.executable}\nimport sys\nsys.stderr.write('boom\\n')\nsys.exit(1)\n",
    )


def make_opencode_failing_export(bin_dir: Path) -> None:
    """Write an opencode that exports ses_ccc and fails on the other sessions."""
    _write_executable(
        bin_dir,
        f'#!{sys.executable}\n'
        'import json, sys\n'
        "if sys.argv[2] == 'list':\n"
        f'    print({json.dumps(json.dumps(SESSIONS))})\n'
        "elif sys.argv[3] == 'ses_ccc':\n"
        "    print('{}')\n"
        'else:\n'
        "    sys.exit('boom')\n",
    )
