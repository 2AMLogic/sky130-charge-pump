"""Analytical checks for record 0001, Appendices A.3 and C (SI units)."""

from math import exp, expm1, hypot

OUTPUT_PEAK_V = 5.20  # Proposed SOA.5 limit
STACKED_CLOCK_HZ = 19.2e6
STACKED_FLYING_F = 445e-12  # Per branch
FLYING_F = 500e-12
NOMINAL_CLOCK_HZ = 24e6


def first_packet(flying_f, output_f, path_ohms, initial_delta_v, interval_s):
    """Charge shared at no load with a freely moving output."""
    series_f = flying_f * output_f / (flying_f + output_f)
    charge_c = -series_f * initial_delta_v * expm1(-interval_s / (path_ohms * series_f))
    return charge_c, charge_c / output_f


def phase_end_charge(
    initial_c,
    initial_top_v,
    top_v,
    bottom_v,
    top_f,
    bottom_f,
    flying_f,
    switch_ohms,
    driver_ohms,
    duration_s,
):
    """Top-node charge after one RC phase with fixed supply voltages."""
    determinant = top_f * bottom_f - flying_f**2
    top_rate = bottom_f / (determinant * switch_ohms)
    bottom_rate = top_f / (determinant * driver_ohms)
    coupling = flying_f / (determinant * (switch_ohms * driver_ohms) ** 0.5)
    fast = (top_rate + bottom_rate + hypot(top_rate - bottom_rate, 2 * coupling)) / 2
    slow = 1 / (determinant * switch_ohms * driver_ohms * fast)

    settled_c = top_f * top_v - flying_f * bottom_v
    error_c = initial_c - settled_c
    initial_current_a = (top_v - initial_top_v) / switch_ohms
    slow_c = (initial_current_a + fast * error_c) / (fast - slow)
    return (
        settled_c
        + slow_c * exp(-slow * duration_s)
        + (error_c - slow_c) * exp(-fast * duration_s)
    )


def zero_parasitic_packet(
    flying_f, driver_ohms, nmos_ohms, pmos_ohms, drive_v, duration_s
):
    delivered = -expm1(-duration_s / ((driver_ohms + pmos_ohms) * flying_f))
    recharged = -expm1(-duration_s / ((driver_ohms + nmos_ohms) * flying_f))
    settled = delivered + recharged - delivered * recharged
    return flying_f * drive_v * delivered * recharged / settled


def crossing(margin, low, high):
    """Solve for the first zero within a bracket with increasing margin."""
    if not margin(low) <= 0 <= margin(high):
        raise ValueError("sizing crossing is outside the modeled interval")
    for _ in range(40):
        middle = (low + high) / 2
        if margin(middle) < 0:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def stacked_low_line(bottom_ratio, top_ratio, *, output_v=OUTPUT_PEAK_V):
    """Held-output sizing screen at the low-line stack used in Appendix C."""
    input_v = 2.97
    pass_drop_v = 0.05
    rail_limit_v = min(input_v - pass_drop_v, output_v - input_v + 0.75)
    flying_f = STACKED_FLYING_F
    top_f = flying_f * (1 + top_ratio)
    bottom_f = flying_f * (1 + bottom_ratio)
    driver_ohms = 13
    pmos_ohms = 5.05 * 1.44
    nmos_ohms = 7600 / 1500

    def gross_demand(clock_hz):
        gate_a = 2 * 1000 * 1.54e-15 * output_v * clock_hz
        return 10e-3 + 10e-6 + gate_a

    def delivered_current(rail_v, clock_hz):
        aperture_s = 0.5 / clock_hz - 4e-9
        if bottom_ratio == top_ratio == 0:
            drive_v = input_v + rail_v - output_v
            packet_c = zero_parasitic_packet(
                flying_f, driver_ohms, nmos_ohms, pmos_ohms, drive_v, aperture_s
            )
            return 2 * clock_hz * packet_c

        def recharge(end_delivery_c):
            # The return handover holds the top charge and puts the bottom at 0 V.
            return phase_end_charge(
                end_delivery_c,
                end_delivery_c / top_f,
                input_v,
                0,
                top_f,
                bottom_f,
                flying_f,
                nmos_ohms,
                driver_ohms,
                aperture_s,
            )

        def deliver(end_recharge_c):
            # The pre-lift holds the top charge and raises the top by 50 mV above VOUT.
            return phase_end_charge(
                end_recharge_c,
                output_v + 0.05,
                output_v,
                rail_v,
                top_f,
                bottom_f,
                flying_f,
                pmos_ohms,
                driver_ohms,
                aperture_s,
            )

        # Both phases are affine in the carried charge. Solve q = F(q).
        scale_c = flying_f * input_v
        intercept_c = deliver(recharge(0))
        slope = (deliver(recharge(scale_c)) - intercept_c) / scale_c
        end_delivery_c = intercept_c / (1 - slope)
        return 2 * clock_hz * (recharge(end_delivery_c) - end_delivery_c)

    def margin(rail_v, clock_hz):
        return delivered_current(rail_v, clock_hz) - gross_demand(clock_hz)

    return {
        "drive_limit_v": input_v + rail_limit_v - output_v,
        "rail_limit_v": rail_limit_v,
        "required_a": gross_demand(STACKED_CLOCK_HZ),
        "delivered_a": delivered_current(rail_limit_v, STACKED_CLOCK_HZ),
        "required_rail_v": crossing(
            lambda rail: margin(rail, STACKED_CLOCK_HZ), 2.8, 3.1
        ),
        "clock_floor_hz": crossing(
            lambda clock: margin(rail_limit_v, clock), 15e6, 30e6
        ),
    }


if __name__ == "__main__":
    charge_c, step_v = first_packet(
        FLYING_F, 1.1e-9, 15.05, 1.6, 0.5 / NOMINAL_CLOCK_HZ
    )
    print(f"Full-drive packet: {charge_c * 1e12:.2f} pC, {step_v:.5f} V step")
    for label, ratios in (
        ("Zero plate parasitics", (0, 0)),
        ("D7 plate parasitics", (0.02, 0.01)),
    ):
        result = stacked_low_line(*ratios)
        print(label)
        print(
            f"  Drive limit {result['drive_limit_v']:.4f} V, rail limit {result['rail_limit_v']:.4f} V"
        )
        print(
            f"  Delivered {result['delivered_a'] * 1e3:.4f} mA, required {result['required_a'] * 1e3:.4f} mA"
        )
        print(
            f"  Rail required {result['required_rail_v']:.5f} V, clock floor {result['clock_floor_hz'] / 1e6:.4f} MHz"
        )
