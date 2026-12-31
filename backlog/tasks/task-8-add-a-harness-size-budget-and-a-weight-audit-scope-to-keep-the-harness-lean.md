---
id: task-8
depends: []
flags:
  researched: false
  planned: false
  implemented: false
  reviewed: false
  done: false
---

## Description

Keep a harness from growing too verbose for the model that reads it. Two separate controls:

1. **Size budget** in `harness-verify-agents`: it measures volume, whatever the model. Token estimate: characters / 4.

   | Target | Budget (tokens) |
   |--------|-----------------|
   | `AGENTS.md` | 1000 |
   | each `harness/*.md` | 1500 |
   | `AGENTS.md` and `harness/*.md` together | 6000 |

   An overrun prints a warning and leaves the exit code unchanged. The budgets are starting values that a project can adjust.

2. **`/harness.audit weight`**: it finds the sentences that the target model does not need.
   - The scope is explicit and stays out of `all`, because it starts subagents and costs more.
   - It starts with the files that the size budget flags.
   - It sorts project facts from behaviour rules. A project fact stays, unless the agent can derive it from the repository.
   - It gives each behaviour rule 3 trials: a fresh subagent on the target model does a small task without the harness.
   - It proposes a rule for deletion only when all 3 trials follow it. The user decides.
   - A rule about security or an irreversible action stays, whatever the trials show.
   - The report names the tested model, lists each proposed sentence with its evidence and gives no compliance score.
   - The default target model is the session model. An argument names another one. A harness that several models share is tested on the weakest one.

### Benefits

- Harness growth is visible at each work review, which already runs `harness-verify-agents`.
- A deletion rests on observed behaviour, not on the opinion of the model.

### Risks

- A size threshold can push authors to compress or split a document artificially.
- 3 trials do not prove that a rule is useless.
- A subagent that still loads `AGENTS.md` or `harness/` follows the rule, so the trial wrongly marks it as useless.

## Implementation Plan

### Todo

- [ ] Warn on a budget overrun in `harness-verify-agents`

`uv run pytest tests/acceptances/test_harness_verify_agents.py` passes with the Test Plan cases.

- [ ] Let a project adjust the budgets

A test proves that an adjusted budget changes the warnings, and `references/harness.audit.md` or `INSTALL.md` says how to set it.

- [ ] Add the `weight` scope to `/harness.audit`

A read of `references/harness.audit.md` finds each bullet of point 2 of the Description, written per `docs/adr/0003-skill-instructions.md`, with its own report format.

- [ ] List the `weight` scope where the audit scopes appear

`rg -n "harness.audit" skills/harness` shows no scope list that omits `weight`.

- [ ] Run the work review

Each command of `harness/work-review.md` that matches a changed path exits 0.

### Files

- `skills/harness/scripts/verify_agents.py`
- `skills/harness/references/harness.audit.md`
- `skills/harness/SKILL.md`
- `skills/harness/INSTALL.md`
- `tests/acceptances/test_harness_verify_agents.py`

### Test Plan

- Test category: acceptance — `tests/acceptances/test_harness_verify_agents.py`
  - Scenario: each of the three budgets warns when exceeded and stays silent at the limit; the exit code stays 0; `--fix` prints the warnings too
  - Environment: `tmp_path` project with real `AGENTS.md` and `harness/` files
  - Runner: `uv run pytest tests/acceptances/test_harness_verify_agents.py`
- Test category: acceptance — `tests/acceptances/test_harness_verify_agents.py`
  - Scenario: an adjusted budget replaces the default one
  - Environment: `tmp_path` project with real files
  - Runner: `uv run pytest tests/acceptances/test_harness_verify_agents.py`
- Behavior deliberately not tested: the `weight` scope; it is agent instruction text with no executable behavior.

## Implementation note

- In `scripts/verify_agents.py`, `verify()` already returns a `warnings` list that stays empty. The `--fix` branch of `main` discards it.
- Open for the plan: the way to adjust the budgets (CLI option or project file), and the effect of `--quiet` on warnings.
- Open for the plan: how to isolate a trial from the harness, for example a copy of the repository without `AGENTS.md` and `harness/`. A user-level instruction file can still leak into the subagent.
- Estimate on 2026-12-31 for this repository: `AGENTS.md` about 360 tokens, total about 4200, and only `harness/harness-docs-adr.md` (about 2000) exceeds its budget.

## Research

- Research report: not written yet
- Key findings: none

## Further consideration

- Extend `/harness.retro` with the harness documents that sessions actually read.
- Evaluate reference tasks with and without the harness, if the gain must be demonstrated.
- task-7 also edits `references/harness.audit.md` and `SKILL.md`.
