# Migrate technology.md

Shared procedure that replaces an existing `harness/technology.md` with `harness/agent-setup.md` and `harness/agent-verifier.md`. `/harness.init` and `/harness.audit` link to this procedure.

WHEN the target holds `harness/technology.md`, the agent SHALL apply these steps in order:

1. The agent SHALL read each statement of `harness/technology.md` and sort it by its destination: a prerequisite the user installs, an install step, a configuration step, a boot command, a verification check, another rule, or a statement that a config file holds.
2. The agent SHALL move to `harness/agent-setup.md` and `harness/agent-verifier.md` only the setup and verification statements that no config file holds.
3. The agent SHALL move to `harness/guidelines.md` each rule that is neither setup nor verification and that no config file holds, and SHALL create that document when it is missing.
4. The agent SHALL drop every statement that a config file holds.
5. The agent SHALL list the dropped statements to the user.
6. The agent SHALL update the links to `technology.md` in `AGENTS.md` and `harness/` to point to the document that received the content.
7. The agent SHALL rewrite `## Agent capabilities` in `AGENTS.md` as [agents.template.md](agents.template.md) shows: add the links to `agent-setup.md` and `agent-verifier.md`, and remove the copied commands.
8. The agent SHALL run `harness-verify-agents <root> --fix` until exit 0.
9. The agent SHALL ask the user before deleting `harness/technology.md`. IF the user does not answer, THEN `harness/technology.md` SHALL stay.
10. WHEN the user accepts, the agent SHALL delete `harness/technology.md` and run `harness-verify-agents <root> --fix` again until exit 0.
