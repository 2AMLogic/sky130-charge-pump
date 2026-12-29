"""Write RESULTS.md from the newest record of each fb-comparator bench.

    python3 fb-comparator/reduce.py          # from sim/

Reads only committed evidence: each record bundle's ``report.json`` and the
manifest and netlist frozen beside it, which must still be the live ones. It grades nothing the records did not:
limits are the manifests' own, all PROPOSED (PR #7, unratified) or bench
validity.
"""

import json
import sys
from pathlib import Path

SIM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SIM))

from harness import batch, charge_pump, report  # noqa: E402
from harness.runner import parse_measurements  # noqa: E402
from harness.testbench import load  # noqa: E402

CLEAN, SLOW, FAULT = "fb-comparator", "fb-comparator-slow", "fb-comparator-fault"


def latest(slug):
    """``(record id, {corner_id: measurements}, {corner_id: soa report})``."""
    record = sorted((SIM / slug / "records").glob("*.md"))[-1].stem
    bundle = SIM / slug / "corners" / record
    reports = list(bundle.rglob("report.json"))
    if len(reports) != 1:
        raise SystemExit(f"{bundle}: expected one report.json, found {len(reports)}")
    tb = load(SIM / slug)
    for name, live in (("netlist.spice", tb.captured_netlist()), ("tb.json", tb.captured_manifest())):
        if live != (bundle / "frozen" / name).read_bytes():
            raise SystemExit(f"{slug}: {name} changed since record {record}; rerun")
    pairs = charge_pump.soa_testbench(tb)
    points = charge_pump.build_pvt_grid()
    results = batch.results_from_report(tb, points, json.loads(reports[0].read_text()))
    coverage = report.reconcile_results(points, results)
    bad = [r.point.corner_id for r in results if r.status != "ok"]
    if bad or not coverage["complete"]:
        raise SystemExit(f"{slug}: {'; '.join(coverage['problems'])} failed: {bad}")
    return (record, {r.point.corner_id: r.measurements for r in results},
            {r.point.corner_id: pairs.score_measurements(r.measurements) for r in results})


def span(data, fn):
    values = {corner: fn(m) for corner, m in data.items()}
    lo, hi = min(values, key=values.get), max(values, key=values.get)
    return values[lo], lo, values[hi], hi


def row(data, label, fn, scale, limit, lo_lim=None, hi_lim=None, digits=4):
    lo, at_lo, hi, at_hi = span(data, fn)
    verdict = "no limit"
    if lo_lim is not None or hi_lim is not None:
        out = [c for c, m in data.items()
               if (lo_lim is not None and fn(m) < lo_lim) or (hi_lim is not None and fn(m) > hi_lim)]
        verdict = f"**OUTSIDE at {len(out)} of {len(data)}**" if out else "inside"
    return (f"| {label} | {lo * scale:.{digits}f} (`{at_lo}`) | {hi * scale:.{digits}f} (`{at_hi}`) "
            f"| {limit} | {verdict} |")


def probe(slug):
    """Measurements and SOA of the committed one-corner log of ``slug``."""
    tb = load(SIM / slug)
    pairs = charge_pump.soa_testbench(tb)
    text = (SIM / FAULT / "probe" / f"{slug}.log").read_text()
    deck = (SIM / FAULT / "probe" / f"{slug}.spice").read_text()
    wanted = [f".param {k}={v}" for k, v in tb.params.items()]
    wanted += [f"let m_{k} = {v}" for k, v in tb.measure.items()]
    if any(line not in (row.strip() for row in deck.splitlines()) for line in wanted):
        raise SystemExit(f"{slug} probe deck does not match the manifest; rerun")
    m = parse_measurements(text)
    missing = [name for name in tb.measure if name not in m]
    if missing:
        raise SystemExit(f"{slug} probe log lacks {missing}")
    failed = [name for name, limits in tb.checks.items()
              if ("min" in limits and m[name] < limits["min"])
              or ("max" in limits and m[name] > limits["max"])]
    return m, failed, pairs.score_measurements(m)


def control():
    clean, clean_failed, clean_soa = probe(CLEAN)
    fault, fault_failed, fault_soa = probe(FAULT)
    lines = [
        "",
        "## Negative control: kbot = 1.12 (+1.93 % on the bottom leg)",
        "",
        "**One corner only** (tt / 27 C / 3.30 V, local run; logs and decks in",
        "`../fb-comparator-fault/probe/`). The 45-corner grid of the planted circuit",
        "was refused for lack of fleet capacity and is not recorded.",
        "",
        "| Trip | Unplanted (V) | Planted (V) | Shift (mV) | Predicted (mV) |",
        "|---|---|---|---|---|",
    ]
    for key, label, predicted in (("trip_rise", "Rising", -74), ("trip_fall", "Falling", -72),
                                  ("trip_centre", "Centre", -73)):
        lines.append(f"| {label} | {clean[key]:.4f} | {fault[key]:.4f} | "
                     f"{(fault[key] - clean[key]) * 1e3:.1f} | {predicted} |")
    lines += [
        "",
        f"Bench checks failed, unplanted: {', '.join(clean_failed) or 'none'}"
        f" (SOA {'pass' if clean_soa.ok else 'FAIL'}).",
        f"Bench checks failed, planted: {', '.join(fault_failed) or 'none'}"
        f" (SOA {'pass' if fault_soa.ok else 'FAIL'}).",
        "",
    ]
    return lines


def render():
    clean_id, clean, clean_soa = latest(CLEAN)
    slow_id, slow, slow_soa = latest(SLOW)
    head = "| Quantity | Min (corner) | Max (corner) | Proposed limit | Verdict |\n|---|---|---|---|---|"

    def both(key):
        return lambda m: max(m[key + "_on"], m[key + "_off"])

    lines = [
        "# fb-comparator results",
        "",
        "Generated by `reduce.py`; do not edit. Every limit is **proposed** (PR #7,",
        "unratified). 45 corners: {tt, ff, ss, fs, sf} x {-40, 27, 125 C} x VIN",
        "{2.97, 3.30, 3.63 V}. **No mismatch is covered**, so nothing here shows",
        "compliance with the +/- 12.5 mV divider or +/- 25 mV comparator allocations.",
        "",
        f"Records: clean `{clean_id}`, slow ramp `{slow_id}`. The planted-fault control is one",
        "corner, not a 45-corner record (last section).",
        "",
        "## Trip points, VOUT ramped at 1 mV/us (V unless stated)",
        "",
        head,
        row(clean, "Rising trip", lambda m: m["trip_rise"], 1, "4.80-5.20", 4.8, 5.2),
        row(clean, "Falling trip", lambda m: m["trip_fall"], 1, "4.80-5.20", 4.8, 5.2),
        row(clean, "Centre", lambda m: m["trip_centre"], 1, "5.000 +/- 0.025", 4.975, 5.025),
        row(clean, "Hysteresis (mV)", lambda m: m["hyst"], 1e3, "40 nominal, no tolerance", digits=2),
        "",
        "Chatter or missing trip (re-toggle time positive, or no transition): "
        + str(sum(m["chatter_rise"] > 0 or m["chatter_fall"] > 0
                  or not (4.8 <= m["trip_rise"] <= 5.2 and 4.8 <= m["trip_fall"] <= 5.2)
                  for m in clean.values())) + f" of {len(clean)} corners.",
        "",
        "## Effect of ramp rate and comparator delay",
        "",
        "Shift = trip at 1 mV/us minus trip at 0.25 mV/us, same corner (mV).",
        "",
        "| Shift | Min (corner) | Max (corner) | Proposed limit | Verdict |\n|---|---|---|---|---|",
    ]
    diff = {c: {"rise": clean[c]["trip_rise"] - slow[c]["trip_rise"],
                "fall": clean[c]["trip_fall"] - slow[c]["trip_fall"]} for c in clean}
    lines += [row(diff, "Rising trip", lambda m: m["rise"], 1e3, "none", digits=3),
              row(diff, "Falling trip", lambda m: m["fall"], 1e3, "none", digits=3)]
    worst = max(max(abs(d["rise"]), abs(d["fall"])) for d in diff.values()) * 1e3
    lines += [
        "",
        f"The measured shift is at most {worst:.2f} mV between the two rates. Taken as lag",
        f"proportional to rate, the reported trips sit at most about {worst / 0.75:.2f} mV from",
        f"their zero-rate values. On a faster-moving VOUT the shift grows with the slope.",
        "",
        "## Delay and currents: withdrawn, not yet measured soundly",
        "",
        f"The delay and current values of record `{clean_id}` are **not published**.",
        "At its 50 ns maximum timestep, delays are quantised to the step, the VREF",
        "current alternates sample to sample under trapezoidal integration, and the",
        "switching peaks are under-resolved. The benches `fb-comparator-settle` (1 ns)",
        "and `fb-comparator-settle-half` (0.5 ns) replace those measurements, but have",
        "no 45-corner record yet: the batch fleet refused them for lack of capacity.",
        "So no delay and no current limit is shown to be met by this summary.",
        "",
        "## SOA, this bench's devices",
        "",
        "| Bench | Metric | Worst (V) | Device, corner | Bound | Violations (45 corners) |",
        "|---|---|---|---|---|---|",
    ]
    for name, soa in ((CLEAN, clean_soa), (SLOW, slow_soa)):
        for metric, bound in (("vgs", 5.5), ("vgd", 5.5), ("vds", 10.5)):
            value, device, corner = max(
                (peaks[metric], device, corner) for corner, report in soa.items()
                for device, peaks in report.peaks.items() if metric in peaks)
            count = sum(v.metric == metric for r in soa.values() for v in r.violations)
            lines.append(f"| `{name}` | {metric} | {value:.3f} | `{device}`, `{corner}` | {bound} | {count} |")
        others = sum(v.metric not in ("vgs", "vgd", "vds") for r in soa.values() for v in r.violations)
        lines.append(f"| `{name}` | junctions, device family | | | | {others} |")
    lines += control()
    return "\n".join(lines)


def main():
    text = render()
    (Path(__file__).parent / "RESULTS.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
