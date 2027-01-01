"""Checks of the all-NMOS converter bench and its record reducer.

Hermetic, except for the single-corner ngspice regressions, skipped
where the pinned PDK and ngspice are not installed.
"""
from __future__ import annotations

import copy
import csv
import gzip
import hashlib
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM))
from harness import charge_pump, runner, soa, testbench
from harness.pdk import find_pdk
from test_smoke_live import UNPINNED


def _load(name):
    spec = importlib.util.spec_from_file_location(name, SIM / "nmos-pump" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


bench = _load("bench")
reduce = _load("reduce")
DESIGN = bench.DESIGN.read_text()
STEP = {"start": "0.5n", "off": "10n"}


def _bench(case="start", prebias="zero", grid="p45", reference="nom"):
    return bench.manifest_and_deck(DESIGN, case, grid, prebias, STEP[case], reference)


def _inventory():
    return soa.inventory(_bench()[2])


def test_only_thick_oxide_devices_and_one_pumped_well_per_leg():
    inventory = _inventory()
    wells = {d.name: d.nets[3] for d in inventory.mos.values()
             if d.model != soa.NMOS_5V and d.nets[3] != "vin"}
    assert wells == {f"xdut.xleg{i}.xbp": f"xdut.xleg{i}.aw" for i in (1, 2)}
    for i in (1, 2):
        leg = f"xdut.xleg{i}"
        well = wells[f"{leg}.xbp"]
        assert inventory.mos[f"{leg}.xseed"].nets == ("vin", "vref", well, "0")
        assert inventory.resistors[f"{leg}.xrwell"].nets == (well, f"xdut.a{i}", "0")
    assert {d.model for d in inventory.mos.values()} == set(soa.THICK_OXIDE_MOS)
    assert not inventory.diodes
    for device in inventory.mos.values():
        drain, _, source, body = device.nets
        if device.model == soa.NMOS_5V:
            assert body == "0"
        else:  # a PMOS sits in the VIN domain, or its well is its own source
            assert body == "vin" or body == source
            assert "vout" not in (drain, source, body)


def test_every_flying_capacitor_carries_both_parasitics():
    flying = re.findall(r"(?m)^c(\w+)_(bottom|top) (\S+) \S+ (\S+)p", DESIGN.replace(" VSS ", " vss "))
    assert {(name, end) for name, end, _, _ in flying} == {
        (name, end) for name in ("ax", "fly", "cg") for end in ("bottom", "top")}
    for name, end, net, value in flying:
        card = re.search(rf"(?m)^X{name} (\S+) (\S+) \S+ W=(\S+) L=(\S+) MF=(\d+)", DESIGN)
        top, bottom, w, l, m = card.groups()
        drawn = float(w) * float(l) * int(m) * 2e-3  # pF at 2 fF/um^2
        assert net == (bottom if end == "bottom" else top)
        assert float(value) == pytest.approx(drawn * (0.008046 if end == "bottom" else 0.01), rel=1e-3)


@pytest.mark.parametrize("prebias", list(bench.PREBIAS))
def test_bench_drives_pins_only(prebias):
    _, manifest, deck = _bench(prebias=prebias)
    stimulus = deck[len(DESIGN.rstrip()):]
    sources = [line.split() for line in stimulus.splitlines() if line[:1] in "vi" and line.strip()]
    assert {s[1] for s in sources} == {"vin", "en", "vref"}
    assert manifest["analyses"] == ["tran 0.5n 1e-05 0 0.5n"]
    assert manifest["corners"] == ["mos"] and manifest["temperatures_c"] == [-40, 27, 125]


@pytest.mark.parametrize("case,prebias,reference", [
    *(("start", p, r) for r in bench.VREF_V for p in bench.PREBIAS), ("off", "zero", "nom")])
def test_initial_conditions_only_discharge_flying_top_plates(case, prebias, reference):
    slug, manifest, deck = _bench(case, prebias, reference=reference)
    # Include every continuation and check against the actual capacitor terminals.
    cards = [line.split()[1:] for _, line in testbench._logical_lines(deck.lower()) if line.startswith(".ic ")]
    tops = [dev.nets[0] for name, dev in soa.inventory(deck).capacitors.items()
            if name.endswith((".xfly", ".xax", ".xcg"))]
    assert len(tops) == 6
    vout = "v(vout)={" + bench.prebias_text(prebias, "vdd_val") + "}"
    assert len(cards) == 1
    assert sorted(cards[0]) == sorted([vout, *(f"v({node})=0" for node in tops)])
    for node in tops:
        key = node.replace(".", "_") + "_initial_v"
        assert manifest["measure"][key] == f"v({node})[0]"
        assert manifest["checks"][key] == {"min": 0, "max": 0}
    vref = {"nom": 1.2, "low": 1.188, "high": 1.212}[reference]  # IN.3
    assert f"\nvreference vref 0 {vref}\n" in deck
    for key in ("vref_min_v", "vref_max_v"):
        assert manifest["checks"][key] == {"min": vref, "max": vref}
    assert manifest["checks"].get("vout_peak_v", {}).get("max") == (5.2 if case == "start" else None)
    assert reduce.case_of(slug) == (case, prebias, reference)
    published = SIM / slug / "testbench"
    assert (published / "converter.spice").read_text() == deck
    assert json.loads((published / "tb.json").read_text()) == manifest


@pytest.mark.parametrize("slug", [
    "nmos-pump-start-zero-vref-nom", "nmos-pump-start-zero-vref-1212", "nmos-pump-start-zero-n0",
    "nmos-pump-start-vref-high", "nmos-pump-off-vref-high", "converter-start-zero"])
def test_an_experiment_name_outside_the_bench_is_refused(slug):
    with pytest.raises(reduce.Incomplete, match="not a P45 experiment"):
        reduce.case_of(slug)


def test_junction_checks_use_the_ratified_bound():
    _, manifest, _ = _bench()
    keys = [key for key, *_ in bench.junctions(_inventory())]
    assert len(keys) == len(set(keys)) > 180
    assert all(manifest["checks"][key]["max"] == 0 for key in keys)


def _row(**override):
    """The graded row of one synthetic start-up point that passes by default."""
    _, manifest, deck = _bench()
    inventory = soa.inventory(deck)
    pairs = soa.TerminalPairs.of(inventory)
    values = {name: 0.0 for name in manifest["measure"]}
    values.update(end_s=1e-5, vout_peak_v=5.0, first_delivery_s=1e-6)
    extrema = {}
    for key, device, metric, anode, cathode, _ in bench.junctions(inventory):
        if anode != cathode:
            values[key] = -0.1
            canonical = soa.pair_key(anode, cathode)
            extrema[canonical] = (-1.0, -0.1) if canonical == (anode, cathode) else (0.1, 1.0)
    for i, pair in enumerate(pairs.pairs):
        low, high = extrema.get(pair, (-1.0, 1.0))
        values[f"soa_p{i}_min"], values[f"soa_p{i}_max"] = low, high
    values.update(override)
    return reduce.start_row(values, inventory, pairs)[0]


def test_reducer_passes_a_clean_point():
    assert all(_row()[g] is True for g in ("SOA.1", "SOA.2", "SOA.3", "SOA.5", "SOA.6"))


def test_soa5_grades_the_unrounded_peak():
    # A high-reference start can miss by less than half a millivolt.
    assert _row(vout_peak_v=5.2)["SOA.5"] is True
    assert _row(vout_peak_v=5.2003643952)["SOA.5"] is False


def test_reducer_flags_planted_faults():
    inventory = _inventory()
    pairs = soa.TerminalPairs.of(inventory)
    # One microvolt of forward bias on one junction is a miss.
    _, _, _, anode, cathode, _ = next(j for j in bench.junctions(inventory) if j[3] != j[4])
    pair = soa.pair_key(anode, cathode)
    i = pairs.pairs.index(pair)
    limits = {f"soa_p{i}_max": 1e-6} if pair == (anode, cathode) else {f"soa_p{i}_min": -1e-6}
    same = {k: 1e-6 for k, _, _, a, c, _ in bench.junctions(inventory) if (a, c) == (anode, cathode)}
    row = _row(**limits, **same)
    assert row["SOA.2"] is False and row["forward_peak_v"] == 1e-6
    # Gate and reverse-body stress just above 5.5 V.
    deep = {f"soa_p{i}_min": -5.501} if pair == (anode, cathode) else {f"soa_p{i}_max": 5.501}
    assert _row(**deep)["SOA.6"] is False
    gate = next(d for d in inventory.mos.values() if d.nets[1] != d.nets[2])
    i = pairs.pairs.index(soa.pair_key(gate.nets[1], gate.nets[2]))
    assert _row(**{f"soa_p{i}_max": 5.501})["SOA.1"] is False


def test_an_event_that_never_happens_is_not_given_a_time():
    row = _row(first_clock_s=1.0, first_delivery_s=1.0)
    assert row["first_clock_s"] == row["first_delivery_s"] == "not seen"


# --- timing measurements, evaluated on planted waveforms ---------------------

class _Vector(list):
    """Just enough of an ngspice vector to evaluate the bench's expressions."""

    def _each(self, other, op):
        other = other if isinstance(other, _Vector) else [other] * len(self)
        return _Vector(float(op(a, b)) for a, b in zip(self, other, strict=True))

    def __add__(self, o): return self._each(o, lambda a, b: a + b)
    def __sub__(self, o): return self._each(o, lambda a, b: a - b)
    def __mul__(self, o): return self._each(o, lambda a, b: a * b)
    def __gt__(self, o): return self._each(o, lambda a, b: a > b)
    def __lt__(self, o): return self._each(o, lambda a, b: a < b)
    def __eq__(self, o): return self._each(o, lambda a, b: a == b)
    __rmul__ = __mul__


def _evaluate(expression: str, signals: dict) -> float:
    """``expression`` over ``signals``, keyed by the text that names each one."""
    vectors = {"vecmin": min}
    for i, (text, wave) in enumerate(signals.items()):
        assert text in expression
        expression = expression.replace(text, f"s{i}")
        vectors[f"s{i}"] = _Vector(wave)
    for word, symbol in ((" gt ", " > "), (" lt ", " < "), (" eq ", " == "), (" 1m)", " 1e-3)")):
        expression = expression.replace(word, symbol)
    return eval(expression, {"__builtins__": {}}, vectors)


def _delivery(i1, f1, vout, i2=(0, 0, 0), f2=(0, 0, 0)):
    readback = "@m.xdut.xleg{}.xout.m" + soa.NMOS_5V + "[id]"
    return _evaluate(bench.FIRST_DELIVERY, {
        "time": (0.0, 1e-9, 2e-9), "v(vout)": vout, "v(xdut.xleg1.f)": f1, "v(xdut.xleg2.f)": f2,
        readback.format(1): i1, readback.format(2): i2})


def test_first_delivery_counts_only_net_current_into_vout():
    assert _delivery((0, 0, 2e-3), (0, 4, 5), (4, 4, 4)) == 2e-9
    # VOUT at 5 V flowing back into an empty flying capacitor reads the same magnitude.
    assert _delivery((0, 2e-3, 2e-3), (0, 0.4, 0.5), (5, 5, 5)) >= 1
    # One leg delivers while the other takes the same current back.
    assert _delivery((0, 2e-3, 2e-3), (0, 5, 5), (4, 4, 4), (0, 2e-3, 0), (0, 3, 3)) == 2e-9
    assert _delivery((0, 9e-4, 9e-4), (0, 5, 5), (4, 4, 4)) >= 1


@pytest.mark.parametrize("hold, m2, expected", [
    ((0, 0, 3, 3, 0, 0), (0, 0, 0, 0, 0, 3), 5.0),    # rests low, set, released, then clocks
    ((0, 0, 0, 0, 0, 0), (0, 0, 0, 3, 0, 3), None),   # never set: nothing was released
    ((0, 0, 3, 3, 3, 3), (0, 0, 0, 3, 0, 3), None),   # never released
    ((0, 0, 3, 3, 0, 0), (0, 3, 3, 0, 0, 0), None),   # released, but no clock edge follows
])
def test_first_clock_needs_an_edge_after_the_hold_is_released(hold, m2, expected):
    found = _evaluate(bench.FIRST_CLOCK, {"time": [k * 1e-9 for k in range(6)], bench.HOLD: hold,
                                          "v(xdut.m2)": m2, "v(vin)": (3.3,) * 6})
    assert found >= 1 if expected is None else found == pytest.approx(expected * 1e-9)


# --- recorded runs -----------------------------------------------------------

OFF = "nmos-pump-off/20270101-073345-e5dbece"
LOCAL_ID = "20270101-104622-47ed7f8"
LOCAL_OFF = f"nmos-pump-off/{LOCAL_ID}"
LOCAL_RUNS = (*(f"nmos-pump-start-{case}/{LOCAL_ID}" for case in bench.PREBIAS), LOCAL_OFF)
HIGH_RUNS = tuple(f"nmos-pump-start-{case}-vref-high/20270101-211304-7fe6567"
                  for case in bench.PREBIAS)
FIRST_REVISION = ("nmos-pump-start-charged/20270101-073344-e5dbece",
                  "nmos-pump-start-threshold/20270101-073334-e5dbece", OFF)


@pytest.mark.parametrize("revision, sources, status", [
    ("20270101-first-revision", FIRST_REVISION, 1),  # SOA.2 misses
    ("20270101-free-driver", LOCAL_RUNS, 0),
    ("20270101-vref-low-zero", ("nmos-pump-start-zero-vref-low/20270101-212720-ddb5733",), 0),
    ("20270101-vref-high", HIGH_RUNS, 1),  # SOA.5 misses
])
def test_records_still_reduce_to_their_published_tables(tmp_path, capsys, revision, sources, status):
    assert reduce.main([str(tmp_path / "out"), *sources]) == status
    published = SIM / "nmos-pump/results" / revision
    assert {p.name for p in published.iterdir()} == {p.name for p in (tmp_path / "out").iterdir()}
    for path in published.iterdir():
        a, b = path.read_bytes(), (tmp_path / "out" / path.name).read_bytes()
        assert (gzip.decompress(a) == gzip.decompress(b)) if path.suffix == ".gz" else a == b
    notes = capsys.readouterr().err
    if sources == FIRST_REVISION:
        assert notes.count("not the checked-in design") == notes.count("unreliable") == 3
        assert notes.count("superseded initial conditions") == 3
    else:
        assert not notes


def test_nominal_peak_draw_and_hot_shutdown_budget():
    published = SIM / "nmos-pump/results/20270101-free-driver"
    with (published / "conditions.csv").open() as f:
        peak = max(csv.DictReader(f), key=lambda row: float(row["vin_peak_draw_a"]))
    assert peak["experiment"] == "nmos-pump-start-zero"
    assert (peak["process"], float(peak["temp_c"]), float(peak["vin_v"])) == ("sf", -40, 3.63)
    assert round(1e3 * float(peak["vin_peak_draw_a"]), 1) == 128.5  # instantaneous, not ST.2
    with (published / "shutdown.csv").open() as f:
        over_2ua = {(row["process"], float(row["vin_v"])) for row in csv.DictReader(f)
                    if float(row["temp_c"]) == 125 and float(row["off_vin_mean_draw_a"]) > 2e-6}
    assert over_2ua == {("ff", vin) for vin in (2.97, 3.30, 3.63)}


def _copy_run(tmp_path, monkeypatch, source):
    """Copy a run with its local logs and decks or its batch worker report."""
    slug, record = source.split("/")
    bundle_path = Path(slug) / "corners" / record
    batch = (SIM / bundle_path / "request.json").exists()
    ignore = shutil.ignore_patterns("*.log", "*_*c_*.spice") if batch else None
    shutil.copytree(SIM / bundle_path, tmp_path / bundle_path, ignore=ignore)
    for name, suffix in (("records", ".md"), ("netlist-snapshots", ".spice")):
        (tmp_path / slug / name).mkdir()
        shutil.copy(SIM / slug / name / (record + suffix), tmp_path / slug / name)
    monkeypatch.setattr(reduce, "SIM", tmp_path)

    class Run:
        bundle = tmp_path / bundle_path
        path = tmp_path / slug / "records" / f"{record}.md"

        def edit(self, change):
            packed = self.bundle / "report.json.gz"
            report = json.loads(gzip.decompress(packed.read_bytes()))
            change(report)
            packed.write_bytes(gzip.compress(json.dumps(report).encode(), 1))

        def grade(self, *sources):
            out = tmp_path / "out"
            status = reduce.main([str(out), *(sources or (source,))])
            if status == 2:
                assert not out.exists()
            return status

    return Run()


@pytest.fixture
def shutdown(tmp_path, monkeypatch):
    return _copy_run(tmp_path, monkeypatch, OFF)


@pytest.fixture
def local_shutdown(tmp_path, monkeypatch):
    return _copy_run(tmp_path, monkeypatch, LOCAL_OFF)


def test_local_stress_failure_still_grades_current_after_relocation(local_shutdown, tmp_path):
    assert "**Status**: fail" in local_shutdown.path.read_text()
    deck = local_shutdown.bundle / "sf_27c_3.30v.spice"
    relocated = re.sub(r'(?m)^(\.lib|\.include) ".+?/(sky130A|nmos-pump-off)/',
                       r'\1 "/another host/\2/', deck.read_text())
    assert relocated.count("/another host/") == 2
    deck.write_text(relocated)
    assert local_shutdown.grade() == 0
    expected = SIM / "nmos-pump/results/20270101-free-driver/shutdown.csv"
    assert (tmp_path / "out/shutdown.csv").read_bytes() == expected.read_bytes()


@pytest.mark.parametrize("before, after", [
    (f"# {LOCAL_ID}", "# another-run"),
    (f"{LOCAL_ID}/frozen/converter.spice", "another-run/frozen/converter.spice"),
    ("**Status**: fail", "**Status**: error"),
    ("**FAIL**", "**ERROR**"),
    ("ngspice-47", "ngspice-39"),
    ("- Python: 3.12.3", "- Python: 3.11.3"),
    ("open_pdks f6eeac7", "open_pdks 0000000"),
    ("- ngspice: ", "- ngspice: ngspice-39\n- ngspice: "),
    ("`sf_27c_3.30v` ok:", "`sf_27c_3.30v` failed:"),
    ("sf_27c_3.30v.log", "tt_27c_3.30v.log"),
    ("sf_27c_3.30v.spice", "tt_27c_3.30v.spice"),
])
def test_contradictory_local_record_is_refused(local_shutdown, before, after):
    body = local_shutdown.path.read_text()
    assert body.count(before) == 1
    local_shutdown.path.write_text(body.replace(before, after))
    assert local_shutdown.grade() == 2


@pytest.mark.parametrize("damage", ["missing", "duplicate", "extra-failure", "no-digests"])
def test_local_raw_evidence_needs_one_success_per_corner(local_shutdown, damage):
    body = local_shutdown.path.read_text()
    row, = [line for line in body.splitlines() if line.startswith("- `sf_27c_3.30v` ok:")]
    if damage == "no-digests":
        body = re.sub(r" \(sha256 [0-9a-f]{64}\)", "", body)
    elif damage == "missing":
        body = body.replace(row, "")
    else:
        extra = row if damage == "duplicate" else row.replace(" ok:", " failed:")
        body = body.replace(row, extra + "\n" + row)
    local_shutdown.path.write_text(body)
    assert local_shutdown.grade() == 2


@pytest.mark.parametrize("before, after", [
    (None, None),  # title alone
    ('sky130.lib.spice" sf', 'sky130.lib.spice" tt'),
    ("combined/sky130.lib.spice", "combined/other.lib.spice"),
    (".temp 27.0", ".temp 125.0"),
    (".param vdd_val=3.3", ".param vdd_val=3.63"),
    (f"/{LOCAL_ID}/frozen/", "/another-run/frozen/"),
    ("tran 10n", "tran 1n"),
    ("m_off_vin_mean_draw_a = ", "m_off_vin_mean_draw_a = 0 * "),
    (".endc", "alter vref = 1.212\n.endc"),
])
def test_local_deck_must_match_the_frozen_bench_and_corner(local_shutdown, capsys, before, after):
    deck = local_shutdown.bundle / "sf_27c_3.30v.spice"
    body = deck.read_text()
    if before is None:
        body = body.splitlines()[0] + "\n"
    else:
        assert body.count(before) == 1
        body = body.replace(before, after)
    deck.write_text(body)
    assert local_shutdown.grade() == 2
    assert "sf_27c_3.30v" in capsys.readouterr().err


@pytest.mark.parametrize("damage", ["missing-deck", "missing-log", "digest", "simulator-error"])
def test_local_artifacts_must_be_complete_and_match_the_record(local_shutdown, damage):
    log = local_shutdown.bundle / "sf_27c_3.30v.log"
    if damage == "missing-deck":
        log.with_suffix(".spice").unlink()
    elif damage == "missing-log":
        log.unlink()
    else:
        original = hashlib.sha256(log.read_bytes()).hexdigest()
        if damage == "digest":
            log.write_bytes(log.read_bytes() + b"\n")
        else:
            # Even a correctly hashed log cannot supply values after a fatal diagnostic.
            log.write_bytes(log.read_bytes() + b"\nFatal: simulation interrupted\n")
            updated = hashlib.sha256(log.read_bytes()).hexdigest()
            local_shutdown.path.write_text(local_shutdown.path.read_text().replace(original, updated))
    assert local_shutdown.grade() == 2


@pytest.fixture
def startup(tmp_path, monkeypatch):
    # This frozen manifest still permits the entire IN.3 range.
    return _copy_run(tmp_path, monkeypatch, "nmos-pump-start-zero/20270101-084643-6c4851d")


def _measured(name, **change):
    def edit(report):
        next(m for m in report["corners"][7]["measurements"] if m["name"] == "m_" + name).update(change)
    return edit


@pytest.mark.parametrize("name, value", [
    ("vref_min_v", 1.188), ("vref_max_v", 1.212),
    ("xdut_xleg1_xain_vbs_forward_at_s", 1e-3),  # limiting junction
    ("xdut_xleg2_xbp_vbd_forward_at_s", -1e-12),  # nonlimiting junction
    ("vout_peak_at_s", 0.5), ("vout_peak_at_s", -1e-12),
    ("first_clock_s", -1e-12), ("first_clock_s", 1.1),
    ("first_delivery_s", 0.25), ("first_delivery_s", 10.001e-6),
    ("end_s", 0.5),
])
def test_unusable_startup_is_refused_before_writing(startup, capsys, name, value):
    startup.edit(_measured(name, value=value))
    assert startup.grade() == 2
    err = capsys.readouterr().err
    assert "refused, nothing graded" in err and name in err


def test_peak_times_include_both_endpoints_and_absent_events_are_allowed(startup):
    def change(report):
        for name, value in (("vout_peak_at_s", 0), ("xdut_xleg1_xain_vbs_forward_at_s", 10e-6),
                            ("first_clock_s", 1.0), ("first_delivery_s", 1.0)):
            _measured(name, value=value)(report)

    startup.edit(change)
    assert startup.grade() == 0


def test_the_unedited_shutdown_copy_grades(shutdown):
    assert shutdown.grade() == 0


@pytest.mark.parametrize("change, message", [
    (_measured("off_window_s", value=1e-6), "off_window_s is"),
    (_measured("off_start_error_s", value=99e-6), "off_start_error_s is"),
    (_measured("end_s", value=9e-4), "end_s is"),
    (_measured("vref_min_v", value=1.1), "vref_min_v is"),
    (_measured("vin_max_v", value=3.7), "vin_max_v is"),
    (_measured("vout_initial_v", value=5.0), "vout_initial_v is"),
    (_measured("off_vin_mean_draw_a", status="error"), "not usable"),
    (_measured("off_vin_mean_draw_a", value=None), "missing"),
    (lambda r: r["corners"][7]["measurements"].append(dict(r["corners"][7]["measurements"][0])), "repeated batch"),
    (lambda r: r["corners"][7].pop("engine_exit_code"), "simulator exit"),
    (lambda r: r["corners"][7].update(status="error"), "status 'error'"),
    (lambda r: r.update(status="error"), "did not complete"),
    (lambda r: r["corners"].pop(), ""),
    (lambda r: r["corners"].append(copy.deepcopy(r["corners"][0])), ""),
    (lambda r: r["environment"].pop("remote"), "does not state the worker"),
])
def test_an_invalid_run_is_refused_before_grading(shutdown, capsys, change, message):
    shutdown.edit(change)
    assert shutdown.grade() == 2
    err = capsys.readouterr().err
    assert "refused, nothing graded" in err and message in err


def test_a_report_cannot_certify_another_circuit(shutdown, capsys):
    """The current testbench beside the old report, with the record's own
    hashes brought into line: only the worker's circuit digest gives it away."""
    text = shutdown.path.read_text()
    for name in ("converter.spice", "tb.json"):
        old = shutdown.bundle / "frozen" / name
        new = (SIM / "nmos-pump-off/testbench" / name).read_bytes()
        text = text.replace(hashlib.sha256(old.read_bytes()).hexdigest(), hashlib.sha256(new).hexdigest())
        old.write_bytes(new)
    assert shutdown.grade() == 2 and "disagrees with record" in capsys.readouterr().err
    shutdown.path.write_text(text)
    assert shutdown.grade() == 2 and "snapshot differs" in capsys.readouterr().err
    snapshot = shutdown.path.parents[1] / "netlist-snapshots" / f"{shutdown.path.stem}.spice"
    header = b"\n".join(snapshot.read_bytes().split(b"\n", 3)[:3])
    snapshot.write_bytes(header + b"\n" + (shutdown.bundle / "frozen/converter.spice").read_bytes())
    assert shutdown.grade() == 2 and "circuit digest" in capsys.readouterr().err


def test_the_same_conditions_are_never_counted_twice(shutdown, capsys):
    assert shutdown.grade(OFF, OFF) == 2
    assert "given twice" in capsys.readouterr().err


def test_shutdown_grades_only_the_named_points():
    values = {"off_vin_mean_draw_a": 2e-6, "off_window_s": 1e-4, "off_vout_mean_v": 5.0,
              "vout_at_fall_v": 5.0, "off_vref_mean_draw_a": 0.0}
    assert reduce.off_row(("tt", 27.0, 3.3), values)["SD.1"] is False
    assert reduce.off_row(("tt", 125.0, 3.63), values)["SD.1"] is True
    assert reduce.off_row(("tt", 27.0, 3.63), values)["SD.1"] == "characterization"


# --- rest offsets at the enable edge -----------------------------------------

def _mim_pf(name: str, sheet: str) -> float:
    body = re.search(rf"(?ms)^\.subckt {sheet} .*?^\.ends", DESIGN)[0]
    w, l, m = re.search(rf"(?m)^X{name} .* W=(\S+) L=(\S+) MF=(\d+)", body).groups()
    return float(w) * float(l) * int(m) * 2e-3


def test_enable_edge_charge_covers_what_pulls_the_plate_rail_down():
    """The pass gate falls about 1 V before the pass device conducts, and the
    compensation capacitor takes that charge out of the resting rail."""
    assert 2.97 * _mim_pf("jr", "np_rail_main") > 1.0 * _mim_pf("cc", "np_rail_main")


def test_each_leg_lifts_its_plate_while_the_pull_down_turns_on():
    assert re.search(r"(?m)^Xjp vhi p sky130_fd_pr__cap_mim_m3_1 ", DESIGN)
    assert _mim_pf("jp", "np_leg") >= 0.5


def _run_start(tmp_path, manifest, deck, point):
    manifest["analyses"] = ["tran 0.5n 250n 0 0.5n"]
    manifest["checks"] = {"end_s": {"min": 250e-9}}
    (tmp_path / "converter.spice").write_text(deck)
    (tmp_path / "tb.json").write_text(json.dumps(manifest))
    result = runner.run_point(testbench.load(tmp_path), find_pdk(), point, tmp_path / "run", num_threads=1)
    assert result.status == "ok", result.message
    assert result.measurements["end_s"] >= 250e-9
    return result.measurements


@pytest.mark.skipif(UNPINNED is not None, reason=UNPINNED or "pinned")
@pytest.mark.parametrize("prebias", ["zero", "charged"])
def test_plate_rail_and_plates_stay_above_vss_at_the_worst_start(tmp_path, prebias):
    """ss, -40 C, 2.97 V is where both nodes once went below VSS: the rail at
    144 ns from a 0 V output, leg 2's plate at 15 ns from either start."""
    _, manifest, deck = _bench(prebias=prebias)
    watched = {"vpr": "v(xdut.vpr)", "plate1": "v(xdut.xleg1.p)", "plate2": "v(xdut.xleg2.p)"}
    settled = "(time lt 11n)"  # the rails rest at 0 V until the enable edge ends
    manifest["measure"] = {"end_s": manifest["measure"]["end_s"],
                           **{k: f"vecmin({v})" for k, v in watched.items()},
                           **{k + "_after": f"vecmin({v} + {settled})" for k, v in watched.items()}}
    measured = _run_start(tmp_path, manifest, deck, charge_pump.probe_point("ss", -40.0, 2.97))
    assert all(measured[k] >= 0 for k in watched), measured
    assert measured["vpr_after"] > 0.03
    assert min(measured["plate1_after"], measured["plate2_after"]) > 1e-4


@pytest.mark.skipif(UNPINNED is not None, reason=UNPINNED or "pinned")
@pytest.mark.parametrize("original", [False, True], ids=["biased-well", "original-well"])
def test_level_shifter_drain_with_go_discharged(tmp_path, original):
    """Run the same corrected bench on the current design and a negative control."""
    design = DESIGN
    if original:
        frozen = SIM / "nmos-pump-start-charged/corners/20270101-084210-6c4851d/frozen/converter.spice"
        design = frozen.read_text().split("* Pins only.")[0]
    _, manifest, deck = bench.manifest_and_deck(design, "start", "n0", "charged", STEP["start"])
    peaks = [f"xdut_xleg{i}_xbp_vbd_forward" for i in (1, 2)]
    watched = ["end_s", *peaks, *(f"xdut_xleg{i}_go_initial_v" for i in (1, 2))]
    manifest["measure"] = {key: manifest["measure"][key] for key in watched}
    measured = _run_start(tmp_path, manifest, deck, charge_pump.probe_point("tt", 27.0, 3.3))
    assert measured["xdut_xleg1_go_initial_v"] == measured["xdut_xleg2_go_initial_v"] == 0
    if original:
        assert measured[peaks[1]] == pytest.approx(65.2e-6, rel=0.01)
    else:
        assert max(measured[key] for key in peaks) < 0


def test_shutdown_record_shows_the_device_stress_the_notes_list():
    """The start into 100 nF and the falling EN edge both break the device
    limits. The reduction grades current only, so this keeps the stress table
    in nmos-pump/README.md tied to the record."""
    slug, record = LOCAL_OFF.split("/")
    _, pairs, _, points, measured = reduce.verified_record(SIM / slug / "records" / f"{record}.md")
    peaks = [soa.score(pairs.inventory, pairs.extrema(measured[p.corner_id])).peaks for p in points]

    def misses(limit, metrics, *devices, digits=3):
        worst = [max(at[f"xdut.{d}"][m] for d in devices for m in metrics) for at in peaks]
        return sum(v > limit for v in worst), round(max(worst), digits)
    forward = ["vbd_forward"]
    assert misses(0, forward, "xleg1.xpdn", "xleg2.xpdn") == (45, 0.997)
    assert misses(0, ["vbs_forward"], "xser") == (45, 0.804)
    assert misses(0, forward, "xleg1.xbp")[0] == 0 and misses(0, forward, "xleg2.xbp") == (45, 0.043)
    assert misses(5.5, ["vgs", "vgd"], "xleg1.xpup", "xleg2.xpup") == (32, 5.853)
    assert misses(0, forward, "xleg1.xgn_n") == (29, 0.554)
    assert misses(0, forward, "xleg2.xgn_n") == (26, 0.492)
    assert misses(0, forward, "xleg1.xgn_n", "xleg2.xgn_n") == (38, 0.554)
    assert misses(0, forward, *(f"xleg{leg}.{d}" for leg in (1, 2) for d in ("xgp_n", "xqdn", "xbn")),
                  "xclock.xbm1_n", "xclock.xbm2_n", "xclock.xbx_n", "xclock.xh1_n") == (45, 0.373)
    assert misses(0, ["vbs_forward"], "xleg1.xgbs", digits=5) == (30, 0.02993)
    assert misses(0, ["vbs_forward"], "xgbd", digits=5) == (30, 0.00394)
    assert misses(0, forward, "xleg1.xqup", digits=6) == (17, 0.000127)
    # VSS to vhi is measured across Xchi, not an NMOS body junction.
    dips = [pairs.extrema(measured[p.corner_id])[("0", "xdut.vhi")][1] for p in points]
    assert (sum(v > 0 for v in dips), round(max(dips), 5)) == (37, 0.00581)
    assert misses(5.5, ["vbs_reverse"], "xgbd") == misses(5.5, ["vgs"], "xgbd") == (1, 5.518)
    plate_misses = {(p.corner_id, name): at[name]["plate"] for p, at in zip(points, peaks, strict=True)
                    for name in pairs.inventory.capacitors if at[name]["plate"] > 5.5}
    assert plate_misses == {("fs_27c_3.63v", f"xdut.{cap}"): pytest.approx(5.518073, abs=1e-6)
                            for cap in ("xcgb", "xjgb")}
