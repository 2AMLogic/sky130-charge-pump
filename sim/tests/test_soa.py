"""The transient SOA checker: inventory, node pairs, measurements and scoring.

``harness.soa`` enforces CLAUDE.md's voltage-domain rule on a simulated
transient. Every extractor is proven on inputs with analytically known
answers, and every planted fault is proven rejected:

| Planted fault                                      | Rejected by                         |
|----------------------------------------------------|-------------------------------------|
| gate 6.0 V above source or drain (bound 5.5 V)     | ``vgs`` / ``vgd``                   |
| drain 11.0 V above source (bound 10.5 V)           | ``vds``                             |
| NMOS drain 0.45 V below its p-substrate body       | ``vbd_forward``                     |
| PMOS source 0.45 V above its n-well body           | ``vbs_forward``                     |
| PMOS n-well 1.0 V below the substrate              | ``well_forward``                    |
| a 1.8 V ``nfet_01v8`` anywhere in the pumped path  | ``device_family``                   |
| a well-bias diode reverse-biased past its rating   | ``vr``                              |
| a junction forward-biased on the diode             | ``vf_forward``                      |
| a missing or non-finite node-pair extremum         | :class:`soa.SoaError`               |
| a relaxed limit (6 V gate, 11 V drain)             | :class:`soa.SoaError` in ``Limits`` |

Each boundary is also shown to pass *at* the bound (5.5 V, 10.5 V, 0.3 V), and
a reverse-biased junction reads negative, so the checker neither flags a
legal transient nor passes an illegal one.
"""

import math

import pytest

from harness import soa

NFET, PFET = soa.NMOS_5V, soa.PMOS_5V
THIN = "sky130_fd_pr__nfet_01v8"
MIM = "sky130_fd_pr__cap_mim_m3_1"
DIODE = "sky130_fd_pr__diode_pw2nd_05v5"

#: Every family through one hierarchy level, in the mixed case a netlist may use.
DECK = """* one hierarchy level and every classified family
.SUBCKT n5 d g s b params: w=1 l=0.5
XM d g s b sky130_fd_pr__nfet_g5v0d10v5 w={w} l={l}
.ends
.subckt p5 d g s b
xm d g s b sky130_fd_pr__pfet_g5v0d10v5 w=2 l=0.5
.ends
.subckt switch out en vss vdd
xsw out en vss vdd p5
.ends
xtop a en vss vout switch
xn1 a en vin 0 sky130_fd_pr__nfet_g5v0d10v5 w=10 l=0.5
xc a 0 sky130_fd_pr__cap_mim_m3_1 w=5 l=5
xd a vss sky130_fd_pr__diode_pw2nd_05v5 area=1 perim=1
xr a b vss sky130_fd_pr__res_high_po w=2 l=6
"""

ONE_NFET = f"xn d g s 0 {NFET} w=1 l=0.5\n"
ONE_PFET = f"xp d g s b {PFET} w=1 l=0.5\n"


def pairs_of(*texts, substrate="0"):
    inventory = soa.inventory(*texts)
    return inventory, soa.TerminalPairs.of(inventory, substrate)


def spans(pairs, **over):
    """Extrema for ``pairs`` with every pair at zero except the named
    ``x__y=(min, max)`` overrides, each the range of ``V(x) - V(y)`` over the
    transient, flipped onto the canonical pair key when ``y`` sorts first."""
    extrema = {pair: (0.0, 0.0) for pair in pairs.pairs}
    for key, value in over.items():
        a, b = key.split("__")
        canonical = soa.pair_key(a, b)
        extrema[canonical] = tuple(value) if canonical == (a, b) else (-value[1], -value[0])
    return extrema


def same_extrema(actual, expected):
    assert set(actual) == set(expected)
    for pair, span in expected.items():
        assert actual[pair] == pytest.approx(span), pair


def metrics(report, device):
    return report.peaks[device]


def flagged(report):
    return {(v.device, v.metric) for v in report.violations}


class TestInventory:
    def test_resolves_nested_terminals_and_classifies_every_family(self):
        inventory = soa.inventory(DECK)
        assert set(inventory.mos) == {"xtop.xsw.xm", "xn1"}
        assert inventory.mos["xtop.xsw.xm"] == soa.Device(
            "xtop.xsw.xm", PFET, ("a", "en", "vss", "vout"))
        assert inventory.mos["xn1"].nets == ("a", "en", "vin", "0")
        assert inventory.capacitors["xc"].nets == ("a", "0")
        assert inventory.diodes["xd"].nets == ("a", "vss")
        assert inventory.resistors["xr"].nets == ("a", "b", "vss")
        assert inventory.mos["xtop.xsw.xm"].model == PFET
        assert set(inventory.all) == {"xtop.xsw.xm", "xn1", "xc", "xd", "xr"}

    @pytest.mark.parametrize("defaults", ["w=1", "params: w=1", "w = 1"])
    def test_parameterized_subcircuit_preserves_global_and_local_nets(self, defaults):
        deck = (f".subckt cell d g {defaults}\n"
                f"xm d g local pumprail {NFET} w={{w}}\n.ends\n"
                ".subckt wrap out\nxcell out pumprail cell w = 2\n.ends\n"
                "x1 a wrap\n.global PUMPRAIL\n")
        device = soa.inventory(deck).mos["x1.xcell.xm"]
        assert device.nets == ("a", "pumprail", "x1.xcell.local", "pumprail")

    def test_reads_fragments_in_order_and_stops_at_the_control_block(self):
        body = f".subckt n6 d g s b\nxm d g s b {NFET}\n.ends\n"
        inventory = soa.inventory(body + "x1 a b c 0 n6\n.control\nxghost a b c 0 n6\n", f"x2 e f g 0 {NFET}\n")
        assert set(inventory.mos) == {"x1.xm", "x2"}

    def test_joins_continuation_lines_and_ignores_ideal_elements(self):
        deck = (f"x1 a\n+ b c\n+ 0 {NFET}\n"
                "r1 a b 1k\nc1 a 0 1p\nl1 a b 1n\nv1 a 0 1\ni1 a 0 1m\nb1 a 0 v=1\ne1 a 0 b 0 1\n"
                ".param w=1\n.model foo d\n.option scale=1u\n* xcomment a b c 0 " + NFET + "\n")
        inventory = soa.inventory(deck)
        assert set(inventory.mos) == {"x1"} and inventory.mos["x1"].nets == ("a", "b", "c", "0")

    @pytest.mark.parametrize("prefix", ["sky130_fd_pr__nfet_01v8", "sky130_fd_pr__pfet_01v8_lvt",
                                        "sky130_fd_pr__nfet_g5v0d16v0", "sky130_fd_pr__esd_pfet_g5v0d10v5"])
    def test_every_other_fet_flavour_is_a_mos_to_be_judged(self, prefix):
        inventory = soa.inventory(f"x1 d g s 0 {prefix}\n")
        assert set(inventory.mos) == {"x1"}

    def test_conditional_stimulus_leaves_fixed_wiring_available(self):
        stimulus = ".if (1)\nVg g 0 6\n.else\nVg g 0 0\n.endif\n"
        assert soa.inventory(stimulus + ONE_NFET).mos["xn"].nets == ("d", "g", "s", "0")

    def test_duplicate_device_in_a_subcircuit_cannot_hide_its_first_wiring(self):
        with pytest.raises(soa.SoaError, match="duplicate instance 'xsw'"):
            soa.inventory(f".subckt cell gate\nxsw 0 gate 0 0 {NFET}\n"
                          f"XSW 0 0 0 0 {NFET}\n.ends\nx1 g cell")

    def test_refuses_a_subcircuit_defined_twice(self):
        body = ".subckt n6 d g s b\n.ends\n"
        with pytest.raises(soa.SoaError, match="duplicate subcircuit 'n6'"):
            soa.inventory(body, body)

    def test_refuses_a_call_with_the_wrong_port_count(self):
        two = ".subckt two a b\n.ends\n"
        assert soa.inventory(two, "x1 p q two\n").all == {}
        with pytest.raises(soa.SoaError, match="port-count mismatch on 'x1': 3 net\\(s\\) for the 2 port"):
            soa.inventory(two, "x1 p q r two\n")

    def test_refuses_an_unclassifiable_device(self):
        for model in ("sky130_fd_pr__model__parasitic__diode_pw2dn", "sky130_fd_sc_hd__inv_1",
                      "sky130_fd_pr__photodiode", "nfet", "res_high"):
            with pytest.raises(soa.SoaError, match="unclassified device") as caught:
                soa.inventory(f"x1 a b c d {model}\n")
            assert model in str(caught.value)

    def test_refuses_a_raw_semiconductor_card(self):
        for card in ("m1 d g s 0 nmos.1 l=0.5 w=1", "q1 c b e 0 pnp", "d1 a c diode"):
            with pytest.raises(soa.SoaError, match="raw [MDQ] card .*: it names no sky130_fd_pr device"):
                soa.inventory(card + "\n")

    def test_refuses_a_wrong_terminal_count(self):
        with pytest.raises(soa.SoaError, match="'x1': 3 net\\(s\\) on a mos"):
            soa.inventory(f"x1 d g s {NFET}\n")
        with pytest.raises(soa.SoaError, match="'xc': 3 net\\(s\\) on a capacitor"):
            soa.inventory(f"xc a b 0 {MIM}\n")

    def test_refuses_a_diode_without_a_voltage_rating(self):
        with pytest.raises(soa.SoaError, match="names no voltage rating"):
            soa.inventory("xd a c sky130_fd_pr__diode_pw2nd\n")
        assert soa.diode_rating_v("sky130_fd_pr__diode_pd2nw_11v0") == 11.0
        assert soa.diode_rating_v("sky130_fd_pr__diode_pw2nd_05v5_lvt") == 5.5

    def test_classify_and_polarity(self):
        assert soa.classify(MIM) == "capacitor" and soa.classify("sky130_fd_pr__cap_mim_m4_1") == "capacitor"
        assert soa.classify("sky130_fd_pr__res_xhigh_po") == "resistor"
        assert soa.classify(DIODE) == "diode" and soa.classify(NFET) == "mos"
        assert soa.classify("sky130_fd_sc_hd__nand2_1") is None
        assert soa.polarity(NFET) == "nmos" and soa.polarity(PFET) == "pmos"
        with pytest.raises(soa.SoaError):
            soa.polarity(MIM)


class TestTerminalPairs:
    def test_pairs_follow_the_devices_and_drop_a_node_against_itself(self):
        _, pairs = pairs_of(f"{ONE_NFET}{ONE_PFET}")
        assert pairs.pairs == (("0", "b"), ("0", "d"), ("0", "s"), ("b", "d"), ("b", "s"),
                               ("d", "g"), ("d", "s"), ("g", "s"))
        _, tied = pairs_of(f"xp d g vdd vdd {PFET}\n")
        assert ("vdd", "vdd") not in tied.pairs and ("0", "vdd") in tied.pairs

    def test_a_pmos_well_is_checked_against_the_substrate_the_caller_names(self):
        _, pairs = pairs_of(f"xp d g s b {PFET}\n", substrate="vsubs")
        assert ("b", "vsubs") in pairs.pairs and ("0", "b") not in pairs.pairs
        _, nmos = pairs_of(ONE_NFET, substrate="vsubs")
        assert ("0", "vsubs") not in nmos.pairs  # an NMOS has no well junction to the substrate

    def test_measures_name_each_pair_and_print_its_signed_extrema(self):
        _, pairs = pairs_of(f"xn a b 0 0 {NFET}\nxc a 0 {MIM}\n")
        measures = pairs.measures
        assert list(measures) == ["soa_p0_min", "soa_p0_max", "soa_p1_min", "soa_p1_max", "soa_p2_min", "soa_p2_max"]
        assert measures == {
            "soa_p0_min": "vecmin(0 - v(a))", "soa_p0_max": "vecmax(0 - v(a))",
            "soa_p1_min": "vecmin(0 - v(b))", "soa_p1_max": "vecmax(0 - v(b))",
            "soa_p2_min": "vecmin(v(a) - v(b))", "soa_p2_max": "vecmax(v(a) - v(b))",
        }
        assert all(name.replace("_", "").isalnum() and name == name.lower() for name in measures)

    def test_extrema_read_back_from_printed_measurements(self):
        _, pairs = pairs_of(f"xn a b 0 0 {NFET}\n")
        extrema = pairs.extrema({"soa_p0_min": -0.2, "soa_p0_max": 3.3, "soa_p1_min": 2.0, "soa_p1_max": 3.3,
                                 "soa_p2_min": -3.5, "soa_p2_max": 1.3, "vout_max": 5.0})
        assert extrema == {("0", "a"): (-0.2, 3.3), ("0", "b"): (2.0, 3.3), ("a", "b"): (-3.5, 1.3)}

    def test_measurements_round_trip_through_the_runners_parser(self):
        from harness.runner import parse_measurements

        _, pairs = pairs_of(f"xn a b 0 0 {NFET}\n")
        lines = [f"m_{name} = {value:.10e}" for name, value in zip(pairs.measures, (-0.2, 3.3, 2.0, 3.3, -3.5, 1.3))]
        extrema = pairs.extrema(parse_measurements("\n".join(lines)))
        assert extrema[("a", "b")] == (-3.5, 1.3)

    def test_missing_or_malformed_extrema_are_refused(self):
        _, pairs = pairs_of(f"xn a b 0 0 {NFET}\n")
        good = {"soa_p0_min": 0.0, "soa_p0_max": 0.0, "soa_p1_min": 0.0, "soa_p1_max": 0.0,
                "soa_p2_min": 0.0, "soa_p2_max": 0.0}
        missing = dict(good)
        del missing["soa_p2_max"]
        with pytest.raises(soa.SoaError, match="did not report soa_p2_max for the node pair \\('a', 'b'\\)"):
            pairs.extrema(missing)
        for lo, hi in ((1.0, 0.0), (math.nan, 0.0), (0.0, math.inf), (True, 0.0), ("0", 1.0)):
            bad = {**good, "soa_p2_min": lo, "soa_p2_max": hi}
            with pytest.raises(soa.SoaError, match="node pair \\('a', 'b'\\)"):
                pairs.extrema(bad)

    def test_extrema_from_traces(self):
        _, pairs = pairs_of(f"xn a b 0 0 {NFET}\n")
        traces = {"a": [0.0, 3.3, -0.25, 1.0], "b": [2.7, 6.0, 2.7, 2.7]}
        extrema = pairs.extrema_from_traces(traces)
        same_extrema(extrema, {("0", "a"): (-3.3, 0.25), ("0", "b"): (-6.0, -2.7), ("a", "b"): (-2.95, -1.7)})
        assert pairs.extrema_from_traces({"a": [1, 2], "b": [3, 4]})[("a", "b")] == (-2.0, -2.0)

    def test_traces_are_held_to_the_input_contract(self):
        _, pairs = pairs_of(f"xn a b 0 0 {NFET}\n")
        with pytest.raises(soa.SoaError, match="no voltage trace for node 'b'"):
            pairs.extrema_from_traces({"a": [0.0]})
        with pytest.raises(soa.SoaError, match="differ in length"):
            pairs.extrema_from_traces({"a": [0.0, 1.0], "b": [0.0]})
        for bad in ([0.0, math.nan], [0.0, math.inf], [0.0, True], []):
            with pytest.raises(soa.SoaError, match="trace 'b'"):
                pairs.extrema_from_traces({"a": [0.0, 1.0], "b": bad})


class TestScoreNmos:
    @pytest.fixture
    def deck(self):
        return pairs_of(ONE_NFET)[1]

    def test_a_legal_transient_passes_and_reports_peaks(self, deck):
        report = soa.score(deck.inventory, spans(deck, g__d=(-3.3, 0.0), g__s=(0.0, 3.3), d__s=(-3.3, 2.7),
                                                  **{"0__d": (-2.7, 0.16), "0__s": (-3.3, 0.0)}))
        assert report.ok and report.violations == ()
        assert metrics(report, "xn") == {"vgs": 3.3, "vgd": 3.3, "vds": 3.3, "vbs_forward": 0.0, "vbd_forward": 0.16,
                                         "vbs_reverse": 3.3, "vbd_reverse": 2.7}

    @pytest.mark.parametrize("over, metric", [
        ({"g__s": (0.0, 6.0)}, "vgs"), ({"g__s": (-6.0, 0.0)}, "vgs"),
        ({"g__d": (0.0, 6.0)}, "vgd"), ({"g__d": (-6.0, 0.0)}, "vgd"),
        ({"d__s": (0.0, 11.0)}, "vds"), ({"d__s": (-11.0, 0.0)}, "vds"),
    ])
    def test_overvoltage_is_flagged_with_its_bound(self, deck, over, metric):
        report = soa.score(deck.inventory, spans(deck, **over))
        (violation,) = report.violations
        assert (violation.device, violation.model, violation.metric) == ("xn", NFET, metric)
        assert violation.value_v == (11.0 if metric == "vds" else 6.0)
        assert violation.limit_v == (10.5 if metric == "vds" else 5.5)
        assert "exceeds" in violation.detail and report.ok is False

    @pytest.mark.parametrize("over", [{"g__s": (-5.5, 5.5)}, {"g__d": (0.0, 5.5)}, {"d__s": (0.0, 10.5)}])
    def test_at_the_bound_passes(self, deck, over):
        assert soa.score(deck.inventory, spans(deck, **over)).ok

    def test_body_junction_forward_bias_is_the_body_above_the_diffusion(self, deck):
        biased = soa.score(deck.inventory, spans(deck, **{"0__d": (0.0, 0.45)}))
        (violation,) = biased.violations
        assert (violation.device, violation.metric, violation.value_v, violation.limit_v) == ("xn", "vbd_forward", 0.45, 0.3)
        assert metrics(biased, "xn")["vbd_forward"] == 0.45
        at_bound = soa.score(deck.inventory, spans(deck, **{"0__d": (0.0, 0.3)}))
        assert at_bound.ok and metrics(at_bound, "xn")["vbd_forward"] == 0.3
        reverse = soa.score(deck.inventory, spans(deck, **{"0__d": (-5.0, -5.0)}))
        assert reverse.ok and metrics(reverse, "xn")["vbd_forward"] == -5.0

    @pytest.mark.parametrize("over,metric", [({"0__d": (-5.6, 0.0)}, "vbd_reverse"),
                                             ({"0__s": (-5.6, 0.0)}, "vbs_reverse")])
    def test_body_junction_reverse_bias_past_model_validity_is_flagged(self, deck, over, metric):
        report = soa.score(deck.inventory, spans(deck, **over))
        assert flagged(report) == {("xn", metric)} and metrics(report, "xn")[metric] == 5.6

    def test_body_junction_reverse_bound_is_inclusive_and_cannot_be_relaxed(self, deck):
        assert soa.score(deck.inventory, spans(deck, **{"0__d": (-5.5, 0.0)})).ok
        with pytest.raises(soa.SoaError):
            soa.Limits(junction_reverse_v=5.6)

    def test_a_source_above_the_body_is_not_a_forward_bias_for_an_nmos(self, deck):
        report = soa.score(deck.inventory, spans(deck, **{"0__s": (-3.3, -3.3)}))
        assert report.ok and metrics(report, "xn")["vbs_forward"] == -3.3


class TestScorePmos:
    @pytest.fixture
    def deck(self):
        return pairs_of(ONE_PFET)[1]

    def test_a_legal_transient_passes(self, deck):
        report = soa.score(deck.inventory, spans(deck, s__b=(0.0, 0.0), d__s=(-1.3, 1.3), g__s=(-3.3, 0.0),
                                                  **{"0__b": (-5.8, -5.2)}))
        assert report.ok
        assert metrics(report, "xp") == {"vgs": 3.3, "vgd": 0.0, "vds": 1.3, "vbs_forward": 0.0,
                                         "vbd_forward": 0.0, "well_forward": -5.2,
                                         "vbs_reverse": 0.0, "vbd_reverse": 0.0}

    @pytest.mark.parametrize("over, metric, value", [
        ({"s__b": (0.0, 0.45)}, "vbs_forward", 0.45),
        ({"d__b": (0.0, 0.45)}, "vbd_forward", 0.45),
        ({"0__b": (-5.0, 1.0)}, "well_forward", 1.0),
    ])
    def test_every_pmos_junction_forward_bias_is_flagged(self, deck, over, metric, value):
        report = soa.score(deck.inventory, spans(deck, **over))
        assert flagged(report) == {("xp", metric)}
        assert metrics(report, "xp")[metric] == value and report.violations[0].limit_v == 0.3

    def test_well_junctions_at_the_bound_pass_and_reverse_reads_negative(self, deck):
        at_bound = soa.score(deck.inventory, spans(deck, s__b=(0.0, 0.3), d__b=(0.0, 0.3), **{"0__b": (-5.0, 0.3)}))
        assert at_bound.ok
        reverse = soa.score(deck.inventory, spans(deck, s__b=(-2.0, -2.0), **{"0__b": (-6.0, -6.0)}))
        assert reverse.ok and metrics(reverse, "xp")["vbs_forward"] == -2.0
        assert metrics(reverse, "xp")["well_forward"] == -6.0

    def test_the_well_is_judged_against_the_substrate_the_caller_names(self):
        _, pairs = pairs_of(ONE_PFET, substrate="vsubs")
        extrema = {pair: (0.0, 0.0) for pair in pairs.pairs}
        extrema[("b", "vsubs")] = (-1.0, 0.0)
        measurements = {}
        for i, pair in enumerate(pairs.pairs):
            measurements[f"soa_p{i}_min"], measurements[f"soa_p{i}_max"] = extrema[pair]
        report = pairs.score_measurements(measurements)
        assert flagged(report) == {("xp", "well_forward")} and metrics(report, "xp")["well_forward"] == 1.0


class TestScoreFamilies:
    def test_a_thin_oxide_device_is_a_violation_by_name_whatever_its_terminals_read(self):
        deck = pairs_of(f"xn d g s 0 {THIN}\n")[1]
        report = soa.score(deck.inventory, spans(deck, g__s=(0.0, 6.0)))
        (violation,) = report.violations
        assert (violation.device, violation.model, violation.metric) == ("xn", THIN, "device_family")
        assert violation.value_v is None and violation.limit_v is None
        assert "thin-oxide" in violation.detail and NFET in violation.detail and PFET in violation.detail
        assert metrics(report, "xn")["vgs"] == 6.0

    def test_allowed_mos_can_only_narrow_the_thick_oxide_set(self):
        deck = pairs_of(ONE_PFET)[1]
        report = soa.score(deck.inventory, spans(deck), soa.Limits(allowed_mos=(NFET,)))
        assert flagged(report) == {("xp", "device_family")}
        for bad in ((), (MIM,), (NFET, "nfet"), (THIN,), soa.THICK_OXIDE_MOS + (THIN,)):
            with pytest.raises(soa.SoaError, match="allowed_mos"):
                soa.Limits(allowed_mos=bad)

    def test_a_well_bias_diode_is_rated_by_its_name(self):
        deck = pairs_of(f"xd a c {DIODE}\n")[1]
        assert soa.score(deck.inventory, spans(deck, c__a=(0.0, 5.5))).ok
        reverse = soa.score(deck.inventory, spans(deck, c__a=(5.6, 5.6)))
        assert flagged(reverse) == {("xd", "vr")} and reverse.violations[0].limit_v == 5.5
        assert metrics(reverse, "xd") == {"vr": 5.6, "vf_forward": -5.6}
        forward = soa.score(deck.inventory, spans(deck, a__c=(0.31, 0.31)))
        assert flagged(forward) == {("xd", "vf_forward")} and metrics(forward, "xd") == {"vr": -0.31, "vf_forward": 0.31}
        eleven = pairs_of("xd a c sky130_fd_pr__diode_pw2nd_11v0\n")[1]
        assert soa.score(eleven.inventory, spans(eleven, c__a=(0.0, 11.0))).ok

    def test_a_mim_plate_voltage_is_reported_and_scored_only_against_a_supplied_limit(self):
        deck = pairs_of(f"xc t b {MIM}\n")[1]
        report = soa.score(deck.inventory, spans(deck, t__b=(-3.3, 3.3)))
        assert report.ok and metrics(report, "xc") == {"plate": 3.3}
        limited = soa.score(deck.inventory, spans(deck, t__b=(-3.3, 3.3)), soa.Limits(mim_plate_v=3.0))
        assert flagged(limited) == {("xc", "plate")} and limited.violations[0].value_v == 3.3

    def test_a_resistor_has_no_terminal_metric(self):
        deck = pairs_of("xr a b 0 sky130_fd_pr__res_high_po\n")[1]
        report = soa.score(deck.inventory, {})
        assert report.ok and report.peaks == {} and deck.pairs == ()


class TestLimits:
    @pytest.mark.parametrize("overrides", [
        {"gate_oxide_v": 5.6}, {"drain_v": 10.6}, {"gate_oxide_v": math.inf}, {"gate_oxide_v": 0},
        {"gate_oxide_v": -1.0}, {"gate_oxide_v": True}, {"drain_v": math.nan}, {"junction_forward_v": 0},
        {"mim_plate_v": -1.0}, {"mim_plate_v": math.inf}, {"gate_oxide_v": "5.5"},
    ])
    def test_relaxation_and_non_numbers_are_refused(self, overrides):
        with pytest.raises(soa.SoaError):
            soa.Limits(**overrides)

    def test_tightening_is_allowed(self):
        limits = soa.Limits(gate_oxide_v=5.0, drain_v=10.0, junction_forward_v=0.2, mim_plate_v=5.0)
        assert (limits.gate_oxide_v, limits.drain_v, limits.junction_forward_v, limits.mim_plate_v) == (5.0, 10.0, 0.2, 5.0)
        deck = pairs_of(ONE_NFET)[1]
        assert soa.score(deck.inventory, spans(deck, g__s=(0.0, 5.2))).ok
        assert flagged(soa.score(deck.inventory, spans(deck, g__s=(0.0, 5.2)), limits)) == {("xn", "vgs")}

    def test_defaults_are_the_claude_md_bounds(self):
        assert (soa.GATE_OXIDE_MAX_V, soa.DRAIN_MAX_V) == (5.5, 10.5)
        assert soa.Limits().gate_oxide_v == 5.5 and soa.Limits().drain_v == 10.5
        assert soa.Limits().allowed_mos == (NFET, PFET) and soa.Limits().mim_plate_v is None


class TestReport:
    def test_dict_and_text(self):
        deck = pairs_of(f"{ONE_NFET}xn2 e f g 0 {NFET}\n")[1]
        report = soa.score(deck.inventory, spans(deck, g__s=(0.0, 6.0)))
        as_dict = report.as_dict()
        assert as_dict["ok"] is False and len(as_dict["violations"]) == 1
        assert as_dict["violations"][0] == {
            "device": "xn", "model": NFET, "metric": "vgs", "value_v": 6.0, "limit_v": 5.5,
            "detail": "6.000 V exceeds the 5.5 V bound"}
        assert set(as_dict["peaks"]) == {"xn", "xn2"}
        text = report.format()
        assert text.startswith("SOA: FAIL (1 violation(s))")
        assert "xn: vgs=6.000  vgd=0.000  vds=0.000  vbs_forward=0.000  vbd_forward=0.000" in text
        assert f"VIOLATION xn ({NFET}) vgs: 6.000 V exceeds the 5.5 V bound" in text
        assert soa.score(deck.inventory, spans(deck)).format().startswith("SOA: PASS (0 violation(s))")

    def test_every_device_is_accounted_exactly_once(self):
        inventory = soa.inventory(DECK)
        pairs = soa.TerminalPairs.of(inventory)
        report = soa.score(inventory, {pair: (0.0, 0.0) for pair in pairs.pairs})
        assert set(report.peaks) == {"xtop.xsw.xm", "xn1", "xc", "xd"} and report.ok
