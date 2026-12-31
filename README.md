# sky130-charge-pump

A Switched-capacitor regulated boost charge pump on 5 V thick-oxide CMOS and MIM capacitors on the [sky130](https://github.com/google/skywater-pdk) open PDK,
designed by AI agents driving
[klayout-tools](https://github.com/2AMLogic/klayout-tools) and the open-source
flow — xschem + ngspice, with layout, DRC, and LVS through klayout-tools.

It steps a 3.3 V on-chip supply up to a regulated 5.0 V output rail using inductorless switched-capacitor MIM flying stages and 5 V thick-oxide CMOS switches with pulse-skip/frequency regulation and clean startup/shutdown sequencing.

## Status

```
Area (measured, post-layout): not yet measured
Design stage: spec
```

<!-- The two fields above are correct as they stand for a repo where nothing is
     built yet, so there is nothing to fill in here — only to keep current. They
     are a fixed-location summary a chip-level integrator reads without parsing
     the prose below, so the keys, their spelling, and their order do not change.

     Area (measured, post-layout): the as-built area of a DRC-clean,
     LVS-matched layout, as a number with units (e.g. 1.059 mm²), taken from
     this repo's own committed measurement. Never a target, a plan, or an
     estimate — the proposed bound is the AREA row of the target-specification
     table below. Until a layout exists, the literal "not yet measured".

     Design stage: exactly one token, from this ladder, in order —
     spec | schematic-sim | layout-DRC-LVS-clean | extracted-verified | silicon
     — describing what this repo has produced and recorded evidence for, never
     what it is aiming at. One token; not a range, not a hedge, not prose. -->

**Specification phase.** The five-port converter has a transistor-level
candidate. Its nominal startup records show forward-biased junctions and
excess reverse body voltage. Full-corner qualification remains open.
[Schematic and sizing](design/README.md) · [Measured conditions](sim/converter/RESULTS.md)

The graded T1 evidence checklist is
[`signoff/t1-report.json`](signoff/t1-report.json): 1 of 11 items met (item 10,
repo hygiene). See [`signoff/README.md`](signoff/README.md).

**Not being built yet:**
- **Bandgap voltage reference.** The 1.20 V feedback reference (`VREF`) is supplied externally or from sibling [`sky130-bandgap`](https://github.com/2AMLogic/sky130-bandgap).
- **High-voltage (>10 V) non-volatile flash erase/program pump** (this block targets regulated `5.0 V` at milliamps within SKY130 `g5v0d10v5` thick-oxide gate/drain SOA limits).

## Built agent-native

Every specification, decision record, testbench, and line of documentation in
this repo is produced by AI agents working from a ratified spec and an
append-only evidence trail — not human-authored work that agents merely
assisted with. Verification is the product: every claim traces to a recorded
result. Where the agents hit friction with the open-source tooling — most often
[klayout-tools](https://github.com/2AMLogic/klayout-tools) — that friction gets
filed as a public issue against the tool itself, so the fix benefits everyone
using sky130, not just this repo.

## Target specification (RATIFIED in part 2026-12-29, see issue #1 and record 0002)

Record 0002 submits the input supply and reference conditions (IN.1, IN.3)
and device screens (SOA.1–3, SOA.6) for ratification. They bind on merge.
Output, efficiency, settling, shutdown, peak-output and area targets remain
proposed. Every block compliance grade remains **unmet**. The standalone well-selector fragments and the integrated candidate have
separate device-stress records (issues #34 and #3).
[Ratification scope](spec/decision-records/0002-partial-ratification.md) ·
[Target specification](spec/target-spec.md)

| Parameter | Target | Stretch |
|---|---|---|
| Input supply (`VIN`) | 3.3 V ± 10% (`2.97–3.63 V`) across `-40 °C` to `125 °C` | `2.7–3.63 V` |
| Regulated output voltage (`VOUT`, `I_LOAD` = 0–10 mA) | `5.00 V ± 4%` (`4.80–5.20 V`) across all 45 PVT corners | `±2.5%` |
| Continuous load current capability (`I_LOAD,max`) | `>= 10 mA` across all PVT corners | `>= 15 mA` |
| Output peak-to-peak voltage ripple (`I_LOAD = 10 mA`, `100 pF` on-die ∥ `100 nF` external) | `<= 60 mVpp` | `<= 30 mVpp` |
| Peak power conversion efficiency (`VIN = 3.3 V`, `I_LOAD` = 5 and 10 mA, `tt`, `27 °C`) | `>= 60%` at both loads | `>= 68%` |
| Startup settling time (`EN` rising to `VOUT` within `±4%`, `C_OUT = 100 pF` on-die / `1 nF` test load) & inrush current | `t_start <= 50 µs` (`C_LOAD = 1 nF`), peak device `abs(V_GS), abs(V_GD) <= 5.5 V` and `abs(V_DS) <= 10.5 V` | — |
| Shutdown leakage (`EN = 0`, `27 °C`) & post-layout macro area | `I_Q,off <= 1 µA`; `Area <= 0.65 mm²` | `Area <= 0.45 mm²` |

At each PVT corner, verify the steady-state mean output at 0, 5 and 10 mA
with 100 nF external decoupling. A full 0–10 mA pass also needs the loads
between those samples covered, as specification §4 states. The row also
carries a grade with 1 nF external and the two R/C skews at 10 mA. The proposed
instantaneous ceiling is 5.20 V. The 50 µs start-up target covers no load
and 1 nF external across all 45 corners. Settling with the 100 nF operating
capacitor remains unbounded. The 1 µA shutdown target covers 27 °C and
3.3 V across all five process sections. The separate 125 °C target is 5 µA.

Issue #1 stays open for the proposed items. A separate EE reviewer and a
separate market reviewer, neither the author of the PR or of the design, read centrally pinned
instructions and record their reviews against the PR's current head; the
operator then ratifies, and the `2am/ratification` status turns green. The
review instructions are not stored in this repo, and a new push to the PR
starts the reviews over.

## Reproducing recorded results

Run everything from the repository root. Records are append-only: each
`--check` verifies a committed one, and a run without it writes a new one.

**Hermetic suite** (Python 3.12+ and `pytest==9.2.0`; no PDK, ngspice or klt):

```
npm run lint
npm run check:ci
```

**Layout records** need klayout-tools 0.10.10 and sky130A at the revision
`sim/pdk.json` names (details and the pin: [`layout/README.md`](layout/README.md)):

```
KLT="uvx --from klayout-tools==0.10.10 klt"
python3 layout/smoke/run_smoke.py --klt "$KLT" --check layout/smoke/reports/$(cat layout/smoke/reports/LATEST)
python3 layout/mim_parasitics/run_mim_parasitics.py --klt "$KLT" --check layout/mim_parasitics/reports/$(cat layout/mim_parasitics/reports/LATEST)
```

Drop `--check <dir>` to take a new record. An older smoke record needs the klt
build and checkout named in [`layout/README.md`](layout/README.md).

**Signoff records** (T1 item 10 and the graded report):

```
KLT="uvx --from klayout-tools==0.10.10 klt"
$KLT signoff --attest 10 --inventory signoff/item10.inventory.json --check signoff/item10.attestation.json
$KLT signoff --manifest signoff/block-manifest.json --check signoff/t1-report.json
```

**Simulation** records cover [devices](sim/device-char/README.md),
[circuit fragments](sim/probes/spec-0001/README.md) and
[well selectors](sim/well-bias/README.md). The
[harness](sim/README.md) also provides bring-up probes. Full-converter
verification belongs to issue #3.

## Repo layout

```
design/        schematics (xschem)
layout/        physical verification (DRC/LVS) + its tooling; artifact locations set by the adopted flow
measurements/  silicon characterization (empty until tape-out)
signoff/       T1 signoff manifest, item 10 record, graded report
sim/           analog testbenches + PVT corner results
spec/          ratified spec + decision records
ROADMAP.md     hand-written project direction
WORK_LOG.md    merged pull requests and closed issues
WORK_PLAN.md   backlog snapshot
```

## License

Apache License 2.0 — see [LICENSE](LICENSE).
