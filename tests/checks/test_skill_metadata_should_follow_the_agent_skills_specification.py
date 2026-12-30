"""Check that every skill declares a valid name and description.

Rule: The `name` of `skills/<name>/SKILL.md` has at most 64 lowercase letters, digits and hyphens and matches the
folder name; its `description` has at most 1024 characters.
[adr-0002-02] Rationale: The skills CLI skips a skill without them, and the specification keeps it portable.
Alternative: The guideline in `harness/skillsh-pack.md`; it does not fail when a skill breaks the rule.

Good:
    >>> # skills/harness/SKILL.md
    >>> # name: harness

Bad:
    >>> # skills/harness/SKILL.md
    >>> # name: Harness_Skill
"""

import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
NAME_PATTERN = re.compile(r'[a-z0-9-]{1,64}')
DESCRIPTION_MAX_LENGTH = 1024
BLOCK_MARKERS = {'', '>', '>-', '|', '|-'}


def _read_fields(text):
    """Return {key: (value, line)} for the top level keys of the frontmatter, None without frontmatter."""
    lines = text.splitlines()
    if not lines or lines[0] != '---' or '---' not in lines[1:]:
        return None
    fields = {}
    key = None
    for number, line in enumerate(lines[1 : lines.index('---', 1)], start=2):
        match = re.match(r'([A-Za-z0-9_-]+):(.*)', line)
        if match:
            key = match.group(1)
            value = match.group(2).strip()
            fields[key] = ('' if value in BLOCK_MARKERS else value.strip('\'"'), number)
        elif key and line.startswith(' '):
            value, first_line = fields[key]
            fields[key] = (f'{value} {line.strip()}'.strip(), first_line)
    return fields


def test_skill_metadata_should_follow_the_agent_skills_specification():
    manifests = sorted(PROJECT_ROOT.glob('skills/*/SKILL.md'))
    assert manifests, f'[adr-0002-02] no skills/*/SKILL.md found from {PROJECT_ROOT}'

    violations = []
    for path in manifests:
        relative = path.relative_to(PROJECT_ROOT)
        try:
            fields = _read_fields(path.read_text(encoding='utf-8'))
        except UnicodeDecodeError as error:
            violations.append(f'{relative}:1 cannot be parsed ({error}); save the file as UTF-8')
            continue
        if fields is None:
            violations.append(f'{relative}:1 has no frontmatter; add one between two --- lines')
            continue
        name, name_line = fields.get('name', ('', 1))
        description, description_line = fields.get('description', ('', 1))
        folder = path.parent.name
        if not NAME_PATTERN.fullmatch(name) or name != folder:
            violations.append(
                f'{relative}:{name_line} name is {name!r}; set it to the folder name {folder!r}, '
                'at most 64 lowercase letters, digits and hyphens'
            )
        if not 0 < len(description) <= DESCRIPTION_MAX_LENGTH:
            violations.append(
                f'{relative}:{description_line} description has {len(description)} characters; '
                f'write 1 to {DESCRIPTION_MAX_LENGTH}'
            )

    assert not violations, '[adr-0002-02] Fix the frontmatter of these skills:\n' + '\n'.join(violations)
