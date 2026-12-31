# 0002 — Partial ratification of the target specification

- **Status**: RATIFIED (partial; scope below). It binds only once the pull
  request that adds it has merged under `CLAUDE.md`'s ratification procedure.
- **Date**: 2026-12-29
- **Author**: Builder agent, issue #1
- **Decides**: which rows, conditions and decisions of
  [`../target-spec.md`](../target-spec.md) and record
  [0001](0001-stage-topology-and-soa-plan.md) are ratified, and which stay
  proposed
- **Change class**: spec rows and bounds (EE review and market review)

## Context

PR #7 merged the specification and record 0001 as `proposed`, as an evidence
record. The operator's ruling there was that nothing was ratified, no limit
was relaxed, each failed row stays `unmet`, and a later ratification needs
both reviews at its own head
([PR #7 comment](https://github.com/2AMLogic/sky130-charge-pump/pull/7#issuecomment-8198306124)).
This record submits the two input conditions and four device screens for
ratification. Device and fragment probes establish how to exercise those
screens. Block performance and area remain proposed pending evidence from
the complete converter. Every block compliance grade remains `unmet`.

## Ratified

### Rows

| Row | Bound | Points that count | Load and capacitance |
|---|---|---|---|
| IN.1 | `VIN` 2.97–3.63 V, −40 to 125 °C | the P45 axes | — |
| IN.3 | `VREF` 1.200 V ± 1 % at the loaded pin, source ≤ 1 kΩ | OUT.1 runs at the 1.188 V and 1.212 V pin endpoints as well as nominal | — |
| SOA.1 | `\|VGS\|`, `\|VGD\|` ≤ 5.5 V, `\|VDS\|` ≤ 10.5 V | every device, P45, every state of specification §6 | — |
| SOA.2 | signed anode − cathode ≤ 0 V on every body, well and diode junction | as SOA.1 | — |
| SOA.3 | `g5v0d10v5` devices only | every MOSFET | — |
| SOA.6 | at every instant, source-to-body and drain-to-body reverse bias ≤ 5.5 V on every MOSFET | as SOA.1 | — |

`P45`, the evaluation definitions, the model pin and the input, enable and
reference sources are those of specification §2. The R/C skews and the 1 nF
grade belong to proposed rows, and mismatch Monte Carlo stays proposed.

### Decisions of record 0001

- **D1**, the 2:1 conversion ratio.
- **D7, accounting rule only.** Every simulation used to verify the complete
  converter's performance or stress includes bottom-plate-to-`VSS` and
  flying-node-to-`VSS` parasitics for each flying capacitor, including those
  in any auxiliary pump. Use explicit estimates before layout and extracted
  capacitances after layout. The numeric budgets (α_bp ≤ 0.015, α_fn ≤ 0.01)
  are sizing inputs and stay proposed.
- **D8**, the states and metrics of the terminal-stress audit, for the
  ratified SOA rows. Its metrics and bounds are unchanged, including
  `vbs_reverse` and `vbd_reverse` ≤ 5.5 V on every MOSFET.
- **D9**, the grid and loads, without the R/C skews and mismatch Monte Carlo.

## Still proposed

The following targets retain their numerical bounds and test conditions.
Issue #3 must record the closed-loop, self-supplied converter measurements
in [specification §8](../target-spec.md#8-commercial-context) before these
schematic targets return for ratification. AREA.1 requires the bounding box
of the routed, DRC-clean, LVS-matched macro.

| Row | Proposed bound | Verification points | Load and capacitance |
|---|---|---|---|
| OUT.1 | steady-window mean `VOUT` 4.80–5.20 V throughout the 0–10 mA load range | all of P45, plus the two R/C skews at 10 mA | 0, 5 and 10 mA with 100 pF on-die ∥ 100 nF external, and an additional grade with 1 nF external |
| OUT.2 | OUT.1 still holds at 10 mA | all of P45 | 10 mA; 100 pF ∥ 100 nF |
| OUT.3 | ripple ≤ 60 mVpp (maximum − minimum, steady window) | all of P45 and the two R/C skews | 10 mA; 100 pF ∥ 100 nF |
| EFF.1 | η ≥ 60 % at **each** of 5 and 10 mA | `tt`, 27 °C, `VIN` = 3.30 V | 100 pF ∥ 100 nF |
| ST.1 | `t_start` ≤ 50 µs; SOA.1–SOA.5 hold through the transient | all of P45 and the two R/C skews | **no load**, from 0 V and each §2 pre-bias with 100 pF ∥ 1 nF. Start-up with 100 nF external has no time bound |
| SD.1 | `I_Q,off` ≤ 1 µA | 27 °C, `VIN` = 3.30 V, all five process sections | `EN` = 0, no load, 100 pF ∥ 100 nF |
| AREA.1 | ≤ 0.65 mm² | the finished DRC-clean, LVS-matched layout | flying capacitors on-die, inside the area |
| SOA.5 | instantaneous `VOUT` ≤ 5.20 V | every transient, P45 | — |

The README table at `cc7d112` left three readings open. Record 0002
adopts the stricter reading of each.

- EFF.1's "peak efficiency, 5–10 mA" means both loads pass. A best-of-range
  reading would let 10 mA alone pass.
- The README shutdown row specifies `EN` = 0 and 27 °C. The proposed SD.1
  row at `1898abd` supplies `VIN` = 3.30 V. All five process sections count.
- OUT.1 bounds the time mean. A mean outside the band between sampled loads
  also fails OUT.1. Passing at 0, 5 and 10 mA alone is reported as a pass at
  the sampled loads. Reporting OUT.1 met also needs evidence for the loads
  between them: a 0–10 mA swept or finely stepped run that covers the loads
  where the regulator changes its pulse-skipping pattern, or an argument
  that bounds the mean there. The proposed SOA.5 screen uses the instantaneous output.
  The 0.30 V drain-rise allocation is a design budget. The peak
  remains unverified until the free-output and device traces are available.

The stretch values in specification §4 are design goals.

| Item | Why not now | Effect on issue #3 |
|---|---|---|
| IN.2 enable levels | no README row; not needed to grade one | record measured values |
| REG.1–REG.3 | loop not designed | record measured values alongside the proposed OUT.1 sweep |
| EFF.2 no-load current | controller not designed | record it |
| ST.2 inrush, overshoot, pre-biased restart | restart path open (D5) | record it; SOA rows still grade during restart |
| SD.1 at 125 °C | hot leakage not measured | record it separately from the 27 °C target |
| SD.2 hold-up leakage and discharge | circuit not designed | record it; SOA rows still grade in shutdown |
| SOA.4 MiM plates ≤ 5.5 V | no published basis | report plate voltage |
| n-well-to-substrate reverse voltage | no published bound here; SOA.6 does not cover it | report it |
| `Area-Eff`, the layout-efficiency companion of AREA.1 | no layout exists to set analog bounds from. Setting them needs the DRC-clean, LVS-matched block's `klt economy` report: per-edge dead margins, bounding-box tightness and utilization, with the guard rings, spacing and MiM plate placement that account for them | record the report with the AREA.1 measurement |
| mismatch Monte Carlo | additional runs | run them; report separately from the grade |
| **D2** switch drive | not shown to deliver | free to change, by a new record |
| **D3** well bias | **no circuit meets SOA.2** (below) | blocks an SOA.2 pass |
| **D4** regulation, **D5** start-up and shutdown | unverified | starting point only |
| **D6** sizing and Appendix C | margins negative or thin (below) | starting point only |

## Disposition of the specification §7 review items

| § 7 | Item | Disposition | Effect on issue #3 |
|---|---|---|---|
| 1 | 5 mA efficiency | proposed at 60 % at each load pending converter energy measurements | must measure; a miss is `unmet` |
| 2 | reference source | the pin condition (IN.3) is ratified; choosing a source is deferred | grade with an ideal source behind ≤ 1 kΩ |
| 3 | clock range | deferred (D6) | measure the loaded crossing before fixing an oscillator |
| 4 | output-switch drive | deferred (D2) | free to choose |
| 5 | junction polarity | SOA.2 ratified at ≤ 0 V; D3 deferred (#34) | cannot pass SOA.2 until a well circuit exists |
| 6 | proposed rows | IN.3 and SOA.6 ratified. SOA.5 awaits simultaneous output and terminal traces. The other additions stay proposed | as the table above |
| 7 | start-up under load | 50 µs proposed at no load with 1 nF external. Loaded and 100 nF operating-capacitance starts have no settling bound | record loaded start-up time |
| 8 | off-die flying capacitors | not supported: AREA.1 counts on-die capacitors | on-die only |
| 9 | 15 mA stretch | a goal only | does not gate |
| 10 | high line and restart | High-line delivery and restart remain open. OUT.1 and OUT.2 apply at 3.63 V in enabled steady state. The ratified SOA checks cover every D8 state, including restart and shutdown. | verify high-line regulation and delivery, and audit stress through restart and shutdown |

## Validation of the worked sizing

`python3 sim/probes/spec-0001/sizing.py` reproduces the first packet and the
low-line screen.
[`python3 sim/probes/spec-0002/validate_sizing.py`](../../sim/probes/spec-0002/validate_sizing.py)
reproduces the nominal zero-parasitic reference from equation 2. At 10 mA,
x = 0.1068, y = 0.1283, `R_out` = 52.78 Ω and `I_del` = 10.380 mA give a
required rail of 2.248 V. With 2 % bottom-plate and 1 % flying-node
parasitics, the 5 and 10 mA points give 9.346 and 10.082 mW of fixed power
and 59.04 % and 65.72 % efficiency, respectively. The flying and output
MiM areas are 0.50 and 0.05 mm². No arithmetic or unit
error was found. This validates the arithmetic, not the model's assumptions.

Traceability of the sizing inputs:

| Quantity | Value | Where it comes from |
|---|---|---|
| flying capacitance, clock | 2 × 500 pF, 24 MHz | **chosen**; checked against D6 equations 3 and 6 |
| MiM density | 2 fF/µm² | PDK model (specification §3.2) |
| switch W / L | NMOS 1500 / 0.5 µm, PMOS 1000 / 0.5 µm | **chosen** W; L as characterized (B.8, `sim/device-char/`) |
| PMOS on-resistance, N0 | 5.05 kΩ·µm | B.8; re-measured 5.053 in `sim/device-char/results/ron.csv` |
| NMOS on-resistance, N0 | 9.59 kΩ·µm at `VGS` 1.7 V | B.2 supplies D6's input. B.8 reports 9.58 kΩ·µm, and the [repeat measurement](../../sim/device-char/results/b8.csv) gives 9.58153 kΩ·µm. |
| driver resistance | 10 Ω per leg | **assumed**; no driver W / L exists |
| gate capacitance | 1.69 / 1.54 fF/µm | B.8 at 1.7 V |
| handover, auxiliary and controller loads | 4 ns, 10 µA, 0.62 mW, 0.2 mA | **assumed** |
| plate parasitics | α_bp 2 %, α_fn 1 % | **assumed**; extraction below |

## Evidence since record 0001

- **Plate parasitics.** The extraction record
  [`20261225-101332-a798840b`](../../layout/mim_parasitics/reports/20261225-101332-a798840b/findings.md)
  gives 0.931 % bottom-plate for a bare 30 µm plate, nominal interconnect
  corner, not silicon. The same record gives 4.616 % for a 50 µm test plate
  over grounded met2. At the bare-plate α_bp = 0.931 %, with α_fn held at
  1 %, the same analytical model gives 61.5 / 67.4 % and still misses the low-line rail
  limit (required 2.956 V against 2.920 V). At α_bp = 1.5 % the 5 mA figure
  is 60.16 %, a margin of 0.16 point. At α_bp = 4.616 % the model gives
  53.76 % and 61.89 % at 5 and 10 mA; this is a sensitivity example. The
  routed converter array has not been extracted.
- **Switch charge.** `sim/device-char/` measures 7.13 fC/µm of PMOS gate
  charge to 5 V at `tt` 27 °C (`VBS` = 0), below the 7.7 fC/µm that D6's
  constant capacitance implies. The sizing does not credit this.
- **Well bias.** The selector fragments use prescribed ideal waveforms and
  record 0/45 candidate-well junction passes for every candidate in each
  scenario it ran. In the frozen start-up and collapse decks, `cpu1_pump`
  and `cpu2_pump` are ideal 1 pF capacitors with neither D7 parasitic. The
  reported peaks describe those decks. Start-up and collapse cover all five
  candidates. Restart omits `pump`, and steady state has no record. D3
  remains open. [Selector results](../../sim/well-bias/results/summary.md) ·
  [Start-up deck](../../sim/well-startup/netlist-snapshots/20261229-202408-07effcc.spice) ·
  [Collapse deck](../../sim/well-collapse/netlist-snapshots/20261229-201800-07effcc.spice)
- **Delivery probe.** Record 0001 B.9 includes both D7 parasitics on each
  main flying capacitor. Its held output, ideal drives and separate well
  supply limit it to delivery and stress characterization of that fragment.
  [B.9 deck](../../sim/probes/spec-0001/well-delivery.spice)

## Risks and recorded failures

These supersede no evidence in record 0001.

| Risk | Figure | Kind of evidence |
|---|---|---|
| EFF.1 at 5 mA | 59.0 % against 60 % | analytical model |
| Low-line delivery | 21.764 MHz clock needed, 19.2 MHz stacked | analytical model |
| High-line delivery | fixed-bias model needs 1.586 V of transfer drive, cap 0.75 V | analytical model |
| Nominal delivery | 10.11 mA of 10.38 mA; 10.015 mA with a separate well feed (B.7, B.9) | circuit-fragment probes |
| SOA.2 | staged edge +141.2 / +143.4 mV; restart precharge +0.15 mV; pre-charge well +305.8 / +275.3 mV (B.5–B.7); B.9 control +149.2 mV | circuit-fragment probes |
| Well supply | B.8–B.9 pass junctions only with a separate bias source that has no circuit | circuit-fragment probes |
| EFF.1 with routing under the plates | 53.76 % at 5 mA with α_bp = 4.616 % | analytical model at a test-plate ratio |
| SOA.6, `pump` selector | **Eight of 27 MOSFETs** exceed 5.5 V at one or more corners in each of start-up and collapse. The other 19 pass all 45 corners in both scenarios. The largest peak is 7.281 V. See the [per-device corner counts](../../sim/well-bias/results/summary.md). | ideal-capacitor selector fragments |
| SOA.1, `pump` selector | **misses**: `VGS` up to 6.985 V; 7/45 start-up and 0/45 collapse corners pass | ideal-capacitor selector fragments |
| `VREF` power | excluded from EFF.1 under a 20 µW budget that no ratified row bounds | definition |
| AREA.1 | 0.60–0.65 of 0.65 mm² before guard rings and routing | estimate |
| 15 mA stretch | needs 0.812 / 1.043 V of transfer drive, cap 0.75 V | analytical model |

At start-up and collapse, respectively, SOA.6 fails on `xsw1_pump`,
`xsw2_pump`, `xpre_pump` and `xvout_pump` at 38/45 and 45/45 corners, on
`xpc1_pump`, `xpc2_pump` and `xcl0_pump` at 45/45 and 45/45, and on
`xcl1_pump` at 15/45 and 15/45. The restart record omits this candidate.

These are disclosed misses: SOA.1, SOA.2 and SOA.6 keep their limits and
remain **unmet**. Issues #34 (well bias) and #3 (converter schematic) track
the repairs. The operator's ruling of 2026-12-31 is that a limit is not
relaxed to absorb a miss
([PR #40](https://github.com/2AMLogic/sky130-charge-pump/pull/40)). Changing
a bound needs a new record and both reviews.

## SOA.2 grading in issue #3

The [harness checker](../../sim/harness/soa.py) defaults to 0.3 V for
`Limits.junction_forward_v` and rejects 0 V. A +0.29 V peak can therefore
pass the default check and fail SOA.2. Issue #3 owns this grading gap.
For each device, state and corner, compare the signed `vbs_forward`,
`vbd_forward`, `well_forward` and `vf_forward` peaks, where applicable,
directly with 0 V. Any positive peak fails SOA.2. Retain the peak, time
and junction current as D8 requires.

## SOA.6 and SOA.1

SOA.6 bounds both diffusions at 5.5 V, the figure record 0001 D8 uses. The
two sides have different bases (specification §3.1):

- **Source to body:** the `VBS` model-validity range of specification §3.2.
- **Drain to body:** an imposed design screen. The `VBS` range names the
  source only, and the `VDS` range (11.0 V) covers a larger drain-to-body
  voltage with the source tied to the body. No published rating requires
  5.5 V here.

It is tighter than SOA.1's 10.5 V `VDS` wherever a drain stands more than
5.5 V from the body, so a design that meets SOA.1 can still fail SOA.6.

The sibling `gf180-charge-pump` splits its comparable screen (HV6 in its
`spec/hv-variant.md`) by terminal class: on its 10 V devices, source-to-body
is held at 6.0 V and the drain at 10.0 V. SOA.6 does not follow that split.
It keeps the single 5.5 V bound that D8 already states, under the operator's
ruling of 2026-12-31. A drain-class bound would be a relaxation and needs a
new record and both reviews.

## Consequences

- On merge, issue #3 can use IN.1 and IN.3 as its input conditions and
  grade SOA.1–3 and SOA.6 across D8. It must also record the proposed
  performance and peak-output measurements for #1. D2–D6 are a starting
  design. AREA.1 awaits layout.
- T1 items 5, 6 and 9 remain unmet pending corner results, mismatch evidence
  and the per-row performance record.
- Issue #1 stays open for the items under "Still proposed".
- Nothing under `sim/` or `layout/` is superseded.
