# /harness.init

WHEN the agent starts, the agent SHALL read [agent-writing.md](agent-writing.md), [agents.template.md](agents.template.md) and [hard-limits.md](hard-limits.md).

1. WHEN the prompt leaves the target or the language open, the agent SHALL ask once, defaulting to the project root and English.
2. WHEN the target holds an `AGENTS.md`, the agent SHALL read it with its `harness/` files, keep hand-written rules and edit only what is stale or missing.
3. The agent SHALL run `harness-scan` on the target, and on its parent for a sub-project, then read the reported files.
4. WHILE a human is in the conversation, the agent SHALL ask at most 5 questions about rules no tool enforces (dependency direction, per-directory conventions, design charter, security).
5. WHILE a human is in the conversation, the agent SHALL write only after they confirm the draft.
6. WHEN the files are written, the agent SHALL run `harness-verify-agents <target-directory> --fix` until exit 0.
