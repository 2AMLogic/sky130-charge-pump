"""Hermetic checks of the all-NMOS converter bench and its record reducer."""
from __future__ import annotations

import copy
import importlib.util
import re
import sys
from pathlib import Path

import pytest

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM))
from harness import soa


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


def _bench(case="start", prebias="zero", grid="p45"):
    return bench.manifest_and_deck(DESIGN, case, grid, prebias, STEP[case])


def _inventory():
    return soa.inventory(_bench()[2])


def test_only_thick_oxide_devices_and_no_pumped_pmos_diffusion():
    inventory = _inventory()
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


def test_junction_checks_use_the_ratified_bound():
    _, manifest, _ = _bench()
    keys = [key for key, *_ in bench.junctions(_inventory())]
    assert len(keys) == len(set(keys)) > 180
    assert all(manifest["checks"][key]["max"] == 0 for key in keys)


def _report(**override):
    """A passing synthetic fleet report for the committed circuit."""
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
    report = {"corners": [
        {"process": p, "temperature_c": t, "params": {"vdd_val": v}, "status": "pass",
         "measurements": [{"name": f"m_{k}", "value": x} for k, x in values.items()]}
        for p, t, v in sorted(reduce.P45)]}
    return report, manifest, inventory, pairs


def _rows(report, manifest, inventory, pairs):
    names = [*manifest["measure"], *pairs.measures]
    return [reduce.start_row(v, inventory, pairs)[0] for v in reduce.points(report, names, 1e-5).values()]


def test_reducer_passes_a_clean_report():
    rows = _rows(*_report())
    assert len(rows) == 45
    assert all(row[g] is True for row in rows for g in ("SOA.1", "SOA.2", "SOA.3", "SOA.5", "SOA.6"))


def test_reducer_flags_planted_faults():
    report, manifest, inventory, pairs = _report(vout_peak_v=5.2001)
    assert all(row["SOA.5"] is False for row in _rows(report, manifest, inventory, pairs))
    # One microvolt of forward bias on one junction is a miss.
    key, _, _, anode, cathode, _ = next(j for j in bench.junctions(inventory) if j[3] != j[4])
    pair = soa.pair_key(anode, cathode)
    i = pairs.pairs.index(pair)
    limits = {f"soa_p{i}_max": 1e-6} if pair == (anode, cathode) else {f"soa_p{i}_min": -1e-6}
    same = {k: 1e-6 for k, _, _, a, c, _ in bench.junctions(inventory) if (a, c) == (anode, cathode)}
    rows = _rows(*_report(**limits, **same))
    assert all(row["SOA.2"] is False and row["forward_peak_v"] == 1e-6 for row in rows)
    # Gate and reverse-body stress just above 5.5 V.
    gate = next(d for d in inventory.mos.values() if d.nets[1] != d.nets[2])
    i = pairs.pairs.index(soa.pair_key(gate.nets[1], gate.nets[2]))
    assert all(row["SOA.1"] is False for row in _rows(*_report(**{f"soa_p{i}_max": 5.501})))
    i = pairs.pairs.index(pair)
    deep = {f"soa_p{i}_min": -5.501} if pair == (anode, cathode) else {f"soa_p{i}_max": 5.501}
    assert all(row["SOA.6"] is False for row in _rows(*_report(**deep)))


@pytest.mark.parametrize("damage, message", [
    (lambda c: c.pop(), "missing"),
    (lambda c: c.append(copy.deepcopy(c[0])), "twice"),
    (lambda c: c[3].update(status="error"), "status"),
    (lambda c: c[3]["measurements"][5].update(value=None), "non-finite"),
    (lambda c: next(m for m in c[3]["measurements"] if m["name"] == "m_end_s").update(value=9e-6), "truncated"),
])
def test_reducer_refuses_incomplete_runs(damage, message):
    report, manifest, inventory, pairs = _report()
    damage(report["corners"])
    with pytest.raises(reduce.Incomplete, match=message):
        _rows(report, manifest, inventory, pairs)


def test_shutdown_grades_only_the_named_points():
    values = {"off_vin_mean_draw_a": 2e-6, "off_window_s": 1e-4, "off_vout_mean_v": 5.0,
              "vout_at_fall_v": 5.0, "off_vref_mean_draw_a": 0.0}
    assert reduce.off_row(("tt", 27.0, 3.3), values)["SD.1"] is False
    assert reduce.off_row(("tt", 125.0, 3.63), values)["SD.1"] is True
    assert reduce.off_row(("tt", 27.0, 3.63), values)["SD.1"] == "characterization"
