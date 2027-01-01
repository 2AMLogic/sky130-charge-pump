"""Measure enabled no-load current and the two specified EN input levels."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM))
from converter.bench import testbench, write_bench
from converter.controls import replace_one
from converter.window import window_measures


def make(design: str, case: str, grid: str):
    _, manifest, deck = testbench(design, prebias="zero", load_ma=0, external_nf=100,
                                  half=False, grid=grid, case="steady", reference_mv=1200)
    if case == "idle":
        start, stop = "1000.005u", "1100.005u"
        level = 1
        claim = "EFF.2, mean VIN current in the 100 us after 1 ms of enabled no-load operation."
        limit = .001 if grid == "n0" else .0025
        manifest["checks"]["vin_mean_draw_a"] = {"max": limit, "description": "EFF.2 no-load VIN draw"}
    else:
        start, stop = "400.015u", "500.015u"
        level = {"en-high": .7, "en-low": .3}[case]
        wave = f"pwl(0 0 10n {{vdd_val}} 200.005u {{vdd_val}} 200.015u {{{level}*vdd_val}})"
        deck = replace_one(deck, "ven en 0 pwl(0 0 10n {vdd_val})", "ven en 0 " + wave)
        claim = f"IN.2, mean EN pin current 200–300 us after setting EN to {level} times VIN."
        manifest["checks"]["en_mean_draw_a"] = {"min": -1e-6, "max": 1e-6,
                                                "description": "IN.2 absolute mean at the specified level"}
    deck = replace_one(deck, "vwindow mark 0 pwl(0 0 200.005u 0 300.005u 1)",
                       f"vwindow mark 0 pwl(0 0 {start} 0 {stop} 1)")
    manifest["measure"].update(window_measures(0, start))
    manifest["measure"]["en_level_error"] = f"vecmax((time ge {start}-1e-15)*abs(v(en)/v(vin)-{level}))"
    manifest["checks"]["en_level_error"] = {"max": 1e-12, "description": "commanded level at EN over the window"}
    del manifest["checks"]["out_mean_v"]  # VOUT is observed during this pin-current test.
    manifest["checks"]["end_s"]["min"] = float(stop[:-1]) * 1e-6
    slug = f"converter-{case}-{grid}"
    manifest.update(name=slug, claim=claim, description=claim, analyses=[f"tran 0.5n {stop} 0 0.5n"])
    return slug, manifest, deck


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["idle", "en-high", "en-low"])
    parser.add_argument("--grid", choices=["n0", "p45"], default="p45")
    args = parser.parse_args()
    write_bench(*make((SIM.parent / "design/charge_pump.spice").read_text(), args.case, args.grid))


if __name__ == "__main__":
    main()
