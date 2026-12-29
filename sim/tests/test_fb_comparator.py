"""The three feedback-comparator benches must stay one circuit and one check.

The ramp-rate control and the planted-fault control are only controls while
they differ from the clean bench in exactly the thing they name.
"""

import importlib.util
import json
import shutil
from pathlib import Path

import pytest

SIM = Path(__file__).resolve().parent.parent
CLEAN, SLOW, FAULT = "fb-comparator", "fb-comparator-slow", "fb-comparator-fault"


def _netlist(slug):
    return (SIM / slug / "testbench" / "netlist.spice").read_bytes()


def _manifest(slug):
    return json.loads((SIM / slug / "testbench" / "tb.json").read_text())


def test_controls_share_the_clean_netlist():
    assert _netlist(SLOW) == _netlist(CLEAN)
    assert _netlist(FAULT) == _netlist(CLEAN)


def test_fault_changes_only_the_divider_ratio_parameter():
    clean, fault = _manifest(CLEAN), _manifest(FAULT)
    assert (clean["params"]["kbot"], fault["params"]["kbot"]) == ("1", "1.12")
    assert {**clean["params"], "kbot": None} == {**fault["params"], "kbot": None}
    for key in ("checks", "measure", "analyses", "corners", "temperatures_c"):
        assert fault[key] == clean[key], key


def test_slow_control_keeps_the_limits():
    clean, slow = _manifest(CLEAN), _manifest(SLOW)
    assert slow["checks"] == clean["checks"]
    assert (clean["params"]["tramp"], slow["params"]["tramp"]) == ("300u", "1200u")


SETTLE, HALF = "fb-comparator-settle", "fb-comparator-settle-half"


def _reducer():
    spec = importlib.util.spec_from_file_location("fb_reduce", SIM / CLEAN / "reduce.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _copy(tmp_path, reducer, slug=CLEAN):
    """A scratch ``sim/`` holding one bench, with the reducer pointed at it."""
    shutil.copytree(SIM / slug, tmp_path / slug)
    reducer.SIM = tmp_path
    return tmp_path / slug


def test_settle_benches_share_the_circuit_and_differ_only_in_timestep():
    def circuit(slug):
        text = _netlist(slug).decode()
        return text[:text.index("* VOUT stimulus")], text[text.index("* ---- ideal element"):]

    assert circuit(SETTLE) == circuit(CLEAN)
    assert _netlist(HALF) == _netlist(SETTLE)
    settle, half = _manifest(SETTLE), _manifest(HALF)
    assert (settle["analyses"], half["analyses"]) == (["tran 1n 80u 0 1n"], ["tran 0.5n 80u 0 0.5n"])
    for key in ("measure", "checks", "params", "corners", "temperatures_c"):
        assert settle[key] == half[key], key


def test_committed_evidence_replays_into_results():
    assert _reducer().render() == (SIM / CLEAN / "RESULTS.md").read_text()


def test_a_duplicate_hiding_a_missing_corner_is_refused(tmp_path):
    reducer = _reducer()
    bench = _copy(tmp_path, reducer)
    (path,) = (bench / "corners").rglob("report.json")
    data = json.loads(path.read_text())
    data["corners"][1] = data["corners"][0]
    path.write_text(json.dumps(data))
    with pytest.raises(SystemExit, match="have no result.*more than one result"):
        reducer.latest(CLEAN)


def test_a_manifest_edited_after_the_record_is_refused(tmp_path):
    reducer = _reducer()
    manifest = _copy(tmp_path, reducer) / "testbench" / "tb.json"
    manifest.write_text(manifest.read_text().replace('"kbot": "1"', '"kbot": "1.12"'))
    with pytest.raises(SystemExit, match="tb.json changed"):
        reducer.latest(CLEAN)
