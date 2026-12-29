"""sky130A corner wiring, the 45-corner grid and the SOA-enabled bring-up decks.

BLOCK-SPECIFIC EXTENSION of the generic core (README.md, "Extension points").
Everything generic (PDK discovery, the five-corner sweep, deck composition,
execution, the pin preflight) is used from the core as is; this module adds
what the core cannot know:

    SKY130_45_GRID                 the mandated grid: process {tt, ff, ss, fs, sf} x
                                   temperature {-40, 27, 125 C} x VIN {2.97, 3.30,
                                   3.63 V}, built by the core's corners.build_grid
    build_pvt_grid                 that grid, or a subset of its process corners
    lib_sections / missing_corner_sections
                                   does the resolved sky130.lib.spice declare the
                                   .lib sections a run asks for
    soa_testbench                  gives any loaded testbench the SOA checker's
                                   measurements (harness.soa) for its own devices
    mim_cp_ratio / bind_mim_parasitics
                                   the extracted MiM bottom-plate ratio, from
                                   sim/mim_parasitics.json, for decks that use it
    resolve_environment / run_probe
                                   the environment preflight, and the single-point
                                   SOA probe over sim/smoke (or its planted-fault
                                   twin, sim/smoke-fault)

The probe is a toolchain and pipeline check, not a claim against any spec
row: it writes no evidence record and runs ONE point, a debug probe. A grid
is never launched from here. On a fleet worker the 45-corner grid goes to the
batch fleet (a ``klt sim`` request with ``--wait-for-capacity 600``), never a
hand-launched loop of ngspice; on a developer box ``harness.cli run <slug>``
is the generic grid runner. Without the pinned PDK or ngspice the probe says
so and skips (exit 0), so the same command runs in PDK-free CI;
``require_pdk=True`` turns that skip into exit 1.

Device geometry in these decks is in micrometres as plain numbers: the
library sets ``.option scale=1.0u``, and a suffixed value (``w=100u``) fails
the device model's bin lookup with "could not find a valid modelname". The
sky130 libraries also need ngspice start-up settings (``sim/spiceinit``:
``set ngbehavior=hsa``, the KLU solver); the core's runner copies that file
into every point's workdir, so nothing here does it again.
"""

from __future__ import annotations

import datetime as _dt
import json
import platform
import re
import sys
import tempfile
from pathlib import Path

from . import soa
from . import toolchain as toolchain_mod
from .corners import (
    CORNERS,
    CORNER_SETS,
    DEFAULT_NOMINAL_SUPPLY_V,
    DEFAULT_SUPPLY_TOLERANCE,
    DEFAULT_TEMPERATURES_C,
    PvtPoint,
    build_grid,
    check_unique_artifact_ids,
    resolve_corners,
    supply_points,
)
from .pdk import Pdk, PdkConfigError, PdkNotFound, find_pdk
from .runner import NgspiceMissing, PointResult, ngspice_version, run_point
from .strict_json import no_duplicate_keys
from .testbench import Testbench, directive_kind, load

SIM_DIR = Path(__file__).resolve().parent.parent
#: The one place the MiM flying capacitor's bottom-plate ratio is stated.
MIM_PARASITICS = SIM_DIR / "mim_parasitics.json"

#: The process axis of the mandated grid: the five sky130 sections at
#: nominal poly-resistor and MIM-capacitor values.
PROCESS_CORNERS: tuple[str, ...] = CORNER_SETS["mos"]
TEMPERATURES_C: tuple[float, ...] = DEFAULT_TEMPERATURES_C
VIN_POINTS_V: tuple[float, ...] = tuple(supply_points(DEFAULT_NOMINAL_SUPPLY_V, DEFAULT_SUPPLY_TOLERANCE))

#: The bring-up decks: ``smoke`` is the cross-coupled doubler on this block's
#: three device families; ``smoke-fault`` is the same deck with four
#: DC-stressed probe devices planted on it, the live negative control the SOA
#: checker must flag.
SMOKE_SLUG = "smoke"
SMOKE_FAULT_SLUG = "smoke-fault"

#: ``(device, metric)`` the checker reports on the bring-up deck itself, and
#: why. With the PMOS bodies at VOUT -- the only well tie a plain n-well
#: process offers -- the doubler starts in diode mode: until VIN passes about
#: twice the NMOS threshold the cross-coupled NMOS do not yet hold the flying
#: nodes at VIN - Vth, the PMOS channels have little V_SG, and the charge
#: reaches VOUT through the p+ flying-node / n-well junctions, which
#: forward-bias (0.88 V at tt / 27 C / 3.3 V, 0.70-1.21 V at the ss / ff /
#: sf extremes probed; 0.85-0.94 V over clock edges of 5-20 ns and either
#: soft-start ramp tried at the probe point). Every gate-oxide, drain,
#: NMOS-junction and well-to-substrate metric of the deck stays in bounds.
#: The regulated design (the topology issue) has to bias or sequence its
#: wells so this stays within bound; until then the probe takes exactly this
#: set as the deck's known result, so a new violation on the deck is news.
BRINGUP_EXPECTED: frozenset[tuple[str, str]] = frozenset({
    ("xdut.xmp1", "vbd_forward"), ("xdut.xmp2", "vbd_forward"),
})

#: ``(device, metric)`` the planted probes add to the expected set in
#: ``smoke-fault``: a 6.0 V gate on a 5 V NFET (gate oxide, both vgs and
#: vgd), an 11 V drain (vds, and vgd), a source 0.45 V below the p-substrate
#: body (NMOS body junction) -- the 11 V drain also reverse-biases its drain
#: junction past 5.5 V -- and a PFET whose n-well sits 0.45 V below both
#: its source and drain and below the substrate (PMOS body and well
#: junctions).
PLANTED_EXPECTED: frozenset[tuple[str, str]] = frozenset({
    ("xpg", "vgs"), ("xpg", "vgd"),
    ("xpd", "vds"), ("xpd", "vgd"), ("xpd", "vbd_reverse"),
    ("xpn", "vbs_forward"),
    ("xpp", "vbs_forward"), ("xpp", "vbd_forward"), ("xpp", "well_forward"),
})


def build_pvt_grid(corners: tuple[str, ...] | list[str] = PROCESS_CORNERS) -> list[PvtPoint]:
    """The 45-corner grid -- every process corner x temperature x VIN point,
    in the core's stable order -- restricted to ``corners`` when given.

    An unknown corner is a :class:`corners.CornerSelectionError`; it never
    silently drops a point.
    """
    resolved = resolve_corners(list(corners))
    points = build_grid(resolved, TEMPERATURES_C, list(VIN_POINTS_V))
    check_unique_artifact_ids(points)
    return points


#: process x temperature x VIN: 5 x 3 x 3.
SKY130_45_GRID: list[PvtPoint] = build_pvt_grid()


def lib_sections(text: str) -> set[str]:
    """``.lib`` section names a model-library file declares.

    Only the section form (``.lib tt`` ... ``.endl tt``) counts, recognized
    by the spellings ngspice honors (``testbench.directive_kind``); the
    include form (``.lib "file" tt``) declares nothing.
    """
    names: set[str] = set()
    for raw in text.splitlines():
        parts = raw.split()
        if len(parts) == 2 and directive_kind(parts[0]) == ".lib":
            names.add(parts[1])
    return names


def missing_corner_sections(text: str, names: tuple[str, ...] | list[str]) -> list[str]:
    """Corner section names a run asks for that ``text`` (a model library)
    does not declare, in the order asked for."""
    have = lib_sections(text)
    return [name for name in names if name not in have]


# tran tstep tstop [tstart [tmax]] [uic]. Match zero lexically so a small
# nonzero start cannot round or underflow to zero during validation.
_TIME_SUFFIX = r"(?:e[+-]?[0-9]+)?[a-z]*"
_TIME = rf"[+]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+){_TIME_SUFFIX}"
_ZERO_TIME = rf"[+-]?(?:0+(?:\.0*)?|\.0+){_TIME_SUFFIX}"
_STARTUP_TRAN = re.compile(
    rf"tran[ \t]+{_TIME}[ \t]+{_TIME}(?:[ \t]+{_ZERO_TIME}(?:[ \t]+{_TIME})?)?(?:[ \t]+uic)?",
    re.IGNORECASE | re.ASCII,
)


def mim_cp_ratio(path: Path = MIM_PARASITICS) -> float:
    """The bottom-plate parasitic ratio of the MiM flying capacitor, from
    ``sim/mim_parasitics.json`` (which cites the extraction record)."""
    value = json.loads(path.read_text(), object_pairs_hook=no_duplicate_keys).get("cp_ratio")
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value < 1:
        raise ValueError(f"{path}: 'cp_ratio' must be a number between 0 and 1, got {value!r}")
    return float(value)


def bind_mim_parasitics(tb: Testbench) -> None:
    """Define ``cp_ratio`` for a deck that uses it.

    A fragment or manifest that sets its own value is refused: a second copy
    would drift from the record the shared file cites.
    """
    code = re.sub(r"(?m)^\s*\*.*$|[;$].*$", "", tb.captured_netlist().decode("utf-8"))
    if not re.search(r"(?i)\bcp_ratio\b", code):
        return
    value = mim_cp_ratio()
    if re.search(r"(?i)\bcp_ratio\s*=", code) or tb.params.get("cp_ratio", value) != value:
        raise ValueError(f"{tb.name}: cp_ratio is read from sim/{MIM_PARASITICS.name}; do not set it in the deck")
    tb.params["cp_ratio"] = value


def soa_testbench(tb: Testbench, extra_texts: tuple[str, ...] = (), substrate: str = "0") -> soa.TerminalPairs:
    """Give ``tb`` the SOA checker's measurements for the devices it instantiates.

    The inventory is built from the testbench's captured netlist fragment
    followed by ``extra_texts`` (any subcircuit a runner's ``extra_subckts``
    hook injects ahead of it), and every node pair a metric needs becomes a
    ``measure`` entry the generic runner prints as ``m_soa_p<i>_<min|max>``.
    A manifest measurement that already uses one of those names, or a device
    :mod:`harness.soa` cannot rate, is a :class:`ValueError` -- before any
    simulation. Returns the :class:`soa.TerminalPairs` a result is scored with.
    Also binds ``cp_ratio`` (:func:`bind_mim_parasitics`), so every deck the
    CLI runs or probes takes it from the one file.
    """
    bind_mim_parasitics(tb)
    inventory = soa.inventory(tb.captured_netlist().decode("utf-8"), *extra_texts)
    pairs = soa.TerminalPairs.of(inventory, substrate)
    # The runner evaluates expressions on the last analysis plot.
    if pairs.pairs and not (
        len(tb.analyses) == 1
        and _STARTUP_TRAN.fullmatch(tb.analyses[0].strip())
    ):
        raise ValueError(f"{tb.name}: SOA measurements require a single tran analysis with literal times "
                         "and an output window that must start at zero (omit tstart or specify 0)")
    clash = sorted(set(tb.measure) & set(pairs.measures))
    if clash:
        raise ValueError(
            f"{tb.name}: measurement name(s) {', '.join(clash)} collide with the SOA checker's "
            f"({soa.MEASURE_PREFIX}<i>_<min|max>); rename the manifest's"
        )
    tb.measure.update(pairs.measures)
    return pairs


def soa_failures(pairs: soa.TerminalPairs, results: list[PointResult]) -> list[dict]:
    """Score completed simulations against the same bounds as the single-point probe."""
    failures = []
    for result in results:
        if result.status != "ok":
            continue
        at = result.point.corner_id
        try:
            report = pairs.score_measurements(result.measurements)
        except soa.SoaError as exc:
            failures.append({"measurement": "terminal extrema", "kind": "SOA", "at": at,
                             "note": str(exc)})
            continue
        for violation in report.violations:
            failures.append({"measurement": f"{violation.device}.{violation.metric}", "kind": "SOA",
                             "at": at, "value": violation.value_v, "limit": violation.limit_v,
                             "note": violation.detail})
    return failures


class ProbeSkip(RuntimeError):
    """The probe cannot simulate here (no PDK, no ngspice); ``str()`` says why."""


class ProbeRefused(RuntimeError):
    """The probe refuses to simulate; ``str()`` is the diagnostic and
    ``exit_code`` the CLI exit (1 malformed pins, 3 toolchain drift)."""

    def __init__(self, message: str, exit_code: int = 1):
        super().__init__(message)
        self.exit_code = exit_code


def resolve_environment(allow_toolchain_drift: bool = False) -> tuple[Pdk, str, dict]:
    """Resolve the PDK, ngspice and the sim toolchain pins, in that order.

    :class:`ProbeSkip` when the PDK or ngspice is absent; :class:`ProbeRefused`
    (exit 3) on drift unless ``allow_toolchain_drift``, and (exit 1) on a
    malformed pin file. Returns ``(pdk, ngspice banner, toolchain summary)``.
    """
    try:
        pdk = find_pdk()
    except PdkConfigError as exc:
        raise ProbeRefused(f"invalid PDK configuration: {exc}") from exc
    except PdkNotFound as exc:
        raise ProbeSkip(f"the pinned PDK is not installed: {exc}") from exc
    try:
        ngspice = ngspice_version()
    except NgspiceMissing as exc:
        raise ProbeSkip(f"ngspice is not on PATH: {exc}") from exc
    try:
        pins = toolchain_mod.load_pins()
    except toolchain_mod.PinsError as exc:
        raise ProbeRefused(str(exc), exit_code=1) from exc
    drifts = toolchain_mod.check(pdk.version, ngspice, platform.python_version(), pins)
    if drifts and not allow_toolchain_drift:
        raise ProbeRefused(toolchain_mod.format_drifts(drifts), exit_code=3)
    return pdk, ngspice, toolchain_mod.summary(drifts, pins, allow_toolchain_drift)


def expected_violations(fault: bool = False) -> frozenset[tuple[str, str]]:
    """The ``(device, metric)`` set the checker must report on a bring-up
    deck: its known start-up result, plus the planted faults when ``fault``."""
    return BRINGUP_EXPECTED | PLANTED_EXPECTED if fault else BRINGUP_EXPECTED


def probe_point(corner: str, temp_c: float, vin_v: float) -> PvtPoint:
    """One point of the 45-corner grid, by identity; a point outside it is a
    :class:`ValueError` naming what is off."""
    if corner not in CORNERS:
        raise ValueError(f"unknown corner {corner!r}; known: {', '.join(sorted(CORNERS))}")
    point = PvtPoint(corner=CORNERS[corner], temp_c=float(temp_c), vdd=float(vin_v))
    if not any(p.corner.name == point.corner.name and p.temp_c == point.temp_c and p.vdd == point.vdd
               for p in SKY130_45_GRID):
        raise ValueError(
            f"{point.corner_id} is not a point of the 45-corner grid "
            f"({', '.join(PROCESS_CORNERS)} x {', '.join(f'{t:g}' for t in TEMPERATURES_C)} C x "
            f"{', '.join(f'{v:g}' for v in VIN_POINTS_V)} V)"
        )
    return point


def load_probe_testbench(fault: bool = False) -> tuple[Testbench, soa.TerminalPairs]:
    """``sim/smoke`` (or ``sim/smoke-fault``) loaded and SOA-enabled."""
    tb = load(SIM_DIR / (SMOKE_FAULT_SLUG if fault else SMOKE_SLUG))
    return tb, soa_testbench(tb)


def _allocate_workspace(parent: Path) -> Path:
    parent.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=f"probe-{_dt.datetime.now(_dt.timezone.utc):%Y%m%d-%H%M%S}-",
                                 dir=parent))


def run_probe(*, fault: bool = False, corner: str = "tt", temp_c: float = 27.0,
              vin_v: float = DEFAULT_NOMINAL_SUPPLY_V, allow_toolchain_drift: bool = False,
              require_pdk: bool = False, timeout_s: int = 600, out=None) -> int:
    """Simulate one point of the bring-up deck and score its SOA.

    Exit 0: the checker reports exactly :func:`expected_violations` -- the
    bring-up deck's known start-up result, plus the planted faults when
    ``fault`` -- and nothing else; or the probe skipped for lack of the PDK
    or ngspice (``require_pdk`` makes that exit 1). Exit 1: any other
    outcome, a failed simulation, or a malformed deck. Exit 3: toolchain
    drift. Nothing is written to the evidence tree; the scratch workspace is
    kept for diagnosis and its location printed.
    """
    out = out if out is not None else sys.stdout
    try:
        tb, pairs = load_probe_testbench(fault)
        point = probe_point(corner, temp_c, vin_v)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    try:
        pdk, ngspice, toolchain = resolve_environment(allow_toolchain_drift)
    except ProbeSkip as exc:
        verdict = "FAIL" if require_pdk else "SKIP"
        print(f"{verdict}: simulation stage -- {exc}", file=out)
        if not require_pdk:
            print("The unit tests and the deck generator need no PDK or ngspice.", file=out)
        return 1 if require_pdk else 0
    except ProbeRefused as exc:
        print(str(exc), file=sys.stderr)
        return exc.exit_code

    missing = missing_corner_sections(pdk.model_lib.read_text(), [point.corner.sections[0]])
    if missing:
        print(f"error: {pdk.model_lib} declares no .lib section(s) {', '.join(missing)}; "
              "the corner wiring does not match the installed library. Nothing was simulated.",
              file=sys.stderr)
        return 1

    workspace = _allocate_workspace(SIM_DIR / tb.experiment / "_build")
    pins = "conform" if toolchain["conforms"] else "DRIFTED (allowed)"
    print(f"PDK: {pdk.variant} ({pdk.version}) via {pdk.source}; models {pdk.model_lib}", file=out)
    print(f"ngspice: {ngspice}; toolchain pins {pins}", file=out)
    print(f"deck: {tb.experiment} at {point.corner_id}; {len(pairs.pairs)} SOA node pair(s)", file=out)
    print(f"scratch workspace: {workspace}", file=out)

    result = run_point(tb, pdk, point, workspace, timeout_s=timeout_s, num_threads=1)
    if result.status != "ok":
        print(f"FAIL: {point.corner_id}: ngspice did not complete -- {result.message}", file=sys.stderr)
        return 1
    try:
        report = pairs.score_measurements(result.measurements)
    except ValueError as exc:
        print(f"FAIL: {point.corner_id}: {exc}", file=sys.stderr)
        return 1
    print(report.format(), file=out)
    shown = ", ".join(f"{name}={value:.4g}" for name, value in sorted(result.measurements.items())
                      if not name.startswith(soa.MEASURE_PREFIX))
    if shown:
        print(f"bench: {shown}", file=out)

    expected = expected_violations(fault)
    flagged = frozenset((v.device, v.metric) for v in report.violations)
    ok = flagged == expected
    if ok:
        verdict = (f"PASS: the SOA checker flagged all {len(PLANTED_EXPECTED)} planted fault(s) beside "
                   "the deck's known start-up result" if fault else
                   "PASS: the SOA checker reports exactly the deck's known start-up result ("
                   + ", ".join(f"{device}.{metric}" for device, metric in sorted(BRINGUP_EXPECTED))
                   + ") and nothing else")
    else:
        shown = lambda items: ", ".join(f"{device}.{metric}" for device, metric in sorted(items)) or "none"
        verdict = (f"FAIL: expected {shown(expected)}; not flagged {shown(expected - flagged)}, "
                   f"unexpected {shown(flagged - expected)}")
    print(f"{verdict}; deck, log and measurements in {workspace}", file=out)
    return 0 if ok else 1
