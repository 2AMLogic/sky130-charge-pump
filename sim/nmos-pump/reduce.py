"""Reduce recorded fleet runs to per-condition verdicts.

    python3 nmos-pump/reduce.py OUT_DIR SLUG/RECORD_ID [SLUG/RECORD_ID ...]

Reads each record's frozen testbench and the fleet report kept beside it,
refuses anything but the 45 requested points run once each to the requested
end with finite measurements, and writes

    conditions.csv     one row per start-up condition: peaks, limiting device, verdicts
    shutdown.csv       one row per shutdown condition: VIN draw and verdict
    junctions.csv.gz   every junction: signed peak, its time, its current
    stress.csv.gz      every MOSFET: |VGS|, |VGD|, |VDS| and both reverse biases
"""
from __future__ import annotations

import csv
import gzip
import io
import json
import math
from pathlib import Path
import sys

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bench import junctions
from harness import soa

PROCESSES = ("tt", "ff", "ss", "fs", "sf")
P45 = {(p, t, v) for p in PROCESSES for t in (-40.0, 27.0, 125.0) for v in (2.97, 3.3, 3.63)}
VOUT_CEILING_V = 5.2
SD_LIMITS_A = {"p5": 1e-6, "hot": 5e-6}


class Incomplete(ValueError):
    """A record that cannot support a verdict."""


def points(report: dict, names, end_s: float) -> dict:
    """``(process, temp, vin) -> measurements``, or :class:`Incomplete`."""
    out = {}
    for corner in report["corners"]:
        key = (corner["process"], float(corner["temperature_c"]), round(float(corner["params"]["vdd_val"]), 6))
        if key in out:
            raise Incomplete(f"{key}: returned twice")
        if corner.get("status") != "pass" or corner.get("engine_exit_code", 0) != 0:
            raise Incomplete(f"{key}: status {corner.get('status')!r}")
        values = {m["name"].removeprefix("m_"): m.get("value") for m in corner["measurements"]}
        bad = [n for n in names if not isinstance(values.get(n), (int, float)) or not math.isfinite(values[n])]
        if bad:
            raise Incomplete(f"{key}: missing or non-finite {bad[:3]}")
        if values["end_s"] < end_s * (1 - 1e-9):
            raise Incomplete(f"{key}: truncated at {values['end_s']} s")
        out[key] = values
    if set(out) != P45:
        raise Incomplete(f"missing {sorted(P45 - set(out))[:3]}, unexpected {sorted(set(out) - P45)[:3]}")
    return out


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
        "first_clock_s": values["first_clock_s"],
        "first_delivery_s": values["first_delivery_s"] if values["first_delivery_s"] < 1 else "not seen",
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


def load(slug: str, record: str):
    bundle = SIM / slug / "corners" / record
    manifest = json.loads((bundle / "frozen/tb.json").read_text())
    path = bundle / "report.json"
    text = path.read_text() if path.is_file() else gzip.decompress((bundle / "report.json.gz").read_bytes()).decode()
    return manifest, (bundle / "frozen" / manifest["netlist"]).read_text(), json.loads(text)


def reduce(sources: list[str]):
    conditions, junction_rows, stress_rows = [], [], []
    for source in sources:
        slug, record = source.strip("/").split("/")
        manifest, deck, report = load(slug, record)
        end = float(manifest["checks"]["end_s"]["min"])
        inventory = soa.inventory(deck)
        pairs = soa.TerminalPairs.of(inventory)
        start = "first_delivery_s" in manifest["measure"] and "off_window_s" not in manifest["measure"]
        names = [*manifest["measure"], *(pairs.measures if start else ())]
        for key, values in sorted(points(report, names, end).items()):
            identity = {"experiment": slug, "record": record, "process": key[0], "temp_c": key[1], "vin_v": key[2],
                        "vout_initial_v": values["vout_initial_v"]}
            if start:
                row, js, ss = start_row(values, inventory, pairs)
                junction_rows += [{**identity, **j} for j in js]
                stress_rows += [{**identity, **s} for s in ss]
            else:
                row = off_row(key, values)
            conditions.append({**identity, **row})
    return conditions, junction_rows, stress_rows


def table(rows: list[dict]) -> str:
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def main(argv: list[str]) -> int:
    out = Path(argv[0])
    conditions, junction_rows, stress_rows = reduce(argv[1:])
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
