"""N0 bench pairs for the output-well fault and powered/unpowered shutdown."""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM))
from converter.bench import testbench, write_bench


def replace_one(text: str, before: str, after: str) -> str:
    if text.count(before) != 1:
        raise ValueError(f"expected one occurrence of {before!r}")
    return text.replace(before, after)


def meter_vin(design: str):
    """Place a zero-volt ammeter at each distinct top-level VIN consumer."""
    top = re.search(r"(?ims)^\.subckt charge_pump [^\n]+\n(.*?)^\.ends\b", design)
    if not top:
        raise ValueError("top-level charge_pump subcircuit missing")
    body = top.group(1)
    names, lines = [], []
    for line in body.splitlines():
        fields = line.split()
        if fields and fields[0][0].lower() in ("x", "c", "r") and "VIN" in fields[1:]:
            name = fields[0].lower()
            names.append(name)
            lines.append(f"Vmeter_{name} VIN feed_{name} 0")
            line = re.sub(r"\bVIN\b", "feed_" + name, line)
        lines.append(line)
    if not names:
        raise ValueError("no VIN ports were metered")
    return replace_one(design, body, "\n".join(lines) + "\n"), names


def fault_circuit(design: str, control: str | None) -> str:
    """Edit only the specified instance(s) in a diagnostic netlist copy."""
    if control is None:
        return design
    if control == "nc5":
        # Share every original subcircuit except the first main leg.
        leg = re.search(r"(?ms)^\.subckt cp_leg .*?^\.ends\s*$", design).group(0)
        mutant = replace_one(leg, ".subckt cp_leg ", ".subckt cp_leg_nc5 ")
        mutant = replace_one(mutant, "Xout fly gate out well ", "Xout fly gate out vin ")
        line = next(line for line in design.splitlines() if line.startswith("xleg1 "))
        design = replace_one(design, line, replace_one(line, " cp_leg", " cp_leg_nc5"))
        return design.rstrip() + "\n\n" + mutant + "\n"
    if control == "nc7":
        # The independent gate supply is present only in this planted fault.
        return replace_one(design, "Xprecharge VIN EN VOUT VSS ",
                           "Vstuck stuck VSS 5\nXprecharge VIN stuck VOUT VSS ")
    if control == "nc8":
        design = replace_one(design, "Xout fly gate out well ", "Xout fly vss out well ")
        match = re.search(r"(?m)^Xoff fly wait vss vss [^\n]*\n(?:^\+[^\n]*\n)*", design)
        if not match:
            raise ValueError("flying-node pull-down absent")
        return replace_one(design, match.group(), "")
    raise ValueError(f"unknown fault {control}")


def make(design: str, case: str, grid: str = "n0"):
    if grid != "n0" and case not in ("off", "discharge", "hold", "collapse"):
        raise ValueError("negative controls use the specified N0 point")
    if grid in ("p5", "hot") and case != "off":
        raise ValueError("the five-process and hot leakage conditions apply to SD.1")
    metered = []
    if case in ("off-branches", "off-equilibrium"):
        design, metered = meter_vin(design)
    if case == "nc5":
        _, manifest, deck = testbench(fault_circuit(design, case), prebias="zero", load_ma=10,
                                      external_nf=100, half=False, grid="n0", case="steady", reference_mv=1200)
        # The mutant leg's source is raw and its well is VIN. Ignore
        # startup even when the global extremum occurs before regulation.
        delta = "(v(xdut.raw)-v(vin))"
        outside = "(time lt 200.005u-1e-15)"
        manifest["measure"]["steady_leg1_source_well_v"] = (
            f"vecmax({delta}-(2*vecmax(abs({delta}))+1)*{outside})")
        manifest["checks"]["steady_leg1_source_well_v"] = {"max": 0, "description": "NC-5 signed steady-window peak"}
        description = "NC-5, full-load free output with leg one's output-switch well tied to VIN."
    else:
        hold = case in ("hold", "collapse", "nc8")
        loss = case in ("collapse", "nc8")
        fault = case if case in ("nc7", "nc8") else None
        _, manifest, deck = testbench(fault_circuit(design, fault), prebias="charged" if hold else "zero",
                                      load_ma=0, external_nf=100, half=False, grid="n0", case="start",
                                      reference_mv=1200)
        deck = replace_one(deck, "ven en 0 pwl(0 0 10n {vdd_val})",
                           "ven en 0 pwl(0 0 10n {vdd_val} 200.005u {vdd_val} 200.015u 0)")
        if loss:
            deck = replace_one(deck, "vin vin 0 {vdd_val}",
                               "vin vin 0 pwl(0 {vdd_val} 200.015u {vdd_val} 200.115u 0)")
        if hold:
            deck = replace_one(deck, "cload vout 0 100n", "vhold vout 0 5\n.save i(vhold)")
        if case == "discharge":
            deck = replace_one(deck, "cload vout 0 100n", "* only the captured on-die output capacitor")
        if case in ("off-load", "nc7"):
            deck += "rcontrol_load vout 0 100k\n"
        # The independent marker has no connection to a DUT net and makes the
        # late leakage window and 10 us discharge check land on saved samples.
        deck += "vwindow mark 0 pwl(0 0 210.01u 0 1100.01u 1 1200.01u 0)\n"
        manifest["analyses"] = ["tran 10n 1200.01u 0 10n"]
        m = manifest["measure"]
        c = manifest["checks"]
        c["end_s"]["min"] = .00120001
        distance = "abs(time - 1100.01u)"
        first = f"vecmin(vector(length(time)) + length(time)*({distance} ne vecmin({distance})))"
        last = "length(time)-1"
        duration = f"(time[{last}]-time[{first}])"
        m.update(off_start_error_s=f"vecmin({distance})", off_window_s=duration)
        c.update(off_start_error_s={"max": 1e-15}, off_window_s={"min": 100e-6-1e-15, "max": 100e-6+1e-15})
        def mean(signal):
            q = f"integ({signal})"
            return f"({q}[{last}] - {q}[{first}])/{duration}"
        m.update(off_vin_mean_draw_a=mean("-i(vin)"), off_out_mean_v=mean("v(vout)"),
                 off_reference_mean_draw_w=mean("-i(vreference)*v(vref)"))
        if metered:
            branches = [f"i(v.xdut.vmeter_{name})" for name in metered]
            deck += "\n".join(".save " + branch for branch in branches) + "\n"
            for name, branch in zip(metered, branches):
                m[f"off_feed_{name}_a"] = mean(branch)
            residual = "i(vin) + " + " + ".join(branches)
            m["off_kcl_error_a"] = f"abs({mean(residual)})"
            c["off_kcl_error_a"] = {"max": 1e-9, "description": "sum the VIN feeds against pin draw"}
            manifest["netlist_provenance"] = "schematic (zero-volt VIN current probes)"
        if hold:
            m["off_output_mean_draw_a"] = mean("-i(vhold)")
            c["off_output_mean_draw_a"] = {"min": -1e-6, "max": 1e-6, "description": "SD.2 held-output current"}
        elif case == "discharge":
            distance = "abs(time - 210.01u)"
            at = f"vecmin(vector(length(time)) + length(time)*({distance} ne vecmin({distance})))"
            m.update(discharge_sample_error_s=f"vecmin({distance})", discharge_v=f"v(vout)[{at}]")
            c["discharge_sample_error_s"] = {"max": 1e-15}
            # The spec uses a strict upper bound. Store an explicit indicator.
            m["discharged"] = f"v(vout)[{at}] lt 0.5"
            c["discharged"] = {"min": 1, "description": "SD.2 discharge below 0.5 V at 10 us"}
        else:
            c["off_vin_mean_draw_a"] = {"max": 1e-6, "description": "SD.1 N0 or NC-7 with 100 kohm"}
        description = {
            "off-equilibrium": "Natural DC equilibrium with EN held low, VOUT free and 100 nF external.",
            "off-branches": "SD.1, signed VIN current at each top-level consumer in the leakage window.",
            "off": "SD.1, free output and 100 nF external.", "discharge": "SD.2, free on-die capacitor.",
            "off-load": "NC-7 baseline, free 100 nF output loaded by 100 kohm.",
            "nc7": "NC-7, precharge gate held at 5 V with 100 kohm external load.",
            "hold": "SD.2, powered shutdown with output held at 5 V.",
            "collapse": "SD.2 / NC-8 baseline, loss of VIN with output held at 5 V.",
            "nc8": "NC-8, loss of VIN with output gates grounded and both flying-node pull-downs removed.",
        }[case]
    if case == "off-equilibrium":
        deck = replace_one(deck, "ven en 0 pwl(0 0 10n {vdd_val} 200.005u {vdd_val} 200.015u 0)", "ven en 0 0")
        deck, removed = re.subn(r"(?m)^\.ic v\(vout\)=[^\n]*\n\+ v\(xdut\.xwell\.ag1\)=[^\n]*\n", "", deck)
        if removed != 1:
            raise ValueError("expected the free-start initial conditions")
        del manifest["measure"]["well_at_enable_v"]
        del manifest["checks"]["off_vin_mean_draw_a"]
    if grid != "n0":
        manifest.update(corners=["mos"])
        if grid == "p5":
            manifest.update(temperatures_c=[27], supply_tolerance=0)
        else:
            manifest.update(temperatures_c=[125] if grid == "hot" else [-40, 27, 125], supply_tolerance=0.1)
        if case == "off" and grid == "hot":
            manifest["checks"]["off_vin_mean_draw_a"] = {"max": 5e-6, "description": "SD.1 proposed hot bound"}
        if case == "off" and grid == "p45":
            del manifest["checks"]["off_vin_mean_draw_a"]  # only the named SD.1 conditions carry a leakage grade
    slug = "converter-" + case + "-" + grid
    manifest.update(name=slug, description=description, claim=description + (" N0 condition only." if grid == "n0" else f" {grid} grid."))
    notes = manifest["evidence"]["notes"]
    if case in ("nc5", "nc7", "nc8"):
        manifest["netlist_provenance"] = "schematic (planted fault in xschem export)"
        notes[-1] = "Planted fault. Score the named control metric independently of other DUT misses."
    return slug, manifest, deck


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["nc5", "off", "off-branches", "off-equilibrium", "off-load", "nc7", "discharge", "hold", "collapse", "nc8"])
    parser.add_argument("--grid", choices=["n0", "p5", "hot", "p45"], default="n0")
    args = parser.parse_args()
    slug, manifest, deck = make((SIM.parent / "design/charge_pump.spice").read_text(), args.case, args.grid)
    write_bench(slug, manifest, deck)


if __name__ == "__main__":
    main()
