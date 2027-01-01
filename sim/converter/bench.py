"""Build a harness testbench from the editable converter's xschem export."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM))
from converter.audit import instrument
from converter.window import window_measures
from harness import soa


def testbench(design: str, *, prebias: str, load_ma: int, external_nf: int, half: bool,
              grid: str, case: str, reference_mv: int):
    bias = {
        "zero": "0", "below": "{vdd_val-0.11}", "threshold": "{vdd_val-0.1}",
        "above": "{vdd_val-0.09}", "high": "{vdd_val+0.8}", "charged": "5",
    }[prebias]
    step = "0.25n" if half else "0.5n"
    stimulus = f"""
* Initial terminal constraints apply only to the DC solution preceding enable.
* Initialize the flying electrodes, including the auxiliary gate-boost capacitors.
* The well and control circuit take their own biases from the settled pins.
vin vin 0 {{vdd_val}}
cin vin 0 100n
ven en 0 pwl(0 0 10n {{vdd_val}})
vreference vref 0 {reference_mv}m
cload vout 0 {external_nf}n
iload vout 0 {load_ma}m
xdut vin 0 vout en vref charge_pump
.ic v(vout)={bias} v(xdut.f1)=0 v(xdut.f2)=0 v(xdut.xwell.ax1)=0 v(xdut.xwell.ax2)=0
+ v(xdut.xwell.ag1)=0 v(xdut.xwell.ag2)=0
"""
    stop = "10u" if case == "start" else "300.005u"
    end = 10e-6 if case == "start" else 300.005e-6
    if case == "steady":
        stimulus += "vwindow mark 0 pwl(0 0 200.005u 0 300.005u 1)\n"
    inv = soa.inventory(design, stimulus)
    saves, junction_measures, checks = instrument(inv)
    measures = {
        "end_s": "time[length(time)-1]",
        "out_peak_v": "vecmax(v(vout))",
        "out_final_v": "v(vout)[length(time)-1]",
        "well_min_v": "vecmin(v(xdut.well))",
        "well_max_v": "vecmax(v(xdut.well))",
        "well_at_enable_v": "v(xdut.well)[vecmin(vector(length(time)) + length(time)*(v(en) lt 0.5*v(vin)))]",
        "pumping_max_v": "vecmax(v(xdut.run))",
        "f1_min_v": "vecmin(v(xdut.f1))", "f1_max_v": "vecmax(v(xdut.f1))",
        "f2_min_v": "vecmin(v(xdut.f2))", "f2_max_v": "vecmax(v(xdut.f2))",
        "gate1_min_v": "vecmin(v(xdut.xleg1.gate))", "gate1_max_v": "vecmax(v(xdut.xleg1.gate))",
        "gate2_min_v": "vecmin(v(xdut.xleg2.gate))", "gate2_max_v": "vecmax(v(xdut.xleg2.gate))",
        "plate_max_v": "vecmax(v(xdut.plate))", "auxrail_max_v": "vecmax(v(xdut.auxrail))",
        "vin_min_v": "vecmin(v(vin))", "vin_max_v": "vecmax(v(vin))",
        "vref_min_v": "vecmin(v(vref))", "vref_max_v": "vecmax(v(vref))",
        "vref_peak_draw_a": "vecmax(-i(vreference))",
        **junction_measures,
    }
    # Ten microseconds is a first-delivery diagnostic. Checking its endpoint
    # prevents a truncated transient with otherwise finite values being scored.
    checks.update({
        "end_s": {"min": end, "description": "transient reached the requested endpoint"},
        "out_peak_v": {"max": 5.2, "description": "SOA.5, proposed output ceiling"},
        "vref_min_v": {"min": 1.188}, "vref_max_v": {"max": 1.212},
    })
    if case == "steady":
        measures.update(window_measures(load_ma))
        checks.update({
            "window_start_error_s": {"max": 1e-15},
            "window_s": {"min": 100e-6-1e-15, "max": 100e-6+1e-15},
            "out_mean_v": {"min": 4.8, "max": 5.2, "description": "OUT.1, sampled load"},
        })
        if load_ma == 10 and external_nf == 100:
            checks["ripple_v"] = {"max": 0.06, "description": "OUT.3"}
        if grid == "n0" and load_ma in (5, 10) and external_nf == 100:
            checks["efficiency"] = {"min": 0.6, "description": "EFF.1 at this load"}
    params = dict(corners=["mos"], temperatures_c=[-40, 27, 125], supply_tolerance=0.1)
    if grid == "n0":
        params.update(corners=["tt"], temperatures_c=[27], supply_tolerance=0)
    if grid == "s1rc":
        params.update(corners=["ss_ll", "ss_hl"], temperatures_c=[125], nominal_supply_v=2.97, supply_tolerance=0)
    slug = f"converter-{case}-{grid}-{prebias}-{load_ma}ma-{external_nf}nf" + ("-half" if half else "")
    if reference_mv != 1200:
        slug += f"-{reference_mv}mv"
    manifest = {
        "name": slug, "netlist": "converter.spice", "netlist_provenance": "schematic (xschem export)",
        "description": f"Integrated converter with free VOUT, transient ending at {stop} s.",
        "claim": "Sampled converter condition with signed SOA.2 diffusion and well voltages. Full D8 coverage pending.",
        "nominal_supply_v": 3.3, **params, "analyses": [f"tran {step} {stop} 0 {step}"],
        "measure": measures, "checks": checks, "options": ["method=gear"],
        "evidence": {"record_kind": "characterization", "data_provenance": "Transistor-level ngspice transient",
                     "notes": ["SOA.2 comparisons use 0 V, including tied terminals. Currents are the BSIM4 ibs/ibd readbacks at the first sampled voltage peak.",
                               "The four-terminal model has no separate well-to-substrate current readback.",
                               "The loaded reference uses a zero-ohm source. No test source powers an internal node."]},
    }
    # Save the voltages required for the full harness audit and only the
    # external branch currents used here, in addition to junction currents.
    nodes = {n for device in inv.all.values() for n in device.nets} - {"0"}
    # Pin voltage observations still need the physical pin when a series
    # ammeter separates every downstream device from that net.
    nodes.update(("vin", "vout", "en", "vref"))
    needed = sorted(soa.voltage(n) for n in nodes) + ["i(vreference)", "i(vin)", "i(ven)"]
    capture = [f".save {v}" for v in needed] + saves
    return slug, manifest, design.rstrip() + "\n" + stimulus + "\n".join(capture) + "\n"


def write_bench(slug, manifest, deck):
    dest = SIM / slug / "testbench"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / manifest["netlist"]).write_text(deck)
    (dest / "tb.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(slug)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grid", choices=["n0", "p45", "s1rc"], default="p45")
    parser.add_argument("--case", choices=["start", "steady"], default="start")
    parser.add_argument("--reference-mv", type=int, choices=[1188, 1200, 1212], default=1200)
    parser.add_argument("--prebias", choices=["zero", "below", "threshold", "above", "high", "charged"], default="zero")
    parser.add_argument("--load-ma", type=int, choices=[0, 5, 10], default=0)
    parser.add_argument("--external-nf", type=int, choices=[1, 100], default=1)
    parser.add_argument("--half", action="store_true")
    args = parser.parse_args()
    design = (SIM.parent / "design/charge_pump.spice").read_text()
    slug, manifest, deck = testbench(design, **vars(args))
    write_bench(slug, manifest, deck)


if __name__ == "__main__":
    main()
