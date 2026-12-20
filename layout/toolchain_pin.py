"""The layout/ toolchain pin: the one shared, loud check every layout/ runner imports.

layout/toolchain.json is a CAPABILITY pin, not a version record: a layout/
runner calls :func:`require_pinned` before it generates, extracts, compares or
runs a rule deck, and refuses to do anything until every pinned check holds.
What is checked, and why each refusal is loud rather than a skipped check:

- ``klt_required_commands`` -- every entry must appear in ``klt --help``'s
  subcommand list. ``klt --version`` reports klayout-tools' own static
  pyproject.toml version, which can lag well behind what commands an install
  actually has, so this list is the drift-detectable pin. A missing command is
  a tooling error (exit 1): a runner that needs it cannot run, and the
  message names the install command that fixes it.
- ``klt_last_verified_commit`` -- ``klt version --format json`` must report
  that commit, from a clean checkout (``dirty: false``). It is the commit
  ``klt_install`` pins; the two fields are validated against each other at
  load time. Anything else is drift (exit 3): a different build's decks and
  reports are not the ones this repo's layout evidence was recorded with.
  A post-tag build (``0.10.8.devNNN+g...``) at the pinned commit is fine --
  the pin is on the bytes, which a commit names exactly, not on a release
  label, and it is reported either way.
- ``klayout_package_min`` -- the pip ``klayout`` release ``klt`` itself runs
  on (the same report's ``klayout_version``) must be at or above the floor.
  Older is drift (exit 3).

The pin file is read through the sim harness's generic skeleton
(:class:`harness.toolchain.PinsError`, :class:`Drift`, :func:`strip_pins`,
:func:`version_tuple`, the strict duplicate-key decoder), so the reading and
the ``_``-commentary handling are never re-derived; defined here is only what
the layout lane adds. A malformed or unreadable pin is exit 2.

    python3 layout/toolchain_pin.py [--json] [--pin PATH] [--klt CMD]

Exit 0 when every pinned check holds; 1 tooling error (``klt`` cannot run, or
lacks a required subcommand); 2 malformed pin; 3 drift.

``KLT`` is the command prefix every subprocess goes through; tests replace it.
"""

from __future__ import annotations

import argparse
import json
import re
import shlex
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "sim"))
from harness.toolchain import (  # noqa: E402
    Drift,
    PinsError,
    load_pin_file,
    strip_pins,
    version_tuple,
)

PINS_FILENAME = "toolchain.json"
KLT = ("klt",)

PIN_KEYS = (
    "klt_install",
    "klt_required_commands",
    "klt_last_verified_commit",
    "klayout_package_min",
)

EXIT_OK = 0
EXIT_MISSING = 1
EXIT_MALFORMED = 2
EXIT_DRIFT = 3

_HEX40 = re.compile(r"[0-9a-f]{40}")
_COMMAND_NAME = re.compile(r"[a-z][a-z0-9-]*")
#: A subcommand row of ``klt --help``: four-space indent, the name, then either
#: a padded summary on the same line or nothing (argparse wraps a long name
#: onto its own line and puts the summary on the next one).
_COMMAND = re.compile(r"(?m)^ {4}([a-z][a-z0-9-]*)(?: {2,}\S.*)? *$")
#: ``klayout>=0.30`` / ``>=0.30`` / ``0.30`` -- a package floor, never an exact pin.
_FLOOR = re.compile(
    r"(?:(?P<pkg>[A-Za-z_][A-Za-z0-9._-]*)\s*)?(?P<op>>=|==|~=|<=|<|>)?\s*"
    r"(?P<ver>[0-9]+(?:\.[0-9]+)*)"
)


class ToolchainDrift(RuntimeError):
    """The installed tools do not satisfy the pin; nothing may be generated or graded."""


class ToolchainMissing(RuntimeError):
    """``klt`` cannot be run, or lacks a subcommand this repo's layout/ runners invoke."""


def floor_version(spec: object, source: str = "pins") -> str:
    """The dotted release a ``klayout_package_min`` value floors at.

    Accepts ``klayout>=0.30`` (how klayout-tools' own pyproject.toml spells
    its floor), ``>=0.30`` or a bare ``0.30``. The field is a *floor*: another
    package name, or any operator but ``>=`` (``==``, ``<``, ``~=``, ``>``),
    is a :class:`PinsError` -- an exact pin here would silently change what
    the check means.
    """
    bad = PinsError(
        f"{source}: field 'klayout_package_min' must be a floor for the klayout package "
        f'such as "klayout>=0.30", got {spec!r}'
    )
    if not isinstance(spec, str) or not spec.strip():
        raise bad
    match = _FLOOR.fullmatch(spec.strip())
    if not match or match.group("pkg") not in (None, "klayout") or match.group("op") not in (None, ">="):
        raise bad
    return match.group("ver")


def validate_pins(pins: object, source: str = "pins") -> dict:
    """Validate a layout pin mapping and return it without ``_`` commentary keys.

    Absent keys are fine (nothing pinned for that tool); a present key must be
    well-formed, so a pin that is recorded is always a pin that is enforced.
    """
    out = strip_pins(pins, source, PIN_KEYS)

    if "klt_install" in out:
        value = out["klt_install"]
        if not isinstance(value, str) or not re.fullmatch(r"git\+\S+@[0-9a-f]{40}", value):
            raise PinsError(
                f"{source}: field 'klt_install' must be a VCS URL pinned with @<40-hex commit>, "
                f"never a branch or tag, got {value!r}"
            )
    if "klt_required_commands" in out:
        value = out["klt_required_commands"]
        if (
            not isinstance(value, list)
            or not value
            or any(not isinstance(c, str) or not _COMMAND_NAME.fullmatch(c) for c in value)
            or len(set(value)) != len(value)
        ):
            raise PinsError(
                f"{source}: field 'klt_required_commands' must be a non-empty list of unique "
                f"subcommand names ([a-z][a-z0-9-]*), got {value!r}"
            )
    if "klt_last_verified_commit" in out:
        value = out["klt_last_verified_commit"]
        if not isinstance(value, str) or not _HEX40.fullmatch(value):
            raise PinsError(
                f"{source}: field 'klt_last_verified_commit' must be a 40-hex commit, got {value!r}"
            )
        install = out.get("klt_install")
        if isinstance(install, str) and "@" in install and install.rsplit("@", 1)[-1] != value:
            raise PinsError(
                f"{source}: klt_install pins {install.rsplit('@', 1)[-1]} but "
                f"klt_last_verified_commit is {value}; update both together and re-verify"
            )
    if "klayout_package_min" in out:
        floor_version(out["klayout_package_min"], source)
    return out


def load_pins(layout_dir: Path | None = None) -> dict:
    """Read and validate ``layout/toolchain.json`` (a duplicate key is fatal)."""
    return load_pin_file((layout_dir or HERE) / PINS_FILENAME, validate=validate_pins)


def commands_in_help(text: str) -> list[str]:
    """The subcommand names ``klt --help`` lists (indented, padded columns)."""
    return _COMMAND.findall(text)


@dataclass(frozen=True)
class PinState:
    """What the installed ``klt`` says about itself, read in one observation."""

    version: str
    git_commit: str
    dirty: bool
    is_release: bool
    git_tag: str | None
    klayout_version: str
    commands: tuple[str, ...]

    def as_dict(self) -> dict:
        return {
            "version": self.version,
            "git_commit": self.git_commit,
            "dirty": self.dirty,
            "is_release": self.is_release,
            "git_tag": self.git_tag,
            "klayout_version": self.klayout_version,
            "commands": list(self.commands),
        }


def _run(argv: list[str]) -> tuple[int, str, str]:
    try:
        proc = subprocess.run(argv, text=True, capture_output=True, check=False)
    except OSError as exc:
        return 127, "", str(exc)
    return proc.returncode, proc.stdout, proc.stderr


def observe(klt: tuple[str, ...] = KLT) -> PinState:
    """Run ``klt --help`` and ``klt version --format json``; a ``klt`` that
    cannot answer is :class:`ToolchainMissing`, never an empty observation."""
    code, help_text, err = _run([*klt, "--help"])
    if code != 0:
        raise ToolchainMissing(f"`{' '.join(klt)} --help` exited {code}:\n{err}".strip())
    code, out, err = _run([*klt, "version", "--format", "json"])
    if code != 0:
        raise ToolchainMissing(f"`{' '.join(klt)} version --format json` exited {code}:\n{err}".strip())
    try:
        identity = json.loads(out)
    except ValueError as exc:
        raise ToolchainMissing(
            f"`{' '.join(klt)} version --format json` printed no JSON report: {exc}\n{out}"
        ) from exc
    if not isinstance(identity, dict):
        raise ToolchainMissing(
            f"`{' '.join(klt)} version --format json` printed {type(identity).__name__}, not an object"
        )
    return PinState(
        version=str(identity.get("version") or ""),
        git_commit=str(identity.get("git_commit") or ""),
        dirty=identity.get("dirty") is not False,
        is_release=identity.get("is_release") is True,
        git_tag=identity.get("git_tag"),
        klayout_version=str(identity.get("klayout_version") or ""),
        commands=tuple(commands_in_help(help_text)),
    )


def check(state: PinState, pins: dict | None = None) -> tuple[list[str], list[Drift]]:
    """Compare one observed ``klt`` with the pins.

    Returns ``(missing_commands, drifts)``: the required subcommands ``klt
    --help`` does not list (a tooling error, however the rest looks), and one
    :class:`Drift` per pinned build fact that does not hold.
    """
    pins = load_pins() if pins is None else validate_pins(pins)
    missing = [c for c in pins.get("klt_required_commands", ()) if c not in state.commands]
    drifts: list[Drift] = []

    pinned = pins.get("klt_last_verified_commit")
    if pinned:
        found = state.git_commit or "unknown"
        if found != pinned:
            drifts.append(
                Drift(
                    tool="klt",
                    pinned=pinned,
                    found=found,
                    detail="`klt version --format json` does not report the commit this repo's "
                    "layout evidence was verified against",
                )
            )
        elif state.dirty:
            drifts.append(
                Drift(
                    tool="klt",
                    pinned=pinned,
                    found=found,
                    detail="the running `klt` was built from a dirty checkout, so its bytes are "
                    "not the pinned commit's",
                )
            )
    if not pinned and state.dirty:
        drifts.append(
            Drift(
                tool="klt",
                pinned="any clean build",
                found=state.git_commit or "unknown",
                detail="the running `klt` was built from a dirty checkout",
            )
        )

    floor = floor_version(pins["klayout_package_min"], "pins") if "klayout_package_min" in pins else ""
    if floor:
        found = state.klayout_version or "unknown"
        if not _FLOOR.fullmatch(found):
            drifts.append(
                Drift(
                    tool="klayout",
                    pinned=f">= {floor}",
                    found=found,
                    detail="`klt version --format json` reports no klayout release",
                )
            )
        elif version_tuple(found) < version_tuple(floor):
            drifts.append(
                Drift(
                    tool="klayout",
                    pinned=f">= {floor}",
                    found=found,
                    detail="the klayout release `klt` runs on is older than the floor",
                )
            )
    return missing, drifts


def fixes(pins: dict) -> list[str]:
    """The install commands that bring a host back to the pin."""
    pins = validate_pins(pins)
    lines = []
    if "klt_install" in pins:
        lines.append(f'  klt:      uv tool install "{pins["klt_install"]}"')
        lines.append(f'              or: python3 -m pip install "{pins["klt_install"]}"')
    if "klayout_package_min" in pins:
        lines.append(f'  klayout:  python3 -m pip install "{pins["klayout_package_min"]}"')
    return lines


def format_missing(missing: list[str], pins: dict, state: PinState | None = None) -> str:
    """The loud message for a ``klt`` that lacks a required subcommand."""
    found = f" (running {state.version})" if state is not None and state.version else ""
    lines = [
        "layout toolchain error: this repo's layout/ runners invoke klt subcommand(s) that",
        f"`klt --help` does not list{found}:",
        *[f"  - {command} (absent)" for command in missing],
        "",
        "Nothing was generated, extracted or compared. Install the pinned build:",
        *fixes(pins),
    ]
    return "\n".join(lines)


def format_drifts(drifts: list[Drift], pins: dict) -> str:
    """The loud message printed before refusing to run a drifted toolchain."""
    lines = [
        "layout toolchain drift: the installed tools do not match the ones this",
        "repo's layout evidence is pinned to (layout/toolchain.json):",
        "",
        *[f"  - {drift}" for drift in drifts],
        "",
        "Nothing was generated, extracted or compared. A deck or report taken on a",
        "different build is not comparable with the existing records under layout/. Either",
        "install the pinned tools, or re-verify against the new build and update",
        "layout/toolchain.json (append-only comment) in the same change:",
        *fixes(pins),
    ]
    return "\n".join(lines)


def require_pinned(klt: tuple[str, ...] = KLT, layout_dir: Path | None = None) -> tuple[dict, PinState]:
    """Refuse unless every pinned check holds; return ``(pins, state)``.

    :class:`PinsError` (exit 2) for a malformed pin, :class:`ToolchainMissing`
    (exit 1) when ``klt`` cannot run or lacks a required subcommand,
    :class:`ToolchainDrift` (exit 3) for a build that is not the pinned one.
    A pin file that pins nothing is refused too: "no drift" would be vacuous.
    """
    pins = load_pins(layout_dir)
    if not pins:
        raise ToolchainDrift("layout/toolchain.json pins nothing, so 'no drift' would be vacuous")
    state = observe(klt)
    missing, drifts = check(state, pins)
    if missing:
        raise ToolchainMissing(format_missing(missing, pins, state))
    if drifts:
        raise ToolchainDrift(format_drifts(drifts, pins))
    return pins, state


def report(pins: dict, state: PinState) -> dict:
    """The JSON record of one observation: what was seen, and whether it conforms."""
    missing, drifts = check(state, pins)
    return {
        "schema_version": 1,
        "pins": dict(pins),
        "pinned": bool(pins),
        "klt": state.as_dict(),
        "missing_commands": missing,
        "drift": [d.as_dict() for d in drifts],
        "conforms": bool(pins) and not missing and not drifts,
    }


def summarize(pins: dict, state: PinState) -> str:
    """One line per pinned fact, as the CLI prints them on success."""
    build = "release" if state.is_release else "post-tag build"
    if state.git_tag:
        build += f" (tag {state.git_tag})"
    lines = [
        f"pinned: klt {state.version} at {state.git_commit} (clean checkout; {build})"
    ]
    if "klayout_package_min" in pins:
        lines.append(f"        klayout {state.klayout_version} satisfies {pins['klayout_package_min']}")
    required = pins.get("klt_required_commands", [])
    if required:
        lines.append(
            f"        required subcommands {', '.join(required)}: all listed by `klt --help`"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """CLI entry: print the pin state; exit 0 when it holds, else 1 / 2 / 3."""
    parser = argparse.ArgumentParser(description="Check the layout/ toolchain against layout/toolchain.json.")
    parser.add_argument("--pin", default=str(HERE / PINS_FILENAME), help="pin file to check against")
    parser.add_argument("--klt", default=" ".join(KLT), help="command that runs klt (default: klt)")
    parser.add_argument("--json", action="store_true", help="print the observation as JSON")
    args = parser.parse_args(argv)

    klt = tuple(shlex.split(args.klt)) or KLT
    try:
        pins = load_pin_file(Path(args.pin), validate=validate_pins)
    except PinsError as exc:
        print(exc, file=sys.stderr)
        return EXIT_MALFORMED
    try:
        state = observe(klt)
    except ToolchainMissing as exc:
        print(exc, file=sys.stderr)
        return EXIT_MISSING

    missing, drifts = check(state, pins)
    if args.json:
        print(json.dumps(report(pins, state), indent=2))
    elif not pins or missing or drifts:
        pass  # the refusal on stderr is the whole output
    else:
        print(summarize(pins, state))
    if not pins:
        print(f"layout/toolchain.json pins nothing, so 'no drift' would be vacuous ({args.pin})",
              file=sys.stderr)
        return EXIT_DRIFT
    if missing:
        print(format_missing(missing, pins, state), file=sys.stderr)
        return EXIT_MISSING
    if drifts:
        print(format_drifts(drifts, pins), file=sys.stderr)
        return EXIT_DRIFT
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
