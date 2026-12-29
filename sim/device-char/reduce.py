#!/usr/bin/env python3
"""Turn the committed ``klt sim`` reports into the committed tables (issue #35).

    python3 sim/device-char/reduce.py

Reads ``reports/*.json.gz``; writes ``results/``:

    ron.csv      every on-resistance point (ohm*um)
    charge.csv   every charge point (fC/um, magnitudes)
    worst.csv    per device, quantity and bias: the largest value and where
    b8.csv       record 0001 section B.8 beside the values measured here
    summary.json width scaling, provenance and the headline worst corners

Refuses a report with a missing, repeated or non-passing corner, a missing
measurement, or (batch reports) a worker toolchain off ``sim/toolchain.json``.
"""

from __future__ import annotations

import csv
import gzip
import importlib.util
import io
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from harness import batch  # noqa: E402

# Loaded by path, under its own name: "gen" alone is ambiguous on sys.path.
_spec = importlib.util.spec_from_file_location("device_char_gen", HERE / "gen.py")
gen = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gen)

FULL = [(p, t, v) for p in gen.PROCESS for t in gen.TEMPS_C for v in gen.VIN_V]


def load(stem: str, grid: list) -> tuple[dict, dict]:
    """``(report, {(process, temp, vin): {measurement: value}})``."""
    report = json.loads(gzip.decompress((HERE / "reports" / f"{stem}.json.gz").read_bytes()))
    request = json.loads((HERE / f"{stem}.request.json").read_text())
    wanted = {m["name"] for m in request["measurements"]}
    points: dict = {}
    for corner in report["corners"]:
        key = (corner["process"], float(corner["temperature_c"]), float(corner["params"]["vdd_val"]))
        if key in points:
            raise SystemExit(f"{stem}: repeated corner {key}")
        errors = [d for d in corner.get("diagnostics") or [] if d.get("severity") == "error"]
        if corner["status"] != "pass" or errors:
            raise SystemExit(f"{stem}: {key} status {corner['status']} {errors}")
        values = {m["name"]: m["value"] for m in corner["measurements"]}
        bad = [n for n in wanted if not isinstance(values.get(n), (int, float))
               or not math.isfinite(values[n])]
        if bad:
            raise SystemExit(f"{stem}: {key} lacks {sorted(bad)[:5]}")
        points[key] = values
    if set(points) != set(grid):
        raise SystemExit(f"{stem}: {len(points)} corners, expected {len(grid)}")
    return report, points


def check_worker(stem: str, report: dict) -> dict:
    pins = json.loads((HERE.parent / "toolchain.json").read_text())
    revision, banner = batch.worker_toolchain(report)
    if revision != pins["pdk_version"] or f"ngspice-{pins['ngspice_min_major']}" not in banner:
        raise SystemExit(f"{stem}: worker toolchain {revision!r} / {banner!r} is off the pins")
    remote = report["environment"]["remote"]
    jobs = [m["job_id"] for m in remote.get("fleet") or [remote]]
    return {"pdk": revision, "ngspice": banner, "jobs": jobs,
            "models_lib_sha256": report["environment"].get("models_lib_sha256")}


def num(value: float) -> str:
    return f"{value:.6g}"


def table(header: list[str], rows: list[list]) -> str:
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return out.getvalue()


def vsb_label(vsb) -> str:
    return "vin" if vsb == "vin" else num(vsb)


def ron_rows(points: dict) -> list[dict]:
    rows = []
    for kind in gen.DEVICES:
        for vsb in gen.VSB:
            for vgs in gen.VGS_V:
                for width in gen.FINGER_W_UM:
                    name = f"rho_{kind[0]}_g{gen.tag(vgs)}_b{gen.tag(vsb)}_w{width:g}"
                    for key in FULL:
                        rows.append({"device": kind, "quantity": "ron", "bias_v": vgs, "vsb": vsb,
                                     "w": width, "key": key, "value": points[key][name]})
    return rows


#: quantity -> (measurement prefix, terminal, levels)
CHARGE = {
    "qg_gate": ("qg", "g", gen.QG_LEVELS_V),    # gate charge, V_GS 0 -> level, V_DS = 0
    "qg_drain": ("qg", "d", gen.QG_LEVELS_V),   # drain's share of that transition
    "qd_drain": ("qd", "d", gen.QD_LEVELS_V),   # off-state drain charge, V_DS 0 -> level
    "qd_gate": ("qd", "g", gen.QD_LEVELS_V),    # gate (Miller) share of that transition
}


def charge_rows(points: dict) -> list[dict]:
    rows = []
    for kind in gen.DEVICES:
        for vsb in gen.VSB:
            for quantity, (mode, term, levels) in CHARGE.items():
                for level in levels:
                    name = f"i{term}_{mode}_{kind[0]}_b{gen.tag(vsb)}_{gen.tag(level)}"
                    for key in FULL:
                        rows.append({"device": kind, "quantity": quantity, "bias_v": level,
                                     "vsb": vsb, "w": gen.FINGER_W_UM[0], "key": key,
                                     "value": abs(points[key][name]) / gen.TOTAL_W_UM * 1e15})
    return rows


def worst_rows(rows: list[dict]) -> list[list]:
    """Largest value per (device, quantity, bias, vsb) at the reference width.
    Where the bias does not depend on VIN the three VIN points are one device
    state, and ``vin_v`` reads ``any``."""
    worst: dict = {}
    for row in rows:
        if row["w"] != gen.FINGER_W_UM[0]:
            continue
        group = (row["device"], row["quantity"], row["bias_v"], row["vsb"])
        if group not in worst or row["value"] > worst[group]["value"]:
            worst[group] = row
    out = []
    for (device, quantity, bias, vsb), row in worst.items():
        process, temp, vin = row["key"]
        out.append([device, quantity, num(bias), vsb_label(vsb), process, num(temp),
                    f"{vin:.2f}" if vsb == "vin" else "any", num(row["value"])])
    return out


def width_scaling(rows: list[dict]) -> dict:
    ref, other = gen.FINGER_W_UM
    values = {(r["device"], r["bias_v"], r["vsb"], r["key"], r["w"]): r["value"] for r in rows}
    out = {}
    for kind in gen.DEVICES:
        out[kind] = {}
        for label, floor in (("all_vgs", 0.0), ("vgs_ge_2p97", 2.97), ("vgs_ge_4p5", 4.5)):
            ratios = [(values[(d, b, s, k, other)] / v, b, s, k)
                      for (d, b, s, k, w), v in values.items()
                      if d == kind and w == ref and b >= floor]
            worst = max(ratios, key=lambda item: abs(item[0] - 1))
            out[kind][label] = {
                "min_ratio": float(num(min(r[0] for r in ratios))),
                "max_ratio": float(num(max(r[0] for r in ratios))),
                "largest_deviation_at": {"vgs_v": worst[1], "vsb": worst[2], "corner": list(worst[3])},
            }
    return out


def charge_numerics(grid_points: dict) -> dict:
    """Largest relative change of any charge measurement at CHECK_POINT."""
    base = grid_points[gen.CHECK_POINT]
    out = {"corner": list(gen.CHECK_POINT)}
    for stem, label in (("check-fine", "time_step_over_10"), ("check-slow", "ramp_time_times_10")):
        values = load(stem, [gen.CHECK_POINT])[1][gen.CHECK_POINT]
        changes = {name: abs(values[name] / base[name] - 1) for name in values}
        name = max(changes, key=changes.get)
        out[label] = {"largest_change_pct": float(num(100 * changes[name])), "measurement": name}
    return out


def threshold(points: dict) -> dict:
    """Tangent at the highest centered slope of |I|, extrapolated to zero."""
    values = points[("tt", 27.0, 3.30)]
    out = {}
    for kind in gen.DEVICES:
        volts = [mv / 1000 for mv in range(550, 2001, 50)]
        amps = [abs(values[f"{kind[0]}_{round(v * 1000)}_a"]) for v in volts]
        slope, k = max(((amps[i + 1] - amps[i - 1]) / 0.1, i) for i in range(1, len(volts) - 1))
        out[kind] = volts[k] - amps[k] / slope
    return out


def b8_rows(ron: dict, vth: dict, cap: dict) -> list[list]:
    ref = json.loads((HERE / "b8_reference.json").read_text())
    rows: list[list] = []

    def add(quantity, point, recorded, measured):
        rows.append([quantity, point, num(recorded), num(measured),
                     num(100 * (measured - recorded) / abs(recorded))])

    keys = {name: (p, float(t), float(v)) for name, (p, t, v) in ref["points"].items()}
    columns = ref["resistance_kohm_um"]["_columns"]
    for point, key in keys.items():
        for column, recorded in zip(columns, ref["resistance_kohm_um"][point]):
            add(f"{column}_kohm_um", point, recorded, ron[key][column] / 1000)
    for point, recorded in ref["static_36ma"].items():
        if point.startswith("_"):
            continue
        values = ron[keys[point]]
        measured = (values["b8_drop_36ma_v"] * 1000, values["b8_drop_36ma_v"] / 0.036,
                    values["b8_anode_minus_well_v"] * 1000)
        for column, old, new in zip(ref["static_36ma"]["_columns"], recorded, measured):
            add(f"36ma_{column}", point, old, new)
    for label, recorded in ref["nwell_current_na_per_100um"].items():
        point, volts, _ = label.split()
        add(f"nwell_current_{volts}V_na", point, recorded,
            ron[keys[point]][f"b8_i_pwell_{round(float(volts) * 1000)}_a"] * 1e9)
    for kind in gen.DEVICES:
        add(f"threshold_{kind}_v", "N0", ref["threshold_v"][kind], vth[kind])
        add(f"gate_capacitance_{kind}_ff_per_um", "N0", ref["gate_capacitance_ff_per_um"][kind],
            cap[f"cg_{kind[0]}_f_per_um"] * 1e15)
    return rows


def build() -> dict[str, str]:
    """``{file name under results/: content}``."""
    ron_report, ron_points = load("ron", FULL)
    charge_report, charge_points = load("charge", FULL)
    n0 = [("tt", 27.0, 3.30)]
    _, vth_points = load("b8-threshold", n0)
    _, cap_points = load("b8-gatecap", n0)

    reports = [json.loads(gzip.decompress(p.read_bytes()))
               for p in sorted((HERE / "reports").glob("*.json.gz"))]
    if len({r["environment"].get("models_lib_sha256") for r in reports}) != 1:
        raise SystemExit("the reports were not run against one model library")

    ron = ron_rows(ron_points)
    charge = charge_rows(charge_points)
    corner = lambda r: [r["key"][0], num(r["key"][1]), f"{r['key'][2]:.2f}"]
    files = {
        "ron.csv": table(
            ["device", "vgs_v", "vsb_v", "finger_w_um", "process", "temp_c", "vin_v", "ron_ohm_um"],
            [[r["device"], num(r["bias_v"]), vsb_label(r["vsb"]), num(r["w"]), *corner(r),
              num(r["value"])] for r in ron]),
        "charge.csv": table(
            ["device", "quantity", "level_v", "vsb_v", "process", "temp_c", "vin_v", "charge_fc_per_um"],
            [[r["device"], r["quantity"], num(r["bias_v"]), vsb_label(r["vsb"]), *corner(r),
              num(r["value"])] for r in charge]),
        "worst.csv": table(
            ["device", "quantity", "bias_v", "vsb_v", "process", "temp_c", "vin_v", "value"],
            worst_rows(ron + charge)),
        "b8.csv": table(["quantity", "point", "recorded", "measured", "difference_pct"],
                        b8_rows(ron_points, threshold(vth_points), cap_points[n0[0]])),
    }
    files["summary.json"] = json.dumps({
        "units": {"ron": "ohm*um", "charge": "fC/um (magnitude)", "total_width_um": gen.TOTAL_W_UM,
                  "length_um": gen.L_UM},
        "finger_width_um": {"reference": gen.FINGER_W_UM[0], "check": gen.FINGER_W_UM[1]},
        "charge_numerics": charge_numerics(charge_points),
        "width_scaling_ron_ratio_check_over_reference": width_scaling(ron),
        "provenance": {"ron": check_worker("ron", ron_report),
                       "charge": check_worker("charge", charge_report)},
    }, indent=1) + "\n"
    return files


if __name__ == "__main__":
    (HERE / "results").mkdir(exist_ok=True)
    for name, content in build().items():
        (HERE / "results" / name).write_text(content)
        print(f"results/{name}: {content.count(chr(10))} lines")
