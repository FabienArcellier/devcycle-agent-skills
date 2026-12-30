"""Fail when an active ADR links to a project file that does not exist."""

import re
import sys
from pathlib import Path

ADR_DIR = Path(__file__).resolve().parent.parent / 'docs' / 'adr'


def main() -> None:
    missing = []
    for path in sorted(ADR_DIR.glob('[0-9]*.md')):
        text = path.read_text(encoding='utf-8')
        if re.search(r'^status: Deprecated', text, re.M):
            continue
        for target in re.findall(r'\]\((\.\./\.\./[^)#]+)', text):
            if not (ADR_DIR / target).exists():
                missing.append(f'{path.name}: {target} not found')
    if missing:
        sys.exit('\n'.join(missing))


if __name__ == '__main__':
    main()
