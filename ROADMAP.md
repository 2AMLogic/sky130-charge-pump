# Roadmap

This repository designs and verifies a switched-capacitor regulated boost
charge pump on the sky130 open PDK: it steps a 3.3 V on-chip supply up to a
regulated 5.0 V rail at up to 10 mA, using MIM flying capacitors and 5 V
thick-oxide (`g5v0d10v5`) switches, with every claim backed by a recorded
result. It is driving toward a ratified target specification, then a schematic
whose 45-corner sweep and transient SOA audit are on record, with each target
row graded under the conditions stated for that row, and from there up the
design-stage ladder in the
[README](README.md#status) (`spec` → `schematic-sim` → `layout-DRC-LVS-clean`
→ `extracted-verified` → `silicon`). As a canary it has a second job: every
gap it hits in klayout-tools is filed against the tool
([CLAUDE.md](CLAUDE.md), friction protocol).

The 45 PVT corners are the grid the schematic is characterised on, not a
blanket pass condition for every row. #3 sweeps the whole grid and runs the
SOA audit on every device at every corner. Each row is then graded where the
[README table](README.md#target-specification-draft--engineering-to-ratify-see-issue-1)
puts it: output regulation and load capability across all 45 corners, but
peak efficiency at `VIN` = 3.3 V, `tt`, 27 °C and 5–10 mA, and shutdown
leakage at 27 °C. A grid point outside a row's stated conditions is recorded
as characterisation; it is not a failure of that row. The area row is graded
on a layout, so it is not a schematic milestone. Where the draft table names
no corner set for a row (ripple, start-up), settling it belongs to the spec
record under #1, not to this file.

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
- **No layout, and no DRC sign-off path yet.** In the pinned smoke record the
  curated deck's `clean` verdict does not cover the thick-oxide or MiM rules
  (its findings count 154 rules modelled and 347 not), and the PDK's own
  decks answered `coverage_unknown`. That record stands as taken, on klt
  `213e27f1`. The gap was filed as
  [klayout-tools#10032](https://github.com/2AMLogic/klayout-tools/issues/10032),
  which closed on 2026-12-20 with
  [klayout-tools#10040](https://github.com/2AMLogic/klayout-tools/pull/10040)
  merged: by that PR's account the curated deck now answers `clean_partial`,
  naming the untranscribed rule family, when applicable thick-oxide or MiM
  checks are missing. That makes the verdict say the gap is there; it does
  not check those rules. The pin in `layout/toolchain.json` predates the
  fix, so no record here shows the new verdict, and no record here shows any
  check covering these devices' own rules.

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
  SOA results recorded append-only under `sim/` for the whole grid, each row
  graded under its own stated conditions (see the top of this file).
  Completing it is what moves the stage token to `schematic-sim`.
- **Run the grid on the batch backend.** PR #5 notes that
  `sim/harness/runner.py` still launches ngspice locally and that wiring
  `harness.cli run` to the batch backend was not done; [sim/README.md](sim/README.md)
  requires fleet grids to go through `klt sim`. No issue tracks this yet; #3
  needs it.
- **Carry the start-up finding into the design.** The bring-up doubler
  forward-biases its PMOS well junctions until the output charges (PR #5,
  "What the records found"); the n-well bias strategy in #1's decision record
  has to be shown to close it in #3's SOA audit.
- **Re-take the layout smoke on a klt build that carries the DRC fix.** The
  committed record on `213e27f1` stays as historical evidence; a later record
  supersedes it by saying why. The pin check refuses a moved build until the
  smoke is re-run and the pin bumped ([layout/README.md](layout/README.md)),
  and the smoke's `drc_curated` gate passes only on `status == "clean"`
  (`layout/smoke/run_smoke.py`), so the re-run has to settle what that gate
  accepts once the deck answers `clean_partial`. No issue tracks this yet;
  it does not wait on #1.

## Later

These follow from the README's stage ladder and repo layout; none has an
issue yet.

- **Layout, DRC and LVS** through klayout-tools → `layout-DRC-LVS-clean`, and
  the first measured area against the README's area row. What counts as
  DRC-clean for the thick-oxide and MiM devices is open question 2.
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
- **DRC sign-off for the block's devices** waits on a decision, not on the
  tool: which checks have to cover the thick-oxide and MiM rules before a
  layout of this block counts as signed off (open question 2).
  [klayout-tools#10032](https://github.com/2AMLogic/klayout-tools/issues/10032)
  is closed and is no longer what this waits on.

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
2. Which checks have to cover the 5 V thick-oxide and MiM devices before a
   layout of this block counts as DRC-signed-off? The curated `sky130` deck
   does not transcribe their rule families; since
   [klayout-tools#10040](https://github.com/2AMLogic/klayout-tools/pull/10040)
   it reports that as `clean_partial` instead of `clean`. In the smoke
   record the PDK's `sky130A_mr.drc` with `feol=true` ran `capm` and `hvi`
   rules but answered `coverage_unknown`, and by that PR's notes the
   `hvdifftap` and `hvpoly` rules sit only in the FEOL block that
   `sky130A.lydrc` ships switched off. Given the answer, may layout work
   start under a recorded partial-coverage verdict, or does it wait until
   the chosen checks run and cover these devices?
3. Are the README's stretch targets (2.7–3.63 V input range, 15 mA load,
   0.45 mm² area, ±2.5 % accuracy, 30 mVpp ripple, 68 % efficiency) goals
   the design should spend effort on after the target rows are met, or
   reference points only? PR #7 reports the 15 mA and area stretch goals
   unmet in its worked sizing.
4. Is verifying the pump against the sibling `sky130-bandgap` reference
   (rather than an ideal external `VREF`) in scope for this repository at any
   stage, or does that belong to an integrator?
