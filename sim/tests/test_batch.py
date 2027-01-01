"""The batch path (``harness.batch`` and ``run --backend batch``), hermetic:
no PDK, no ngspice, no klt. ``klt sim`` is replaced at the one function that
calls it, and answers with a report built from the request it was handed."""

import itertools
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from harness import batch, charge_pump, cli, soa
from harness.corners import CORNERS
from harness.pdk import Pdk, request_models
from harness.report import RecordExists
from harness.runner import PointResult, compose_deck

SIM = Path(__file__).resolve().parent.parent
GRID = charge_pump.SKY130_45_GRID
PDK_REVISION = "open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7"
MODEL_LIB = "libs.tech/combined/sky130.lib.spice"


def request_for(tb, points=GRID, **kwargs):
    return batch.build_request(tb, points, variant="sky130A", model_lib_rel=MODEL_LIB, **kwargs)


def expand(request):
    """The unit list klt crosses the request's axes into."""
    axes = request["corners"]
    assert axes["temperature_param"] == "temp_c" and "exclude" not in request
    return list(itertools.product(axes["process"], axes["temperature_c"], axes["params"]["vdd_val"]))


class TestTheRequest:
    def test_it_is_exactly_the_45_points_each_once(self):
        tb, _ = charge_pump.load_probe_testbench()
        units = expand(request_for(tb))
        assert len(units) == len(set(units)) == 45
        assert set(units) == {(p.corner.name, p.temp_c, p.vdd) for p in GRID}

    def test_a_point_list_that_is_not_a_full_grid_is_refused(self):
        tb, _ = charge_pump.load_probe_testbench()
        with pytest.raises(batch.BatchError, match="full process x temperature x supply grid"):
            request_for(tb, GRID[:-1])
        with pytest.raises(ValueError):
            request_for(tb, [*GRID, GRID[0]])

    def test_it_carries_the_local_decks_circuit_models_and_options(self, tmp_path):
        tb, pairs = charge_pump.load_probe_testbench()
        tb.options = ("reltol=1e-4",)
        pdk = Pdk(name="sky130", path=tmp_path, variant="sky130A", source="test",
                  model_lib_rel=MODEL_LIB)
        point = charge_pump.probe_point("ss", 125, 2.97)
        deck = compose_deck(tb, pdk, point).splitlines()
        request, body = request_for(tb), batch.compose_body(tb).splitlines()

        def params(lines):
            swept = (".param vdd_val=", ".param temp_c=")
            harness_owned = lines[:next(i for i, l in enumerate(lines)
                                        if l.startswith(("* BENCH", ".include")))]
            return [l for l in harness_owned if l.startswith(".param") and not l.startswith(swept)]

        assert params(body) == params(deck) and ".param vdd_nom=3.3" in body
        assert {".param vdd_val=3.3", ".param temp_c=27"} <= set(body)  # defaults each corner overrides
        assert [l for l in body if l.startswith(".options")] == [
            l for l in deck if l.startswith(".options")] == [".options reltol=1e-4"]
        assert "\n".join(body).endswith(tb.captured_netlist().decode().rstrip("\n"))
        assert body[0].startswith("*"), "klt includes the body: line 1 must not be a title"
        assert not [l for l in body if l.startswith((".lib", ".temp", ".control", ".end ", ".include"))]

        assert request["models"] == {"pdk": "sky130A", "lib": MODEL_LIB}
        assert f'.lib "{pdk.model_lib}" ss' in deck and "ss" in request["corners"]["process"]
        analysis = request["analysis"]
        assert f"  {analysis['kind']} {analysis['args']}" in deck
        for measure in request["measurements"]:
            assert f"  let {measure['name']} = {measure['expr']}" in deck
        assert [m["name"] for m in request["measurements"]] == [f"m_{n}" for n in tb.measure]
        assert set(pairs.measures) <= set(tb.measure)

    def test_every_non_comment_spiceinit_line_travels(self):
        tb, _ = charge_pump.load_probe_testbench()
        sent = request_for(tb)["options"]["ngspice_init"]
        wanted = [l.strip() for l in (SIM / "spiceinit").read_text().splitlines()
                  if l.strip() and not l.startswith("*")]
        assert wanted and sent[:len(wanted)] == wanted
        assert sent[len(wanted):] == ["set numdgt=10"]

    def test_it_waits_for_capacity_and_splits_past_the_job_ceiling(self):
        tb, _ = charge_pump.load_probe_testbench()
        assert request_for(tb)["batch"] == {
            "capacity_wait_s": 600, "launch_timeout_s": 3000, "job_ceiling_check": "split"}

    def test_the_models_come_from_config_without_an_install(self, monkeypatch):
        monkeypatch.delenv("PDK", raising=False)
        assert request_models(SIM) == ("sky130A", MODEL_LIB, None)


class Fleet:
    """Stands in for ``klt sim``: accepts the submission, then reports every
    unit of the request with the values ``value(name, unit)`` gives."""

    def __init__(self):
        self.calls = []
        self.values = {"m_vout_max": 5.0}
        self.refuse = False
        self.revision = PDK_REVISION
        self.banner = "******\n** ngspice-47 : Circuit level simulation program\n******"
        self.edit = lambda report: None
        self.shards = 1  # > 1: the split receipt and fleet[] report shape

    def __call__(self, bundle, *args):
        self.calls.append(args)
        done = lambda code, out: subprocess.CompletedProcess(args, code, stdout=json.dumps(out))
        if "--submit-only" in args:
            if self.refuse:
                return done(1, {"error": {"code": "batch_no_capacity", "message": "fleet full"}})
            receipt = {"status": "submitted", "launched_at": "2026-01-02T03:04:05Z"}
            if self.shards == 1:
                return done(0, {**receipt, "job_id": "klt-sim-0123456789ab"})
            return done(0, {**receipt, "sharded": True,
                            "manifest_path": str(bundle / "klt" / "batch-shards.json"),
                            "shards": [{"index": i, "job_id": f"klt-sim-shard{i}"}
                                       for i in range(self.shards)]})
        request = json.loads((bundle / "request.json").read_text())
        corners = []
        for name, temp, vdd in expand(request):
            corners.append({
                "corner_id": f"{name}/{temp:g}/{vdd}", "process": name, "temperature_c": temp,
                "params": {"vdd_val": vdd, "temp_c": temp}, "status": "pass",
                "engine_exit_code": 0, "runtime_s": 1.0, "diagnostics": [], "artifacts": {},
                "measurements": [{"name": m["name"], "value": self.values.get(m["name"], 0.0)}
                                 for m in request["measurements"]],
            })
        worker = {"pdk": {"stamp_text": self.revision}, "simulator": {"version_banner": self.banner}}
        remote = {"worker_environment": worker}
        if self.shards > 1:
            remote = {"fleet": [{"worker_environment": worker} for _ in range(self.shards)]}
        report = {"corners": corners, "environment": {"remote": remote}}
        self.edit(report)
        Path(args[args.index("--report-out") + 1]).write_text(json.dumps(report))
        return done(0, report)


@pytest.fixture
def fleet(monkeypatch):
    stub = Fleet()
    monkeypatch.setattr(batch, "_klt", stub)
    return stub


@pytest.fixture
def experiment(tmp_path):
    shutil.copytree(SIM / "smoke" / "testbench", tmp_path / "smoke" / "testbench")
    return tmp_path / "smoke"


@pytest.fixture
def records(monkeypatch):
    """Every record dict a run writes."""
    seen = []
    real = cli.write_record
    monkeypatch.setattr(cli, "write_record", lambda rec, d: seen.append(rec) or real(rec, d))
    return seen


def run(experiment, *options):
    return cli.main(["run", str(experiment), "--backend", "batch", *options])


def evidence(experiment):
    return [p for name in ("records", "corners", "netlist-snapshots")
            for p in (experiment / name).glob("*")]


def violate(fleet, experiment, value=6.0):
    """Plant a 6 V gate-source on xdut.xmn1 (gate xdut.nb, source vin) in one corner."""
    _, pairs = cli._load_block_testbench(experiment)
    index = pairs.pairs.index(soa.pair_key("xdut.nb", "vin"))

    def edit(report):
        corner = next(c for c in report["corners"]
                      if c["process"] == "ss" and c["temperature_c"] == 125
                      and c["params"]["vdd_val"] == 3.63)
        for measure in corner["measurements"]:
            if measure["name"] in (f"m_soa_p{index}_min", f"m_soa_p{index}_max"):
                measure["value"] = value
    fleet.edit = edit


#: One clean grid with a planting added -> what every run must say about it:
#: the verdict, the exit code and the completed-count line.
OUTCOMES = {
    "clean": ((), "characterized", 0, "45/45"),
    "missing": (("missing",), "error", 1, "44/44"),
    "duplicate": (("duplicate",), "error", 1, "45/45"),
    "unsuccessful point": (("unsuccessful point",), "error", 1, "44/45"),
    "spec limit": (("spec limit",), "fail", 1, "45/45"),
    "SOA": (("SOA",), "fail", 1, "45/45"),
    "error outranks fail": (("unsuccessful point", "spec limit"), "error", 1, "44/45"),
}


def plant(results, kind, experiment):
    """``results`` -- one clean result per requested point -- with ``kind``
    planted at one point, in the currency both backends hand the verdict:
    a list of ``PointResult``."""
    results = list(results)
    if kind == "missing":
        results.pop(7)
    elif kind == "duplicate":
        results[7] = results[8]
    elif kind == "unsuccessful point":
        results[7] = PointResult(results[7].point, "failed", message="ngspice exit 1")
    elif kind == "SOA":
        _, pairs = cli._load_block_testbench(experiment)
        pair = pairs.pairs.index(soa.pair_key("xdut.nb", "vin"))
        at = [r.point.corner_id for r in results].index("ss_125c_3.63v")
        results[at] = PointResult(results[at].point, "ok", {
            **results[at].measurements, f"soa_p{pair}_min": 6.0, f"soa_p{pair}_max": 6.0})
    return results


def limit(experiment, maximum, kind="characterization"):
    """Give the smoke manifest a ``vout_max`` limit (both stubbed grids
    measure 5.0) and make its record ``kind``."""
    bench = experiment / "testbench" / "tb.json"
    manifest = json.loads(bench.read_text())
    manifest["checks"] = {"vout_max": {"max": maximum}}
    manifest["evidence"]["record_kind"] = kind
    bench.write_text(json.dumps(manifest))


@pytest.fixture
def local(fleet, experiment, monkeypatch):
    """The local backend with its simulator replaced: ``run_grid`` returns
    exactly the values ``fleet`` reports for the batch backend."""
    def grid(tb, pdk, points, workdir, **kwargs):
        return [PointResult(point=p, status="ok", measurements={
            n: fleet.values.get(f"m_{n}", 0.0) for n in tb.measure}) for p in points]

    pdk = Pdk(name="sky130", path=experiment, variant="sky130A", source="test",
              model_lib_rel=MODEL_LIB)
    monkeypatch.setattr(cli, "_resolve_pdk", lambda: pdk)
    monkeypatch.setattr(cli, "_toolchain_preflight", lambda *a, **k: ("ngspice-47", {}))
    return grid


class TestRun:
    def test_a_complete_report_records_the_workers_toolchain(self, fleet, experiment, records):
        assert run(experiment) == 0
        (record,), env = records, records[0]["environment"]
        assert record["status"] == "characterized" and record["grid"]["points_ok"] == 45
        assert env["ngspice"].startswith("ngspice-47 ") and env["pdk"]["version"] == PDK_REVISION
        text = next((experiment / "records").glob("*.md")).read_text()
        assert "ngspice-47" in text and PDK_REVISION in text and "batch job klt-sim-0123456789ab" in text
        bundle = next((experiment / "corners").iterdir())
        assert {"request.json", "circuit.spice", "report.json", "frozen"} <= {
            p.name for p in bundle.iterdir()}
        assert not (bundle / "INCOMPLETE").exists()
        submit, attach = fleet.calls
        assert submit[submit.index("--wait-for-capacity") + 1] == "600"
        assert attach[:2] == ("--attach", "klt-sim-0123456789ab")

    def test_the_record_has_the_local_paths_fields(self, fleet, experiment, records, monkeypatch):
        def local_grid(tb, pdk, points, workdir, **kwargs):
            return [PointResult(point=p, status="ok", measurements={
                n: fleet.values.get(f"m_{n}", 0.0) for n in tb.measure}) for p in points]

        pdk = Pdk(name="sky130", path=experiment, variant="sky130A", source="test",
                  model_lib_rel=MODEL_LIB)
        monkeypatch.setattr(cli, "run_grid", local_grid)
        monkeypatch.setattr(cli, "_resolve_pdk", lambda: pdk)
        monkeypatch.setattr(cli, "_toolchain_preflight", lambda *a, **k: ("ngspice-47", {}))
        assert cli.main(["run", str(experiment)]) == 0
        assert run(experiment) == 0
        local, remote = records
        assert set(remote) == set(local)
        assert set(local["environment"]) <= set(remote["environment"])
        for key in ("status", "checks", "summary", "sensitivity", "reconciliation", "measure",
                    "grid", "matrix", "testbench"):
            strip = lambda v: ({k: x for k, x in v.items() if not k.startswith("frozen")}
                               if key == "testbench" else v)
            assert strip(remote[key]) == strip(local[key]), key
        same = ("corner_id", "status", "measurements")
        assert [[p[k] for k in same] for p in remote["points"]] == [
            [p[k] for k in same] for p in local["points"]]
        assert set(remote["points"][0]) == set(local["points"][0])

    @pytest.mark.parametrize("damage", ["missing", "duplicate", "engine error", "no value"])
    def test_a_damaged_report_is_an_error_never_a_pass(self, fleet, experiment, records, damage):
        def edit(report):
            corners = report["corners"]
            if damage == "missing":
                corners.pop(7)
            elif damage == "duplicate":
                corners[7] = corners[8]
            elif damage == "engine error":
                corners[7].update(status="error", diagnostics=[
                    {"severity": "error", "code": "timeout", "message": "killed"}])
            else:
                corners[7]["measurements"][0]["value"] = None
        fleet.edit = edit
        assert run(experiment) == 1
        assert records[0]["status"] == "error"

    def test_a_planted_soa_violation_fails_and_names_corner_and_device(
            self, fleet, experiment, records, capsys):
        violate(fleet, experiment)
        assert run(experiment) == 1
        err = capsys.readouterr().err
        assert "xdut.xmn1.vgs" in err and "ss_125c_3.63v" in err
        assert records[0]["status"] == "fail"

    def test_no_write_scores_and_records_nothing(self, fleet, experiment, capsys):
        assert run(experiment, "--no-write") == 0
        violate(fleet, experiment)
        assert run(experiment, "--no-write") == 1
        assert "xdut.xmn1.vgs" in capsys.readouterr().err
        assert not evidence(experiment)

    def test_a_refused_submission_records_nothing_and_runs_nothing_locally(
            self, fleet, experiment, monkeypatch, capsys):
        def local(*args, **kwargs):
            raise AssertionError("local fallback")
        monkeypatch.setattr(cli, "run_grid", local)
        fleet.refuse = True
        assert run(experiment) == 1
        assert "batch_no_capacity" in capsys.readouterr().err
        assert len(fleet.calls) == 1 and not evidence(experiment)

    @pytest.mark.parametrize("code", sorted(batch.UNRUN_CODES))
    def test_an_unfinished_job_records_nothing(self, fleet, experiment, capsys, code):
        fleet.edit = lambda report: report["corners"][0].update(status="error", diagnostics=[
            {"severity": "error", "code": code, "message": "why it did not run"}])
        assert run(experiment) == 1
        err = capsys.readouterr().err
        assert "has not finished" in err and code in err and "why it did not run" in err
        assert "klt-sim-0123456789ab again" in err and not evidence(experiment)

    def test_a_split_grid_records_from_every_shards_toolchain(self, fleet, experiment, records):
        fleet.shards = 5
        assert run(experiment) == 0
        env = records[0]["environment"]
        assert env["pdk"]["version"] == PDK_REVISION and env["ngspice"].startswith("ngspice-47 ")
        assert env["batch_job"] == ", ".join(f"klt-sim-shard{i}" for i in range(5))

    @pytest.mark.parametrize("code", ["lost_shard", "batch_job_interrupted", "a_future_code"])
    def test_a_split_grid_with_an_unrun_shard_records_nothing_and_says_how_to_resume(
            self, fleet, experiment, capsys, code):
        fleet.shards = 5

        def edit(report):
            remote = report["environment"]["remote"]
            remote["fleet"][2] = None
            remote.update(resumable=True, unrun_units=9, shard_map="kept/batch-shards.json")
            for corner in report["corners"][18:27]:
                corner.update(status="error", measurements=[], diagnostics=[
                    {"severity": "error", "code": code, "message": "shard 2"}])
        fleet.edit = edit
        assert run(experiment) == 1
        err = capsys.readouterr().err
        assert "9 unit(s) never ran" in err and "kept/batch-shards.json" in err
        assert "--resume --wait-for-capacity 600" in err and not evidence(experiment)

    @pytest.mark.parametrize("field,value", [
        ("revision", "open_pdks 0000000"), ("revision", ""),
        ("banner", "** ngspice-42 : Circuit level simulation program"), ("banner", "")])
    def test_a_drifted_or_unstated_worker_toolchain_is_refused_or_qualified(
            self, fleet, experiment, records, field, value):
        setattr(fleet, field, value)
        assert run(experiment) == 3
        assert not evidence(experiment)
        assert run(experiment, "--allow-toolchain-drift") == 0
        toolchain = records[0]["environment"]["toolchain"]
        assert not toolchain["conforms"] and toolchain["drift_allowed"]

    def test_the_steps_span_invocations_and_use_the_frozen_inputs(
            self, fleet, experiment, records, capsys):
        assert run(experiment, "--step", "generate") == 0
        bundle = next((experiment / "_build").iterdir())
        assert not fleet.calls
        assert run(experiment, "--step", "submit", "--bundle", str(bundle)) == 0
        assert run(experiment, "--step", "submit", "--bundle", str(bundle)) == 1  # no second job
        netlist = experiment / "testbench" / "netlist.spice"
        frozen = netlist.read_bytes()
        netlist.write_bytes(frozen + b"* edited after submission\n")
        assert run(experiment, "--step", "collect", "--bundle", str(bundle)) == 0
        assert next((experiment / "corners").glob("*/frozen/netlist.spice")).read_bytes() == frozen
        assert run(experiment, "--step", "collect", "--bundle", str(bundle)) == 1  # one record
        assert len(records) == 1

    def test_a_request_edited_after_generate_is_refused(self, fleet, experiment):
        assert run(experiment, "--step", "generate") == 0
        bundle = next((experiment / "_build").iterdir())
        request = json.loads((bundle / "request.json").read_text())
        request["corners"]["params"]["vdd_val"] = [3.3]
        (bundle / "request.json").write_text(json.dumps(request))
        assert run(experiment, "--step", "submit", "--bundle", str(bundle)) == 1
        assert not fleet.calls

    def test_the_step_flags_belong_to_the_batch_backend(self, experiment):
        assert cli.main(["run", str(experiment), "--step", "collect"]) == 2
        assert run(experiment, "--step", "collect") == 2
        assert run(experiment, "--sabotage") == 2


class TestOneVerdict:
    """One verdict per run, wherever its results came from and whether or not
    a record is written: ``report.analyze_results`` decides ``status`` and the
    local and batch paths, recorded and ``--no-write``, all read that."""

    @pytest.mark.parametrize("backend", ["local", "batch"])
    @pytest.mark.parametrize("recorded", [False, True], ids=["disposable", "recorded"])
    @pytest.mark.parametrize("outcome", OUTCOMES)
    def test_both_backends_and_both_write_modes_give_an_outcome_one_verdict(
            self, fleet, experiment, records, local, monkeypatch, capsys,
            outcome, recorded, backend):
        kinds, status, exit_code, completed = OUTCOMES[outcome]

        def planted(results):
            for kind in kinds:
                results = plant(results, kind, experiment)
            return results

        if "spec limit" in kinds:
            limit(experiment, 4.0)
        if backend == "batch":
            reported = batch.results_from_report
            monkeypatch.setattr(batch, "results_from_report",
                                lambda *args, **kwargs: planted(reported(*args, **kwargs)))
        else:
            monkeypatch.setattr(cli, "run_grid",
                                lambda *args, **kwargs: planted(local(*args, **kwargs)))
        options = ["--backend", "batch"] if backend == "batch" else []
        assert cli.main(["run", str(experiment), *options,
                         *([] if recorded else ["--no-write"])]) == exit_code
        out, err = capsys.readouterr()
        assert f"{completed} simulations completed" in out
        if {"missing", "duplicate"} & set(kinds):
            assert "results do not reconcile with the requested grid" in err
        if "spec limit" in kinds:
            assert "FAIL: vout_max max=4 (got 5)" in err
        if "SOA" in kinds:
            assert "FAIL: xdut.xmn1.vgs SOA at ss_125c_3.63v" in err
        if recorded:
            assert [record["status"] for record in records] == [status]
        else:
            assert not records and not evidence(experiment)

    @pytest.mark.parametrize("backend", ["local", "batch"])
    @pytest.mark.parametrize("kind,status", [
        ("characterization", "characterized"), ("corner-matrix", "pass")])
    def test_a_recorded_success_is_pass_unless_it_is_a_characterization(
            self, fleet, experiment, records, local, monkeypatch, backend, kind, status):
        limit(experiment, 5.5, kind)
        if backend == "local":
            monkeypatch.setattr(cli, "run_grid", local)
        options = ["--backend", "batch"] if backend == "batch" else []
        assert cli.main(["run", str(experiment), *options, "--no-write"]) == 0
        assert not evidence(experiment)
        assert cli.main(["run", str(experiment), *options]) == 0
        assert [record["status"] for record in records] == [status]


def plant_on(monkeypatch, local, experiment, backend, *kinds):
    """Make ``backend`` report one clean result per requested point with
    ``kinds`` planted (``plant``)."""
    def planted(results):
        for kind in kinds:
            results = plant(results, kind, experiment)
        return results

    if backend == "batch":
        reported = batch.results_from_report
        monkeypatch.setattr(batch, "results_from_report",
                            lambda *args, **kwargs: planted(reported(*args, **kwargs)))
    else:
        monkeypatch.setattr(cli, "run_grid",
                            lambda *args, **kwargs: planted(local(*args, **kwargs)))


def run_on(backend, experiment, *options):
    return cli.main(["run", str(experiment),
                     *(["--backend", "batch"] if backend == "batch" else []), *options])


class TestReporting:
    """Both runners report through the same pair, ``cli._report_disposable``
    and ``cli._report_recorded``, and each keeps its own words and its own
    bundle: a disposable run saves nothing, and a record write that collides
    or is interrupted leaves no record behind and keeps the bundle's
    ``INCOMPLETE`` marker."""

    @pytest.mark.parametrize("backend", ["local", "batch"])
    def test_an_unsuccessful_disposable_point_says_so_and_saves_nothing(
            self, fleet, experiment, records, local, monkeypatch, capsys, backend):
        plant_on(monkeypatch, local, experiment, backend, "unsuccessful point")
        assert run_on(backend, experiment, "--no-write") == 1
        out, err = capsys.readouterr()
        assert "44/45 simulations completed" in out
        assert not records and not evidence(experiment)
        if backend == "batch":
            bundle, = (experiment / "_build").iterdir()
            assert f"ERROR: {GRID[7].corner_id}: ngspice exit 1" in err
            assert f"--no-write: nothing recorded; report: {bundle / batch.REPORT_NAME}" in out
            assert "decks and logs" not in out
        else:
            assert "--no-write (or --sabotage): nothing recorded" in out
            assert f"decks and logs: {experiment / '_build'}" in out
            assert "ERROR:" not in err

    @pytest.mark.parametrize("backend,raised,marker", [
        ("local", RecordExists, "record could not be written (see stderr of that run)"),
        ("local", KeyboardInterrupt, "run aborted: KeyboardInterrupt: write failed"),
        ("batch", RecordExists, "collect aborted: RecordExists: write failed"),
        ("batch", KeyboardInterrupt, "collect aborted: KeyboardInterrupt: write failed"),
    ], ids=["local collision", "local interrupted", "batch collision", "batch interrupted"])
    def test_a_record_write_that_fails_saves_no_record_and_keeps_the_marker(
            self, fleet, experiment, local, monkeypatch, capsys, backend, raised, marker):
        """The snapshot, written first, is the only thing saved; the local
        runner alone turns a collision into an exit code, the rest propagate
        after marking the bundle."""
        def fail(record, directory):
            raise raised("write failed")

        monkeypatch.setattr(cli, "write_record", fail)
        if backend == "local":
            monkeypatch.setattr(cli, "run_grid", local)
        if (backend, raised) == ("local", RecordExists):
            assert run_on(backend, experiment) == 1
            assert "error: write failed" in capsys.readouterr().err
        else:
            with pytest.raises(raised, match="write failed"):
                run_on(backend, experiment)
        assert not list((experiment / "records").glob("*.md"))
        bundle, = (experiment / "corners").iterdir()
        snapshot, = (experiment / "netlist-snapshots").glob("*.spice")
        assert snapshot.stem == bundle.name
        assert marker in (bundle / "INCOMPLETE").read_text()


def test_a_submission_without_a_receipt_is_a_refusal(tmp_path, monkeypatch):
    monkeypatch.setattr(batch, "_klt", lambda bundle, *a: subprocess.CompletedProcess(a, 0, stdout=""))
    with pytest.raises(batch.BatchError, match="submission refused"):
        batch.submit(tmp_path)
    assert not (tmp_path / "receipt.json").exists()


def test_null_fleet_slots_are_skipped_when_reading_the_worker_toolchain():
    member = {"worker_environment": {"pdk": {"stamp_text": PDK_REVISION},
                                     "simulator": {"version_banner": "** ngspice-47 : x"}}}
    report = {"environment": {"remote": {"fleet": [None, member]}}}
    assert batch.worker_toolchain(report) == (PDK_REVISION, "ngspice-47 : x")
    report["environment"]["remote"]["fleet"] = [None]
    assert batch.worker_toolchain(report) == ("unknown", "unknown")


def test_worker_artifacts_land_under_the_local_names(tmp_path):
    tb, _ = charge_pump.load_probe_testbench()
    (tmp_path / "x.log").write_text("log")
    point = GRID[0]
    corner = {"process": point.corner.name, "temperature_c": point.temp_c,
              "params": {"vdd_val": point.vdd}, "status": "pass",
              "artifacts": {"log": str(tmp_path / "x.log")},
              "measurements": [{"name": f"m_{n}", "value": 0.0} for n in tb.measure]}
    (tmp_path / "bundle").mkdir()
    (result,) = batch.results_from_report(tb, GRID, {"corners": [corner]}, tmp_path / "bundle")
    assert result.status == "ok" and result.log == f"{point.corner_id}.log"
    assert (tmp_path / "bundle" / result.log).read_text() == "log"
    assert result.point.corner == CORNERS[point.corner.name]
