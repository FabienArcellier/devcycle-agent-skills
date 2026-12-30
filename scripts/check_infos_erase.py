#!/usr/bin/env python3
"""Check that the values of INFOS_ERASE are absent from the git history.

INFOS_ERASE is read from the .env file: comma-separated values, compared without
case. Without argument, the command checks the staged files and every local ref:
file contents, file paths, commit and tag messages, author identities. With a
file argument, it checks that commit message only.

The values are never printed: they are designated by their position in INFOS_ERASE.
Compressed or encrypted contents (images, PDF, archives) are not decoded.
"""

import re
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

VARIABLE = "INFOS_ERASE"
# Remote-tracking refs are left out: they keep the old history until the force push.
LOCAL_REFS = ["--exclude=refs/remotes/*", "--all"]
SCISSORS = "# ------------------------ >8 ------------------------"

MESSAGE_INSTRUCTIONS = f"""
AGENT: the commit message contains values listed in {VARIABLE} (.env).
Write the message again without them, then commit. Do not use --no-verify.
"""

INSTRUCTIONS = f"""
AGENT: erase these values and rewrite the git history. Do not use --no-verify,
do not remove a value from {VARIABLE}, never write a value in a tracked file.

1. Read {VARIABLE} in .env. "value 1" is the first value of the list.
2. For a "staged" finding, remove the value from the file and stage it again.
   If there is no "history" finding, commit: the work is done.
3. For a "history" finding, rewrite the history:
   a. Save uncommitted changes outside the repository, then clean the working
      tree: the rewrite discards them.
   b. Back up the history outside the repository:
      git bundle create <backup-file> --all
   c. Outside the repository, write a replacements file, one line per value,
      with the regex characters of the value escaped:
      regex:(?i)<value>==>REMOVED
   d. Rewrite the contents and the messages:
      uvx git-filter-repo --force --replace-text <file> --replace-message <file>
      For a path, add --path-rename <old>:<new>.
      For an author identity, add --mailmap <mailmap-file>.
   e. git-filter-repo removes the "origin" remote: add it again.
   f. Restore the uncommitted changes, without the values.
4. Check: uv run python scripts/check_infos_erase.py
5. Delete the replacements file. Tell the user where the backup is: it still
   contains the values.
6. Ask the user before any force push. If the history was already pushed, tell
   them that the values stay exposed on the remote until then.
"""


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], check=True, stdout=subprocess.PIPE).stdout


def find_env_file() -> Path | None:
    """Return the .env of the worktree, or the one of the main worktree."""
    toplevel = Path(git("rev-parse", "--show-toplevel").decode().rstrip("\n"))
    common_dir = Path(git("rev-parse", "--git-common-dir").decode().rstrip("\n"))
    for folder in (toplevel, common_dir.resolve().parent):
        if (folder / ".env").is_file():
            return folder / ".env"
    return None


def read_values(env_file: Path) -> list[str]:
    """Return the values of INFOS_ERASE. The last assignment wins."""
    raw = ""
    for line in env_file.read_text(encoding="utf-8").splitlines():
        match = re.match(rf"\s*(?:export\s+)?{VARIABLE}\s*=(.*)", line)
        if match:
            raw = match.group(1).strip()
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"'":
        raw = raw[1:-1]
    return [value.strip() for value in raw.split(",") if value.strip()]


def matches(content: bytes, values: list[str]) -> list[int]:
    """Return the positions, from 1, of the values present in the content."""
    text = content.decode("utf-8", errors="replace").casefold()
    return [i for i, value in enumerate(values, 1) if value.casefold() in text]


def read_objects(object_ids: list[str]) -> Iterator[tuple[str, str, bytes]]:
    """Yield the id, type and content of each git object."""
    with subprocess.Popen(
        ["git", "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as process:
        for object_id in object_ids:
            process.stdin.write(f"{object_id}\n".encode())
            process.stdin.flush()
            header = process.stdout.readline().decode().split()
            if len(header) != 3:
                raise RuntimeError(f"cannot read git object {object_id}")
            content = process.stdout.read(int(header[2]))
            process.stdout.read(1)
            yield object_id, header[1], content


def check_objects(scope: str, objects: dict[str, str], values: list[str]) -> list[str]:
    """Check git objects, given as a mapping from object id to path."""
    findings = []
    for object_id, kind, content in read_objects(list(objects)):
        if kind == "tree":  # the paths are checked apart
            continue
        for position in matches(content, values):
            label = f"{kind} {object_id[:10]} {objects[object_id]}".rstrip()
            findings.append(f"{scope}: value {position} in {label}")
    return findings


def check_paths(scope: str, output: bytes, values: list[str]) -> list[str]:
    """Check NUL-separated paths."""
    paths = {path.strip(b"\n") for path in output.split(b"\0")}
    return [
        f"{scope}: value {position} in path {path.decode('utf-8', errors='replace')}"
        for path in sorted(paths)
        for position in matches(path, values)
    ]


def check_staged(values: list[str]) -> list[str]:
    objects = {}
    for entry in git("ls-files", "--stage", "-z").split(b"\0"):
        if entry:
            meta, path = entry.split(b"\t", 1)
            mode, object_id, _ = meta.decode().split()
            if mode != "160000":  # a submodule commit is not in this repository
                objects[object_id] = path.decode("utf-8", errors="replace")
    paths = git("ls-files", "-z")
    return check_objects("staged", objects, values) + check_paths("staged", paths, values)


def check_history(values: list[str]) -> list[str]:
    objects = {}
    for line in git("rev-list", "--objects", *LOCAL_REFS).splitlines():
        object_id, _, path = line.decode("utf-8", errors="replace").partition(" ")
        objects[object_id] = path
    paths = git(
        "log", "-m", "--root", "--no-renames", "--name-only", "-z", "--format=", *LOCAL_REFS
    )
    return check_objects("history", objects, values) + check_paths("history", paths, values)


def check_message(message_file: Path, values: list[str]) -> list[str]:
    """Check a commit message, without the comments git adds to it."""
    text = message_file.read_text(encoding="utf-8", errors="replace").split(SCISSORS)[0]
    lines = [line for line in text.splitlines() if not line.startswith("#")]
    found = matches("\n".join(lines).encode(), values)
    return [f"message: value {position} in the commit message" for position in found]


def main(argv: list[str]) -> int:
    env_file = find_env_file()
    values = read_values(env_file) if env_file else []
    if not values:
        print(f"WARNING: nothing checked, {VARIABLE} is not set in .env (see .env.example)")
        return 0

    if argv:
        findings = check_message(Path(argv[0]), values)
        instructions = MESSAGE_INSTRUCTIONS
    else:
        findings = check_staged(values) + check_history(values)
        instructions = INSTRUCTIONS

    if findings:
        print("\n".join(findings))
        print(instructions)
        return 1
    print(f"OK: {len(values)} value(s) of {VARIABLE} absent")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
