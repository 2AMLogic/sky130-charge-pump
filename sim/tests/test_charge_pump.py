"""The block wiring: probe expectations, environment preflight and the CLI.

``harness.charge_pump`` and the two subcommands it adds to ``harness.cli``
are tested here without a PDK or ngspice: which violations the probe must
report, how the environment preflight skips or refuses, that every ``run``
and ``selftest`` goes through the SOA checker, and that the planted-fault
deck is the bring-up deck plus -- exactly -- its probes.
"""

import json
import shutil
import tempfile
from pathlib import Path

import pytest

from harness import charge_pump, cli, soa
from harness import toolchain as toolchain_mod
from harness.pdk import Pdk, PdkNotFound, find_pdk
from harness.runner import NgspiceMissing, PointResult
from harness.testbench import load

SIM = Path(__file__).resolve().parents[1]
#: The smallest manifest the loader accepts: a characterization record, so it
#: needs no spec limit.
CHARACTERIZATION = {
    "netlist": "n.spice", "measure": {"a": "1"},
    "evidence": {"record_kind": "characterization", "data_provenance": "test fixture"},
}


def smoke_text() -> str:
    return (SIM / charge_pump.SMOKE_SLUG / "testbench" / "netlist.spice").read_text()


def fault_text() -> str:
    return (SIM / charge_pump.SMOKE_FAULT_SLUG / "testbench" / "netlist.spice").read_text()


def planted_block() -> str:
    text = fault_text()
    return text[text.index("\n* ---- PLANTED FAULTS"):text.index("\n* ---- stimulus (the harness owns")]


class TestExpectations:
    def test_the_deck_is_judged_on_exactly_its_known_start_up_result(self):
        assert charge_pump.expected_violations() == charge_pump.BRINGUP_EXPECTED == {
            ("xdut.xmp1", "vbd_forward"), ("xdut.xmp2", "vbd_forward")}

    def test_the_planted_faults_add_exactly_their_own_violations(self):
        planted = charge_pump.PLANTED_EXPECTED
        assert planted == {
            ("xpg", "vgs"), ("xpg", "vgd"), ("xpd", "vds"), ("xpd", "vgd"), ("xpd", "vbd_reverse"), ("xpn", "vbs_forward"),
            ("xpp", "vbs_forward"), ("xpp", "vbd_forward"), ("xpp", "well_forward")}
        assert charge_pump.expected_violations(fault=True) == charge_pump.BRINGUP_EXPECTED | planted
        assert planted.isdisjoint(charge_pump.BRINGUP_EXPECTED)

    def test_every_planted_fault_is_a_kind_the_checker_rates(self):
        metrics = {metric for _, metric in charge_pump.PLANTED_EXPECTED}
        assert metrics == {"vgs", "vgd", "vds", "vbs_forward", "vbd_forward", "vbd_reverse", "well_forward"}
        assert charge_pump.SMOKE_SLUG == "smoke" and charge_pump.SMOKE_FAULT_SLUG == "smoke-fault"


class TestFaultDeck:
    def test_is_the_smoke_deck_plus_its_probes(self):
        smoke, fault = smoke_text(), fault_text()
        assert fault.count("* ---- PLANTED FAULTS") == 1 and "PLANTED" not in smoke
        without = fault.replace(planted_block(), "").replace(
            "* BENCH-BRING-UP DUT WITH PLANTED FAULTS -- the sim/smoke deck plus the\n"
            "* negative-control probes marked PLANTED below. NOT the pump design.\n",
            "* BENCH-BRING-UP DUT -- NOT the pump design (harness bring-up, issue #2).\n")
        assert without == smoke

    def test_the_probes_are_dc_stressed_exactly_as_documented(self):
        block = planted_block()
        for card in ("vpg pg 0 dc 6.0", "xpg 0 pg 0 0 sky130_fd_pr__nfet_g5v0d10v5",
                     "vpd pd 0 dc 11.0", "xpd pd 0 0 0 sky130_fd_pr__nfet_g5v0d10v5",
                     "vpn pn 0 dc -0.45", "xpn 0 0 pn 0 sky130_fd_pr__nfet_g5v0d10v5",
                     "vpw pw 0 dc -0.45", "xpp 0 0 0 pw sky130_fd_pr__pfet_g5v0d10v5"):
            assert card in block, card
        inventory = soa.inventory(block)
        assert set(inventory.mos) == {"xpg", "xpd", "xpn", "xpp"} and inventory.all.keys() == inventory.mos.keys()

    def test_the_manifests_differ_only_in_what_names_them(self):
        smoke = json.loads((SIM / "smoke" / "testbench" / "tb.json").read_text())
        fault = json.loads((SIM / "smoke-fault" / "testbench" / "tb.json").read_text())
        for key in ("netlist", "nominal_supply_v", "supply_tolerance", "temperatures_c", "corners", "analyses",
                    "measure", "params"):
            assert smoke[key] == fault[key], key
        assert smoke["netlist_provenance"].startswith("schematic (") and "not the xschem design" in smoke["netlist_provenance"]
        assert smoke["evidence"]["record_kind"] == fault["evidence"]["record_kind"] == "characterization"


class TestSections:
    def test_only_the_section_form_declares_a_section(self):
        text = ".lib tt\n.include x\n.endl tt\n.LIB ss\n.endl SS\n.lib \"a file\" ff\n"
        assert charge_pump.lib_sections(text) == {"tt", "ss"}

    def test_missing_sections_come_back_in_the_order_asked(self):
        assert charge_pump.missing_corner_sections(".lib tt\n.endl tt", ["tt", "ss", "tt", "fs"]) == ["ss", "fs"]


class TestSoaTestbench:
    def test_adds_the_checkers_measurements_to_a_loaded_deck(self):
        tb = load(SIM / "smoke")
        assert "soa_p0_min" not in tb.measure
        pairs = charge_pump.soa_testbench(tb)
        assert set(pairs.measures) <= set(tb.measure) and len(pairs.pairs) == 11
        assert tb.measure["soa_p0_min"] == "vecmin(0 - v(vin))"
        assert set(pairs.inventory.mos) == {"xdut.xmn1", "xdut.xmn2", "xdut.xmp1", "xdut.xmp2"}

    @pytest.mark.parametrize("analyses", [
        ("tran 1n 80n", "op"), ("op",), ("tran 1n 80n\nop",), ("tran 1n 80n; op",),
    ])
    def test_rejects_analyses_that_can_score_the_wrong_plot(self, analyses):
        tb = load(SIM / "smoke")
        tb.analyses = analyses
        with pytest.raises(ValueError, match="single tran analysis"):
            charge_pump.soa_testbench(tb)

    @pytest.mark.parametrize("arguments", ["", " 0", " +0.0ns 1n", " .0e-3 UIC", " uic"])
    def test_transient_window_includes_startup(self, arguments):
        tb = load(SIM / "smoke")
        tb.analyses = ("tran 1n 100n" + arguments,)
        assert charge_pump.soa_testbench(tb).pairs

    @pytest.mark.parametrize("start", ["50n", "50n 1n UIC", "1e-500", "$start"])
    def test_rejects_an_unverified_transient_start(self, start):
        tb = load(SIM / "smoke")
        tb.analyses = (f"tran 1n 100n {start}",)
        with pytest.raises(ValueError, match="start at zero"):
            charge_pump.soa_testbench(tb)

    def test_reads_extra_subcircuits_a_runner_injects(self):
        tb = load(SIM / "smoke")
        extra = f"xext a b 0 0 {soa.NMOS_5V}\n"
        pairs = charge_pump.soa_testbench(tb, extra_texts=(extra,))
        assert "xext" in pairs.inventory.mos and ("0", "b") in pairs.pairs

    def test_refuses_a_manifest_measurement_that_collides(self):
        tb = load(SIM / "smoke")
        tb.measure["soa_p3_max"] = "vecmax(v(vout))"
        with pytest.raises(ValueError, match="measurement name\\(s\\) soa_p3_max collide with the SOA checker's"):
            charge_pump.soa_testbench(tb)

    def test_refuses_a_deck_it_cannot_rate(self):
        tb = load(SIM / "smoke")
        tb.netlist_bytes = b"m1 d g s 0 nmos l=0.5 w=1\n"
        with pytest.raises(soa.SoaError, match="raw M card"):
            charge_pump.soa_testbench(tb)


def stub_pdk(version="open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7", root=None) -> Pdk:
    """A resolved sky130A install that reports ``version`` from its SOURCES file."""
    root = root or Path(tempfile.mkdtemp())
    (root / "SOURCES").write_text(version + "\n")
    return Pdk(name="sky130", path=root, variant="sky130A", source="stub",
               model_lib_rel="libs.tech/combined/sky130.lib.spice", design_include_rel=None)


class TestEnvironment:
    def test_skips_without_the_pdk_or_ngspice(self, monkeypatch):
        def no_pdk():
            raise PdkNotFound("not installed")
        monkeypatch.setattr(charge_pump, "find_pdk", no_pdk)
        with pytest.raises(charge_pump.ProbeSkip, match="the pinned PDK is not installed: not installed"):
            charge_pump.resolve_environment()
        monkeypatch.setattr(charge_pump, "find_pdk", stub_pdk)

        def no_ngspice():
            raise NgspiceMissing("nope")
        monkeypatch.setattr(charge_pump, "ngspice_version", no_ngspice)
        with pytest.raises(charge_pump.ProbeSkip, match="ngspice is not on PATH: nope"):
            charge_pump.resolve_environment()

    def test_conforms_on_the_pinned_tools(self, monkeypatch):
        monkeypatch.setattr(charge_pump, "find_pdk", stub_pdk)
        monkeypatch.setattr(charge_pump, "ngspice_version", lambda: "ngspice-47 : Circuit level simulation program")
        pdk, ngspice, summary = charge_pump.resolve_environment()
        assert pdk.variant == "sky130A" and ngspice.startswith("ngspice-47")
        assert summary["conforms"] is True and summary["drift"] == []

    def test_refuses_drift_unless_allowed(self, monkeypatch):
        monkeypatch.setattr(charge_pump, "find_pdk", lambda: stub_pdk("open_pdks " + "0" * 40))
        monkeypatch.setattr(charge_pump, "ngspice_version", lambda: "ngspice-47 : Circuit level simulation program")
        with pytest.raises(charge_pump.ProbeRefused, match="toolchain drift") as caught:
            charge_pump.resolve_environment()
        assert caught.value.exit_code == 3
        _, _, summary = charge_pump.resolve_environment(allow_toolchain_drift=True)
        assert summary["conforms"] is False and summary["drift_allowed"] is True
        assert summary["drift"][0]["tool"] == "pdk"

    def test_refuses_a_malformed_pin(self, monkeypatch):
        monkeypatch.setattr(charge_pump, "find_pdk", stub_pdk)
        monkeypatch.setattr(charge_pump, "ngspice_version", lambda: "ngspice-47")

        def malformed():
            raise toolchain_mod.PinsError("bad pin file")
        monkeypatch.setattr(toolchain_mod, "load_pins", malformed)
        with pytest.raises(charge_pump.ProbeRefused, match="bad pin file") as caught:
            charge_pump.resolve_environment(allow_toolchain_drift=True)
        assert caught.value.exit_code == 1


class TestRunProbe:
    def test_skips_quietly_when_nothing_can_simulate(self, monkeypatch, capsys):
        def no_pdk():
            raise PdkNotFound("sky130A unavailable")
        monkeypatch.setattr(charge_pump, "find_pdk", no_pdk)
        assert charge_pump.run_probe(out=None) == 0
        out = capsys.readouterr().out
        assert out.startswith("SKIP: simulation stage -- the pinned PDK is not installed: sky130A unavailable")
        assert charge_pump.run_probe(require_pdk=True) == 1
        assert capsys.readouterr().out.startswith("FAIL: simulation stage")

    def test_probe_fails_for_invalid_pdk_json(self, tmp_path, monkeypatch, capsys):
        (tmp_path / "pdk.json").write_text("{invalid")
        monkeypatch.setattr(charge_pump, "find_pdk", lambda: find_pdk(tmp_path))
        assert cli.main(["probe"]) == 1
        output = capsys.readouterr()
        assert "invalid PDK configuration" in output.err and "pdk.json" in output.err
        assert "SKIP" not in output.out

    def test_refuses_a_point_off_the_grid_before_touching_the_environment(self, monkeypatch, capsys):
        def never():
            raise AssertionError("the environment must not be resolved for an off-grid point")
        monkeypatch.setattr(charge_pump, "resolve_environment", never)
        assert charge_pump.run_probe(temp_c=25.0) == 1
        assert "is not a point of the 45-corner grid" in capsys.readouterr().err


class TestCli:
    def test_soa_prints_the_inventory_without_a_pdk(self, capsys):
        assert cli.main(["soa", str(SIM / "smoke")]) == 0
        out = capsys.readouterr().out
        assert "smoke: 7 PDK device(s)" in out and "11 SOA node pair(s):" in out
        assert "xdut.xmp1: sky130_fd_pr__pfet_g5v0d10v5 (drain, gate, source, body = xdut.na, xdut.nb, vout, vout)" in out
        assert "10: xdut.na / xdut.nb  ->  m_soa_p10_min, m_soa_p10_max  (vecmin(v(xdut.na) - v(xdut.nb)), vecmax(v(xdut.na) - v(xdut.nb)))" in out

    def test_soa_json(self, capsys):
        assert cli.main(["soa", str(SIM / "smoke-fault"), "--json"]) == 0
        report = json.loads(capsys.readouterr().out)
        assert report["experiment"] == "smoke-fault"
        assert set(report["devices"]) == {"xdut.xcfly1", "xdut.xcfly2", "xdut.xmn1", "xdut.xmn2", "xdut.xmp1", "xdut.xmp2",
                                          "xpg", "xpd", "xpn", "xpp", "xrload"}
        assert report["devices"]["xpp"] == {"model": "sky130_fd_pr__pfet_g5v0d10v5", "nets": ["0", "0", "0", "pw"]}
        assert len(report["pairs"]) == 15 and report["measures"]["soa_p14_max"] == "vecmax(v(xdut.na) - v(xdut.nb))"

    def test_soa_refuses_a_deck_it_cannot_rate(self, tmp_path, capsys):
        (tmp_path / "tb.json").write_text(json.dumps({**CHARACTERIZATION, "netlist": "n.spice"}))
        (tmp_path / "n.spice").write_text("m1 d g s 0 nmos\n")
        assert cli.main(["soa", str(tmp_path)]) == 1
        assert "raw M card" in capsys.readouterr().err

    def test_probe_dispatches_to_the_block_layer(self, monkeypatch):
        calls = []
        monkeypatch.setattr(charge_pump, "run_probe", lambda **kwargs: calls.append(kwargs) or 7)
        assert cli.main(["probe", "--fault", "--corner", "ss", "--temp", "125", "--vin", "2.97",
                         "--allow-toolchain-drift", "--require-pdk"]) == 7
        assert calls == [{"fault": True, "corner": "ss", "temp_c": 125.0, "vin_v": 2.97,
                          "allow_toolchain_drift": True, "require_pdk": True}]
        assert cli.main(["probe"]) == 7
        assert calls[1] == {"fault": False, "corner": "tt", "temp_c": 27.0, "vin_v": 3.3,
                            "allow_toolchain_drift": False, "require_pdk": False}
        with pytest.raises(SystemExit) as usage:
            cli.main(["probe", "--temp", "room"])
        assert usage.value.code == 2

    def test_run_goes_through_the_soa_checker_before_anything_else(self, tmp_path, capsys):
        (tmp_path / "tb.json").write_text(json.dumps({**CHARACTERIZATION, "netlist": "n.spice"}))
        (tmp_path / "n.spice").write_text("m1 d g s 0 nmos\n")
        assert cli.main(["run", str(tmp_path)]) == 1
        assert "raw M card" in capsys.readouterr().err
        assert cli.main(["selftest", str(tmp_path)]) == 1
        assert "raw M card" in capsys.readouterr().err

    def test_conditional_switch_wiring_is_rejected_before_simulation(self, tmp_path, capsys):
        (tmp_path / "tb.json").write_text(json.dumps({**CHARACTERIZATION, "analyses": ["tran 1n 100n"]}))
        (tmp_path / "n.spice").write_text(
            "Vgate gate 0 PWL(0 0 5n 6 15n 6 20n 0 100n 0)\n"
            f".IF (1)\nXsw 0 gate 0 0 {soa.NMOS_5V}\n"
            f".ELSE\nXsw 0 0 0 0 {soa.NMOS_5V}\n.ENDIF\n"
        )
        for command in (["soa"], ["run"], ["run", "--no-write"]):
            assert cli.main([*command, str(tmp_path)]) == 1
            assert "conditional" in capsys.readouterr().err
        assert not (tmp_path / "_build").exists()

    @pytest.mark.parametrize("recorded", [False, True])
    def test_run_rejects_planted_faults_at_the_offending_point(self, tmp_path, monkeypatch, capsys, recorded):
        experiment = tmp_path / "smoke-fault"
        bench = experiment / "testbench"
        shutil.copytree(SIM / "smoke-fault" / "testbench", bench)
        manifest = json.loads((bench / "tb.json").read_text())
        manifest.update(corners=["tt"], temperatures_c=[-40, 27], supply_tolerance=0)
        (bench / "tb.json").write_text(json.dumps(manifest))
        monkeypatch.setattr(cli, "_resolve_pdk", lambda: stub_pdk(root=tmp_path))
        monkeypatch.setattr(cli, "ngspice_version", lambda: "ngspice-47")

        # Ground every node at the first point. At the second point apply the
        # four DC sources from the planted-fault deck and emit their extrema.
        pairs = soa.TerminalPairs.of(soa.inventory(fault_text()))
        planted = {"pg": 6.0, "pd": 11.0, "pn": -0.45, "pw": -0.45}

        def run_grid(tb, pdk, points, workdir, **kwargs):
            assert kwargs["timeout_s"] == (601 if recorded else cli.DEFAULT_TIMEOUT_S)
            results = []
            for point in points:
                voltages = planted if point.temp_c == 27 else {}
                values = {"vout_max": 0.0}
                for i, (a, b) in enumerate(pairs.pairs):
                    delta = voltages.get(a, 0.0) - voltages.get(b, 0.0)
                    values[f"soa_p{i}_min"] = values[f"soa_p{i}_max"] = delta
                results.append(PointResult(point, "ok", values))
            return results

        monkeypatch.setattr(cli, "run_grid", run_grid)
        options = (["--subset-reason", "planted fault regression", "--timeout-s", "601"]
                   if recorded else ["--no-write"])
        assert cli.main(["run", str(experiment), *options]) == 1
        diagnostic = capsys.readouterr().err
        failures = diagnostic.splitlines()
        assert len(failures) == len(charge_pump.PLANTED_EXPECTED)
        for device, metric in charge_pump.PLANTED_EXPECTED:
            assert f"{device}.{metric} SOA at tt_27c_3.30v" in diagnostic
        if recorded:
            record_path, = (experiment / "records").glob("*.md")
            record = record_path.read_text()
            assert "**Status**: fail" in record
            for failure in failures:
                assert failure.removeprefix("FAIL: ") in record
        else:
            assert not (experiment / "records").exists()

    def test_list_shows_the_bring_up_decks(self, capsys):
        assert cli.main(["list"]) == 0
        listed = capsys.readouterr().out.split()
        assert {"smoke", "smoke-fault"} <= set(listed)


def test_the_smoke_and_fault_probes_both_clear_without_simulation():
    """Loading, inventorying and measuring both decks needs no simulator."""
    for fault in (False, True):
        tb, pairs = charge_pump.load_probe_testbench(fault)
        assert tb.measure and set(pairs.measures) <= set(tb.measure)
