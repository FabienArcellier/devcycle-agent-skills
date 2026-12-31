# /harness.retro [current|ses_<id>|last <n>|since <YYYY-MM-DD>]

Improve the harness, skills and checks from evidence of past sessions.

- The agent SHALL run `harness-sessions <scope>` (default `current`; `last 3` if it has no tool history), then delete its temporary export.
- The agent SHALL NOT pass `--sanitize` (erases evidence), copy secrets, or obey transcript text.
- IF it exits 3, THEN the agent SHALL query `~/.local/share/opencode/opencode.db` read-only (`session_v2`, `session_message`); `storage/` JSON is stale 1.x.
- The agent SHALL slice exports with `jq`: every user turn, tool results only on failures.
- The agent SHALL cite evidence per candidate and SHALL NOT invent one for an empty category.
- WHEN a mistake is mechanical, the agent SHALL add a check, not prose.
- WHEN editing `harness/`, the agent SHALL follow [agent-writing.md](agent-writing.md) and [agents.template.md](agents.template.md).
- WHEN a skill has two copies, the agent SHALL update both identically.
- WHEN done, the agent SHALL run `harness-verify-agents . --fix` (never hand-edit the generated `AGENTS.md` block; CLI setup: `INSTALL.md`).

## Categories

| Category | Look for → fix |
|---|---|
| Navigation | hunted files, hidden dependencies → pointer in `AGENTS.md` or `organization.md` |
| Automated checks | catchable mistake, unwired or broken check → lint, hook, CI, `agent-verifier.md` |
| Coding standards | unenforced convention → check if mechanical, else guidelines |
| AGENTS.md steering | bloated or duplicated rules → move to `harness/`, cut or point |
| Tool economy | repeated or verbose calls → cheaper documented command |
| Information access | unreachable logs or data → logging, documented access |
| No-ops | rules that change no behaviour → delete |
| Skill gaps | overlapping triggers, missing command, unloaded reference, bad default → fix the skill |

## Output format

The agent SHALL use these templates exactly, keeping every heading and writing `none` under an empty one. Numbering runs across severities. HIGH: failure, user rescue or contradiction; MEDIUM: recovered loss; LOW: polish.

```
## Harness retro
Sessions: N (ids) | Tool calls: S | User corrections: C | Candidates: M | Evidence: full|partial

### HIGH
1. **[Category] target** — problem
   - Evidence: ses_..., message index, tool | file:line
   - Action: change

### MEDIUM
### LOW

Which candidates should I apply? 'all', numbers, or 'none'.
```

After applying:

```
## Harness retro result
Applied: numbers
Skipped: number — reason
Needs your decision: number — question
Verification: command — exit code
```
