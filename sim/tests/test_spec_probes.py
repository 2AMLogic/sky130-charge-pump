"""Keep the proposed sizing evidence attached to its runnable testbenches."""
import json
import re
import runpy
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

import pytest

PROBES = Path(__file__).resolve().parents[1] / "probes" / "spec-0001"
SIZING = runpy.run_path(PROBES / "sizing.py")
NEW_REPORTS = (
    ("screen-binned-tt", "pass"),
    ("screen-binned-hot", "pass"),
    ("screen-binned-cold", "pass"),
    ("gate-cap-binned", "pass"),
    ("threshold-binned", "pass"),
    ("well-delivery-n0", "fail"),
    ("well-delivery-highline", "fail"),
    ("well-delivery-cold", "pass"),
    ("well-precharge", "pass"),
)


def read_json(path):
    return json.loads(path.read_text())


def test_generator_reproduces_shipped_decks_and_requests(tmp_path):
    generator = tmp_path / "gen.py"
    shutil.copyfile(PROBES / generator.name, generator)
    subprocess.run([sys.executable, str(generator)], check=True)
    for artifact in (*tmp_path.glob("*.spice"), *tmp_path.glob("*.request.json")):
        assert artifact.read_bytes() == (PROBES / artifact.name).read_bytes(), artifact.name
    # The old single-corner screen and precharge requests were specialized by hand.
    manual_requests = {"screen-n0", "screen-s1", "screen-s2", "precharge-well-op-n0"}
    expected = {path.name.removesuffix(".request.json") for path in PROBES.glob("*.request.json")}
    generated = {path.name.removesuffix(".request.json") for path in tmp_path.glob("*.request.json")}
    assert generated == expected - manual_requests


@pytest.mark.parametrize("name, expected_status", NEW_REPORTS)
def test_evidence_is_bound_to_checked_models(name, expected_status):
    report = read_json(PROBES / "reports" / f"{name}.json")
    request = read_json(PROBES / f"{name}.request.json")
    deck = PROBES / request["netlist"]
    assert report["netlist"]["path"].endswith(f"/{deck.name}")
    assert report["environment"]["netlist_sha256"] == sha256(deck.read_bytes()).hexdigest()
    assert report["environment"]["ngspice_init"]["lines"] == request["options"]["ngspice_init"]
    assert "set ng_nomodcheck" not in request["options"]["ngspice_init"]
    assert report["status"] == expected_status
    assert not report.get("diagnostics")
    assert all(not corner["diagnostics"] for corner in report["corners"])


def test_auxiliary_well_nominal_probe_passes_polarity_but_misses_gross_current():
    report = read_json(PROBES / "reports" / "well-delivery-n0.json")
    fixed, raised = report["corners"]
    for corner, expected_feed in ((fixed, "vwb=5"), (raised, "vwb=5.45")):
        assert corner["corner_id"].split(":")[-1] == expected_feed
        values = {entry["name"]: entry["value"] for entry in corner["measurements"]}
        assert values["q_period_c"] == pytest.approx(values["q_prev_period_c"], rel=1e-5, abs=0)
        assert values["q_period_c"] * 24e6 < 0.010380
        assert values["pk_n_anode_minus_body_v"] < 0
    assert [entry["name"] for entry in fixed["measurements"] if entry["status"] == "fail"] == [
        "pk_p_anode_minus_well_v",
    ]
    assert raised["status"] == "pass"


def test_full_drive_first_packet_accounts_for_the_freely_moving_output():
    charge_c, step_v = SIZING["first_packet"](500e-12, 1.1e-9, 15.05, 1.6, 0.5 / 24e6)
    assert charge_c == pytest.approx(540.2e-12, abs=0.05e-12)
    assert step_v == pytest.approx(0.4911, abs=0.00005)
    assert step_v > 5.20 - 4.80


@pytest.mark.parametrize(
    "bottom_ratio,top_ratio,delivered_ma,required_rail_v,clock_floor_mhz",
    [(0, 0, 10.129, 2.9328, 19.939), (0.02, 0.01, 9.767, 2.9576, 21.764)],
)
def test_stacked_dropout_is_sized_at_the_spec_peak(
    bottom_ratio, top_ratio, delivered_ma, required_rail_v, clock_floor_mhz
):
    spec = PROBES.parents[2] / "spec" / "target-spec.md"
    soa5 = next(row for row in spec.read_text().splitlines() if row.startswith("| SOA.5 |"))
    ceiling = re.fullmatch(r"≤ (\d+\.\d+) V", soa5.split("|")[3].strip())
    assert ceiling and SIZING["OUTPUT_PEAK_V"] == float(ceiling[1])

    result = SIZING["stacked_low_line"](bottom_ratio, top_ratio)
    assert result["drive_limit_v"] == pytest.approx(0.690)
    assert result["rail_limit_v"] == pytest.approx(2.920)
    assert result["required_a"] * 1e3 == pytest.approx(10.318, abs=0.0005)
    assert result["delivered_a"] * 1e3 == pytest.approx(delivered_ma, abs=0.0005)
    assert result["required_rail_v"] == pytest.approx(required_rail_v, abs=0.00005)
    assert result["clock_floor_hz"] / 1e6 == pytest.approx(clock_floor_mhz, abs=0.0005)
    assert result["required_a"] > result["delivered_a"]
    assert result["required_rail_v"] > result["rail_limit_v"]
