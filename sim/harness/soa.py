"""Transient terminal safe-operating-area (SOA) checker for the pumped path.

BLOCK-SPECIFIC LAYER on the generic core (the ``EXTENSION POINT`` the other
modules' docstrings point at). CLAUDE.md's voltage-domain rule is what this
module enforces on a simulated transient: on every 5 V thick-oxide switch,
peak transient ``|V_GS|`` and ``|V_GD|`` stay at or below 5.5 V and ``|V_DS|``
at or below 10.5 V; no junction forward-biases -- for a PMOS its n-well body
against source, drain and substrate; for an NMOS its p-substrate body against
source and drain; for a well-bias diode its anode against its cathode; and no
1.8 V thin-oxide device sits in the pumped path. Stdlib-only and import-cheap
like the rest of the package.

Three steps, each pure and unit-tested on its own:

:func:`inventory` resolves every PDK device through nested ``.subckt`` calls
to its top-level nets and sorts it by family. :class:`TerminalPairs` derives
the node pairs whose signed extrema over the transient every metric needs,
names the ngspice measurements that report them, and reads the extrema back
from printed measurements or from node traces. :func:`score` turns extrema
into per-device peaks and violations against :class:`Limits`.

Nothing is skipped or defaulted. A pair whose extrema are missing, or are not
two finite numbers with ``min <= max``, is a :class:`ValueError` naming the
pair: a checker that quietly passed a device it could not read would be worse
than no checker. A PDK device the checker cannot rate is a :class:`ValueError`
too, so a new device family forces an explicit decision instead of a silent
pass. A metric with no limit (the MiM plate voltage) is reported, not scored.

Sign conventions
----------------
Every number is a node-pair voltage ``V(a) - V(b)`` and its extrema are taken
over the whole transient. Magnitudes (``vgs``, ``vgd``, ``vds``, a diode's
``vr``, a MiM's ``plate``) are the larger of ``|min|`` and ``|max|``. A
forward bias is the *maximum of a signed difference with the junction's anode
first* -- ``V_B - V_S`` for an NMOS body junction (anode: p-substrate body),
``V_S - V_B`` and ``V_D - V_B`` for a PMOS (anode: p+ source / drain), and
``V_SUBSTRATE - V_B`` for a PMOS n-well against the p-substrate -- so a
reverse-biased junction reports a negative peak and a forward-biased one a
positive peak, whatever the device's polarity.

Deck conventions
----------------
PDK devices are ``X`` cards naming a ``sky130_fd_pr__`` subcircuit; an ``X``
card naming a subcircuit defined in the netlist is walked into. Ideal bench
elements (``R``/``C``/``L``, sources, ``.param``/``.model``) are ignored. A
raw semiconductor card (``M``, ``Q``, ``D``) is refused: it names no PDK
device, so there is nothing here to rate it by. The walk stops at
``.control``, as the harness appends its measurement block after the circuit.
"""

from __future__ import annotations

import math
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from .testbench import _logical_lines, directive_kind

NMOS_5V = "sky130_fd_pr__nfet_g5v0d10v5"
PMOS_5V = "sky130_fd_pr__pfet_g5v0d10v5"

#: The only MOSFETs CLAUDE.md allows in the pumped path: the 5 V-gate /
#: 10.5 V-drain thick-oxide pair. Anything else is a violation by name.
THICK_OXIDE_MOS: tuple[str, ...] = (NMOS_5V, PMOS_5V)

#: CLAUDE.md: peak transient |V_GS|, |V_GD| <= 5.5 V on every switch.
GATE_OXIDE_MAX_V: float = 5.5
#: CLAUDE.md: peak transient |V_DS| <= 10.5 V on every switch.
DRAIN_MAX_V: float = 10.5
#: Harness default pending the spec decision record (issue #1): a junction
#: forward-biased beyond this is a fault.
JUNCTION_FORWARD_MAX_V: float = 0.3
#: Reverse bound of every MOSFET body junction (source- and drain-to-body): the
#: |V_BS| range over which the 5 V models are valid. No gate-oxide bound covers
#: it, because neither terminal pair includes the gate.
BODY_REVERSE_MAX_V: float = 5.5

#: Reverse-voltage rating a ``sky130_fd_pr__diode_*`` model carries in its
#: own name; a diode naming none is refused by :func:`inventory`.
DIODE_RATINGS_V: dict[str, float] = {"05v5": 5.5, "11v0": 11.0}
_DIODE_RATING = re.compile(r"_(05v5|11v0)(?:_|$)")

#: Names the generated measurements are written under (``<prefix><i>_<min|max>``).
MEASURE_PREFIX = "soa_p"

#: Raw semiconductor cards: no sky130_fd_pr device to rate.
_RAW_SEMICONDUCTOR = ("m", "q", "d")

_MOS_PREFIXES = (
    ("sky130_fd_pr__nfet", "nmos"),
    ("sky130_fd_pr__pfet", "pmos"),
    ("sky130_fd_pr__esd_nfet", "nmos"),
    ("sky130_fd_pr__esd_pfet", "pmos"),
)


class SoaError(ValueError):
    """An input the checker refuses: an unclassifiable or unrateable device, a
    malformed limit, or extrema it cannot read. ``str()`` names the device,
    pair or field."""


def classify(model: str) -> str | None:
    """The family a PDK device model belongs to, or ``None`` for anything the
    checker does not know: ``mos``, ``capacitor`` (``cap_mim_*``), ``diode``,
    ``resistor`` (``res_*``)."""
    if model.startswith("sky130_fd_pr__cap_mim_"):
        return "capacitor"
    if model.startswith("sky130_fd_pr__diode_"):
        return "diode"
    if model.startswith("sky130_fd_pr__res_"):
        return "resistor"
    if model.startswith(tuple(prefix for prefix, _ in _MOS_PREFIXES)):
        return "mos"
    return None


def polarity(model: str) -> str:
    """``"nmos"`` or ``"pmos"`` for a MOS model; :class:`SoaError` otherwise."""
    for prefix, kind in _MOS_PREFIXES:
        if model.startswith(prefix):
            return kind
    raise SoaError(f"{model!r} is not a sky130_fd_pr MOSFET")


def diode_rating_v(model: str) -> float:
    """The reverse-voltage rating a diode model names (``_05v5`` -> 5.5 V)."""
    match = _DIODE_RATING.search(model)
    if not match:
        raise SoaError(f"diode {model!r} names no voltage rating (expected _05v5 or _11v0)")
    return DIODE_RATINGS_V[match.group(1)]


@dataclass(frozen=True)
class Device:
    """One PDK device instance resolved to the top level: its hierarchical
    name (``xdut.xmn1``), its model and its nets in terminal order. Ground is
    the literal ``"0"``."""

    name: str
    model: str
    nets: tuple[str, ...]


@dataclass(frozen=True)
class Inventory:
    """Every PDK device of a netlist, by family.

    ``mos`` nets are ``(drain, gate, source, body)``; ``capacitors`` are MiM
    ``(top plate, bottom plate)``; ``diodes`` are ``(anode, cathode)``;
    ``resistors`` are ``(r0, r1, bulk)``.
    """

    mos: dict[str, Device]
    capacitors: dict[str, Device]
    diodes: dict[str, Device]
    resistors: dict[str, Device]

    @property
    def all(self) -> dict[str, Device]:
        return {**self.mos, **self.capacitors, **self.diodes, **self.resistors}


TERMINALS = {
    "mos": ("drain", "gate", "source", "body"),
    "capacitor": ("top_plate", "bottom_plate"),
    "diode": ("anode", "cathode"),
    "resistor": ("r0", "r1", "bulk"),
}


def inventory(*texts: str) -> Inventory:
    """Resolve every PDK device instance in ``texts`` (netlist fragments read
    in order as one deck) to its top-level nets.

    Only ``X`` cards are walked: ``x`` instances naming a subcircuit defined
    in ``texts`` are expanded through nested calls, any other ``X`` card must
    name a ``sky130_fd_pr__`` device one of the four families covers. A
    subcircuit defined twice, a call with the wrong port count, a device
    with the wrong terminal count for its family, an unclassifiable device
    and a raw ``M``/``Q``/``D`` card are each a :class:`SoaError` naming it.
    """
    blocks: dict[str, dict[str, tuple[str, list[str]]]] = {"": {}}
    ports: dict[str, list[str]] = {}
    global_nets = {"0"}
    current = ""
    for text in texts:
        conditional_depth = 0
        for _, joined in _logical_lines(text.lower()):
            tokens = joined.split()
            if not tokens:
                continue
            kind = directive_kind(tokens[0])
            word = tokens[0]
            if word.startswith(".if"):
                conditional_depth += 1
                continue
            if word == ".endif":
                conditional_depth -= 1
                if conditional_depth < 0:
                    raise SoaError("unmatched .endif in conditional circuit")
                continue
            # Branches may select stimulus or parameter values. The static
            # inventory cannot select which instance, port or global net exists.
            if conditional_depth and (word.startswith("x") or word == ".global"
                                      or kind in (".subckt", ".ends", ".end", ".control")):
                raise SoaError(f"conditional topology at {word!r}: SOA requires fixed device connections")
            if kind == ".subckt" or word.startswith("x"):
                # ngspice accepts parameter assignments with or without "params:".
                tokens = re.split(r"\s+(?:params:|[^\s=]+\s*=)", joined, maxsplit=1)[0].split()

            if kind == ".control":
                break
            if kind == ".end":
                break
            if kind == ".subckt":
                if len(tokens) < 2:
                    raise SoaError(".subckt without a name")
                current = tokens[1]
                if current in blocks:
                    raise SoaError(f"duplicate subcircuit {current!r}")
                ports[current] = tokens[2:]
                blocks[current] = {}
            elif kind == ".ends":
                current = ""
            elif tokens[0] == ".global":
                global_nets.update(tokens[1:])
            elif tokens[0].startswith("x"):
                if len(tokens) < 3:
                    raise SoaError(f"device call {tokens[0]!r} names no nets or no subcircuit")
                if word in blocks[current]:
                    raise SoaError(f"duplicate instance {word!r} in {current or 'top-level circuit'}")
                blocks[current][word] = (tokens[-1], tokens[1:-1])
            elif tokens[0][0] in _RAW_SEMICONDUCTOR:
                raise SoaError(
                    f"raw {tokens[0][0].upper()} card {tokens[0]!r}: it names no sky130_fd_pr device, "
                    "so the SOA checker has nothing to rate it by"
                )

        if conditional_depth:
            raise SoaError("unterminated conditional circuit")

    families: dict[str, dict[str, Device]] = {"mos": {}, "capacitor": {}, "diode": {}, "resistor": {}}

    def walk(block: str, prefix: str, mapping: dict[str, str]) -> None:
        for name, (model, nets) in blocks[block].items():
            instance = prefix + name
            actual = [net if net in global_nets else mapping.get(net, prefix + net) for net in nets]
            if model in blocks:
                if len(ports[model]) != len(actual):
                    raise SoaError(
                        f"port-count mismatch on {instance!r}: {len(actual)} net(s) for the "
                        f"{len(ports[model])} port(s) of {model!r}"
                    )
                walk(model, instance + ".", dict(zip(ports[model], actual)))
                continue
            family = classify(model)
            if family is None:
                raise SoaError(f"unclassified device {model!r} on {instance!r}: the SOA checker cannot rate it")
            if len(actual) != len(TERMINALS[family]):
                raise SoaError(
                    f"{instance!r}: {len(actual)} net(s) on a {family} ({model!r}), expected "
                    f"{len(TERMINALS[family])} ({', '.join(TERMINALS[family])})"
                )
            if family == "diode":
                diode_rating_v(model)
            families[family][instance] = Device(instance, model, tuple(actual))

    walk("", "", {})
    return Inventory(
        mos=families["mos"],
        capacitors=families["capacitor"],
        diodes=families["diode"],
        resistors=families["resistor"],
    )


def voltage(node: str) -> str:
    """The ngspice expression for a node's voltage; ground is the literal ``0``."""
    return "0" if node == "0" else f"v({node})"


def pair_key(a: str, b: str) -> tuple[str, str]:
    """``(a, b)`` in canonical (sorted) order: one key per node pair, however
    a device's terminals order the two. The extrema stored under that key are
    of ``V(first) - V(second)`` *in canonical order*; :meth:`score` flips them
    for a caller whose anode sorts second."""
    return (a, b) if a <= b else (b, a)


def _junction(anode: str, cathode: str) -> tuple[str, str] | None:
    """``(anode, cathode)`` in that order -- never sorted: which node is the
    anode is the whole content of a forward-bias check. ``None`` when the
    junction is shorted by construction (the same node on both sides)."""
    return None if anode == cathode else (anode, cathode)


def junction_pairs(device: Device, substrate: str) -> dict[str, tuple[str, str] | None]:
    """``metric -> (anode, cathode)`` for every junction of one MOSFET."""
    drain, _, source, body = device.nets
    if polarity(device.model) == "nmos":
        return {"vbs_forward": _junction(body, source), "vbd_forward": _junction(body, drain)}
    return {
        "vbs_forward": _junction(source, body),
        "vbd_forward": _junction(drain, body),
        "well_forward": _junction(substrate, body),
    }


@dataclass(frozen=True)
class TerminalPairs:
    """The node pairs of one inventory and how a run reports their extrema."""

    inventory: Inventory
    pairs: tuple[tuple[str, str], ...]
    substrate: str = "0"

    @classmethod
    def of(cls, inventory: Inventory, substrate: str = "0") -> TerminalPairs:
        """Every pair a metric of :func:`score` reads, sorted and unique."""
        wanted: set[tuple[str, str]] = set()
        for device in inventory.mos.values():
            drain, gate, source, _ = device.nets
            wanted.update(pair_key(*p) for p in ((gate, source), (gate, drain), (drain, source)) if p[0] != p[1])
            wanted.update(pair_key(*p) for p in junction_pairs(device, substrate).values() if p)
        for device in (*inventory.capacitors.values(), *inventory.diodes.values()):
            if device.nets[0] != device.nets[1]:
                wanted.add(pair_key(*device.nets))
        return cls(inventory, tuple(sorted(wanted)), substrate)

    @property
    def measures(self) -> dict[str, str]:
        """The ``measure`` entries that report each pair's extrema once an
        analysis has run: ``soa_p<i>_min`` / ``soa_p<i>_max``, each an ngspice
        vector expression the generic runner prints as ``m_<name>``."""
        out: dict[str, str] = {}
        for i, (a, b) in enumerate(self.pairs):
            difference = f"{voltage(a)} - {voltage(b)}"
            out[f"{MEASURE_PREFIX}{i}_min"] = f"vecmin({difference})"
            out[f"{MEASURE_PREFIX}{i}_max"] = f"vecmax({difference})"
        return out

    def _difference(self, extrema: Mapping[tuple[str, str], tuple[float, float]], a: str, b: str) -> tuple[float, float]:
        if a == b:
            return (0.0, 0.0)
        key = pair_key(a, b)
        if key not in extrema:
            raise SoaError(f"no extrema for the node pair {key}: the run did not report {a!r} against {b!r}")
        lo, hi = extrema[key]
        return (lo, hi) if key == (a, b) else (-hi, -lo)

    def extrema(self, measurements: Mapping[str, float]) -> dict[tuple[str, str], tuple[float, float]]:
        """``pair -> (min, max)`` read back from printed measurements.

        Every pair must be reported by both of its measurements as finite
        numbers with ``min <= max``; anything else is a :class:`SoaError`.
        """
        extrema: dict[tuple[str, str], tuple[float, float]] = {}
        for i, pair in enumerate(self.pairs):
            names = (f"{MEASURE_PREFIX}{i}_min", f"{MEASURE_PREFIX}{i}_max")
            missing = [name for name in names if name not in measurements]
            if missing:
                raise SoaError(f"the run did not report {', '.join(missing)} for the node pair {pair}")
            extrema[pair] = _checked_span(pair, measurements[names[0]], measurements[names[1]])
        return extrema

    def score_measurements(self, measurements: Mapping[str, float]) -> SoaReport:
        """Score one point with the same device and substrate mapping used in its deck."""
        return score(self.inventory, self.extrema(measurements), substrate=self.substrate)

    def extrema_from_traces(self, traces: Mapping[str, Sequence[float]]) -> dict[tuple[str, str], tuple[float, float]]:
        """``pair -> (min, max)`` computed over node-voltage traces.

        ``traces`` maps a node name to its voltage samples; every non-ground
        node of every pair needs one trace, all of the same nonzero length,
        each sample a finite real number. Ground is zero by definition.
        """
        nodes = sorted({node for pair in self.pairs for node in pair if node != "0"})
        columns: dict[str, list[float]] = {}
        for node in nodes:
            if node not in traces:
                raise SoaError(f"no voltage trace for node {node!r}")
            columns[node] = _samples(node, traces[node])
        lengths = {len(column) for column in columns.values()} if columns else {0}
        if len(lengths) > 1:
            raise SoaError(f"voltage traces differ in length: {sorted(lengths)}")
        extrema: dict[tuple[str, str], tuple[float, float]] = {}
        for i, (a, b) in enumerate(self.pairs):
            va, vb = columns.get(a), columns.get(b)
            if va is None and vb is None:
                span = (0.0, 0.0)
            elif vb is None:
                span = (min(va), max(va))
            elif va is None:
                span = (-max(vb), -min(vb))
            else:
                differences = [x - y for x, y in zip(va, vb)]
                span = (min(differences), max(differences))
            extrema[(a, b)] = _checked_span((a, b), span[0], span[1])
        return extrema


def _samples(name: str, values: Sequence[float]) -> list[float]:
    out: list[float] = []
    for index, value in enumerate(values):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise SoaError(f"voltage trace {name!r}, sample {index}: {value!r} is not a finite real number")
        out.append(float(value))
    if not out:
        raise SoaError(f"voltage trace {name!r} is empty")
    return out


def _checked_span(pair: tuple[str, str], lo: float, hi: float) -> tuple[float, float]:
    for value in (lo, hi):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise SoaError(f"node pair {pair}: extrema ({lo!r}, {hi!r}) are not finite numbers")
    if lo > hi:
        raise SoaError(f"node pair {pair}: min {lo!r} is above max {hi!r}")
    return (float(lo), float(hi))


@dataclass(frozen=True)
class Limits:
    """What :func:`score` holds each metric to. The two CLAUDE.md bounds are
    the defaults and are not meant to be relaxed; ``junction_forward_v`` is a
    harness default until the spec decision record sets one; ``mim_plate_v``
    has no ratified value, so the MiM plate voltage is reported unless a
    caller supplies one; ``allowed_mos`` is the set of MOSFETs allowed in the
    pumped path."""

    gate_oxide_v: float = GATE_OXIDE_MAX_V
    drain_v: float = DRAIN_MAX_V
    junction_forward_v: float = JUNCTION_FORWARD_MAX_V
    mim_plate_v: float | None = None
    junction_reverse_v: float = BODY_REVERSE_MAX_V
    allowed_mos: tuple[str, ...] = THICK_OXIDE_MOS

    def __post_init__(self) -> None:
        for field in ("gate_oxide_v", "drain_v", "junction_forward_v", "junction_reverse_v"):
            _positive(getattr(self, field), field)
        if self.mim_plate_v is not None:
            _positive(self.mim_plate_v, "mim_plate_v")
        allowed = tuple(self.allowed_mos or ())
        if not allowed or any(model not in THICK_OXIDE_MOS for model in allowed):
            raise SoaError("allowed_mos must be a nonempty subset of the permitted thick-oxide MOSFETs")
        object.__setattr__(self, "allowed_mos", allowed)
        if self.junction_reverse_v > BODY_REVERSE_MAX_V:
            raise SoaError(f"junction_reverse_v may be tightened, never relaxed: at most {BODY_REVERSE_MAX_V} V")
        if self.gate_oxide_v > GATE_OXIDE_MAX_V or self.drain_v > DRAIN_MAX_V:
            raise SoaError(
                "the SOA limits may be tightened, never relaxed: the gate-oxide bound is at most "
                f"{GATE_OXIDE_MAX_V} V and the drain bound at most {DRAIN_MAX_V} V (CLAUDE.md); "
                f"got gate_oxide_v={self.gate_oxide_v!r}, drain_v={self.drain_v!r}"
            )


def _positive(value: object, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise SoaError(f"{name} must be a finite number above zero, got {value!r}")


@dataclass(frozen=True)
class Violation:
    """One metric over its limit, or a device that may not sit in the pumped
    path at all (``metric == "device_family"``, no value)."""

    device: str
    model: str
    metric: str
    value_v: float | None
    limit_v: float | None
    detail: str

    def as_dict(self) -> dict:
        return {
            "device": self.device,
            "model": self.model,
            "metric": self.metric,
            "value_v": self.value_v,
            "limit_v": self.limit_v,
            "detail": self.detail,
        }


@dataclass(frozen=True)
class SoaReport:
    """Per-device peak values (volts; junction metrics signed, see the module
    docstring) and every violation of :class:`Limits`."""

    peaks: dict[str, dict[str, float]]
    violations: tuple[Violation, ...]

    @property
    def ok(self) -> bool:
        return not self.violations

    def as_dict(self) -> dict:
        return {
            "ok": self.ok,
            "peaks": {name: dict(metrics) for name, metrics in self.peaks.items()},
            "violations": [v.as_dict() for v in self.violations],
        }

    def format(self) -> str:
        lines = [f"SOA: {'PASS' if self.ok else 'FAIL'} ({len(self.violations)} violation(s))"]
        for name, metrics in self.peaks.items():
            shown = "  ".join(f"{metric}={value:.3f}" for metric, value in metrics.items())
            lines.append(f"  {name}: {shown}")
        for violation in self.violations:
            lines.append(f"  VIOLATION {violation.device} ({violation.model}) {violation.metric}: {violation.detail}")
        return "\n".join(lines)


def score(inventory: Inventory, extrema: Mapping[tuple[str, str], tuple[float, float]],
          limits: Limits = Limits(), substrate: str = "0") -> SoaReport:
    """Turn node-pair extrema into per-device peaks and violations.

    ``extrema`` maps ``pair_key(a, b)`` to ``(min, max)`` of ``V(a) - V(b)``
    over the transient, as :meth:`TerminalPairs.extrema` or
    :meth:`TerminalPairs.extrema_from_traces` produce for an inventory built
    with the same ``substrate``. A MOSFET outside ``limits.allowed_mos`` is a
    violation by name whatever its terminals read.
    """
    peaks: dict[str, dict[str, float]] = {}
    violations: list[Violation] = []

    def difference(a: str, b: str) -> tuple[float, float]:
        if a == b:
            return (0.0, 0.0)
        key = pair_key(a, b)
        if key not in extrema:
            raise SoaError(f"no extrema for the node pair {key}: the run did not report {a!r} against {b!r}")
        lo, hi = _checked_span(key, *extrema[key])
        return (lo, hi) if key == (a, b) else (-hi, -lo)

    def magnitude(a: str, b: str) -> float:
        lo, hi = difference(a, b)
        return max(abs(lo), abs(hi))

    def over(device: Device, metric: str, value: float, limit: float | None) -> None:
        if limit is not None and value > limit:
            violations.append(Violation(
                device=device.name, model=device.model, metric=metric, value_v=value, limit_v=limit,
                detail=f"{value:.3f} V exceeds the {limit:g} V bound",
            ))

    for device in inventory.mos.values():
        drain, gate, source, _ = device.nets
        metrics = {
            "vgs": magnitude(gate, source),
            "vgd": magnitude(gate, drain),
            "vds": magnitude(drain, source),
        }
        for metric, junction in junction_pairs(device, substrate).items():
            metrics[metric] = difference(*junction)[1] if junction else 0.0
        junctions = junction_pairs(device, substrate)
        for forward, reverse in (("vbs_forward", "vbs_reverse"), ("vbd_forward", "vbd_reverse")):
            junction = junctions[forward]
            # anode-minus-cathode minimum, negated: the peak reverse voltage.
            metrics[reverse] = 0.0 - difference(*junction)[0] if junction else 0.0
        peaks[device.name] = metrics
        if device.model not in limits.allowed_mos:
            violations.append(Violation(
                device=device.name, model=device.model, metric="device_family", value_v=None, limit_v=None,
                detail="thin-oxide or unrated MOSFET in the pumped path; only "
                       + ", ".join(limits.allowed_mos) + " may sit in it",
            ))
            continue
        over(device, "vgs", metrics["vgs"], limits.gate_oxide_v)
        over(device, "vgd", metrics["vgd"], limits.gate_oxide_v)
        over(device, "vds", metrics["vds"], limits.drain_v)
        for metric in ("vbs_forward", "vbd_forward", "well_forward"):
            if metric in metrics:
                over(device, metric, metrics[metric], limits.junction_forward_v)
        for metric in ("vbs_reverse", "vbd_reverse"):
            over(device, metric, metrics[metric], limits.junction_reverse_v)

    for device in inventory.diodes.values():
        anode, cathode = device.nets
        metrics = {"vr": difference(cathode, anode)[1], "vf_forward": difference(anode, cathode)[1]}
        peaks[device.name] = metrics
        over(device, "vr", metrics["vr"], diode_rating_v(device.model))
        over(device, "vf_forward", metrics["vf_forward"], limits.junction_forward_v)

    for device in inventory.capacitors.values():
        peaks[device.name] = {"plate": magnitude(*device.nets)}
        over(device, "plate", peaks[device.name]["plate"], limits.mim_plate_v)

    return SoaReport(peaks=peaks, violations=tuple(violations))
