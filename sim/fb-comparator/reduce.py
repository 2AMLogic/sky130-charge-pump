"""Write RESULTS.md from the newest record of each fb-comparator bench.

    python3 fb-comparator/reduce.py          # from sim/

Reads the committed report, manifest and netlist for each record. Each
record's netlist must match the live one, and so must its manifest, except
for the historical trapezoidal settle pair: its manifest predates the Gear
method, so it is replayed with its frozen manifest while the Gear reruns are
pending. All limits are proposed (PR #7, unratified) or bench
validity checks.
"""

import json
import math
import sys
from pathlib import Path

SIM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SIM))

from harness import batch, charge_pump, report  # noqa: E402
from harness.runner import parse_measurements  # noqa: E402
from harness.testbench import load  # noqa: E402

CLEAN, SLOW, FAULT = "fb-comparator", "fb-comparator-slow", "fb-comparator-fault"
SETTLE, HALF = "fb-comparator-settle", "fb-comparator-settle-half"
TRAPEZOIDAL_RECORDS = {SETTLE: "20261230-001547-c97ea6f", HALF: "20261230-001850-c97ea6f"}
#: Manifest checks that say a ramp trip was really measured: both transitions
#: present, from the right starting state, once each.
TRANSITION = ("trip_rise", "trip_fall", "rise_prior_high", "fall_prior_low",
              "chatter_rise", "chatter_fall")
ON_STATE = "en_before_rise_step"
OFF_STATE = "en_before_fall_step"


def validity(key):
    """Manifest checks a settle-bench quantity needs before it is published."""
    if key == "delay_rise":
        return (ON_STATE, key)
    if key == "delay_fall":
        return (OFF_STATE, key)
    if key.endswith("_peak"):
        return (*validity("delay_rise"), *validity("delay_fall"))
    state = ON_STATE if key.endswith("_on") else OFF_STATE
    return (state, key + "_ripple")


def latest_id(slug):
    return max((SIM / slug / "records").glob("*.md")).stem


def latest(slug, *, historical=None):
    """Return the record id, per-corner measurements and SOA, and manifest checks."""
    record = historical or latest_id(slug)
    bundle = SIM / slug / "corners" / record
    reports = list(bundle.rglob("report.json"))
    if len(reports) != 1:
        raise SystemExit(f"{bundle}: expected one report.json, found {len(reports)}")
    frozen = bundle / "frozen"
    live = load(SIM / slug)
    inputs = [("netlist.spice", live.captured_netlist())]
    if not historical:
        inputs.append(("tb.json", live.captured_manifest()))
    for name, content in inputs:
        if content != (frozen / name).read_bytes():
            raise SystemExit(f"{slug}: {name} changed since record {record}; rerun")
    tb = load(frozen) if historical else live
    pairs = charge_pump.soa_testbench(tb)
    points = charge_pump.build_pvt_grid()
    results = batch.results_from_report(tb, points, json.loads(reports[0].read_text()))
    coverage = report.reconcile_results(points, results)
    bad = [r.point.corner_id for r in results if r.status != "ok"]
    if bad or not coverage["complete"]:
        raise SystemExit(f"{slug}: {'; '.join(coverage['problems'])} failed: {bad}")
    return (record, {r.point.corner_id: r.measurements for r in results},
            {r.point.corner_id: pairs.score_measurements(r.measurements) for r in results},
            tb.checks)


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


def invalid(checks, data, keys):
    """``{corner: [failed checks]}`` for the manifest's ``keys`` checks."""
    failed = {c: [k for k in keys
                  if ("min" in checks[k] and m[k] < checks[k]["min"])
                  or ("max" in checks[k] and m[k] > checks[k]["max"])]
              for c, m in data.items()}
    return {c: names for c, names in failed.items() if names}


def listed(failed):
    return "".join(f" `{c}` ({', '.join(names)})." for c, names in sorted(failed.items()))


def vref_bound(key, coarse, fine):
    """Round the largest static |mean| + peak-to-peak ripple up to whole fA."""
    worst, corner = max((abs(m[key]) + m[key + "_ripple"], c)
                        for data in (coarse, fine) for c, m in data.items())
    return max(1, math.ceil(worst * 1e15)), corner


def delay_and_currents():
    """Tables from the two settle records, and their SOA reports."""
    # Compare only a pair measured with the same method and definitions.
    gear = all(latest_id(slug) > record for slug, record in TRAPEZOIDAL_RECORDS.items())
    historical = {} if gear else TRAPEZOIDAL_RECORDS
    one_id, one, one_soa, one_checks = latest(SETTLE, historical=historical.get(SETTLE))
    half_id, half, half_soa, half_checks = latest(HALF, historical=historical.get(HALF))
    method = "Gear" if gear else "Historical trapezoidal"
    lines = [
        "",
        "## Delay and currents",
        "",
        f"{method} records: 1 ns maximum timestep `{one_id}`, 0.5 ns `{half_id}`.",
        "Values use the 0.5 ns record. The last column gives the largest",
        "same-corner timestep difference.",
        "",
        "Delay is from the middle of a 10 ns, 200 mV `VOUT` step (100 mV past the",
        "nominal threshold) to the first sample with `pump_en` past `VIN`/2.",
        "Static windows are 10–19 us (`pump_en` high) and 30–39 us (`pump_en` low).",
        "They must pass the matching output-state and signed ripple checks at",
        "all corners and both timesteps. Switching peaks require both valid transitions.",
        "Divider current is the whole current drawn from `VOUT` in this bench.",
        "",
    ]
    if gear:
        lines += [
            "Static currents are signed time averages. The VREF bounds use both",
            "records and round the largest |mean| plus peak-to-peak ripple up to",
            "whole fA to include the numerical ripple in the simulated current.",
            "Peak measurements cover 20–30 us and 60–70 us.",
        ]
    else:
        lines += [
            "The archived static measurements are sample extrema. The VREF static",
            "rows require signed time averages from both Gear reruns. The archived",
            "1 ns record also fails the off-state VIN settling check at some corners.",
        ]
    lines += [
        "",
        "| Quantity | Min (corner) | Max (corner) | Proposed limit | Verdict | 1 ns vs 0.5 ns, max |",
        "|---|---|---|---|---|---|",
    ]
    withheld = []
    for key, label, scale, limit, hi_lim in (
            ("delay_rise", "Delay, VOUT rising (ns)", 1e9, "none", None),
            ("delay_fall", "Delay, VOUT falling (ns)", 1e9, "none", None),
            ("ivin_on", "VIN current, static on (uA)", 1e6, "200", 2e-4),
            ("ivin_off", "VIN current, static off (uA)", 1e6, "200", 2e-4),
            ("idiv_on", "Divider current, on (uA)", 1e6, "10 (all of I_aux)", 1e-5),
            ("idiv_off", "Divider current, off (uA)", 1e6, "10 (all of I_aux)", 1e-5),
            ("ivref_on", "VREF magnitude bound, static on (fA)", 1e15, "none", None),
            ("ivref_off", "VREF magnitude bound, static off (fA)", 1e15, "none", None),
            ("ivin_peak", "VIN current, peak (uA)", 1e6, "none for peaks", None),
            ("ivref_peak", "VREF current, peak (uA)", 1e6, "none", None)):
        is_vref_bound = key in {"ivref_on", "ivref_off"}
        bad = [(slug, invalid(checks, data, validity(key))) for slug, data, checks in
               ((SETTLE, one, one_checks), (HALF, half, half_checks))]
        needs_average = is_vref_bound and not gear
        if needs_average or any(failed for _, failed in bad):
            lines.append(f"| {label} | not published | not published | {limit} | **not shown** | |")
            if needs_average:
                withheld.append(f"- {label}: the archived records hold sample extrema, not the "
                                "signed time average; needs both Gear reruns.")
            for slug, failed in bad:
                if failed:
                    checks = ", ".join(sorted({check for names in failed.values() for check in names}))
                    withheld.append(
                        f"- {label} in `{slug}`: {checks} failed at {len(failed)} of {len(half)} corners.")
            continue
        apart = max(abs(one[c][key] - half[c][key]) for c in half) * scale
        if is_vref_bound:
            bound, corner = vref_bound(key, one, half)
            lines.append(f"| {label} | — | ≤ {bound} (`{corner}`) | {limit} | no limit | {apart:.4f} |")
        else:
            lines.append(row(half, label, lambda m: m[key], scale, limit, hi_lim=hi_lim)
                         + f" {apart:.4f} |")
    if withheld:
        lines += ["", "Not published:", "", *withheld]
    return lines, ((SETTLE, one_soa), (HALF, half_soa))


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
    clean_id, clean, clean_soa, clean_checks = latest(CLEAN)
    slow_id, slow, slow_soa, slow_checks = latest(SLOW)
    bad_clean = invalid(clean_checks, clean, TRANSITION)
    bad_slow = invalid(slow_checks, slow, TRANSITION)
    settle_lines, settle_soa = delay_and_currents()
    head = "| Quantity | Min (corner) | Max (corner) | Proposed limit | Verdict |\n|---|---|---|---|---|"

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
        f"Chatter or missing transition, 1 mV/us: {len(bad_clean)} of {len(clean)} corners."
        + listed(bad_clean),
        f"Chatter or missing transition, 0.25 mV/us: {len(bad_slow)} of {len(slow)} corners."
        + listed(bad_slow),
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
        *settle_lines,
        "",
        "## Superseded measurements",
        "",
        f"The `delay_*`, `ivin_*`, `idiv_*` and `ivref_*` values of records `{clean_id}`",
        f"(50 ns timestep) and `{slow_id}` (same timestep), and of any earlier slow-ramp",
        "record, are superseded by the settle records above, including where a value",
        "there is not published. Their trip, hysteresis and chatter values stand.",
        "",
        "## SOA, this bench's devices",
        "",
        "| Bench | Metric | Worst (V) | Device, corner | Bound | Violations (45 corners) |",
        "|---|---|---|---|---|---|",
    ]
    for name, soa in ((CLEAN, clean_soa), (SLOW, slow_soa), *settle_soa):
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
