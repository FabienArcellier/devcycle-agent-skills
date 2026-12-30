#!/usr/bin/env python3
"""Select agent sessions and export them to a temporary directory.

Usage:
    harness-sessions [scope]

Scopes: current (default), ses_<id>, last <n>, since <YYYY-MM-DD>.
The script calls the opencode CLI and prints a JSON summary on stdout.
Exit code 3 means the opencode CLI is missing; exit code 1 is any other error.
"""

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


EXIT_NO_OPENCODE = 3


class OpencodeMissing(RuntimeError):
    """The opencode executable is not on PATH."""


def opencode(args: list[str]) -> subprocess.CompletedProcess[str]:
    """Run the opencode CLI and return the completed process."""
    try:
        return subprocess.run(
            ["opencode", *args],
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as exc:
        raise OpencodeMissing("opencode executable not found") from exc


def list_sessions() -> list[dict]:
    """Return sessions reported by opencode session list."""
    result = opencode(["session", "list", "--format", "json"])
    if result.returncode != 0:
        raise RuntimeError(
            result.stderr.strip() or "opencode session list failed"
        )
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"opencode session list returned invalid JSON: {exc}") from exc
    if not isinstance(data, list):
        raise RuntimeError("opencode session list did not return a JSON list")
    return [item for item in data if isinstance(item, dict)]


def updated_seconds(session: dict) -> float:
    """Return a session update time in seconds, accepting seconds or ms."""
    value = session.get("updated")
    if value is None:
        value = session.get("created", 0)
    try:
        number = float(value)
    except (TypeError, ValueError):
        return 0.0
    if number > 10**12:
        return number / 1000.0
    return number


def select_sessions(scope: str, sessions: list[dict]) -> tuple[str, list[dict]]:
    """Return the normalized scope text and selected session records."""
    text = " ".join(scope.split())
    if text == "current":
        session_id = os.environ.get("OPENCODE_SESSION_ID", "").strip()
        if not session_id:
            raise RuntimeError("OPENCODE_SESSION_ID is not set; cannot resolve current scope")
        for session in sessions:
            if session.get("id") == session_id:
                return text, [session]
        return text, [{"id": session_id, "title": ""}]

    if text.startswith("ses_"):
        matches = [session for session in sessions if session.get("id") == text]
        if not matches:
            raise RuntimeError(f"session not found: {text}")
        return text, matches

    if text.startswith("last "):
        value = text.split(None, 1)[1].strip()
        try:
            count = int(value)
        except ValueError as exc:
            raise RuntimeError(f"invalid session count: {value}") from exc
        if count <= 0:
            raise RuntimeError("session count must be positive")
        ordered = sorted(sessions, key=updated_seconds, reverse=True)
        return text, ordered[:count]

    if text.startswith("since "):
        value = text.split(None, 1)[1].strip()
        try:
            day = dt.date.fromisoformat(value)
        except ValueError as exc:
            raise RuntimeError(f"invalid date: {value} (expected YYYY-MM-DD)") from exc
        threshold = dt.datetime(
            day.year, day.month, day.day, tzinfo=dt.timezone.utc
        ).timestamp()
        selected = [
            session for session in sessions if updated_seconds(session) >= threshold
        ]
        selected.sort(key=updated_seconds, reverse=True)
        return text, selected

    raise RuntimeError(
        f"unknown scope: {text} (expected current, ses_<id>, last <n> or since <date>)"
    )


def export_sessions(selected: list[dict]) -> dict:
    """Export each selected session to a new temporary directory.

    A failure deletes the directory: it may already hold private transcripts.
    """
    directory = Path(tempfile.mkdtemp(prefix="harness-sessions-"))
    try:
        return export_into(directory, selected)
    except BaseException:
        shutil.rmtree(directory, ignore_errors=True)
        raise


def export_into(directory: Path, selected: list[dict]) -> dict:
    """Write one export file per selected session into directory."""
    exported: list[dict] = []
    for session in selected:
        session_id = str(session.get("id", "")).strip()
        if not session_id:
            raise RuntimeError("selected session has no id")
        result = opencode(["session", "export", session_id])
        if result.returncode != 0:
            raise RuntimeError(
                result.stderr.strip() or f"opencode session export failed for {session_id}"
            )
        target = directory / f"{session_id}.json"
        target.write_text(result.stdout, encoding="utf-8")
        exported.append(
            {
                "id": session_id,
                "title": session.get("title", ""),
                "updated": session.get("updated"),
                "created": session.get("created"),
                "file": str(target),
            }
        )
    return {"directory": str(directory), "sessions": exported}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Select agent sessions and export them to a temporary directory"
    )
    parser.add_argument(
        "scope",
        nargs="*",
        default=["current"],
        help="current, ses_<id>, last <n> or since <YYYY-MM-DD>",
    )
    args = parser.parse_args(argv)
    scope = " ".join(args.scope) if args.scope else "current"

    try:
        sessions = list_sessions()
        normalized, selected = select_sessions(scope, sessions)
        payload = export_sessions(selected)
        payload["scope"] = normalized
        payload["count"] = len(selected)
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return EXIT_NO_OPENCODE if isinstance(exc, OpencodeMissing) else 1

    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
