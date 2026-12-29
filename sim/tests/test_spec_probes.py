"""Keep the proposed sizing evidence attached to its runnable testbenches."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest


PROBES = Path(__file__).resolve().parents[1] / "probes" / "spec-0001"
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
