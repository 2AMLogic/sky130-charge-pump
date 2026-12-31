"""Signed body-junction measurements on the project’s pinned SKY130 models."""
from __future__ import annotations

from dataclasses import dataclass

from harness import soa


@dataclass(frozen=True)
class Junction:
    device: str
    metric: str
    anode: str
    cathode: str
    branch: str | None


def junctions(inventory: soa.Inventory) -> list[Junction]:
    result = []
    for dev in inventory.mos.values():
        drain, _, source, body = dev.nets
        # The pinned BSIM4 subcircuit has a single M card named M<model>.
        fet = f"@m.{dev.name}.m{dev.model}"
        for key, pair in soa.junction_pairs(dev, "0").items():
            if key == "well_forward":
                # These four-terminal FET models expose no n-well to substrate
                # current. A bulk-terminal ammeter also includes both diffusions.
                result.append(Junction(dev.name, key, "0", body, None))
                continue
            terminal, current = (source, "ibs") if key == "vbs_forward" else (drain, "ibd")
            a, c = pair or (terminal, terminal)
            result.append(Junction(dev.name, key, a, c, f"{fet}[{current}]"))
    for dev in inventory.diodes.values():
        a, c = dev.nets
        result.append(Junction(dev.name, "vf_forward", a, c, f"@d.{dev.name}.d{dev.model}[id]"))
    return result


def instrument(inventory: soa.Inventory):
    """Measure the first sampled signed maximum and its simultaneous current.

    Return .save cards, manifest expressions and strict voltage limits. Each
    expression is self-contained so evaluation order on a batch worker cannot
    change the result.
    """
    measures = {}
    checks = {}
    saves = set()
    for j in junctions(inventory):
        key = j.device.replace(".", "_") + "_" + j.metric
        if key in measures:
            raise ValueError(f"duplicate measurement key {key}")
        if j.anode == j.cathode:
            peak, index = "0", "0"
        else:
            delta = f"({soa.voltage(j.anode)} - {soa.voltage(j.cathode)})"
            peak = f"vecmax({delta})"
            # Match the first extreme, including a peak on an idle plateau.
            index = f"vecmin(vector(length(time)) + length(time)*({delta} ne {peak}))"
        measures[key] = peak
        checks[key] = {"max": 0, "description": f"SOA.2, V({j.anode}) - V({j.cathode})"}
        measures[key + "_at_s"] = f"time[{index}]"
        if j.branch is not None:
            measures[key + "_current_a"] = f"{j.branch}[{index}]"
            saves.add(j.branch)
    return [f".save {s}" for s in sorted(saves)], measures, checks
