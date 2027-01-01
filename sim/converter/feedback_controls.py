"""Full-converter regulation controls NC-3 at S4 and NC-6 at N0."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM))
from converter.bench import testbench, write_bench
from converter.controls import replace_one
from converter.handoff import first_index


def skip_measures():
    # Locate the first whole inhibited interval after the steady window starts.
    # A circuit which never skips or never resumes must not report a dwell.
    run = "v(xdut.run)"
    half = "0.5*v(vin)"
    active = f"(time ge 200.005u) * ({run} ge {half})"
    stopped = f"(time gt time[{first_index(active)}]) * ({run} lt {half})"
    off = first_index(stopped)
    resumed = f"(time gt time[{off}]) * ({run} ge {half})"
    on = first_index(resumed)
    result = {"skip_cycle_seen": f"vecmax({resumed})",
              "skip_begin_s": f"time[{off}]", "skip_end_s": f"time[{on}]",
              "skip_dwell_s": f"time[{on}]-time[{off}]"}
    for event, index in (("skip", off), ("resume", on)):
        result[f"out_at_{event}_v"] = f"v(vout)[{index}]"
        result[f"comparator_at_{event}_v"] = f"v(xdut.xcontrol.need)[{index}]"
    return result


def raised_divider(design: str) -> str:
    # The nominal divider has nineteen unit resistors over six. For a 10%
    # increase in Vfb/Vout the top needs 184/11 units (six / (six + 184/11)
    # = 0.264). Keep 16 units, then use eight in series with 11 units in
    # parallel in each one. Preserve the original lower trim and hysteresis.
    old = [line for line in design.splitlines() if line.startswith(("Xt17 ", "Xt18 ", "Xt19 "))]
    if len(old) != 3:
        raise ValueError("expected the final three matched units")
    unit = old[-1].split(" vss ", 1)[1]
    scaled = replace_one(unit, "mult=1 m=1", "mult=11 m=11")
    nodes = ["m16"] + [f"nc6_{n}" for n in range(1, 8)] + ["fb"]
    new = [f"Xnc6_{i} {a} {b} vss {scaled}" for i, (a, b) in enumerate(zip(nodes, nodes[1:]))]
    return replace_one(design, "\n".join(old), "\n".join(new))


def make(design: str, case: str):
    if case == "nc3":
        design = replace_one(design, "Xpermit_nb permit_mid need vlo ", "Xpermit_nb permit_mid vhi vlo ")
        design = replace_one(design, "Xpermit_pb stopped need vhi ", "Xpermit_pb stopped vhi vhi ")
        for leg in (1, 2):
            line = next(ln for ln in design.splitlines() if ln.startswith(f"xleg{leg} "))
            design = replace_one(design, line, replace_one(line, " plate well ", " VIN well "))
    if case == "nc6":
        design = raised_divider(design)
    _, manifest, deck = testbench(design, prebias="zero", load_ma=0, external_nf=100,
                                  half=False, case="steady", grid="n0", reference_mv=1200)
    manifest["measure"].update(skip_measures())
    s4 = case.startswith("nc3")
    if s4:
        manifest.update(corners=["ff"], temperatures_c=[-40], nominal_supply_v=3.63)
    slug = f"converter-{case}-{'s4' if s4 else 'n0'}"
    manifest.update(name=slug, claim="No-load steady-window regulation and transient ceiling at the control condition.")
    if case in ("nc3", "nc6"):
        manifest["netlist_provenance"] = "schematic (regulation negative control)"
        manifest["evidence"]["notes"].append(
            "NC-3 forces the request high and powers both main drivers from VIN." if s4
            else "NC-6 raises the nominal divider fraction from 0.240 to 0.264.")
    return slug, manifest, deck


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["nc3-active", "nc3", "nc6-active", "nc6"])
    case = parser.parse_args().case
    write_bench(*make((SIM.parent / "design/charge_pump.spice").read_text(), case))


if __name__ == "__main__":
    main()
