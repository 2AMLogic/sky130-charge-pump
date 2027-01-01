"""Converter capture, polarity, extraction and bounded N0 row grades."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
from types import SimpleNamespace

import pytest

from converter.audit import instrument, junctions
from converter.bench import testbench as make_bench
from converter.reduce import checked_values, point_rows, reduce_record, reduced_text
from converter.window import window_measures
from harness import batch, charge_pump, corners, runner, soa
from harness.testbench import load

SIM = Path(__file__).resolve().parents[1]
CIRCUIT = SIM.parent / "design/charge_pump.spice"
CASES = [
    ("start", "zero", 0, 1, True), ("start", "zero", 0, 1, False),
    ("start", "charged", 0, 1, True), ("steady", "zero", 5, 100, False),
    ("steady", "zero", 10, 100, False),
]


@pytest.mark.parametrize("case,bias,load_ma,cap,half", CASES)
def test_committed_benches_match_capture(case, bias, load_ma, cap, half):
    slug, manifest, deck = make_bench(CIRCUIT.read_text(), grid="n0", case=case, prebias=bias,
                                      load_ma=load_ma, external_nf=cap, half=half, reference_mv=1200)
    frozen = load(SIM / slug)
    assert frozen.captured_netlist().decode() == deck
    assert json.loads(frozen.captured_manifest()) == manifest
    assert frozen.temperatures_c == (27,) and frozen.supply_tolerance == 0
    assert frozen.corners == ("tt",)
    pairs = charge_pump.soa_testbench(frozen)
    assert len(pairs.inventory.mos) > 100
    assert {d.model for d in pairs.inventory.mos.values()} == set(soa.THICK_OXIDE_MOS)


def test_physical_supply_and_flying_capacitors():
    circuit = CIRCUIT.read_text()
    assert ".subckt charge_pump VIN VSS VOUT EN VREF" in circuit
    for line in circuit.splitlines():
        if line and not line.startswith(("*", ".", "+")):
            assert line[0].lower() in {"c", "x"}, line
    def cell(name):
        return circuit.lower().split(".subckt " + name + " ", 1)[1].split(".ends", 1)[0]
    for cell_name, flying, bottom in [
        ("cp_leg", "fly", "drive"), ("cp_well", "ax1", "auxphi"), ("cp_well", "ax2", "auxbar"),
        ("cp_well", "ag1", "gx1"), ("cp_well", "ag2", "gx2"), ("cp_well", "well", "lift"),
    ]:
        lines = [ln.split() for ln in cell(cell_name).splitlines() if ln.startswith("c")]
        for node in (flying, bottom):
            assert any(parts[1:3] == [node, "vss"] and float(parts[3].rstrip("p")) > 0 for parts in lines)
    lines = cell("charge_pump").splitlines()
    assert any(ln.startswith("xout vout vss ") and "w=49.85 l=49.85 mf=20" in ln for ln in lines)


@pytest.mark.parametrize("model,a,b,metric,branch", [
    (soa.NMOS_5V, "b", "s", "vbs_forward", "ibs"),
    (soa.NMOS_5V, "b", "d", "vbd_forward", "ibd"),
    (soa.PMOS_5V, "s", "b", "vbs_forward", "ibs"),
    (soa.PMOS_5V, "d", "b", "vbd_forward", "ibd"),
    (soa.PMOS_5V, "0", "b", "well_forward", None),
    ("sky130_fd_pr__diode_pw2nd_05v5", "a", "c", "vf_forward", "id"),
])
@pytest.mark.parametrize("peak", [-0.2, 0.0, 1e-12, 0.15])
def test_strict_signed_junctions(model, a, b, metric, branch, peak):
    nets = "a c" if "diode" in model else "d g s b"
    pairs = soa.TerminalPairs.of(soa.inventory(f"xprobe {nets} {model}"))
    saves, expressions, checks = instrument(pairs.inventory)
    # Independent node potentials supply all expected signed peaks, including
    # zero on every unrelated junction and both signs of the substrate case.
    voltage = {node: 0.0 for node in ("0", "a", "b", "c", "d", "g", "s")}
    if a == "0":
        voltage[b] = -peak
    else:
        voltage[a] = peak
    values = {"end_s": 1.0}
    for i, (left, right) in enumerate(pairs.pairs):
        for key in ("min", "max"):
            values[f"soa_p{i}_{key}"] = voltage[left] - voltage[right]
    for junction in junctions(pairs.inventory):
        name = "xprobe_" + junction.metric
        values[name] = voltage[junction.anode] - voltage[junction.cathode]
        values[name + "_at_s"] = 0.5
        if junction.branch:
            values[name + "_current_a"] = 1e-7
    tb = SimpleNamespace(checks={"end_s": {"min": 1.0}})
    rows, _ = point_rows(tb, pairs, {}, values)
    row = next(r for r in rows if r["metric"] == metric)
    assert (row["anode"], row["cathode"], row["peak_v"], row["time_s"]) == (a, b, peak, 0.5)
    key = "xprobe_" + metric
    assert checks[key]["max"] == 0
    assert row["grade"] == ("met" if peak <= 0 else "unmet")
    if branch:
        assert row["current_a"] == 1e-7 and row["branch"].endswith(f"[{branch}]")
        assert ".save " + row["branch"] in saves
    else:
        assert row["current_a"] == "" and key + "_current_a" not in expressions


@pytest.mark.parametrize("extra,error", [
    ("", "missing"), ("m_peak = nan", "missing"), ("m_peak = 1e999", "nonfinite"),
    ("m_peak = 0\nm_peak = 0", "repeated"), ("m_peak = 0\nError: stopped", "ngspice"),
])
def test_reducer_refuses_incomplete_or_ambiguous_outputs(extra, error):
    with pytest.raises(ValueError, match=error):
        checked_values("m_end_s = 1\n" + extra, {"end_s", "peak"})


@pytest.mark.skipif(not shutil.which("ngspice"), reason="requires ngspice, no PDK needed")
def test_energy_window_counts_charge_including_pulse_and_ignores_pre_window_extrema(tmp_path):
    expr = window_measures(10)
    statements = "\n".join(f"let m_{k} = {v}\nprint m_{k}" for k, v in expr.items())
    deck = """Known steady window and triangular input-current spike
Vin vin 0 3.3
Ibase vin 0 20m
Ipulse vin 0 pwl(0 0 249.005u 0 250.005u 20m 251.005u 0)
Vreference vref 0 1.2
Rref vref 0 120k
Ven en 0 3.3
Renable en 0 3.3meg
Vout vout 0 pwl(0 7 200.005u 4.8 300.005u 5.2)
.control
set numdgt=12
tran 0.1u 300.005u 0 0.1u
""" + statements + "\nquit\n.endc\n.end\n"
    path = tmp_path / "window.spice"
    path.write_text(deck)
    run = subprocess.run(["ngspice", "-b", path.name], cwd=tmp_path, capture_output=True, text=True, check=True)
    values = checked_values(run.stdout + run.stderr, set(expr))
    for key, expected in {"out_min_v": 4.8, "out_mean_v": 5, "out_max_v": 5.2, "ripple_v": .4,
                          "peak_above_mean_v": .2, "window_s": .0001, "vin_charge_c": 2.02e-6,
                          "load_energy_j": 5e-6, "efficiency": 5 / (3.3 * 2.02),
                          "vref_mean_draw_w": 12e-6, "en_mean_draw_a": 1e-6}.items():
        assert values[key] == pytest.approx(expected, rel=1e-7)
    assert values["window_start_error_s"] < 1e-15


@pytest.mark.parametrize("case", ["nc5", "off", "discharge", "hold", "collapse", "nc7", "off-load", "nc8"])
def test_shutdown_and_well_fault_have_the_specified_connections(case):
    from converter.controls import make

    slug, manifest, deck = make(CIRCUIT.read_text(), case)
    tb = load(SIM / slug)
    assert tb.captured_netlist().decode() == deck
    assert json.loads(tb.captured_manifest()) == manifest
    inv = charge_pump.soa_testbench(tb).inventory
    leg1 = inv.mos["xdut.xleg1.xout"]
    leg2 = inv.mos["xdut.xleg2.xout"]
    assert leg1.nets[3] == ("vin" if case == "nc5" else "xdut.well")
    assert leg2.nets[3] == "xdut.well"
    assert (inv.mos["xdut.xprecharge"].nets[1] == "xdut.stuck") == (case == "nc7")
    assert ("rcontrol_load vout 0 100k" in deck) == (case in ("off-load", "nc7"))
    for leg in ("xleg1", "xleg2"):
        assert (inv.mos["xdut." + leg + ".xout"].nets[1] == "0") == (case == "nc8")
        assert ("xdut." + leg + ".xoff" in inv.mos) == (case != "nc8")
    assert ("vhold vout 0 5" in deck) == (case in ("hold", "collapse", "nc8"))
    assert ("200.115u 0" in deck) == (case in ("collapse", "nc8"))


def test_reducer_checks_requested_points_and_reproduces_strict_peak(tmp_path, monkeypatch):
    src = SIM / "converter-start-n0-zero-0ma-1nf-half"
    record = src / "records/20261231-171404-7de0305.md"
    monkeypatch.chdir(SIM)
    result = reduce_record(record.relative_to(SIM))  # CLI paths from sim/
    worst = max(result["junctions"], key=lambda r: r["peak_v"])
    assert worst["peak_v"] == pytest.approx(.26842830231)
    assert worst["grade"] == "unmet"
    assert worst["current_a"] == pytest.approx(1.7180025934e-11, abs=1e-18)
    with pytest.raises(ValueError, match="repeated experiment"):
        reduced_text([record, record])
    dst = tmp_path / src.name
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("_build", "testbench"))
    (dst / "corners" / record.stem / "extra.log").touch()
    with pytest.raises(ValueError, match="corner inventory"):
        reduce_record(dst / "records" / record.name)


@pytest.mark.skipif(not shutil.which("ngspice"), reason="requires ngspice, no PDK needed")
def test_peak_inrush_and_last_band_reentry_on_nonuniform_samples(tmp_path):
    from converter.startup import AVERAGE_PROBE, startup_measures

    expr = startup_measures()
    statements = "\n".join(f"let m_{k} = {v}\nprint m_{k}" for k, v in expr.items())
    deck = """Moving current and band entry after a later excursion
vin vin 0 3.3
iload vin 0 pwl(0 20m 450n 20m 500n 60m 550n 20m)
vout vout 0 pwl(0 0 100n 5 300n 5 400n 5.4 500n 5)
""" + AVERAGE_PROBE + ".save v(vout) i(vin)\n.control\nset numdgt=12\ntran 1n 1u 0 .5n\n" + statements + "\nquit\n.endc\n.end\n"
    path = tmp_path / "pulse.spice"
    path.write_text(deck)
    run = subprocess.run(["ngspice", "-b", path.name], cwd=tmp_path, capture_output=True, text=True, check=True)
    values = checked_values(run.stdout + run.stderr, set(expr))
    assert values["ending_in_band"] == 1
    assert values["inrush_100ns_a"] == pytest.approx(.04, rel=1e-6)
    assert 445e-9 - 1e-15 <= values["settle_upper_s"] <= 445.51e-9


@pytest.mark.parametrize("case", ["nc3-active", "nc3", "nc6-active", "nc6"])
def test_regulation_controls_change_only_the_selected_condition(case):
    from converter.feedback_controls import make

    slug, manifest, deck = make(CIRCUIT.read_text(), case)
    tb = load(SIM / slug)
    assert json.loads(tb.captured_manifest()) == manifest
    assert tb.captured_netlist().decode() == deck
    inv = charge_pump.soa_testbench(tb).inventory
    assert (tb.corners, tb.temperatures_c, tb.nominal_supply_v) == (
        (("ff",), (-40,), 3.63) if case.startswith("nc3") else (("tt",), (27,), 3.30))
    assert tb.supply_tolerance == 0
    assert inv.mos["xdut.xcontrol.xpermit_nb"].nets[1] == ("xdut.vhi" if case == "nc3" else "xdut.xcontrol.need")
    for leg in ("xleg1", "xleg2"):
        source = inv.mos[f"xdut.{leg}.xpower_p"].nets[2]
        assert source == ("vin" if case == "nc3" else "xdut.plate")
    assert ("xdut.xcontrol.xfb.xnc6_7" in inv.resistors) == (case == "nc6")
    if case == "nc6":
        assert deck.count("L=245.17 mult=11 m=11") == 8
        assert 6 / (6 + 16 + 8 / 11) == pytest.approx(1.1 * 6 / 25)


@pytest.mark.parametrize("fault", [False, True])
def test_hard_start_changes_main_clocks_and_supplies(fault):
    from converter.startup import make

    slug, manifest, deck = make(CIRCUIT.read_text(), grid="n0", prebias="zero", load_ma=0, fault=fault)
    tb = load(SIM / slug)
    assert json.loads(tb.captured_manifest()) == manifest and tb.captured_netlist().decode() == deck
    inv = charge_pump.soa_testbench(tb).inventory
    for leg, phase in (("xleg1", "ring0"), ("xleg2", "auxb")):
        assert inv.mos[f"xdut.{leg}.xpower_p"].nets[2] == ("vin" if fault else "xdut.plate")
        assert inv.mos[f"xdut.{leg}.x_na"].nets[1] == "xdut." + ("ncphi" + leg[-1] if fault else phase)
    assert "vecmax" in tb.measure["inrush_100ns_a"]
    assert tb.checks["inrush_100ns_a"]["max"] == .05


@pytest.mark.parametrize("name,baseline,fault", [
    ("NC-3", {"out_mean_v": 5.0, "out_peak_v": 5.2}, {"out_mean_v": 5.21, "out_peak_v": 6}),
    ("NC-4", {"f1_min_v": -.3, "f2_min_v": 0, "inrush_100ns_a": .05},
             {"f1_min_v": -.301, "f2_min_v": 0, "inrush_100ns_a": .05}),
    ("NC-5", {"xdut_xleg1_xout_vbs_forward": 0, "xdut_xleg1_xout_vbs_forward_at_s": .000001},
             {"xdut_xleg1_xout_vbs_forward": .01, "xdut_xleg1_xout_vbs_forward_at_s": .00025}),
    ("NC-6", {"out_mean_v": 5}, {"out_mean_v": 4.6}),
    ("NC-7", {"off_vin_mean_draw_a": 1e-6}, {"off_vin_mean_draw_a": 30e-6}),
    ("NC-8", {"off_output_mean_draw_a": -1e-6}, {"off_output_mean_draw_a": -1.1e-6}),
])
def test_negative_controls_require_both_sides(name, baseline, fault):
    from converter.grade_controls import grade

    assert grade(name, baseline=baseline, fault=fault) == "verified"
    assert "baseline fails" in grade(name, baseline=fault, fault=fault)
    assert "fault missed" in grade(name, baseline=baseline, fault=baseline)
    assert "invalid" in grade(name, baseline={}, fault=fault)


def test_nc5_records_a_positive_steady_peak_despite_a_larger_startup_peak():
    from converter.grade_controls import grade
    baseline = {"xdut_xleg1_xout_vbs_forward": -0.5, "xdut_xleg1_xout_vbs_forward_at_s": 1e-6}
    fault = {"xdut_xleg1_xout_vbs_forward": 0.2, "xdut_xleg1_xout_vbs_forward_at_s": 2e-6,
             "steady_leg1_source_well_v": 0.05}
    assert grade("NC-5", baseline=baseline, fault=fault) == "verified"
    assert "fault missed" in grade("NC-5", baseline=baseline, fault=dict(fault, steady_leg1_source_well_v=0))


def test_controls_can_use_independently_sufficient_whole_trace_evidence():
    from converter.grade_controls import grade

    healthy = {"f1_min_v": 0, "f2_min_v": 0, "inrush_100ns_a": .04}
    for fault in ({"f1_min_v": -.31}, {"inrush_100ns_a": .06}):
        assert grade("NC-4", baseline=healthy, fault=fault) == "verified"
        assert grade("NC-4", baseline={"f1_min_v": 0}, fault=fault).startswith("unverified")
    healthy = {"xdut_xleg1_xout_vbs_forward": 0}
    fault = {"xdut_xleg1_xout_vbs_forward": .01, "xdut_xleg1_xout_vbs_forward_at_s": 250e-6}
    assert grade("NC-5", baseline=healthy, fault=fault) == "verified"


def test_nc3_peak_alone_and_nc5_startup_fault_are_inconclusive():
    from converter.grade_controls import grade

    assert "fault missed" in grade("NC-3", baseline={"out_mean_v": 5, "out_peak_v": 5.1},
                                   fault={"out_mean_v": 5.1, "out_peak_v": 6})
    assert "outside steady" in grade(
        "NC-5", baseline={"xdut_xleg1_xout_vbs_forward": 0, "xdut_xleg1_xout_vbs_forward_at_s": 0},
        fault={"xdut_xleg1_xout_vbs_forward": .2, "xdut_xleg1_xout_vbs_forward_at_s": 1e-6})


@pytest.mark.parametrize("grid,process,count", [
    ("p45", {"tt", "ff", "ss", "fs", "sf"}, 45),
    ("s1rc", {"ss_ll", "ss_hl"}, 2),
])
def test_circuit_reaches_batch_request_with_exact_corner_set(tmp_path, grid, process, count):
    from harness import batch
    slug, manifest, deck = make_bench(CIRCUIT.read_text(), grid=grid, case="steady", prebias="zero",
                                      load_ma=10, external_nf=100, half=False, reference_mv=1188)
    (tmp_path / "tb.json").write_text(json.dumps(manifest))
    (tmp_path / "converter.spice").write_text(deck)
    tb = load(tmp_path)
    charge_pump.soa_testbench(tb)
    points = corners.build_grid(corners.resolve_corners(tb.corners), tb.temperatures_c,
                                corners.supply_points(tb.nominal_supply_v, tb.supply_tolerance))
    assert len({p.corner_id for p in points}) == len(points) == count
    assert {p.corner.name for p in points} == process
    request = batch.build_request(tb, points, variant="sky130A", model_lib_rel="libs.tech/combined/sky130.lib.spice")
    assert request["backend"] == "batch"
    assert len(request["measurements"]) == len(tb.measure)
    assert "method=gear" in batch.compose_body(tb)
    assert "vreference vref 0 1188m" in deck
    assert slug.endswith("1188mv")


@pytest.mark.parametrize("case,grid,start,stop", [
    ("line-rise", "p45", "2.97", "3.63"), ("line-fall", "p45", "3.63", "2.97"),
    ("load-0-10", "p45", "0m", "10m"), ("load-10-0", "p45", "10m", "0m"),
    ("load-5-10", "s1", "5m", "10m"), ("load-10-5", "s3", "10m", "5m"),
])
def test_steps_reach_exact_limits_with_the_correct_steady_window(case, grid, start, stop):
    from converter.steps import make
    _, manifest, deck = make(CIRCUIT.read_text(), case, grid)
    is_line = case.startswith("line")
    start_time, end_time = ("400.105u", "400.205u") if is_line else ("200.005u", "201.005u")
    assert f"{start_time} {start} {end_time} {stop}" in deck
    begin, end = ("600.155u", "700.155u") if is_line else ("400.505u", "500.505u")
    assert begin in manifest["measure"]["window_start_error_s"]
    assert end in manifest["analyses"][0]
    assert "efficiency" not in manifest["checks"]
    assert ("post_step_excursion_v" in manifest["checks"]) == (grid in ("s1", "s3"))
    if grid == "p45":
        assert manifest["supply_tolerance"] == .1
    else:
        assert manifest["corners"] == (["ss"] if grid == "s1" else ["sf"])


@pytest.mark.parametrize("grid,temperatures,tolerance,limit", [
    ("p5", [27], 0, 1e-6), ("hot", [125], .1, 5e-6), ("p45", [-40, 27, 125], .1, None),
])
def test_shutdown_leakage_is_graded_at_its_named_points(grid, temperatures, tolerance, limit):
    from converter.controls import make
    _, manifest, _ = make(CIRCUIT.read_text(), "off", grid)
    assert manifest["temperatures_c"] == temperatures and manifest["supply_tolerance"] == tolerance
    assert manifest["checks"].get("off_vin_mean_draw_a", {}).get("max") == limit


@pytest.mark.parametrize("mode,held", [("loaded", False), ("held-high", True), ("held-5v", True)])
def test_handoff_diagnostics_expose_held_and_free_boundary_conditions(mode, held):
    from converter.handoff import make
    slug, manifest, deck = make(CIRCUIT.read_text(), mode)
    tb = load(SIM / slug)
    assert tb.captured_netlist().decode() == deck and json.loads(tb.captured_manifest()) == manifest
    assert ("vhold vout 0" in deck) == held
    assert "Vtransfer p_source out 0" in deck
    assert manifest["measure"].keys() >= {"delivery_seen", "clock_cycle_seen", "transfer1_cycle_c", "transfer2_cycle_c"}


@pytest.mark.parametrize("damage,problem", [
    ("repeat", "more than one result"), ("missing", "result"), ("exit", "simulator exit"),
    ("measurement", "repeated batch"), ("nan", "nonfinite"), ("absent", "measurements missing"),
])
def test_batch_reduction_cannot_grade_an_incomplete_point(damage, problem):
    from converter.reduce import batch_values
    point = charge_pump.probe_point("tt", 27, 3.3)
    tb = SimpleNamespace(measure={"peak": "0"})
    row = {"process": "tt", "temperature_c": 27, "params": {"vdd_val": 3.3},
           "status": "pass", "engine_exit_code": 0,
           "measurements": [{"name": "m_peak", "value": .02, "status": "pass"}]}
    report = {"status": "pass", "corners": [row]}
    assert batch_values(tb, [point], report) == {point.corner_id: {"peak": .02}}
    if damage == "repeat":
        report["corners"].append(row)
    elif damage == "missing":
        report["corners"] = []
    elif damage == "exit":
        del row["engine_exit_code"]
    elif damage == "measurement":
        row["measurements"] *= 2
    elif damage == "nan":
        row["measurements"][0]["value"] = float("nan")
    else:
        row["measurements"] = []
    with pytest.raises(ValueError, match=problem):
        batch_values(tb, [point], report)


@pytest.mark.parametrize("load_ma,expected_mean,expected_eta", [
    (5, 4.5606311707, .51303113499), (10, 1.9512805257, .28880515694),
])
def test_frozen_efficiency_uses_one_complete_energy_window(load_ma, expected_mean, expected_eta):
    record = SIM / f"converter-steady-n0-zero-{load_ma}ma-100nf/records/20261231-171404-7de0305.md"
    rows = {r["metric"]: r for r in reduce_record(record)["observations"]}
    assert rows["window_s"]["value"] == pytest.approx(100e-6)
    assert rows["window_start_error_s"]["value"] < 1e-15
    vbar, dt = rows["out_mean_v"]["value"], rows["window_s"]["value"]
    assert vbar == pytest.approx(expected_mean) and rows["out_mean_v"]["grade"] == "unmet"
    load_energy = vbar * (load_ma / 1000) * dt
    input_energy = rows["vin_mean_v"]["value"] * rows["vin_charge_c"]["value"]
    assert rows["load_energy_j"]["value"] == pytest.approx(load_energy, rel=2e-9)
    assert rows["vin_energy_j"]["value"] == pytest.approx(input_energy)
    assert rows["efficiency"]["value"] == pytest.approx(load_energy / input_energy, rel=2e-9)
    assert rows["efficiency"]["value"] == pytest.approx(expected_eta)
    assert rows["efficiency"]["grade"] == "unmet"


@pytest.mark.parametrize("case,grid", [("idle", "n0"), ("idle", "p45"), ("en-low", "n0"), ("en-high", "n0")])
def test_operating_current_uses_the_requested_level_and_window(tmp_path, case, grid):
    from converter.operating import make
    _, manifest, deck = make(CIRCUIT.read_text(), case, grid)
    (tmp_path / "tb.json").write_text(json.dumps(manifest))
    (tmp_path / "converter.spice").write_text(deck)
    tb = load(tmp_path)
    assert charge_pump.soa_testbench(tb).inventory.mos
    assert "out_mean_v" not in tb.checks and "out_mean_v" in tb.measure
    assert "iload vout 0 0m" in deck and "cload vout 0 100n" in deck
    if case == "idle":
        assert "1000.005u" in tb.measure["vin_mean_draw_a"]
        assert tb.checks["vin_mean_draw_a"]["max"] == (.001 if grid == "n0" else .0025)
        assert "1100.005u" in tb.analyses[0]
    else:
        assert ("{0.7*vdd_val}" if case == "en-high" else "{0.3*vdd_val}") in deck
        assert "400.015u" in tb.measure["en_mean_draw_a"]
        assert "500.015u" in tb.analyses[0]
        assert tb.checks["en_mean_draw_a"]["min"] == -1e-6


@pytest.mark.skipif(not shutil.which("ngspice"), reason="requires ngspice, no PDK needed")
@pytest.mark.parametrize("switches", [True, False])
def test_skip_measure_requires_a_complete_inhibit_resume_pair(tmp_path, switches):
    from converter.feedback_controls import skip_measures
    expr = skip_measures()
    run = "pwl(0 3.3 202u 3.3 203u 0 207u 0 208u 3.3)" if switches else "3.3"
    statements = "\n".join(f"let m_{k} = {v}\nprint m_{k}" for k, v in expr.items())
    deck = f"""Steady-window skip interval
Vin vin 0 3.3
Vrun xdut.run 0 {run}
Vcomp xdut.xcontrol.need 0 2
Vout vout 0 5
.control
set numdgt=12
tran .01u 212u 0 .01u
{statements}
quit
.endc
.end
"""
    path = tmp_path / "skip.spice"
    path.write_text(deck)
    run = subprocess.run(["ngspice", "-b", path.name], cwd=tmp_path, capture_output=True, text=True, check=True)
    vals = checked_values(run.stdout + run.stderr, set(expr))
    assert vals["skip_cycle_seen"] == int(switches)
    if switches:
        assert vals["skip_dwell_s"] == pytest.approx(5e-6, abs=1.01e-8)
        assert vals["out_at_skip_v"] == 5 and vals["comparator_at_resume_v"] == 2


@pytest.mark.parametrize("load", [0, 10])
def test_higher_capacitance_startup_is_measured_without_the_one_nf_limits(load):
    from converter.startup import make
    slug, tb, deck = make(CIRCUIT.read_text(), grid="n0", prebias="zero", load_ma=load, fault=False,
                          external_nf=100)
    assert slug.endswith("100nf") and "cload vout 0 100n" in deck
    for k in ("inrush_100ns_a", "overshoot_excess_v", "settle_upper_s", "ending_in_band"):
        assert k in tb["measure"] and k not in tb["checks"]


def test_shutdown_supply_accounting_keeps_each_consumers_vin_pins_together():
    from converter.controls import make
    slug, tb, deck = make(CIRCUIT.read_text(), "off-branches")
    assert load(SIM / slug).captured_netlist().decode() == deck
    assert "xcontrol feed_xcontrol VSS" in deck
    assert "Xhead vhi head_gate feed_xhead feed_xhead " in deck
    assert "Vmeter_xhead VIN feed_xhead 0" in deck
    assert ".save v(vin)\n" in deck
    measured = [k for k in tb["measure"] if k.startswith("off_feed_")]
    assert len(measured) == deck.count(".save i(v.xdut.vmeter_")
    assert len(measured) >= 8
    assert all("1100.01u" in tb["measure"][k] for k in measured)
    assert tb["checks"]["off_kcl_error_a"]["max"] == 1e-9


@pytest.mark.skipif(not shutil.which("ngspice"), reason="requires ngspice, no PDK needed")
def test_inrush_peak_does_not_drift_over_thousands_of_clock_cycles(tmp_path):
    from converter.startup import AVERAGE_PROBE, AVERAGE
    # A 100 ns window can contain two complete pulses with 5.5 ns of
    # equivalent full-amplitude area each: 20 mA + 2*150 mA*5.5/100.
    deck = """Current peak at opposite ends of the settling transient
vin vin 0 3.3
iload vin 0 pulse(20m 170m 5n 1n 2n 4n 52.191n)
.options method=gear
""" + AVERAGE_PROBE + """.save i(vin)
.control
set numdgt=12
tran .25n 300.005u 0 .25n
let avg = """ + AVERAGE + """
let m_early = vecmax(avg-(time gt 1u))
let m_late = vecmax(avg-(time lt 299u))
print m_early
print m_late
quit
.endc
.end
"""
    path = tmp_path / "pulse-train.spice"
    path.write_text(deck)
    run = subprocess.run(["ngspice", "-b", path.name], cwd=tmp_path, capture_output=True, text=True, check=True)
    vals = checked_values(run.stdout + run.stderr, {"early", "late"})
    for peak in vals.values():
        assert peak == pytest.approx(.0365, abs=5e-6)
    assert vals["early"] == pytest.approx(vals["late"], abs=1e-8)


def test_old_inrush_measurement_cannot_verify_nc4():
    from converter.reduce import control_rows
    record = SIM / "converter-settling-n0-zero-0ma-1nf/records/20261231-180248-0f4dc99.md"
    result = reduce_record(record)
    current = next(row for row in result["observations"] if row["metric"] == "inrush_100ns_a")
    assert "observer drift" in current["grade"]
    row = next(r for r in control_rows(result) if r["control"] == "NC-4")
    assert "inrush_100ns_a" not in json.loads(row["baseline_values"])
    assert row["grade"].startswith("unverified")


def test_off_equilibrium_starts_from_the_natural_free_output_solution():
    from converter.controls import make
    slug, tb, deck = make(CIRCUIT.read_text(), "off-equilibrium")
    assert load(SIM / slug).captured_netlist().decode() == deck
    assert "ven en 0 0" in deck and "\n.ic " not in deck and "cload vout 0 100n" in deck
    assert "off_vin_mean_draw_a" in tb["measure"] and "off_vin_mean_draw_a" not in tb["checks"]
    assert tb["checks"]["off_kcl_error_a"]["max"] == 1e-9


def test_compressed_p45_report_reduces_every_point_and_keeps_the_stress_misses():
    record, = (SIM / "converter-start-p45-zero-0ma-1nf-half/records").glob("*.md")
    conditions = reduce_record(record)["conditions"]
    assert len({r["corner"] for r in conditions}) == len(conditions) == 45
    assert all(r["forward_violations"] > 0 for r in conditions)
    assert max(r["vbs_reverse_v"] for r in conditions) > 5.5


def _p45_bundle():
    record, = (SIM / "converter-start-p45-zero-0ma-1nf-half/records").glob("*.md")
    return record, record.parent.parent / "corners" / record.stem


@pytest.mark.parametrize("field", ["measure", "analyses"])
@pytest.mark.parametrize("change_request", [False, True])
def test_changed_frozen_definition_cannot_reuse_a_worker_report(tmp_path, field, change_request):
    src = SIM / "converter-off-p5"
    dst = tmp_path / src.name
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("_build", "testbench"))
    record, = (dst / "records").glob("*.md")
    bundle = dst / "corners" / record.stem
    manifest_file = bundle / "frozen/tb.json"
    old_digest = hashlib.sha256(manifest_file.read_bytes()).hexdigest()
    manifest = json.loads(manifest_file.read_text())
    request_file = bundle / "request.json"
    request = json.loads(request_file.read_text())
    if field == "measure":
        manifest["measure"]["out_peak_v"] = "0"
        next(m for m in request["measurements"] if m["name"] == "m_out_peak_v")["expr"] = "0"
    else:
        manifest["analyses"] = ["tran 1n 2u"]
        request["analysis"] = {"kind": "tran", "args": "1n 2u"}
    manifest_file.write_text(json.dumps(manifest))
    new_digest = hashlib.sha256(manifest_file.read_bytes()).hexdigest()
    record.write_text(record.read_text().replace(old_digest, new_digest))
    if change_request:
        request_file.write_text(json.dumps(request))
    with pytest.raises(ValueError, match="request_identity" if change_request else "frozen manifest"):
        reduce_record(record)


@pytest.mark.parametrize("damage", ["restart", "corner", "missing", "conflicting"])
def test_reducer_checks_local_log_title_against_experiment_and_corner(tmp_path, damage):
    src = SIM / "converter-start-n0-zero-0ma-1nf-half"
    dst = tmp_path / src.name
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("_build", "testbench"))
    record, = (dst / "records").glob("*.md")
    log, = (dst / "corners" / record.stem).glob("*.log")
    if damage == "restart":
        restart, = (SIM / "converter-start-n0-charged-0ma-1nf-half/corners").glob("*/*.log")
        shutil.copyfile(restart, log)
    elif damage == "corner":
        log.write_text(log.read_text().replace("@ tt_27c_3.30v", "@ ss_27c_3.30v"))
    elif damage == "missing":
        log.write_text(re.sub(r"(?m)^Circuit:.*$", "", log.read_text()))
    else:
        log.write_text(log.read_text() + "\nCircuit: a different deck\n")
    with pytest.raises(ValueError, match="log circuit"):
        reduce_record(record)


def test_invalid_window_cannot_grade_overshoot_or_verify_the_well_fault(tmp_path):
    from converter.reduce import control_rows

    def short_window(experiment, record_id, changes):
        src = SIM / experiment
        dst = tmp_path / experiment
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("_build", "testbench"))
        log, = (dst / "corners" / record_id).glob("*.log")
        contents = log.read_text()
        for name, value in changes.items():
            contents, count = re.subn(rf"(?m)^m_{name} = .*?$", f"m_{name} = {value}", contents)
            assert count == 1
        log.write_text(contents)
        # The record's published extremes bind its logs (check_log_extremes),
        # so a rewritten value is a rewritten record: restate both.
        record_file = dst / "records" / (record_id + ".md")
        body = record_file.read_text()
        for name, value in changes.items():
            body, count = re.subn(
                rf"(?m)^- `{name}`: min \S+ \(@(\S+)\), max \S+ \(@(\S+)\), (.*)$",
                lambda m: (f"- `{name}`: min {value:g} (@{m.group(1)}), "
                           f"max {value:g} (@{m.group(2)}), {m.group(3)}"), body)
            assert count == 1
        record_file.write_text(body)
        return reduce_record(record_file)

    settling = short_window("converter-settling-n0-zero-0ma-1nf", "20261231-180248-0f4dc99",
                            {"window_s": 2e-6})
    observations = {r["metric"]: r["grade"] for r in settling["observations"]}
    assert observations["overshoot_excess_v"].startswith("unverified")
    assert observations["out_peak_v"] == "unmet"
    fault = short_window("converter-nc5-n0", "20261231-180652-3d59e6e",
                         {"window_s": 2e-6, "steady_leg1_source_well_v": .01})
    baseline = reduce_record(SIM / "converter-steady-n0-zero-10ma-100nf/records/20261231-171404-7de0305.md")
    combined = {k: baseline[k] + fault[k] for k in ("observations", "junctions")}
    row = next(r for r in control_rows(combined) if r["control"] == "NC-5")
    assert row["grade"].startswith("unverified")
    assert "steady_leg1_source_well_v" not in json.loads(row["fault_values"])
    assert json.loads(row["fault_values"])["xdut_xleg1_xout_vbs_forward"] < 0


def test_reducer_binds_a_batch_report_to_the_frozen_circuit_and_measurements():
    """A report file is evidence about this bundle only if the circuit the
    worker hashed is the body composed here and the measurements are ours."""
    import gzip
    from converter.reduce import check_report_identity

    _, bundle = _p45_bundle()
    tb = load(bundle / "frozen")
    charge_pump.soa_testbench(tb)
    request = json.loads((bundle / "request.json").read_text())
    report = json.loads(gzip.decompress((bundle / "report.json.gz").read_bytes()))
    check_report_identity(tb, request, report)

    environment = report["environment"]
    with pytest.raises(ValueError, match="circuit digest"):
        check_report_identity(tb, request, dict(report, environment=dict(environment, netlist_sha256="0" * 64)))

    with pytest.raises(ValueError, match="input provenance"):
        check_report_identity(tb, request, dict(report, provenance={"input": {"content_hash": "sha256:" + "0" * 64}}))
    for bad_identity in (None, "sha256:", "sha256:" + "0" * 64):
        with pytest.raises(ValueError, match="request_identity"):
            check_report_identity(tb, request, dict(report, environment=dict(environment, request_identity=bad_identity)))

    report["measurements"][0]["name"] = "m_not_requested"
    with pytest.raises(ValueError, match="measurement identity"):
        check_report_identity(tb, request, report)


def test_reducer_voids_window_derived_grades_when_the_window_is_unestablished():
    """An integral over an unestablished window grades neither met nor unmet."""
    from converter.reduce import observation_grade

    checks = {"window_start_error_s": {"max": 1e-15},
              "window_s": {"min": 100e-6 - 1e-15, "max": 100e-6 + 1e-15},
              "off_start_error_s": {"max": 1e-15},
              "off_window_s": {"min": 100e-6 - 1e-15, "max": 100e-6 + 1e-15}}
    good = {"window_start_error_s": 0.0, "window_s": 100e-6,
            "off_start_error_s": 0.0, "off_window_s": 100e-6}
    for name, guard in (("efficiency", "window_s"), ("out_min_v", "window_start_error_s"),
                        ("off_vin_mean_draw_a", "off_window_s"), ("off_output_mean_draw_a", "off_start_error_s")):
        values = dict(good, **{name: 1})
        assert observation_grade(name, values, checks) == "measured"
        assert guard in observation_grade(name, dict(values, **{guard: 2e-6}), checks)
        del values[guard]
        assert guard in observation_grade(name, values, checks)
    for name in ("out_peak_v", "f1_min_v", "inrush_100ns_a", "end_s"):
        assert observation_grade(name, {name: 1}, {}) == "measured"


@pytest.mark.parametrize("metric,guard", [
    ("discharged", "discharge_sample_error_s"), ("post_step_excursion_v", "pre_step_sample_error_s"),
    ("skip_dwell_s", "skip_cycle_seen"), ("clock_period_s", "clock_cycle_seen"),
    ("precharge_at_delivery_a", "delivery_seen"), ("settle_upper_s", "ending_in_band"),
])
def test_timed_sample_requires_its_own_marker(metric, guard):
    from converter.reduce import observation_grade

    checks = {"window_s": {"min": 100e-6}, "window_start_error_s": {"max": 1e-15},
              metric: {"max": 1}}
    valid, invalid = 1, 0
    if guard.endswith("error_s"):
        checks[guard] = {"max": 1e-15}
        valid, invalid = 0, 2e-6
    values = {"window_s": 100e-6, "window_start_error_s": 0, metric: 0, guard: valid}
    assert observation_grade(metric, values, checks) == "met"
    values[guard] = invalid
    assert guard in observation_grade(metric, values, checks)


def test_reducer_uses_the_grid_each_run_requested_and_reports_grid_coverage(tmp_path):
    """`--corners` narrows one submission: completeness is judged against the
    recorded request, and manifest-grid coverage is reported beside it."""
    from harness import corners as corners_mod
    from converter.reduce import requested_points

    grid = corners_mod.build_grid(corners_mod.resolve_corners(["mos"]), [-40, 27, 125],
                                  corners_mod.supply_points(3.3, 0.1))
    assert len(grid) == 45
    bundle = tmp_path
    request = {"corners": {
        "process": ["tt"], "temperature_c": [-40.0, 27.0, 125.0],
        "params": {"vdd_val": [2.97, 3.3, 3.63]}}}
    shard = "9 of 9 requested points completed (9 results supplied)"
    points = requested_points(Path("rec.md"), bundle, shard, grid, request)
    assert len(points) == 9 and {p.corner.name for p in points} == {"tt"}

    # the manifest's own 45 points are not what this run asked for
    with pytest.raises(ValueError, match="requested point"):
        requested_points(Path("rec.md"), bundle,
                         "45 of 45 requested points completed (45 results supplied)", grid, request)
    with pytest.raises(ValueError, match="incomplete simulator results"):
        requested_points(Path("rec.md"), bundle,
                         "3 of 9 requested points completed (9 results supplied)", grid, request)


def test_reducer_carries_the_soa3_device_family_grade_per_mosfet():
    """SOA.3 is graded for every MOSFET, and an unrated one leaves its
    terminal peaks ungraded rather than met."""
    from converter import reduce as reduce_mod

    record, _ = _p45_bundle()
    stress = reduce_mod.reduce_record(record)["stress"]
    family = [r for r in stress if r["metric"] == "device_family"]
    assert family and {r["row"] for r in family} == {"SOA.3"}
    assert {r["status"] for r in family} == {"ratified"}
    per_corner = {r["corner"] for r in family}
    assert len(family) == len(per_corner) * len({r["device"] for r in family})
    assert {r["grade"] for r in family} == {"met"}  # the candidate is all-thick-oxide
    # an unrated MOSFET leaves its terminal peaks ungraded, never met
    assert reduce_mod.UNRATED_GRADE.startswith("unverified")


def _scratch(tmp_path, experiment):
    src = SIM / experiment
    dst = tmp_path / experiment
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("_build", "testbench"))
    return dst


@pytest.mark.parametrize("bound", ["legacy", "digest"])
def test_an_earlier_revision_of_the_same_run_cannot_supply_a_logs_values(tmp_path, bound):
    """Two revisions of one experiment and corner carry the same ngspice
    `Circuit:` title, so only a binding to the execution tells them apart."""
    dst = _scratch(tmp_path, "converter-settling-n0-zero-0ma-1nf")
    record = dst / "records/20261231-180248-0f4dc99.md"
    log = dst / "corners/20261231-180248-0f4dc99/tt_27c_3.30v.log"
    # A second revision of the same experiment and corner: same deck title,
    # its own measured junction peak (here a missed SOA.2 turned green).
    revision, count = re.subn(r"(?m)^m_xdut_xleg1_x_na_vbs_forward = .*$",
                              "m_xdut_xleg1_x_na_vbs_forward = -2.450000e-04", log.read_text())
    assert count == 1
    if bound == "digest":
        # What a run finishing through the harness now writes.
        digest = hashlib.sha256(log.read_bytes()).hexdigest()
        record.write_text(record.read_text().replace(
            "corners/20261231-180248-0f4dc99/tt_27c_3.30v.log`",
            f"corners/20261231-180248-0f4dc99/tt_27c_3.30v.log` (sha256 {digest})", 1))
        expected = "not the run's retained log"
    else:
        expected = "record reports its"
    junction = next(r for r in reduce_record(record)["junctions"]
                    if r["device"] == "xdut.xleg1.x_na" and r["metric"] == "vbs_forward")
    assert junction["grade"] == "unmet"  # the run's own log still reduces
    log.write_text(revision)
    assert _circuit_titles(log) == _circuit_titles(
        dst / "corners/20261231-175252-986c38f/tt_27c_3.30v.log")
    with pytest.raises(ValueError, match=expected):
        reduce_record(record)


def _circuit_titles(log: Path) -> list[str]:
    return re.findall(r"(?im)^Circuit:[ \t]*(.*)$", log.read_text())


def test_a_described_window_without_limits_cannot_grade_its_dependants(tmp_path):
    """A check with only a description passes no duration, so the
    observations that need that window stay unverified and leave control
    grading, while whole-trace evidence stays usable."""
    from converter.reduce import control_rows, executable, graded

    assert graded(2e-6, {"description": "diagnostic window"}) == "measured"
    assert graded(2e-6, {"min": 1e-6}) == "met"
    assert not executable({"description": "x", "out_mean_v_spread_pct": 1})

    dst = _scratch(tmp_path, "converter-steady-n0-zero-10ma-100nf")
    record = dst / "records/20261231-171404-7de0305.md"
    manifest_file = dst / "corners/20261231-171404-7de0305/frozen/tb.json"
    old = hashlib.sha256(manifest_file.read_bytes()).hexdigest()
    manifest = json.loads(manifest_file.read_text())
    manifest["checks"]["window_s"] = {"description": "diagnostic window"}
    manifest_file.write_text(json.dumps(manifest))
    new = hashlib.sha256(manifest_file.read_bytes()).hexdigest()
    record.write_text(record.read_text().replace(old, new))

    reduced = reduce_record(record)
    observations = {r["metric"]: r["grade"] for r in reduced["observations"]}
    assert observations["window_s"] == "measured"
    for dependent in ("out_mean_v", "efficiency", "ripple_v"):
        assert observations[dependent].startswith("unverified (timing prerequisite: window_s)")
    fault = reduce_record(SIM / "converter-nc5-n0/records/20261231-180652-3d59e6e.md")
    combined = {k: reduced[k] + fault[k] for k in ("observations", "junctions")}
    row = next(r for r in control_rows(combined) if r["control"] == "NC-5")
    assert "steady_leg1_source_well_v" not in json.loads(row["baseline_values"])
    # The whole-trace junction peak is independently sufficient, so NC-5 still
    # resolves on evidence that needs no steady window.
    assert json.loads(row["baseline_values"])["xdut_xleg1_xout_vbs_forward"] <= 0


@pytest.mark.parametrize("damage", ["missing", "conflicting", "disagrees"])
def test_batch_reduction_requires_the_workers_own_toolchain(tmp_path, damage):
    """The pins statement in a record covers the client; the values come from
    the worker, so its report must say -- and agree on -- what it ran."""
    import gzip

    dst = _scratch(tmp_path, "converter-off-p5")
    record, = (dst / "records").glob("*.md")
    packed = dst / "corners" / record.stem / (batch.REPORT_NAME + ".gz")
    report = json.loads(gzip.decompress(packed.read_bytes()))
    remote = report["environment"]["remote"]
    if damage == "missing":
        remote.pop("worker_environment", None)
        for member in remote.get("fleet") or []:
            if member:
                member.pop("worker_environment", None)
        expected = "does not state the worker's"
    elif damage == "conflicting":
        seen = remote.setdefault("worker_environment", {})
        seen.setdefault("pdk", {})["stamp_text"] = "open_pdks " + "0" * 40
        remote.pop("fleet", None)
        expected = "not the pinned one"
    else:
        record.write_text(record.read_text().replace(
            "open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7", "open_pdks " + "1" * 40))
        expected = "does not state the worker's observed toolchain"
    packed.write_bytes(gzip.compress(json.dumps(report).encode()))
    with pytest.raises(ValueError, match=expected):
        reduce_record(record)
