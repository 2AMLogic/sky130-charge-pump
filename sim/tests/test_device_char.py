"""The committed switch characterization (``sim/device-char``, issue #35).

Hermetic: no PDK or simulator. The committed decks must be the generator's,
and the committed tables must be what the committed reports reduce to.
"""

from __future__ import annotations

import gzip
import importlib.util
import json
import shutil
from pathlib import Path

import pytest

from harness.charge_pump import PROCESS_CORNERS, TEMPERATURES_C, VIN_POINTS_V
from harness.soa import DRAIN_MAX_V, GATE_OXIDE_MAX_V

CHAR_DIR = Path(__file__).resolve().parent.parent / "device-char"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


reduce = _load(CHAR_DIR / "reduce.py", "device_char_reduce")
gen = reduce.gen


def test_grid_is_the_mandated_45_corners():
    assert tuple(gen.PROCESS) == PROCESS_CORNERS
    assert tuple(gen.TEMPS_C) == TEMPERATURES_C
    assert tuple(gen.VIN_V) == pytest.approx(VIN_POINTS_V)
    assert len(reduce.FULL) == 45


def test_biases_stay_inside_the_terminal_bounds():
    """On-switch: V_GS as listed, V_DS = 50 mV. Charge ramps: the gate ramp is
    at V_DS = 0 (V_GS = V_GD); the drain ramp at V_GS = 0 (V_DS = -V_GD)."""
    assert max(gen.VGS_V) <= GATE_OXIDE_MAX_V
    assert gen.RAMP_V <= GATE_OXIDE_MAX_V <= DRAIN_MAX_V


def test_committed_decks_are_the_generators():
    for name, content in gen.build().items():
        assert (CHAR_DIR / name).read_text() == content, name


def test_committed_tables_follow_from_the_committed_reports():
    built = reduce.build()
    assert sorted(built) == sorted(p.name for p in (CHAR_DIR / "results").iterdir())
    for name, content in built.items():
        assert (CHAR_DIR / "results" / name).read_text() == content, name


@pytest.mark.parametrize("damage", ["drop_corner", "error_corner", "drop_measurement"])
def test_an_incomplete_report_is_refused(tmp_path, monkeypatch, damage):
    for name in ("ron.request.json", "reports/ron.json.gz"):
        (tmp_path / name).parent.mkdir(exist_ok=True)
        shutil.copy(CHAR_DIR / name, tmp_path / name)
    path = tmp_path / "reports" / "ron.json.gz"
    report = json.loads(gzip.decompress(path.read_bytes()))
    if damage == "drop_corner":
        report["corners"].pop()
    elif damage == "error_corner":
        report["corners"][0]["status"] = "error"
    else:
        report["corners"][0]["measurements"].pop()
    path.write_bytes(gzip.compress(json.dumps(report).encode()))
    monkeypatch.setattr(reduce, "HERE", tmp_path)
    with pytest.raises(SystemExit):
        reduce.load("ron", reduce.FULL)
