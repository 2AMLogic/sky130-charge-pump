"""Startup settling, moving-average inrush and the NC-4 hard-start control."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM))
from converter.bench import testbench, write_bench
from converter.controls import replace_one

# An unloaded CCVS copies the VIN pin current into a matched delay line. With
# I0 the settled pin current at t=0, the trailing average is
# I0 + integral_0^t [I(u)-I(u-T)] du / T. The matched line supplies I(u-T)
# continuously. This includes switching spikes on ngspice's adaptive grid.
AVERAGE_PROBE = """hsense sensed_draw 0 vin -1
odelay sensed_draw 0 delayed_draw 0 inrush_delay
.model inrush_delay ltra(r=0 l=1 g=0 c=1 len=100n)
rterm delayed_draw 0 1
.save v(sensed_draw) v(delayed_draw)
"""
AVERAGE = "(-i(vin)[0] + integ(v(sensed_draw)-v(delayed_draw))/100n)"


def startup_measures():
    # Upper bound on the final band entry: the first sampled instant after
    # the last out-of-band sample. Report settlement only if the final point
    # is in band. Clamp a negative time to zero for a prebiased output.
    outside = "((v(vout) lt 4.8) + (v(vout) gt 5.2))"
    last_bad = f"vecmax(vector(length(time))*{outside})"
    next_index = f"({last_bad}+1-({last_bad} eq (length(time)-1)))"
    delay = f"(time[{next_index}]-5n)"
    return {
        "inrush_100ns_a": f"vecmax({AVERAGE})",
        "settle_upper_s": f"(abs({delay})+{delay})/2",
        "ending_in_band": f"1-{outside}[length(time)-1]",
    }


def hard_start(design: str) -> str:
    for leg, phase in ((1, "ring0"), (2, "auxb")):
        original = f"xleg{leg} VIN VSS raw EN {phase} run wait isolate iso_set plate "
        design = replace_one(design, original, f"xleg{leg} VIN VSS raw EN ncphi{leg} VIN VSS VSS well VIN ")
    return replace_one(design, "xcontrol VIN ", """Vncclock1 ncphi1 VSS pulse(0 {vdd_val} 0 1n 1n 19.8333n 41.6667n)
Vncclock2 ncphi2 VSS pulse({vdd_val} 0 0 1n 1n 19.8333n 41.6667n)
xcontrol VIN """)


def make(design: str, *, grid: str, prebias: str, load_ma: int, fault: bool, external_nf: int = 1):
    if fault and (grid, prebias, load_ma, external_nf) != ("n0", "zero", 0, 1):
        raise ValueError("NC-4 is the N0 unloaded, discharged test")
    slug, manifest, deck = testbench(hard_start(design) if fault else design, grid=grid, prebias=prebias,
                                      case="steady", load_ma=load_ma, external_nf=external_nf, reference_mv=1200, half=False)
    slug = slug.replace("steady", "nc4" if fault else "settling")
    manifest.update(name=slug, claim="Nominated startup conditions, assessed through the end of the steady window.")
    manifest["measure"].update(startup_measures())
    m = manifest["measure"]
    peak = m["out_max_v"]
    # Implement max(5.10 V, steady peak) arithmetically in nutmeg.
    m["overshoot_excess_v"] = f"vecmax(v(vout)) - (5.1+({peak})+abs(5.1-({peak})))/2"
    if external_nf == 1:
        manifest["checks"].update({
            "inrush_100ns_a": {"max": .05, "description": "ST.2, maximum trailing 100 ns mean"},
            "overshoot_excess_v": {"max": 0, "description": "ST.2, proposed relative overshoot"},
        })
    if load_ma == 0 and external_nf == 1:
        manifest["checks"].update(settle_upper_s={"max": 50e-6, "description": "ST.1, conservative sample bound"},
                                  ending_in_band={"min": 1, "description": "ST.1, final sample in band"})
    if fault:
        manifest["netlist_provenance"] = "schematic (hard-start control)"
        manifest["evidence"]["notes"][-1] = (
            "NC-4, two 24 MHz test clocks start immediately, the main rail is VIN, "
            "and the precharge delay, well interlock and skip gate are bypassed.")
    return slug, manifest, deck + AVERAGE_PROBE


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grid", choices=["n0", "p45", "s1rc"], default="n0")
    parser.add_argument("--prebias", choices=["zero", "below", "threshold", "above", "high", "charged"], default="zero")
    parser.add_argument("--load-ma", type=int, choices=[0, 10], default=0)
    parser.add_argument("--external-nf", type=int, choices=[1, 100], default=1)
    parser.add_argument("--fault", action="store_true")
    args = parser.parse_args()
    slug, manifest, deck = make((SIM.parent / "design/charge_pump.spice").read_text(), **vars(args))
    write_bench(slug, manifest, deck)


if __name__ == "__main__":
    main()
