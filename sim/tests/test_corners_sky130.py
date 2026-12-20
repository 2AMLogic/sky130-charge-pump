"""The sky130 corner wiring: which ``.lib`` sections a corner names.

The combined sky130 library has one *combined* section per corner (MOS, poly
resistor and MIM capacitor skews together), so a :class:`corners.Corner` keeps
a single section and the R/C-skewed sections are registered by name. These
tests pin that wiring against a synthetic library that declares exactly the
sections the pinned library declares -- including the ``sf_lh`` the library's
header advertises but never defines -- and, when the PDK is installed,
against the real file.
"""

from pathlib import Path

import pytest

from harness import charge_pump, corners
from harness.corners import CornerSelectionError
from harness.pdk import PdkNotFound, find_pdk

MOS = ("tt", "ff", "ss", "fs", "sf")
RC = ("ll", "hh", "hl", "lh")
#: The ``.lib`` sections libs.tech/combined/sky130.lib.spice declares at the
#: pinned revision (open_pdks f6eeac7dad, checked 2026-12-20). The header
#: comment also promises ``sf_lh``; the file has no such section.
DECLARED = (
    *MOS, *RC,
    "ss_ll", "ss_hl", "ss_lh", "ss_hh",
    "sf_ll", "sf_hl", "sf_hh",
    "fs_ll", "fs_hl", "fs_lh", "fs_hh",
    "ff_ll", "ff_hl", "ff_lh", "ff_hh",
    "tt_mm", "sf_mm", "ff_mm", "ss_mm", "fs_mm", "ll_mm", "hh_mm", "hl_mm", "lh_mm", "mc",
)


def library(sections=DECLARED) -> str:
    return "\n".join(
        f"* section {name}\n.lib {name}\n.param MC_MM_SWITCH=0\n.include continuous/models_fet.spice\n.endl {name}\n"
        for name in sections
    )


class TestFiveProcessCorners:
    def test_are_the_five_sky130_sections_at_nominal_rc(self):
        assert corners.FAMILIES == ("mos",)
        assert tuple(corners.CORNERS[c].sections for c in MOS) == tuple((c,) for c in MOS)
        assert corners.CORNER_SETS["mos"] == MOS and corners.DEFAULT_CORNER_SET == "mos"
        assert charge_pump.PROCESS_CORNERS == MOS

    def test_default_axes_are_the_spec_corners(self):
        assert corners.DEFAULT_TEMPERATURES_C == (-40.0, 27.0, 125.0)
        assert corners.supply_points(corners.DEFAULT_NOMINAL_SUPPLY_V, corners.DEFAULT_SUPPLY_TOLERANCE) == [2.97, 3.3, 3.63]

    def test_every_registered_corner_is_one_combined_section_of_its_own_name(self):
        for name, corner in corners.CORNERS.items():
            assert corner.name == name and corner.sections == (name,)
            assert len(corner.sections) == len(corners.FAMILIES)


class TestRcSkewedCorners:
    def test_the_rc_axis_is_registered_by_its_combined_name(self):
        assert corners.SKY130_RC_SKEWS == (
            ("ll", "low resistance", "low capacitance"), ("hh", "high resistance", "high capacitance"),
            ("hl", "high resistance", "low capacitance"), ("lh", "low resistance", "high capacitance"))
        assert corners.sky130_rc_sections("ss") == ("ss_ll", "ss_hh", "ss_hl", "ss_lh")
        assert corners.sky130_rc_sections("tt") == RC
        assert corners.sky130_rc_sections("sf") == ("sf_ll", "sf_hh", "sf_hl")
        assert corners.CORNERS["ss_hh"].description == "slow NMOS / slow PMOS, high resistance, high capacitance"
        assert corners.CORNERS["ll"].description == "typical NMOS / typical PMOS, low resistance, low capacitance"

    def test_the_section_the_library_omits_is_not_registered(self):
        assert corners.SKY130_RC_UNDECLARED == ("sf_lh",)
        assert "sf_lh" not in corners.CORNERS
        with pytest.raises(CornerSelectionError, match="unknown corner 'sf_lh'"):
            corners.resolve_corners(["sf_lh"])

    def test_mos_rc_is_the_cross_product_less_that_section(self):
        expected = ("tt", "ll", "hh", "hl", "lh",
                    "ff", "ff_ll", "ff_hh", "ff_hl", "ff_lh",
                    "ss", "ss_ll", "ss_hh", "ss_hl", "ss_lh",
                    "fs", "fs_ll", "fs_hh", "fs_hl", "fs_lh",
                    "sf", "sf_ll", "sf_hh", "sf_hl")
        assert corners.CORNER_SETS["mos_rc"] == expected and len(expected) == 24
        assert set(corners.CORNERS) == set(expected)
        assert len(corners.resolve_corners(["mos_rc"])) == 24

    def test_sabotage_forces_a_skewed_corner_back_to_typical_everything(self):
        (corner,) = corners.sabotage(corners.resolve_corners(["ss_hh"]))
        assert corner.sections == ("tt",) and corner.name == "ss_hh" and corner.description.startswith("SABOTAGED")


class TestSectionCheck:
    def test_reads_the_section_form_only(self):
        text = library(("tt", "ss_hh")) + '\n.lib "continuous/models.spice" ff\n.LIB hl\n.endl hl\n'
        assert charge_pump.lib_sections(text) == {"tt", "ss_hh", "hl"}

    def test_names_the_missing_sections_in_the_order_asked(self):
        assert charge_pump.missing_corner_sections(library(), list(corners.CORNERS)) == []
        assert charge_pump.missing_corner_sections(library(), ["ss_hh", "sf_lh", "tt", "nope"]) == ["sf_lh", "nope"]
        assert charge_pump.missing_corner_sections("", ["tt"]) == ["tt"]

    def test_every_corner_this_block_can_ask_for_is_declared_by_the_pinned_library(self):
        assert set(corners.CORNERS) <= set(DECLARED)
        assert set(corners.SKY130_RC_UNDECLARED).isdisjoint(DECLARED)


def installed_library() -> str | None:
    try:
        pdk = find_pdk()
    except PdkNotFound:
        return None
    path: Path = pdk.model_lib
    return path.read_text() if path.is_file() else None


def test_the_installed_library_declares_every_corner_and_omits_exactly_sf_lh():
    text = installed_library()
    if text is None:
        pytest.skip("the pinned sky130A install is not present")
    declared = charge_pump.lib_sections(text)
    assert set(DECLARED) <= declared
    assert charge_pump.missing_corner_sections(text, list(corners.CORNERS)) == []
    assert "sf_lh" not in declared and "sf_lh" in text  # advertised in the header, never defined
