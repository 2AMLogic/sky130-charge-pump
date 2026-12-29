"""Record 0002's re-derivation of record 0001 Appendix C stays reproducible."""

import runpy
from pathlib import Path

import pytest

VALIDATE = runpy.run_path(
    str(Path(__file__).parents[1] / "probes" / "spec-0002" / "validate_sizing.py")
)


def test_nominal_column():
    x, y, floor, r_out = VALIDATE["nominal_resistance"]()
    assert (x, y) == pytest.approx((0.1068, 0.1283), abs=5e-5)
    assert (floor, r_out) == pytest.approx((41.67, 52.78), abs=0.005)
    assert VALIDATE["gate_current"]() * 1e3 == pytest.approx(0.3696, abs=5e-5)
    assert VALIDATE["mim_area_mm2"]() == pytest.approx((0.50, 0.05))


@pytest.mark.parametrize(
    "alpha_bp,load_a,rail_v,fixed_mw,efficiency",
    [
        (0.02, 5e-3, 2.002, 9.346, 0.5904),
        (0.02, 10e-3, 2.267, 10.082, 0.6572),
        (0.015, 5e-3, 2.002, 8.553, 0.6016),
        (0.00931, 5e-3, 2.001, 7.650, 0.6150),
    ],
)
def test_power_table(alpha_bp, load_a, rail_v, fixed_mw, efficiency):
    rail, fixed, eta = VALIDATE["power"](load_a, alpha_bp)
    assert rail == pytest.approx(rail_v, abs=5e-4)
    assert fixed * 1e3 == pytest.approx(fixed_mw, abs=5e-4)
    assert eta == pytest.approx(efficiency, abs=5e-5)
