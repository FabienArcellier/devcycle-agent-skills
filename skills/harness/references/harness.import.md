# /harness.import

Import a `harness_library` exported file into a target project's `harness/` directory, converting the Obsidian frontmatter to the harness frontmatter format and choosing a non-conflicting filename.

## Prerequisites

- Read [agent-writing.md](agent-writing.md) before importing or editing harness documents.

## When to use this command

Use this command when the user wants to reuse a previously exported harness library document in another project. The source file is expected to contain a frontmatter with `harness_library: x` (for example produced by the optional `/pkm.harness.export` command, if the `pkm` skill is installed).

## Arguments

- `<source>` — absolute path to the exported `harness_library` markdown file.
- `<target-dir>` — absolute path to the target project's `harness/` directory.

If arguments are missing, the agent asks the user for them.

## Workflow

1. **Read the exported file**
   - Verify the file exists and is readable.
   - Parse the YAML frontmatter. It should contain `harness_library: x`.
   - If the property is missing, warn the user but continue if the file looks like a valid markdown document.

2. **Extract the title and content**
   - Use the H1 heading (`# Title`) as the document title.
   - If no H1 is found, fall back to the source filename stem.
   - Keep the markdown body intact.

3. **Convert the frontmatter to harness format**
   - Replace the `harness_library` frontmatter with the schema in [agents.template.md](agents.template.md#frontmatter-schema).
   - Infer the `description` from the first non-empty paragraph: one line of at most 100 characters, topic word first.
   - Omit `order` unless the user or the project conventions specify a value.

4. **Determine the best insertion point**
   - Convert the title to kebab-case for the filename.
   - Check if a file with the same name already exists in `<target-dir>`.
   - If it exists, append a numeric suffix (`-1`, `-2`, ...) to avoid overwriting.
   - The insertion point is the resulting filename inside `harness/`.

5. **Write the file**
   - Create the target directory if it does not exist.
   - Write the converted document to the chosen filename.
   - Do not overwrite any existing file without explicit user confirmation.
   - Example using the helper script:
     ```bash
     harness-import \
       --source /path/to/exported.md \
       --target-dir /path/to/project/harness
     ```

6. **Confirm the result**
   - Report the final path written.
   - Briefly summarize what was imported.

7. **Regenerate and verify the sommaire**

   The imported file is invisible until the sommaire is regenerated:

   ```bash
   harness-verify-agents <target-project-root> --fix
   harness-verify-agents <target-project-root> --quiet
   ```

   Done only when the check exits 0.

## Can Modify

- The target project's `harness/` directory.
- The imported file is created or, if a conflict is resolved, a suffixed version is created.

## Must NOT

- Never overwrite an existing `harness/*.md` file without explicit user confirmation.
- Never modify the source exported file.
- Never import a file that is not a markdown document.
- Never place the imported file outside the target `harness/` directory.
- If no suitable insertion point can be determined (e.g., ambiguous title, conflicting namespace), ask the user for clarification before writing.

## Example

**User:** `/harness.import /path/to/harness_export/testing.md /path/to/new-project/harness`

**Agent:**
1. Reads `testing.md` and extracts the title `Testing`.
2. Converts the frontmatter to `title: Testing`, `description: Testing conventions...`.
3. Checks `new-project/harness/testing.md` — does not exist.
4. Writes `new-project/harness/testing.md`.
5. Reports the new file path.
