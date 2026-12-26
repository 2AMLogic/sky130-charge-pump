#!/usr/bin/env python3
"""Repo-hygiene lint: ``npm run lint`` (T1 item 10, repo hygiene).

Adapted from ``2AMLogic/sky130-buck`` ``signoff/repo_hygiene.py`` at commit
5a46c9ab3d007b6d5719a07dcde24f3bc8a5aef0. Kept: the tracked-file listing and
the Python and JSON syntax checks. Changed: JSON scope is every tracked,
repository-owned ``*.json`` rather than a fixed path list; the buck-only
scaffold-marker and status-fence checks are dropped; stub-script and
reproduce-instructions checks are added.

Each failure is ``"<repo-relative path>: <problem>"``. Standard library and
git only. Exit 0 when every check passes, 1 when any fails, 2 when the
repository cannot be listed.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections.abc import Iterable
from pathlib import Path

# Rewritten by their own tools' resyncs, so not this repository's to lint.
VENDORED_DIRS = frozenset({".loom", ".claude", ".codex", ".agents"})
REPRODUCE_HEADING = "## Reproducing recorded results"

# A script made only of these commands does no work.
_NO_OP_COMMANDS = frozenset({"echo", "printf", "true", "false", "exit", ":"})
_PLACEHOLDER = re.compile(r"not (?:yet )?configured|no .* configured", re.IGNORECASE)


def tracked_files(root: Path) -> list[str]:
    """Repo-relative paths of tracked files outside ``VENDORED_DIRS``, sorted."""
    proc = subprocess.run(
        ["git", "ls-files", "-z"], cwd=root, capture_output=True, check=False
    )
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", "replace").strip()
        raise RuntimeError(f"git ls-files failed in {root}: {detail}")
    names = (os.fsdecode(raw) for raw in proc.stdout.split(b"\0") if raw)
    return sorted(name for name in names if name.split("/", 1)[0] not in VENDORED_DIRS)


def check_python_syntax(root: Path, files: Iterable[str]) -> list[str]:
    errors: list[str] = []
    for name in files:
        if not name.endswith(".py"):
            continue
        try:
            compile((root / name).read_bytes(), name, "exec")
        except (OSError, SyntaxError, ValueError) as err:
            errors.append(f"{name}: {err}")
    return errors


def _reject_constant(token: str) -> None:
    raise ValueError(f"non-standard JSON constant {token}")


def check_json_syntax(root: Path, files: Iterable[str]) -> list[str]:
    errors: list[str] = []
    for name in files:
        if not name.endswith(".json"):
            continue
        try:
            with open(root / name, encoding="utf-8") as stream:
                json.load(stream, parse_constant=_reject_constant)
        except (OSError, ValueError, RecursionError) as err:
            errors.append(f"{name}: {err}")
    return errors


def is_stub(command: str) -> bool:
    """True for a placeholder ``package.json`` script."""
    if _PLACEHOLDER.search(command):
        return True
    # Drop quoted text first, so a ";" inside a message does not split it.
    bare = re.sub(r"\"(?:\\.|[^\"\\])*\"|'[^']*'", " ", command)
    words = [part.split() for part in re.split(r"&&|\|\||;", bare)]
    return all(not part or part[0] in _NO_OP_COMMANDS for part in words)


def check_package_scripts(root: Path, files: Iterable[str]) -> list[str]:
    if "package.json" not in files:
        return ["package.json: not tracked"]
    try:
        scripts = json.loads((root / "package.json").read_text(encoding="utf-8"))[
            "scripts"
        ]
        items = sorted(scripts.items())
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as err:
        return [f"package.json: cannot read scripts: {err!r}"]
    return [
        f"package.json: script {name!r} is a stub: {command!r}"
        for name, command in items
        if not isinstance(command, str) or is_stub(command)
    ]


def check_readme_reproduce(root: Path, files: Iterable[str]) -> list[str]:
    """README.md is attested presence-only, so its reproduce section is held here."""
    if "README.md" not in files:
        return ["README.md: not tracked"]
    try:
        lines = (root / "README.md").read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as err:
        return [f"README.md: {err}"]
    if REPRODUCE_HEADING not in lines:
        return [f"README.md: missing the {REPRODUCE_HEADING!r} section"]
    return []


CHECKS = (
    ("python-syntax", check_python_syntax),
    ("json-syntax", check_json_syntax),
    ("package-scripts", check_package_scripts),
    ("readme-reproduce", check_readme_reproduce),
)


def run_all(root: Path) -> list[tuple[str, list[str]]]:
    files = tracked_files(root)
    return [(name, check(root, files)) for name, check in CHECKS]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Repo-hygiene lint (T1 item 10).")
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parent.parent
    )
    args = parser.parse_args(argv)
    try:
        results = run_all(args.root.resolve())
    except RuntimeError as err:
        print(f"repo-hygiene: {err}", file=sys.stderr)
        return 2
    for name, errors in results:
        for problem in errors:
            print(f"FAIL {name}: {problem}", file=sys.stderr)
        if not errors:
            print(f"ok   {name}")
    return 1 if any(errors for _, errors in results) else 0


if __name__ == "__main__":
    sys.exit(main())
