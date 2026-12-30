"""Generate the ADR summary table of docs/adr/README.md from the ADR front matter."""

import re
import sys
from pathlib import Path

ADR_DIR = Path(__file__).resolve().parent.parent / 'docs' / 'adr'
START, END = '<!-- adr:start -->', '<!-- adr:end -->'
STATUSES = ('Applied', 'Deprecated')


def fail(message: str) -> None:
    sys.exit(f'adr_summary: {message}')


def read_front_matter(path: Path) -> dict[str, str]:
    match = re.match(r'---\n(.*?)\n---\n', path.read_text(encoding='utf-8'), re.S)
    values = {}
    for line in match.group(1).splitlines() if match else []:
        key, _, value = line.partition(':')
        values[key.strip()] = value.strip().strip('"')
    for key in ('title', 'summary', 'status'):
        if not values.get(key):
            fail(f"{path.name}: missing '{key}'")
    if values['status'] not in STATUSES:
        fail(f'{path.name}: status must be Applied or Deprecated')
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


def main() -> None:
    readme = ADR_DIR / 'README.md'
    current = readme.read_text(encoding='utf-8')
    if START not in current or END not in current:
        fail(f'{readme.name}: missing {START} or {END}')
    head, rest = current.split(START, 1)
    tail = rest.split(END, 1)[1]
    expected = f'{head}{START}\n{build_table()}\n{END}{tail}'
    if '--check' in sys.argv[1:]:
        if expected != current:
            fail('docs/adr/README.md is stale, run python3 scripts/adr_summary.py')
    else:
        readme.write_text(expected, encoding='utf-8')


if __name__ == '__main__':
    main()
