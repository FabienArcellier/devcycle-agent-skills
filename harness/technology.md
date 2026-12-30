---
title: Technology
description: Tooling and commands to preview the site and the published skills
order: 3
---

# Technology

The repository holds Markdown skills, a static HTML site and Python 3 scripts. It has no package manager, test runner or CI check.

## Agent workflow

- Preview the site: `python3 -m http.server -d site`
- List the skills the CLI finds in the working tree: `npx skills add . --list`
