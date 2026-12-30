"""Hermetic checks of the well-bias bench (issue #34): no PDK, no simulator."""

from __future__ import annotations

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


@pytest.mark.parametrize("model", [soa.NMOS_5V, soa.PMOS_5V])
@pytest.mark.parametrize("diffusions,expected,counts", [
    ([(7.0, 5.75), (4.0, 5.0)], (5.75, 5.75, 7.0), ("0/1", "1/1", "0/1")),
    ([(7.0, 3.0), (3.0, 7.0)], (3.0, 7.0, 7.0), ("0/1", "0/1", "1/1")),
    ([(7.0, 3.0), (3.0, 7.0), (6.0, 6.0)], (3.0, 7.0, 7.0), ("0/1", "0/1", "1/1")),
    ([(5.5, 10.5)], (5.5, 5.5, 10.5), ("1/1", "0/1", "0/1")),
    ([(10.6, 4.0)], (4.0, 4.0, 10.6), ("0/1", "1/1", "0/1")),
    ([(10.6, 5.75)], (5.75, 5.75, 10.6), ("0/1", "1/1", "0/1")),
    ([(10.500001, 5.500001)], (5.500001, 5.500001, 10.500001), ("0/1", "1/1", "0/1")),
], ids=["source-fail", "alternating-peaks", "same-extrema-with-overlap", "at-limits",
        "drain-only-fail", "both-limits-fail", "small-violations"])
def test_soa6_from_simultaneous_voltages(model, diffusions, expected, counts):
    inventory = soa.inventory(f"x1 d g s b {model}\n")
    # Translate reverse biases into simultaneous terminal voltages, reversing
    # polarity at the well of a PMOS. All pair extrema come from this trace.
    body, sign = (0.0, 1.0) if model == soa.NMOS_5V else (11.0, -1.0)
    samples = [{"0": 0.0, "b": body, "d": body + sign * d, "s": body + sign * s,
                "g": body + sign * 5.3} for d, s in diffusions]
    extrema = {}
    for a, b in soa.TerminalPairs.of(inventory).pairs:
        differences = [sample[a] - sample[b] for sample in samples]
        extrema[a, b] = (min(differences), max(differences))

    bias = report.soa6_bounds(inventory, extrema)["x1"]
    assert (bias.source_lower, bias.source_upper, bias.drain_peak) == pytest.approx(expected)
    device, passed, failed, unresolved, source, drain = report.soa6_row("x1", {"corner": bias})
    assert device == "x1"
    assert (passed, failed, unresolved) == counts
    if expected[0] > 5.5:
        low, high = source.removeprefix("1 (").removesuffix(" V, worst at corner)").split("–")
        assert 5.5 < float(low) <= float(high)
        assert float(high) == pytest.approx(expected[0], abs=1e-8)
    else:
        assert source == "—"
    if expected[2] > 10.5:
        peak = float(drain.removeprefix("1 (").removesuffix(" V at corner)"))
        assert peak > 10.5
        assert peak == pytest.approx(expected[2], abs=1e-8)
    else:
        assert drain == "—"


@pytest.mark.parametrize("scenario,record,grades", [
    ("startup", "20261229-202408-07effcc",
     {"xpc2_pump": (45, 0, 0), "xcl0_pump": (30, 15, 0),
      "xsw1_pump": (7, 37, 1), "xsw2_pump": (7, 37, 1)}),
    ("collapse", "20261229-201800-07effcc",
     {"xpc2_pump": (45, 0, 0), "xcl0_pump": (30, 15, 0),
      "xsw1_pump": (0, 45, 0), "xsw2_pump": (0, 37, 8)}),
])
def test_recorded_soa6_attribution(scenario, record, grades):
    rows = report.soa6_table(scenario, record)
    for device, (passed, failed, unresolved) in grades.items():
        prefix = f"| {device} | {passed}/45 | {failed}/45 | {unresolved}/45 |"
        assert any(row.startswith(prefix) for row in rows), device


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
