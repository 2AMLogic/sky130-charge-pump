"""Reduce finished converter records using their frozen inputs and raw logs."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import gzip
from io import StringIO
import json
import math
from pathlib import Path
import re
import sys

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM))
from converter.audit import junctions
from converter.grade_controls import grade
from harness import batch, charge_pump, corners, report as harness_report, runner, soa, testbench


def checked_values(log: str, expected: set[str]) -> dict[str, float]:
    """Require one finite print for every requested value, including timestamps."""
    if runner._ERROR_RE.search(log) or "TIMEOUT after" in log:
        raise ValueError("ngspice reported an error")
    counts = Counter(re.findall(r"(?m)^\s*m_(\w+)\s*=", log))
    repeats = sorted(k for k, n in counts.items() if n != 1)
    if repeats:
        raise ValueError(f"repeated measurement {repeats[0]}")
    values = runner.parse_measurements(log)
    missing = expected - values.keys()
    if missing:
        raise ValueError(f"missing or invalid measurement {min(missing)}")
    if not all(math.isfinite(v) for v in values.values()):
        raise ValueError("nonfinite measurement")
    return values


def point_rows(tb, pairs, identity, values):
    end = values["end_s"]
    if end < tb.checks["end_s"]["min"]:
        raise ValueError("transient ended early")
    extrema = pairs.extrema(values)
    peaks = soa.score(pairs.inventory, extrema).peaks
    stress, junction_rows = [], []
    for j in junctions(pairs.inventory):
        key = j.device.replace(".", "_") + "_" + j.metric
        voltage, at = values[key], values[key + "_at_s"]
        if not 0 <= at <= end:
            raise ValueError(f"{key}: peak time outside transient")
        if not math.isclose(voltage, peaks[j.device][j.metric], rel_tol=2e-9, abs_tol=0):
            raise ValueError(f"{key}: pair extrema disagree with instrumented junction")
        junction_rows.append({
            **identity, "row": "SOA.2", "status": "ratified", "device": j.device, "metric": j.metric, "anode": j.anode, "cathode": j.cathode,
            "peak_v": voltage, "time_s": at, "current_a": values[key + "_current_a"] if j.branch else "",
            "branch": j.branch or "not modeled", "grade": "met" if voltage <= 0 else "unmet",
        })

    for dev in pairs.inventory.mos.values():
        for metric, limit in (("vgs", 5.5), ("vgd", 5.5), ("vds", 10.5),
                              ("vbs_reverse", 5.5), ("vbd_reverse", 5.5)):
            value = peaks[dev.name][metric]
            stress.append({**identity, "device": dev.name, "model": dev.model, "metric": metric,
                           "value_v": value, "limit_v": limit, "grade": "met" if value <= limit else "unmet"})
        if dev.model == soa.PMOS_5V:
            body = dev.nets[3]
            pair = soa.pair_key(body, pairs.substrate)
            reverse = 0 if body == pairs.substrate else (
                extrema[pair][1] if pair[0] == body else -extrema[pair][0])
            stress.append({**identity, "device": dev.name, "model": dev.model, "metric": "well_reverse",
                           "value_v": reverse, "limit_v": "", "grade": "measured"})
    for dev in pairs.inventory.capacitors.values():
        stress.append({**identity, "device": dev.name, "model": dev.model, "metric": "plate",
                       "value_v": peaks[dev.name]["plate"], "limit_v": 5.5,
                       "grade": "met" if peaks[dev.name]["plate"] <= 5.5 else "unmet"})
    for dev in pairs.inventory.diodes.values():
        value, limit = peaks[dev.name]["vr"], soa.diode_rating_v(dev.model)
        stress.append({**identity, "device": dev.name, "model": dev.model, "metric": "vr",
                       "value_v": value, "limit_v": limit, "grade": "met" if value <= limit else "unmet"})
    for item in stress:
        metric = item["metric"]
        if metric in ("vgs", "vgd", "vds"):
            item.update(row="SOA.1", status="ratified")
        elif metric in ("vbs_reverse", "vbd_reverse"):
            item.update(row="SOA.6", status="ratified")
        elif metric == "plate":
            item.update(row="SOA.4", status="proposed")
        else:
            item.update(row=metric, status="characterization")
    return junction_rows, stress


def batch_values(tb, points, report):
    if report.get("status") != "pass":
        raise ValueError("batch simulator report did not complete successfully")
    for row in report.get("corners", []):
        if row.get("engine_exit_code") != 0 or row.get("engine_killed_by_signal"):
            raise ValueError("missing successful simulator exit")
        names = [m.get("name") for m in row.get("measurements", [])]
        if len(set(names)) != len(names):
            raise ValueError("repeated batch measurement")
        if any(m.get("status") != "pass" for m in row.get("measurements", [])):
            raise ValueError("batch measurement was not usable")
    results = batch.results_from_report(tb, points, report)
    coverage = harness_report.reconcile_results(points, results)
    if not coverage["complete"]:
        raise ValueError("; ".join(coverage["problems"]))
    for result in results:
        if result.status != "ok":
            raise ValueError(f"{result.point.corner_id}: {result.message}")
    return {r.point.corner_id: r.measurements for r in results}


def recorded_values(tb, points, bundle):
    report_path = bundle / batch.REPORT_NAME
    if report_path.is_file():
        return batch_values(tb, points, batch.read_json(report_path))
    packed = bundle / (batch.REPORT_NAME + ".gz")
    if packed.is_file():
        return batch_values(tb, points, json.loads(gzip.decompress(packed.read_bytes())))
    if {p.stem for p in bundle.glob("*.log")} != {p.corner_id for p in points}:
        raise ValueError(f"{bundle}: raw corner inventory differs from the frozen manifest")
    found = {}
    for point in points:
        corner = point.corner_id
        deck = (bundle / (corner + ".spice")).read_text()
        if f"* {tb.name} @ {corner} " not in deck:
            raise ValueError(f"{bundle}: deck corner mismatch")
        found[corner] = checked_values((bundle / (corner + ".log")).read_text(), set(tb.measure))
    return found


def reduce_record(record: Path):
    experiment = record.parent.parent
    bundle = experiment / "corners" / record.stem
    tb = testbench.load(bundle / "frozen")
    report = record.read_text()
    if tb.name != experiment.name or record.parent.name != "records":
        raise ValueError(f"{record}: inconsistent experiment")
    if tb.netlist_sha256 not in report or tb.manifest_sha256 not in report:
        raise ValueError(f"{record}: frozen input hash disagrees with record")
    snapshot = experiment / "netlist-snapshots" / (record.stem + ".spice")
    if tb.captured_netlist() != snapshot.read_bytes().split(b"\n", 3)[-1]:
        raise ValueError(f"{record}: circuit snapshot differs from frozen netlist")
    pairs = charge_pump.soa_testbench(tb)
    points = corners.build_grid(corners.resolve_corners(tb.corners), tb.temperatures_c,
                                corners.supply_points(tb.nominal_supply_v, tb.supply_tolerance))
    corners.check_unique_artifact_ids(points)
    n = len(points)
    if (bundle / "INCOMPLETE").exists() or f"{n} of {n} requested points completed ({n} results supplied)" not in report:
        raise ValueError(f"{record}: incomplete simulator results")
    if "Toolchain pins: **satisfied**" not in report:
        raise ValueError(f"{record}: missing pinned environment")
    measurements = recorded_values(tb, points, bundle)
    legacy_inrush = b"hsense sensed_draw 0 vin -1" in tb.captured_netlist().lower()
    results = {name: [] for name in ("junctions", "stress", "observations", "conditions")}
    for point in points:
        corner = point.corner_id
        values = measurements[corner]
        ident = {"experiment": tb.name, "record": record.stem, "corner": corner}
        jr, stress = point_rows(tb, pairs, ident, values)
        results["junctions"].extend(jr)
        results["stress"].extend(stress)
        worst = max(jr, key=lambda row: row["peak_v"])
        summary = {
            **ident, "mos": len(pairs.inventory.mos), "junctions": len(jr),
            "forward_violations": sum(row["peak_v"] > 0 for row in jr),
            "unmodeled_well_currents": sum(row["branch"] == "not modeled" for row in jr),
            "worst_forward_v": worst["peak_v"], "device": worst["device"],
            "junction": worst["metric"], "at_s": worst["time_s"], "current_a": worst["current_a"],
        }
        for metric in ("vgs", "vgd", "vds", "vbs_reverse", "vbd_reverse", "well_reverse", "plate"):
            selected = [row for row in stress if row["metric"] == metric]
            summary[metric + "_v"] = max((r["value_v"] for r in selected), default="")
        results["conditions"].append(summary)
        if "vin_charge_c" in values:
            energy = values["vin_charge_c"] * values["vin_mean_v"]
            values.update(vin_energy_j=energy, vin_mean_draw_w=energy / values["window_s"])
        for name in values:
            if name.startswith(("xdut_", "soa_p")):
                continue
            value = values[name]
            bounds = tb.checks.get(name, {})
            within = bounds.get("min", -math.inf) <= value <= bounds.get("max", math.inf)
            grade = ("met" if within else "unmet") if bounds else "measured"
            if name == "inrush_100ns_a" and legacy_inrush:
                grade = "unverified (cumulative observer drift)"
            results["observations"].append({
                **ident, "metric": name, "value": value, "min": bounds.get("min", ""),
                "max": bounds.get("max", ""), "grade": grade,
            })
    return results


def control_rows(collected):
    """Compare completed, matched point identities on the section 6 quantities."""
    runs = {}
    for row in collected["observations"]:
        key = row["experiment"], row["corner"]
        run = runs.setdefault(key, {"record": row["record"]})
        if not row["grade"].startswith("unverified"):
            run[row["metric"]] = row["value"]
    for row in collected["junctions"]:
        if row["device"] == "xdut.xleg1.xout" and row["metric"] == "vbs_forward":
            run = runs[row["experiment"], row["corner"]]
            run["xdut_xleg1_xout_vbs_forward"] = row["peak_v"]
            run["xdut_xleg1_xout_vbs_forward_at_s"] = row["time_s"]
    n0 = "tt_27c_3.30v"
    cases = [
        ("NC-3", "nc3-active-s4", "nc3-s4", "ff_-40c_3.63v", ("out_mean_v", "out_peak_v")),
        ("NC-4", "settling-n0-zero-0ma-1nf", "nc4-n0-zero-0ma-1nf", n0,
         ("f1_min_v", "f2_min_v", "inrush_100ns_a")),
        ("NC-5", "steady-n0-zero-10ma-100nf", "nc5-n0", n0,
         ("xdut_xleg1_xout_vbs_forward", "xdut_xleg1_xout_vbs_forward_at_s", "steady_leg1_source_well_v")),
        ("NC-6", "nc6-active-n0", "nc6-n0", n0, ("out_mean_v",)),
        ("NC-7", "off-load-n0", "nc7-n0", n0, ("off_vin_mean_draw_a", "off_out_mean_v")),
        ("NC-8", "collapse-n0", "nc8-n0", n0, ("off_output_mean_draw_a",)),
    ]
    rows = []
    for control, healthy, mutant, corner, metrics in cases:
        baseline = runs.get(("converter-" + healthy, corner), {})
        fault = runs.get(("converter-" + mutant, corner), {})
        rows.append({
            "control": control, "corner": corner, "baseline": healthy, "baseline_record": baseline.get("record", ""),
            "baseline_values": json.dumps({k: baseline[k] for k in metrics if k in baseline}),
            "fault": mutant, "fault_record": fault.get("record", ""),
            "fault_values": json.dumps({k: fault[k] for k in metrics if k in fault}),
            "grade": grade(control, baseline=baseline, fault=fault),
        })
    return rows


def reduced_text(records: list[Path]) -> dict[str, str]:
    collected = {}
    seen = set()
    for record in records:
        experiment = record.parent.parent.name
        if experiment in seen:
            raise ValueError(f"repeated experiment {experiment}")
        seen.add(experiment)
        for name, rows in reduce_record(record).items():
            collected.setdefault(name, []).extend(rows)
    collected["controls"] = control_rows(collected)
    outputs = {}
    for name, rows in collected.items():
        buffer = StringIO()
        writer = csv.DictWriter(buffer, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        outputs[name + ".csv"] = buffer.getvalue()
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__, fromfile_prefix_chars="@")
    parser.add_argument("records", type=Path, nargs="+", help="finished records/*.md in desired order")
    parser.add_argument("--out", type=Path, required=True, help="new directory for this reduction")
    args = parser.parse_args()
    outputs = reduced_text(args.records)
    args.out.mkdir(parents=True, exist_ok=False)
    for name, content in outputs.items():
        (args.out / name).write_text(content)


if __name__ == "__main__":
    main()
