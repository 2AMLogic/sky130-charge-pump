"""Hermetic checks of the well-bias bench (issue #34): no PDK, no simulator."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

SIM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SIM))
sys.path.insert(0, str(SIM / "well-bias"))

import gen  # noqa: E402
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


def test_stated_job_bound_reaches_the_batch_request():
    from harness import batch

    tb = load(SIM / "well-steady")
    args = dict(variant="sky130A", model_lib_rel="x.spice")
    assert "job_timeout_s" not in batch.build_request(tb, charge_pump.SKY130_45_GRID, **args)["batch"]
    request = batch.build_request(tb, charge_pump.SKY130_45_GRID, job_timeout_s=3000, **args)
    assert request["batch"]["job_timeout_s"] == 3000
