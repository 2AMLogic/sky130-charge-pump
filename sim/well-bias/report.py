#!/usr/bin/env python3
"""Grade the recorded well-bias runs (issue #34) from their kept evidence.

    python3 sim/well-bias/report.py          # rewrite sim/well-bias/results/

For each scenario this reads the newest record of ``sim/well-<scenario>/`` --
its netlist snapshot and the ``klt`` report kept in its ``corners/`` bundle --
and writes one CSV row per corner per candidate, plus ``summary.md``.
Candidate-well junction voltages are signed anode minus cathode (positive =
forward) and graded against 0 V. Well voltage and body reverse bias are
graded against 5.5 V.
"""

from __future__ import annotations

import csv
import io
import sys
from pathlib import Path

SIM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SIM))
sys.path.insert(0, str(SIM / "well-bias"))

import gen  # noqa: E402
from harness import batch, charge_pump, soa  # noqa: E402
from harness.report import reconcile_results  # noqa: E402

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


def point_values(k: str, inventory: soa.Inventory, extrema: dict, score: soa.SoaReport,
                 measured: dict[str, float]) -> dict[str, float]:
    """Every graded and reported number of candidate ``k`` at one corner."""
    values: dict[str, float] = {}
    reverse = 0.0  # MOS source/body and drain/body only; the well to substrate is well_max
    well_nets = {f"w_{k}", f"b_{k}"}
    terminals = {"vgs": 0.0, "vgd": 0.0, "vds": 0.0}
    served = {f"xsw1_{k}", f"xsw2_{k}", f"xpre_{k}"}
    for name, device in inventory.mos.items():
        if not name.endswith(f"_{k}"):
            continue
        for metric, junction in soa.junction_pairs(device, "0").items():
            if metric == "well_forward" or junction is None:
                continue
            lo, hi = voltage_span(extrema, *junction)
            reverse = max(reverse, -lo)
            if device.nets[3] in well_nets:
                terminal = "s" if metric == "vbs_forward" else "d"
                values[f"j_{name[:-len(k) - 1]}_{terminal}"] = hi
        if name not in served:
            for metric in terminals:
                terminals[metric] = max(terminals[metric], score.peaks[name][metric])
    values["j_substrate_well"] = -measured[f"{k}_well_min"]
    values["junction_worst"] = max(v for name, v in values.items() if name.startswith("j_"))
    values["well_max"] = measured[f"{k}_well_max"]
    values["body_reverse_max"] = reverse
    values.update({f"sel_{metric}": value for metric, value in terminals.items()})
    values["served_vgs_vgd_max"] = max(score.peaks[n][m] for n in served for m in ("vgs", "vgd"))
    values["served_vds_max"] = max(score.peaks[n]["vds"] for n in served)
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


def soa6_table(inventory: soa.Inventory, scores: dict[str, soa.SoaReport]) -> list[str]:
    """Per-device SOA.6 failures over a validated P45 grid. Both
    diffusions share one bound, so the terminal order does not affect a grade."""
    total = len(scores)
    rows = []
    for name in inventory.mos:
        corners = {corner: max(score.peaks[name]["vbs_reverse"], score.peaks[name]["vbd_reverse"])
                   for corner, score in scores.items()}
        failed = sum(value > soa.BODY_REVERSE_MAX_V for value in corners.values())
        if failed:
            worst_at = max(corners, key=corners.get)
            rows.append([name, f"{failed}/{total}", f"{corners[worst_at]:.3f} V ({worst_at})"])
    if not rows:
        return [f"SOA.6 passes for every MOSFET at all {total} corners.", ""]
    return ["SOA.6 by device (source- and drain-to-body reverse bias <= 5.5 V). Unlisted devices pass "
            "at every corner.", "",
            *table(["device", "failing corners", "largest peak (corner)"], rows)]


def latest_record(scenario: str) -> str | None:
    records = sorted((SIM / f"well-{scenario}" / "records").glob("*.md"))
    return records[-1].stem if records else None


def read_record(scenario: str, record: str) -> tuple[soa.TerminalPairs, dict[str, dict[str, float]]]:
    """Read the frozen netlist and require a usable simulation at each P45 point."""
    experiment = SIM / f"well-{scenario}"
    netlist = (experiment / "netlist-snapshots" / f"{record}.spice").read_text()
    pairs = soa.TerminalPairs.of(soa.inventory(netlist))
    found = sorted((experiment / "corners" / record).rglob("report.json"))
    if len(found) != 1:
        raise SystemExit(f"{record}: expected one kept klt report, found {len(found)}")
    grid = charge_pump.SKY130_45_GRID
    measure_names = (*gen.manifest(scenario)["measure"], *pairs.measures)
    try:
        results = batch.parse_report_results(grid, batch.read_json(found[0]), measure_names)
    except batch.BatchError as exc:
        raise SystemExit(f"{record}: {exc}") from exc
    coverage = reconcile_results(grid, results)
    if not coverage["complete"]:
        raise SystemExit(f"{record}: incomplete P45 evidence: " + "; ".join(coverage["problems"]))
    for result in results:
        if result.status != "ok":
            raise SystemExit(f"{record}: {result.point.corner_id}: {result.message}")
    corners = {result.point.corner_id: result.measurements for result in results}
    return pairs, dict(sorted(corners.items()))


def load_scenario(scenario: str, record: str) -> tuple[dict[str, dict[str, dict[str, float]]], list[str]]:
    """Grade the candidate data and the per-device SOA.6 table from the same scores."""
    pairs, measurements = read_record(scenario, record)
    candidates = gen.candidates(scenario)
    corners = {}
    scores = {}
    for corner, measured in measurements.items():
        extrema = pairs.extrema(measured)
        score = soa.score(pairs.inventory, extrema)
        scores[corner] = score
        corners[corner] = {k: point_values(k, pairs.inventory, extrema, score, measured) for k in candidates}
    return corners, soa6_table(pairs.inventory, scores)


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
             "The 0 V check covers the diffusion junctions on the candidate well and its junction "
             "to the substrate. Junction voltage is anode minus cathode (positive = forward). "
             "A positive peak there is an SOA.2 miss in the fragment. Full SOA.2 grading requires "
             "the signed peak at every junction in the converter.", "",
             "`highest well` is the well-to-substrate reverse voltage. `largest body reverse` is the "
             "SOA.6 quantity, MOSFET source- and drain-to-body only. The 5.5 V pass column requires both. "
             "Peak values are the worst over 45 corners. Issues #34 (well bias) and #3 "
             "(converter schematic) track the repairs.", ""]
    checks = ("junction", "well", "soa1")
    failed_checks: dict[str, set[str]] = {}
    for scenario, (record, corners, soa6_rows) in data.items():
        lines += [f"## {scenario} (record `{record}`)", "", gen.SCENARIOS[scenario]["text"] + ".", ""]
        ran = gen.candidates(scenario)
        omitted = [k for k in gen.CANDIDATES if k not in ran]
        if omitted:
            lines += [f"**Not simulated in this scenario: {', '.join(omitted)}.**", ""]
        rows = []
        for k in ran:
            grades = [bounds(c[k]) for c in corners.values()]
            passed = {b: sum(grade[b] for grade in grades) for b in checks}
            failed_checks.setdefault(k, set()).update(b for b in checks if passed[b] < len(grades))
            junction, at = worst(corners, k, "junction_worst")
            name = max((v, n) for n, v in corners[at][k].items() if n.startswith("j_"))[1]
            well, well_at = worst(corners, k, "well_max")
            rev, rev_at = worst(corners, k, "body_reverse_max")
            rows.append([k, f"{volts(junction)} ({name[2:]}, {at})", f"{passed['junction']}/45",
                         f"{well:.3f} V ({well_at})", f"{rev:.3f} V ({rev_at})",
                         f"{passed['well']}/45",
                         f"{passed['soa1']}/45"])
        lines += table(["candidate", "worst candidate-well junction (which, corner)",
                        "candidate-well junction pass", "highest well",
                        "largest body reverse", "5.5 V pass", "SOA.1 pass"], rows)
        lines += soa6_rows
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
        lines += [f"Control (`tied`) fails the 0 V candidate-well junction check at {len(failing)}/45 corners: "
                  + ("all 45." if not passing else ", ".join(failing) + "."), ""]
    missing = [s for s in gen.SCENARIOS if s not in data]
    lines += ["## Verdict", "",
              "Pass means all 45 corners of every scenario the candidate was simulated in meet the bound.", ""]
    if missing:
        lines += [f"**No record yet for: {', '.join(missing)}.**", ""]
    rows = []
    both = []
    for k, circuit in gen.CANDIDATES.items():
        if k not in failed_checks:
            rows.append([k, circuit, *("untested" for _ in checks)])
            continue
        failures = failed_checks[k]
        rows.append([k, circuit, *("**fail**" if b in failures else "pass" for b in checks)])
        if "junction" not in failures and "well" not in failures:
            both.append(k)
    lines += table(["candidate", "circuit", "candidate-well junctions <= 0 V",
                    "well and reverse <= 5.5 V", "SOA.1"], rows)
    if both:
        lines += ["Meets both well-bias limits: " + ", ".join(both) + ".", ""]
    elif failed_checks:
        lines += ["**No selector tried meets both well-bias limits.**", ""]
    else:
        lines += ["**No candidates tested.**", ""]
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
    data = {scenario: (record, *load_scenario(scenario, record)) for scenario in gen.SCENARIOS
            if (record := latest_record(scenario)) is not None}
    RESULTS.mkdir(exist_ok=True)
    for scenario, (_, corners, _) in data.items():
        (RESULTS / f"{scenario}.csv").write_text(as_csv(corners))
    (RESULTS / "summary.md").write_text(summarize(data))
    print(RESULTS / "summary.md")


if __name__ == "__main__":
    main()
