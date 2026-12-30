#!/usr/bin/env python3
"""Report every AGENTS.md, its harness directory.

Usage:
    harness-targets [dir]
"""

import argparse
import json
import os
import sys
from pathlib import Path

EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "vendor",
    "build",
    "dist",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".tox",
    "target",
}

def relative(path: Path, root: Path) -> str:
    """Return a posix relative path, or '.' for the root itself."""
    rel = path.relative_to(root).as_posix()
    return rel if rel else "."


def discover_targets(root: Path) -> list[dict]:
    """Find every AGENTS.md outside excluded directories."""
    targets: list[dict] = []
    for current, dirs, files in os.walk(root):
        dirs[:] = sorted(name for name in dirs if name not in EXCLUDED_DIRS)
        if "AGENTS.md" not in files:
            continue
        current_path = Path(current)
        harness_dir = current_path / "harness"
        harness_exists = harness_dir.is_dir()
        targets.append(
            {
                "agents_md": relative(current_path / "AGENTS.md", root),
                "root": relative(current_path, root),
                "harness_dir": relative(harness_dir, root),
                "harness_exists": harness_exists,
            }
        )
    targets.sort(key=lambda item: (item["root"] != ".", item["root"]))
    return targets


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Report every AGENTS.md, its harness directory"
    )
    parser.add_argument("dir", nargs="?", default=".", help="directory to scan (default: .)")
    args = parser.parse_args(argv)

    root = Path(args.dir)
    if not root.exists() or not root.is_dir():
        print(f"Error: not a directory: {root}", file=sys.stderr)
        return 1

    root = root.resolve()
    payload = {"directory": str(root), "targets": discover_targets(root)}
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
