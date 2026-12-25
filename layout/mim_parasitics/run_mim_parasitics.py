"""Extract the met3 MiM unit's plate parasitics at several plate sizes.

For each square plate size the runner draws one ``sky130_fd_pr__cap_mim_m3_1``
with ``klt gen cap_array``, adds a labelled substrate tap (net ``VSS``) and the
plate labels with ``klt draw``, and runs ``klt extract --parasitics``. From the
extraction report it takes the device capacitance and each plate's capacitance
to substrate. At :data:`DEFAULT_PLATE_UM` it repeats with a metal plane under
the bottom plate (met2, then met1), and draws the negative control: the bottom
plate tied to the substrate through its own tap, which must not yield a ratio.

The result is an extracted estimate from klt's curated deck, not silicon data,
and it makes no efficiency claim. Records are append-only under
``layout/mim_parasitics/reports/<record-id>/``::

    python3 layout/mim_parasitics/run_mim_parasitics.py
    python3 layout/mim_parasitics/run_mim_parasitics.py --check DIR

``--check`` needs neither ``klt`` nor the PDK: it verifies the bundle's digests
and recomputes every number from the committed extraction reports.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAYOUT_DIR = HERE.parent
ROOT = LAYOUT_DIR.parent
sys.path.insert(0, str(LAYOUT_DIR))
sys.path.insert(0, str(ROOT / "sim"))
import toolchain_pin  # noqa: E402
from harness import toolchain as sim_toolchain  # noqa: E402

REPORTS_DIR = HERE / "reports"
PDK_VARIANT = "sky130A"
DECK = "sky130"
TOP = "mim"
MIM_CLASS = "sky130_fd_pr__model__cap_mim"

#: Square plate sides, um: the 5 um smoke unit up to the 50 um of the bring-up
#: decks (``mwim=50``).
SIZES_UM = (5, 10, 20, 30, 50)
#: The size the harness's default ``cp_ratio`` is taken from, and the one the
#: under-metal variants and the negative control repeat.
DEFAULT_PLATE_UM = 50
#: ``lmax``/``wmax`` of the PDK's own Magic generator for this device
#: (libs.tech/magic/sky130A.tcl); larger plates are flagged in the record.
PDK_GENERATOR_MAX_UM = 30
#: Variant name -> the metal drawn under the whole bottom plate (layer, net).
UNDER_METAL = {"under_met2": (69, "SH"), "under_met1": (68, "SH")}
CONTROL = "tied_to_substrate"
#: A hand calculation further than this from the extraction must be explained.
EXPLAIN_ABOVE = 0.20

#: The PDK files the hand calculation reads, relative to the variant directory.
MAGIC_TECH = "libs.tech/magic/sky130A.tech"
NGSPICE_TABLE = "libs.tech/ngspice/parameters/typical.spice"

LIMITS = (
    "Extracted estimate from klt's curated `sky130` deck; not silicon data, not a DRC or LVS "
    "result, and no efficiency claim.",
    "Nominal (typical) interconnect corner only.",
    "The extractor charges coupling only between vertically adjacent metal levels and models no "
    "fringe shielding: metal two levels down (met1) does not change the reported substrate term.",
    "A substrate tie is seen only when the substrate net is also labelled elsewhere; every layout "
    "here carries a labelled `VSS` tap for that reason.",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# --- layout ------------------------------------------------------------------

def _rect(layer: int, datatype: int, x0: float, y0: float, x1: float, y1: float) -> dict:
    return {"layer": [layer, datatype], "rect_um": [x0, y0, x1, y1]}


def _substrate_tap(x: float, y: float) -> list[dict]:
    """A contacted p+ tap with an li1 pad, its lower-left contact at (x, y)."""
    return [
        _rect(66, 44, x, y, x + 0.17, y + 0.17),                    # licon
        _rect(65, 44, x - 0.5, y - 0.5, x + 1.0, y + 1.0),          # tap
        _rect(94, 20, x - 0.625, y - 0.625, x + 1.125, y + 1.125),  # psdm
        _rect(67, 20, x - 0.5, y - 0.5, x + 1.0, y + 1.0),          # li1
    ]


def draw_params(gen: dict, variant: str = "bare") -> dict:
    """The ``klt draw`` request laid over one generated capacitor."""
    ports = {p["name"]: p for p in gen["ports"]}
    side = ports["C0_BOT"]["width_um"]  # the square met3 bottom plate
    shapes = _substrate_tap(-12.0, 1.0)
    labels = [
        {"layer": [70, 5], "text": "CB", "at_um": [ports["C0_BOT"]["x_um"], ports["C0_BOT"]["y_um"]]},
        {"layer": [71, 5], "text": "CT", "at_um": [ports["C0_TOP"]["x_um"], ports["C0_TOP"]["y_um"]]},
        {"layer": [67, 5], "text": "VSS", "at_um": [-11.9, 1.1]},
    ]
    if variant in UNDER_METAL:
        layer, net = UNDER_METAL[variant]
        shapes.append(_rect(layer, 20, 0.0, 0.0, side, side))
        labels.append({"layer": [layer, 5], "text": net, "at_um": [side / 2, side / 2]})
    elif variant == CONTROL:
        # A met3 arm off the bottom plate, a via stack down to li1, and a tap
        # of its own: no metal is shared with the VSS tap, only the substrate.
        shapes.append(_rect(70, 20, -6.0, 0.5, 0.5, 2.5))
        shapes += [_rect(layer, 20, -5.5, 0.5, -4.0, 2.0) for layer in (69, 68)]
        shapes.append(_rect(67, 44, -5.0, 1.0, -4.83, 1.17))
        shapes += [_rect(69, 44, -5.0, 1.0, -4.8, 1.2), _rect(68, 44, -5.0, 1.0, -4.85, 1.15)]
        shapes += _substrate_tap(-5.0, 1.0)
    elif variant != "bare":
        raise ValueError(f"unknown variant {variant!r}")
    return {"base_gds": gen["gds_path"], "shapes": shapes, "labels": labels}


def cases() -> list[tuple[str, int, str]]:
    """``(name, plate side, variant)`` for every layout of a record."""
    found = [(f"w{size}_bare", size, "bare") for size in SIZES_UM]
    found += [(f"w{DEFAULT_PLATE_UM}_{v}", DEFAULT_PLATE_UM, v) for v in (*UNDER_METAL, CONTROL)]
    return found


# --- analysis ----------------------------------------------------------------

class InvalidRatio(ValueError):
    """The extraction does not separate the plate parasitic from the device."""


def plate_parasitics(extract: dict) -> dict:
    """Device capacitance and plate parasitics of one extraction, or refuse.

    Refused unless the report has exactly one MiM device between two distinct
    nets named ``CB`` and ``CT`` (no label merged into either -- a plate tied to
    the substrate reads ``CB|VSS``) and a positive ground term on each.
    """
    merged = extract.get("merged_net_labels")
    if merged:
        nets = ", ".join(str(entry.get("net")) for entry in merged)
        raise InvalidRatio(f"labels merged onto one net ({nets}): a plate is shorted")
    devices = extract.get("devices") or []
    if len(devices) != 1 or devices[0].get("class") != MIM_CLASS:
        raise InvalidRatio(f"expected exactly one {MIM_CLASS}, got {[d.get('class') for d in devices]}")
    if devices[0].get("nets") != {"a": "CB", "b": "CT"}:
        raise InvalidRatio(f"device is not between CB and CT: {devices[0].get('nets')}")
    nets = {n["net"]: n for n in (extract.get("parasitics") or {}).get("nets", [])}
    for name in ("CB", "CT"):
        if not (nets.get(name, {}).get("capacitance_ff") or 0) > 0:
            raise InvalidRatio(f"no positive ground capacitance reported for net {name}")
    coupled = {c["net"]: c["capacitance_ff"] for c in nets["CB"].get("coupled", [])}
    device_ff = devices[0]["params"]["c_f"] * 1e15
    bottom = nets["CB"]["capacitance_ff"]
    under = coupled.get("SH", 0.0)
    return {
        "device_ff": round(device_ff, 6),
        "bottom_to_substrate_ff": bottom,
        "top_to_substrate_ff": nets["CT"]["capacitance_ff"],
        "plate_to_plate_parasitic_ff": coupled.get("CT", 0.0),
        "bottom_to_under_metal_ff": under,
        "cp_ratio": round(bottom / device_ff, 6),
        "cp_top_ratio": round(nets["CT"]["capacitance_ff"] / device_ff, 6),
        "cp_ratio_with_under_metal": round((bottom + under) / device_ff, 6),
    }


def solve(matrix: list[list[float]], rhs: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting."""
    rows = [[*row, value] for row, value in zip(matrix, rhs)]
    n = len(rows)
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(rows[r][col]))
        rows[col], rows[pivot] = rows[pivot], rows[col]
        for r in range(n):
            if r != col:
                factor = rows[r][col] / rows[col][col]
                rows[r] = [a - factor * b for a, b in zip(rows[r], rows[col])]
    return [rows[i][n] / rows[i][i] for i in range(n)]


def fit_area_perimeter(points: list[tuple[float, float]]) -> dict:
    """Least squares ``C = area*w^2 + perimeter*4w + constant`` over ``(w, C)``."""
    basis = [(w * w, 4.0 * w, 1.0) for w, _ in points]
    normal = [[sum(row[i] * row[j] for row in basis) for j in range(3)] for i in range(3)]
    rhs = [sum(row[i] * c for row, (_, c) in zip(basis, points)) for i in range(3)]
    area, perimeter, constant = solve(normal, rhs)
    worst = max(abs(area * w * w + perimeter * 4 * w + constant - c) / c for w, c in points)
    return {
        "area_ff_per_um2": round(area, 8),
        "perimeter_ff_per_um": round(perimeter, 8),
        "constant_ff": round(constant, 6),
        "worst_relative_residual": round(worst, 6),
    }


def read_coefficients(pdk_dir: Path) -> dict:
    """The met3-to-substrate area and fringe coefficients from two PDK files."""
    def unique(path: Path, pattern: str) -> float:
        values = {float(v) for v in re.findall(pattern, path.read_text(), re.M)}
        if len(values) != 1:
            raise ValueError(f"{path.name}: expected one value for {pattern!r}, got {sorted(values)}")
        return values.pop()

    def first(path: Path, pattern: str) -> float:
        """The file's first match: Magic lists the nominal variant before its R/C corners."""
        match = re.search(pattern, path.read_text(), re.M)
        if not match:
            raise ValueError(f"{path.name}: no value for {pattern!r}")
        return float(match.group(1))

    magic, table = pdk_dir / MAGIC_TECH, pdk_dir / NGSPICE_TABLE
    return {
        "magic_tech": {
            "file": MAGIC_TECH, "sha256": sha256(magic),
            # aF -> fF
            "area_ff_per_um2": first(magic, r"^\s*defaultareacap\s+allm3\s+metal3\s+([\d.]+)") / 1000,
            "perimeter_ff_per_um": first(magic, r"^\s*defaultperimeter\s+allm3\s+metal3\s+([\d.]+)") / 1000,
        },
        "ngspice_table": {
            "file": NGSPICE_TABLE, "sha256": sha256(table),
            # F/m^2 -> fF/um^2 and F/m -> fF/um; the widest-wire, widest-space entry
            "area_ff_per_um2": unique(table, r"mcm3f_ca_w_2_400_s_9_000 = ([\d.e+-]+)") * 1e3,
            "perimeter_ff_per_um": unique(table, r"mcm3f_cf_w_2_400_s_9_000 = ([\d.e+-]+)") * 1e9,
        },
    }


def hand_calculation(coefficients: dict, side_um: float, extracted_ff: float) -> dict:
    """``C = Ca * side^2 + Cf * 4 * side`` on the met3 bottom plate, per source."""
    found = {}
    for name, c in coefficients.items():
        area = c["area_ff_per_um2"] * side_um ** 2
        fringe = c["perimeter_ff_per_um"] * 4 * side_um
        found[name] = {
            "area_ff": round(area, 6), "fringe_ff": round(fringe, 6), "total_ff": round(area + fringe, 6),
            "relative_to_extracted": round((area + fringe - extracted_ff) / extracted_ff, 6),
        }
    return found


def analyse(work: Path, coefficients: dict) -> dict:
    """Every derived number of a record, from the files in ``work`` alone."""
    results: dict = {}
    control: dict = {}
    for name, size, variant in cases():
        extract = json.loads((work / f"{name}.extract.json").read_text())
        gen = json.loads((work / f"w{size}.gen.json").read_text())
        side = next(p["width_um"] for p in gen["ports"] if p["name"] == "C0_BOT")
        if variant == CONTROL:
            try:
                plate_parasitics(extract)
            except InvalidRatio as exc:
                control = {"case": name, "refused": True, "reason": str(exc)}
            else:
                control = {"case": name, "refused": False, "reason": "a ratio was produced"}
            continue
        entry = {"plate_um": size, "met3_side_um": side, "variant": variant,
                 "beyond_pdk_generator_limit": size > PDK_GENERATOR_MAX_UM,
                 **plate_parasitics(extract)}
        if variant == "bare":
            entry["hand"] = hand_calculation(coefficients, side, entry["bottom_to_substrate_ff"])
        results[name] = entry
    bare = [results[f"w{size}_bare"] for size in SIZES_UM]
    chosen = results[f"w{DEFAULT_PLATE_UM}_bare"]
    return {
        "cases": results,
        "fit": {key: fit_area_perimeter([(e["plate_um"], e[key]) for e in bare])
                for key in ("bottom_to_substrate_ff", "top_to_substrate_ff")},
        "negative_control": control,
        "default": {"case": f"w{DEFAULT_PLATE_UM}_bare", "plate_um": DEFAULT_PLATE_UM,
                    "cp_ratio": chosen["cp_ratio"], "cp_top_ratio": chosen["cp_top_ratio"]},
    }


def findings(record: dict) -> str:
    klt, pdk = record["provenance"]["klt"], record["provenance"]["pdk"]
    analysis = record["analysis"]
    lines = [
        f"# MiM plate parasitics, record {record['record_id']}",
        "",
        f"klt {klt['version']} (`{klt['git_commit']}`), klayout {klt['klayout_version']}, "
        f"{pdk['version']}, deck `{record['provenance']['deck']['content_hash']}`. "
        "Layout hashes are in `record.json`.",
        "",
        *[f"- {limit}" for limit in LIMITS],
        "",
        "## Bare plate, by size",
        "",
        "Ratios are to the device capacitance. `cp_top` is the top (flying-node) plate, kept",
        "separate from the bottom-plate `cp_ratio`.",
        "",
        "| plate um | device fF | bottom-sub fF | top-sub fF | cp_ratio | cp_top | beyond PDK generator limit |",
        "|---|---|---|---|---|---|---|",
    ]
    bare = [e for e in analysis["cases"].values() if e["variant"] == "bare"]
    for e in bare:
        lines.append(
            f"| {e['plate_um']} | {e['device_ff']:.1f} | {e['bottom_to_substrate_ff']:.3f} "
            f"| {e['top_to_substrate_ff']:.3f} | {e['cp_ratio']:.3%} | {e['cp_top_ratio']:.3%} "
            f"| {'yes' if e['beyond_pdk_generator_limit'] else 'no'} |")
    lines += [
        "",
        f"The PDK's Magic generator stops at {PDK_GENERATOR_MAX_UM} um per side; `klt gen cap_array` does not.",
        "No rule check here says a larger single plate is legal.",
        "",
        "## Area / perimeter fit",
        "",
        "`C = area * w^2 + perimeter * 4w + constant`, `w` the drawn `capm` side in um. An array of N",
        "separate units is estimated as N times the unit value; routing between units is not included.",
        "",
    ]
    for name, fit in analysis["fit"].items():
        lines.append(
            f"- {name}: area {fit['area_ff_per_um2']:.6f} fF/um^2, perimeter "
            f"{fit['perimeter_ff_per_um']:.6f} fF/um, constant {fit['constant_ff']:.4f} fF "
            f"(worst residual {fit['worst_relative_residual']:.2%})")
    lines += ["", f"## Metal under the bottom plate ({DEFAULT_PLATE_UM} um)", "",
              "| layout | bottom-sub fF | bottom-metal fF | ratio to substrate | ratio with metal as AC ground |",
              "|---|---|---|---|---|"]
    for name, e in analysis["cases"].items():
        if e["plate_um"] == DEFAULT_PLATE_UM:
            lines.append(
                f"| {e['variant']} | {e['bottom_to_substrate_ff']:.3f} | {e['bottom_to_under_metal_ff']:.3f} "
                f"| {e['cp_ratio']:.3%} | {e['cp_ratio_with_under_metal']:.3%} |")
    lines += ["", "## Hand calculation, bottom plate to substrate", "",
              "`C = Ca * s^2 + Cf * 4s`, `s` the drawn met3 side.", ""]
    for name, c in record["coefficients"].items():
        lines.append(f"- `{name}` ({c['file']}): Ca = {c['area_ff_per_um2']:.5f} fF/um^2, "
                     f"Cf = {c['perimeter_ff_per_um']:.5f} fF/um")
    lines += ["", "| plate um | s um | extracted fF | magic_tech fF (diff) | ngspice_table fF (diff) |",
              "|---|---|---|---|---|"]
    for e in bare:
        cells = [f"{h['area_ff']:.3f} + {h['fringe_ff']:.3f} = {h['total_ff']:.3f} "
                 f"({h['relative_to_extracted']:+.1%})" for h in e["hand"].values()]
        lines.append(f"| {e['plate_um']} | {e['met3_side_um']:g} | {e['bottom_to_substrate_ff']:.3f} | "
                     + " | ".join(cells) + " |")
    worst = max(abs(h["relative_to_extracted"]) for e in bare for h in e["hand"].values())
    lines += [
        "",
        "`magic_tech` is the source the deck's table was transcribed from, so its agreement checks the",
        "extractor's geometry, not the coefficient. `ngspice_table` is the PDK's separate interconnect",
        "table (widest wire, widest spacing entry, its fringe read as per edge length), applied well",
        "outside the wire widths it tabulates.",
        f"Largest difference: {worst:.1%}"
        + (f", above {EXPLAIN_ABOVE:.0%}: **unexplained**; do not cite this record until it is."
           if worst > EXPLAIN_ABOVE else f" (explanation threshold {EXPLAIN_ABOVE:.0%})."),
        "",
        "## Negative control",
        "",
        f"`{analysis['negative_control']['case']}`: refused = {analysis['negative_control']['refused']}; "
        f"{analysis['negative_control']['reason']}.",
        "",
        "## Default used by the harness",
        "",
        f"`cp_ratio` = {analysis['default']['cp_ratio']} from case `{analysis['default']['case']}` "
        f"(measured {DEFAULT_PLATE_UM} x {DEFAULT_PLATE_UM} um plate, the bring-up decks' `mwim=50`; "
        "no metal underneath; not the fit).",
        f"Top plate, not used by any deck: {analysis['default']['cp_top_ratio']}.",
        "",
    ]
    return "\n".join(lines)


# --- run / check -------------------------------------------------------------

def _klt(klt: tuple[str, ...], args: list[str], cwd: Path) -> dict:
    proc = subprocess.run([*klt, *args, "--format", "json"], cwd=cwd,
                          capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"klt {' '.join(args[:2])} exited {proc.returncode}: {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def _write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n")


def run(klt: tuple[str, ...], reports_dir: Path = REPORTS_DIR) -> Path:
    pins, state = toolchain_pin.require_pinned(klt)
    found = _klt(klt, ["pdk", "find", "--pdk", PDK_VARIANT], HERE)
    expected = sim_toolchain.load_pins().get("pdk_version")
    if expected and found.get("version") != expected:
        raise RuntimeError(f"PDK {found.get('version')!r} is not the pinned {expected!r}")
    coefficients = read_coefficients(Path(found["root"]) / found["variant"])

    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    record_id = f"{stamp}-{state.git_commit[:8]}"
    work = reports_dir / record_id
    work.mkdir(parents=True, exist_ok=False)
    (work / "INCOMPLETE").write_text("record not written\n")

    gens = {}
    for size in SIZES_UM:
        params = {"plate_w_um": float(size), "plate_h_um": float(size), "num": 1, "connect": "independent"}
        gens[size] = _klt(klt, ["gen", "cap_array", "--pdk", PDK_VARIANT, "--cell-name", f"cap{size}",
                                "--params", json.dumps(params), "-o", f"w{size}.unit.gds"], work)
        _write_json(work / f"w{size}.gen.json", gens[size])
    deck: dict = {}
    for name, size, variant in cases():
        _write_json(work / f"{name}.draw.json", draw_params(gens[size], variant))
        _klt(klt, ["draw", "--params", f"{name}.draw.json", "--cell-name", TOP, "-o", f"{name}.gds"], work)
        extract = _klt(klt, ["extract", f"{name}.gds", "--deck", DECK, "--pdk", PDK_VARIANT, "--top", TOP,
                             "--parasitics", "-o", f"{name}.spice"], work)
        _write_json(work / f"{name}.extract.json", extract)
        deck = extract["provenance"]["deck"]

    record = {
        "schema_version": 1,
        "kind": "mim-plate-parasitics",
        "record_id": record_id,
        "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "provenance": {
            "klt": state.as_dict(), "pins": dict(pins), "deck": deck,
            "pdk": {"variant": found.get("variant"), "version": found.get("version"),
                    "install_sha256": (found.get("install") or {}).get("sha256")},
        },
        "limits": list(LIMITS),
        "coefficients": coefficients,
        "analysis": analyse(work, coefficients),
    }
    (work / "findings.md").write_text(findings(record))
    record["files_sha256"] = {p.name: sha256(p) for p in sorted(work.iterdir()) if p.name != "INCOMPLETE"}
    _write_json(work / "record.json", record)
    (work / "INCOMPLETE").unlink()
    if reports_dir == REPORTS_DIR:
        (reports_dir / "LATEST").write_text(record_id + "\n")
    return work


def check(work: Path) -> list[str]:
    """Why a committed record does not hold; empty when it does."""
    record = json.loads((work / "record.json").read_text())
    problems = []
    if (work / "INCOMPLETE").exists():
        problems.append("record is marked INCOMPLETE")
    present = {p.name for p in work.iterdir()} - {"record.json", "INCOMPLETE"}
    if present != set(record["files_sha256"]):
        problems.append(f"file list differs: {sorted(present ^ set(record['files_sha256']))}")
    for name, digest in record["files_sha256"].items():
        if (work / name).is_file() and sha256(work / name) != digest:
            problems.append(f"{name}: digest differs")
    if problems:
        return problems
    try:
        recomputed = analyse(work, record["coefficients"])
    except (InvalidRatio, KeyError, OSError, ValueError) as exc:
        return [f"analysis cannot be recomputed: {exc}"]
    if recomputed != record["analysis"]:
        problems.append("analysis does not equal what the extraction reports give")
    if record["analysis"]["negative_control"].get("refused") is not True:
        problems.append("the negative control was not refused")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Extract MiM plate parasitics and record them.")
    parser.add_argument("--klt", default="klt", help="command that runs klt (default: klt)")
    parser.add_argument("--check", metavar="DIR", help="re-verify a committed record")
    args = parser.parse_args(argv)
    if args.check:
        problems = check(Path(args.check))
        print("\n".join(problems) if problems else f"ok: {args.check}")
        return 1 if problems else 0
    try:
        work = run(tuple(shlex.split(args.klt)))
    except toolchain_pin.PinsError as exc:
        print(exc, file=sys.stderr)
        return toolchain_pin.EXIT_MALFORMED
    except toolchain_pin.ToolchainMissing as exc:
        print(exc, file=sys.stderr)
        return toolchain_pin.EXIT_MISSING
    except toolchain_pin.ToolchainDrift as exc:
        print(exc, file=sys.stderr)
        return toolchain_pin.EXIT_DRIFT
    except RuntimeError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(f"wrote {work}")
    problems = check(work)
    print("\n".join(problems), end="")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
