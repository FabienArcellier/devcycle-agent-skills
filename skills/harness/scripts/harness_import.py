#!/usr/bin/env python3
"""
Import a `harness_library` exported file into a target project's `harness/`
directory.

The script reads the exported file, converts its Obsidian frontmatter to the
harness frontmatter format (`title`, `description`), determines the best
filename, and writes the file without overwriting existing harness documents.

The script creates the target directory when missing, refuses a source that is
not a Markdown file, and never overwrites an existing harness document.

Usage:
    python harness_import.py --source /path/to/exported.md --target-dir /path/to/harness/
"""

import argparse
import re
import sys
from pathlib import Path


def parse_frontmatter(content: str) -> tuple[dict[str, str], str]:
    """
    Parse a simple YAML frontmatter block and return (frontmatter, body).
    Handles only simple single-line key: value fields.
    """
    if not content.startswith("---"):
        return {}, content
    end = content.find("---", 3)
    if end == -1:
        return {}, content
    fm_text = content[3:end].strip()
    body = content[end + 3:].strip()
    fm = {}
    for line in fm_text.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fm[key.strip()] = value.strip()
    return fm, body


def extract_title(body: str) -> str | None:
    """
    Extract the first level-1 heading of the markdown body.
    """
    prose = re.sub(r"^(```|~~~).*?^\1", "", body, flags=re.MULTILINE | re.DOTALL)
    match = re.search(r"^#\s+(.+)$", prose, re.MULTILINE)
    if match:
        return match.group(1).strip()
    return None


def kebab_case(name: str) -> str:
    """
    Convert a title to a valid kebab-case filename.
    """
    name = re.sub(r"[^a-zA-Z0-9_\- ]", "", name)
    return re.sub(r"\s+", "-", name.strip()).lower()


def determine_target_path(target_dir: Path, title: str, body: str) -> Path:
    """
    Determine the target path in the harness directory without overwriting an
    existing file. If a file with the same name exists, a numeric suffix is
    added.
    """
    base_name = kebab_case(title) if title else ""
    if not base_name:
        base_name = "imported"
    candidate = target_dir / f"{base_name}.md"
    counter = 1
    while candidate.exists():
        candidate = target_dir / f"{base_name}-{counter}.md"
        counter += 1
    return candidate


def infer_description(body: str) -> str:
    """
    Infer a short description from the first text paragraph, stripping light
    markdown formatting.
    """
    for line in body.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and not stripped.startswith("```"):
            # Strip light markdown formatting
            desc = re.sub(r"\*\*", "", stripped)
            desc = re.sub(r"`+", "", desc)
            desc = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", desc)
            desc = re.sub(r"!?\[([^\]]+)\]\[[^\]]*\]", r"\1", desc)
            if len(desc) > 100:
                desc = desc[:97] + "..."
            return desc
    return "Imported harness library document"


def build_harness_content(
    frontmatter: dict[str, str], body: str, fallback_title: str
) -> str:
    """
    Rebuild the document with a harness frontmatter (`title`, `description`)
    while preserving the markdown content.
    """
    title = extract_title(body)
    if title is None:
        title = fallback_title

    # Remove the original frontmatter if it remains in the body
    _, body = parse_frontmatter(body)

    description = infer_description(body)

    new_fm = f"""---
title: {title}
description: {description}
---

"""
    return new_fm + body


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Import a harness_library file into a target harness directory"
    )
    parser.add_argument("--source", required=True, type=Path, help="Absolute path of the exported file")
    parser.add_argument("--target-dir", required=True, type=Path, help="Target harness directory")
    parser.add_argument("--dry-run", action="store_true", help="Show the target path without writing")
    args = parser.parse_args()

    if not args.source.is_file():
        print(f"Error: source file not found: {args.source}", file=sys.stderr)
        return 1

    if args.source.suffix.lower() != ".md":
        print(
            f"Error: source file must be a Markdown (.md) file: {args.source}",
            file=sys.stderr,
        )
        return 1

    if args.target_dir.exists() and not args.target_dir.is_dir():
        print(
            f"Error: target path is not a directory: {args.target_dir}",
            file=sys.stderr,
        )
        return 1

    content = args.source.read_text(encoding="utf-8")
    frontmatter, body = parse_frontmatter(content)
    if frontmatter.get("harness_library") is None:
        print(
            "Warning: the source file does not contain the "
            "`harness_library` property. The import continues anyway.",
            file=sys.stderr,
        )

    title = extract_title(body)
    if title is None:
        title = args.source.stem

    target_path = determine_target_path(args.target_dir, title, body)
    new_content = build_harness_content(frontmatter, body, args.source.stem)

    if args.dry_run:
        print(f"DRY-RUN: would write to {target_path}")
        return 0

    args.target_dir.mkdir(parents=True, exist_ok=True)
    target_path.write_text(new_content, encoding="utf-8")
    print(target_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
