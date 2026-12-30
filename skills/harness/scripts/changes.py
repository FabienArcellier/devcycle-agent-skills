#!/usr/bin/env python3
"""Report the base branch, scope and changed files with status as JSON.

Usage:
    harness-changes [scope]

Scopes: branch, session, or a git revision range such as HEAD~5..HEAD.
When omitted, a feature branch selects branch and the base branch selects
session. The base branch is searched in this order: main, master, origin/main,
origin/master.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path


def git(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    """Run git in cwd and return the completed process."""
    try:
        return subprocess.run(
            ["git", *args],
            cwd=cwd,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as exc:
        raise RuntimeError("git executable not found") from exc


def ensure_repository(cwd: Path) -> None:
    """Raise an error when cwd is outside a git work tree."""
    result = git(["rev-parse", "--is-inside-work-tree"], cwd)
    if result.returncode != 0 or result.stdout.strip() != "true":
        raise RuntimeError(f"not a git repository: {cwd}")


def current_branch(cwd: Path) -> str:
    """Return the checked-out branch name, or an empty string when detached."""
    result = git(["branch", "--show-current"], cwd)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "cannot read current branch")
    return result.stdout.strip()


def resolve_base(cwd: Path) -> str | None:
    """Return the first existing base branch ref."""
    for ref in ("main", "master", "origin/main", "origin/master"):
        result = git(["rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"], cwd)
        if result.returncode == 0:
            return ref
    return None


def is_base_branch(branch: str, base: str) -> bool:
    """Return True when branch is the base branch or its local name."""
    return branch == base or branch == base.removeprefix("origin/")


def parse_name_status(output: str) -> list[dict[str, str]]:
    """Parse git diff --name-status -z output into file records."""
    files: list[dict[str, str]] = []
    fields = iter(output.split("\0"))
    for raw_status in fields:
        if not raw_status:
            continue
        status = raw_status[0]
        path = next(fields)
        if status in ("R", "C"):
            files.append({"status": status, "path": next(fields), "old_path": path})
        else:
            files.append({"status": status, "path": path})
    return files


def untracked_files(cwd: Path) -> list[dict[str, str]]:
    """Return untracked files as records with status '?'."""
    result = git(["ls-files", "--others", "--exclude-standard", "-z"], cwd)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "cannot list untracked files")
    files: list[dict[str, str]] = []
    for line in result.stdout.split("\0"):
        if line:
            files.append({"status": "?", "path": line})
    return files


def diff_files(cwd: Path, args: list[str]) -> list[dict[str, str]]:
    """Run git diff --name-status with args and return file records."""
    result = git(["diff", "--name-status", "-M", "-z", *args], cwd)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"git diff failed for {' '.join(args)}")
    return parse_name_status(result.stdout)


def build_changes(cwd: Path, requested_scope: str | None) -> dict:
    """Collect base branch, scope and changed files for the requested scope."""
    ensure_repository(cwd)
    # ls-files is relative to the current directory: list from the work tree root.
    cwd = Path(git(["rev-parse", "--show-toplevel"], cwd).stdout.rstrip("\n"))
    branch = current_branch(cwd)
    base = resolve_base(cwd)

    if requested_scope is None:
        if base is None:
            raise RuntimeError(
                "cannot determine base branch (tried main, master, origin/main, origin/master)"
            )
        scope = "session" if is_base_branch(branch, base) else "branch"
    else:
        scope = requested_scope.strip()
        if not scope:
            raise RuntimeError("scope is empty")

    if scope == "branch":
        if base is None:
            raise RuntimeError(
                "cannot determine base branch (tried main, master, origin/main, origin/master)"
            )
        merge_base = git(["merge-base", base, "HEAD"], cwd)
        if merge_base.returncode != 0:
            raise RuntimeError(merge_base.stderr.strip() or "cannot compute merge base")
        files = diff_files(cwd, [merge_base.stdout.strip()])
        files.extend(untracked_files(cwd))
    elif scope == "session":
        files = diff_files(cwd, ["HEAD"])
        files.extend(untracked_files(cwd))
    elif ".." in scope:
        files = diff_files(cwd, [scope])
    else:
        raise RuntimeError(
            f"unknown scope: {scope} (expected branch, session or <ref>..<ref>)"
        )

    files.sort(key=lambda item: item["path"])
    return {
        "branch": branch,
        "base": base,
        "scope": scope,
        "files": files,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Report base branch, scope and changed files with status as JSON"
    )
    parser.add_argument("scope", nargs="?", help="branch, session or <ref>..<ref>")
    args = parser.parse_args(argv)

    try:
        payload = build_changes(Path.cwd(), args.scope)
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
