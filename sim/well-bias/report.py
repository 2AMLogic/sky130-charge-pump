#!/usr/bin/env python3
"""Grade the recorded well-bias runs (issue #34) from their kept evidence.

    python3 sim/well-bias/report.py          # rewrite sim/well-bias/results/

For each scenario this reads the newest record of ``sim/well-<scenario>/`` --
its netlist snapshot and the ``klt`` report kept in its ``corners/`` bundle --
and writes one CSV row per corner per candidate, plus ``summary.md``.
Junction voltages are signed anode minus cathode (positive = forward), graded
against 0 V; well voltage and body reverse bias against 5.5 V.
"""

from __future__ import annotations

import csv
import io
import json
import sys
from pathlib import Path

SIM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SIM))
sys.path.insert(0, str(SIM / "well-bias"))

import gen  # noqa: E402
from harness import soa  # noqa: E402

RESULTS = SIM / "well-bias" / "results"
JUNCTION_MAX_V = 0.0
WELL_MAX_V = 5.5


def point_values(k: str, inventory: soa.Inventory, pairs: soa.TerminalPairs,
                 measured: dict[str, float]) -> dict[str, float]:
    """Every graded and reported number of candidate ``k`` at one corner."""
    extrema = pairs.extrema(measured)
    report = soa.score(inventory, extrema)

    def span(a: str, b: str) -> tuple[float, float]:
        if a == b:
            return (0.0, 0.0)
        lo, hi = extrema[soa.pair_key(a, b)]
        return (lo, hi) if soa.pair_key(a, b) == (a, b) else (-hi, -lo)

    values: dict[str, float] = {}
    reverse = measured[f"{k}_well_max"]  # well against the p-substrate
    well_nets = {f"w_{k}", f"b_{k}"}
    terminals = {"vgs": 0.0, "vgd": 0.0, "vds": 0.0}
    served = {f"xsw1_{k}", f"xsw2_{k}", f"xpre_{k}"}
    sides = {"s": 0.0, "d": 0.0}  # reverse bias by netlist terminal
    for name, device in inventory.mos.items():
        if not name.endswith(f"_{k}"):
            continue
        for metric, junction in soa.junction_pairs(device, "0").items():
            if metric == "well_forward" or junction is None:
                continue
            lo, hi = span(*junction)
            reverse = max(reverse, -lo)
            side = "s" if metric == "vbs_forward" else "d"
            sides[side] = max(sides[side], -lo)
            if device.nets[3] in well_nets:
                terminal = "s" if metric == "vbs_forward" else "d"
                values[f"j_{name[:-len(k) - 1]}_{terminal}"] = hi
        if name not in served:
            for metric in terminals:
                terminals[metric] = max(terminals[metric], report.peaks[name][metric])
    values["j_substrate_well"] = -measured[f"{k}_well_min"]
    values["junction_worst"] = max(v for name, v in values.items() if name.startswith("j_"))
    values["well_max"] = measured[f"{k}_well_max"]
    values["body_reverse_max"] = reverse
    values["source_reverse_max"] = sides["s"]
    values["drain_reverse_max"] = sides["d"]
    values.update({f"sel_{metric}": value for metric, value in terminals.items()})
    values["served_vgs_vgd_max"] = max(report.peaks[n][m] for n in served for m in ("vgs", "vgd"))
    values["served_vds_max"] = max(report.peaks[n]["vds"] for n in served)
    for _, meter in gen.feeds(k):
        key = f"{k}_iw_{meter[: -len(k) - 1]}"
        label = meter[: -len(k) - 1]
        values[f"iw_{label}_peak"] = measured[f"{key}_peak"]
        values[f"iw_{label}_avg"] = measured[f"{key}_avg"]
    for supply, terms in gen.draws(k).items():
        for phase in ("quiet", "busy"):
            values[f"i_{supply}_{phase}"] = measured[f"{k}_i{supply}_{phase}"] if terms else 0.0
    return values


def bounds(values: dict[str, float]) -> dict[str, bool]:
    return {
        "junction": values["junction_worst"] <= JUNCTION_MAX_V,
        "well": values["well_max"] <= WELL_MAX_V and values["body_reverse_max"] <= WELL_MAX_V,
        "soa1": (values["sel_vgs"] <= soa.GATE_OXIDE_MAX_V and values["sel_vgd"] <= soa.GATE_OXIDE_MAX_V
                 and values["sel_vds"] <= soa.DRAIN_MAX_V),
    }


def soa6_bounds(inventory: soa.Inventory, extrema: dict) -> dict[str, tuple[float, float]]:
    """``device -> (proven, peak)`` body reverse bias of every MOSFET.

    SOA.6 takes the less reverse-biased diffusion as the source, so a source
    bound of 5.5 V is broken when *both* diffusions exceed it at one instant.
    The extrema carry no times, but when one diffusion is at its peak the other
    is at least that peak minus the recorded maximum of the difference between
    them. ``proven`` is the larger of the two such lower bounds; ``peak`` is
    the larger of the two peaks. ``proven > 5.5`` or ``peak > 10.5`` is a
    violation under either terminal ordering; otherwise ``peak > 5.5`` is
    unresolved, not a pass.
    """
    def span(a: str, b: str) -> tuple[float, float]:
        if a == b:
            return (0.0, 0.0)
        lo, hi = extrema[soa.pair_key(a, b)]
        return (lo, hi) if soa.pair_key(a, b) == (a, b) else (-hi, -lo)

    out: dict[str, tuple[float, float]] = {}
    for name, device in inventory.mos.items():
        drain, _, source, body = device.nets
        sign = 1.0 if soa.polarity(device.model) == "nmos" else -1.0

        def above(a: str, b: str) -> float:
            """Maximum of how much more reverse biased ``a`` is than ``b``."""
            return span(a, b)[1] if sign > 0 else span(b, a)[1]

        lower, peaks = [], []
        for one, other in ((source, drain), (drain, source)):
            peak = above(one, body)
            peaks.append(peak)
            lower.append(min(peak, peak - above(one, other)))
        out[name] = (max(lower), max(peaks))
    return out


def soa6_table(scenario: str, record: str) -> list[str]:
    """Per-device SOA.6 attribution over the 45 corners of one record."""
    experiment = SIM / f"well-{scenario}"
    inventory = soa.inventory((experiment / "netlist-snapshots" / f"{record}.spice").read_text())
    pairs = soa.TerminalPairs.of(inventory)
    report = next((experiment / "corners" / record).rglob("report.json"))
    found: dict[str, list[tuple[float, float, str]]] = {}
    for corner in json.loads(report.read_text())["corners"]:
        measured = {m["name"].removeprefix("m_"): m["value"] for m in corner["measurements"]}
        identity = (f"{corner['process']}_{float(corner['temperature_c']):g}c_"
                    f"{float(corner['params']['vdd_val']):.2f}v")
        for name, (proven, peak) in soa6_bounds(inventory, pairs.extrema(measured)).items():
            found.setdefault(name, []).append((proven, peak, identity))
    rows = []
    for name, points in found.items():
        failed = [(p, at) for p, peak, at in points
                  if p > soa.BODY_REVERSE_MAX_V or peak > soa.DRAIN_BODY_REVERSE_MAX_V]
        unresolved = sum(peak > soa.BODY_REVERSE_MAX_V for _, peak, _ in points) - len(failed)
        if not failed and not unresolved:
            continue
        worst_proven = max(failed, default=None)
        rows.append([name, f"{len(failed)}/45",
                     f"{worst_proven[0]:.3f} V ({worst_proven[1]})" if failed else "-",
                     f"{min(p for p, _ in failed):.5f} V" if failed else "-",
                     f"{unresolved}/45"])
    if not rows:
        return ["SOA.6: every MOSFET body junction stays within 5.5 V at all 45 corners.", ""]
    return ["SOA.6 by netlist device (devices not listed stay within 5.5 V at all 45 corners). A proven "
            "failure has both diffusions above 5.5 V at one instant, so it holds under either terminal "
            "ordering; the lower-bound columns are the reverse bias both are shown to reach. An unresolved "
            "corner is neither a proven failure nor a pass.", "",
            *table(["device", "proven failures", "largest proven bound (corner)",
                    "smallest proven bound among failures", "unresolved"], rows)]


def latest_record(scenario: str) -> str:
    records = sorted((SIM / f"well-{scenario}" / "records").glob("*.md"))
    if not records:
        raise SystemExit(f"well-{scenario}: no record")
    return records[-1].stem


def load_scenario(scenario: str) -> tuple[str, dict[str, dict[str, dict[str, float]]]]:
    """``(record id, {corner id: {candidate: values}})``."""
    experiment = SIM / f"well-{scenario}"
    record = latest_record(scenario)
    netlist = (experiment / "netlist-snapshots" / f"{record}.spice").read_text()
    inventory = soa.inventory(netlist)
    pairs = soa.TerminalPairs.of(inventory)
    found = sorted((experiment / "corners" / record).rglob("report.json"))
    if len(found) != 1:
        raise SystemExit(f"{record}: expected one kept klt report, found {len(found)}")
    corners = {}
    for corner in json.loads(found[0].read_text())["corners"]:
        measured = {m["name"].removeprefix("m_"): m["value"] for m in corner["measurements"]}
        identity = (f"{corner['process']}_{float(corner['temperature_c']):g}c_"
                    f"{float(corner['params']['vdd_val']):.2f}v")
        corners[identity] = {k: point_values(k, inventory, pairs, measured)
                             for k in gen.candidates(scenario)}
    if len(corners) != 45:
        raise SystemExit(f"{record}: {len(corners)} corners, expected 45")
    return record, dict(sorted(corners.items()))


def table(header: list[str], rows: list[list[str]]) -> list[str]:
    return ["| " + " | ".join(header) + " |", "|" + "---|" * len(header),
            *("| " + " | ".join(row) + " |" for row in rows), ""]


def volts(value: float) -> str:
    return f"{value * 1000:+.1f} mV" if abs(value) < 1 else f"{value:+.3f} V"


def amps(value: float) -> str:
    for scale, unit in ((1e-3, "mA"), (1e-6, "uA"), (1e-9, "nA")):
        if abs(value) >= scale:
            return f"{value / scale:.3g} {unit}"
    return f"{value / 1e-12:.3g} pA"


def worst(corners: dict, k: str, key: str) -> tuple[float, str]:
    return max((c[k][key], name) for name, c in corners.items())


def summarize(data: dict) -> str:
    lines = ["# Well-bias selector results (issue #34)", "",
             "GENERATED by `python3 sim/well-bias/report.py`; see `../README.md` for the bench.", "",
             "Junction voltage is anode minus cathode (positive = forward), bound <= 0 V. Well voltage "
             "and body reverse bias, bound <= 5.5 V. Every figure is the worst over 45 corners.", "",
             "The 5.5 V pass is issue #34's bound, not spec SOA.6. The source and drain columns follow "
             "netlist terminal order, so they do not say which diffusion was the electrical source "
             "at the peak. `largest body reverse` also covers the well-to-substrate junction.", ""]
    for scenario, (record, corners) in data.items():
        lines += [f"## {scenario} (record `{record}`)", "", gen.SCENARIOS[scenario]["text"] + ".", ""]
        ran = gen.candidates(scenario)
        omitted = [k for k in gen.CANDIDATES if k not in ran]
        if omitted:
            lines += [f"**Not simulated in this scenario: {', '.join(omitted)}.**", ""]
        rows = []
        for k in ran:
            passed = {b: sum(bounds(c[k])[b] for c in corners.values()) for b in ("junction", "well", "soa1")}
            junction, at = worst(corners, k, "junction_worst")
            name = max((v, n) for n, v in corners[at][k].items() if n.startswith("j_"))[1]
            well, well_at = worst(corners, k, "well_max")
            rev, rev_at = worst(corners, k, "body_reverse_max")
            src, src_at = worst(corners, k, "source_reverse_max")
            drn, drn_at = worst(corners, k, "drain_reverse_max")
            rows.append([k, f"{volts(junction)} ({name[2:]}, {at})", f"{passed['junction']}/45",
                         f"{well:.3f} V ({well_at})", f"{rev:.3f} V ({rev_at})",
                         f"{src:.3f} V ({src_at})", f"{drn:.3f} V ({drn_at})", f"{passed['well']}/45",
                         f"{passed['soa1']}/45"])
        lines += table(["candidate", "worst junction (which, corner)", "junction pass", "highest well",
                        "largest body reverse", "of which netlist source-to-body",
                        "netlist drain-to-body", "5.5 V pass", "SOA.1 pass"], rows)
        lines += soa6_table(scenario, record)
        rows = [[k, *(f"{worst(corners, k, m)[0]:.3f}" for m in
                      ("sel_vgs", "sel_vgd", "sel_vds", "served_vgs_vgd_max", "served_vds_max"))]
                for k in ran]
        lines += ["Terminal voltages, V (selector devices; `tied` has none; served devices for reference):", ""]
        lines += table(["candidate", "selector VGS", "selector VGD", "selector VDS",
                        "served VGS/VGD", "served VDS"], rows)
        lines += ["Current into the well, per feed (largest over corners of the absolute peak and of "
                  "the whole-run mean):", ""]
        rows = []
        for k in ran:
            for label, meter in gen.feeds(k):
                key = meter[: -len(k) - 1]
                mean = max((c[k][f"iw_{key}_avg"] for c in corners.values()), key=abs)
                rows.append([k, label, amps(worst(corners, k, f"iw_{key}_peak")[0]), amps(mean)])
        lines += table(["candidate", "feed", "peak", "mean"], rows)
        lines += ["Current the well circuit draws from each supply (positive = drawn; value of largest "
                  "magnitude over corners). `quiet` is the window with no switching, `busy` with "
                  f"switching: {gen.SCENARIOS[scenario]['quiet']} s and {gen.SCENARIOS[scenario]['busy']} s.", ""]
        rows = [[k, *(amps(max((c[k][f"i_{s}_{p}"] for c in corners.values()), key=abs))
                      for s in ("vin", "vout") for p in ("quiet", "busy"))] for k in ran]
        lines += table(["candidate", "VIN quiet", "VIN busy", "VOUT quiet", "VOUT busy"], rows)
        failing = [name for name, c in corners.items() if not bounds(c["tied"])["junction"]]
        passing = [name for name in corners if name not in failing]
        lines += [f"Control (`tied`) fails the 0 V junction check at {len(failing)}/45 corners: "
                  + ("all 45." if not passing else ", ".join(failing) + "."), ""]
    missing = [s for s in gen.SCENARIOS if s not in data]
    lines += ["## Verdict", "",
              "Pass means all 45 corners of every scenario the candidate was simulated in meet the bound.", ""]
    if missing:
        lines += [f"**No record yet for: {', '.join(missing)}.**", ""]
    rows = []
    for k in gen.CANDIDATES:
        ok = {b: all(bounds(c[k])[b] for _, corners in data.values() for c in corners.values() if k in c)
              for b in ("junction", "well", "soa1")}
        rows.append([k, gen.CANDIDATES[k], *("pass" if ok[b] else "**fail**" for b in ok)])
    lines += table(["candidate", "circuit", "junctions <= 0 V", "well and reverse <= 5.5 V", "SOA.1"], rows)
    both = [k for k in gen.CANDIDATES
            if all(bounds(c[k])["junction"] and bounds(c[k])["well"]
                   for _, corners in data.values() for c in corners.values() if k in c)]
    lines += ["**No selector tried meets both limits.**" if not both
              else "Meets both limits: " + ", ".join(both) + ".", ""]
    return "\n".join(lines)


def as_csv(corners: dict) -> str:
    fields: list[str] = []
    for per_candidate in next(iter(corners.values())).values():
        fields += [name for name in per_candidate if name not in fields]
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["corner", "candidate", "junction_pass", "well_pass", "soa1_pass", *fields])
    for name, per in corners.items():
        for k, values in per.items():
            writer.writerow([name, k, *(int(v) for v in bounds(values).values()),
                             *(f"{values[f]:.6g}" if f in values else "" for f in fields)])
    return out.getvalue()


def main() -> None:
    data = {scenario: load_scenario(scenario) for scenario in gen.SCENARIOS
            if any((SIM / f"well-{scenario}" / "records").glob("*.md"))}
    RESULTS.mkdir(exist_ok=True)
    for scenario, (_, corners) in data.items():
        (RESULTS / f"{scenario}.csv").write_text(as_csv(corners))
    (RESULTS / "summary.md").write_text(summarize(data))
    print(RESULTS / "summary.md")


if __name__ == "__main__":
    main()
