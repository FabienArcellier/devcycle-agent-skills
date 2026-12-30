# Agent Writing

- The agent SHALL carry an instruction with a command or script; IF none can, THEN in EARS (`WHILE …, WHEN …, the <system> SHALL …`).
- The agent SHALL write only what an agent cannot find in config, `--help` or the layout.
- The agent SHALL delete whole sentences it would obey by default.
- The agent SHALL end each step on a checkable, demanding bound: "every rule applied".
- The agent SHALL start a `description` with its trigger word: it alone decides whether the file is read.
- The agent SHALL keep one topic per file and each rule in one place.
- WHEN a harness document changes, the agent SHALL run `harness-verify-agents . --fix` until exit 0, never hand-editing the `AGENTS.md` sommaire.
