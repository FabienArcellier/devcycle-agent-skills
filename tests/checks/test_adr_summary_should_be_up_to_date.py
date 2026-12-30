"""Check that the ADR summary of docs/adr/README.md matches the ADR front matter.

Rule: The table between the `adr:start` and `adr:end` markers is the one generated from the `title`, `summary` and
`status` of each ADR.
[adr-0001-01] Rationale: The summary is the reference list of capabilities.
Alternative: Regenerate it, never edit it by hand: `python3 tests/checks/test_adr_summary_should_be_up_to_date.py`.

Good:
    >>> # a front matter changes, then: python3 tests/checks/test_adr_summary_should_be_up_to_date.py

Bad:
    >>> # a row of docs/adr/README.md edited by hand
"""

import re
from pathlib import Path

ADR_DIR = Path(__file__).resolve().parents[2] / 'docs' / 'adr'
README = ADR_DIR / 'README.md'
START, END = '<!-- adr:start -->', '<!-- adr:end -->'
STATUSES = ('Applied', 'Deprecated')


def read_front_matter(path: Path) -> dict[str, str]:
    match = re.match(r'---\n(.*?)\n---\n', path.read_text(encoding='utf-8'), re.S)
    values = {}
    for line in match.group(1).splitlines() if match else []:
        key, _, value = line.partition(':')
        values[key.strip()] = value.strip().strip('"')
    for key in ('title', 'summary', 'status'):
        if not values.get(key):
            raise ValueError(f"[adr-0001-01] docs/adr/{path.name}:1 missing '{key}' in the front matter")
    if values['status'] not in STATUSES:
        raise ValueError(f'[adr-0001-01] docs/adr/{path.name}:1 status must be Applied or Deprecated')
    return values


def build_table() -> str:
    adrs = [(path, read_front_matter(path)) for path in ADR_DIR.glob('[0-9][0-9][0-9][0-9]-*.md')]
    rows = ['| ADR | Capability | Summary | Status |', '|-----|------------|---------|--------|']
    for path, meta in sorted(adrs, key=lambda item: item[1]['title']):
        if meta['status'] == 'Deprecated':
            continue
        cells = [meta[key].replace('|', '\\|') for key in ('title', 'summary', 'status')]
        link = f'[{path.name[:4]}]({path.name.replace(" ", "%20")})'
        rows.append(f'| {link} | {" | ".join(cells)} |')
    return '\n'.join(rows)


def build_readme() -> str:
    """Return the README with its summary table generated again."""
    current = README.read_text(encoding='utf-8')
    if START not in current or END not in current:
        raise ValueError(f'[adr-0001-01] docs/adr/README.md:1 missing {START} or {END}')
    head, rest = current.split(START, 1)
    return f'{head}{START}\n{build_table()}\n{END}{rest.split(END, 1)[1]}'


def test_adr_summary_should_be_up_to_date():
    assert list(ADR_DIR.glob('[0-9]*.md')), f'[adr-0001-01] no ADR found in {ADR_DIR}'
    assert README.read_text(encoding='utf-8') == build_readme(), (
        '[adr-0001-01] docs/adr/README.md:1 the summary is stale; run python3 tests/checks/test_adr_summary_should_be_up_to_date.py'
    )


if __name__ == '__main__':
    README.write_text(build_readme(), encoding='utf-8')
