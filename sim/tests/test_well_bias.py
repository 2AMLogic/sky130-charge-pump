"""Hermetic checks of the well-bias bench (issue #34): no PDK, no simulator."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

SIM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SIM))
sys.path.insert(0, str(SIM / "well-bias"))

import gen  # noqa: E402
import report  # noqa: E402
from harness import charge_pump, soa  # noqa: E402
from harness.testbench import load  # noqa: E402


def test_committed_testbenches_match_the_generator():
    for path, text in gen.outputs().items():
        assert path.read_text() == text, f"{path}: rerun sim/well-bias/gen.py"


@pytest.mark.parametrize("scenario", list(gen.SCENARIOS))
def test_every_candidate_serves_the_same_pfets_and_is_soa_rated(scenario):
    tb = load(SIM / f"well-{scenario}")
    pairs = charge_pump.soa_testbench(tb)
    mos = pairs.inventory.mos
    for k in gen.candidates(scenario):
        served = [mos[f"{name}_{k}"] for name in ("xsw1", "xsw2", "xpre")]
        assert all(d.model == soa.PMOS_5V and d.nets[3] == f"b_{k}" for d in served)
    assert all(d.model in soa.THICK_OXIDE_MOS for d in mos.values())


@pytest.mark.parametrize("scenario", list(gen.SCENARIOS))
def test_nothing_but_devices_and_ammeters_touches_a_well(scenario):
    """No ideal or behavioural source supplies or steers a well: the only
    V/B cards on a well node are the 0 V ammeters."""
    for line in gen.fragment(scenario).splitlines():
        fields = line.split()
        if not fields or fields[0][0] not in "vbeifgh":
            continue
        nodes = fields[1:3]
        if any(n.startswith(("w_", "b_")) for n in nodes):
            assert fields[0][0] == "v" and fields[3:] == ["0"], line


@pytest.mark.parametrize("scenario", [s for s in gen.SCENARIOS if "pump" in gen.candidates(s)])
def test_pump_node_names_do_not_collide_with_the_body_node(scenario):
    mos = charge_pump.soa_testbench(load(SIM / f"well-{scenario}")).inventory.mos
    on_body = {name for name, d in mos.items() if "b_pump" in d.nets}
    assert on_body == {"xsw1_pump", "xsw2_pump", "xpre_pump"}


@pytest.mark.parametrize("replace_process,problem", [
    (False, "ngspice exit 1"),
    (True, r"9 requested point\(s\) have no result; 9 result identity\(ies\) were never requested"),
])
def test_report_rejects_unusable_p45_evidence(tmp_path, monkeypatch, replace_process, problem):
    record = "20261229-212137-2eb8842"
    experiment = SIM / "well-restart"
    report_path = Path("corners") / record / "report.json"
    evidence = json.loads((experiment / report_path).read_text())
    if replace_process:
        for corner in evidence["corners"]:
            if corner["process"] == "sf":
                corner["process"] = "ss_ll"
    else:
        evidence["corners"][0].update(status="error", engine_exit_code=1)

    copied_experiment = tmp_path / experiment.name
    for path in (Path("netlist-snapshots") / f"{record}.spice", Path("records") / f"{record}.md"):
        (copied_experiment / path).parent.mkdir(parents=True, exist_ok=True)
        (copied_experiment / path).write_bytes((experiment / path).read_bytes())
    (copied_experiment / report_path).parent.mkdir(parents=True)
    (copied_experiment / report_path).write_text(json.dumps(evidence))
    output = tmp_path / "results"
    monkeypatch.setattr(report, "SIM", tmp_path)
    monkeypatch.setattr(report, "RESULTS", output)

    with pytest.raises(SystemExit, match=problem):
        report.main()
    assert not output.exists()


@pytest.mark.parametrize("scenario,record,failures", [
    ("startup", "20261229-202408-07effcc",
     {"xsw1_pump": 38, "xpc2_pump": 45, "xcl0_pump": 45, "xcl1_pump": 15, "xrn0_pump": 0}),
    ("collapse", "20261229-201800-07effcc",
     {"xsw1_pump": 45, "xpc2_pump": 45, "xcl0_pump": 45, "xcl1_pump": 15, "xrn0_pump": 0}),
])
def test_recorded_soa6_failures_with_ideal_auxiliary_flying_capacitors(scenario, record, failures):
    snapshot = SIM / f"well-{scenario}" / "netlist-snapshots" / f"{record}.spice"
    netlist = snapshot.read_text()
    capacitors = [line.split() for line in netlist.splitlines() if line.startswith("c")]
    assert ["cpu1_pump", "p1_pump", "db_pump", "1p"] in capacitors
    assert ["cpu2_pump", "p2_pump", "dc_pump", "1p"] in capacitors
    flying_nodes = {"p1_pump", "db_pump", "p2_pump", "dc_pump"}
    for _, a, b, *_ in capacitors:
        if "0" in (a, b):
            assert flying_nodes.isdisjoint((a, b))

    assert failures.keys() <= soa.inventory(netlist).mos.keys()
    _, rows = report.load_scenario(scenario, record)
    for device, failed in failures.items():
        found = [row for row in rows if row.startswith(f"| {device} |")]
        if failed:
            assert found and found[0].startswith(f"| {device} | {failed}/45 |"), device
        else:
            assert not found, device


def test_body_reverse_excludes_the_well_to_substrate_voltage():
    """``tied`` at start-up: the well stands above 5 V while no MOS body pair does."""
    corners, _ = report.load_scenario("startup", "20261229-202408-07effcc")
    reverse, corner = report.worst(corners, "tied", "body_reverse_max")
    assert (reverse, corner) == (pytest.approx(2.085723, abs=1e-5), "ff_-40c_2.97v")
    assert report.worst(corners, "tied", "well_max")[0] == pytest.approx(5.055, abs=1e-3)


@pytest.mark.parametrize("well_max,body_reverse_max", [(5.51, 0), (0, 5.51)])
def test_well_pass_requires_both_the_well_and_the_body_bound(well_max, body_reverse_max):
    values = {"junction_worst": 0, "well_max": well_max, "body_reverse_max": body_reverse_max,
              "sel_vgs": 0, "sel_vgd": 0, "sel_vds": 0, "served_vgs_vgd_max": 0, "served_vds_max": 0}
    assert not report.bounds(values)["well"]


def test_restart_only_report_leaves_pump_untested(tmp_path, monkeypatch):
    (tmp_path / "well-restart").symlink_to(SIM / "well-restart", target_is_directory=True)
    monkeypatch.setattr(report, "SIM", tmp_path)
    monkeypatch.setattr(report, "RESULTS", tmp_path / "results")
    report.main()

    summary = (report.RESULTS / "summary.md").read_text()
    restart, verdict = summary.split("## Verdict")
    assert "**Not simulated in this scenario: pump.**" in restart
    assert "| pump |" not in restart
    assert "| candidate-well junction pass |" in restart
    assert "| candidate-well junctions <= 0 V |" in verdict
    assert "SOA.6 passes for every MOSFET at all 45 corners." in restart
    assert ",pump," not in (report.RESULTS / "restart.csv").read_text()
    assert f"| pump | {gen.CANDIDATES['pump']} | untested | untested | untested |" in verdict
    assert f"| hold | {gen.CANDIDATES['hold']} | **fail** | pass | pass |" in verdict
    assert "**No selector tried meets both well-bias limits.**" in verdict
    assert "Meets both well-bias limits: pump" not in verdict


@pytest.mark.parametrize("metric", ["served_vgs_vgd_max", "served_vds_max"])
def test_soa1_includes_served_devices(metric):
    values = {"junction_worst": 0, "well_max": 0, "body_reverse_max": 0, "sel_vgs": 0,
              "sel_vgd": 0, "sel_vds": 0, "served_vgs_vgd_max": 5.5, "served_vds_max": 10.5}
    assert report.bounds(values)["soa1"]
    values[metric] += 0.01
    assert not report.bounds(values)["soa1"]


def test_stated_job_bound_reaches_the_batch_request():
    from harness import batch

    tb = load(SIM / "well-steady")
    args = dict(variant="sky130A", model_lib_rel="x.spice")
    assert "job_timeout_s" not in batch.build_request(tb, charge_pump.SKY130_45_GRID, **args)["batch"]
    request = batch.build_request(tb, charge_pump.SKY130_45_GRID, job_timeout_s=3000, **args)
    assert request["batch"]["job_timeout_s"] == 3000
