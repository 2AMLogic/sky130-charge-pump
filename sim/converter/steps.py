"""Generate load or line steps with a new 200–300 µs window after the edge."""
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
    loads = {"load-0-10": (0, 10), "load-10-0": (10, 0), "load-5-10": (5, 10), "load-10-5": (10, 5)}
    line = case.startswith("line-")
    if line:
        initial, final = (2.97, 3.63) if case == "line-rise" else (3.63, 2.97)
        load_ma = 10
        # Start at the actual P45 VIN. Move to the first endpoint after
        # startup, dwell 200 us, then apply the specified 100 ns line step.
        start, middle, finish = 400.105, 400.155, 400.205
    else:
        initial, load_ma = loads[case]
        start, middle, finish = 200.005, 200.505, 201.005
    _, manifest, deck = testbench(design, prebias="zero", load_ma=load_ma, external_nf=100,
                                  half=False, grid="p45" if grid == "p45" else "n0", case="steady", reference_mv=1200)
    window_start, stop = middle + 200, middle + 300
    marker = f"vwindow mark 0 pwl(0 0 {start:.3f}u 0 {window_start:.3f}u 1 {stop:.3f}u 0)"
    deck = replace_one(deck, "vwindow mark 0 pwl(0 0 200.005u 0 300.005u 1)", marker)
    if line:
        for name, node in [("vin", "vin"), ("ven", "en")]:
            old = f"{name} {node} 0 " + ("{vdd_val}" if node == "vin" else "pwl(0 0 10n {vdd_val})")
            early = "0 {vdd_val}" if node == "vin" else "0 0 10n {vdd_val}"
            wave = f"{early} 200.005u {{vdd_val}} 200.105u {initial} {start:.3f}u {initial} {finish:.3f}u {final}"
            deck = replace_one(deck, old, f"{name} {node} 0 pwl({wave})")
    else:
        deck = replace_one(deck, f"iload vout 0 {load_ma}m",
                           f"iload vout 0 pwl(0 {initial}m {start:.3f}u {initial}m {finish:.3f}u {load_ma}m)")
    # These runs score post-step behavior. EFF.1 is a separate constant-load
    # grade and OUT.3 uses its own operating-load setup.
    for key in ("efficiency", "ripple_v"):
        manifest["checks"].pop(key, None)
    manifest["measure"].update(window_measures(load_ma, f"{window_start:.3f}u"))
    manifest["checks"]["end_s"]["min"] = float(f"{stop:.3f}e-6")
    if not line:
        dist = f"abs(time - {start:.3f}u)"
        idx = f"vecmin(vector(length(time)) + length(time)*({dist} ne vecmin({dist})))"
        after = f"(time ge {start:.3f}u-1e-15)"
        step_delta = f"abs(v(vout)-v(vout)[{idx}])"
        manifest["measure"]["pre_step_sample_error_s"] = f"vecmin({dist})"
        manifest["checks"]["pre_step_sample_error_s"] = {"max": 1e-15}
        manifest["measure"]["post_step_excursion_v"] = f"vecmax({after}*{step_delta})"
        outside = f"({after}*((v(vout) lt 4.8)+(v(vout) gt 5.2)))"
        # This independent comparison includes all samples from 20 us after
        # the beginning of the edge until the end of the run.
        manifest["measure"]["out_of_band_after_20us"] = f"vecmax((time ge {start+20:.3f}u)*{outside})"
        if case in ("load-5-10", "load-10-5") and grid in ("n0", "s1", "s3"):
            manifest["checks"].update(post_step_excursion_v={"max": .15}, out_of_band_after_20us={"max": 0})
    if grid in ("s1", "s3"):
        process, temp, vin = ("ss", 125, 2.97) if grid == "s1" else ("sf", -40, 3.63)
        manifest.update(corners=[process], temperatures_c=[temp], nominal_supply_v=vin, supply_tolerance=0)
    slug = f"converter-{case}-{grid}"
    manifest.update(name=slug, analyses=[f"tran 0.5n {stop:.3f}u 0 0.5n"],
                    description=f"Integrated converter with {case} stimulus and post-step window.",
                    claim=f"Signed junctions over the complete trace and the {window_start:.3f}–{stop:.3f} us window.")
    return slug, manifest, deck


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["load-0-10", "load-10-0", "load-5-10", "load-10-5", "line-rise", "line-fall"])
    parser.add_argument("--grid", choices=["n0", "s1", "s3", "p45"], default="p45")
    args = parser.parse_args()
    write_bench(*make((SIM.parent / "design/charge_pump.spice").read_text(), args.case, args.grid))


if __name__ == "__main__":
    main()
