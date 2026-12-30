#!/usr/bin/env python3
"""Report config files present and configured hard limits with their source.

Usage:
    harness-scan [dir]

The script reads static configuration files and prints JSON on stdout. A
JavaScript ESLint config cannot be read statically, so it is listed for the
agent to read. An unreadable or malformed config file is listed under
`unreadable` and the scan continues.
"""

import argparse
import configparser
import json
import re
import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib

EXACT_CONFIG_FILES = {
    "pyproject.toml",
    "setup.py",
    "setup.cfg",
    "requirements.txt",
    "package.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "Makefile",
    "justfile",
    "taskfile.yml",
    "README.md",
    "bitbucket-pipelines.yml",
    ".gitlab-ci.yml",
    ".pre-commit-config.yaml",
    "ruff.toml",
    "ruff.cfg",
    "mypy.ini",
    "pytest.ini",
    "Dockerfile",
    "docker-compose.yml",
    ".tool-versions",
    ".nvmrc",
    ".python-version",
    ".editorconfig",
    ".prettierrc",
    ".prettierrc.json",
    ".pylintrc",
    "pylintrc",
    "tox.ini",
    "alfred.json",
}

CONFIG_GLOBS = [
    ".github/workflows/*.yml",
    ".github/workflows/*.yaml",
    "requirements*.txt",
    "alfred/*.py",
    ".eslintrc.*",
    "eslint.config.*",
    ".prettierrc.*",
]

ESLINT_MANUAL_KEYS = [
    "max-len",
    "max-lines",
    "max-lines-per-function",
    "complexity",
]


def scalar(value: str):
    """Convert a simple string scalar to an int or bool when possible."""
    text = value.strip().strip("\"'")
    if re.fullmatch(r"-?\d+", text):
        return int(text)
    if text.lower() in ("true", "false"):
        return text.lower() == "true"
    return text


def get_nested(data: dict, keys: list[str]):
    """Return a value from nested TOML/JSON dictionaries, or None."""
    current = data
    for key in keys:
        if not isinstance(current, dict) or key not in current:
            return None
        current = current[key]
    return current


def add_limit(
    limits: list[dict],
    limit: str,
    key: str,
    value,
    source: str,
) -> None:
    """Append a limit record when value is set."""
    if value is None:
        return
    limits.append(
        {
            "limit": limit,
            "key": key,
            "value": value,
            "source": source,
        }
    )


def read_text(path: Path) -> str:
    """Read a config file; raise OSError or ValueError when unreadable."""
    return path.read_text(encoding="utf-8")


def load_toml(path: Path) -> dict:
    """Parse a TOML file; raise ValueError when malformed."""
    return tomllib.loads(read_text(path))


def load_json(path: Path):
    """Parse a JSON file; raise ValueError when malformed."""
    return json.loads(read_text(path))


def load_ini(path: Path) -> configparser.ConfigParser:
    """Parse an INI-style file; raise configparser.Error when malformed."""
    parser = configparser.ConfigParser(interpolation=None)
    parser.read_string(read_text(path), source=path.name)
    return parser


def scan_pyproject(path: Path, limits: list[dict]) -> None:
    """Read documented hard-limit keys from pyproject.toml."""
    data = load_toml(path)
    source = path.name
    mappings = [
        ("line_length", ["tool", "ruff", "line-length"], "tool.ruff.line-length"),
        ("line_length", ["tool", "black", "line-length"], "tool.black.line-length"),
        ("indentation", ["tool", "ruff", "indent-width"], "tool.ruff.indent-width"),
        (
            "max_file_length",
            ["tool", "pylint", "messages_control", "max-module-lines"],
            "tool.pylint.messages_control.max-module-lines",
        ),
        (
            "max_file_length",
            ["tool", "pylint", "format", "max-module-lines"],
            "tool.pylint.format.max-module-lines",
        ),
        (
            "function_args",
            ["tool", "pylint", "messages_control", "max-args"],
            "tool.pylint.messages_control.max-args",
        ),
        (
            "function_args",
            ["tool", "pylint", "design", "max-args"],
            "tool.pylint.design.max-args",
        ),
        (
            "function_length",
            ["tool", "pylint", "messages_control", "max-statements"],
            "tool.pylint.messages_control.max-statements",
        ),
        (
            "function_length",
            ["tool", "pylint", "design", "max-statements"],
            "tool.pylint.design.max-statements",
        ),
        (
            "complexity",
            ["tool", "ruff", "lint", "mccabe", "max-complexity"],
            "tool.ruff.lint.mccabe.max-complexity",
        ),
    ]
    for limit, keys, display in mappings:
        add_limit(limits, limit, display, get_nested(data, keys), source)

    for keys, display in (
        (["tool", "ruff", "lint", "select"], "tool.ruff.lint.select"),
        (["tool", "ruff", "lint", "extend-select"], "tool.ruff.lint.extend-select"),
        (["tool", "ruff", "select"], "tool.ruff.select"),
        (["tool", "ruff", "extend-select"], "tool.ruff.extend-select"),
    ):
        value = get_nested(data, keys)
        if isinstance(value, str):
            codes = [part.strip() for part in value.split(",")]
        elif isinstance(value, list):
            codes = [str(part).strip() for part in value]
        else:
            codes = []
        for code in ("PLR0915", "PLR0913"):
            if code in codes:
                add_limit(limits, "function_length", display, code, source)


def scan_ruff(path: Path, limits: list[dict]) -> None:
    """Read line-length and indent-width from ruff.toml or ruff.cfg."""
    source = path.name
    try:
        data = load_toml(path)
    except ValueError:
        if path.name != "ruff.cfg":
            raise
    else:
        add_limit(limits, "line_length", "line-length", data.get("line-length"), source)
        add_limit(
            limits, "indentation", "indent-width", data.get("indent-width"), source
        )
        return
    parser = load_ini(path)
    for section in parser.sections():
        for key, value in parser.items(section):
            if key == "line-length":
                add_limit(limits, "line_length", key, scalar(value), source)
            if key == "indent-width":
                add_limit(limits, "indentation", key, scalar(value), source)


def scan_editorconfig(path: Path, limits: list[dict]) -> None:
    """Read max_line_length and indent_size from .editorconfig."""
    source = path.name
    section = ""
    for raw in read_text(path).splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith(";"):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1]
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip().lower()
        if key == "max_line_length":
            add_limit(limits, "line_length", key, scalar(value), source)
        elif key == "indent_size":
            add_limit(limits, "indentation", key, scalar(value), source)


def scan_ini_limits(path: Path, limits: list[dict]) -> None:
    """Read flake8 limits from setup.cfg or tox.ini."""
    parser = load_ini(path)
    if not parser.has_section("flake8"):
        return
    source = path.name
    for key, value in parser.items("flake8"):
        if key == "max-line-length":
            add_limit(limits, "line_length", key, scalar(value), source)
        elif key == "max-complexity":
            add_limit(limits, "complexity", key, scalar(value), source)


def scan_package_json(path: Path, limits: list[dict]) -> None:
    """Read prettier.printWidth from package.json."""
    data = load_json(path)
    if not isinstance(data, dict):
        return
    value = get_nested(data, ["prettier", "printWidth"])
    add_limit(limits, "line_length", "prettier.printWidth", value, path.name)


def scan_prettierrc(path: Path, limits: list[dict]) -> None:
    """Read printWidth from a JSON or simple YAML Prettier config."""
    text = read_text(path)
    try:
        data = json.loads(text)
    except ValueError:
        # .prettierrc may be YAML; a .json file or an object literal may not.
        if path.suffix == ".json" or text.lstrip().startswith("{"):
            raise
        data = None
    value = data.get("printWidth") if isinstance(data, dict) else None
    if value is None:
        match = re.search(r"^printWidth:\s*(\d+)\s*$", text, re.MULTILINE)
        if match:
            value = int(match.group(1))
    add_limit(limits, "line_length", "printWidth", value, path.name)


def eslint_rule_value(spec):
    """Return the configured option of an ESLint rule, or None when unset.

    A severity alone ("error", 2, ["warn"]) sets no limit.
    """
    if not isinstance(spec, list) or len(spec) < 2 or spec[0] in ("off", 0):
        return None
    option = spec[1]
    if isinstance(option, dict):
        for name in ("code", "max", "maximum", "maxLines", "maxStatements"):
            if name in option:
                return option[name]
        return None
    return option


def scan_eslint_json(path: Path, limits: list[dict]) -> bool:
    """Read limit rules from a JSON ESLint config; return True when parsed."""
    text = read_text(path)
    try:
        data = json.loads(text)
    except ValueError:
        return False
    if not isinstance(data, dict):
        return False
    rules = data.get("rules")
    if not isinstance(rules, dict):
        return True
    mapping = {
        "max-len": "line_length",
        "max-lines": "max_file_length",
        "max-lines-per-function": "function_length",
        "complexity": "complexity",
    }
    for rule, limit in mapping.items():
        if rule in rules:
            value = eslint_rule_value(rules[rule])
            add_limit(limits, limit, f"rules.{rule}", value, path.name)
    return True


def discover_config_files(root: Path) -> list[str]:
    """List known config files present at the root of root."""
    found: set[str] = set()
    for entry in root.iterdir():
        if not entry.is_file():
            continue
        if entry.name in EXACT_CONFIG_FILES:
            found.add(entry.name)
    for pattern in CONFIG_GLOBS:
        for entry in root.glob(pattern):
            if entry.is_file():
                found.add(entry.relative_to(root).as_posix())
    return sorted(found)


def is_js_eslint(name: str) -> bool:
    """Return True for an ESLint config whose rules need a runtime read."""
    if name.startswith("eslint.config."):
        return True
    if name.startswith(".eslintrc") and not name.endswith(".json"):
        return True
    return False


def scan_directory(root: Path) -> dict:
    """Scan root and return the config files, limits and manual reads."""
    config_files = discover_config_files(root)
    limits: list[dict] = []
    manual_reads: list[dict] = []
    unreadable: list[dict] = []

    for relative in config_files:
        path = root / relative
        name = path.name
        try:
            if name == "pyproject.toml":
                scan_pyproject(path, limits)
            elif name in ("ruff.toml", "ruff.cfg"):
                scan_ruff(path, limits)
            elif name == ".editorconfig":
                scan_editorconfig(path, limits)
            elif name in ("setup.cfg", "tox.ini"):
                scan_ini_limits(path, limits)
            elif name == "package.json":
                scan_package_json(path, limits)
            elif name in (".prettierrc", ".prettierrc.json"):
                scan_prettierrc(path, limits)
            elif is_js_eslint(name):
                manual_reads.append(
                    {
                        "file": relative,
                        "reason": "JavaScript ESLint config cannot be parsed statically; read it to find the configured rules",
                        "keys": ESLINT_MANUAL_KEYS,
                    }
                )
            elif name.startswith(".eslintrc"):
                if not scan_eslint_json(path, limits):
                    manual_reads.append(
                        {
                            "file": relative,
                            "reason": "ESLint config is not JSON; read it to find the configured rules",
                            "keys": ESLINT_MANUAL_KEYS,
                        }
                    )
        except (OSError, ValueError, configparser.Error) as exc:
            unreadable.append({"file": relative, "reason": str(exc)})

    return {
        "directory": str(root),
        "config_files": config_files,
        "limits": limits,
        "manual_reads": manual_reads,
        "unreadable": unreadable,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Report config files present and configured hard limits with their source"
    )
    parser.add_argument("dir", nargs="?", default=".", help="directory to scan (default: .)")
    args = parser.parse_args(argv)

    root = Path(args.dir)
    if not root.exists() or not root.is_dir():
        print(f"Error: not a directory: {root}", file=sys.stderr)
        return 1

    payload = scan_directory(root.resolve())
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
