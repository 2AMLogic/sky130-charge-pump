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
SETTLE, HALF = "fb-comparator-settle", "fb-comparator-settle-half"
#: Manifest checks that say a ramp trip was really measured: both transitions
#: present, from the right starting state, once each.
TRANSITION = ("trip_rise", "trip_fall", "rise_prior_high", "fall_prior_low",
              "chatter_rise", "chatter_fall")


def validity(key):
    """Manifest checks a settle-bench quantity needs before it is published."""
    if key.startswith("delay_"):
        return (key, "en_before_" + key.removeprefix("delay_") + "_step")
    return () if key.endswith("_peak") else (key + "_ripple",)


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


def invalid(slug, data, keys):
    """``{corner: [failed checks]}`` for the manifest's ``keys`` checks."""
    checks = load(SIM / slug).checks
    failed = {c: [k for k in keys
                  if ("min" in checks[k] and m[k] < checks[k]["min"])
                  or ("max" in checks[k] and m[k] > checks[k]["max"])]
              for c, m in data.items()}
    return {c: names for c, names in failed.items() if names}


def listed(failed):
    return "".join(f" `{c}` ({', '.join(names)})." for c, names in sorted(failed.items()))


def delay_and_currents():
    """Tables from the two settle records, and their SOA reports."""
    one_id, one, one_soa = latest(SETTLE)
    half_id, half, half_soa = latest(HALF)
    lines = [
        "",
        "## Delay and currents",
        "",
        f"Records: 1 ns maximum timestep `{one_id}`, 0.5 ns `{half_id}`. Values are",
        "from the 0.5 ns record; the last column is the largest same-corner",
        "difference from the 1 ns record.",
        "",
        "Delay is from the middle of a 10 ns, 200 mV `VOUT` step (100 mV past the",
        "nominal threshold) to the first sample with `pump_en` past `VIN`/2.",
        "Currents are read in the static states (`on`: `pump_en` high), except the",
        "peaks, which cover the two steps and not the ramps. `idiv` is the whole",
        "current drawn from `VOUT`. A quantity whose validity check (switched,",
        "settled) fails at any corner of either record is not published.",
        "The last column is the timestep sensitivity: the peak currents still move",
        "when the step is halved, so read them no more finely than that.",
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
            ("ivref_on", "VREF current magnitude, on (nA)", 1e9, "none", None),
            ("ivref_off", "VREF current magnitude, off (nA)", 1e9, "none", None),
            ("ivin_peak", "VIN current, peak (uA)", 1e6, "none for peaks", None),
            ("ivref_peak", "VREF current, peak (uA)", 1e6, "none", None)):
        bad = [(slug, invalid(slug, data, validity(key)))
               for slug, data in ((SETTLE, one), (HALF, half))]
        if any(failed for _, failed in bad):
            counts = ", ".join(f"{len(failed)} of {len(half)} in `{slug}`" for slug, failed in bad)
            lines.append(f"| {label} | not published | not published | {limit} | **not shown** | |")
            withheld.append(f"- {label}: `{'`, `'.join(validity(key))}` fails at {counts}.")
            continue
        apart = max(abs(one[c][key] - half[c][key]) for c in half) * scale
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
    clean_id, clean, clean_soa = latest(CLEAN)
    slow_id, slow, slow_soa = latest(SLOW)
    bad_clean, bad_slow = invalid(CLEAN, clean, TRANSITION), invalid(SLOW, slow, TRANSITION)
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
