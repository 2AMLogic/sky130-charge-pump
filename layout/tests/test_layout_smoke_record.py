"""The committed layout smoke record, read without ``klt``.

``layout/smoke/run_smoke.py`` produces an evidence bundle under
``layout/smoke/reports/<record-id>/``. These tests read that bundle as a
reviewer would: the verdicts it claims are the ones its raw reports support,
the digests match the files beside them, the build is the pinned one, and
the record carries no host path. They also unit-test the runner's own
helpers (reference corruption, device parsing) so a future record cannot be
assembled from pieces that do not mean what their names say.
"""

import hashlib
import json
import re
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest

import run_smoke
import toolchain_pin

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "layout" / "smoke" / "reports"
RECORD_DIR = REPORTS / (REPORTS / "LATEST").read_text().strip()
RECORD = json.loads((RECORD_DIR / "record.json").read_text())

GATED = {v["name"]: v for v in RECORD["verdicts"] if v["gated"]}
MODEL = "sky130_fd_pr__(?:nfet_g5v0d10v5|pfet_g5v0d10v5|cap_mim_m3_1)"


HISTORICAL_ID = "20261220-094615-213e27f1"


def report(name: str) -> dict:
    return json.loads((RECORD_DIR / RECORD["reports"][name]).read_text())


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class TestRecord:
    def test_passes_every_gated_verdict_and_is_complete(self):
        assert RECORD["kind"] == "layout-smoke-device-recognition"
        assert RECORD["status"] == "pass"
        assert all(v["status"] == "pass" for v in GATED.values())
        assert not (RECORD_DIR / "INCOMPLETE").exists()
        assert set(GATED) == {
            "pdk_version", "gen", "compose", "drc_curated", "extract_devices", "lvs_match",
            "lvs_wrong-flavour", "lvs_broken-topology", "lvs_missing-device", "no_host_paths",
        }

    def test_was_taken_on_the_pinned_build_and_pdk(self):
        pins = toolchain_pin.load_pins()
        klt = RECORD["provenance"]["klt"]
        assert klt["git_commit"] == pins["klt_last_verified_commit"]
        assert klt["dirty"] is False
        assert toolchain_pin.version_tuple(klt["klayout_version"]) >= toolchain_pin.version_tuple(
            toolchain_pin.floor_version(pins["klayout_package_min"], "pins"))
        assert RECORD["record_id"].endswith(klt["git_commit"][:8])
        assert set(pins["klt_required_commands"]) <= set(klt["commands"])
        sim_pins = json.loads((ROOT / "sim" / "toolchain.json").read_text())
        assert RECORD["provenance"]["pdk"]["version"] == sim_pins["pdk_version"]

    def test_recorded_inputs_hash_to_their_digests(self):
        inputs = RECORD["inputs"]
        assert "smoke_devices.gds" in inputs and "reference.spice" in inputs
        for name, meta in inputs.items():
            assert sha256(RECORD_DIR / name) == meta["sha256"], name
            assert (RECORD_DIR / name).stat().st_size == meta["bytes"], name

    def test_carries_no_absolute_host_path(self):
        for path in RECORD_DIR.rglob("*"):
            if path.is_file() and path.suffix in (".json", ".spice", ".md"):
                text = path.read_text()
                assert "/home/" not in text and str(RECORD_DIR) not in text, path.name

    def test_every_report_the_record_names_is_in_the_bundle(self):
        for name, filename in RECORD["reports"].items():
            assert filename == f"{name}.json" and (RECORD_DIR / filename).is_file(), name
        for stem in ("lvs", "lvs.wrong-flavour", "lvs.broken-topology", "lvs.missing-device",
                     "lvs.wrong-flavour-unchecked"):
            assert stem in RECORD["reports"] and (RECORD_DIR / f"{stem}.request.json").is_file()


class TestExtraction:
    def test_names_exactly_the_three_devices_this_block_uses(self):
        extract = report("extract")
        assert extract["status"] == "extracted" and extract["device_count"] == 3
        devices = RECORD["extracted_devices"]
        assert {d["model"] for d in devices} == {
            "sky130_fd_pr__nfet_g5v0d10v5", "sky130_fd_pr__pfet_g5v0d10v5", "sky130_fd_pr__cap_mim_m3_1"}
        by_model = {d["model"]: d for d in devices}
        assert by_model["sky130_fd_pr__nfet_g5v0d10v5"]["nets"] == ["ND", "NG", "NS", "NB"]
        assert by_model["sky130_fd_pr__pfet_g5v0d10v5"]["nets"] == ["PD", "PG", "PS", "PB"]
        assert by_model["sky130_fd_pr__cap_mim_m3_1"]["nets"] == ["CB", "CT"]
        netlist = (RECORD_DIR / "smoke_devices.spice").read_text()
        found = run_smoke.parse_devices(netlist)
        assert {d[0] for d in found.values()} == set(by_model)
        assert "X$3 CB CT sky130_fd_pr__cap_mim_m3_1" in netlist

    def test_no_device_is_left_unrated_or_unbiased(self):
        extract = report("extract")
        assert extract["unbiased_pmos_body_nets"] == []
        assert extract["unsupported_devices"] == []
        assert extract["provenance"]["deck"]["content_hash"] == RECORD["provenance"]["deck"]["content_hash"]


class TestLvs:
    def test_the_match_counts_every_device_and_pin(self):
        match = report("lvs")
        assert match["status"] == "match"
        assert match["counts"]["devices"] == {"layout": 3, "reference": 3, "matched": 3}
        assert match["counts"]["pins"] == {"layout": 10, "reference": 10, "matched": 10}
        assert not [m for m in match["mismatches"] if m["severity"] == "error"]
        assert match["provenance"]["klt_git_commit"] == RECORD["provenance"]["klt"]["git_commit"]

    @pytest.mark.parametrize("stem", ["lvs.wrong-flavour", "lvs.broken-topology", "lvs.missing-device"])
    def test_each_planted_corruption_mismatches(self, stem):
        result = report(stem)
        assert result["status"] == "mismatch"
        assert result["error_count"] >= 1
        assert result["counts"]["devices"]["matched"] < 3

    def test_the_wrong_flavour_control_fails_on_the_flavour_itself(self):
        result = report("lvs.wrong-flavour")
        classes = [m for m in result["mismatches"] if m["category"] == "device.class"]
        assert classes and all("nfet__hvi" in m["description"] for m in classes)
        assert "NFET" in classes[0]["description"]

    def test_compare_mos_flavour_is_load_bearing(self):
        unchecked = report("lvs.wrong-flavour-unchecked")
        with_flag = report("lvs.wrong-flavour")
        assert unchecked["status"] == "match" and with_flag["status"] == "mismatch"
        assert RECORD["flavour_flag"] == {
            "status_without_compare_mos_flavour": "match", "status_with_compare_mos_flavour": "mismatch"}
        for stem in ("lvs", "lvs.wrong-flavour", "lvs.broken-topology", "lvs.missing-device"):
            request = json.loads((RECORD_DIR / f"{stem}.request.json").read_text())
            assert request["options"]["compare_mos_flavour"] is True
            assert request["options"]["anchor_top_level_pins"] is True
            assert request["reference"]["form"] == "subckt-call" and request["reference"]["deck"] == "sky130"
        request = json.loads((RECORD_DIR / "lvs.wrong-flavour-unchecked.request.json").read_text())
        assert "compare_mos_flavour" not in request["options"]

    def test_reports_hash_the_committed_stream_and_references(self):
        for stem, reference in (("lvs", "reference.spice"), ("lvs.wrong-flavour", "reference.wrong-flavour.spice"),
                                ("lvs.broken-topology", "reference.broken-topology.spice"),
                                ("lvs.missing-device", "reference.missing-device.spice")):
            env = report(stem)["environment"]
            assert env["layout_sha256"] == sha256(RECORD_DIR / "smoke_devices.gds"), stem
            assert env["reference_sha256"] == sha256(RECORD_DIR / reference), stem


class TestDrc:
    def test_curated_deck_is_partial_and_its_coverage_is_recorded(self):
        drc = report("drc")
        assert drc["status"] == "clean_partial" and drc["violation_count"] == 0
        assert drc["provenance"]["deck"] == {
            "name": "sky130", "content_hash": RECORD["provenance"]["deck"]["content_hash"],
            "released": True}
        assert run_smoke.drc_problems(drc) == []
        coverage = RECORD["curated_drc_coverage"]
        assert coverage["status"] == "clean_partial" and coverage["violation_count"] == 0
        for key in ("known", "nothing_checked", "skipped", "unknown", "unchecked_rules"):
            assert coverage[key] == drc["coverage"][key], key
        assert coverage["checked"] == sorted(drc["coverage"]["checked"])
        assert {entry["id"] for entry in coverage["skipped"]} == set(run_smoke.DISCLOSED_UNCHECKED)
        assert "nwell.enclosed.hvi.1" in coverage["checked"] and "capm.space.1" in coverage["checked"]
        assert any("hvi" in w["description"] for w in coverage["voltage_domain_warnings"])

    def test_the_rules_this_blocks_devices_need_are_the_unmodeled_ones(self):
        deck = RECORD["provenance"]["deck"]
        info = report("deck-info")["decks"][0]
        assert deck["enforced_rule_count"] == info["enforced_rule_count"]
        assert deck["unmodeled_rule_count"] == len(info["unmodeled_rules"])
        assert deck["content_hash"] == info["content_hash"]
        unmodeled = set(info["unmodeled_rules"])
        for family in ("hv", "hvi", "hvdifftap", "hvpoly", "hvtp", "hvtr", "capm", "cap2m"):
            assert deck["unmodeled_for_these_devices"][family]
            assert set(deck["unmodeled_for_these_devices"][family]) <= unmodeled
        assert {"capm.6", "capm.7", "capm.8", "capm.10", "capm.11"} <= unmodeled

    def test_pdk_native_decks_are_recorded_with_their_limits(self):
        native = RECORD["native_drc"]
        default, mr = native["default"], native["mr-feol"]
        for run in (default, mr):
            assert run["status"] == "coverage_unknown" and run["exit_code"] == 4
            assert run["deck_sha256"] and run["violation_count"] == 0
        assert default["has_capm_rules"] is False and default["has_hvi_rules"] is False
        assert mr["has_capm_rules"] is True and mr["has_hvi_rules"] is True
        assert mr["rule_category_count"] > default["rule_category_count"]
        assert mr["deck"].endswith("sky130A_mr.drc") and default["deck"].endswith("sky130A.lydrc")
        assert default["deck_sha256"] != mr["deck_sha256"]

    def test_the_deck_hash_is_the_one_klt_resolves_for_sky130(self):
        assert re.fullmatch(r"sha256:[0-9a-f]{64}", RECORD["provenance"]["deck"]["content_hash"])


class TestFindings:
    def test_says_what_was_found_including_the_limits_of_the_partial_verdict(self):
        findings = (RECORD_DIR / "findings.md").read_text()
        for needle in ("Status: **PASS**", "sky130_fd_pr__nfet_g5v0d10v5", "sky130_fd_pr__pfet_g5v0d10v5",
                       "sky130_fd_pr__cap_mim_m3_1", "not a DRC sign-off of these devices",
                       "does **not** establish that the thick-oxide devices or the MiM capacitor meet their own design rules",
                       run_smoke.TOOL_GAP_ISSUE, "FEOL = false", "coverage_unknown",
                       "compare_mos_flavour` is what makes `klt lvs` refuse", "not compared",
                       "not the charge pump's layout", "A `clean_partial` verdict",
                       "No DRC sign-off for this block's devices exists",
                       f"It supersedes `{HISTORICAL_ID}`", *run_smoke.DISCLOSED_UNCHECKED):
            assert needle in findings, needle
        assert RECORD["supersedes"]["record_id"] == HISTORICAL_ID
        for verdict in RECORD["verdicts"]:
            assert f"| {verdict['name']} | {verdict['status']} |" in findings


class TestHistoricalRecord:
    """The superseded record, read as taken: independent of ``LATEST`` and the pin."""

    DIR = REPORTS / HISTORICAL_ID
    DECK_HASH = "sha256:4c9f613f8c991fb5bac882b4db0ee4a22cb6b8a6b8c93bc7e7869c2c8ceefc7a"

    def load(self, name):
        return json.loads((self.DIR / f"{name}.json").read_text())

    def test_keeps_its_clean_verdict_on_an_unreleased_deck(self):
        record, drc = self.load("record"), self.load("drc")
        assert record["status"] == "pass" and record["curated_drc_coverage"]["status"] == "clean"
        assert record["provenance"]["klt"]["git_commit"] == "213e27f14aa3cf0a262a84777996603f456c2a48"
        assert drc["status"] == "clean" and drc["violation_count"] == 0
        assert drc["provenance"]["deck"] == {"name": "sky130", "content_hash": self.DECK_HASH, "released": False}

    def test_recorded_inputs_still_hash_to_their_digests(self):
        for name, meta in self.load("record")["inputs"].items():
            assert sha256(self.DIR / name) == meta["sha256"], name


def _partial(drc):
    return drc["coverage"]["skipped"]


#: Mutations of the recorded DRC report that must each fail the gate.
DRC_CONTROLS = {
    "one violation": lambda drc: drc.update(violation_count=1, violations=[{"rule": "met3.width.1"}]),
    "violations status": lambda drc: drc.update(status="violations"),
    "undisclosed family": lambda drc: _partial(drc).append(
        {"id": 'drc.unmodeled_family:["hvtp"]', "reason": "unmodeled_rule_family"}),
    "other skip reason": lambda drc: _partial(drc)[0].update(reason="rule_failed_to_run"),
    "coverage unknown": lambda drc: drc.update(status="coverage_unknown"),
    "coverage not known": lambda drc: drc["coverage"].update(known=False),
    "unexplained partial": lambda drc: drc["coverage"].update(skipped=[]),
    "clean with skips": lambda drc: drc.update(status="clean"),
    "unchecked rules": lambda drc: drc["coverage"].update(unchecked_rules=["met3.width.1"]),
}


@pytest.fixture
def replay(monkeypatch):
    """Drive ``run_smoke.run`` from the recorded reports, optionally mutating DRC."""
    identity = RECORD["provenance"]["klt"]
    state = SimpleNamespace(**identity, as_dict=lambda: identity)
    monkeypatch.setattr(toolchain_pin, "require_pinned", lambda _: (toolchain_pin.load_pins(), state))
    monkeypatch.setattr(run_smoke.shutil, "which", lambda _: None)

    def run(out, mutate=None):
        def klt(command, args, cwd, output):
            if args[:2] == ["pdk", "find"]:
                return 0, RECORD["provenance"]["pdk"], ""
            raw = report(output.stem)
            if output.stem == "drc" and mutate:
                mutate(raw)
            output.write_text(json.dumps(raw))
            streams = {"compose": "smoke_devices.gds", "extract": "smoke_devices.spice",
                       **{f"gen_{block}": f"{cell}.gds" for block, _, cell, _ in run_smoke.BLOCKS}}
            if output.stem in streams:
                shutil.copyfile(RECORD_DIR / streams[output.stem], cwd / streams[output.stem])
            return (3 if raw.get("status") == "mismatch" else 0), raw, ""

        monkeypatch.setattr(run_smoke, "_klt", klt)
        return run_smoke.run(out=out)

    return run


def test_run_gate_passes_the_recorded_partial_verdict(replay, tmp_path):
    code, record = replay(tmp_path / "run")
    assert code == 0, [v for v in record["verdicts"] if v["status"] == "fail"]
    assert "supersedes" not in record


@pytest.mark.parametrize("control", DRC_CONTROLS)
def test_run_gate_fails_each_drc_negative_control(replay, tmp_path, control):
    code, record = replay(tmp_path / "run", DRC_CONTROLS[control])
    assert code == 1 and record["status"] == "fail"
    assert [v["name"] for v in record["verdicts"] if v["status"] == "fail"] == ["drc_curated"]


@pytest.mark.parametrize("control", DRC_CONTROLS)
def test_check_fails_each_drc_negative_control(check_bundle, monkeypatch, control):
    monkeypatch.setattr(run_smoke, "_klt", lambda *args: (0, {}, ""))
    path = check_bundle / "drc.json"
    drc = json.loads(path.read_text())
    DRC_CONTROLS[control](drc)
    path.write_text(json.dumps(drc))
    # The record is made to agree with the report, so only the gate can refuse it.
    coverage = {**RECORD["curated_drc_coverage"], "status": drc["status"],
                "violation_count": drc["violation_count"], "skipped": drc["coverage"]["skipped"]}
    (check_bundle / "record.json").write_text(json.dumps({**RECORD, "curated_drc_coverage": coverage}))
    code, result = run_smoke.check(check_bundle)
    detail = result["verdicts"][-1]["detail"]
    assert code == 1 and "drc: " in detail
    assert run_smoke.drc_problems(drc)[0] in detail


class TestRunnerHelpers:
    def test_the_controls_corrupt_the_reference_in_exactly_the_stated_way(self):
        reference = run_smoke.REFERENCE
        what, flavour = run_smoke.CONTROLS["wrong-flavour"]
        assert "1.8 V" in what
        assert flavour == reference.replace("sky130_fd_pr__nfet_g5v0d10v5", "sky130_fd_pr__nfet_01v8")
        assert flavour != reference
        assert "sky130_fd_pr__nfet_01v8" in flavour and "nfet_g5v0d10v5" not in flavour
        assert "sky130_fd_pr__pfet_g5v0d10v5" in flavour
        _, topology = run_smoke.CONTROLS["broken-topology"]
        assert topology == reference.replace("X3 CB CT ", "X3 CB ND ")
        _, missing = run_smoke.CONTROLS["missing-device"]
        assert "X2 " not in missing and missing.count("\nX") == reference.count("\nX") - 1
        assert set(run_smoke.CONTROLS) == {"wrong-flavour", "broken-topology", "missing-device"}
        assert (RECORD_DIR / "reference.spice").read_text() == reference
        for name, (_, text) in run_smoke.CONTROLS.items():
            assert (RECORD_DIR / f"reference.{name}.spice").read_text() == text

    @pytest.mark.parametrize("name, expected", [
        ("lvs", "reference.spice"), ("lvs.wrong-flavour", "reference.wrong-flavour.spice"),
        ("lvs.broken-topology", "reference.broken-topology.spice"),
        ("lvs.missing-device", "reference.missing-device.spice"),
    ])
    def test_the_committed_requests_are_what_the_runner_writes(self, name, expected):
        assert json.loads((RECORD_DIR / f"{name}.request.json").read_text()) == run_smoke.lvs_request(expected)
        assert json.loads((RECORD_DIR / "compose.request.json").read_text())["pins"] == [
            {"net": net, "block": block_id, "port": port} for block_id, port, net in run_smoke.LABELS]

    def test_parse_devices_reads_fets_and_caps_in_any_order(self):
        netlist = ("* extracted by klt extract --deck sky130\n.SUBCKT smoke_devices CB CT NB ND\n"
                   "X$3 CB CT sky130_fd_pr__cap_mim_m3_1 l=5 w=5\n"
                   "X$1 ND NG NS NB\n+ sky130_fd_pr__nfet_g5v0d10v5 L=0.5 W=1 AS=0.42\n"
                   "x$2 pd pg ps pb sky130_fd_pr__pfet_g5v0d10v5 L=0.5\n"
                   "R1 a b 1k\nC2 a 0 1p\n")
        found = run_smoke.parse_devices(netlist)
        assert found["$3"] == ("sky130_fd_pr__cap_mim_m3_1", ["CB", "CT"])
        assert found["$1"] == ("sky130_fd_pr__nfet_g5v0d10v5", ["ND", "NG", "NS", "NB"])
        assert found["$2"] == ("sky130_fd_pr__pfet_g5v0d10v5", ["pd", "pg", "ps", "pb"])

    def test_the_expected_models_are_this_blocks_devices(self):
        assert set(run_smoke.EXPECTED_MODELS.values()) == {
            "sky130_fd_pr__nfet_g5v0d10v5", "sky130_fd_pr__pfet_g5v0d10v5", "sky130_fd_pr__cap_mim_m3_1"}
        assert all(re.fullmatch(MODEL, m) for m in run_smoke.EXPECTED_MODELS.values())
        assert "01v8" not in "".join(run_smoke.EXPECTED_MODELS)

    def test_error_text_reads_klts_error_envelope(self):
        envelope = json.dumps({"schema_version": 1, "error": {"command": "lvs", "message": "reference netlist not found: x"}})
        assert run_smoke._error_text(envelope) == "reference netlist not found: x"
        assert run_smoke._error_text("  plain warning \n") == "plain warning"
        assert run_smoke._error_text(json.dumps({"schema_version": 1})) == json.dumps({"schema_version": 1})

    def test_verdict_shape(self):
        verdict = run_smoke._verdict("x", False, "why")
        assert verdict == {"name": "x", "status": "fail", "detail": "why", "gated": True}
        assert run_smoke._verdict("y", True, "ok", gated=False)["gated"] is False


@pytest.fixture
def check_bundle(tmp_path, monkeypatch):
    bundle = tmp_path / "record"
    shutil.copytree(RECORD_DIR, bundle)
    state = SimpleNamespace(**RECORD["provenance"]["klt"])
    monkeypatch.setattr(toolchain_pin, "require_pinned", lambda _: ({}, state))
    return bundle


@pytest.mark.parametrize("patch", [
    {"status": "fail", "inputs": {}, "reports": {}},
    {"verdicts": RECORD["verdicts"][1:]},
    {"verdicts": [{**RECORD["verdicts"][0], "status": "fail"}, *RECORD["verdicts"][1:]]},
    {"verdicts": [{**RECORD["verdicts"][0], "gated": False}, *RECORD["verdicts"][1:]]},
    {"inputs": {}},
    {"reports": {}},
], ids=["failed run", "missing gate", "failed gate", "downgraded gate", "empty inputs", "empty reports"])
def test_check_rejects_failed_or_incomplete_record(check_bundle, patch):
    (check_bundle / "record.json").write_text(json.dumps({**RECORD, **patch}))
    code, result = run_smoke.check(check_bundle)
    assert code == 1 and result["verdicts"][-1]["status"] == "fail"


@pytest.mark.parametrize("filename, content", [
    ("INCOMPLETE", "interrupted"), ("extract.json", None), ("smoke_devices.gds", None),
    ("reference.spice", "* changed reference"), ("gen_mim.json", ""),
])
def test_check_rejects_incomplete_artifacts(check_bundle, filename, content):
    artifact = check_bundle / filename
    if content is None:
        artifact.unlink()
    else:
        artifact.write_text(content)
    code, result = run_smoke.check(check_bundle)
    assert code == 1 and result["verdicts"][-1]["status"] == "fail"


@pytest.mark.parametrize("stale_block", [None, "nfet5v"])
def test_complete_bundle_rechecks_block_geometry_drc_and_lvs(check_bundle, monkeypatch, stale_block):
    calls = []
    blocks = {block["source_path"]: block for block in report("compose")["blocks"]}

    def klt(command, args, cwd, output):
        assert cwd == check_bundle
        calls.append(tuple(args))
        if args[0] == "stats":
            block = blocks[args[1]]
            digest = block["source_digest"] if block["id"] != stale_block else "sha256:" + "0" * 64
            return 0, {"top_cell": block["cell_name"], "geometry_digest": digest}, ""
        return 0, {}, ""

    monkeypatch.setattr(run_smoke, "_klt", klt)
    code, result = run_smoke.check(check_bundle)
    failed = [v["name"] for v in result["verdicts"] if v["status"] == "fail"]
    if stale_block:
        assert code == 1 and failed == [f"check_{stale_block}"]
    else:
        assert code == 0 and not failed
    layout = "smoke_devices.gds"
    expected = [(command, "--check", f"{command}.json", layout) for command in ("extract", "drc")]
    for stem in run_smoke.LVS_REPORTS:
        request = json.loads((RECORD_DIR / f"{stem}.request.json").read_text())
        expected.append(("lvs", "--check", f"{stem}.json", "--layout", layout,
                         "--reference", request["reference"]["netlist"]))
    expected += [("stats", stream, "--geometry-digest") for stream in blocks]
    assert sorted(calls) == sorted(expected)


def test_check_rejects_the_writers_generator_failure(tmp_path, monkeypatch):
    identity = RECORD["provenance"]["klt"]
    state = SimpleNamespace(**identity, as_dict=lambda: identity)
    monkeypatch.setattr(toolchain_pin, "require_pinned", lambda _: (toolchain_pin.load_pins(), state))

    def fail_generators(command, args, cwd, output):
        if args[:2] == ["pdk", "find"]:
            return 0, RECORD["provenance"]["pdk"], ""
        assert args[0] == "gen"
        return 1, None, "injected generator failure"

    monkeypatch.setattr(run_smoke, "_klt", fail_generators)
    bundle = tmp_path / "failed"
    code, record = run_smoke.run(out=bundle)
    assert code == 1 and record["status"] == "fail"
    assert not record["inputs"]
    code, checked = run_smoke.check(bundle)
    assert code == 1 and checked["status"] == "fail"


@pytest.mark.parametrize("name, replacement", [
    ("lvs.wrong-flavour", "lvs"), ("lvs.broken-topology", "lvs.missing-device"),
    ("lvs.wrong-flavour-unchecked", "lvs.wrong-flavour"),
    ("gen_pfet5v", "gen_nfet5v"), ("drc", "drc-native-default"),
    ("drc-native-default", "drc-native-mr-feol"),
    ("extract", None), ("compose", None), ("gen_mim", None), ("deck-info", None),
])
def test_check_binds_each_report_to_its_role(check_bundle, monkeypatch, name, replacement):
    # A valid report for a different comparison can pass klt's standalone check.
    monkeypatch.setattr(run_smoke, "_klt", lambda *args: (0, {}, ""))
    path = check_bundle / f"{name}.json"
    if replacement:
        shutil.copyfile(check_bundle / f"{replacement}.json", path)
    else:
        path.write_text(json.dumps({"schema_version": json.loads(path.read_text())["schema_version"]}))
    code, result = run_smoke.check(check_bundle)
    assert code == 1 and result["status"] == "fail"
    assert name in result["verdicts"][-1]["detail"]


@pytest.mark.parametrize("name, field, value", [
    ("lvs", ("status",), "mismatch"),
    ("lvs.wrong-flavour", ("environment", "reference_sha256"), RECORD["inputs"]["reference.spice"]["sha256"]),
    ("lvs.wrong-flavour-unchecked", ("options", "compare_mos_flavour"), True),
    ("extract", ("netlist_sha256",), "0" * 64),
    ("extract", ("device_count",), 0),
    ("compose", ("pins",), []),
    ("gen_nfet5v", ("drc_hints", "voltage_flavor_mark_present"), False),
    ("drc", ("provenance", "input", "content_hash"), "sha256:" + "0" * 64),
])
def test_check_rejects_inconsistent_results_in_the_named_report(check_bundle, monkeypatch, name, field, value):
    monkeypatch.setattr(run_smoke, "_klt", lambda *args: (0, {}, ""))
    path = check_bundle / f"{name}.json"
    raw = json.loads(path.read_text())
    section = raw
    for key in field[:-1]:
        section = section[key]
    section[field[-1]] = value
    path.write_text(json.dumps(raw))
    code, result = run_smoke.check(check_bundle)
    assert code == 1 and name in result["verdicts"][-1]["detail"]
