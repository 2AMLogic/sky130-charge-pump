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

The [target specification](spec/target-spec.md) defines the limits in §3.4
and §4. [Record 0002](spec/decision-records/0002-partial-ratification.md)
lists the ratified input conditions and device screens, and the evidence
needed before the proposed converter targets return for ratification. The
[README table](README.md#target-specification-ratified-in-part-2026-12-29-see-issue-1-and-record-0002) summarises the targets.

Issue #3 characterises all 45 PVT corners and audits every device at every
corner. At each corner the regulation sweep samples 0, 5 and 10 mA within
proposed 0–10 mA range. Measure load capability, ripple at 10 mA and no-load
start-up across all 45. Measure efficiency at both 5 and 10 mA at
`VIN` = 3.3 V, `tt`, 27 °C. The 1 µA shutdown target covers 3.3 V and
27 °C across all five process sections. Record hot leakage separately.
AREA.1 awaits the routed, DRC-clean, LVS-matched layout.

Status as of 2026-12-29. This file orders the work. [CLAUDE.md](CLAUDE.md)
sets the rules for changing the spec. Evidence lives under `sim/` and
`layout/smoke/reports/`. `WORK_PLAN.md` is a generated tracker snapshot.

## Where it stands

Design stage: **`spec`**. Area: **not yet measured**
([README](README.md#status)). Device and circuit-fragment probes have
results. The complete converter has yet to be designed and verified.

Done and evidenced on `main`:

- **Specification and topology record (#1).** PR #7 merged the proposed
  specification and [record 0001](spec/decision-records/0001-stage-topology-and-soa-plan.md)
  at `1898abd` on 2026-12-29.
- **Harness (#2, closed by PR #5).** The 45-corner deck generator (5 process
  corners × 3 supplies × 3 temperatures), the transient SOA checker
  (`|V_GS|`, `|V_GD|` ≤ 5.5 V, `|V_DS|` ≤ 10.5 V, junction forward bias, a
  thin-oxide guard) with planted-fault negative controls, and hermetic pytest
  in CI ([sim/README.md](sim/README.md), `.github/workflows/ci.yml`).
- **Layout toolchain pin and device-recognition smoke.** `klt` extraction and
  LVS recognise the 5 V NFET, 5 V PFET and met3 MiM, and LVS rejects three
  planted corruptions ([layout/README.md](layout/README.md), record
  [`20261225-081054-a798840b`](layout/smoke/reports/20261225-081054-a798840b/findings.md),
  on klt 0.10.10). It supersedes
  [`20261220-094615-213e27f1`](layout/smoke/reports/20261220-094615-213e27f1/findings.md),
  which is kept as historical evidence.

- **T1 signoff record (#17).** The graded checklist,
  [`signoff/t1-report.json`](signoff/t1-report.json), shows 1 of 11 items met:
  item 10, repo hygiene. CI re-checks it ([signoff/README.md](signoff/README.md)).

Not done:

- **Spec only partly ratified.** Record 0002 covers IN.1, IN.3, SOA.1–3
  and SOA.6. The performance and area targets, the SOA.5 output ceiling,
  sizing and well bias stay proposed under #1.
- **No qualified schematic.** The [first candidate](design/README.md) failed its
  device screens. Its replacement, the
  [all-NMOS converter](design/nmos_pump/README.md) (#50), passes its
  [1 nF start-up and shutdown-current screens](sim/nmos-pump/README.md) at
  nominal VREF. At 1.212 V the 1 nF start exceeds the proposed 5.20 V ceiling.
  Starting into 100 nF and the falling EN edge also overstress devices. Issue
  #3 covers these failures, load, ripple, efficiency and settling.
- **No layout, and no DRC sign-off path yet.** In the current smoke record the
  curated deck answers `clean_partial` with zero violations: it names the
  `capm` MiM rules and the thick-oxide rules it has not transcribed
  ([klayout-tools#10040](https://github.com/2AMLogic/klayout-tools/pull/10040)),
  and the PDK's own decks answer `coverage_unknown`. The verdict says the gap
  is there; it does not check those rules, and no record here shows any check
  covering these devices' own rules.

## Now

- **#1 — finish the target specification and topology/SOA decisions.**
  PR #40 submits record 0002 for partial ratification. It covers D1 (2:1
  conversion), D7's parasitic accounting rule, D8's stress audit and D9's
  grid and loads within the record's scope. #1 stays open for D2–D6, the
  numeric parasitic budgets and the items under
  [Still proposed](spec/decision-records/0002-partial-ratification.md#still-proposed).
  Ratification requires distinct EE and market reviewers at the final head,
  operator ratification and a green `2am/ratification`. The limits bind
  when PR #40 merges.

## Next

- **#3 — schematic capture and 45-corner sweeps.** Regulated cross-coupled
  pump in `design/`; load, ripple, efficiency, startup, shutdown-leakage and
  SOA results recorded append-only under `sim/` for the whole grid, each row
  graded under its own stated conditions (see the top of this file).
  Completing it is what moves the stage token to `schematic-sim`.
- **Run the grid on the batch backend.** `harness.cli run --backend batch`
  submits the grid as one `klt sim` request
  ([sim/README.md](sim/README.md#the-batch-backend)). Issue #3 runs the
  converter through it.
- **Resolve well bias (#34).** The bring-up doubler forward-biases its PMOS
  well junctions until the output charges. Every selector in the
  ideal-capacitor fragment bench failed the 0 V candidate-well check at all
  45 start-up corners. Issue #3 must audit the implemented well circuit
  through every D8 state with D7 parasitics.
  [Selector results](sim/well-bias/results/summary.md)

## Later

These follow from the README's stage ladder and repo layout; none has an
issue yet.

- **Layout, DRC and LVS** through klayout-tools → `layout-DRC-LVS-clean`, and
  the first measured area against AREA.1. What counts as DRC-clean for the
  thick-oxide and MiM devices is open question 2.
- **Extracted verification** → `extracted-verified`, with MIM bottom-plate
  parasitics in the `pex`-extracted efficiency simulations
  ([CLAUDE.md](CLAUDE.md)).
- **Silicon characterisation** in [measurements/](measurements/README.md),
  empty until tape-out.

## Blocked and waiting

- **#3** can use IN.1 and IN.3 and grade SOA.1–3 and SOA.6 once PR #40
  merges. Use D2–D6 as a starting design and measure OUT.1–3, EFF.1, ST.1,
  SD.1 and SOA.5 on the complete schematic for #1. AREA.1 awaits layout.
  SOA.2 remains unmet until a self-powered well circuit passes the signed
  junction check across P45.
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
   does not transcribe their rule families; the smoke record reports that as
   `clean_partial` (the smoke gate accepting it is a toolchain check, not an
   answer to this question). In the smoke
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
