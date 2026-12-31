"""Observe main switch currents, well startup and loaded clock crossings at N0."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM))
from converter.bench import testbench, write_bench
from converter.controls import replace_one


def first_index(condition: str) -> str:
    # When the predicate is never true, return the last sample and retain a
    # separate 'seen' indicator. A quiet output cannot qualify as a crossing.
    last = "(length(time)-1)"
    return f"vecmin(vector(length(time))*({condition}) + {last}*(1-({condition})))"


def make(design: str, mode: str):
    # 0 V ammeters are confined to this diagnostic. Positive transfer current
    # flows out of the PMOS into the common output node, in either leg.
    design = replace_one(design, "Xout fly gate out well ",
                         "Vtransfer p_source out 0\nXout fly gate p_source well ")
    design = replace_one(design, "Xreservoir well vss ", "Vstorage well res_p 0\nXreservoir res_p vss ")
    design = replace_one(design, "Xprecharge VIN EN VOUT VSS ",
                         "Vpre out_pre VOUT 0\nXprecharge VIN EN out_pre VSS ")
    held = mode in ("held-high", "held-5v")
    bias = {"loaded": "zero", "held-high": "high", "held-5v": "charged"}[mode]
    load_ma = 0 if held else 10
    _, manifest, deck = testbench(design, prebias=bias, load_ma=load_ma, external_nf=1 if held else 100,
                                  half=False, grid="n0", case="start", reference_mv=1200)
    if held:
        value = "{vdd_val+0.8}" if mode == "held-high" else "5"
        deck += f"vhold vout 0 {value}\n.save i(vhold)\n"
    # Print the reservoir's change in charge since the initial solution; it
    # may already have charge before EN rises. No initial charge is assumed.
    iwell = "i(v.xdut.xwell.vstorage)"
    ipre = "i(v.xdut.vpre)"
    currents = [f"i(v.xdut.xleg{n}.vtransfer)" for n in (1, 2)]
    deck += "\n".join(".save " + v for v in [iwell, ipre, *currents]) + "\n"
    m = manifest["measure"]
    m["precharge_min_a"] = f"vecmin({ipre})"
    m["precharge_max_a"] = f"vecmax({ipre})"
    if held:
        m["held_pin_max_draw_a"] = "vecmax(-i(vhold))"
        m["held_pin_charge_c"] = "integ(-i(vhold))[length(time)-1]"
    # A 1 mA threshold distinguishes sustained delivery from leakage. Keep
    # the signed currents and gate voltages on the same sampled instant.
    total = "(" + " + ".join(currents) + ")"
    delivery = f"({total} ge .001) * (v(xdut.run) gt 0.5*v(vin))"
    at = first_index(delivery)
    m["delivery_seen"] = f"vecmax({delivery})"
    for key, expr in {"first_delivery_s": "time", "f1_at_delivery_v": "v(xdut.f1)",
                      "f2_at_delivery_v": "v(xdut.f2)", "well_at_delivery_v": "v(xdut.well)",
                      "gate1_at_delivery_v": "v(xdut.xleg1.gate)", "gate2_at_delivery_v": "v(xdut.xleg2.gate)",
                      "transfer1_at_delivery_a": currents[0], "transfer2_at_delivery_a": currents[1],
                      "precharge_at_delivery_a": ipre, "well_delta_q_at_delivery_c": f"integ({iwell})"}.items():
        m[key] = f"{expr}[{at}]"
    half = "0.5*v(vin)"
    ring = "v(xdut.ring0)"
    # First complete rising-to-rising period following a low after 5 us.
    # Record crossings as observed upper sample times, bounded by the 0.5 ns maximum step.
    low = f"(time ge 5u) * ({ring} lt {half})"
    edges = []
    for op in ("ge", "lt", "ge"):
        low = f"(time gt time[{first_index(low)}]) * ({ring} {op} {half})"
        edges.append(first_index(low))
    m["clock_cycle_seen"] = f"vecmax({low})"
    m["clock_rise1_s"] = f"time[{edges[0]}]"
    m["clock_rise2_s"] = f"time[{edges[2]}]"
    m["clock_period_s"] = f"time[{edges[2]}] - time[{edges[0]}]"
    for n, vector in enumerate(currents, 1):
        q = f"integ({vector})"
        m[f"transfer{n}_cycle_c"] = f"{q}[{edges[2]}] - {q}[{edges[0]}]"
    slug = "converter-handoff-n0-" + mode
    manifest.update(name=slug, netlist_provenance="schematic (zero-volt diagnostic ammeters)",
                    claim="Diagnostic of first delivery and one clock period after 5 us. Require the corresponding seen indicator.")
    manifest["evidence"]["notes"][-1] = (
        "Signed ammeters in the main output-switch, precharge and well-reservoir branches. "
        + ("VOUT is held for the reverse-current probe." if held else "VOUT is free under 10 mA external load."))
    return slug, manifest, deck


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["loaded", "held-high", "held-5v"])
    mode = parser.parse_args().mode
    write_bench(*make((SIM.parent / "design/charge_pump.spice").read_text(), mode))


if __name__ == "__main__":
    main()
