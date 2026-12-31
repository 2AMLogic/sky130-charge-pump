"""Check record 0002's ratification scope and re-derivation of Appendix C."""

import re
import runpy
from pathlib import Path

import pytest

VALIDATE = runpy.run_path(
    str(Path(__file__).parents[1] / "probes" / "spec-0002" / "validate_sizing.py")
)


def test_ratification_scope_matches_the_specification():
    spec_dir = Path(__file__).resolve().parents[2] / "spec"
    spec = (spec_dir / "target-spec.md").read_text()
    record = (spec_dir / "decision-records" / "0002-partial-ratification.md").read_text()
    rows = record.split("### Rows", 1)[1].split("### Decisions", 1)[0]
    row_id = r"^\| ([A-Z]+\.\d+) \|"
    ratified = set(re.findall(row_id, rows, re.MULTILINE))
    marked = set(re.findall(row_id + r".*\| RATIFIED\b", spec, re.MULTILINE))
    assert marked == ratified == {"IN.1", "IN.3", "SOA.1", "SOA.2", "SOA.3", "SOA.6"}

    # §7 item 6 lists rows and extra conditions that still need evidence.
    proposed = spec.split("\n6. **Proposed rows and conditions", 1)[1].split("\n7. ", 1)[0]
    mentioned = set(re.findall(r"\b[A-Z]+\.\d+\b", proposed))
    assert {"OUT.1", "SD.1", "SOA.5", "AREA.1"} <= mentioned
    assert ratified.isdisjoint(mentioned)


def test_nominal_column():
    x, y, floor, r_out = VALIDATE["nominal_resistance"]()
    assert (x, y) == pytest.approx((0.1068, 0.1283), abs=5e-5)
    assert (floor, r_out) == pytest.approx((41.67, 52.78), abs=0.005)
    assert VALIDATE["gate_current"]() * 1e3 == pytest.approx(0.3696, abs=5e-5)
    assert VALIDATE["mim_area_mm2"]() == pytest.approx((0.50, 0.05))


def test_nominal_rail_without_plate_parasitics():
    rail, _, _ = VALIDATE["power"](10e-3, alpha_bp=0, alpha_fn=0)
    assert rail == pytest.approx(2.248, abs=0.0005)  # Appendix C, equation 2


@pytest.mark.parametrize(
    "alpha_bp,load_a,rail_v,fixed_mw,efficiency",
    [
        (0.02, 5e-3, 2.002, 9.346, 0.5904),
        (0.02, 10e-3, 2.267, 10.082, 0.6572),
        (0.015, 5e-3, 2.002, 8.553, 0.6016),
        (0.00931, 5e-3, 2.001, 7.650, 0.6150),
        (0.04616, 5e-3, 2.003, 13.500, 0.5376),
        (0.04616, 10e-3, 2.269, 14.791, 0.6189),
    ],
)
def test_power_table(alpha_bp, load_a, rail_v, fixed_mw, efficiency):
    rail, fixed, eta = VALIDATE["power"](load_a, alpha_bp)
    assert rail == pytest.approx(rail_v, abs=5e-4)
    assert fixed * 1e3 == pytest.approx(fixed_mw, abs=5e-4)
    assert eta == pytest.approx(efficiency, abs=5e-5)
