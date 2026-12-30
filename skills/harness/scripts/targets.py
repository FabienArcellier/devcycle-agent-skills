#!/usr/bin/env python3
"""Report every AGENTS.md, its harness directory and its next free order.

Usage:
    harness-targets [dir]
"""

import argparse
import json
import os
import re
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

ORDER_RE = re.compile(r"^order:\s*(\d+)\s*$", re.MULTILINE)


def extract_orders(harness_dir: Path) -> list[int]:
    """Read integer order values from harness document frontmatters."""
    orders: list[int] = []
    for path in sorted(harness_dir.glob("*.md")):
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        lines = text.splitlines()
        if not lines or lines[0].strip() != "---":
            continue
        frontmatter_lines: list[str] = []
        for line in lines[1:]:
            if line.strip() == "---":
                break
            frontmatter_lines.append(line)
        match = ORDER_RE.search("\n".join(frontmatter_lines))
        if match:
            orders.append(int(match.group(1)))
    return orders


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
        orders = extract_orders(harness_dir) if harness_exists else []
        next_order = max(orders) + 1 if orders else 1
        targets.append(
            {
                "agents_md": relative(current_path / "AGENTS.md", root),
                "root": relative(current_path, root),
                "harness_dir": relative(harness_dir, root),
                "harness_exists": harness_exists,
                "next_order": next_order,
            }
        )
    targets.sort(key=lambda item: (item["root"] != ".", item["root"]))
    return targets


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Report every AGENTS.md, its harness directory and its next free order"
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
