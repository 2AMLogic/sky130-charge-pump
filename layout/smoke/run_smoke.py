"""Device-recognition smoke for this block's sky130A layout flow.

Draws one 5 V thick-oxide NFET, one 5 V thick-oxide PFET and one met3 MiM
capacitor with ``klt gen``, composes them with ``klt gen-compose``, and runs
the three layout/ verbs every later runner reuses -- ``klt drc``, ``klt
extract``, ``klt lvs`` -- recording what the pinned build does with each
device family.

This is the layout harness's gating proof, NOT the charge pump's layout: no
schematic exists yet, so nothing here is DRC or LVS evidence for the block.
What it proves, on the pinned klt build and the pinned sky130A install, is

- the thick-oxide (``hvi``) marker binds ``sky130_fd_pr__nfet_g5v0d10v5`` /
  ``pfet_g5v0d10v5`` under ``klt extract --pdk``, and the ``capm``/``met3``
  stack binds ``sky130_fd_pr__cap_mim_m3_1``;
- ``klt lvs`` matches that layout against a reference netlist written in the
  PDK's simulation form and -- with ``compare_mos_flavour`` -- refuses a
  reference that substitutes a 1.8 V device, corrupts the topology, or drops
  a device;
- ``klt drc`` runs the curated sky130 deck on the stream with no violation,
  and how far that deck's coverage reaches for these device families. A
  ``clean_partial`` answer passes only when every unchecked rule family is one
  :data:`DISCLOSED_UNCHECKED` names; neither verdict is a DRC sign-off.

Every verdict is recorded under ``layout/smoke/reports/<record-id>/`` with
the raw reports, the stream, the reference netlists and the request
documents, so ``klt lvs --check`` can re-verify the committed record::

    python3 layout/smoke/run_smoke.py                 # run, write a record
    python3 layout/smoke/run_smoke.py --supersedes ID --because TEXT
    python3 layout/smoke/run_smoke.py --check DIR     # re-verify a record

Exit 0 when every gated verdict holds, 1 otherwise. The toolchain pin
(layout/toolchain_pin.py) is checked before anything is drawn: a missing,
malformed or drifted pin exits with the pin's own code (1 / 2 / 3).
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAYOUT_DIR = HERE.parent
ROOT = LAYOUT_DIR.parent
sys.path.insert(0, str(LAYOUT_DIR))
sys.path.insert(0, str(ROOT / "sim"))
import toolchain_pin  # noqa: E402
from harness import toolchain as sim_toolchain  # noqa: E402

REPORTS_DIR = HERE / "reports"
LATEST = REPORTS_DIR / "LATEST"
#: The tool-gap record for what "How far `klt drc` reaches" below found.
TOOL_GAP_ISSUE = "2AMLogic/klayout-tools#10032"
PDK_VARIANT = "sky130A"
DECK = "sky130"
TOP = "smoke_devices"
KLT = ("klt",)
NATIVE_THREADS = 2

#: The devices the smoke draws, by the class the pinned deck files them
#: under, and the model ``klt extract --pdk`` must write for each.
EXPECTED_MODELS = {
    "nfet": "sky130_fd_pr__nfet_g5v0d10v5",
    "pfet": "sky130_fd_pr__pfet_g5v0d10v5",
    "sky130_fd_pr__model__cap_mim": "sky130_fd_pr__cap_mim_m3_1",
}

#: ``klt gen`` blocks: (id, generator, cell, params). Both FETs carry the
#: ``hvi`` marker (the 5 V-gate / 10.5 V-drain thick-oxide domain) and a body
#: tap ring; the capacitor is one 5 x 5 um met3 MiM unit.
BLOCKS = (
    ("nfet5v", "mos_array", "smoke_nfet5v",
     {"w_um": 1.0, "l_um": 0.50, "rows": 1, "cols": 1, "dummy": 0, "flavor": "nfet",
      "voltage_flavor": "hvi", "gate_contact": True, "add_guard_ring": True}),
    ("pfet5v", "mos_array", "smoke_pfet5v",
     {"w_um": 1.0, "l_um": 0.50, "rows": 1, "cols": 1, "dummy": 0, "flavor": "pfet",
      "voltage_flavor": "hvi", "gate_contact": True, "add_guard_ring": True}),
    ("mim", "cap_array", "smoke_mim",
     {"plate_w_um": 5.0, "plate_h_um": 5.0, "num": 1, "connect": "independent"}),
)

#: (block, port) -> top-level net label. Every terminal of every device gets
#: one, so extraction names every net and ``klt lvs`` has a pin per net to
#: anchor the compare on.
LABELS = (
    ("nfet5v", "U0_D", "ND"), ("nfet5v", "U0_G", "NG"), ("nfet5v", "U0_S", "NS"),
    ("nfet5v", "TAP_N", "NB"),
    ("pfet5v", "U0_D", "PD"), ("pfet5v", "U0_G", "PG"), ("pfet5v", "U0_S", "PS"),
    ("pfet5v", "TAP_N", "PB"),
    ("mim", "C0_BOT", "CB"), ("mim", "C0_TOP", "CT"),
)

REFERENCE = """\
* smoke reference: one 5 V thick-oxide NFET, one PFET and one met3 MiM capacitor,
* written in the PDK's simulation form (X cards naming the sky130_fd_pr device
* subcircuits) so `klt lvs` converts them with reference.deck = sky130.
.subckt smoke_devices CB CT NB ND NG NS PB PD PG PS
X1 ND NG NS NB sky130_fd_pr__nfet_g5v0d10v5 w=1 l=0.5
X2 PD PG PS PB sky130_fd_pr__pfet_g5v0d10v5 w=1 l=0.5
X3 CB CT sky130_fd_pr__cap_mim_m3_1 w=5 l=5
.ends smoke_devices
"""

#: Negative controls: name -> (what the corrupted reference changes, the text).
#: Each must turn the `match` into a `mismatch`; a control that still matches
#: would mean the compare is not reading what it claims to.
CONTROLS = {
    "wrong-flavour": (
        "the NFET is a 1.8 V core device (sky130_fd_pr__nfet_01v8) where the "
        "layout drew the 5 V thick-oxide one",
        REFERENCE.replace("sky130_fd_pr__nfet_g5v0d10v5", "sky130_fd_pr__nfet_01v8"),
    ),
    "broken-topology": (
        "the MiM top plate is wired to the NFET drain (ND) instead of CT",
        REFERENCE.replace("X3 CB CT ", "X3 CB ND "),
    ),
    "missing-device": (
        "the PFET is absent from the reference",
        "".join(line for line in REFERENCE.splitlines(keepends=True)
                if not line.startswith("X2 ")),
    ),
}

#: Disclosure categories of a matching `klt lvs` and what each one leaves
#: unverified, so the record never reads as a fuller compare than it was.
LVS_NOTES = {
    "device.placeholder_value":
        "The MiM capacitance was **not compared**: the reference is in the PDK's simulation form "
        "(`reference.form: subckt-call`) and klt has no sheet-capacitance data for it, so `C` is a "
        "placeholder on the reference side and the capacitor was matched on topology and class "
        "alone. A plain-element reference carrying a real `C` value is the way to compare it.",
    "device.geometry_not_compared":
        "`AS`, `AD`, `PS` and `PD` are secondary parameters that KLayout's comparer never reads: "
        "only `L` and `W` of each FET were compared.",
}

#: The rule families the curated deck may leave unchecked on this stream, by the
#: ``coverage.skipped`` id ``klt drc`` reports them under. A ``clean_partial``
#: naming anything else fails the gate: a new gap has to be read and disclosed
#: here before it can pass.
DISCLOSED_UNCHECKED = {
    'drc.unmodeled_family:["capm"]': "MiM `capm` rules",
    'drc.unmodeled_family:["hvi"]': "thick-oxide `hvi`, `hvdifftap`, `hvpoly` and `hv.*` rules",
}

#: A PDK device call: ``X<instance> <net>... <sky130_fd_pr__model>`` -- four
#: nets for a FET, two for a capacitor -- once ``+`` continuation lines are
#: joined. The instance keeps ngspice's ``$`` spelling (``X$1`` -> ``$1``) so
#: it matches an extract report's device name.
_XCARD = re.compile(
    r"(?im)^(X\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(sky130_fd_pr__\w+)|"
    r"^(X\S+)\s+(\S+)\s+(\S+)\s+(sky130_fd_pr__\w+)"
)
#: A continuation line: SPICE joins it to the card above as one space.
_CONTINUATION = re.compile(r"(?im)^\+")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _klt(klt: tuple[str, ...], args: list[str], cwd: Path, out: Path) -> tuple[int, object, str]:
    """Run one ``klt --format json`` command in ``cwd``; keep stdout in ``out``.

    Returns ``(exit code, parsed JSON or None, stderr)``. The raw stdout is
    written first so a report that cannot be parsed is still on disk.
    """
    try:
        proc = subprocess.run([*klt, *args, "--format", "json"], cwd=cwd,
                              capture_output=True, text=True, check=False)
    except OSError as exc:
        return 127, None, str(exc)
    out.write_text(proc.stdout)
    try:
        parsed = json.loads(proc.stdout) if proc.stdout.strip() else None
    except ValueError:
        parsed = None
    return proc.returncode, parsed, _error_text(proc.stderr)


def _error_text(stderr: str) -> str:
    """``klt``'s error envelope (JSON on stderr) reduced to its message."""
    try:
        envelope = json.loads(stderr)
    except ValueError:
        return stderr.strip()
    if isinstance(envelope, dict) and isinstance(envelope.get("error"), dict):
        return str(envelope["error"].get("message") or stderr).strip()
    return stderr.strip()


def compose_request() -> dict:
    return {
        "schema": "klt.gen_compose.request/1",
        "pdk": {"variant": PDK_VARIANT},
        "blocks": [{"id": block_id, "generator_report": f"gen_{block_id}.json"}
                   for block_id, _, _, _ in BLOCKS],
        "placement": {"strategy": "row", "order": [b[0] for b in BLOCKS], "spacing_um": 2.0},
        "connectivity": [],
        "pins": [{"net": net, "block": block_id, "port": port} for block_id, port, net in LABELS],
        "options": {"cell_name": TOP, "output": f"{TOP}.gds"},
    }


def lvs_request(reference: str, *, compare_flavour: bool = True) -> dict:
    """The ``klt lvs`` request every compare shares; only the reference differs."""
    options = {"anchor_top_level_pins": True}
    if compare_flavour:
        options["compare_mos_flavour"] = True
    return {
        "schema": "klt.lvs.request/1",
        "engine": "klayout",
        "portable_paths": True,
        "layout": {"file": f"{TOP}.gds", "deck": DECK, "top": TOP},
        "reference": {"netlist": reference, "top": TOP, "form": "subckt-call", "deck": DECK},
        "options": options,
    }


def parse_devices(netlist: str) -> dict[str, tuple[str, list[str]]]:
    """``instance -> (model, nets)`` for every PDK device call in a netlist."""
    found: dict[str, tuple[str, list[str]]] = {}
    for match in _XCARD.finditer(_CONTINUATION.sub(" ", netlist)):
        fields = match.groups()
        if fields[5] is not None:
            found[fields[0][1:]] = (fields[5], list(fields[1:5]))
        else:
            found[fields[6][1:]] = (fields[9], [fields[7], fields[8]])
    return found


def extract_devices(report: dict, netlist: Path) -> list[tuple[str, str, list[str]]]:
    """``(class, model, nets)`` per device: the classes from an extract
    report, the model and nets from the netlist it wrote."""
    by_instance = parse_devices(netlist.read_text())
    devices = []
    for device in report.get("devices", []):
        model, nets = by_instance[device["name"]]
        devices.append((device["class"], model, nets))
    return devices


def _verdict(name: str, ok: bool, detail: str, gated: bool = True) -> dict:
    return {"name": name, "status": "pass" if ok else "fail", "detail": detail, "gated": gated}


def _unmodeled_family(unmodeled: list[str], family: str) -> list[str]:
    return sorted(rule for rule in unmodeled if rule.split(".")[0] == family)


def drc_problems(drc: dict) -> list[str]:
    """Why a curated ``klt drc`` report does not pass the gate; empty when it does.

    Shared by the run and ``--check``. ``clean`` passes with nothing skipped.
    ``clean_partial`` passes when each skip is an unmodeled rule family listed
    in :data:`DISCLOSED_UNCHECKED`. Both need zero violations and a coverage
    block that says what was checked.
    """
    problems = []
    status = drc.get("status")
    if status not in ("clean", "clean_partial"):
        problems.append(f"status {status!r} is neither clean nor clean_partial")
    if drc.get("violation_count") != 0 or drc.get("violations") != []:
        problems.append(f"violation_count {drc.get('violation_count')!r}, expected no violations")
    coverage = drc.get("coverage") or {}
    if coverage.get("known") is not True or coverage.get("nothing_checked") is not False or not coverage.get("checked"):
        problems.append("coverage does not establish what was checked")
    for key in ("unknown", "unchecked_rules"):
        if coverage.get(key) != []:
            problems.append(f"coverage.{key} is {coverage.get(key)!r}, expected []")
    skipped = coverage.get("skipped")
    if not isinstance(skipped, list):
        return [*problems, "coverage.skipped is not a list"]
    if status == "clean" and skipped:
        problems.append("status is clean but coverage.skipped is not empty")
    if status == "clean_partial" and not skipped:
        problems.append("status is clean_partial but coverage.skipped names nothing")
    for entry in skipped:
        if entry.get("reason") != "unmodeled_rule_family":
            problems.append(f"skip {entry.get('id')!r} has reason {entry.get('reason')!r}")
        elif entry.get("id") not in DISCLOSED_UNCHECKED:
            problems.append(f"undisclosed unchecked rule family: {entry.get('id')!r}")
    return problems


def run(klt: tuple[str, ...] = KLT, out: Path | None = None,
        supersedes: dict | None = None) -> tuple[int, dict]:
    """Draw, compose, check and record. Returns ``(exit code, record)``.

    ``supersedes`` is ``{"record_id": ..., "reason": ...}`` for a run that
    replaces an earlier record as the current evidence.
    """
    pins, state = toolchain_pin.require_pinned(klt)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    record_id = f"{stamp}-{state.git_commit[:8]}"
    work = out or REPORTS_DIR / record_id
    work.mkdir(parents=True, exist_ok=False)
    (work / "INCOMPLETE").write_text("record not written\n")

    verdicts: list[dict] = []
    record: dict = {
        "schema_version": 1,
        "kind": "layout-smoke-device-recognition",
        "record_id": record_id,
        "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "top": TOP,
        "provenance": {"klt": state.as_dict(), "pins": dict(pins)},
        "verdicts": verdicts,
        "reports": {},
        "native_drc": {},
    }
    if supersedes:
        record["supersedes"] = dict(supersedes)
    reports: dict[str, str] = record["reports"]

    def step(name: str, args: list[str]) -> tuple[int, object]:
        reports[name] = f"{name}.json"
        return _klt(klt, args, work, work / f"{name}.json")

    # --- PDK stamp: the same open_pdks commit the sim harness pins ------------
    # The probe names the host's install root, so only its identity is kept.
    code, pdk, err = _klt(klt, ["pdk", "find", "--pdk", PDK_VARIANT], work, work / "pdk.json")
    pdk = pdk if isinstance(pdk, dict) else {}
    found_pdk = pdk.get("version")
    sim_pins = sim_toolchain.load_pins()
    expected_pdk = sim_pins.get("pdk_version")
    record["provenance"]["pdk"] = {
        "variant": pdk.get("variant"), "version": found_pdk, "resolved_via": pdk.get("resolved_via"),
        "install_sha256": (pdk.get("install") or {}).get("sha256"),
    }
    (work / "pdk.json").unlink(missing_ok=True)
    verdicts.append(_verdict(
        "pdk_version",
        code == 0 and found_pdk is not None and (expected_pdk is None or found_pdk == expected_pdk),
        f"klt pdk find --pdk {PDK_VARIANT} reports {found_pdk!r}"
        + (f"; sim/toolchain.json pins {expected_pdk!r}" if expected_pdk else " (sim/toolchain.json pins none)")
        + (f"; exit {code}: {err}" if code else ""),
    ))
    if found_pdk is None:
        return _finish(work, record)

    # --- draw the three devices and compose them ------------------------------
    generator_ok = True
    for block_id, generator, cell, params in BLOCKS:
        code, report, err = step(f"gen_{block_id}", [
            "gen", generator, "--pdk", PDK_VARIANT, "--cell-name", cell,
            "--params", json.dumps(params), "-o", f"{cell}.gds",
        ])
        hints = (report or {}).get("drc_hints") or {}
        ok = code == 0 and (report or {}).get("device_count") == 1 and (
            "voltage_flavor_mark_present" not in hints or hints["voltage_flavor_mark_present"] is True)
        generator_ok = generator_ok and ok
        if not ok:
            verdicts.append(_verdict(f"gen_{block_id}", False, f"exit {code}: {err or report}"))
    if generator_ok:
        verdicts.append(_verdict(
            "gen", True, "three klt gen blocks drawn on sky130A: nfet_g5v0d10v5 (hvi marker present), "
                         "pfet_g5v0d10v5 (hvi marker present), one 5 x 5 um met3 MiM unit",
        ))
    else:
        return _finish(work, record)

    (work / "compose.request.json").write_text(json.dumps(compose_request(), indent=2) + "\n")
    reports["compose"] = "compose.json"
    code, composed, err = _klt(klt, ["gen-compose", "compose.request.json"], work, work / "compose.json")
    labelled = [p for p in (composed or {}).get("pins", []) if p.get("labelled")]
    ok = code == 0 and len(labelled) == len(LABELS) and (work / f"{TOP}.gds").is_file()
    verdicts.append(_verdict(
        "compose", ok,
        f"klt gen-compose placed the three blocks in a row and labelled {len(labelled)} of "
        f"{len(LABELS)} top-level nets" + (f"; exit {code}: {err}" if code else ""),
    ))
    if not ok:
        return _finish(work, record)

    # --- curated DRC -----------------------------------------------------------
    code, drc, err = step("drc", ["drc", f"{TOP}.gds", "--deck", DECK, "--pdk", PDK_VARIANT,
                                  "--top", TOP, "--portable-paths"])
    drc = drc if isinstance(drc, dict) else {}
    coverage = drc.get("coverage") or {}
    problems = drc_problems(drc)
    unchecked_ids = [str(entry.get("id")) for entry in coverage.get("skipped") or []]
    verdicts.append(_verdict(
        "drc_curated", code == 0 and not problems,
        f"klt drc --deck {DECK}: status {drc.get('status')!r}, {drc.get('violation_count')} violation(s), "
        f"{len(coverage.get('checked') or [])} rule(s) checked"
        + (f", unchecked: {', '.join(unchecked_ids)}" if unchecked_ids else "")
        + (f"; refused: {'; '.join(problems)}" if problems else "")
        + (f"; exit {code}: {err}" if code else ""),
    ))
    deck_info = (drc.get("provenance") or {}).get("deck") or {}
    record["provenance"]["deck"] = deck_info

    # --- extraction: does the pinned deck name the three devices? -------------
    code, extract, err = step("extract", ["extract", f"{TOP}.gds", "--deck", DECK, "--pdk", PDK_VARIANT,
                                          "--top", TOP, "-o", f"{TOP}.spice"])
    try:
        devices = extract_devices(extract, work / f"{TOP}.spice") if isinstance(extract, dict) else []
    except (KeyError, IndexError, OSError) as exc:
        devices = []
        err = f"{err}; {exc}".strip("; ")
    got = {cls: (model, nets) for cls, model, nets in devices}
    ok = code == 0 and len(devices) == len(EXPECTED_MODELS) and all(
        got.get(cls, ("", []))[0] == model for cls, model in EXPECTED_MODELS.items())
    verdicts.append(_verdict(
        "extract_devices", ok,
        "klt extract --pdk names "
        + ", ".join(f"{cls} -> {model}" for cls, model, _ in devices)
        + (f" (expected exactly {', '.join(EXPECTED_MODELS.values())})" if not ok else "")
        + (f"; exit {code}: {err}" if code or not ok else ""),
    ))
    record["extracted_devices"] = [
        {"class": cls, "model": model, "nets": nets} for cls, model, nets in devices]
    if not devices:
        return _finish(work, record)

    # --- LVS: the match, then three independent corruptions --------------------
    (work / "reference.spice").write_text(REFERENCE)
    outcomes = {"match": ("reference.spice", "match", "the reference names the three drawn devices", REFERENCE)}
    for name, (what, text) in CONTROLS.items():
        outcomes[name] = (f"reference.{name}.spice", "mismatch", what, text)
    for reference, _, _, text in outcomes.values():
        (work / reference).write_text(text)
    for name, (reference, expected, what, _) in outcomes.items():
        stem = "lvs" if name == "match" else f"lvs.{name}"
        (work / f"{stem}.request.json").write_text(json.dumps(lvs_request(reference), indent=2) + "\n")
        code, report, err = step(stem, ["lvs", f"{stem}.request.json"])
        report = report if isinstance(report, dict) else {}
        err = _error_text(err)
        status = report.get("status")
        errors = [m for m in report.get("mismatches", []) if m.get("severity") == "error"]
        ok = code in (0, 3) and status == expected
        detail = (f"klt lvs against {reference} ({what}): status {status!r}, "
                  f"{len(errors)} error(s)" + (f"; exit {code}: {err}" if code not in (0, 3) else ""))
        if name == "match":
            counts = (report.get("counts") or {}).get("devices") or {}
            ok = ok and counts.get("matched") == len(EXPECTED_MODELS)
            detail += f", devices matched {counts.get('matched')}/{counts.get('layout')}"
            record["lvs_notes"] = list(dict.fromkeys(
                LVS_NOTES[entry["category"]] for entry in report.get("mismatches", [])
                if entry.get("category") in LVS_NOTES
            ))
        if name == "wrong-flavour":
            flavour = [m for m in errors if m.get("category") == "device.class"
                       and "nfet__hvi" in (m.get("description") or "")]
            ok = ok and bool(flavour)
            detail += ", device.class error naming the layout's nfet__hvi" if flavour else ""
        verdicts.append(_verdict(f"lvs_{name}", ok, detail))

    # --- why compare_mos_flavour is on: the same wrong-flavour reference without it.
    # Recorded, not gated: it documents that the flag, not the deck, is what
    # refuses a 1.8 V stand-in for the 5 V device.
    stem = "lvs.wrong-flavour-unchecked"
    unchecked = lvs_request("reference.wrong-flavour.spice", compare_flavour=False)
    (work / f"{stem}.request.json").write_text(json.dumps(unchecked, indent=2) + "\n")
    code, report, err = step(stem, ["lvs", f"{stem}.request.json"])
    unchecked_status = (report or {}).get("status") if isinstance(report, dict) else None
    with_flag = next((v["detail"] for v in verdicts if v["name"] == "lvs_wrong-flavour"), "")
    record["flavour_flag"] = {
        "status_without_compare_mos_flavour": unchecked_status,
        "status_with_compare_mos_flavour": "mismatch" if "status 'mismatch'" in with_flag else "unknown",
    }
    verdicts.append(_verdict(
        "lvs_wrong-flavour-unchecked", unchecked_status is not None,
        f"the same 1.8 V reference without compare_mos_flavour: status {unchecked_status!r}"
        + (f"; exit {code}: {err}" if code not in (0, 3) else ""),
        gated=False,
    ))

    # --- curated deck coverage (recorded, not gated) ---------------------------
    code, info, err = step("deck-info", ["deck", "info", "--deck", DECK])
    info = (info or {}).get("decks", [{}])[0] if isinstance(info, dict) and info.get("decks") else {}
    unmodeled = info.get("unmodeled_rules") or []
    record["provenance"]["deck"] = {
        **deck_info,
        "enforced_rule_count": info.get("enforced_rule_count"),
        "unmodeled_rule_count": len(unmodeled),
        "unmodeled_for_these_devices": {
            family: _unmodeled_family(unmodeled, family)
            for family in ("hv", "hvi", "hvdifftap", "hvpoly", "hvnwel", "hvnwell", "hvtp", "hvtr",
                           "hvntm", "capm", "cap2m")
        },
    }
    record["curated_drc_coverage"] = {
        "status": drc.get("status"),
        "violation_count": drc.get("violation_count"),
        **{key: coverage.get(key) for key in ("known", "nothing_checked", "skipped", "unknown", "unchecked_rules")},
        "checked": sorted(coverage.get("checked") or []),
        "voltage_domain_warnings": coverage.get("voltage_domain_warnings") or [],
        "ignored_layers": drc.get("ignored_layers") or coverage.get("layers_in_stream_without_rules"),
    }

    # --- the PDK's own decks (recorded when the standalone klayout is present) --
    klayout_dir = Path(((pdk.get("assets") or {}).get("klayout") or "")) / "drc"
    native = {
        "default": (["--pdk", PDK_VARIANT], "sky130A.lydrc"),
        "mr-feol": (["--deck-file", str(klayout_dir / "sky130A_mr.drc"), "--deck-var", "feol=true",
                     "--deck-var", "beol=true", "--deck-var", "offgrid=true", "--deck-var", "seal=false",
                     "--deck-var", f"thr={NATIVE_THREADS}"], "sky130A_mr.drc"),
    }
    for name, (extra, deck_file) in native.items():
        if shutil.which("klayout") is None:
            record["native_drc"][name] = {"status": "not_run", "reason": "no standalone klayout on PATH"}
            continue
        stem = f"drc-native-{name}"
        reports[stem] = f"{stem}.json"
        code, report, err = _klt(klt, ["drc", f"{TOP}.gds", "--engine", "klayout", "--top", TOP,
                                       "--portable-paths", *extra], work, work / f"{stem}.json")
        report = report if isinstance(report, dict) else {}
        categories = ((report.get("coverage") or {}).get("rule_categories")) or []
        record["native_drc"][name] = {
            "deck": deck_file,
            "deck_sha256": (report.get("provenance") or {}).get("deck", {}).get("content_hash"),
            "status": report.get("status") or "error",
            "exit_code": code,
            "violation_count": report.get("violation_count"),
            "rule_category_count": len(categories),
            "has_capm_rules": any(c.startswith("capm.") for c in categories),
            "has_hvi_rules": any(c.startswith("hvi.") for c in categories),
            "klayout_version": (report.get("provenance") or {}).get("klayout_version"),
            "klayout_version_mismatch": (report.get("provenance") or {}).get("klayout_version_mismatch"),
            "error": (err[:400] or None),
        }

    return _finish(work, record)


def _finish(work: Path, record: dict) -> tuple[int, dict]:
    """Digest the inputs, render the findings, write the record; exit by verdicts."""
    record["inputs"] = {
        p.name: {"sha256": sha256(p), "bytes": p.stat().st_size}
        for p in sorted(work.iterdir())
        if p.suffix in (".gds", ".spice") or p.name.endswith(".request.json")
    }
    leaks = []
    for path in sorted(work.iterdir()):
        if path.is_file() and path.suffix in (".json", ".spice"):
            text = path.read_text(errors="replace")
            if str(work) in text or "/home/" in text:
                leaks.append(path.name)
    record["host_path_leaks"] = leaks
    record["verdicts"].append(_verdict(
        "no_host_paths", not leaks,
        "no report carries an absolute host path" if not leaks else f"absolute host paths in {leaks}",
    ))
    record["record_dir"] = str(work.relative_to(ROOT)) if work.is_relative_to(ROOT) else str(work)
    record["status"] = "pass" if all(v["status"] == "pass" for v in record["verdicts"] if v["gated"]) else "fail"
    (work / "record.json").write_text(json.dumps(record, indent=2) + "\n")
    (work / "findings.md").write_text(render_findings(record))
    (work / "INCOMPLETE").unlink()
    if work.parent == REPORTS_DIR:
        LATEST.write_text(record["record_id"] + "\n")
    return (0 if record["status"] == "pass" else 1), record


# The unchecked flavour comparison is informational, but its report is part of the bundle.
LVS_REPORTS = {
    "lvs": "reference.spice",
    **{f"lvs.{name}": f"reference.{name}.spice" for name in CONTROLS},
    "lvs.wrong-flavour-unchecked": "reference.wrong-flavour.spice",
}


def _expect(label: str, report: dict, **fields) -> None:
    """Compare the fields that tie a tool result to this smoke experiment."""
    if not isinstance(report, dict):
        raise ValueError(f"{label}: expected report fields {list(fields)}")
    for key, expected in fields.items():
        if key not in report or report[key] != expected:
            raise ValueError(f"{label}: expected {key} = {expected!r}, got {report.get(key)!r}")


def _check_composition(directory: Path, reports: dict) -> None:
    request = compose_request()
    if json.loads((directory / "compose.request.json").read_text()) != request:
        raise ValueError("compose.request.json differs from the smoke placement and pins")
    compose = reports["compose"]
    _expect("compose", compose, generator="gen-compose", cell_name=TOP, gds_path=f"{TOP}.gds",
            pins=[{**pin, "labelled": True} for pin in request["pins"]])
    if len(compose["blocks"]) != len(BLOCKS):
        raise ValueError("compose: wrong number of placed blocks")
    for placed, (block_id, generator, cell, params) in zip(compose["blocks"], BLOCKS):
        name = f"gen_{block_id}"
        stream = f"{cell}.gds"
        _expect(name, reports[name], cell_name=cell, generator=generator, device_count=1, gds_path=stream)
        if "voltage_flavor" in params:
            _expect(name, reports[name]["drc_hints"], voltage_flavor=params["voltage_flavor"],
                    voltage_flavor_mark_present=True)
        _expect("compose", placed, id=block_id, source="generator_report", generator=generator,
                cell_name=cell, source_path=stream)


def _check_extraction(directory: Path, raw: dict, record: dict) -> None:
    netlist = f"{TOP}.spice"
    _expect("extract", raw, status="extracted", deck=DECK, device_count=len(EXPECTED_MODELS),
            device_counts=dict.fromkeys(EXPECTED_MODELS, 1), netlist_sha256=record["inputs"][netlist]["sha256"],
            unsupported_devices=[], unbiased_pmos_body_nets=[])
    devices = extract_devices(raw, directory / netlist)
    if len(devices) != len(EXPECTED_MODELS) or {cls: model for cls, model, _ in devices} != EXPECTED_MODELS:
        raise ValueError("extract: device classes and netlist models differ from the three smoke devices")
    for device, (cls, _, nets) in zip(raw["devices"], devices):
        terminals = ("d", "g", "s", "b") if cls in ("nfet", "pfet") else ("a", "b")
        _expect("extract", device, nets=dict(zip(terminals, nets, strict=True)))
    _expect("extract", record, extracted_devices=[
        {"class": cls, "model": model, "nets": nets} for cls, model, nets in devices])


def _check_lvs(directory: Path, stem: str, raw: dict, record: dict) -> None:
    control = stem.removeprefix("lvs.")
    unchecked = control == "wrong-flavour-unchecked"
    if unchecked:
        control = "wrong-flavour"
    reference = LVS_REPORTS[stem]
    expected_text = REFERENCE if stem == "lvs" else CONTROLS[control][1]
    if (directory / reference).read_text() != expected_text:
        raise ValueError(f"{stem}: {reference} differs from the smoke reference")
    request = json.loads((directory / f"{stem}.request.json").read_text())
    if request != lvs_request(reference, compare_flavour=not unchecked):
        raise ValueError(f"{stem}: request does not select the expected layout, reference and options")
    status = "match" if stem == "lvs" else "mismatch"
    if unchecked:
        status = record["flavour_flag"]["status_without_compare_mos_flavour"]
    if status not in ("match", "mismatch"):
        raise ValueError(f"{stem}: missing comparison outcome")
    _expect(stem, raw, status=status, engine=request["engine"])
    _expect(stem, raw["options"], anchor_top_level_pins=True, compare_mos_flavour=not unchecked)
    _expect(stem, raw["environment"], layout_sha256=record["inputs"][f"{TOP}.gds"]["sha256"],
            reference_sha256=record["inputs"][reference]["sha256"])
    errors = [m for m in raw["mismatches"] if m["severity"] == "error"]
    if status == "match":
        _expect(stem, raw, error_count=0)
        for key, count in (("devices", len(EXPECTED_MODELS)), ("pins", len(LABELS))):
            _expect(stem, raw["counts"][key], layout=count, reference=count, matched=count)
        if errors:
            raise ValueError(f"{stem}: matching report contains errors")
    elif not errors or raw["error_count"] < 1:
        raise ValueError(f"{stem}: missing evidence of an LVS mismatch")
    if stem == "lvs.wrong-flavour":
        _expect(stem, record["flavour_flag"], status_with_compare_mos_flavour=status)
        if not any(m["category"] == "device.class" and "nfet__hvi" in m["description"] for m in errors):
            raise ValueError(f"{stem}: missing thick-oxide device class mismatch")


def _check_reports(directory: Path, reports: dict, record: dict) -> None:
    deck = record["provenance"]["deck"]
    _expect("deck-info", deck, name=DECK)
    decks = reports["deck-info"].get("decks")
    if not isinstance(decks, list) or len(decks) != 1:
        raise ValueError("deck-info: expected one deck")
    info = decks[0]
    _expect("deck-info", info, deck=DECK, content_hash=deck["content_hash"],
            enforced_rule_count=deck["enforced_rule_count"])
    _expect("deck-info", deck, unmodeled_rule_count=len(info["unmodeled_rules"]))
    layout_hash = "sha256:" + record["inputs"][f"{TOP}.gds"]["sha256"]
    for name, raw in reports.items():
        if name == "deck-info":
            continue
        provenance = raw.get("provenance")
        _expect(name, provenance, klt_git_commit=record["provenance"]["klt"]["git_commit"])
        if name == "compose" or name.startswith("gen_"):
            _expect(name, raw["pdk"], variant=PDK_VARIANT, version=record["provenance"]["pdk"]["version"])
            continue
        _expect(name, raw, top=TOP)
        _expect(name, provenance["input"], role="layout", content_hash=layout_hash)
        if name.startswith("drc-native-"):
            native = record["native_drc"][name.removeprefix("drc-native-")]
            _expect(name, provenance["deck"], name=native["deck"], content_hash=native["deck_sha256"])
            _expect(name, raw, status=native["status"], violation_count=native["violation_count"])
        else:
            _expect(name, provenance["deck"], name=DECK, content_hash=deck["content_hash"])

    _check_composition(directory, reports)
    drc = reports["drc"]
    _expect("drc", drc, deck=DECK)
    if problems := drc_problems(drc):
        raise ValueError(f"drc: {'; '.join(problems)}")
    _expect("drc", record["curated_drc_coverage"], status=drc["status"],
            violation_count=drc["violation_count"], skipped=drc["coverage"]["skipped"])
    _check_extraction(directory, reports["extract"], record)
    for stem in LVS_REPORTS:
        _check_lvs(directory, stem, reports[stem], record)


def _check_record(record_dir: Path, record: dict, commit: str) -> dict:
    """Validate the evidence a completed version-1 run must have produced."""
    if (record.get("kind") != "layout-smoke-device-recognition" or record.get("schema_version") != 1
            or record.get("status") != "pass" or (record_dir / "INCOMPLETE").exists()):
        raise ValueError("expected a completed, passing layout smoke record")

    _expect("record", record["provenance"]["klt"], git_commit=commit)
    required_gates = {"pdk_version", "gen", "compose", "drc_curated", "extract_devices",
                      "lvs_match", "no_host_paths", *(f"lvs_{name}" for name in CONTROLS)}
    passed = set()
    for verdict in record["verdicts"]:
        if verdict["gated"] is True:
            name = verdict["name"]
            if verdict["status"] != "pass" or name in passed:
                raise ValueError(f"failed or duplicate gate: {name}")
            passed.add(name)
    if missing := required_gates - passed:
        raise ValueError(f"missing passing gates: {sorted(missing)}")

    device_reports = {"compose", "extract", *(f"gen_{block_id}" for block_id, _, _, _ in BLOCKS)}
    reports = device_reports | {"drc", "deck-info", *LVS_REPORTS}
    for name in ("default", "mr-feol"):
        if record["native_drc"][name]["status"] != "not_run":
            reports.add(f"drc-native-{name}")
    if unexpected := record["reports"].keys() - reports:
        raise ValueError(f"unexpected reports: {sorted(unexpected)}")
    raw_reports = {}
    for name in sorted(reports):
        filename = f"{name}.json"
        if record["reports"].get(name) != filename or not (record_dir / filename).is_file():
            raise ValueError(f"missing report: {filename}")
        try:
            raw = json.loads((record_dir / filename).read_text())
        except ValueError as exc:
            raise ValueError(f"invalid {filename}: {exc}") from exc
        if not isinstance(raw, dict) or "schema_version" not in raw:
            raise ValueError(f"incomplete report: {filename}")
        raw_reports[name] = raw
    if not (record_dir / "findings.md").is_file():
        raise ValueError("missing findings.md")

    inputs = {f"{TOP}.gds", f"{TOP}.spice", "compose.request.json", "reference.spice",
              *(f"{cell}.gds" for _, _, cell, _ in BLOCKS),
              *(f"{name}.request.json" for name in LVS_REPORTS),
              *(f"reference.{name}.spice" for name in CONTROLS)}
    if missing := inputs - record["inputs"].keys():
        raise ValueError(f"missing input digests: {sorted(missing)}")
    for name, meta in record["inputs"].items():
        path = record_dir / name
        if (Path(name).name != name or not path.is_file() or path.stat().st_size != meta["bytes"]
                or sha256(path) != meta["sha256"]):
            raise ValueError(f"changed or missing input: {name}")

    _check_reports(record_dir, raw_reports, record)
    return raw_reports


def check(record_dir: Path, klt: tuple[str, ...] = KLT) -> tuple[int, dict]:
    """Re-verify a completed record, its artifact inventory and the DRC/LVS reports."""
    _, state = toolchain_pin.require_pinned(klt)
    verdicts = [_verdict("pin", True, f"klt {state.version} at {state.git_commit} is the pinned build")]
    try:
        record = json.loads((record_dir / "record.json").read_text())
        if not isinstance(record, dict):
            raise ValueError("record.json must contain an object")
        reports = _check_record(record_dir, record, state.git_commit)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        verdicts.append(_verdict("record", False, f"invalid layout smoke record: {exc}"))
        return 1, {"record_id": record_dir.name, "status": "fail", "verdicts": verdicts}

    verdicts.append(_verdict("record", True, f"gates, reports and {len(record['inputs'])} input digests verified"))
    with tempfile.TemporaryDirectory() as scratch:
        # gen-compose identifies each source stream by decoded geometry, which
        # excludes GDS timestamps and differs from the bundle's byte digest.
        for block in reports["compose"]["blocks"]:
            stream = block["source_path"]
            code, stats, error = _klt(klt, ["stats", stream, "--geometry-digest"], record_dir,
                                      Path(scratch) / f"stats_{block['id']}.json")
            digest = block.get("source_digest")
            ok = (code == 0 and isinstance(stats, dict) and isinstance(digest, str)
                  and re.fullmatch(r"sha256:[0-9a-f]{64}", digest) is not None
                  and stats.get("geometry_digest") == digest and stats.get("top_cell") == block["cell_name"])
            detail = "cell and geometry match compose.json" if ok else "could not verify cell and geometry"
            verdicts.append(_verdict(f"check_{block['id']}", ok, f"{stream}: {detail} {error}".strip()))
        layout = f"{TOP}.gds"
        checks = {stem: ["lvs", "--check", f"{stem}.json", "--layout", layout, "--reference", reference]
                  for stem, reference in LVS_REPORTS.items()}
        for command in ("extract", "drc"):
            checks[command] = [command, "--check", f"{command}.json", layout]
        for stem, args in checks.items():
            code, _, err = _klt(klt, args, record_dir, Path(scratch) / f"{stem}.json")
            verdicts.append(_verdict(f"check_{stem}", code == 0, f"klt {' '.join(args)}: exit {code} {err}".strip()))
    status = "pass" if all(v["status"] == "pass" for v in verdicts) else "fail"
    return (0 if status == "pass" else 1), {"record_id": record.get("record_id"), "status": status,
                                            "verdicts": verdicts}


def _table(rows: list[list[str]], header: list[str]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines)


def _supersedes_section(supersedes: dict | None) -> list[str]:
    if not supersedes:
        return []
    return [
        "## What this record supersedes",
        "",
        f"It supersedes `{supersedes['record_id']}`, which stays unchanged as the record of its own run. "
        f"{supersedes['reason']}",
        "",
    ]


def render_findings(record: dict) -> str:
    """The human-readable record: every verdict, then what each verb found."""
    prov = record["provenance"]
    klt = prov["klt"]
    deck = prov.get("deck") or {}
    pdk = prov.get("pdk") or {}
    out = [
        f"# Layout device-recognition smoke -- {record['record_id']}",
        "",
        f"Status: **{record['status'].upper()}**. Run {record['created_utc']} with klt {klt['version']} "
        f"at `{klt['git_commit']}` (klayout {klt['klayout_version']}) on {pdk.get('variant')} "
        f"`{pdk.get('version')}` (resolved via {pdk.get('resolved_via')}). "
        f"Curated deck `sky130`: `{deck.get('content_hash')}`"
        + (", a released deck (a release label, not a DRC sign-off of these devices)"
           if deck.get("released") else ", **not a released deck**") + ".",
        "",
        "This is the layout harness's gating proof on sky130A -- one `sky130_fd_pr__nfet_g5v0d10v5`, "
        "one `sky130_fd_pr__pfet_g5v0d10v5` and one `sky130_fd_pr__cap_mim_m3_1` drawn with `klt gen` "
        "and composed with `klt gen-compose` -- not the charge pump's layout.",
        "",
        *_supersedes_section(record.get("supersedes")),
        "## Verdicts",
        "",
        _table([[v["name"], v["status"], "yes" if v["gated"] else "no", v["detail"]]
                for v in record["verdicts"]], ["verdict", "result", "gated", "what was seen"]),
        "",
    ]
    devices = record.get("extracted_devices") or []
    if devices:
        out += [
            "## What `klt extract --pdk` recognized",
            "",
            _table([[d["class"], f"`{d['model']}`", " ".join(d["nets"])] for d in devices],
                   ["deck class", "model written", "nets"]),
            "",
            "The `hvi` (75/20) marker is what selects the 5 V device: without `--pdk` the same "
            "devices extract as bare `M` cards, and a layout without the marker binds the deck's "
            "default 1.8 V flavour.",
            "",
        ]
        flag = record.get("flavour_flag") or {}
        if flag:
            out += [
                "`compare_mos_flavour` is what makes `klt lvs` refuse the wrong-flavour control: "
                f"the same 1.8 V reference compares `{flag.get('status_without_compare_mos_flavour')}` "
                f"without the flag and `{flag.get('status_with_compare_mos_flavour')}` with it. Every "
                "LVS request this repo writes sets it.",
                "",
            ]
    coverage = record.get("curated_drc_coverage") or {}
    if coverage:
        families = {k: len(v) for k, v in (deck.get("unmodeled_for_these_devices") or {}).items() if v}
        out += [
            "## How far `klt drc` reaches on these devices",
            "",
            f"The curated deck models {deck.get('enforced_rule_count')} rules "
            f"({len(coverage.get('checked') or [])} of them applied to this stream) and lists "
            f"{deck.get('unmodeled_rule_count')} it does not model. Of those, "
            + ", ".join(f"{n} `{f}.*`" for f, n in families.items())
            + (" concern exactly these device families." if families else " none concern these devices."),
            f"A `{coverage.get('status')}` verdict from the curated deck therefore does **not** establish that the "
            "thick-oxide devices or the MiM capacitor meet their own design rules; it establishes "
            "that the rules the deck did apply found no more than the violation count above. No DRC "
            f"sign-off for this block's devices exists. The gap was reported as {TOOL_GAP_ISSUE}; a "
            "`clean_partial` status names it, and does not check the missing rules.",
            "",
            "As `klt drc` reported it (`drc.json`):",
            "",
            *[f"- `{key}`: `{json.dumps(coverage.get(key))}`"
              for key in ("status", "violation_count", "known", "nothing_checked", "unknown", "unchecked_rules")],
            f"- `checked`: {len(coverage.get('checked') or [])} rule ids (listed in `record.json`)",
            "",
        ]
        skipped = coverage.get("skipped") or []
        if skipped:
            out += [
                "Unchecked rule families (`coverage.skipped`, verbatim):",
                "",
                _table([[f"`{e.get('id')}`", f"`{e.get('reason')}`", str(e.get("count")),
                         " ".join(e.get("missing") or []).replace("|", "\\|")] for e in skipped],
                       ["id", "reason", "count", "missing"]),
                "",
                "The gate accepts these because the smoke discloses them: "
                + "; ".join(f"{what} (`{key}`)" for key, what in DISCLOSED_UNCHECKED.items())
                + ". Any other family, skip reason or violation fails it.",
                "",
            ]
        for warning in coverage.get("voltage_domain_warnings") or []:
            out += [f"> klt: {warning.get('description')}", ""]
    native = record.get("native_drc") or {}
    if native:
        out += ["## The PDK's own decks through `klt drc --engine klayout`", ""]
        rows = []
        for name, info in native.items():
            if info.get("status") == "not_run":
                rows.append([name, info.get("deck", ""), "not run", info.get("reason", "")])
                continue
            rows.append([
                name, f"`{info.get('deck')}`", f"{info.get('status')} (exit {info.get('exit_code')})",
                f"{info.get('rule_category_count')} rule categories, {info.get('violation_count')} "
                f"violation(s); capm rules {'present' if info.get('has_capm_rules') else 'absent'}, "
                f"hvi rules {'present' if info.get('has_hvi_rules') else 'absent'}; klayout "
                f"{info.get('klayout_version')}" + (" (differs from the tested engine)" if info.get("klayout_version_mismatch") else ""),
            ])
        out += [_table(rows, ["run", "deck", "status", "what ran"]), ""]
        if native.get("default", {}).get("status") not in (None, "not_run", "error"):
            out += [
                "The default `sky130A.lydrc` this PDK ships hardcodes `FEOL = false`, so `--engine",
                "klayout --pdk sky130A` alone checks only BEOL and OFFGRID -- none of the diffusion,",
                "well, poly, implant or MiM rules. `sky130A_mr.drc` exposes `feol` / `beol` /",
                "`offgrid` / `seal` / `thr` as `-rd` globals (see `klt pdk decks`); with `feol=true`",
                "it is the route on this install that exercises the `capm` and `hvi` rules. Both runs",
                "report `coverage_unknown` (exit 4): klt cannot measure which rules a native deck",
                "executed, so neither is a clean verdict either. A native run also uses the standalone",
                "`klayout` application, which is a separate install from the pip module `klt` itself",
                "runs on; a version difference is reported, not refused.",
                "",
            ]
        lvs_notes = record.get("lvs_notes") or []
        if lvs_notes:
            out += ["## What `klt lvs` did not compare", ""] + [f"- {note}" for note in lvs_notes] + [""]
    out += [
        "## Reading the record",
        "",
        "Every file beside this one is the run's own: `*.json` are verbatim `klt --format json` "
        "reports, `*.request.json` the request documents, `reference*.spice` the LVS references, "
        "`smoke_devices.gds` the composed stream and `record.json` the digests and verdicts "
        "(`provenance.klt` is the build; the pin it was checked against is layout/toolchain.json). "
        "Re-verify with `python3 layout/smoke/run_smoke.py --check <this directory>`.",
        "",
    ]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Device-recognition smoke for the sky130A layout flow.")
    parser.add_argument("--out", default=None, help="record directory (default: layout/smoke/reports/<id>)")
    parser.add_argument("--klt", default=" ".join(KLT), help="command that runs klt (default: klt)")
    parser.add_argument("--check", metavar="DIR", default=None, help="re-verify a committed record")
    parser.add_argument("--json", action="store_true", help="print the verdict list as JSON")
    parser.add_argument("--supersedes", metavar="ID", help="record id this run replaces as current evidence")
    parser.add_argument("--because", metavar="TEXT", help="why it does (required with --supersedes)")
    args = parser.parse_args(argv)
    if bool(args.supersedes) != bool(args.because):
        parser.error("--supersedes and --because go together")
    if args.supersedes and not (REPORTS_DIR / args.supersedes / "record.json").is_file():
        parser.error(f"--supersedes: no record {args.supersedes!r} under {REPORTS_DIR.name}/")
    supersedes = {"record_id": args.supersedes, "reason": args.because} if args.supersedes else None
    klt = tuple(args.klt.split()) or KLT
    try:
        if args.check:
            code, result = check(Path(args.check).resolve(), klt)
        else:
            code, result = run(klt, Path(args.out).resolve() if args.out else None, supersedes)
    except (toolchain_pin.PinsError, toolchain_pin.ToolchainMissing, toolchain_pin.ToolchainDrift) as exc:
        print(exc, file=sys.stderr)
        return {toolchain_pin.PinsError: toolchain_pin.EXIT_MALFORMED,
                toolchain_pin.ToolchainMissing: toolchain_pin.EXIT_MISSING}.get(type(exc), toolchain_pin.EXIT_DRIFT)
    if args.json:
        print(json.dumps({"record_id": result.get("record_id"), "status": result["status"],
                          "verdicts": result["verdicts"]}, indent=2))
    else:
        print(f"{result['status'].upper()}: layout device-recognition smoke")
        for verdict in result["verdicts"]:
            mark = "PASS" if verdict["status"] == "pass" else "FAIL"
            print(f"  {mark} {verdict['name']}: {verdict['detail']}")
        if "record_dir" in result:
            print(f"record: {result['record_dir']} ({result['status']})")
    return code


if __name__ == "__main__":
    sys.exit(main())
