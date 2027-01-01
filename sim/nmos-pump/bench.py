"""Generate the startup and shutdown testbenches of the all-NMOS converter.

The bench drives the five external pins only. The flying top plates (main and
auxiliary) start at 0 V; every other internal node takes the DC solution the
settled pins give it with EN low. See README.md for the cases.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM))
from harness import soa

DESIGN = SIM.parent / "design/nmos_pump/charge_pump_nmos.spice"
CELL = "charge_pump_nmos"
#: free-output initial conditions of issue #50: (multiple of VIN, offset in V)
PREBIAS = {
    "zero": (0, 0), "below": (1, -0.11), "threshold": (1, -0.1),
    "above": (1, -0.09), "high": (1, 0.8), "charged": (0, 5),
}
#: VREF at the pin: nominal, and the two ends of IN.3 (1.200 V +/- 1 %)
VREF_V = {"nom": 1.2, "low": 1.188, "high": 1.212}
# Xfly, Xax and Xcg top plates. Xcg's bottom plate b is a driver output.
FLYING_NODES = ("xdut.xleg1.f", "xdut.xleg2.f", "xdut.a1", "xdut.a2", "xdut.xleg1.go", "xdut.xleg2.go")
START_STOP_S = 10e-6
#: shutdown: EN is high from 0 to 20 us, then falls; the graded window is the
#: last 100 us of the millisecond that follows the falling edge.
EN_FALL_S = 20e-6
OFF_STOP_S = EN_FALL_S + 10e-9 + 1e-3
CLAIM = {
    "start": "Over the first 10 us after enable with VOUT free from {prebias} V, no body, well or substrate "
             "junction exceeds 0 V (SOA.2) and VOUT stays at or below 5.20 V (SOA.5, proposed){reference}.",
    "off": "Mean VIN draw over the last 100 us of the millisecond after EN falls, VOUT free and unloaded.",
}
NOTES = [
    "No load. VREF is an ideal {vref:g} V source; 100 nF sits across an ideal VIN source.",
    "VOUT carries the on-die MiM bank (about 100 pF) plus the external capacitor in the deck.",
    "Schematic level: MiM bottom-plate parasitics are included, routing parasitics are not.",
    "SOA.1, SOA.6 and the exact SD.1 grouping are graded by nmos-pump/reduce.py from this report.",
]


def prebias_text(prebias: str, supply: str) -> str:
    """The initial VOUT as an expression of the supply's name."""
    tracks, offset = PREBIAS[prebias]
    return f"{supply}{offset:+g}" if tracks else f"{offset:g}"


def prebias_v(prebias: str, vin: float) -> float:
    """The initial VOUT in volts at one supply."""
    tracks, offset = PREBIAS[prebias]
    return tracks * vin + offset


def at_first(condition: str) -> str:
    """Time of the first saved sample that satisfies ``condition``; a value of
    exactly 1 s means that no sample does (time starts at zero)."""
    return f"vecmin(time + (({condition}) eq 0))"


def into_vout(leg: int) -> str:
    """Channel current of one output switch, positive into VOUT.

    The model's ``[id]`` readback is a magnitude: it reads the same for VOUT
    flowing back into a flying capacitor. The channel current always follows
    the drain-source voltage, so the sign comes from the two node voltages.
    Gate-overlap displacement is left out on purpose: it exceeds 1 mA at a
    clock edge while the flying node is still well below VOUT."""
    flying, readback = f"v(xdut.xleg{leg}.f)", f"@m.xdut.xleg{leg}.xout.m{soa.NMOS_5V}[id]"
    return f"{readback}*(({flying} gt v(vout)) - ({flying} lt v(vout)))"


#: First sample with at least 1 mA net from both output switches into VOUT.
FIRST_DELIVERY = at_first(f"({into_vout(1)} + {into_vout(2)}) gt 1m")
#: First rise of phase m2 after the clock hold has gone high and been released.
#: The hold rests low, so "hold is low" alone is already true at time zero.
HOLD = "v(xdut.xclock.hold)"
FIRST_CLOCK = at_first(
    f"({HOLD} lt 0.5*v(vin)) * (v(xdut.m2) gt 0.5*v(vin)) * (time gt {at_first(f'{HOLD} gt 0.5*v(vin)')})")


def junctions(inventory: soa.Inventory):
    """``(key, device, metric, anode, cathode, branch)`` of every body, well
    and substrate junction. ``branch`` is the BSIM4 junction-current readback,
    or None for the n-well/substrate junction the model does not carry."""
    for dev in inventory.mos.values():
        drain, _, source, body = dev.nets
        for metric, pair in soa.junction_pairs(dev, "0").items():
            key = dev.name.replace(".", "_") + "_" + metric
            if metric == "well_forward":
                yield key, dev.name, metric, "0", body, None
                continue
            terminal, current = (source, "ibs") if metric == "vbs_forward" else (drain, "ibd")
            anode, cathode = pair or (terminal, terminal)
            yield key, dev.name, metric, anode, cathode, f"@m.{dev.name}.m{dev.model}[{current}]"


def junction_measures(inventory: soa.Inventory):
    """Signed anode-minus-cathode peak, its time and its simultaneous current
    for each junction, with the ratified 0 V limit (SOA.2) as the check."""
    measures, checks, saves = {}, {}, set()
    for key, _, _, anode, cathode, branch in junctions(inventory):
        if anode == cathode:  # tied by construction: exactly 0 V
            peak, index = "0", "0"
        else:
            delta = f"({soa.voltage(anode)} - {soa.voltage(cathode)})"
            peak = f"vecmax({delta})"
            index = f"vecmin(vector(length(time)) + length(time)*({delta} ne {peak}))"
        measures[key] = peak
        checks[key] = {"max": 0, "description": f"SOA.2, V({anode}) - V({cathode})"}
        measures[key + "_at_s"] = f"time[{index}]"
        if branch:
            measures[key + "_current_a"] = f"{branch}[{index}]"
            saves.add(branch)
    return measures, checks, saves


def slug_of(case: str, grid: str, prebias: str, reference: str) -> str:
    """The experiment name; the nominal reference and the P45 grid are unmarked."""
    slug = f"nmos-pump-{case}-{prebias}" if case == "start" else f"nmos-pump-{case}"
    slug += "" if reference == "nom" else f"-vref-{reference}"
    return slug if grid == "p45" else f"{slug}-{grid}"


def manifest_and_deck(design: str, case: str, grid: str, prebias: str, step: str, reference: str = "nom"):
    vref = VREF_V[reference]
    stop = START_STOP_S if case == "start" else OFF_STOP_S
    external = "1n" if case == "start" else "100n"
    fall = "" if case == "start" else f" {EN_FALL_S:g} {{vdd_val}} {EN_FALL_S + 10e-9:.9g} 0"
    discharged = " ".join(f"v({node})=0" for node in FLYING_NODES)
    stimulus = f"""
* Pins only. VIN and VREF are settled before EN rises at t = 0 in 10 ns.
vin vin 0 {{vdd_val}}
cin vin 0 100n
ven en 0 pwl(0 0 10n {{vdd_val}}{fall})
vreference vref 0 {vref}
cload vout 0 {external}
xdut vin 0 vout en vref {CELL}
* Free output at its initial voltage; flying top plates discharged.
.ic v(vout)={{{prebias_text(prebias, "vdd_val")}}}
+ {discharged}
"""
    if case == "off":
        # Disconnected marker: puts a breakpoint at the start of the window.
        stimulus += f"vmark mark 0 pwl(0 0 {OFF_STOP_S - 100e-6:.9g} 0 {OFF_STOP_S:.9g} 1)\n"
    inventory = soa.inventory(design, stimulus)
    last = "length(time)-1"
    initial = {node.replace(".", "_") + "_initial_v": f"v({node})[0]" for node in FLYING_NODES}
    measures = {
        **initial,
        "end_s": f"time[{last}]",
        "vout_initial_v": "v(vout)[0]",
        "vout_peak_v": "vecmax(v(vout))",
        "vout_peak_at_s": at_first("v(vout) eq vecmax(v(vout))"),
        "vout_min_v": "vecmin(v(vout))",
        "vout_final_v": f"v(vout)[{last}]",
        "first_clock_s": FIRST_CLOCK,
        "first_delivery_s": FIRST_DELIVERY,
        "vin_peak_draw_a": "vecmax(-i(vin))",
        "fly1_max_v": "vecmax(v(xdut.xleg1.f))", "fly2_max_v": "vecmax(v(xdut.xleg2.f))",
        "aux_max_v": "vecmax(v(xdut.a1))", "aux_min_v": "vecmin(v(xdut.a1))",
        "plate_rail_max_v": "vecmax(v(xdut.vpl))", "aux_rail_max_v": "vecmax(v(xdut.vx))",
        "vhi_max_v": "vecmax(v(xdut.vhi))",
        "vref_min_v": "vecmin(v(vref))", "vref_max_v": "vecmax(v(vref))",
        "vin_min_v": "vecmin(v(vin))", "vin_max_v": "vecmax(v(vin))",
    }
    checks = {
        **{key: {"min": 0, "max": 0} for key in initial},
        "end_s": {"min": stop * (1 - 1e-9), "max": stop * (1 + 1e-9),
                  "description": "transient reached the requested end"},
        "vref_min_v": {"min": vref, "max": vref},
        "vref_max_v": {"min": vref, "max": vref},
        "vout_peak_v": {"max": 5.2, "description": "SOA.5, proposed output ceiling"},
    }
    saves = {f"@m.xdut.xleg{leg}.xout.m{soa.NMOS_5V}[id]" for leg in (1, 2)}
    if case == "start":
        more, limits, branches = junction_measures(inventory)
        measures.update(more)
        checks.update(limits)
        saves |= branches
        for us in range(1, 10):
            measures[f"vout_{us}us_v"] = f"v(vout)[vecmin(vector(length(time)) + length(time)*(time lt {us}u))]"
    else:
        start = f"{OFF_STOP_S - 100e-6:.9g}"
        distance = f"abs(time - {start})"
        first = f"vecmin(vector(length(time)) + length(time)*({distance} ne vecmin({distance})))"
        window = f"(time[{last}] - time[{first}])"
        def mean(signal):
            return f"(integ({signal})[{last}] - integ({signal})[{first}])/{window}"
        measures.update(
            off_window_s=window, off_start_error_s=f"vecmin({distance})",
            off_vin_mean_draw_a=mean("-i(vin)"), off_vout_mean_v=mean("v(vout)"),
            off_vref_mean_draw_a=mean("-i(vreference)"),
            vout_at_fall_v=f"v(vout)[vecmin(vector(length(time)) + length(time)*(time lt {EN_FALL_S:g}))]",
        )
        checks.update(
            off_window_s={"min": 100e-6 - 1e-9, "max": 100e-6 + 1e-9},
            off_start_error_s={"max": 1e-9},
        )
        del checks["vout_peak_v"]
        if grid == "p5":
            checks["off_vin_mean_draw_a"] = {"max": 1e-6, "description": "SD.1, proposed, 27 C at 3.30 V"}
        if grid == "hot":
            checks["off_vin_mean_draw_a"] = {"max": 5e-6, "description": "SD.1 hot addition, proposed, 125 C"}
    params = {"corners": ["mos"], "temperatures_c": [-40, 27, 125], "supply_tolerance": 0.1}
    if grid == "n0":
        params = {"corners": ["tt"], "temperatures_c": [27], "supply_tolerance": 0}
    nodes = {n for d in inventory.all.values() for n in d.nets} - {"0"} | {"vin", "vout", "en", "vref"}
    saves |= {soa.voltage(n) for n in nodes} | {"i(vin)", "i(vreference)"}
    slug = slug_of(case, grid, prebias, reference)
    manifest = {
        "name": slug, "netlist": "converter.spice", "netlist_provenance": "schematic (klt netlist export)",
        "description": f"All-NMOS charge pump, free VOUT, {case} case ending at {stop:g} s.",
        "claim": CLAIM[case].format(
            prebias=prebias_text(prebias, "VIN "),
            reference="" if reference == "nom" else f", with VREF at {vref:g} V"),
        "nominal_supply_v": 3.3, **params,
        "analyses": [f"tran {step} {stop:.9g} 0 {step}"],
        "options": ["method=gear"], "measure": measures, "checks": checks,
        "evidence": {"record_kind": "characterization", "data_provenance": "Transistor-level ngspice transient",
                     "notes": [note.format(vref=vref) for note in NOTES]},
    }
    deck = design.rstrip() + "\n" + stimulus + "".join(f".save {s}\n" for s in sorted(saves))
    return slug, manifest, deck


def write(slug: str, manifest: dict, deck: str) -> Path:
    dest = SIM / slug / "testbench"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / manifest["netlist"]).write_text(deck)
    (dest / "tb.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return dest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=["start", "off"], default="start")
    parser.add_argument("--grid", choices=["n0", "p45"], default="p45")
    parser.add_argument("--prebias", choices=list(PREBIAS), default="zero")
    parser.add_argument("--vref", choices=list(VREF_V), default="nom", help="an end of the IN.3 tolerance")
    parser.add_argument("--step", default=None, help="maximum timestep")
    parser.add_argument("--design", type=Path, default=DESIGN)
    args = parser.parse_args()
    step = args.step or ("0.5n" if args.case == "start" else "10n")
    print(write(*manifest_and_deck(args.design.read_text(), args.case, args.grid, args.prebias, step,
                                   args.vref)).parent.name)


if __name__ == "__main__":
    main()
