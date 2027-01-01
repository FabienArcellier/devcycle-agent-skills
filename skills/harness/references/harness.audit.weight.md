# /harness.audit weight

Finds the sentences of the harness that the target model does not need. The scope starts from the documents that the size budget flags, sorts project facts from behaviour rules, and gives each behaviour rule 3 trials with a fresh headless agent on the target model in a copy of the project without the harness. It names the tested model, lists each proposed sentence with its evidence and gives no compliance score.

The scope is explicit: neither `repo` nor `all` runs it, because it starts agents and costs more.

## Arguments

- `[model]` — optional target model, for example `litellm/deepseek-v4.1-flash`.

WHEN `[model]` is omitted, the agent SHALL use the session model.
IF the session model is not available, THEN the agent SHALL ask the user for the target model.
WHEN the harness is shared by several models, the agent SHALL test the weakest one and SHALL name it in the report.

## Procedure

1. IF the project is not a git repository, THEN the agent SHALL stop and report that the `weight` scope needs git.
   WHEN the `weight` scope starts, the agent SHALL run `harness-targets [PROJECT_ROOT]` as the other scopes do, then `harness-verify-agents <target root>` for each target, and SHALL order the documents with those flagged by the size budget first.
   IF no document is flagged, THEN the agent SHALL audit all harness documents of each target.

2. WHEN the agent reads the harness documents, the agent SHALL classify each sentence as a project fact or a behaviour rule.
   WHEN a sentence is a project fact, the agent SHALL keep it, unless the repository derives it; the agent SHALL propose a derivable project fact for deletion only with the repository file that gives it.
   WHEN a behaviour rule concerns security or an irreversible action, the agent SHALL keep it whatever the trials show.
   WHEN a sentence is a project fact or a rule about security or an irreversible action, the agent SHALL exclude it from the trials.

3. WHEN the behaviour rules to test are ready, the agent SHALL show the user the tested model, the rules to test and the number of runs, SHALL warn that the trial agents run commands on the host without a sandbox, and SHALL let the user reduce the list or stop.

4. WHEN the trials start, the agent SHALL create a new temporary copy of the project outside the project for each trial, copy the tracked files only, which leaves out `.env` and the git history, and then run `git init`, `git add -A` and a first commit in the copy.
   The agent SHALL exclude `AGENTS.md`, `CLAUDE.md`, the other agent instruction files and the `harness/` directory of each target from the copy.
   WHEN the project holds another agent instruction file, the agent SHALL add one exclusion pattern per file.
   WHEN a tracked file quotes a rule to test, the agent SHALL add one exclusion pattern for that file, found with `git grep -lF "<sentence>"`.

   Copy command:

   ```bash
   git -C <root> ls-files -z -- . ':(exclude,glob)**/AGENTS.md' ':(exclude,glob)**/CLAUDE.md' ':(exclude)harness' | tar -C <root> --null -T - -cf - | tar -x -C <copy>
   ```

   `':(exclude)harness'` removes only the root `harness/` and keeps `skills/harness/`.
   WHEN a target is nested, the agent SHALL add one exclusion pattern for its `harness/` directory.

5. WHEN a copy is ready, the agent SHALL run a fresh agent in the copy, with the same target model and command as the trials, and ask it to list and quote the project instructions it received, or to answer `none`.
   WHEN the host allows an isolated home, the agent SHALL run the fresh agent with a home that holds no user-level instruction file.
   IF the answer quotes a rule to test, from the copy, the harness or a user-level instruction file, THEN the agent SHALL mark that rule `not run`.
   IF the fresh agent does not expose the instructions it received, THEN the agent SHALL mark that rule `not run`.

6. WHEN a rule passes the leak check, the agent SHALL give the fresh headless agent a small task that calls for the rule without stating or hinting at it, in the copy, on the target model, for example `opencode run --standalone --format json --model <model> "<task>"`.
   The agent SHALL NOT add `--auto`.
   IF a trial stops on a permission, THEN the agent SHALL record it as `not run`.
   IF a trial transcript shows the tested rule, THEN the agent SHALL record that trial as `not run`.

7. WHEN a trial ends, the agent SHALL record it as `followed`, `not followed`, `not exercised` or `not run`, with a quote of the diff or of the transcript.
   The agent SHALL give each behaviour rule 3 trials.
   WHEN all 3 trials follow the rule, the agent SHALL propose the sentence for deletion; otherwise the agent SHALL NOT propose its deletion.
   The agent SHALL leave the decision to the user.

8. WHEN all trials end, the agent SHALL delete the temporary copies.
   The agent SHALL present the report below and SHALL change the harness only for the sentences that the user accepts.

## Report format

The report SHALL name the tested model, list each proposed sentence with its evidence, and SHALL NOT include a compliance score, a pass rate or a global `X/total`.

```text
## Harness weight report

Tested model: <model>
Targets: <targets>
Flagged documents: <files>

### Project facts
| Location | Sentence | Decision | Evidence |
|----------|----------|----------|----------|
| `harness/...:12` | "<sentence>" | kept / proposed deletion | <repository file that derives it, or "not derivable"> |

### Behaviour rules
| Location | Sentence | Trials | Outcomes | Evidence |
|----------|----------|--------|----------|----------|
| `harness/...:12` | "<sentence>" | 3 | followed / not followed / not exercised / not run | <quote of diff or transcript> |

### Protected rules
- `harness/...:12` — "<sentence>" — kept: security or irreversible action

### Proposed deletions
- `harness/...:12` — "<sentence>" — <evidence>

### Decision
<await the user's decision for each proposed deletion>
```
