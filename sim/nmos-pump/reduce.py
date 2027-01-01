"""Reduce recorded converter runs to per-condition verdicts.

    python3 nmos-pump/reduce.py OUT_DIR SLUG/RECORD_ID [SLUG/RECORD_ID ...]

converter/reduce.py checks the frozen inputs against the local logs or the
batch request and worker report. Require each of the 45 P45 points once,
run to the requested end, from the stated VOUT with settled pins and valid
measurement times. The experiment name gives VREF: nominal, or an end of IN.3
after ``-vref-``. Nothing is written if any record is refused. Writes

    conditions.csv     one row per start-up condition: peaks, limiting device, verdicts
    shutdown.csv       one row per shutdown condition: VIN draw and verdict
    junctions.csv.gz   every junction: signed peak, its time, its current
    stress.csv.gz      every MOSFET: |VGS|, |VGD|, |VDS| and both reverse biases
"""
from __future__ import annotations

import csv
import gzip
import io
from pathlib import Path
import sys

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bench
from bench import junctions
from converter.reduce import graded, verified_record
from harness import soa

PROCESSES = ("tt", "ff", "ss", "fs", "sf")
P45 = {(p, t, v) for p in PROCESSES for t in (-40.0, 27.0, 125.0) for v in (2.97, 3.3, 3.63)}
VOUT_CEILING_V = 5.2
SD_LIMITS_A = {"p5": 1e-6, "hot": 5e-6}
#: Manifest checks that decide whether a point is usable at all. The others
#: are the limits being graded.
VALIDITY = {"start": ("end_s", "vref_min_v", "vref_max_v")}
VALIDITY["off"] = (*VALIDITY["start"], "off_window_s", "off_start_error_s")
#: Largest departure of VIN, or of the initial VOUT, from its stated value.
PIN_TOLERANCE_V = 1e-3
EVENTS = ("first_clock_s", "first_delivery_s")
ABSENT_EVENT_S = 1.0  # bench.at_first returns time[0] + 1 when no sample qualifies


class Incomplete(ValueError):
    """A record that cannot support a verdict."""


def check_conditions(tb, case: str, prebias: str, reference: str, vin: float, values: dict) -> None:
    """Refuse a point whose timing or pin conditions are not the stated ones."""
    for name in VALIDITY[case]:
        bounds = tb.checks.get(name, {})
        if name not in values or graded(values[name], bounds) != "met":
            raise Incomplete(f"{name} is {values.get(name)!r}, required {bounds or 'a manifest limit'}")
    for name, expected in (("vin_min_v", vin), ("vin_max_v", vin),
                           ("vout_initial_v", bench.prebias_v(prebias, vin))):
        if abs(values[name] - expected) > PIN_TOLERANCE_V:
            raise Incomplete(f"{name} is {values[name]!r}, expected {expected:g} V")

    # Historical manifests allowed all of IN.3. The source is ideal, so VREF
    # must sit exactly at the value the experiment name stands for.
    vref = bench.VREF_V[reference]
    for name in ("vref_min_v", "vref_max_v"):
        if values[name] != vref:
            raise Incomplete(f"{name} is {values[name]!r}, expected {vref:g} V")
    end = values["end_s"]
    stop = bench.START_STOP_S if case == "start" else bench.OFF_STOP_S
    if abs(end - stop) > stop * 1e-9:
        raise Incomplete(f"end_s is {end!r}, expected {stop:g} s")
    for name, value in values.items():
        if name.startswith("xdut_") and name.endswith("_initial_v") and value != 0:
            raise Incomplete(f"{name} is {value!r}, expected a discharged top plate")
        # Only a first-event measurement can be absent. Every peak has a time,
        # even for a tied junction or a trace that peaks at the initial sample.
        if name.endswith("_at_s") or (name in EVENTS and value != ABSENT_EVENT_S):
            if not 0 <= value <= end:
                raise Incomplete(f"{name} is {value!r}, outside [0, {end:g}] s")


def start_row(values: dict, inventory: soa.Inventory, pairs: soa.TerminalPairs):
    """Condition summary, junction rows and stress rows of one startup trace."""
    junction_rows = []
    for key, device, metric, anode, cathode, branch in junctions(inventory):
        junction_rows.append({
            "device": device, "junction": metric, "anode": anode, "cathode": cathode,
            "peak_v": values[key], "at_s": values[key + "_at_s"],
            "current_a": values[key + "_current_a"] if branch else "",
        })
    score = soa.score(inventory, pairs.extrema(values))
    for row in junction_rows:  # two independent reductions of the same trace
        if abs(score.peaks[row["device"]][row["junction"]] - row["peak_v"]) > 1e-9:
            raise Incomplete(f"{row['device']} {row['junction']}: reductions disagree")
    stress_rows = [{"device": name, **{k: score.peaks[name][k] for k in
                    ("vgs", "vgd", "vds", "vbs_reverse", "vbd_reverse")}} for name in inventory.mos]

    def worst(metrics):
        return max((row[m], f"{row['device']} {m}") for row in stress_rows for m in metrics)
    # A tied junction reads exactly 0 V; the limiting one is the least
    # reverse-biased junction between two different nets.
    limiting = max((r for r in junction_rows if r["anode"] != r["cathode"]), key=lambda r: r["peak_v"])
    gate, gate_at = worst(("vgs", "vgd"))
    drain, drain_at = worst(("vds",))
    reverse, reverse_at = worst(("vbs_reverse", "vbd_reverse"))
    foreign = [d.model for d in inventory.mos.values() if d.model not in soa.THICK_OXIDE_MOS]
    row = {
        "forward_peak_v": max(r["peak_v"] for r in junction_rows),
        "junctions_above_0v": sum(r["peak_v"] > 0 for r in junction_rows),
        "junctions_observed": len(junction_rows),
        "limiting_junction": f"{limiting['device']} {limiting['junction']}",
        "limiting_anode": limiting["anode"], "limiting_cathode": limiting["cathode"],
        "limiting_v": limiting["peak_v"], "limiting_at_s": limiting["at_s"],
        "limiting_current_a": limiting["current_a"],
        "gate_peak_v": gate, "gate_device": gate_at, "drain_peak_v": drain, "drain_device": drain_at,
        "reverse_peak_v": reverse, "reverse_device": reverse_at,
        "vout_peak_v": values["vout_peak_v"], "vout_peak_at_s": values["vout_peak_at_s"],
        "vout_min_v": values["vout_min_v"],
        **{name: "not seen" if values[name] == ABSENT_EVENT_S else values[name] for name in EVENTS},
        **{f"vout_{us}us_v": values[f"vout_{us}us_v"] for us in range(1, 10)},
        "vout_10us_v": values["vout_final_v"], "vin_peak_draw_a": values["vin_peak_draw_a"],
        "SOA.1": gate <= 5.5 and drain <= 10.5,
        "SOA.2": all(r["peak_v"] <= 0 for r in junction_rows),
        "SOA.3": not foreign, "SOA.5": values["vout_peak_v"] <= VOUT_CEILING_V,
        "SOA.6": reverse <= 5.5,
    }
    return row, junction_rows, stress_rows


def off_row(key: tuple, values: dict) -> dict:
    """Shutdown draw of one point and the bound that applies to it, if any."""
    _, temp, vin = key
    group = "hot" if temp == 125 else "p5" if (temp, vin) == (27.0, 3.3) else ""
    limit = SD_LIMITS_A.get(group)
    draw = values["off_vin_mean_draw_a"]
    return {
        "off_vin_mean_draw_a": draw, "window_s": values["off_window_s"],
        "off_vout_mean_v": values["off_vout_mean_v"], "vout_at_fall_v": values["vout_at_fall_v"],
        "off_vref_mean_draw_a": values["off_vref_mean_draw_a"],
        "limit_a": limit if limit else "", "SD.1": "characterization" if limit is None else draw <= limit,
    }


def case_of(slug: str) -> tuple[str, str, str]:
    """``(case, prebias, reference)`` of a P45 experiment name written by bench.py."""
    starts = [("start", prebias, reference) for prebias in bench.PREBIAS for reference in bench.VREF_V]
    for case, prebias, reference in [("off", "zero", "nom"), *starts]:
        if slug == bench.slug_of(case, "p45", prebias, reference):
            return case, prebias, reference
    raise Incomplete(f"{slug}: not a P45 experiment of this bench")


def reduce(sources: list[str]):
    conditions, junction_rows, stress_rows = [], [], []
    seen = {}
    for source in sources:
        slug, record = source.strip("/").split("/")
        if slug in seen:  # the same conditions again would be counted twice
            raise Incomplete(f"{slug}: given twice ({seen[slug]} and {record})")
        seen[slug] = record
        case, prebias, reference = case_of(slug)
        tb, pairs, _, points, measurements = verified_record(SIM / slug / "records" / f"{record}.md")
        found = {(p.corner.name, float(p.temp_c), round(p.vdd, 6)): measurements[p.corner_id] for p in points}
        if set(found) != P45:
            raise Incomplete(f"{source}: missing {sorted(P45 - set(found))[:3]}, "
                             f"unexpected {sorted(set(found) - P45)[:3]}")
        for key, values in sorted(found.items()):
            try:
                check_conditions(tb, case, prebias, reference, key[2], values)
            except Incomplete as exc:
                raise Incomplete(f"{source} {key}: {exc}") from None
            identity = {"experiment": slug, "record": record, "process": key[0], "temp_c": key[1], "vin_v": key[2],
                        "vout_initial_v": values["vout_initial_v"]}
            if case == "start":
                row, js, ss = start_row(values, pairs.inventory, pairs)
                junction_rows += [{**identity, **j} for j in js]
                stress_rows += [{**identity, **s} for s in ss]
            else:
                row = off_row(key, values)
            conditions.append({**identity, **row})
        for note in notes(tb):
            print(f"note: {source}: {note}", file=sys.stderr)
    return conditions, junction_rows, stress_rows


def notes(tb) -> list[str]:
    """What a reader must know about a record that is valid for its own inputs."""
    found = []
    if not tb.captured_netlist().decode().startswith(bench.DESIGN.read_text().rstrip() + "\n"):
        found.append("its circuit is not the checked-in design")
    if "xdut_xleg1_go_initial_v" not in tb.measure:
        found.append("superseded initial conditions: b was constrained and go was free")
    if (tb.measure["first_clock_s"], tb.measure["first_delivery_s"]) != (bench.FIRST_CLOCK, bench.FIRST_DELIVERY):
        found.append("first_clock_s and first_delivery_s use a superseded definition and are unreliable")
    return found


def table(rows: list[dict]) -> str:
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def main(argv: list[str]) -> int:
    out = Path(argv[0])
    try:
        conditions, junction_rows, stress_rows = reduce(argv[1:])
    except ValueError as exc:
        print(f"refused, nothing graded: {exc}", file=sys.stderr)
        return 2
    groups = {"conditions.csv": [c for c in conditions if "SOA.2" in c],
              "shutdown.csv": [c for c in conditions if "SD.1" in c]}
    out.mkdir(parents=True)  # a reduction is never overwritten
    for name, rows in groups.items():
        if rows:
            (out / name).write_text(table(rows))
    for name, rows in (("junctions", junction_rows), ("stress", stress_rows)):
        if rows:
            (out / f"{name}.csv.gz").write_bytes(gzip.compress(table(rows).encode(), mtime=0))
    failures = 0
    for rows in groups.values():
        for name in [k for k in (rows[0] if rows else ()) if k.startswith(("SOA.", "SD."))]:
            misses = sum(c[name] is False for c in rows)
            passed = sum(c[name] is True for c in rows)
            failures += misses
            print(f"{name}: {passed} pass, {misses} miss, {len(rows) - passed - misses} ungraded")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
