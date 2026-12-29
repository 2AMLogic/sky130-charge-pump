"""The three feedback-comparator benches must stay one circuit and one check.

The ramp-rate control and the planted-fault control are only controls while
they differ from the clean bench in exactly the thing they name.
"""

import json
from pathlib import Path

SIM = Path(__file__).resolve().parent.parent
CLEAN, SLOW, FAULT = "fb-comparator", "fb-comparator-slow", "fb-comparator-fault"


def _netlist(slug):
    return (SIM / slug / "testbench" / "netlist.spice").read_bytes()


def _manifest(slug):
    return json.loads((SIM / slug / "testbench" / "tb.json").read_text())


def test_controls_share_the_clean_netlist():
    assert _netlist(SLOW) == _netlist(CLEAN)
    assert _netlist(FAULT) == _netlist(CLEAN)


def test_fault_changes_only_the_divider_ratio_parameter():
    clean, fault = _manifest(CLEAN), _manifest(FAULT)
    assert (clean["params"]["kbot"], fault["params"]["kbot"]) == ("1", "1.12")
    assert {**clean["params"], "kbot": None} == {**fault["params"], "kbot": None}
    for key in ("checks", "measure", "analyses", "corners", "temperatures_c"):
        assert fault[key] == clean[key], key


def test_slow_control_keeps_the_limits():
    clean, slow = _manifest(CLEAN), _manifest(SLOW)
    assert slow["checks"] == clean["checks"]
    assert (clean["params"]["tramp"], slow["params"]["tramp"]) == ("300u", "1200u")
