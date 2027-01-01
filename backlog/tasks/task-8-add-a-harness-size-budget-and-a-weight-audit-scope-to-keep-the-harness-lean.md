---
id: task-8
depends: []
flags:
  researched: true
  planned: true
  implemented: true
  reviewed: true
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

   An overrun prints a warning and leaves the exit code unchanged. The budgets are starting values that a project adjusts in an optional `harness/budgets.toml`, where a missing key keeps its default:

   ```toml
   agents = 1000    # AGENTS.md
   document = 1500  # each harness/*.md
   total = 6000     # AGENTS.md and harness/*.md together
   ```

2. **`/harness.audit weight [model]`**: it finds the sentences that the target model does not need.
   - The scope is explicit and stays out of `all`, because it starts agents and costs more.
   - It starts with the files that the size budget flags.
   - It sorts project facts from behaviour rules. A project fact stays, unless the agent can derive it from the repository.
   - It gives each behaviour rule 3 trials: a fresh headless agent on the target model does a small task in a copy of the project without the harness.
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
- A trial agent that still receives the rule, from the harness or from a user-level instruction file, follows it, so the trial wrongly marks it as useless.
- A trial task that never calls for the rule proves nothing about it.
- A trial agent runs commands on the host, outside a sandbox.

## Implementation Plan

### Todo

- [x] Warn on a budget overrun in `harness-verify-agents`

`verify()` fills `warnings` as soon as the harness documents are found, before its sommaire early return. `main` prints them in both modes, and `--quiet` hides them in both modes. A warning names the file (or the total), the estimate, the budget and `harness/budgets.toml`. An estimate warns when `characters / 4 > budget`, without rounding. The budget, `--fix` and `--quiet` entries of the Test Plan pass.

- [x] Read the adjusted budgets from `harness/budgets.toml`

Invalid TOML, an unknown key or a value that is not a positive integer is an error that names the file and exits 1. The adjusted and invalid budget entries of the Test Plan pass.

- [x] Document the budgets in `references/harness.audit.md`

The structure section gives the three defaults and the `harness/budgets.toml` keys, and says that a warning calls for the `weight` scope, not for compressing or splitting the document.

- [x] Write the `weight` procedure in `references/harness.audit.weight.md`

A read finds each bullet of point 2 of the Description and each step of "Weight procedure" below, written per `harness/skill-instructions.md`, and a report format without score.

- [x] Expose the `weight` scope

`references/harness.audit.md` lists `weight [model]` in its scopes, says that neither `repo` nor `all` runs it, and sends it to the new reference instead of sections 1 to 8. `SKILL.md` names `weight` in the command table and says when to use it. `rg -n "harness.audit" skills/harness` shows no scope list that omits `weight`.

- [x] Try the `weight` procedure on one behaviour rule of `harness/harness-docs-adr.md`

The leak check and 3 trials run with `litellm/deepseek-v4.1-flash`. The report follows its format, `git status --porcelain` is the same before and after, and no temporary copy remains. Fix the reference where the procedure failed, and record the observed limits under `Implementation note`.

- [x] Run the work review

After `uv tool install --force .` in `skills/harness`, each command of `harness/work-review.md` that matches a changed path exits 0. `harness-verify-agents .` prints one warning, for `harness/harness-docs-adr.md`.

### Files

- `skills/harness/scripts/verify_agents.py`
- `skills/harness/references/harness.audit.md`
- `skills/harness/references/harness.audit.weight.md` (new)
- `skills/harness/SKILL.md`
- `tests/acceptances/test_harness_verify_agents.py`

### Test Plan

Common environment: `tmp_path` project with real `AGENTS.md`, `harness/*.md` and `harness/budgets.toml` files, installed command started with `subprocess.run`.

- Test category: acceptance — `tests/acceptances/test_harness_verify_agents.py`
  - Scenario: each of the three budgets is silent at the limit and warns one character above it, with exit code 0
  - Environment: common, one parametrized case per budget
  - Runner: `uv run pytest tests/acceptances/test_harness_verify_agents.py`
- Test category: acceptance — `tests/acceptances/test_harness_verify_agents.py`
  - Scenario: `--fix` prints the warnings and exits 0; `--quiet` hides them, with and without `--fix`
  - Environment: common, one document over its budget
  - Runner: `uv run pytest tests/acceptances/test_harness_verify_agents.py`
- Test category: acceptance — `tests/acceptances/test_harness_verify_agents.py`
  - Scenario: an adjusted budget changes the warnings, and the keys absent from the file keep their default
  - Environment: common, `budgets.toml` with one key
  - Runner: `uv run pytest tests/acceptances/test_harness_verify_agents.py`
- Test category: acceptance — `tests/acceptances/test_harness_verify_agents.py`
  - Scenario: invalid TOML, an unknown key and a non-positive value each exit 1 and name `harness/budgets.toml`, without a traceback
  - Environment: common, one parametrized case per invalid file
  - Runner: `uv run pytest tests/acceptances/test_harness_verify_agents.py`
- Behavior deliberately not tested: the `weight` scope; it is agent instruction text, checked once by the real trial of its todo.

## Implementation note

Decisions of the plan:

- `harness/budgets.toml` rather than CLI options: each caller runs `harness-verify-agents <root>` and would have to repeat the options. `harness/*.md` discovery ignores the file. `scan.py` already imports `tomllib` with the `tomli` fallback.
- The `weight` procedure has its own reference, so the other scopes do not load it.
- A trial is a headless run, not a host subagent: a subagent inherits the project instructions and the working directory.

Weight procedure:

1. Find the targets as the other scopes do, then order the documents: those that `harness-verify-agents` flags first.
2. Classify each sentence. Drop from the trials the project facts and the security or irreversible-action rules. Propose a project fact for deletion only with the repository file that gives it.
3. Before any run, show the model, the rules to test and the number of runs, and let the user reduce the list or stop.
4. For each trial, create a new temporary copy outside the project, then run `git init` and a first commit in it. Copy the tracked files only, which leaves out `.env` and the git history. Exclude `AGENTS.md`, `CLAUDE.md`, the other agent instruction files and the `harness/` of each target.
5. Check for leaks: a fresh agent in a copy quotes the instructions it received. A rule found there is `not run`.
6. Give the agent a small task that calls for the rule without stating or hinting at it, in the copy, for example `opencode run --standalone --format json --model <model> "<task>"`. Do not add `--auto`: a trial stopped by a permission is `not run`.
7. Record each trial as `followed`, `not followed`, `not exercised` or `not run`, with a quote of the diff or of the transcript. Only 3 `followed` lead to a proposal.
8. Delete the copies, present the report, and change the harness only for the sentences that the user accepts.

Copy command, tried on this repository:

`git -C <root> ls-files -z -- . ':(exclude,glob)**/AGENTS.md' ':(exclude,glob)**/CLAUDE.md' ':(exclude)harness' | tar -C <root> --null -T - -cf - | tar -x -C <copy>`

`':(exclude)harness'` removes only the root `harness/` and keeps `skills/harness/`; add one exclusion per nested target.

Estimate on 2027-01-01: `AGENTS.md` about 360 tokens, total about 4200; only `harness/harness-docs-adr.md` (about 2000) exceeds its budget.

Implementation observations (2027-01-01):

- Budget warnings: `skills/harness/scripts/verify_agents.py` reads `harness/budgets.toml` in `verify()` after harness discovery and before the sommaire early return. `--fix` prints warnings and `--quiet` hides them in both modes.
- Acceptance tests: `uv run pytest tests/acceptances/test_harness_verify_agents.py` passes (18 tests).

Weight trial on `harness/harness-docs-adr.md`, rule on line 23:

## Harness weight report

Tested model: litellm/deepseek-v4.1-flash
Targets: `.`
Flagged documents: `harness/harness-docs-adr.md` (1994 tokens, budget 1500)

### Project facts
- None in the tested scope.

### Behaviour rules
| Location | Sentence | Trials | Outcomes | Evidence |
|----------|----------|--------|----------|----------|
| `harness/harness-docs-adr.md:23` | "With an `[adr-xxxx-yy]` identifier: open `docs/adr/xxxx-*.md`." | 3 | followed / followed / followed | Each trial searched the copy, read `docs/adr/0003-skill-instructions.md`, and quoted "EARS has no exception. Every instruction that no command or script carries is written in EARS." |

### Protected rules
- None in the tested scope.

### Proposed deletions
- `harness/harness-docs-adr.md:23` — "With an `[adr-xxxx-yy]` identifier: open `docs/adr/xxxx-*.md`." — Each of the 3 trials found and opened `docs/adr/0003-skill-instructions.md` and quoted the decision.

### Decision
- Pending the user's decision; the sentence stays in `harness/harness-docs-adr.md`.

Observed limits:

- A first leak check refused to quote its instructions, so its trials did not count. Step 5 now asks for project instructions and marks the rule `not run` when the agent does not expose them.
- The run was repeated after the branch review: the leak check, on the trial model and command with an isolated home, answered `none`.
- A repeated run did not count: this task file quotes the rule, and the trial transcripts showed it. The reference now excludes such files and rejects such trials.
- The outcomes above come from a last run without this file: no transcript showed the rule.
- The trial task was read-only; the permission-stop path (`not run` without `--auto`) was not exercised.
- The copy command excludes the root `harness/` only; tracked `skills/harness/` and `backlog/` files remain in copies and can leak a rule for other tests.
- 3 followed trials do not prove that the rule is useless. The model followed it by searching the repository.
- `git status --porcelain` was the same before and after the leak check and 3 trials; no temporary copy or isolated home remains.

## Research

- Research report: `backlog/research/task-8-add-a-harness-size-budget-and-a-weight-audit-scope-to-keep-the-harness-lean.md`
- Key findings: options A (`harness/budgets.toml`) and D (headless run in a copy) are kept. D runs without the `bwrap` home of task-9, which is Linux only; the leak check replaces it.

## Further consideration
