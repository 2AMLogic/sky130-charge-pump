# Roadmap

This repository designs and verifies a switched-capacitor regulated boost
charge pump on the sky130 open PDK: it steps a 3.3 V on-chip supply up to a
regulated 5.0 V rail at up to 10 mA, using MIM flying capacitors and 5 V
thick-oxide (`g5v0d10v5`) switches, with every claim backed by a recorded
result. It is driving toward a ratified target specification, then a schematic
that meets every row of it across all 45 PVT corners with every device inside
its terminal-voltage SOA, and from there up the design-stage ladder in the
[README](README.md#status) (`spec` → `schematic-sim` → `layout-DRC-LVS-clean`
→ `extracted-verified` → `silicon`). As a canary it has a second job: every
gap it hits in klayout-tools is filed against the tool
([CLAUDE.md](CLAUDE.md), friction protocol).

Status as of 2026-12-21, `main` @ `cc7d112`. This file orders the work. It is
not evidence and not the spec: the target rows live in the
[README](README.md#target-specification-draft--engineering-to-ratify-see-issue-1)
until `spec/` is ratified, the rules for changing them live in
[CLAUDE.md](CLAUDE.md), and the records live under `sim/` and
`layout/smoke/reports/`. `WORK_PLAN.md` is a generated snapshot of the
tracker, not direction.

## Where it stands

Design stage: **`spec`**. Area: **not yet measured**
([README](README.md#status)). Nothing is designed, taped out or measured.

Done and evidenced on `main`:

- **Harness (#2, closed by PR #5).** The 45-corner deck generator (5 process
  corners × 3 supplies × 3 temperatures), the transient SOA checker
  (`|V_GS|`, `|V_GD|` ≤ 5.5 V, `|V_DS|` ≤ 10.5 V, junction forward bias, a
  thin-oxide guard) with planted-fault negative controls, and hermetic pytest
  in CI ([sim/README.md](sim/README.md), `.github/workflows/ci.yml`).
- **Layout toolchain pin and device-recognition smoke.** `klt` extraction and
  LVS recognise the 5 V NFET, 5 V PFET and met3 MiM, and LVS rejects three
  planted corruptions ([layout/README.md](layout/README.md), record
  [`20261220-094615-213e27f1`](layout/smoke/reports/20261220-094615-213e27f1/findings.md)).

Not done:

- **No ratified spec.** The README table is a draft; [spec/](spec/README.md)
  is a placeholder on `main`.
- **No schematic** ([design/](design/README.md)), so no simulation record for
  the block: the 45-corner grid has been composed but never executed
  ([sim/README.md](sim/README.md), PR #5 "Gap").
- **No layout, and no DRC sign-off path yet.** The curated deck's `clean`
  verdict does not cover the thick-oxide or MiM rules (the smoke findings
  count 154 rules modelled and 347 not), tracked at
  [klayout-tools#10032](https://github.com/2AMLogic/klayout-tools/issues/10032).

## Now

- **#1 — target specification and topology/SOA decision record**
  (`loom:very-important`). PR #7 carries the proposed `spec/target-spec.md`
  and `spec/decision-records/0001-stage-topology-and-soa-plan.md`. Both are
  `Status: proposed`; ratification is a separate step under
  [CLAUDE.md](CLAUDE.md): EE and market reviews of the final head by distinct
  reviewers, then the operator ratifies and `2am/ratification` turns green.
  PR #7's own body lists margins its worked sizing leaves open (the 5 mA
  efficiency point, high-line switch resistance, the 15 mA and area stretch
  goals); those are for review, not for agents to relax.

## Next

- **#3 — schematic capture and 45-corner sweeps.** Regulated cross-coupled
  pump in `design/`; load, ripple, efficiency, startup, shutdown-leakage and
  SOA results recorded append-only under `sim/`. Completing it is what moves
  the stage token to `schematic-sim`.
- **Run the grid on the batch backend.** PR #5 notes that
  `sim/harness/runner.py` still launches ngspice locally and that wiring
  `harness.cli run` to the batch backend was not done; [sim/README.md](sim/README.md)
  requires fleet grids to go through `klt sim`. No issue tracks this yet; #3
  needs it.
- **Carry the start-up finding into the design.** The bring-up doubler
  forward-biases its PMOS well junctions until the output charges (PR #5,
  "What the records found"); the n-well bias strategy in #1's decision record
  has to be shown to close it in #3's SOA audit.

## Later

These follow from the README's stage ladder and repo layout; none has an
issue yet.

- **Layout, DRC and LVS** through klayout-tools → `layout-DRC-LVS-clean`, and
  the first measured area against the README's area row.
- **Extracted verification** → `extracted-verified`, with MIM bottom-plate
  parasitics in the `pex`-extracted efficiency simulations
  ([CLAUDE.md](CLAUDE.md)).
- **Silicon characterisation** in [measurements/](measurements/README.md),
  empty until tape-out.

## Blocked and waiting

- **#3** waits on **#1**: the ratified rows and sizing equations fix what the
  design is verified against.
- **PR #7** is held for ratification (tracked in the digest, #8); it merges
  only on the path [CLAUDE.md](CLAUDE.md) describes.
- **DRC sign-off for the block's devices** waits on
  [klayout-tools#10032](https://github.com/2AMLogic/klayout-tools/issues/10032).

## Not planned

From the [README](README.md#status):

- **A bandgap voltage reference.** The 1.20 V `VREF` is supplied externally
  or from the sibling [`sky130-bandgap`](https://github.com/2AMLogic/sky130-bandgap).
- **A high-voltage (>10 V) flash erase/program pump.** This block targets a
  regulated 5.0 V at milliamps inside the `g5v0d10v5` SOA limits.

From [CLAUDE.md](CLAUDE.md):

- **Relaxing the ratified spec to make a result pass**, or deleting a
  recorded result; a record is superseded only by a later one that says why.
- **1.8 V thin-oxide devices in the pumped path.**

## Open direction questions

1. Is this block intended to reach `silicon`, and if so on what vehicle? The
   README ladder and `measurements/README.md` ("empty until tape-out") imply
   a tape-out, but nothing in the repository names one or says where the
   canary stops.
2. Should layout work start before
   [klayout-tools#10032](https://github.com/2AMLogic/klayout-tools/issues/10032)
   is resolved (recording the uncovered thick-oxide and MiM rules as a known
   gap), or wait until a deck that covers them exists?
3. Are the README's stretch targets (15 mA load, 0.45 mm² area, ±2.5 %
   accuracy, 30 mVpp ripple, 68 % efficiency) goals the design should spend
   effort on after the target rows are met, or reference points only? PR #7
   reports the 15 mA and area stretch goals unmet in its worked sizing.
4. Is verifying the pump against the sibling `sky130-bandgap` reference
   (rather than an ideal external `VREF`) in scope for this repository at any
   stage, or does that belong to an integrator?
