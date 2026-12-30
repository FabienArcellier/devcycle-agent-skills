---
title: Guidelines
description: Writing rules for language, secrets, site and README
order: 2
---

# Guidelines

- Write every file and commit message in English.
- Treat the whole repository as public: no secret, no private data.
- When the `INFOS_ERASE` git hook fails, follow the procedure it prints. Never bypass it with `--no-verify`.
- Keep the install command identical in `README.md` and `site/index.html`.
- Load site assets through relative paths: the site is served under `/devcycle-agent-skills/`.
