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
from dataclasses import dataclass
from pathlib import Path

SIM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SIM))
sys.path.insert(0, str(SIM / "well-bias"))

import gen  # noqa: E402
from harness import soa  # noqa: E402

RESULTS = SIM / "well-bias" / "results"
JUNCTION_MAX_V = 0.0
WELL_MAX_V = 5.5


def voltage_span(extrema: dict, a: str, b: str) -> tuple[float, float]:
    """Recorded minimum and maximum of V(a) − V(b)."""
    if a == b:
        return (0.0, 0.0)
    key = soa.pair_key(a, b)
    lo, hi = extrema[key]
    return (lo, hi) if key == (a, b) else (-hi, -lo)


def point_values(k: str, inventory: soa.Inventory, pairs: soa.TerminalPairs,
                 measured: dict[str, float]) -> dict[str, float]:
    """Every graded and reported number of candidate ``k`` at one corner."""
    extrema = pairs.extrema(measured)
    report = soa.score(inventory, extrema)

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
            lo, hi = voltage_span(extrema, *junction)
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
        "soa1": (max(values["sel_vgs"], values["sel_vgd"], values["served_vgs_vgd_max"]) <= soa.GATE_OXIDE_MAX_V
                 and max(values["sel_vds"], values["served_vds_max"]) <= soa.DRAIN_MAX_V),
    }


@dataclass(frozen=True)
class Soa6Bounds:
    """Bounds on peak electrical-source reverse bias and the exact electrical-drain peak."""

    source_lower: float
    source_upper: float
    drain_peak: float


def soa6_bounds(inventory: soa.Inventory, extrema: dict) -> dict[str, Soa6Bounds]:
    out = {}
    for name, device in inventory.mos.items():
        drain, _, source, body = device.nets
        nmos = soa.polarity(device.model) == "nmos"

        def reverse_span(a: str, b: str) -> tuple[float, float]:
            return voltage_span(extrema, a, b) if nmos else voltage_span(extrema, b, a)

        s_min, s_max = reverse_span(source, body)
        d_min, d_max = reverse_span(drain, body)
        ds_min, ds_max = reverse_span(drain, source)

        # At the netlist source peak, D is at least S + min(D-S). At the
        # drain peak, S is at least D - max(D-S). Each diffusion also has
        # its own measured floor.
        d_at_s_peak = max(d_min, s_max + ds_min)
        s_at_d_peak = max(s_min, d_max - ds_max)
        # The lesser diffusion can never exceed the smaller individual
        # peak. Apply that cap to the lower bound too: the recorded pair
        # extrema are rounded independently. The larger peak is exact to
        # the precision of the record, regardless of terminal ordering.
        source_upper = min(s_max, d_max)
        source_lower = min(source_upper, max(d_at_s_peak, s_at_d_peak))
        out[name] = Soa6Bounds(source_lower, source_upper, max(s_max, d_max))
    return out


def soa6_row(name: str, corners: dict[str, Soa6Bounds]) -> list[str]:
    def failing_voltage(value: float, limit: float) -> str:
        # Keep a small violation visible when five decimal places show the limit.
        return f"{value:.5f}" if round(value, 5) > limit else str(value)

    source_fail = {at: p.source_lower for at, p in corners.items() if p.source_lower > soa.BODY_REVERSE_MAX_V}
    drain_fail = {at: p.drain_peak for at, p in corners.items() if p.drain_peak > soa.DRAIN_BODY_REVERSE_MAX_V}
    failed = len(source_fail.keys() | drain_fail.keys())
    passed = sum(p.source_upper <= soa.BODY_REVERSE_MAX_V and p.drain_peak <= soa.DRAIN_BODY_REVERSE_MAX_V
                 for p in corners.values())
    total = len(corners)
    source_evidence = drain_evidence = "—"
    if source_fail:
        worst = max(source_fail, key=source_fail.get)
        low = failing_voltage(min(source_fail.values()), soa.BODY_REVERSE_MAX_V)
        high = failing_voltage(source_fail[worst], soa.BODY_REVERSE_MAX_V)
        source_evidence = f"{len(source_fail)} ({low}–{high} V, worst at {worst})"
    if drain_fail:
        worst = max(drain_fail, key=drain_fail.get)
        peak = failing_voltage(drain_fail[worst], soa.DRAIN_BODY_REVERSE_MAX_V)
        drain_evidence = f"{len(drain_fail)} ({peak} V at {worst})"
    return [name, f"{passed}/{total}", f"{failed}/{total}", f"{total - passed - failed}/{total}",
            source_evidence, drain_evidence]


def soa6_table(scenario: str, record: str) -> list[str]:
    """Per-device SOA.6 attribution over the corners of one retained record."""
    inventory, measurements = read_record(scenario, record)
    pairs = soa.TerminalPairs.of(inventory)
    by_device: dict[str, dict[str, Soa6Bounds]] = {name: {} for name in inventory.mos}
    for corner, measured in measurements.items():
        for name, bounds in soa6_bounds(inventory, pairs.extrema(measured)).items():
            by_device[name][corner] = bounds
    # Include proven passes whose larger diffusion peak crosses the source limit.
    rows = [soa6_row(name, corners) for name, corners in by_device.items()
            if any(p.drain_peak > soa.BODY_REVERSE_MAX_V for p in corners.values())]
    if not rows:
        return [f"SOA.6 passes for every MOSFET at all {len(measurements)} corners. "
                "Both diffusions stay within 5.5 V.", ""]
    return ["SOA.6 by device. Unlisted devices pass with both diffusions within 5.5 V. "
            "The electrical source is the less reverse-biased diffusion at each instant. "
            "A source failure proves both exceed 5.5 V together. A drain failure needs either "
            "diffusion to exceed 10.5 V. Each failing corner counts once. Unresolved corners "
            "need simultaneous voltages to settle the source limit.", "",
            *table(["device", "pass", "fail", "unresolved", "source failures (lower-bound range, worst corner)",
                    "drain failures (largest peak, corner)"], rows)]


def latest_record(scenario: str) -> str:
    records = sorted((SIM / f"well-{scenario}" / "records").glob("*.md"))
    if not records:
        raise SystemExit(f"well-{scenario}: no record")
    return records[-1].stem


def read_record(scenario: str, record: str) -> tuple[soa.Inventory, dict[str, dict[str, float]]]:
    """Read one netlist and the 45 sets of measurements that belong to it."""
    experiment = SIM / f"well-{scenario}"
    netlist = (experiment / "netlist-snapshots" / f"{record}.spice").read_text()
    inventory = soa.inventory(netlist)
    found = sorted((experiment / "corners" / record).rglob("report.json"))
    if len(found) != 1:
        raise SystemExit(f"{record}: expected one kept klt report, found {len(found)}")
    corners = {}
    for corner in json.loads(found[0].read_text())["corners"]:
        measured = {m["name"].removeprefix("m_"): m["value"] for m in corner["measurements"]}
        identity = (f"{corner['process']}_{float(corner['temperature_c']):g}c_"
                    f"{float(corner['params']['vdd_val']):.2f}v")
        if identity in corners:
            raise SystemExit(f"{record}: duplicate corner {identity}")
        corners[identity] = measured
    if len(corners) != 45:
        raise SystemExit(f"{record}: {len(corners)} corners, expected 45")
    return inventory, dict(sorted(corners.items()))


def load_scenario(scenario: str) -> tuple[str, dict[str, dict[str, dict[str, float]]]]:
    """``(record id, {corner id: {candidate: values}})``."""
    record = latest_record(scenario)
    inventory, measurements = read_record(scenario, record)
    pairs = soa.TerminalPairs.of(inventory)
    return record, {corner: {k: point_values(k, inventory, pairs, measured) for k in gen.candidates(scenario)}
                    for corner, measured in measurements.items()}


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
        lines += ["SOA.1 terminal peaks (V) for selector and served devices. `tied` has no selector devices.", ""]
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
