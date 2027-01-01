"""Ngspice expressions for a steady window beginning at a marked timepoint."""


def window_measures(load_ma: int, start: str = "200.005u"):
    # The bench places a disconnected PWL breakpoint at each window edge.
    # Audit the distance to the saved sample before using that integral.
    distance = f"abs(time - {start})"
    first = f"vecmin(vector(length(time)) + length(time)*({distance} ne vecmin({distance})))"
    last = "length(time)-1"
    duration = f"(time[{last}] - time[{first}])"

    def integral(vector):
        accum = f"integ({vector})"
        return f"({accum}[{last}] - {accum}[{first}])"

    vout = "v(vout)"
    mean = f"({integral(vout)} / {duration})"
    outside = f"(time lt {start}-1e-15)"
    penalty = f"((2*vecmax(abs({vout}))+1)*{outside})"
    low = f"vecmin({vout}+{penalty})"
    high = f"vecmax({vout}-{penalty})"
    qin = integral("-i(vin)")
    pin_voltage = f"({integral('v(vin)')} / {duration})"
    energy = integral(f"{load_ma}m*{vout}")
    measures = {
        "window_start_error_s": f"vecmin({distance})",
        "window_s": duration,
        "out_min_v": low, "out_max_v": high, "out_mean_v": mean,
        "ripple_v": f"{high}-{low}", "peak_above_mean_v": f"{high}-{mean}",
        "vin_charge_c": qin,
        "vin_mean_v": pin_voltage, "vin_mean_draw_a": f"{qin} / {duration}",
        "en_mean_draw_a": f"{integral('-i(ven)')} / {duration}",
        "load_energy_j": energy,
        "vref_mean_draw_a": f"{integral('-i(vreference)')} / {duration}",
        "vref_mean_draw_w": f"{integral('-v(vref)*i(vreference)')} / {duration}",
    }
    if load_ma:
        measures["efficiency"] = f"{energy} / ({pin_voltage} * {qin})"
    return measures
