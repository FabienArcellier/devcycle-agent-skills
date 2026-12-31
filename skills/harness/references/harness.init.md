# /harness.init

WHEN the agent starts, the agent SHALL read [agent-writing.md](agent-writing.md), [agents.template.md](agents.template.md), [hard-limits.md](hard-limits.md), [agent-setup.template.md](agent-setup.template.md) and [agent-verifier.template.md](agent-verifier.template.md).

1. WHEN the prompt leaves the target or the language open, the agent SHALL ask once, defaulting to the project root and English.
2. WHEN the target holds an `AGENTS.md`, the agent SHALL read it with its `harness/` files, keep hand-written rules and edit only what is stale or missing.
3. The agent SHALL run `harness-scan` on the target, and on its parent for a sub-project, then read the reported files.
4. The agent SHALL draft `harness/agent-setup.md` and `harness/agent-verifier.md` from the `config_files` and `hooks` keys of `harness-scan`, the CI files and the README setup section, using their templates.
5. WHEN the target holds `harness/technology.md`, the agent SHALL read [migrate-technology.md](migrate-technology.md) and include the migration in the draft.
6. WHILE a human is in the conversation, the agent SHALL ask at most 5 questions about rules no tool enforces (dependency direction, per-directory conventions, design charter, security).
7. WHILE a human is in the conversation, the agent SHALL write only after they confirm the draft; the confirmation SHALL precede every write, including the migration writes.
8. WHEN the draft is confirmed, the agent SHALL write the files and apply [migrate-technology.md](migrate-technology.md) when the target holds `harness/technology.md`; the agent SHALL run `harness-verify-agents <target-directory> --fix` until exit 0.
