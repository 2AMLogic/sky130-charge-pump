"""Reduce finished converter records using their frozen inputs and raw logs."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import gzip
import hashlib
from io import StringIO
import json
import math
from pathlib import Path
import re
import sys
from types import SimpleNamespace

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM))
from converter.audit import junctions
from converter.grade_controls import grade
from converter.window import window_measures
from harness import (batch, charge_pump, corners, report as harness_report, runner, soa,
                     testbench, toolchain as toolchain_mod)


#: A MOSFET outside the rated family (SOA.3) is scored by name, so its
#: terminal peaks carry no pass: they were never checked against a limit.
UNRATED_GRADE = "unverified (device family not rated for the pumped path)"

# Frozen manifests store the guards alongside the measurements. Associate each
# derived observation with the window or event that makes its value usable.
STEADY_WINDOW = ("window_start_error_s", "window_s")
OFF_WINDOW = ("off_start_error_s", "off_window_s")
STEADY_MEASURES = (set(window_measures(1)) - set(STEADY_WINDOW)
                   | {"vin_energy_j", "vin_mean_draw_w", "overshoot_excess_v",
                      "steady_leg1_source_well_v", "skip_cycle_seen"})
PREREQUISITES = {
    **dict.fromkeys(STEADY_MEASURES, STEADY_WINDOW),
    **dict.fromkeys(("skip_begin_s", "skip_end_s", "skip_dwell_s", "out_at_skip_v",
                     "out_at_resume_v", "comparator_at_skip_v", "comparator_at_resume_v"),
                    (*STEADY_WINDOW, "skip_cycle_seen")),
    **dict.fromkeys(("first_delivery_s", "f1_at_delivery_v", "f2_at_delivery_v", "well_at_delivery_v",
                     "gate1_at_delivery_v", "gate2_at_delivery_v", "transfer1_at_delivery_a",
                     "transfer2_at_delivery_a", "precharge_at_delivery_a", "well_delta_q_at_delivery_c"),
                    ("delivery_seen",)),
    **dict.fromkeys(("clock_rise1_s", "clock_rise2_s", "clock_period_s",
                     "transfer1_cycle_c", "transfer2_cycle_c"), ("clock_cycle_seen",)),
    **dict.fromkeys(("discharge_v", "discharged"), ("discharge_sample_error_s",)),
    "post_step_excursion_v": ("pre_step_sample_error_s",),
    "settle_upper_s": ("ending_in_band",),
}
EVENT_FLAGS = {"skip_cycle_seen", "clock_cycle_seen", "delivery_seen", "ending_in_band"}

_COVERAGE_RE = re.compile(r"(\d+) of (\d+) requested points completed \((\d+) results supplied\)")
#: ``- `tt_27c_3.30v` ok: log `...` (sha256 <hex>), deck `...``
_RAW_POINT_RE = re.compile(r"- `(?P<corner>[^`]+)` (?P<status>\w+): log `(?P<log>[^`]+)`"
                           r"(?: \(sha256 (?P<sha>[0-9a-f]{64})\))?, deck `(?P<deck>[^`]+)`")
#: ``- `out_mean_v`: min 1 (@tt_27c_3.30v), max 2 (@ss_27c_3.30v), mean ...``
_SUMMARY_RE = re.compile(r"(?m)^- `(?P<name>\w+)`: min (?P<min>\S+) \(@(?P<min_at>[^)]+)\), "
                         r"max (?P<max>\S+) \(@(?P<max_at>[^)]+)\)")


def executable(bounds: dict) -> bool:
    """A check states a limit only when it carries ``min`` or ``max``.

    A manifest may describe a check in prose (``description``) or bound only
    its spread. Neither can pass or fail one point's value, so neither makes
    a measurement -- or a timing prerequisite resting on it -- verified.
    """
    return "min" in bounds or "max" in bounds


def graded(value: float, bounds: dict) -> str:
    """``met``/``unmet`` against a manifest check, ``measured`` when unbounded."""
    if not executable(bounds):
        return "measured"
    return "met" if bounds.get("min", -math.inf) <= value <= bounds.get("max", math.inf) else "unmet"


def observation_grade(name, values, checks):
    """Grade a measurement only when its required timing evidence holds."""
    guards = PREREQUISITES.get(name, ())
    if name.startswith("off_") and name not in OFF_WINDOW:
        guards = OFF_WINDOW
    for guard in guards:
        if guard in EVENT_FLAGS:
            valid = values.get(guard) == 1
        else:
            valid = guard in values and graded(values[guard], checks.get(guard, {})) == "met"
        if not valid:
            return f"unverified (timing prerequisite: {guard})"
    return graded(values[name], checks.get(name, {}))


def requested_points(record, bundle, report, grid, request):
    """The PVT points this run actually requested, per its own recorded request.

    ``--corners`` narrows the manifest grid for one submission (the fleet's
    full-load slices are per-process shards), so completeness is judged against
    the request that ran -- never against a re-expansion of the manifest --
    while coverage of the manifest grid is reported separately.
    """
    match = _COVERAGE_RE.search(report)
    if (bundle / "INCOMPLETE").exists() or not match or len(set(match.groups())) != 1:
        raise ValueError(f"{record}: incomplete simulator results")
    asked = int(match.group(2))
    if request is not None:
        axes = request.get("corners") or {}
        processes = set(axes.get("process") or [])
        temps = {round(float(t), 6) for t in axes.get("temperature_c") or []}
        supplies = {round(float(v), 6) for v in (axes.get("params") or {}).get("vdd_val") or []}
        points = [p for p in grid if p.corner.name in processes
                  and round(p.temp_c, 6) in temps and round(p.vdd, 6) in supplies]
        if len(points) != len(processes) * len(temps) * len(supplies):
            raise ValueError(f"{record}: the recorded request names points outside the manifest grid")
    else:
        ids = {p.stem for p in bundle.glob("*.log")}
        points = [p for p in grid if p.corner_id in ids]
        if len(points) != len(ids):
            raise ValueError(f"{bundle}: raw corner inventory differs from the frozen manifest")
    if len(points) != asked:
        raise ValueError(f"{record}: the record reports {asked} requested point(s), "
                         f"its recorded request has {len(points)}")
    return points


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
    return {name: value for name, value in values.items() if name in expected}


def point_rows(tb, pairs, identity, values):
    end = values["end_s"]
    if end < tb.checks["end_s"]["min"]:
        raise ValueError("transient ended early")
    extrema = pairs.extrema(values)
    scored = soa.score(pairs.inventory, extrema)
    peaks = scored.peaks
    # SOA.3: a MOSFET outside the rated family is scored by name, and soa.score
    # then skips its terminal checks -- so its peaks are ungraded, not met.
    unrated = {v.device for v in scored.violations if v.metric == "device_family"}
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
        rated = dev.name not in unrated
        stress.append({**identity, "device": dev.name, "model": dev.model, "metric": "device_family",
                       "value_v": "", "limit_v": "", "grade": "met" if rated else "unmet"})
        for metric, limit in (("vgs", 5.5), ("vgd", 5.5), ("vds", 10.5),
                              ("vbs_reverse", 5.5), ("vbd_reverse", 5.5)):
            value = peaks[dev.name][metric]
            stress.append({**identity, "device": dev.name, "model": dev.model, "metric": metric,
                           "value_v": value, "limit_v": limit,
                           "grade": ("met" if value <= limit else "unmet") if rated
                                    else UNRATED_GRADE})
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
        elif metric == "device_family":
            item.update(row="SOA.3", status="ratified")
        elif metric == "plate":
            item.update(row="SOA.4", status="proposed")
        else:
            item.update(row=metric, status="characterization")
    return junction_rows, stress


def check_report_identity(tb, request, report):
    """Verify the frozen circuit, submitted definitions and klt report stamp."""
    body_sha = hashlib.sha256(batch.compose_body(tb).encode()).hexdigest()
    environment = report.get("environment") or {}
    reported = environment.get("netlist_sha256")
    if reported != body_sha:
        raise ValueError(f"batch report circuit digest {reported!r} is not the frozen body "
                         f"{body_sha!r}")
    claimed = ((report.get("provenance") or {}).get("input") or {}).get("content_hash")
    if claimed != "sha256:" + body_sha:
        raise ValueError(f"batch report input provenance {claimed!r} is not the frozen body")
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", environment.get("netlist_identity") or ""):
        raise ValueError("batch report carries no valid netlist_identity")
    for field, definition in batch.analysis_and_measurements(tb).items():
        if request.get(field) != definition:
            raise ValueError(f"batch request {field} differs from the frozen manifest")

    # klt sim_netlist_identity.request_identity (client 2996166) hashes the
    # measurement definition separately from dispatch settings and corner axes.
    # Harness measurement specs contain only name and expr, as checked above.
    definition = {k: v for k, v in request.items()
                  if k not in {"corners", "exclude", "backend", "remote", "batch", "options"}}
    options = {k: v for k, v in request.get("options", {}).items() if k != "require_pdk_match"}
    if options:
        definition["options"] = options
    canonical = json.dumps(definition, sort_keys=True, separators=(",", ":")).encode()
    if environment.get("request_identity") != "sha256:" + hashlib.sha256(canonical).hexdigest():
        raise ValueError("batch report request_identity differs from the submitted request")
    if (Counter(m.get("name") for m in report.get("measurements") or [])
            != Counter(m["name"] for m in request["measurements"])):
        raise ValueError("batch report measurement identity differs from the submitted request")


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


def record_field(report: str, label: str) -> str:
    """One field as emitted by harness.report, never a substring of a note."""
    values = re.findall(rf"(?m)^{re.escape(label)}: (.*)$", report)
    if len(values) != 1:
        raise ValueError(f"missing or repeated record field {label}")
    return values[0]


def raw_log_digests(bundle, report, points):
    """Check the raw inventory before indexing it, including rows without a digest."""
    raw = report.partition("\n## Raw evidence\n")[2].partition("\n## Summary\n")[0]
    digests = {}
    for line in raw.splitlines():
        if not line or line.startswith("Per-point raw simulator logs and composed decks, "):
            continue
        entry = _RAW_POINT_RE.fullmatch(line)
        if not entry:
            raise ValueError(f"{bundle}: malformed raw evidence entry {line!r}")
        corner = entry["corner"]
        if entry["status"] != "ok" or corner in digests:
            raise ValueError(f"{bundle}: unsuccessful or repeated raw result for {corner}")
        stem = f"corners/{bundle.name}/{corner}"
        if entry["log"] != stem + ".log" or entry["deck"] != stem + ".spice":
            raise ValueError(f"{bundle}: wrong raw evidence paths for {corner}")
        digests[corner] = entry["sha"]
    if digests.keys() != {p.corner_id for p in points}:
        raise ValueError(f"{bundle}: raw evidence entries differ from requested corners")
    return digests


def check_worker_toolchain(record, report, worker):
    """The worker's own observed toolchain, against the pins and the record.

    ``batch.worker_toolchain`` answers ``unknown`` for a value the report lacks
    or the shards disagree on. A report that does not say which PDK and engine
    produced it cannot be covered by the record's pins statement, so the
    reducer checks the observation here the way the collection path does
    before it records one.
    """
    pdk_version, ngspice = batch.worker_toolchain(worker)
    absent = [name for name, value in (("PDK revision", pdk_version),
                                       ("ngspice version", ngspice)) if value == "unknown"]
    if absent:
        raise ValueError(f"{record}: the batch report does not state the worker's "
                         + " or ".join(absent))
    pins = toolchain_mod.load_pins(SIM)
    python = record_field(report, "- Python").partition(" on ")[0]
    drifts = toolchain_mod.check(pdk_version, ngspice, python, pins)
    if drifts:
        raise ValueError(f"{record}: the batch toolchain is not the pinned one: {drifts[0]}")
    major = toolchain_mod.parse_ngspice_major(ngspice)
    if (f"({pdk_version}, via batch worker report)" not in record_field(report, "- PDK")
            or toolchain_mod.parse_ngspice_major(record_field(report, "- ngspice")) != major):
        raise ValueError(f"{record}: the record's environment does not state the worker's "
                         f"observed toolchain ({pdk_version}; ngspice-{major})")


def local_models(record, report):
    """Reconstruct the recorded PDK for deck composition without a host install."""
    config = json.loads((SIM / "pdk.json").read_text())
    name, variant = config["name"], config["default_variant"]
    pdk = re.fullmatch(r"(\S+) (\S+) \(([^,]+), via .+\)", record_field(report, "- PDK"))
    if not pdk or pdk.group(1, 2) != (name, variant) or "\n- Execution backend:" in report:
        raise ValueError(f"{record}: inconsistent local PDK or backend")
    version = pdk[3]
    ngspice = record_field(report, "- ngspice")
    python = record_field(report, "- Python").partition(" on ")[0]
    drifts = toolchain_mod.check(version, ngspice, python, toolchain_mod.load_pins(SIM))
    if drifts:
        raise ValueError(f"{record}: recorded toolchain is not the pinned one: {drifts[0]}")
    return SimpleNamespace(name=name, variant=variant, version=version,
                           model_lib=Path("/") / variant / config["model_lib"], design_include=None)


def check_local_deck(tb, models, point, bundle):
    """Compare every card, allowing only relocation and the runner's thread count."""
    path = bundle / (point.corner_id + ".spice")
    deck = path.read_text()
    # The absolute prefixes belong to the simulation host. Keep the variant
    # and model path, and the experiment, run ID and frozen fragment path.
    fragment = Path(tb.name) / "corners" / bundle.name / "frozen" / tb.include_path.name
    for directive, suffix, target in (("lib", models.model_lib.relative_to("/"), models.model_lib),
                                      ("include", fragment, tb.include_path)):
        pattern = rf'(?m)^\.{directive} "/(?:[^"\n]*/)?{re.escape(str(suffix))}"'
        deck = re.sub(pattern, lambda _: f'.{directive} "{target}"', deck, count=1)
    threads = re.search(r"(?m)^set num_threads=([1-9][0-9]*)$", deck)
    expected = runner.compose_deck(tb, models, point, num_threads=int(threads[1]) if threads else 0)
    if deck != expected:
        raise ValueError(f"{path}: deck differs from frozen testbench and corner")
    return expected.partition("\n")[0]


def check_log_extremes(record, extremes, corner, values):
    """First-candidate logs predating digests must match the published extrema
    at the named corners and stay within that envelope everywhere else."""
    if not extremes:
        raise ValueError(f"{record}: states neither retained log digests nor measured "
                         f"extremes, so its logs cannot be bound to the run")
    for name, value in values.items():
        stats = extremes.get(name)
        if stats is None:
            raise ValueError(f"{record}: {corner} log measures {name}, which the record "
                             f"never reported")
        try:
            low, high = float(stats["min"]), float(stats["max"])
        except ValueError:
            raise ValueError(f"{record}: unreadable reported extremes for {name}") from None
        # The record prints six significant digits (harness.report._fmt).
        slack = 1e-5 * max(abs(low), abs(high)) + 1e-12
        named = [bound for bound, at in (("min", stats["min_at"]), ("max", stats["max_at"]))
                 if at == corner]
        for bound in named:
            reported = low if bound == "min" else high
            if abs(value - reported) > slack:
                raise ValueError(f"{record}: {corner} log measures {name}={value!r}, but the "
                                 f"record reports its {bound} of {reported!r} at this corner")
        if not low - slack <= value <= high + slack:
            raise ValueError(f"{record}: {corner} log measures {name}={value!r}, outside the "
                             f"record's reported {low!r}..{high!r}")


def recorded_values(tb, points, bundle, request, report, *, allow_legacy_logs):
    digests = raw_log_digests(bundle, report, points)
    report_path = bundle / batch.REPORT_NAME
    packed = bundle / (batch.REPORT_NAME + ".gz")
    worker = None
    if report_path.is_file():
        worker = batch.read_json(report_path)
    elif packed.is_file():
        worker = json.loads(gzip.decompress(packed.read_bytes()))
    if worker is not None:
        # A worker report travels as its own file: bind it to this bundle's
        # frozen inputs before any of its values become evidence.
        if request is None:
            raise ValueError(f"{bundle}: batch report is missing its submitted request")
        check_report_identity(tb, request, worker)
        check_worker_toolchain(bundle, report, worker)
        return batch_values(tb, points, worker)
    if request is not None:
        raise ValueError(f"{bundle}: missing batch report for the submitted request")
    models = local_models(bundle, report)
    if {p.stem for p in bundle.glob("*.spice")} != digests.keys():
        raise ValueError(f"{bundle}: local deck inventory differs from the requested corners")
    # Never fall back to rounded summary values for a damaged digest list.
    legacy = allow_legacy_logs and not any(digests.values())
    if not legacy and not all(digests.values()):
        raise ValueError(f"{bundle}: missing retained log digest")
    extremes = {m["name"]: m for m in _SUMMARY_RE.finditer(report)} if legacy else {}
    found = {}
    for point in points:
        corner = point.corner_id
        title = check_local_deck(tb, models, point, bundle)
        raw = (bundle / (corner + ".log")).read_bytes()
        log = raw.decode()
        # ngspice lowercases the deck title. A missing or conflicting title
        # cannot identify this log, even when every measurement name matches.
        titles = re.findall(r"(?im)^Circuit:[ \t]*(.*)$", log)
        if not titles or any(line.strip().lower() != title.lower() for line in titles):
            raise ValueError(f"{bundle}: log circuit does not match the deck for {tb.name} @ {corner}")
        if not legacy and hashlib.sha256(raw).hexdigest() != digests[corner]:
            raise ValueError(f"{bundle}: log for {corner} is not the run's retained log")
        found[corner] = checked_values(log, set(tb.measure))
        if legacy:
            check_log_extremes(bundle, extremes, corner, found[corner])
    return found


def verified_record(record: Path, *, allow_legacy_logs: bool = False):
    """Bind a finished record to its own frozen inputs, request and outputs.

    Returns ``(tb, pairs, grid, points, {corner_id: values})``, or raises when
    any of them belongs to another run or a requested point has no usable
    result."""
    experiment = record.parent.parent
    bundle = experiment / "corners" / record.stem
    tb = testbench.load(bundle / "frozen")
    report = record.read_text()
    if (tb.name != experiment.name or record.parent.name != "records"
            or not report.startswith(f"# {record.stem}\n")
            or record_field(report, "**Experiment**") != tb.name):
        raise ValueError(f"{record}: inconsistent experiment or record ID")
    # A completed simulation can fail a device limit and still measure
    # shutdown current. A simulator error cannot support any grade.
    status = record_field(report, "**Status**")
    results = re.findall(r"(?m)^\*\*(PASS|FAIL|CHARACTERIZED|ERROR)\*\*", report)
    if status not in {"pass", "fail", "characterized"} or results != [status.upper()]:
        raise ValueError(f"{record}: incomplete or contradictory simulation status")
    if (record_field(report, "- **Netlist fragment SHA-256**") != f"`{tb.netlist_sha256}`"
            or record_field(report, "- **Manifest SHA-256**") != f"`{tb.manifest_sha256}`"):
        raise ValueError(f"{record}: frozen input hash disagrees with record")
    frozen = f"corners/{record.stem}/frozen"
    if (record_field(report, "- **Retained manifest**") != f"`{frozen}/tb.json`"
            or record_field(report, "- **Retained netlist fragment**") != f"`{frozen}/{tb.netlist.name}`"):
        raise ValueError(f"{record}: frozen input paths disagree with record")
    snapshot = experiment / "netlist-snapshots" / (record.stem + ".spice")
    if tb.captured_netlist() != snapshot.read_bytes().split(b"\n", 3)[-1]:
        raise ValueError(f"{record}: circuit snapshot differs from frozen netlist")
    pairs = charge_pump.soa_testbench(tb)
    grid = corners.build_grid(corners.resolve_corners(tb.corners), tb.temperatures_c,
                              corners.supply_points(tb.nominal_supply_v, tb.supply_tolerance))
    corners.check_unique_artifact_ids(grid)
    request_path = bundle / batch.REQUEST_NAME
    request = batch.read_json(request_path) if request_path.is_file() else None
    points = requested_points(record, bundle, report, grid, request)
    if record_field(report, "- Toolchain pins") != "**satisfied**":
        raise ValueError(f"{record}: missing pinned environment")
    measurements = recorded_values(tb, points, bundle, request, report, allow_legacy_logs=allow_legacy_logs)
    return tb, pairs, grid, points, measurements


def reduce_record(record: Path):
    tb, pairs, grid, points, measurements = verified_record(record, allow_legacy_logs=True)
    legacy_inrush = b"hsense sensed_draw 0 vin -1" in tb.captured_netlist().lower()
    results = {name: [] for name in ("junctions", "stress", "observations", "conditions")}
    results["coverage"] = [{
        "experiment": tb.name, "record": record.stem, "manifest_points": len(grid),
        "requested_points": len(points), "unrequested_points": len(grid) - len(points),
        "processes": " ".join(sorted({p.corner.name for p in points})),
        "complete_grid": "yes" if len(points) == len(grid) else "no",
    }]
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
            duration = values["window_s"]
            values.update(vin_energy_j=energy, vin_mean_draw_w=energy / duration if duration > 0 else "")
        for name in values:
            if name.startswith(("xdut_", "soa_p")):
                continue
            value = values[name]
            bounds = tb.checks.get(name, {})
            grade = observation_grade(name, values, tb.checks)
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
