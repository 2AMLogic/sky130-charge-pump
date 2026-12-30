"""The three feedback-comparator benches must stay one circuit and one check.

The ramp-rate control and the planted-fault control are only controls while
they differ from the clean bench in exactly the thing they name.
"""

import importlib.util
import json
import shutil
import subprocess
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
    assert settle["options"] == ["method=gear"]
    for key in ("options", "measure", "checks", "params", "corners", "temperatures_c"):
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


@pytest.mark.parametrize("slug", [SETTLE, HALF])
def test_a_netlist_edited_after_a_historical_record_is_refused(tmp_path, slug):
    reducer = _reducer()
    netlist = _copy(tmp_path, reducer, slug) / "testbench" / "netlist.spice"
    netlist.write_bytes(netlist.read_bytes() + b"* edited\n")
    with pytest.raises(SystemExit, match="netlist.spice changed"):
        reducer.latest(slug, historical=reducer.TRAPEZOIDAL_RECORDS[slug])


@pytest.mark.parametrize("corner_check", ["rise_prior_high", "fall_prior_low"])
def test_a_transition_from_the_wrong_side_is_counted(tmp_path, corner_check):
    reducer = _reducer()
    bench = _copy(tmp_path, reducer)
    (path,) = (bench / "corners").rglob("report.json")
    data = json.loads(path.read_text())
    wrong = {"rise_prior_high": 0.0, "fall_prior_low": 105.0}[corner_check]
    (hit,) = [m for m in data["corners"][0]["measurements"] if m["name"].endswith(corner_check)]
    hit["value"] = wrong
    path.write_text(json.dumps(data))
    _, results, _, checks = reducer.latest(CLEAN)
    failed = reducer.invalid(checks, results, reducer.TRANSITION)
    assert list(failed.values()) == [[corner_check]]


@pytest.mark.parametrize(("failed_check", "value", "withheld"), [
    ("en_before_rise_step", 4.47e-5, {
        "Delay, VOUT rising (ns)", "VIN current, static on (uA)", "Divider current, on (uA)",
        "VREF magnitude bound, static on (fA)", "VIN current, peak (uA)", "VREF current, peak (uA)",
    }),
    ("en_before_fall_step", 1.0, {
        "Delay, VOUT falling (ns)", "VIN current, static off (uA)", "Divider current, off (uA)",
        "VREF magnitude bound, static off (fA)", "VIN current, peak (uA)", "VREF current, peak (uA)",
    }),
    ("delay_fall", 1.0, {
        "Delay, VOUT falling (ns)", "VIN current, peak (uA)", "VREF current, peak (uA)",
    }),
])
def test_settle_table_withholds_currents_for_invalid_states_and_transitions(
        monkeypatch, failed_check, value, withheld):
    reducer = _reducer()
    manifest = _manifest(SETTLE)
    nominal = dict.fromkeys(manifest["measure"], 0.0)
    nominal.update(en_before_rise_step=1.0, delay_rise=3e-7, delay_fall=3e-7)
    corner = "tt_27c_3.30v"
    monkeypatch.setattr(reducer, "latest_id", lambda slug: "20270101-000000-future")
    for bad_slug in (SETTLE, HALF):
        def read(slug, *, historical=None):
            assert historical is None
            measurements = {**nominal, failed_check: value} if slug == bad_slug else nominal
            return "record", {corner: measurements}, {}, manifest["checks"]

        monkeypatch.setattr(reducer, "latest", read)
        lines, _ = reducer.delay_and_currents()
        assert {line.split("|")[1].strip() for line in lines
                if "| **not shown** |" in line} == withheld
        assert any(f"`{bad_slug}`: {failed_check} failed at 1 of 1 corners." in line for line in lines)


def test_settle_table_waits_for_both_gear_records(monkeypatch):
    reducer = _reducer()
    monkeypatch.setattr(reducer, "latest_id", lambda slug: "20270101-000000-future"
                        if slug == SETTLE else reducer.TRAPEZOIDAL_RECORDS[HALF])
    lines, _ = reducer.delay_and_currents()
    assert any(line.startswith("Historical trapezoidal records:") for line in lines)
    assert all("20270101-000000-future" not in line for line in lines)


def test_vref_upper_bound_uses_both_timesteps_and_signed_means():
    coarse = {"coarse_worst": {"ivref_on": -0.4e-15, "ivref_on_ripple": 0.8e-15}}
    fine = {"fine_worst": {"ivref_on": 0.3e-15, "ivref_on_ripple": 0.2e-15}}
    assert _reducer().vref_bound("ivref_on", coarse, fine) == (2, "coarse_worst")


@pytest.mark.skipif(shutil.which("ngspice") is None, reason="needs ngspice")
def test_settling_ripple_sees_an_alternating_current(tmp_path):
    expr = _manifest(SETTLE)["measure"]["ivref_on_ripple"]
    deck = tmp_path / "ripple.spice"
    deck.write_text(
        "ripple\nv1 a 0 pulse(-60n 60n 0 1n 1n 1u 2u)\nvvref a b 0\nr1 b 0 1g\n"
        ".control\ntran 0.1u 40u\n"
        f"let m = {expr.replace('i(vvref)', 'v(a)')}\nprint m\n.endc\n.end\n")
    out = subprocess.run(["ngspice", "-b", str(deck)], capture_output=True, text=True).stdout
    (line,) = [row for row in out.splitlines() if row.startswith("m = ")]
    assert float(line.split("=")[1]) == pytest.approx(120e-9, rel=0.01)


@pytest.mark.skipif(shutil.which("ngspice") is None, reason="needs ngspice")
def test_static_reference_current_uses_signed_time_average(tmp_path):
    expr = _manifest(SETTLE)["measure"]["ivref_on"].replace("-i(vvref)", "v(a)")
    deck = tmp_path / "average.spice"
    deck.write_text(
        "average\nv1 a 0 pulse(-45n 75n 0 1n 1n 199n 1u)\nr1 a 0 1k\n"
        ".control\ntran 0.1u 20u\n"
        f"let m = {expr}\nprint m\nquit\n.endc\n.end\n")
    out = subprocess.run(["ngspice", "-b", str(deck)], check=True, capture_output=True, text=True).stdout
    (line,) = [row for row in out.splitlines() if row.startswith("m = ")]
    # The positive level occupies 20% of each period despite the variable steps.
    assert float(line.split("=")[1]) == pytest.approx(-21e-9, abs=0.5e-9)
