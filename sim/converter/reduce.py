"""Reduce finished local converter records using their frozen inputs and raw logs."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from io import StringIO
import math
from pathlib import Path
import re
import sys

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM))
from converter.audit import junctions
from harness import charge_pump, corners, runner, soa, testbench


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
            **identity, "device": j.device, "metric": j.metric, "anode": j.anode, "cathode": j.cathode,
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
    return junction_rows, stress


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
    if {p.stem for p in bundle.glob("*.log")} != {p.corner_id for p in points}:
        raise ValueError(f"{record}: raw corner inventory differs from the frozen manifest")
    results = {name: [] for name in ("junctions", "stress", "observations")}
    for point in points:
        corner = point.corner_id
        deck = (bundle / (corner + ".spice")).read_text()
        if f"* {tb.name} @ {corner} " not in deck:
            raise ValueError(f"{record}: deck corner mismatch")
        values = checked_values((bundle / (corner + ".log")).read_text(), set(tb.measure))
        ident = {"experiment": tb.name, "record": record.stem, "corner": corner}
        jr, stress = point_rows(tb, pairs, ident, values)
        results["junctions"].extend(jr)
        results["stress"].extend(stress)
        for name in tb.measure:
            if name.startswith(("xdut_", "soa_p")):
                continue
            value = values[name]
            bounds = tb.checks.get(name, {})
            within = bounds.get("min", -math.inf) <= value <= bounds.get("max", math.inf)
            results["observations"].append({
                **ident, "metric": name, "value": value, "min": bounds.get("min", ""),
                "max": bounds.get("max", ""), "grade": ("met" if within else "unmet") if bounds else "measured",
            })
    return results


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
    outputs = {}
    for name, rows in collected.items():
        buffer = StringIO()
        writer = csv.DictWriter(buffer, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        outputs[name + ".csv"] = buffer.getvalue()
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("records", type=Path, nargs="+", help="finished records/*.md in desired order")
    parser.add_argument("--out", type=Path, required=True, help="new directory for this reduction")
    args = parser.parse_args()
    outputs = reduced_text(args.records)
    args.out.mkdir(parents=True, exist_ok=False)
    for name, content in outputs.items():
        (args.out / name).write_text(content)


if __name__ == "__main__":
    main()
