"""The layout/ toolchain pin: validation, drift detection and exit codes.

``layout/toolchain_pin.py`` is the one check every layout/ runner imports
before it does anything. These tests pin its behaviour with a stand-in ``klt``
and with the committed ``layout/toolchain.json``: what a conforming install
looks like, what each drift is called, and that a missing subcommand, a
malformed pin and a drifted build are three different, named failures.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import toolchain_pin
from harness.toolchain import PinsError

ROOT = Path(__file__).resolve().parents[2]
PIN_FILE = ROOT / "layout" / "toolchain.json"
COMMIT = "213e27f14aa3cf0a262a84777996603f456c2a48"
OTHER_COMMIT = "0" * 40
REQUIRED = ("drc", "extract", "lvs", "pdk", "deck", "gen", "gen-compose", "stats")
OTHER_COMMANDS = ("report", "functional-verification", "sim")
VERSION = "0.10.8.dev285+g213e27f14aa3"

FAKE_KLT = '''
import json, sys

args = sys.argv[1:]
if args == ["--help"]:
    print("usage: klt [-h] [--version] <command> ...")
    print("Tools for AI agents to work with IC layout.")
    print("positional arguments:")
    print("  <command>")
    for name in {commands!r}:
        if len(name) > 20:
            print("    " + name)
            print("                        " + "a summary that wrapped onto its own line")
        else:
            print("    " + name + "  " + "x" * (22 - len(name)) + " summary of " + name)
    print("options:")
    print("  -h, --help  show this help message and exit")
elif args[:1] == ["version"] and args[1:] == ["--format", "json"]:
    print(json.dumps({{
        "schema_version": 1, "version": {version!r}, "git_commit": {commit!r},
        "git_tag": {tag!r}, "dirty": {dirty!r}, "is_release": {release!r},
        "klayout_version": {klayout!r}, "klayout_version_expected": "0.30.14",
    }}))
else:
    sys.exit(2)
'''


def write_fake_klt(folder: Path, *, version=VERSION, commit=COMMIT, dirty=False, release=False,
                   tag=None, klayout="0.30.14", commands=REQUIRED + OTHER_COMMANDS) -> Path:
    """A ``klt`` stand-in answering ``--help`` and ``version --format json``."""
    script = folder / "fake_klt.py"
    script.write_text(FAKE_KLT.format(commands=list(commands), version=version, commit=commit,
                                      dirty=dirty, release=release, tag=tag, klayout=klayout))
    return script


def fake_klt(folder: Path, **kwargs) -> tuple[str, str]:
    script = write_fake_klt(folder, **kwargs)
    return (sys.executable, str(script))


def conforming_state(klt) -> toolchain_pin.PinState:
    return toolchain_pin.observe(klt)


class TestCommittedPin:
    def test_is_well_formed_and_self_consistent(self):
        pins = toolchain_pin.load_pins()
        assert tuple(pins) == tuple(toolchain_pin.PIN_KEYS)
        assert pins["klt_required_commands"][:3] == ["drc", "extract", "lvs"]
        assert set(REQUIRED) <= set(pins["klt_required_commands"])
        assert pins["klt_install"] == f"git+https://github.com/2AMLogic/klayout-tools@{COMMIT}"
        assert pins["klt_last_verified_commit"] == COMMIT
        assert toolchain_pin.floor_version(pins["klayout_package_min"], "pins") == "0.30"

    def test_first_three_paragraphs_of_the_comment_are_the_untouched_starter(self):
        comment = json.loads(PIN_FILE.read_text())["_comment"]
        assert comment[0].startswith("Toolchain pin for the layout/ verification flow")
        assert any("THIS FILE IS A BOOTSTRAP STARTER" in line for line in comment)
        assert any(line.startswith("Field reference:") for line in comment)
        # The fill-in is appended after the field reference, never edited into it.
        index = next(i for i, line in enumerate(comment) if line.startswith("#2 ("))
        assert index > comment.index("  klayout_package_min    floor for the pip `klayout` package version")

    def test_comment_names_what_changed_and_is_append_only(self):
        comment = "\n".join(json.loads(PIN_FILE.read_text())["_comment"])
        for needle in ("APPEND-ONLY", "klt_required_commands", "klayout_package_min", "pyproject.toml",
                       "compare_mos_flavour", "sky130_fd_pr__nfet_g5v0d10v5", "sky130_fd_pr__cap_mim_m3_1"):
            assert needle in comment


class TestHelpParsing:
    def test_reads_padded_rows_and_wrapped_long_names(self):
        text = ("usage: klt [-h] [--version] <command> ...\n\n"
                "positional arguments:\n  <command>\n"
                "    drc                 run a headless DRC deck\n"
                "    extract   extract a netlist\n"
                "    functional-verification\n"
                "                        run a cocotb regression\n"
                "    lvs      \n"
                "options:\n  -h, --help  show this help\n")
        assert toolchain_pin.commands_in_help(text) == ["drc", "extract", "functional-verification", "lvs"]

    def test_nothing_else_counts_as_a_command(self):
        assert toolchain_pin.commands_in_help("usage: klt\n") == []
        assert toolchain_pin.commands_in_help("") == []


class TestCheck:
    def test_conforming_install_has_no_missing_commands_and_no_drift(self, tmp_path):
        state = conforming_state(fake_klt(tmp_path))
        missing, drifts = toolchain_pin.check(state, toolchain_pin.load_pins())
        assert missing == [] and drifts == []
        assert toolchain_pin.report(toolchain_pin.load_pins(), state)["conforms"] is True
        assert state.is_release is False and state.git_tag is None and state.dirty is False

    @pytest.mark.parametrize("tag,release", [("v0.10.8", True), (None, False)])
    def test_release_label_is_reported_not_required(self, tmp_path, tag, release):
        state = conforming_state(fake_klt(tmp_path, tag=tag, release=release))
        assert toolchain_pin.check(state, toolchain_pin.load_pins()) == ([], [])
        assert state.is_release is release

    def test_missing_subcommand_is_a_tooling_error_not_drift(self, tmp_path):
        state = conforming_state(fake_klt(tmp_path, commands=("drc", "pdk")))
        missing, drifts = toolchain_pin.check(state, toolchain_pin.load_pins())
        assert missing == [c for c in toolchain_pin.load_pins()["klt_required_commands"] if c not in ("drc", "pdk")]
        assert drifts == []

    def test_another_commit_is_drift(self, tmp_path):
        state = conforming_state(fake_klt(tmp_path, commit=OTHER_COMMIT))
        missing, drifts = toolchain_pin.check(state, toolchain_pin.load_pins())
        (drift,) = drifts
        assert missing == []
        assert (drift.tool, drift.pinned, drift.found) == ("klt", COMMIT, OTHER_COMMIT)
        assert "does not report the commit" in drift.detail

    def test_dirty_checkout_is_drift_even_at_the_pinned_commit(self, tmp_path):
        state = conforming_state(fake_klt(tmp_path, dirty=True))
        (drift,) = toolchain_pin.check(state, toolchain_pin.load_pins())[1]
        assert drift.found == COMMIT and "dirty" in drift.detail

    def test_klayout_below_floor_or_unreadable_is_drift(self, tmp_path):
        for found in ("0.29.9", "0.30.0.dev1", ""):
            state = conforming_state(fake_klt(tmp_path, klayout=found))
            (drift,) = toolchain_pin.check(state, toolchain_pin.load_pins())[1]
            assert (drift.tool, drift.pinned, drift.found) == ("klayout", ">= 0.30", found or "unknown")
        assert toolchain_pin.check(conforming_state(fake_klt(tmp_path, klayout="0.31.0")),
                                   toolchain_pin.load_pins()) == ([], [])

    def test_every_drift_at_once(self, tmp_path):
        state = conforming_state(fake_klt(tmp_path, commit=OTHER_COMMIT, dirty=True, klayout="0.29"))
        drifts = toolchain_pin.check(state, toolchain_pin.load_pins())[1]
        assert len(drifts) == 2 and {d.tool for d in drifts} == {"klt", "klayout"}


class TestMalformedPins:
    @pytest.mark.parametrize("overrides", [
        {"klt_verison": "0.10.8"},
        {"klt_install": "git+https://github.com/2AMLogic/klayout-tools@main"},
        {"klt_install": "git+https://github.com/2AMLogic/klayout-tools@fb14bda6"},
        {"klt_last_verified_commit": "fb14bda6"},
        {"klt_last_verified_commit": OTHER_COMMIT},
        {"klt_required_commands": []},
        {"klt_required_commands": ["drc", "drc"]},
        {"klt_required_commands": ["drc", "LVS"]},
        {"klt_required_commands": ["drc", ""]},
        {"klt_required_commands": "drc"},
        {"klt_install": 42},
        {"klayout_package_min": "klayout==0.30"},
        {"klayout_package_min": "klayout<0.30"},
        {"klayout_package_min": "klayout>0.30"},
        {"klayout_package_min": "numpy>=1.0"},
        {"klayout_package_min": ""},
        {"klayout_package_min": 0.30},
    ])
    def test_each_is_refused_by_name(self, overrides):
        pins = {**toolchain_pin.load_pins(), **overrides}
        with pytest.raises(PinsError) as caught:
            toolchain_pin.validate_pins(pins)
        assert str(caught.value).startswith("pins: ")

    def test_non_object_and_comment_only(self):
        for bad in ([], "pin", 7):
            with pytest.raises(PinsError, match="must contain a JSON object"):
                toolchain_pin.validate_pins(bad)
        assert toolchain_pin.validate_pins({"_comment": ["only commentary"]}) == {}

    @pytest.mark.parametrize("spec, floor", [("klayout>=0.30", "0.30"), (">=0.30", "0.30"), ("0.30", "0.30"),
                                              (" klayout >= 0.30.14 ", "0.30.14")])
    def test_floor_spellings(self, spec, floor):
        assert toolchain_pin.floor_version(spec, "x") == floor

    def test_file_level_problems_are_pins_errors(self, tmp_path):
        base = toolchain_pin.load_pins()
        path = tmp_path / "toolchain.json"
        path.write_text(json.dumps(base)[:-1] + ', "klt_last_verified_commit": "' + COMMIT + '"}')
        with pytest.raises(PinsError, match="duplicate JSON object key 'klt_last_verified_commit'"):
            toolchain_pin.load_pins(tmp_path)
        path.write_text(json.dumps({**base, "klt_version": "x"}))
        with pytest.raises(PinsError, match="unknown pin key 'klt_version'"):
            toolchain_pin.load_pins(tmp_path)
        path.write_text("{not json")
        with pytest.raises(PinsError, match="is not valid JSON"):
            toolchain_pin.load_pins(tmp_path)
        path.write_text(json.dumps(base))
        path.chmod(0o000)
        with pytest.raises(PinsError, match="cannot be read"):
            toolchain_pin.load_pins(tmp_path)
        assert toolchain_pin.load_pins(tmp_path / "absent") == {}


class TestRequirePinned:
    def test_accepts_the_pinned_build_and_returns_pins_and_state(self, tmp_path):
        pins, state = toolchain_pin.require_pinned(fake_klt(tmp_path))
        assert pins == toolchain_pin.load_pins()
        assert state.git_commit == COMMIT and state.klayout_version == "0.30.14"
        assert "functional-verification" in state.commands

    def test_missing_subcommand_names_it_and_the_install_command(self, tmp_path):
        with pytest.raises(toolchain_pin.ToolchainMissing) as caught:
            toolchain_pin.require_pinned(fake_klt(tmp_path, commands=("drc",)))
        message = str(caught.value)
        for needle in ("lvs (absent)", "extract (absent)", "gen-compose (absent)",
                       f'uv tool install "git+https://github.com/2AMLogic/klayout-tools@{COMMIT}"',
                       "pip install"):
            assert needle in message
        assert "drc (absent)" not in message

    def test_drift_is_refused_with_the_drift_message(self, tmp_path):
        with pytest.raises(toolchain_pin.ToolchainDrift, match="layout toolchain drift") as caught:
            toolchain_pin.require_pinned(fake_klt(tmp_path, commit=OTHER_COMMIT, klayout="0.29"))
        assert f"found {OTHER_COMMIT}" in str(caught.value) and "found 0.29" in str(caught.value)

    def test_unrunnable_klt_is_missing_not_a_traceback(self, tmp_path):
        with pytest.raises(toolchain_pin.ToolchainMissing, match="exited 127"):
            toolchain_pin.require_pinned((str(tmp_path / "no-such-klt"),))
        broken = tmp_path / "broken.py"
        broken.write_text("print('not json')\n")
        with pytest.raises(toolchain_pin.ToolchainMissing, match="printed no JSON report"):
            toolchain_pin.require_pinned((sys.executable, str(broken)))
        listing = tmp_path / "listing.py"
        listing.write_text("print('[]')\n")
        with pytest.raises(toolchain_pin.ToolchainMissing, match="printed list, not an object"):
            toolchain_pin.require_pinned((sys.executable, str(listing)))

    def test_a_pin_that_pins_nothing_is_refused(self, tmp_path):
        empty = tmp_path / "empty"
        empty.mkdir()
        with pytest.raises(toolchain_pin.ToolchainDrift, match="pins nothing"):
            toolchain_pin.require_pinned(fake_klt(tmp_path), empty)


class TestCli:
    def run(self, klt, pin_dir=None, *extra):
        argv = [str(ROOT / "layout" / "toolchain_pin.py"), "--klt", " ".join(klt)]
        if pin_dir is not None:
            argv += ["--pin", str(Path(pin_dir) / "toolchain.json")]
        return subprocess.run([sys.executable, *argv, *extra], capture_output=True, text=True, check=False)

    def test_conforming_exit_0(self, tmp_path):
        result = self.run(fake_klt(tmp_path), ROOT / "layout")
        assert result.returncode == 0, result.stderr
        assert result.stdout.startswith(f"pinned: klt {VERSION} at {COMMIT}")
        assert "klayout 0.30.14 satisfies klayout>=0.30" in result.stdout
        assert "post-tag build" in result.stdout

    def test_json_report(self, tmp_path):
        result = self.run(fake_klt(tmp_path), ROOT / "layout", "--json")
        assert result.returncode == 0, result.stderr
        report = json.loads(result.stdout)
        assert report["conforms"] is True and report["pinned"] is True
        assert report["missing_commands"] == [] and report["drift"] == []
        assert report["klt"]["git_commit"] == COMMIT
        assert report["pins"]["klt_last_verified_commit"] == COMMIT

    def test_missing_subcommand_exits_1(self, tmp_path):
        result = self.run(fake_klt(tmp_path, commands=("drc",)), ROOT / "layout")
        assert result.returncode == 1
        assert "layout toolchain error" in result.stderr and "lvs (absent)" in result.stderr
        assert result.stdout == ""

    def test_unrunnable_klt_exits_1(self, tmp_path):
        result = self.run((str(tmp_path / "nope"),), ROOT / "layout")
        assert result.returncode == 1 and "exited 127" in result.stderr

    def test_explicit_pin_path_selects_that_file(self, tmp_path):
        (tmp_path / "toolchain.json").write_text(json.dumps(toolchain_pin.load_pins()))
        selected = tmp_path / "other.json"
        selected.write_text("{not json")
        result = self.run(fake_klt(tmp_path), None, "--pin", str(selected))
        assert result.returncode == 2 and str(selected) in result.stderr

    def test_malformed_pin_exits_2(self, tmp_path):
        bad = tmp_path / "bad"
        bad.mkdir()
        (bad / "toolchain.json").write_text("{not json")
        result = self.run(fake_klt(tmp_path), bad)
        assert result.returncode == 2 and "is not valid JSON" in result.stderr

    def test_drift_and_empty_pin_exit_3(self, tmp_path):
        result = self.run(fake_klt(tmp_path, commit=OTHER_COMMIT), ROOT / "layout")
        assert result.returncode == 3 and "layout toolchain drift" in result.stderr
        empty = tmp_path / "empty"
        empty.mkdir()
        result = self.run(fake_klt(tmp_path), empty)
        assert result.returncode == 3 and "pins nothing" in result.stderr

    def test_live_host_klt_conforms_or_reports_exactly_why(self):
        """With a real ``klt`` on PATH the committed pin is what is checked."""
        if shutil.which("klt") is None:
            pytest.skip("klt is not on PATH")
        result = subprocess.run([sys.executable, str(ROOT / "layout" / "toolchain_pin.py"), "--json"],
                                capture_output=True, text=True, check=False)
        report = json.loads(result.stdout)
        assert result.returncode in (0, 1, 3)
        if result.returncode == 0:
            assert report["conforms"] is True
        else:
            assert report["conforms"] is False
            assert report["missing_commands"] or report["drift"]
