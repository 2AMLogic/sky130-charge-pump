#!/usr/bin/env python3
"""Generate the four well-bias testbenches (issue #34) from one circuit description.

    python3 sim/well-bias/gen.py          # rewrite sim/well-<scenario>/testbench/

A harness fragment cannot ``.include`` another file, so the four scenario
fragments are generated from this one source. Every candidate is its own copy
of the same served devices, driven by its own ideal copies of the same
waveforms. Ideal sources drive only rails, flying nodes and switch gates; no
well node is touched by anything but FETs, one capacitor and 0 V ammeters.
"""

from __future__ import annotations

import json
from pathlib import Path

SIM = Path(__file__).resolve().parent.parent

#: Candidate key -> one-line description (also printed by report.py).
CANDIDATES = {
    "tied": "control: n-well tied to VOUT",
    "xsel": "cross-coupled max(VIN, VOUT) selector, 2 PFET",
    "peak": "xsel plus flying-node peak trackers (PFET n_i -> well, gate n_other)",
    "hold": "peak trackers only, with diode-connected PFET backstops from VIN and VOUT",
    "pump": "ring-oscillator-driven cross-coupled auxiliary pump, 3-NFET clamp to VIN, "
            "diode-connected PFET backstop from VOUT",
}

VOUT = 5.0          # regulated output level, V
LIFT = 0.15         # flying node above VOUT while delivering, V
PERIOD = 100e-9     # flying-node switching period (10 MHz)
EDGE = 2e-9         # flying-node and switch-gate edge time
WELL_CAP = 2e-12    # extra well-node capacitance, F
SERIES_R = 5        # source resistance of every rail and flying-node source, ohm

#: Each scenario: end time, PWL breakpoints (time s, level) for the rails, the
#: flying-node low level, the flying-node high level and the clock enable, and
#: the averaging windows. A level is "vin" (the corner supply), a number of
#: volts, or "hi" (VOUT + LIFT).
HI = VOUT + LIFT
SCENARIOS = {
    "startup": {
        "text": "output pre-bias 0 V. VIN 0 to VIN in 200 ns (0-0.2 us); VOUT and flying nodes held "
                "0 V to 0.6 us; pre-charge 0 V to VIN in 400 ns (0.6-1.0 us); soft start VOUT VIN to "
                "5.0 V in 1 us (1.0-2.0 us) while the flying nodes switch between VIN and VOUT + 0.15 V "
                "(that high level ramping VIN to 5.15 V); hold to 2.5 us",
        "tstop": 2.5e-6,
        "vin": [(0, 0), (0.2e-6, "vin")],
        "vout": [(0, 0), (0.6e-6, 0), (1.0e-6, "vin"), (2.0e-6, VOUT)],
        "lo": [(0, 0), (0.6e-6, 0), (1.0e-6, "vin")],
        "hi": [(0, 0), (0.6e-6, 0), (1.0e-6, "vin"), (2.0e-6, HI)],
        "run": [(0, 0), (1.0e-6, 0), (1.001e-6, 1)],
        "quiet": (0.4e-6, 0.6e-6),
        "busy": (2.0e-6, 2.5e-6),
    },
    "steady": {
        "text": "output pre-bias 5.0 V, VIN constant; operating point with flying node 1 low (VIN) and "
                "node 2 high (5.15 V), clock stopped to 0.5 us, then flying nodes switch between VIN and "
                "5.15 V to 1.5 us",
        "tstop": 1.5e-6,
        "vin": [(0, "vin")],
        "vout": [(0, VOUT)],
        "lo": [(0, "vin")],
        "hi": [(0, "hi")],
        "run": [(0, 0), (0.5e-6, 0), (0.501e-6, 1)],
        "quiet": (0.3e-6, 0.5e-6),
        "busy": (0.9e-6, 1.5e-6),
    },
    "restart": {
        "text": "output held at 5.0 V throughout (pre-bias 5.0 V). Running to 0.3 us; clock stops; VIN "
                "and flying nodes fall to 0 V in 200 ns (0.3-0.5 us); off to 0.9 us; VIN returns in "
                "200 ns (0.9-1.1 us); restart pre-charge of flying nodes 0 V to VIN - 50 mV in 400 ns "
                "(1.3-1.7 us); switching from 1.9 us to 2.5 us",
        "tstop": 2.5e-6,
        "vin": [(0, "vin"), (0.3e-6, "vin"), (0.5e-6, 0), (0.9e-6, 0), (1.1e-6, "vin")],
        "vout": [(0, VOUT)],
        "lo": [(0, "vin"), (0.3e-6, "vin"), (0.5e-6, 0), (1.3e-6, 0), (1.7e-6, "vin-0.05"),
               (1.8e-6, "vin-0.05"), (1.85e-6, "vin")],
        "hi": [(0, "hi"), (0.3e-6, "hi"), (0.5e-6, 0), (1.3e-6, 0), (1.7e-6, "vin-0.05"),
               (1.8e-6, "vin-0.05"), (1.85e-6, "hi")],
        "run": [(0, 1), (0.3e-6, 1), (0.301e-6, 0), (1.9e-6, 0), (1.901e-6, 1)],
        # The ring oscillator makes a deck an order of magnitude slower, and the
        # pump already fails both bounds at every corner of start-up and collapse.
        "omit": ("pump",),
        "quiet": (0.7e-6, 0.9e-6),
        "busy": (2.0e-6, 2.5e-6),
    },
    "collapse": {
        "text": "output pre-bias 5.0 V, VIN constant. Running to 0.6 us; clock stops and VOUT falls "
                "5.0 V to 0 V in 200 ns (0.6-0.8 us), the flying nodes falling with it to 0 V; hold to "
                "1.4 us",
        "tstop": 1.4e-6,
        "vin": [(0, "vin")],
        "vout": [(0, VOUT), (0.6e-6, VOUT), (0.8e-6, 0)],
        "lo": [(0, "vin"), (0.6e-6, "vin"), (0.8e-6, 0)],
        "hi": [(0, "hi"), (0.6e-6, "hi"), (0.8e-6, 0)],
        "run": [(0, 1), (0.6e-6, 1), (0.601e-6, 0)],
        "quiet": (1.0e-6, 1.4e-6),
        "busy": (0.2e-6, 0.6e-6),
    },
}


def candidates(name: str) -> list[str]:
    """The candidates scenario ``name`` simulates."""
    return [k for k in CANDIDATES if k not in SCENARIOS[name].get("omit", ())]


def fet(name: str, kind: str, d: str, g: str, s: str, b: str, w: float, m: int = 1,
        l: float = 0.5) -> str:
    """One 5 V FET card with explicit 0.29 um diffusion stripes (the model's
    default diffusion area is zero, which would hide the junctions)."""
    area, perim = round(w * 0.29, 4), round(2 * (w + 0.29), 4)
    return (f"{name} {d} {g} {s} {b} sky130_fd_pr__{kind}fet_g5v0d10v5 w={w:g} l={l:g} "
            f"ad={area:g} as={area:g} pd={perim:g} ps={perim:g} m={m}")


def served(k: str) -> list[str]:
    """The PFETs every well has to serve: both output switches and the
    pre-charge device (held off, gate tied to the well). Bodies reach the well
    through one ammeter, so their junction current is read directly."""
    return [
        f"* served devices: 2 x 1000 um output switches, 1 x 1000 um pre-charge PFET (L = 0.5 um)",
        fet(f"xsw1_{k}", "p", f"n1_{k}", f"g1_{k}", f"o_{k}", f"b_{k}", 25, 40),
        fet(f"xsw2_{k}", "p", f"n2_{k}", f"g2_{k}", f"o_{k}", f"b_{k}", 25, 40),
        fet(f"xpre_{k}", "p", f"o_{k}", f"w_{k}", f"i_{k}", f"b_{k}", 25, 40),
        f"vab_{k} b_{k} w_{k} 0",
        f"cw_{k} w_{k} 0 {WELL_CAP:g}",
    ]


def pmos_feed(k: str, tag: str, source: str, gate: str, w: float, m: int = 1) -> list[str]:
    """A selector PFET from ``source`` to the well, with ammeters in the source
    lead (current drawn from that node) and the drain lead (current into the well)."""
    return [
        f"vas{tag}_{k} {source}_{k} s{tag}_{k} 0",
        fet(f"x{tag}_{k}", "p", f"d{tag}_{k}", f"{gate}_{k}", f"s{tag}_{k}", f"w_{k}", w, m),
        f"vaw{tag}_{k} d{tag}_{k} w_{k} 0",
    ]


def pump(k: str) -> list[str]:
    """Five-stage ring oscillator, two drivers in antiphase and a cross-coupled
    pump (NFET precharge from VIN, PFET transfer into the well), clamped to VIN
    by three diode-connected NFETs."""
    rail = f"r_{k}"
    lines = [f"vaosc_{k} i_{k} {rail} 0"]
    stages = [f"q{i}_{k}" for i in range(5)]
    for i, out in enumerate(stages):
        inp = stages[i - 1]
        lines += [fet(f"xrp{i}_{k}", "p", out, inp, rail, rail, 2, 1, 2),
                  fet(f"xrn{i}_{k}", "n", out, inp, "0", "0", 1, 1, 2),
                  f"cr{i}_{k} {out} 0 100f"]
    lines.append(f".ic v(q0_{k})=0")
    # da: buffer; db, then dc: two antiphase drivers of the pump capacitors
    for i, (out, inp, wp) in enumerate(((f"da_{k}", stages[4], 8), (f"db_{k}", f"da_{k}", 24),
                                         (f"dc_{k}", f"db_{k}", 24))):
        lines += [fet(f"xbp{i}_{k}", "p", out, inp, rail, rail, wp),
                  fet(f"xbn{i}_{k}", "n", out, inp, "0", "0", wp / 2)]
    lines += [f"cpu1_{k} p1_{k} db_{k} 1p", f"cpu2_{k} p2_{k} dc_{k} 1p"]
    for phase, other in (("1", "2"), ("2", "1")):
        node, gate = f"p{phase}_{k}", f"p{other}_{k}"
        lines += [fet(f"xpc{phase}_{k}", "n", rail, gate, node, "0", 10),
                  fet(f"xpo{phase}_{k}", "p", node, gate, f"t_{k}", f"w_{k}", 10)]
    lines.append(f"vawpump_{k} t_{k} w_{k} 0")
    upper = f"w_{k}"
    for i, lower in enumerate((f"m1_{k}", f"m2_{k}", f"cv_{k}")):
        lines.append(fet(f"xcl{i}_{k}", "n", upper, upper, lower, "0", 10))
        upper = lower
    lines.append(f"vacl_{k} cv_{k} {rail} 0")
    return lines


def candidate(k: str) -> list[str]:
    lines = [f"* ===== {k}: {CANDIDATES[k]} =====", *served(k)]
    if k == "tied":
        return lines + [f"vawtie_{k} o_{k} w_{k} 0"]
    if k in ("xsel", "peak"):
        lines += pmos_feed(k, "vin", "i", "o", 20)
        lines += pmos_feed(k, "vout", "o", "i", 20)
    if k in ("peak", "hold"):
        lines += pmos_feed(k, "n1", "n1", "n2", 25, 4)
        lines += pmos_feed(k, "n2", "n2", "n1", 25, 4)
    if k == "hold":
        lines += pmos_feed(k, "vin", "i", "w", 20)
    if k in ("hold", "pump"):
        lines += pmos_feed(k, "vout", "o", "w", 20)
    if k == "pump":
        lines += pump(k)
    return lines


def feeds(k: str) -> list[tuple[str, str]]:
    """``(label, ammeter)`` for each current into the well."""
    table = [("junctions of served devices", f"vab_{k}")]
    if k == "tied":
        return table + [("tie from VOUT", f"vawtie_{k}")]
    if k != "pump":
        table.append(("from VIN", f"vawvin_{k}"))
    table.append(("from VOUT", f"vawvout_{k}"))
    if k in ("peak", "hold"):
        table += [("from n1", f"vawn1_{k}"), ("from n2", f"vawn2_{k}")]
    if k == "pump":
        table.append(("from pump", f"vawpump_{k}"))
    return table


def draws(k: str) -> dict[str, list[str]]:
    """Supply -> signed ammeter terms of the current the well circuit draws."""
    if k == "tied":
        return {"vin": [], "vout": [f"i(vawtie_{k})"]}
    vin = [f"i(vaosc_{k})"] if k == "pump" else [f"i(vasvin_{k})"]
    return {"vin": vin, "vout": [f"i(vasvout_{k})"]}


def seconds(value: float) -> str:
    return f"{value * 1e9:.6g}n"


def pwl(points: list[tuple]) -> str:
    out = []
    for t, level in points:
        if level == "vin":
            text = "{vdd_val}"
        elif level == "vin-0.05":
            text = "{vdd_val-0.05}"
        elif level == "hi":
            text = f"{HI:g}"
        else:
            text = f"{level:g}"
        out.append(f"{seconds(t)} {text}")
    return "PWL(" + " ".join(out) + ")"


def fragment(name: str) -> str:
    s = SCENARIOS[name]
    half = PERIOD / 2
    lines = [
        f"* GENERATED by sim/well-bias/gen.py -- do not edit. Well-bias bench, scenario {name!r}.",
        f"* {s['text']}.",
        "* Prescribed waveforms (ideal): rails, flying nodes, switch gates. No ideal well drive.",
        f"vwvin wvin 0 {pwl(s['vin'])}",
        f"vwvout wvout 0 {pwl(s['vout'])}",
        f"vwlo lo 0 {pwl(s['lo'])}",
        f"vwhi hi 0 {pwl(s['hi'])}",
        f"vwrun run 0 {pwl(s['run'])}",
        f"* ck: 0 -> node 1 low; 1 -> node 1 high. Node 2 is its complement.",
        f"vwck ck 0 PULSE(0 1 {seconds(half)} {seconds(EDGE)} {seconds(EDGE)} "
        f"{seconds(half - EDGE)} {seconds(PERIOD)})",
        "* clock stopped: node 1 low and node 2 high (the operating point of a half cycle)",
        "bph1 ph1 0 v = 'v(ck) * v(run)'",
        "bph2 ph2 0 v = '1 - v(ck) * v(run)'",
    ]
    for k in candidates(name):
        lines += [
            "",
            f"rvi_{k} wvin i_{k} {SERIES_R}",
            f"rvo_{k} wvout o_{k} {SERIES_R}",
        ]
        for n in ("1", "2"):
            lines += [
                f"bn{n}_{k} fn{n}_{k} 0 v = 'v(lo) + (v(hi) - v(lo)) * v(ph{n})'",
                f"rn{n}_{k} fn{n}_{k} n{n}_{k} {SERIES_R}",
                # output switch on (gate 0 V) only while its node is delivering
                f"bg{n}_{k} g{n}_{k} 0 v = 'v(wvout) * (1 - v(ph{n}) * v(run))'",
            ]
        lines += candidate(k)
    return "\n".join(lines) + "\n"


def average(terms: list[str], window: tuple[float, float]) -> str:
    """Time average of a sum of currents over ``window`` (trapezoidal)."""
    total = " + ".join(terms)
    a, b = window
    mask = f"(time ge {a:g}) * (time le {b:g})"
    return f"integ(({total}) * {mask})[length(time)-1] / integ({mask})[length(time)-1]"


def manifest(name: str) -> dict:
    s = SCENARIOS[name]
    measure = {}
    for k in candidates(name):
        measure[f"{k}_well_max"] = f"vecmax(v(w_{k}))"
        measure[f"{k}_well_min"] = f"vecmin(v(w_{k}))"
        for label, meter in feeds(k):
            key = meter[: -len(k) - 1]
            measure[f"{k}_iw_{key}_peak"] = f"vecmax(abs(i({meter})))"
            measure[f"{k}_iw_{key}_avg"] = average([f"i({meter})"], (0, s["tstop"]))
        for supply, terms in draws(k).items():
            if not terms:
                continue
            for phase in ("quiet", "busy"):
                measure[f"{k}_i{supply}_{phase}"] = average(terms, s[phase])
    return {
        "name": f"well-{name}",
        "description": f"Well-bias selector candidates (issue #34), {name}: {s['text']}.",
        "netlist": f"well-{name}.spice",
        "analyses": [f"tran 1n {seconds(s['tstop'])} 0 5n"],
        "nominal_supply_v": 3.3,
        "supply_tolerance": 0.1,
        "temperatures_c": [-40, 27, 125],
        "corners": ["mos"],
        "measure": measure,
        "evidence": {
            "record_kind": "characterization",
            "data_provenance": "schematic-level ngspice transient with prescribed ideal rail, "
                               "flying-node and switch-gate waveforms; no pump performance claim",
        },
    }


def outputs() -> dict[Path, str]:
    out = {}
    for name in SCENARIOS:
        folder = SIM / f"well-{name}" / "testbench"
        out[folder / f"well-{name}.spice"] = fragment(name)
        out[folder / "tb.json"] = json.dumps(manifest(name), indent=2) + "\n"
    return out


if __name__ == "__main__":
    for path, text in outputs().items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        print(path.relative_to(SIM))
