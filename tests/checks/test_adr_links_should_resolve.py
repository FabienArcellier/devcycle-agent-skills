"""Check that every active ADR links to project files that exist.

Rule: A `../../` link of an ADR that is not Deprecated points to an existing file or folder.
[adr-0001-01] Rationale: The reader of a decision follows its links to the files that carry it.
Alternative: Fix the link when the change moves, renames or deletes the file.

Good:
    >>> # [harness/work-review.md](../../harness/work-review.md)

Bad:
    >>> # [harness/removed.md](../../harness/removed.md)
"""

import re
from pathlib import Path

ADR_DIR = Path(__file__).resolve().parents[2] / 'docs' / 'adr'


def test_adr_links_should_resolve():
    adrs = sorted(ADR_DIR.glob('[0-9]*.md'))
    assert adrs, f'[adr-0001-01] no ADR found in {ADR_DIR}'

    violations = []
    for path in adrs:
        text = path.read_text(encoding='utf-8')
        if re.search(r'^status: Deprecated', text, re.M):
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            for target in re.findall(r'\]\((\.\./\.\./[^)#]+)', line):
                if not (ADR_DIR / target).exists():
                    violations.append(f'docs/adr/{path.name}:{number} {target} not found')

    assert not violations, '[adr-0001-01] Fix these links:\n' + '\n'.join(violations)
