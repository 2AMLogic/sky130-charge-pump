"""The live single-point SOA probes, on a host with the pinned PDK and ngspice.

Two ngspice runs, a few seconds each, each a single debug probe (never a
grid): the bring-up deck at tt / 27 C / 3.3 V must report exactly its known
start-up result, and its planted-fault twin every planted fault beside it.
Skipped, with the reason, wherever the pinned sky130A install or ngspice is
absent or differs from sim/toolchain.json -- so the same file runs in
PDK-free CI.
"""

import json
import platform
import re
import shutil

import pytest

from harness import charge_pump, cli, runner, soa
from harness import toolchain as toolchain_mod
from harness.pdk import PdkNotFound, find_pdk
from harness.runner import ngspice_version

_PEAKS = re.compile(r"^  (?P<device>\S+): (?P<metrics>.*)$")
_PEAK = re.compile(r"(\w+)=(-?[\d.]+)")


def why_unpinned() -> str | None:
    try:
        pdk = find_pdk()
    except PdkNotFound as exc:
        return "the pinned sky130A install is not present: " + str(exc).splitlines()[0]
    if shutil.which(runner.NGSPICE) is None:
        return "ngspice is not on PATH"
    drifts = toolchain_mod.check(pdk.version, ngspice_version(), platform.python_version(), toolchain_mod.load_pins())
    if drifts:
        return "the installed tools differ from sim/toolchain.json: " + "; ".join(str(d) for d in drifts)
    return None


UNPINNED = why_unpinned()


def peaks(output: str) -> dict[str, dict[str, float]]:
    found = {}
    for line in output.splitlines():
        match = _PEAKS.match(line)
        if match:
            found[match["device"]] = {name: float(value) for name, value in _PEAK.findall(match["metrics"])}
    return found


@pytest.mark.skipif(UNPINNED is not None, reason=UNPINNED or "pinned")
def test_the_bring_up_deck_reports_exactly_its_known_start_up_result(capsys):
    assert charge_pump.run_probe() == 0
    out = capsys.readouterr().out
    assert "PASS: the SOA checker reports exactly the deck's known start-up result" in out
    assert f"SOA: FAIL ({len(charge_pump.BRINGUP_EXPECTED)} violation(s))" in out
    for line in out.splitlines():
        if line.strip().startswith("VIOLATION"):
            assert any(f"VIOLATION {device} (" in line and f") {metric}:" in line
                       for device, metric in charge_pump.BRINGUP_EXPECTED), line
    assert re.search(r"bench: vout_max=(\d+\.\d+)", out) and float(re.search(r"vout_max=([\d.]+)", out)[1]) > 3.63
    # everything the deck is not known for stays inside CLAUDE.md's bounds
    for device in ("xdut.xmn1", "xdut.xmn2", "xdut.xmp1", "xdut.xmp2"):
        metrics = peaks(out)[device]
        assert metrics["vgs"] <= soa.GATE_OXIDE_MAX_V and metrics["vgd"] <= soa.GATE_OXIDE_MAX_V
        assert metrics["vds"] <= soa.DRAIN_MAX_V
        if device.endswith(("xmn1", "xmn2")):
            assert set(metrics) == {"vgs", "vgd", "vds", "vbs_forward", "vbd_forward", "vbs_reverse", "vbd_reverse"}
            assert metrics["vbs_forward"] <= 0.0 and metrics["vbd_forward"] <= 0.0
        else:
            assert set(metrics) == {"vgs", "vgd", "vds", "vbs_forward", "vbd_forward", "well_forward", "vbs_reverse", "vbd_reverse"}
            assert metrics["vbs_forward"] <= soa.JUNCTION_FORWARD_MAX_V and metrics["well_forward"] <= 0.0


@pytest.mark.skipif(UNPINNED is not None, reason=UNPINNED or "pinned")
def test_every_planted_fault_is_flagged_on_real_waveforms(capsys):
    assert charge_pump.run_probe(fault=True) == 0
    out = capsys.readouterr().out
    assert "PASS: the SOA checker flagged all 9 planted fault(s) beside the deck's known start-up result" in out
    violations = {(m[1], m[2]) for m in re.finditer(r"VIOLATION (\S+) \(\S+\) (\w+):", out)}
    assert violations == charge_pump.expected_violations(fault=True)
    reported = peaks(out)
    assert reported["xpg"]["vgs"] == pytest.approx(6.0) and reported["xpg"]["vgd"] == pytest.approx(6.0)
    assert reported["xpd"]["vds"] == pytest.approx(11.0) and reported["xpd"]["vgd"] == pytest.approx(11.0)
    assert reported["xpn"]["vbs_forward"] == pytest.approx(0.45)
    assert reported["xpp"]["well_forward"] == pytest.approx(0.45)
    assert reported["xpp"]["vbd_forward"] == pytest.approx(0.45)


@pytest.mark.skipif(UNPINNED is not None, reason=UNPINNED or "pinned")
@pytest.mark.parametrize("recorded", [False, True])
def test_startup_gate_pulse_in_both_transient_windows(tmp_path, capsys, recorded):
    bench = tmp_path / "pulse" / "testbench"
    bench.mkdir(parents=True)
    (bench / "netlist.spice").write_text(
        "Vgate gate 0 PWL(0 0 5n 6 15n 6 20n 0 100n 0)\n"
        f"Xsw 0 gate 0 0 {soa.NMOS_5V} w=1 l=0.5\n"
    )
    manifest = {"netlist": "netlist.spice", "corners": ["tt"], "supply_tolerance": 0,
                "temperatures_c": [27], "measure": {"gate_peak": "vecmax(v(gate))"},
                "evidence": {"record_kind": "characterization", "data_provenance": "startup pulse test"}}
    options = ["--subset-reason", "startup pulse regression"] if recorded else ["--no-write"]
    for analysis in ("tran 1n 100n", "tran 1n 100n 50n"):
        (bench / "tb.json").write_text(json.dumps({**manifest, "analyses": [analysis]}))
        assert cli.main(["run", str(bench.parent), *options]) == 1
        diagnostic = capsys.readouterr().err
        if analysis.endswith("50n"):
            assert "start at zero" in diagnostic
        else:
            for metric in ("vgs", "vgd"):
                assert re.search(rf"xsw\.{metric} SOA .*6(?:\.0+)? .*5\.5", diagnostic)
    records = list((bench.parent / "records").glob("*.md"))
    if recorded:
        record, = records
        assert "**Status**: fail" in record.read_text()
        assert "xsw.vgs SOA" in record.read_text()
    else:
        assert not records
