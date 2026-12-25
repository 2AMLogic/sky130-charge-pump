"""The MiM plate-parasitic record, and the one ratio the harness reads from it.

Hermetic: no klt, no PDK. The committed bundle is re-read and every number
recomputed from its extraction reports.
"""

import json
import shutil
from pathlib import Path

import pytest

import run_mim_parasitics as mim
from harness import charge_pump
from harness.testbench import load

ROOT = Path(__file__).resolve().parents[2]
LATEST = mim.REPORTS_DIR / (mim.REPORTS_DIR / "LATEST").read_text().strip()


def record() -> dict:
    return json.loads((LATEST / "record.json").read_text())


def extract(case: str) -> dict:
    return json.loads((LATEST / f"{case}.extract.json").read_text())


class TestCommittedRecord:
    def test_passes_its_own_check(self):
        assert mim.check(LATEST) == []

    def test_covers_at_least_three_sizes_with_provenance(self):
        data = record()
        bare = [e for e in data["analysis"]["cases"].values() if e["variant"] == "bare"]
        assert len(bare) >= 3
        for entry in bare:
            assert entry["device_ff"] > 0
            assert entry["bottom_to_substrate_ff"] > 0 and entry["top_to_substrate_ff"] > 0
        assert data["provenance"]["klt"]["git_commit"] == data["provenance"]["pins"]["klt_last_verified_commit"]
        assert data["provenance"]["pdk"]["version"].startswith("open_pdks ")
        assert {f"{name}.gds" for name, _, _ in mim.cases()} <= set(data["files_sha256"])

    def test_the_hand_calculations_are_within_the_explanation_threshold(self):
        data = record()
        worst = max(abs(hand["relative_to_extracted"]) for entry in data["analysis"]["cases"].values()
                    for hand in entry.get("hand", {}).values())
        assert worst <= mim.EXPLAIN_ABOVE

    def test_a_tampered_report_is_refused(self, tmp_path):
        copy = tmp_path / LATEST.name
        shutil.copytree(LATEST, copy)
        path = copy / "w50_bare.extract.json"
        path.write_text(path.read_text().replace('"CB"', '"CX"', 1))
        assert any("digest differs" in problem for problem in mim.check(copy))


class TestNegativeControl:
    def test_a_plate_tied_to_the_substrate_gives_no_ratio(self):
        with pytest.raises(mim.InvalidRatio, match="CB\\|VSS"):
            mim.plate_parasitics(extract(f"w{mim.DEFAULT_PLATE_UM}_{mim.CONTROL}"))

    def test_the_same_report_untied_does(self):
        assert mim.plate_parasitics(extract(f"w{mim.DEFAULT_PLATE_UM}_bare"))["cp_ratio"] > 0

    @pytest.mark.parametrize("damage", [
        lambda r: r.update(devices=[]),
        lambda r: r["devices"][0].update(nets={"a": "CB", "b": "CB"}),
        lambda r: r["parasitics"].update(nets=[]),
    ])
    def test_an_unseparated_extraction_is_refused(self, damage):
        report = extract("w50_bare")
        damage(report)
        with pytest.raises(mim.InvalidRatio):
            mim.plate_parasitics(report)


class TestOneRatio:
    def test_equals_the_value_in_the_cited_record(self):
        cited = json.loads(charge_pump.MIM_PARASITICS.read_text())["record"]
        assert ROOT / cited == LATEST / "record.json"
        default = json.loads((ROOT / cited).read_text())["analysis"]["default"]
        assert charge_pump.mim_cp_ratio() == default["cp_ratio"]
        assert default["plate_um"] == mim.DEFAULT_PLATE_UM

    @pytest.mark.parametrize("slug", [charge_pump.SMOKE_SLUG, charge_pump.SMOKE_FAULT_SLUG])
    def test_reaches_both_smoke_decks_from_that_file(self, slug):
        tb = load(ROOT / "sim" / slug)
        assert "cp_ratio" not in tb.params
        charge_pump.soa_testbench(tb)
        assert tb.params["cp_ratio"] == charge_pump.mim_cp_ratio()
        assert f"mwim={mim.DEFAULT_PLATE_UM}" in tb.captured_netlist().decode()

    def test_a_second_copy_in_a_deck_is_refused(self):
        tb = load(ROOT / "sim" / charge_pump.SMOKE_SLUG)
        tb.params["cp_ratio"] = 0.05
        with pytest.raises(ValueError, match="do not set it in the deck"):
            charge_pump.bind_mim_parasitics(tb)
