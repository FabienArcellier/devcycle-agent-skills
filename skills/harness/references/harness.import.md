# /harness.import

Import a `harness_library` exported file into a target project's `harness/` directory, converting the Obsidian frontmatter to the harness frontmatter format and choosing a non-conflicting filename.

## Prerequisites

- WHEN the agent imports or edits harness documents, the agent SHALL read [agent-writing.md](agent-writing.md).

## When to use this command

WHEN the user wants to reuse a previously exported harness library document in another project, the agent SHALL use this command. The source file is expected to contain a frontmatter with `harness_library: x` (for example produced by the optional `/pkm.harness.export` command, if the `pkm` skill is installed).

## Arguments

- `<source>` — absolute path to the exported `harness_library` markdown file.
- `<target-dir>` — absolute path to the target project's `harness/` directory.

WHEN an argument is missing, the agent SHALL ask the user for it.

## Workflow

1. **Import the file**

   WHEN the user supplies both arguments, the agent SHALL run:

   ```bash
   harness-import \
     --source <source> \
     --target-dir <target-dir>
   ```

   The command reads and verifies the `.md` source, parses the YAML frontmatter, warns when `harness_library` is missing while continuing for valid Markdown, uses the H1 heading as title or falls back to the source file stem, keeps the markdown body intact, replaces the frontmatter with the schema in [agents.template.md](agents.template.md#frontmatter-schema), infers a one-line `description` of at most 100 characters, omits `order`, converts the title to kebab-case, appends a numeric suffix (`-1`, `-2`, ...) on a name conflict, creates a missing target directory and writes the file without overwriting.

   IF the command exits non-zero, THEN the agent SHALL report its stderr message and stop.

2. **Confirm the result**

   WHEN the command exits 0, the agent SHALL report the final path printed on stdout and briefly summarize what was imported.

3. **Regenerate and verify the sommaire**

   WHEN the import is written, the agent SHALL run `harness-verify-agents <target-project-root> --fix`; the step is done only when the command exits 0.

## Can Modify

- The agent SHALL modify only the target project's `harness/` directory.
- The agent SHALL create the imported file or, if a conflict was resolved, the suffixed version.

## Must NOT

- The agent SHALL NOT overwrite an existing `harness/*.md` file without explicit user confirmation.
- The agent SHALL NOT modify the source exported file.
- The agent SHALL NOT import a file that is not a Markdown document.
- The agent SHALL NOT place the imported file outside the target `harness/` directory.
- IF no suitable insertion point can be determined (e.g., ambiguous title, conflicting namespace), THEN the agent SHALL ask the user for clarification before writing.

## Example

**User:** `/harness.import /path/to/harness_export/testing.md /path/to/new-project/harness`

**Agent:**
1. Runs `harness-import --source /path/to/harness_export/testing.md --target-dir /path/to/new-project/harness`.
2. The command writes `new-project/harness/testing.md` and prints its path.
3. The agent reports the new file path and regenerates the sommaire.
