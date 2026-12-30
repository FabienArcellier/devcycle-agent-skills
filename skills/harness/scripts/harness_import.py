#!/usr/bin/env python3
"""
Import a `harness_library` exported file into a target project's `harness/`
directory.

The script reads the exported file, converts its Obsidian frontmatter to the
harness frontmatter format (`title`, `description`, `order`), determines the best
filename, and writes the file without overwriting existing harness documents.

The agent is responsible for deciding the best insertion point and target
harness directory; this script performs the mechanical write operation safely.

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
    Extract the first heading of the markdown body (level 1 to 6).
    """
    match = re.search(r"^#{1,6}\s+(.+)$", body, re.MULTILINE)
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
    base_name = kebab_case(title) if title else "imported"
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
            if len(desc) > 120:
                desc = desc[:117] + "..."
            return desc
    return "Imported harness library document"


def build_harness_content(frontmatter: dict[str, str], body: str) -> str:
    """
    Rebuild the document with a harness frontmatter (`title`, `description`,
    `order`) while preserving the markdown content.
    """
    title = extract_title(body)
    if title is None:
        title = "Imported"

    # Remove the original frontmatter if it remains in the body
    _, body = parse_frontmatter(body)

    description = infer_description(body)

    # Determine order if possible (max of existing values + 1)
    order = ""

    new_fm = f"""---
title: {title}
description: {description}
order: {order}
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

    if not args.target_dir.is_dir():
        print(f"Error: target directory not found: {args.target_dir}", file=sys.stderr)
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
    new_content = build_harness_content(frontmatter, body)

    if args.dry_run:
        print(f"DRY-RUN: would write to {target_path}")
        return 0

    target_path.write_text(new_content, encoding="utf-8")
    print(target_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
