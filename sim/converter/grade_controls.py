"""Grade the paired diagnostics on the metric named by each spec §6 control."""
from __future__ import annotations

import math


def grade(control: str, *, baseline: dict, fault: dict) -> str:
    """Both designs must complete. An unrelated fault never verifies a control."""
    def value(row, key):
        raw = row[key]
        if isinstance(raw, bool) or not math.isfinite(raw):
            raise ValueError(f"invalid {key}")
        return raw

    def hard_start_bad(row):
        fly1 = value(row, "f1_min_v")
        fly2 = value(row, "f2_min_v")
        current = value(row, "inrush_100ns_a")
        return min(fly1, fly2) < -.3 or current > .05

    def steady_well(row):
        if "steady_leg1_source_well_v" in row:
            return value(row, "steady_leg1_source_well_v")
        peak = value(row, "xdut_xleg1_xout_vbs_forward")
        at = value(row, "xdut_xleg1_xout_vbs_forward_at_s")
        # A nonpositive peak over the whole run also bounds the steady
        # window. A positive value outside that window cannot prove NC-5.
        if peak > 0 and not 200.005e-6 <= at <= 300.005e-6:
            return None
        return peak

    try:
        if control == "NC-3":
            bmean, bpeak = value(baseline, "out_mean_v"), value(baseline, "out_peak_v")
            fmean, fpeak = value(fault, "out_mean_v"), value(fault, "out_peak_v")
            good, caught = 4.8 <= bmean <= 5.2 and bpeak <= 5.2, fmean > 5.2 and fpeak > 5.2
        elif control == "NC-4":
            good, caught = not hard_start_bad(baseline), hard_start_bad(fault)
        elif control == "NC-5":
            bpeak, fpeak = steady_well(baseline), steady_well(fault)
            if bpeak is None or fpeak is None:
                return "unverified (peak outside steady window)"
            good, caught = bpeak <= 0, fpeak > 0
        elif control == "NC-6":
            good, caught = 4.8 <= value(baseline, "out_mean_v") <= 5.2, value(fault, "out_mean_v") < 4.8
        elif control == "NC-7":
            good = value(baseline, "off_vin_mean_draw_a") <= 1e-6
            caught = value(fault, "off_vin_mean_draw_a") > 1e-6
        elif control == "NC-8":
            good = abs(value(baseline, "off_output_mean_draw_a")) <= 1e-6
            caught = abs(value(fault, "off_output_mean_draw_a")) > 1e-6
        else:
            raise KeyError(control)
    except (TypeError, ValueError, KeyError):
        return "unverified (missing or invalid measurement)"
    if not good:
        return "unverified (baseline fails)"
    return "verified" if caught else "unverified (fault missed)"
