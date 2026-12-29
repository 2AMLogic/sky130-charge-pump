"""Independent re-derivation of record 0001, D6 and Appendix C (SI units).

Analytical only: nothing here is a simulation of the block or a row grade.
``sizing.py`` (spec-0001) already reproduces the first packet and the stacked
low-line screen; this adds the nominal column, the power and efficiency table,
the areas, and the same model at the extracted bare-plate ratio.
"""

import runpy
from math import exp
from pathlib import Path

SIZING = runpy.run_path(str(Path(__file__).parents[1] / "spec-0001" / "sizing.py"))

# Record 0001, D6 worked point.
VIN, VOUT = 3.30, 5.00
C_STAGE, F_CLK, HANDOVER_S = 500e-12, 24e6, 4e-9
R_DRV, R_N, R_P = 10.0, 9590 / 1500, 5050 / 1000
W_N_UM, W_P_UM = 1500, 1000
CG_N, CG_P = 1.69e-15, 1.54e-15  # F/um
I_AUX = 10e-6
P_DRIVER_GATES, P_CONTROLLER = 0.620e-3, 0.2e-3 * VIN  # stated allowances
C_OUT, MIM_F_PER_MM2 = 100e-12, 2e-9


def nominal_resistance():
    """D6 equation 2: (x, y, capacitive floor, R_out)."""
    aperture = 0.5 / F_CLK - HANDOVER_S
    x = exp(-aperture / ((R_DRV + R_P) * C_STAGE))
    y = exp(-aperture / ((R_DRV + R_N) * C_STAGE))
    floor = 1 / (2 * F_CLK * C_STAGE)
    return x, y, floor, floor * (1 - x * y) / ((1 - x) * (1 - y))


def gate_current():
    """Output-switch gate charge drawn from VOUT."""
    return 2 * W_P_UM * CG_P * VOUT * F_CLK


def delivered(rail_v, alpha_bp, alpha_fn):
    """Periodic delivery current into the held output."""
    aperture = 0.5 / F_CLK - HANDOVER_S
    if alpha_bp == alpha_fn == 0:
        # With only the flying capacitor, equation 2 gives the packet directly.
        packet = SIZING["zero_parasitic_packet"](
            C_STAGE, R_DRV, R_N, R_P, VIN + rail_v - VOUT, aperture
        )
        return 2 * F_CLK * packet

    top, bottom = C_STAGE * (1 + alpha_fn), C_STAGE * (1 + alpha_bp)

    def phase(q, initial_top, top_v, bottom_v, switch):
        return SIZING["phase_end_charge"](
            q, initial_top, top_v, bottom_v, top, bottom, C_STAGE,
            switch, R_DRV, aperture,
        )

    def recharge(q):
        return phase(q, q / top, VIN, 0, R_N)

    def deliver(q):
        return phase(q, VOUT + 0.05, VOUT, rail_v, R_P)

    scale = C_STAGE * VIN
    intercept = deliver(recharge(0))
    slope = (deliver(recharge(scale)) - intercept) / scale
    end = intercept / (1 - slope)
    return 2 * F_CLK * (recharge(end) - end)


def power(load_a, alpha_bp=0.02, alpha_fn=0.01):
    """D6 equations 4-5: (rail, fixed power, efficiency) with VREF excluded."""
    demand = load_a + gate_current() + I_AUX
    rail = SIZING["crossing"](
        lambda v: delivered(v, alpha_bp, alpha_fn) - demand, 1.5, 3.0
    )
    fixed = (
        2 * VIN * (gate_current() + I_AUX)
        + VIN * 2 * W_N_UM * CG_N * rail * F_CLK
        + VIN * (alpha_bp + alpha_fn) * 2 * C_STAGE * rail * F_CLK
        + P_DRIVER_GATES
        + P_CONTROLLER
    )
    return rail, fixed, VOUT * load_a / (2 * VIN * load_a + fixed)


def mim_area_mm2():
    """(flying, output) MiM area."""
    return 2 * C_STAGE / MIM_F_PER_MM2, C_OUT / MIM_F_PER_MM2


if __name__ == "__main__":
    x, y, floor, r_out = nominal_resistance()
    print(f"x {x:.4f}, y {y:.4f}, floor {floor:.2f} ohm, R_out {r_out:.2f} ohm")
    total = 10e-3 + gate_current() + I_AUX
    print(f"I_gate {gate_current() * 1e3:.4f} mA, I_del {total * 1e3:.4f} mA")
    reference_rail, _, _ = power(10e-3, alpha_bp=0, alpha_fn=0)
    print(f"Zero-parasitic nominal rail at 10 mA: {reference_rail:.5f} V")
    print("flying / output MiM mm2: %.3f / %.3f" % mim_area_mm2())
    for alpha_bp in (0.02, 0.015, 0.00931):
        for load in (5e-3, 10e-3):
            rail, fixed, eta = power(load, alpha_bp)
            print(
                f"alpha_bp {alpha_bp:.5f}, {load * 1e3:.0f} mA: rail {rail:.4f} V, "
                f"P_fixed {fixed * 1e3:.3f} mW, efficiency {eta * 100:.2f} %"
            )
    low = SIZING["stacked_low_line"](0.00931, 0.01)
    print(
        f"low line at alpha_bp 0.931 %: delivered {low['delivered_a'] * 1e3:.4f} mA, "
        f"required rail {low['required_rail_v']:.4f} V, "
        f"clock floor {low['clock_floor_hz'] / 1e6:.3f} MHz"
    )
