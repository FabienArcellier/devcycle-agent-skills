# devcycle-agent-skills

A series of agent skills that manage the development cycle.

These skills aim to implement an SDLC approach whose only mandatory dependency is a git repository. They can be used without any infrastructure, following the everything-as-code principle.

> **Experimental:** this repository exists for educational purposes. It is provided as is and may change according to my own needs. I do not recommend reusing it.

Published skill: [`harness`](skills/harness/SKILL.md) — harness engineering for a repository. See [skills/harness/INSTALL.md](skills/harness/INSTALL.md) for the CLI helpers.

Site: <https://fabienarcellier.github.io/devcycle-agent-skills/>

## Install

The skills install with the [`skills` CLI](https://www.skills.sh/):

```bash
npx skills add FabienArcellier/devcycle-agent-skills
```

## Documentation

Architecture decisions are recorded in [docs/adr/README.md](docs/adr/README.md).
