# Target specification — sky130-charge-pump

**Status: RATIFIED in part** — only the rows marked **RATIFIED** in §3.4 and §4,
with the conditions listed in
[record 0002](decision-records/0002-partial-ratification.md). Everything else
here is **proposed** and is not a limit anyone may cite. The ratification binds
only once the pull request that adds record 0002 has merged under `CLAUDE.md`.

Every value is a design target, never a measured result ("no claim without a
testbench"); ratified rows are all still unmet. The topology, regulation,
well-bias strategy and sizing budget behind the rows are in
[`decision-records/0001-stage-topology-and-soa-plan.md`](decision-records/0001-stage-topology-and-soa-plan.md)
(record 0001), most of which stays proposed. Appendix B of that record contains
device, off-state, delivery, restart-precharge and pre-charge-well probes, with
committed testbenches and reports under
[`sim/probes/spec-0001/`](../sim/probes/spec-0001/). Full-converter behavior
across the verification grid remains to be measured. **SOA.2 is ratified at
≤ 0 V and no circuit yet meets it.** The fixed-well reference and the original
pre-charge selector fail it. The auxiliary-well tests in record 0001 B.8–B.9
use a separate bias source. Issue #1 stays open for the proposed items.

## 1. Block function and interface

A regulated switched-capacitor boost converter: a 3.3 V supply becomes a
regulated 5.0 V rail at up to 10 mA, with no inductor. Flying MiM capacitors
and 5 V thick-oxide CMOS switches do the conversion; a regulated driver rail
and a pulse-skipping regulator hold the output; enable sequencing gives a
bounded inrush at start-up and a leak-free off state. Not built here: the
bandgap reference (`VREF` is supplied from outside, by the sibling
`2AMLogic/sky130-bandgap` or any adequate source), and any pump above the
5 V device class.

| Port | Direction | Domain | Function |
|---|---|---|---|
| `VIN` | power | 3.3 V | the supply for the pump and its internal bias rails |
| `VSS` | power | — | ground return; the p-substrate is common to every NMOS |
| `VOUT` | output | 5 V | regulated output; 100 pF on-die, more decoupling outside |
| `EN` | input | 3.3 V CMOS | high enables; low shuts the block down |
| `VREF` | input | 1.20 V | feedback reference; drawn from outside the block |

## 2. Verification conditions (apply to every row unless a row says otherwise)

**Grid P45** = process {`tt`, `ff`, `ss`, `fs`, `sf`} × temperature {−40, 27,
125} °C × `VIN` {2.97, 3.30, 3.63 V} = 45 points, the grid
`sim/harness/charge_pump.py` already builds. **Nominal point N0** = `tt`,
27 °C, 3.30 V. The five sections pair each MOS skew with nominal poly-resistor
and MiM values; the library's R/C-skewed sections are not in P45.

**Sentinels.** A row graded "every point" is checked at all 45; a row may also
name the points at which its binding case is expected, so a failure there is
not averaged away. The device screen (§3.3) picks them:

| Sentinel | Point | Expected to bind |
|---|---|---|
| S1 | `ss`, 125 °C, 2.97 V | switch resistance (both devices slow), hot leakage |
| S2 | `fs`, 125 °C, 2.97 V | input-switch resistance and threshold |
| S3 | `sf`, −40 °C, 3.63 V | output-switch resistance at high line |
| S4 | `ff`, −40 °C, 3.63 V | highest open-loop output; overshoot and terminal stress |

In this library `fs` is the slow-NMOS section and `sf` the slow-PMOS section,
the opposite of the letters' usual reading (§3.3). No row may infer its
binding corner from the letters.

**R/C skew (proposed, §7).** Rows whose result depends on the flying
capacitance or on a resistor (OUT.1 at 10 mA, OUT.3, ST.1) additionally run at
S1 with `ss_ll` (low R) and `ss_hl` (high R). Both sections put the MiM
capacitance at −11 %, giving two points beyond P45.

**Load sweep.** `I_LOAD` ∈ {0, 5, 10} mA, a current sink at `VOUT`; the
stretch adds 15 mA. The feedback divider is always present and counts as part
of the block, never as load.

**Capacitances.** On-die `C_OUT` = 100 pF of MiM. The flying capacitors are
on-die (record 0001, D7). The test load is named per row: **100 nF** to `VSS`
at `VOUT` (the operating decoupling: OUT.1, OUT.3, REG.*, EFF.*), **1 nF**
(the start-up test load: ST.*), **none** (SD.2). For OUT.1, also repeat
the same steady-state accuracy sweep with 1 nF external in parallel with
the on-die 100 pF. This second capacitance is part of the proposed OUT.1
grade (§7 item 6).

**Model set.** `sky130A` as built by open_pdks `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`
— the pin `sim/toolchain.json` checks — through
`libs.tech/combined/sky130.lib.spice` (file sha256 `48de7c67…`), ngspice 47 or
later. A record names the library section and the `SOURCES` line it ran
against.

**Flying-capacitor parasitics (D7).** Every simulation used to verify the
complete converter's performance or stress includes bottom-plate-to-`VSS`
and flying-node-to-`VSS` parasitics for each flying capacitor, including those
in any auxiliary pump. Use explicit estimates before layout and extracted
capacitances after layout. The B.9 delivery fragment includes both parasitics
on each main flying capacitor. The recorded `pump` start-up and collapse
fragments use prescribed waveforms and ideal auxiliary flying capacitors.
[Record 0002](decision-records/0002-partial-ratification.md#decisions-of-record-0001)

**Evaluation.** Unless a row says otherwise:

- *Steady state* begins 200 µs after `EN` (or after a step) and lasts 100 µs.
  `V̄OUT` is the time average over the window. For every OUT.1 run, record
  the minimum, maximum and mean of `VOUT` in that window, including
  admitted pulses and idle intervals. Report both peak-to-peak ripple
  (max − min) and the positive excursion above the mean (max − mean).
- *Input power* `P_IN` = `V̄IN` · `ĪIN`, with `ĪIN` the charge through `VIN`
  in the window divided by its length, so switching spikes are counted.
  Include the well supply, drivers and controller in the block's draw.
  Exclude `VREF` from `P_IN` and report its power at each load (budget ≤ 20 µW).
  No ratified row bounds that power, so the excluded term is ungraded.
- *Reference source*: use an ideal external source in series with up to
  1 kΩ. Verify IN.3 at the loaded block pin relative to `VSS`. For OUT.1,
  set the source to exercise 1.188 V, 1.200 V and 1.212 V at the pin.
  Record the pin voltage, reference current and power with the block enabled.
- *Input source*: ideal, with 100 nF at the `VIN` pin. `EN` edges are 10 ns.
- *Initial state*: `VIN` and `VREF` present and settled; `VOUT` and the flying
  nodes at 0 V; `EN` rises at t = 0. For ST.1, ST.2 and SOA, also initialize the
  1.1 nF output to `VIN − 0.1 V` and either side of that entry threshold
  (±10 mV), `VIN + 0.8 V` (4.10 V at N0), and 5.0 V. The flying nodes
  start at 0 V. Let the output capacitor move. Repeat the precharge
  portion with the latter two voltages held to check reverse current.
  Grade settling on the freely moving output.
- *Averaging for peak currents*: a moving average over 100 ns.

**Grading.** An N0 bound is checked at N0. An every-point bound is checked at
all 45 and at the R/C-skewed points when the row names them. A row with no
explicit point is an every-point row. Report mismatch runs separately.

**Mismatch Monte Carlo (proposed, §7).** OUT.1, ST.2 and SD.1 additionally
take 200 runs at N0 and at S1 with the library's `<section>_mm` sections and a
recorded seed, with two controls: mismatch off reproduces the nominal run
bit-for-bit, and `mismatch_factor` raised to 2.5 with an independent seed is
detected.

## 3. Device safe-operating-area mapping

### 3.1 What the PDK publishes — and what it does not

The SkyWater device pages give the voltages over which each SPICE model is
valid [W]. They are not absolute-maximum or stress ratings: no gate-oxide
reliability limit, no current-density or SOA curve, and no junction
injection limit is published for any device here. This spec uses model
validity as the operating ceiling and takes CLAUDE.md's bounds as the row
values, except where a row says it imposes its own screen. The relation to
model validity differs by terminal pair:

- `|VDS|` ≤ 10.5 V is 0.5 V inside the 11.0 V endpoint.
- `|VGS|` ≤ 5.5 V equals the 5.5 V endpoint: no margin.
- `|VGD|` ≤ 5.5 V is an imposed design limit. The device pages publish no
  validity range for this pair, so no margin can be stated.
- Source-to-body reverse ≤ 5.5 V equals the 5.5 V `VBS` endpoint: no margin.
- Drain-to-body reverse ≤ 5.5 V is an imposed design screen. The device pages
  publish no drain-to-body range. They list `VDS` to 11.0 V separately from
  `VBS`, and with the source tied to the body that `VDS` range puts the same
  11.0 V across the drain junction. The `VBS` range therefore does not bound
  the drain side.

The `VDS`, `VGS` and `VBS` endpoints of the two selected 5 V devices were
re-read at [W] on 2026-12-31 and match §3.2. The other §3.2 entries are cited
second-hand. The MiM capacitor
has no published voltage limit in the installed build; SOA.4 bounds it at the
device class for review.

### 3.2 Devices of this block

| Device | Model validity (V) [W] | Decision |
|---|---|---|
| `sky130_fd_pr__nfet_g5v0d10v5` | `VDS` 0…11.0, `VGS` 0…5.5, `VBS` 0…−5.5 | **selected**: every NMOS — input switches, bottom-plate drivers, pre-charge, logic |
| `sky130_fd_pr__pfet_g5v0d10v5` | `VDS` 0…−11.0, `VGS` 0…−5.5, `VBS` 0…+5.5 | **selected**: every PMOS — output switches, driver pull-ups, rail pass device, level shifters |
| `sky130_fd_pr__*_01v8` | `VDS`, `VGS` 0…±1.95 | excluded everywhere: `VIN` is 3.3 V and sky130 has no native 3.3 V flavor, so the controller needs the 5 V pair as much as the pumped path does |
| `sky130_fd_pr__*_g5v0d16v0`, `*_20v0`, `nfet_20v0_iso` | `VDS` 16…22 V; composite or paired layout | rejected: drain headroom this block cannot use, and a more complex model. The `_iso` variant is the library's only isolated NMOS |
| `sky130_fd_pr__esd_*_g5v0d10v5` | `VGS` 0…5.0 | rejected: a narrower `VGS` range at fixed geometries |
| `sky130_fd_pr__cap_mim_m3_1` | 2 fF/µm² [L] | **selected**: flying and output capacitors. `_2` is modeled identically at this revision and offers no density advantage |
| `sky130_fd_pr__res_high_po` | 325 Ω/sq, −48 / +45 % [L] | **selected**: feedback divider and bias. Its ratio is what the accuracy budget uses, not its absolute value |
| `sky130_fd_pr__diode_*` | reverse rating by name: `_05v5` 5.5 V, `_11v0` 11.0 V | none proposed. If a later design adds one, SOA.2 bounds its forward bias like any junction |

### 3.3 Facts the selected devices set for this block

The reproduced device values below come from the pinned models [L, S],
with model checks enabled (record 0001, B.8). The resistance stimulus is
50 mV across the channel and each 100 µm equivalent device uses four
parallel 25 µm × 0.5 µm instances. B.1 records the historical grid and
B.8 identifies the narrower set rerun with these devices.

- **Gate oxide and capacitance [L, S].** `toxe` = 11.6 nm. At a 1.7 V
  drive and 1 MHz, the reproduced nominal gate capacitances are 1.688 fF/µm
  (NMOS) and 1.542 fF/µm (PMOS), with each body at its source.
- **Threshold and high-line drive [S].** The nominal tangent extrapolations
  with the bodies at their sources give 0.854 V (NMOS) and 0.987 V (PMOS).
  In the pump the input NMOS body is at ground and its source at `VIN`.
  At 3.63 V, the opposite flying node at 5.00 V gives `VGS` = 1.37 V and
  137.5 kΩ·µm. Raising that gate to 5.15 V gives 23.13 kΩ·µm, and 5.30 V
  gives 11.47 kΩ·µm. The nearly sixfold resistance change over the first
  150 mV puts the high-line charging path close to turn-on. The
  source-tied threshold cannot be subtracted from the drive to predict
  channel conductance in that body-biased condition.
- **Switch resistance [S].** ρ = `R_on` · W, in kΩ·µm. The ranges below
  cover the stated samples. Full P45 coverage with the final biases belongs
  to issue #3.

| Drive | Device | N0 | Other binned samples (B.8) |
|---|---|---|---|
| source at `VIN`, gate held at 5.00 V | NMOS | 9.58 | `tt` at 2.97/3.63 V gives 5.17/137.5; S1/S2 give 7.92/8.18 |
| source at `VIN`, `VGS` = `VIN` | NMOS | 2.62 | `tt` at 2.97/3.63 V gives 2.87/2.44 |
| `VSG` = 5.00 V − `VIN` | PMOS | 16.21 | S3 gives 51.56 |
| `VSG` = `VIN` | PMOS | 6.77 | S1 gives 9.80 |
| full drive, `VSG` = 5.00 V | PMOS | 5.05 | S1/S2/S3/S4 give 6.51/6.13/4.26/4.01 |

  With a fixed 5.00 V output well, SOA.2 also caps the opposite flying
  node at 5.00 V. The charging model using that gate bias falls short at
  3.63 V input (record 0001, D6). With separately biased wells, audit
  the attainable gate waveform and delivered charge.
- **Corner letters [S, N2].** In B.1's 0.80 V NMOS screen the lowest drain
  current was `fs` and the highest `sf`. The sibling `sky130-ldo` records
  the same naming caveat for PMOS. Measure each device at its actual bias.
- **Mismatch [L].** Threshold mismatch coefficient 8.2 mV·µm (NMOS, SkyWater
  "data") and 12 mV·µm (PMOS, "estimated"), scaling as 1/√(W·L) per
  instance; poly resistor 2.06 %, MiM 0.47 %, same scaling.
- **Junctions [S].** In the binned N0 screen, per 100 µm of width, the
  NMOS p-body junction conducts 1.90 nA at +0.30 V, 2.48 µA at +0.50 V
  and 1.74 mA at +0.70 V. The corresponding PMOS p+ / n-well probe gives
  0.20 nA, 57.7 nA and 16.7 µA. The current depends on geometry, temperature
  and model. Keep the signed voltage and associated current in the audit.
- **MiM [L].** The model is one ideal capacitor: no parasitic, no voltage
  dependence. The library's metal-3-to-field capacitance is 1.26 × 10⁻⁵ F/m²
  (typical), 0.0126 fF/µm²: 0.6 % of the MiM density for a plate over bare
  field. Metal routed beneath the plate raises it.
- **Isolation.** The only isolated NMOS in the pinned library is
  `nfet_20v0_iso` (a fifth substrate terminal, a 20 V device): outside this
  block's class. `nfet_g5v0d10v5` has four terminals, so every NMOS shares
  the p-substrate.

### 3.4 Terminal rules

| ID | Rule | Bound | Basis | Status |
|---|---|---|---|---|
| SOA.1 | every `*_g5v0d10v5` terminal, in every analysis | `VGS` and `VGD` magnitudes ≤ 5.5 V; `VDS` ≤ 10.5 V | CLAUDE.md; `VDS` validity 11.0 V, `VGS` 5.5 V [W]; `VGD` imposed (§3.1) | RATIFIED |
| SOA.2 | every body, well and diode junction, in every analysis | Signed peak anode-minus-cathode voltage ≤ 0 V. No forward allowance. | [issue #1](https://github.com/2AMLogic/sky130-charge-pump/issues/1). A circuit whose peak exceeds 0 V is reported as failing (§7 item 5). | RATIFIED |
| SOA.3 | any MOSFET in the block | `nfet_g5v0d10v5` or `pfet_g5v0d10v5` only | CLAUDE.md; the checker's `device_family` rule covers the controller too (§3.2) | RATIFIED |
| SOA.4 | every MiM plate pair | ≤ 5.5 V | proposed; nothing is published (§3.1) | proposed |
| SOA.5 | instantaneous `VOUT` in every transient | ≤ 5.20 V | An on-state output PMOS has its gate at 0 V and its drain at `VOUT` + `V_sd`. Reserving 0.30 V of drain rise leaves 5.50 − 0.30 = 5.20 V under SOA.1. This allocation sets a target. Measure the actual peak and each device's gate-to-terminal voltages on the same trace (record 0001, D8). | proposed |
| SOA.6 | reverse bias of every MOSFET body junction, source- and drain-to-body, at every instant | ≤ 5.5 V | source side: the `VBS` model-validity range of §3.2 [W]; drain side: an imposed design screen at the same value (§3.1). SOA.1 does not cover these pairs, and this row is tighter than SOA.1 wherever the drain stands more than 5.5 V from the body. The n-well-to-substrate reverse voltage has no published bound here; the hand-written well-precharge probe reports it, the harness checker does not. It stays outside SOA.6 and is proposed. | RATIFIED |

For an NMOS junction the p-substrate is the anode and the source or drain
is the cathode. For a PMOS the p+ source and drain are anodes against the
n-well, which is also the cathode of the well-to-substrate junction.
Both diffusions share the SOA.6 bound, so the grade does not depend on which
terminal is acting as the source.

**Recorded misses.** In the ideal-capacitor well-selector fragments, every
candidate has forward bias on its candidate well and misses SOA.2. The
`pump` candidate also misses SOA.1 and SOA.6. The limits stand. Issues #34
(well bias) and #3 (converter schematic) track the repairs. The complete
converter still requires the §6 audit with D7 parasitics.
[Selector results](../sim/well-bias/results/summary.md)

Keep each SOA.2 signed peak with its associated current. The 0 V bound
prevents operating the body or well junction in the injection direction
under the specified states. Injected carriers can disturb neighboring
nodes and drive parasitic bipolar paths. The SKY130 latch-up criteria
also depend on layout geometry [LU]. The nA-scale currents at +0.30 V
from the scoped model (B.8) do not establish a process-safe injected-current
allowance for this macro. SOA.2 sets the junction polarity criterion.
Layout latch-up verification is a separate check.

The two CLAUDE.md bounds can be tightened in the harness's `Limits`, never
relaxed. No tighter device-model limit than CLAUDE.md's was found; the
tighter *design* limits are SOA.2, SOA.5 and the drain side of SOA.6. The harness's 0.3 V default
for `junction_forward_v` is not the SOA.2 criterion: compare the reported
signed peaks with 0 V.

## 4. Target table

The README's seven rows map to IN.1, OUT.1–3, EFF.1, ST.1, SD.1 and AREA.1.
SOA.1 restates the device limits in the start-up row. The **Status** column
and record 0002 define the ratified scope. Proposed bounds (§7) and stretch
goals are outside the grade.

| ID | Parameter | Target | Stretch | Definition and condition | Status |
|---|---|---|---|---|---|
| IN.1 | Input supply `VIN` | 3.3 V ± 10 % (2.97–3.63 V) across −40 °C to 125 °C | 2.7–3.63 V | grid axis | RATIFIED |
| IN.2 | Enable `EN` | 3.3 V CMOS: `VIH` ≥ 0.7·`VIN`, `VIL` ≤ 0.3·`VIN`; `EN` = 0 V is shutdown | — | input current ≤ 1 µA at either level | proposed |
| IN.3 | Reference `VREF` | 1.200 V ± 1 % at the loaded pin, source impedance ≤ 1 kΩ | — | verify at the block pin (§2); the stretch needs ± 0.5 % there | RATIFIED |
| OUT.1 | Regulated output `VOUT`, `I_LOAD` = 0–10 mA | 5.00 V ± 4 % (4.80–5.20 V) across all 45 PVT corners with 100 pF on-die ∥ 100 nF external. Additional proposed grade with 1 nF external (§2). | ± 2.5 % | Grade each capacitance at 0, 5 and 10 mA over P45, plus the two R/C skews at 10 mA, using enabled steady-state `V̄OUT` for each loaded reference voltage in §2. These are sampled points: reporting OUT.1 met over 0–10 mA also needs a swept or finely stepped load run covering the regulator's pulse-skipping changes, or an argument bounding the mean between samples. Otherwise report a pass at the sampled loads only. Statistical accuracy requires separate mismatch evidence (§5). | proposed |
| OUT.2 | Continuous load current `I_LOAD,max` | ≥ 10 mA across all PVT corners | ≥ 15 mA | The largest external load at which OUT.1 holds at each point. Verify at 10 mA. | proposed |
| OUT.3 | Output peak-to-peak voltage ripple | ≤ 60 mVpp at `I_LOAD` = 10 mA with 100 pF on-die ∥ 100 nF external | ≤ 30 mVpp | every point; steady-state window | proposed |
| REG.1 **(proposed)** | Line regulation | `V̄OUT` moves ≤ ±0.5 % (25 mV) over `VIN` 2.97 → 3.63 V | — | at each load; N0 and S1; inside the OUT.1 envelope (§5) | proposed |
| REG.2 **(proposed)** | Load regulation | `V̄OUT` moves ≤ ±0.5 % (25 mV) over `I_LOAD` 0 → 10 mA | — | at each `VIN`; N0 and S1; inside the OUT.1 envelope | proposed |
| REG.3 **(proposed)** | Load transient | 5 ↔ 10 mA, 1 µs edges: \|Δ`VOUT`\| ≤ 150 mV, back inside the OUT.1 band within 20 µs | — | N0, S1, S3; 100 nF decoupling | proposed |
| EFF.1 | Peak power conversion efficiency | ≥ 60 % at `VIN` = 3.3 V, `I_LOAD` = 5 mA **and** 10 mA, `tt`, 27 °C | ≥ 68 % | η = `V̄OUT`·`I_LOAD` / `P_IN` (§2); 100 nF external decoupling. Both loads must pass. At nominal 5 V the ideal 2:1 ceiling is 75.8 %. The 60 % target allows 8.67 and 17.33 mW of additional input loss at 5 and 10 mA (§7). | proposed |
| EFF.2 **(proposed)** | No-load input current | `ĪIN` ≤ 1 mA at N0, ≤ 2.5 mA at every point, `EN` high, `I_LOAD` = 0 | ≤ 0.5 mA | after 1 ms at no load | proposed |
| ST.1 | Startup settling time | `t_start` ≤ 50 µs (`C_LOAD` = 100 pF ∥ 1 nF), with peak device `VGS`, `VGD` ≤ 5.5 V and `VDS` ≤ 10.5 V | — | No load at every point, from 0 V and each pre-bias in §2. Time from `EN` crossing 0.5·`VIN` to `VOUT` entering 4.80–5.20 V and staying there. SOA.1–SOA.5 hold through the transient; SOA.6 is audited on the same traces. Also run the two R/C skews (§2). The 50 µs target covers only the 1 nF external load. Settling at the 100 nF operating load is unbounded by this row. | proposed |
| ST.2 **(proposed)** | Startup inrush and overshoot | `I_IN,peak` ≤ 50 mA; `VOUT` ≤ max(5.10 V, the same run's settled steady-state peak) at any time, and ≤ 5.20 V (SOA.5) | — | `C_LOAD` = 100 pF ∥ 1 nF, at no load and at 10 mA; every point; restart into 5.0 V pre-biased output included | proposed |
| SD.1 | Shutdown leakage | `I_Q,off` ≤ 1 µA at `EN` = 0, 27 °C, `VIN` = 3.3 V | — | `ĪIN` over the last 100 µs of a 1 ms window after `EN` falls; all five process sections, no load, 100 nF external. Proposed addition: ≤ 5 µA at 125 °C, every point | proposed |
| SD.2 **(proposed)** | Output leakage and discharge | `I(VOUT)` ≤ 1 µA with `EN` = 0 and `VOUT` held at 5.0 V, `VIN` = 3.3 V or 0 V; with `VIN` = 3.3 V and no external capacitor `VOUT` < 0.5 V within 10 µs of `EN` falling | — | `I(VOUT)` averaged over the last 100 µs of a 1 ms window after `EN` falls, so a discharge pulse of a few µs is outside it; the divider is disconnected when off. With `VIN` = 0 V nothing can discharge the on-die capacitance, and only the leakage is graded | proposed |
| SOA.1–6 | Terminal voltages | §3.4, every point and every state of §6 (record 0001, D8) | — | §3.4 | per §3.4 |
| AREA.1 | Post-layout macro area `Area` | ≤ 0.65 mm² | ≤ 0.45 mm² | bounding-box area of the DRC-clean, LVS-matched block, wells, guard rings and power metal included, pads and sealring excluded | proposed |

## 5. Regulation budget and the dropout screen

**Accuracy allocation (OUT.1).** The ± 4 % band (± 200 mV) applies to the
time mean. The allocations below are sizing assumptions. The combined
effect of divider mismatch and comparator offset needs the seeded runs in
§2 with both controls before any statistical accuracy claim. T1 item 6
remains unmet.

| Element | Allocation | Basis |
|---|---|---|
| `VREF` tolerance (IN.3) | ± 1.0 % = ± 50 mV | at the loaded block pin |
| feedback divider ratio | ± 0.25 % = ± 12.5 mV | resistor mismatch 2.06 %·µm-normalized over ≥ 2,400 µm² per resistor: 3σ ≈ 0.14 % [L] |
| comparator offset and hysteresis centre | ± 0.5 % = ± 25 mV | 6 mV referred to the comparator input at 3σ; input devices need W·L ≥ 100 µm² at 8.2 mV·µm [L] |
| load regulation (REG.2) | ± 0.5 % = ± 25 mV | the loop's finite gain |
| line regulation (REG.1) | ± 0.5 % = ± 25 mV | the loop's finite gain |
| **worst-case sum** | **137.5 mV = 2.75 %** | 62.5 mV remains for shifts of the time mean, including skip-loop asymmetry |

The positive terms give an allocated set point of **5.1375 V**. Grade the
actual steady-window mean to verify the allocation. At ± 2 % reference
tolerance the sum rises to 187.5 mV, leaving 12.5 mV. At nominal `VREF`,
20 µW allows about 16.7 µA. A 1 kΩ source at that current drops 16.7 mV
before the pin, equivalent to about 69 mV at the output. The external
source must maintain the specified voltage at the loaded pin.

**Peak above the mean.** SOA.5 proposes an absolute ceiling of **5.20 V**
for every passing trace, including the OUT.1 verification loads (0, 5 and 10 mA) with
either external capacitor (100 nF or 1 nF). At each point a passing trace
therefore has `V_pk − V̄OUT ≤ 5.20 V − V̄OUT`. With 100 nF and 10 mA,
OUT.3 adds the bound `V_pk − V̄OUT ≤ 60 mV` since the mean lies between
the minimum and maximum. A skip waveform can spend most of its time
near the minimum, so the full ripple is the applicable bound from OUT.3.
The other five load/capacitance combinations use the SOA.5 ceiling alone.
Issue #3 measures the actual positive excursion over the OUT.1 sweep
(including the R/C skews at 10 mA) and checks SOA.5 on each waveform.

**Dropout headroom.** At low line, use the 5.20 V peak ceiling as the held
output in the conservative sizing screen. The pass device needs 50 mV,
so `V_DRV` is limited to 2.920 V and the available transfer drive at
the ceiling is `2 × 2.97 V − 5.20 V − 0.05 V = 0.690 V`.
In this fixed-resistance model, a higher held output reduces transfer
drive and increases the charge drawn by the output-gate drivers.
At 19.2 MHz, the output gates draw 0.308 mA. With 10 µA for other output
circuitry, 10 mA external requires **10.318 mA delivered**. This allows
66.88 Ω in the zero-parasitic reference. Record 0001, Appendix C, gives
68.12 Ω, a 12.8 mV rail shortfall with MiM −11 % and a 4 ns handover.
Including 2 % bottom-plate and 1 % flying-node capacitances gives
**9.767 mA at the rail limit**, a 0.550 mA shortfall. The model would
need 2.9576 V, 37.6 mV above the limit. Issue #3 measures net charge over
both phases with the freely regulated output to establish the actual
low-line margin. High-line charging and the 15 mA stretch have separate
limitations (§7).

**Measured fragment at N0.** A periodic two-phase run of the staged edge,
with ideal gate sources and `VOUT` held at 5.00 V, delivers 421.1 pC per
clock period at 24 MHz, **10.11 mA against the 10.38 mA required** (record 0001, B.7).
The candidate as sized misses the gross-delivery sizing target in that
probe. The probe holds `VOUT` fixed, so it does not grade OUT.1/OUT.2;
those grades stay open until issue #3 runs the regulated output. At low line,
ρ_N at a 5.00 V gate is 8.18 kΩ·µm at S2, about 8 % above the estimate
used above. Low-line delivery remains open.

**Output drain-to-well rise (SOA.2 and SOA.1).** A conducting output PMOS
with its well at `VOUT` has its drain above the well whenever it delivers,
so the fixed-well candidate of record 0001 D2–D3 **fails SOA.2**. Its B.4
edge peaks at +466.6 mV with a delayed gate and +141.2 mV staged; the
two-phase repeat of the staged edge peaks at +143.4 mV (B.7). D3's 0.290 V
whole-edge envelope is kept only as the SOA.1/SOA.5 headroom budget.
With a separate 5.45 V well feed, B.9 keeps the modeled junctions
reverse-biased through the tested edges and gives 10.015 mA at N0,
**0.365 mA short** of the required 10.380 mA gross. D3 gives the required
bias window and the unresolved rail generation and sequencing.

**ST.2 against the allocation.** The 5.1375 V allocated set point can put a
settled unit above 5.10 V. ST.2 uses the greater of 5.10 V and the run's
own settled peak, subject to the SOA.5 ceiling of 5.20 V.

## 6. States and negative controls

Every SOA row is checked in each of these states, at every point of P45:
**start-up** (from 0 V and the pre-biases in §2, through first delivery), **steady no-load**,
**steady full-load** (10 mA; 15 mA for the stretch), **load step** (0 ↔ 10 mA,
1 µs edges), **line step** (2.97 ↔ 3.63 V, 100 ns), **shutdown** (EN falling,
with and without an external hold-up on `VOUT`, including powered shutdown
and loss of `VIN` while `VOUT` is held at 5.00 V).

The controls are defined here; their testbenches belong to issue #3. Each one
names a stimulus, a measurement, a pass rule and a known-bad variant that must
make the check fail. A control whose known-bad variant passes is a broken
control, not a passing block.

| ID | Name | Stimulus and measurement | Pass rule | Known-bad variant that must fail |
|---|---|---|---|---|
| NC-1 | SOA checker is live | the harness's planted-fault deck (`sim/smoke-fault`, issue #2) | every planted fault flagged | exists and passes on `main` [H] |
| NC-2 | Corner switching is live | the harness self-test, normal and sabotaged | the sabotaged run's per-axis sensitivity checks fail | exists on `main` [H] |
| NC-3 | Regulation is live | S4 at 0 mA external load with 100 nF external plus 100 pF on-die. Run with the regulator active and then with the skip comparator disabled and the driver rail at `VIN`. | Score OUT.1 using the steady-window mean and SOA.5 using the transient peak. The active regulator should pass both. | The disabled variant is expected to produce a mean above 5.20 V (OUT.1) and a peak above 5.20 V (SOA.5). A peak violation alone leaves the OUT.1 control unverified. |
| NC-4 | Start-up audit sees a hard start | ST.1 at N0 with soft start removed, full-amplitude clock into discharged capacitors | a flying node below −0.3 V or `I_IN,peak` over 50 mA is flagged | the harness's bring-up deck measured a flying node 0.39 V below ground this way [H] |
| NC-5 | The audit reads the well node | steady full-load at N0 with one output switch's well tied to `VIN` | SOA.2 fails on that device's source-well junction | the bring-up deck's 0.88 V is this control in real life [H] |
| NC-6 | Divider is in the loop | N0 at no load with the divider ratio raised 10 % | The nominal mean is 5.00 / 1.10 = 4.545 V. Even allowing the full +200 mV normal mean-error budget gives 4.745 V, below 4.80 V, so OUT.1 should fail. | by construction |
| NC-7 | Off state is gated | SD.1 with the pre-charge switch held on and a 100 kΩ load from `VOUT` to `VSS` | `VOUT` sits near `VIN` and the load draws about 33 µA, over the 1 µA limit: `I_Q,off` fails. The good block's `VOUT` is at 0 V, and the same load draws nothing | by construction. The load is part of the control: an unloaded stuck-on pre-charge only charges a capacitor and draws no sustained current |
| NC-8 | Off-state isolation is live | SD.2 with `VOUT` held at 5.0 V and `VIN` = 0 V, first as designed, then with both output-switch gates at 0 V and the flying-node pull-downs removed | as designed: `I(VOUT)` ≤ 1 µA (1.3 nA static probe). Known-bad variant: `I(VOUT)` far above 1 µA | a reviewer's simulation of that state drew 0.617 A (record 0001, D5) |

## 7. Open items for the EE and market reviews

Their dispositions at the partial ratification, and the effect of each on
issue #3, are in
[record 0002](decision-records/0002-partial-ratification.md).

1. **Efficiency at 5 mA.** At N0, a 2:1 pump draws at least twice the
   delivered load charge. At 5 V out and 3.3 V in, the ideal efficiency
   ceiling is 5/(2 × 3.3) = 75.8 %. The extra input-power budget at 60 %
   is `P_OUT/0.60 − 2·VIN·I_LOAD`, or 8.67 mW at 5 mA and 17.33 mW at
   10 mA. With α_bp = 2 %, α_fn = 1 % the worked sizing
   estimates **59.0 % and 65.7 %**, a miss at 5 mA. The sizing therefore
   requires plates over bare field with all circuitry beside them
   (α_bp ≤ 1.5 %, record 0001 D7), which charges that circuitry to AREA.1:
   0.60–0.65 mm² of 0.65 mm² before guard rings, spacing and power routing.
   AREA.1 is at risk and unverified. The harness's former 5 % bottom-plate
   ratio gives 53.1 % at 5 mA.
2. **Reference tolerance (IN.3).** Which source can maintain ± 1 % at
   the loaded pin within the source-impedance and power conditions (§§2, 5)?
3. **Clock frequency range.** At 890 pF total and the 2.920 V rail limit,
   the periodic RC calculation with both plate parasitics, output-gate
   loading and the 4 ns handover crosses the 10 mA external load at
   **21.764 MHz**, 2.564 MHz above the stacked 19.2 MHz clock (record 0001,
   Appendix C). The zero-parasitic reference crosses at 19.939 MHz.
   Measure the loaded crossing and skip-loop timing across P45 and the
   low-capacitance corners before fixing an oscillator tolerance. Options
   if the oscillator is too slow include compensation, an external clock
   (a sixth port), or more flying capacitance.
4. **Output-switch drive (record 0001, D2).** Clocked output switches instead
   of the cross-coupled gates of the gf180 block. A cross-coupled PMOS
   cannot start without its body diode and forward-biases on every transfer
   [H, G1]. The output pull-up draws 1.85 mW from `VOUT` at full swing
   (2.44 mW at the input). A 2.5 V low level and wider devices bring the
   modeled input cost to 2.20 mW; this lever alone gives 59.4 % at 5 mA.
   Verify the D2 handover, available charge time and D3 current limit for
   either drive choice.
5. **Junction polarity (SOA.2).** The criterion is ≤ 0 V; the earlier
   +300 mV allowance is withdrawn. Measured against 0 V: the staged delivery
   edge fails (+141.2 mV; +143.4 mV over two phases), the 10 mA restart
   precharge fails narrowly (+0.15 mV in the committed re-run, B.5/B.7), and
   the pre-charge well probe fails (B.6/B.7: +305.8 mV from the operating
   point, +275.3 mV with an imposed initial well voltage; no selector that
   holds the well without that imposed state has been shown). Evaluate D3's
   candidate auxiliary rail with its own transistor implementation and
   audit the NMOS body junctions through every state. B.8–B.9 isolate the
   effect of a separately supplied well. Integration feasibility is open.
6. **Proposed rows and conditions.** OUT.1–3, EFF.1, ST.1, SD.1 and SOA.5
   await complete-converter measurements. AREA.1 awaits layout. IN.2,
   REG.1–3, EFF.2, ST.2, SD.2, SOA.4, the n-well-to-substrate reverse
   bound and layout efficiency (`Area-Eff`) also remain proposed, as do the
   R/C-skewed points and the 1 nF OUT.1 grade, which belong to the OUT.1
   row. Record the 125 °C SD.1 current and the mismatch Monte Carlo
   separately.
7. **Startup under load.** ST.1 proposes a settling time at no load with
   1 nF external. Start-up with 100 nF external has no settling-time bound.
   ST.2 adds a 10 mA inrush test.
   Should `t_start` also be bounded with a 10 mA load from `VOUT` = 0?
8. **Flying capacitors off-die** are not supported by this draft: the
   clock-driven plate carries the full switching current and the boosted
   plate exceeds 5 V (record 0001, D7). Confirm, or scope a variant.
9. **The 15 mA stretch (OUT.2).** The zero-parasitic reference already
   requires 0.812 and 1.043 V of transfer drop, respectively, before current
   clipping. Both exceed the 0.75 V rail cap. Low line also exceeds the
   0.690 V dropout budget. Review the stretch against the area cost of
   additional capacitance.
10. **High-line load and restart.** At 3.63 V the required transfer drop
    for 10 mA external is 0.560 V with the input gate held at 5.30 V and
    1.586 V with it held at 5.00 V (record 0001, D6). Under SOA.2 with
    fixed wells, 5.00 V is the gate ceiling at 5.00 V output. The modeled
    1.586 V requirement exceeds the 0.75 V transfer cap by 0.836 V.
    The separate-well held-output tests at 3.63 V deliver 12.666–13.775 mA
    gross with ideal drive (B.9). Grade actual charge time and regulation
    with a realizable well supply and drive. Issue #3 must measure net
    delivery, terminal stresses and restart over
    the pre-bias range in D5, including the plate-low handoff and first
    staged delivery from `VIN + 0.8 V`.

## 8. Commercial context

TI specifies the REG71050 at 4.7–5.3 V through 10 mA for 2.7–5.5 V
input and through 30 mA for 3.0–5.5 V input. Over 3.3–4.2 V input its
60 mA range is 4.6–5.4 V. These ranges apply from −40 to 85 °C. Nominal
output current is 30 mA. Typical ripple is 35 mVpp at 30 mA and 25 °C
with 2.2 µF at the output. OUT.3 proposes 60 mVpp at 10 mA with
100 pF ∥ 100 nF across P45. [REG71050 electrical characteristics, §7.5][REG]

The TPS60150 lists a typical 150 µs from enable to 90 % of output with
2.2 µF at the output. ST.1 proposes 50 µs into 100 pF ∥ 1 nF at no load,
timed until the free output enters and stays in band. The 100 nF operating
load has no settling-time target. TI specifies at most 1 µA in shutdown
from −40 to 85 °C with enable low and output at 0 V. SD.1 proposes 1 µA
at 27 °C with the output discharging. The separate 125 °C target is 5 µA
and awaits hot leakage measurements. Both commercial parts use fixed
outputs and external flying capacitors. Their specifications give no
comparable external-reference tolerance or integrated-capacitor macro
area. [TPS60150 electrical characteristics, §5.5][TPS50]

The TPS60140 uses a 1.8–3.6 V input range. Its Figure 14 plots ripple
against load at 2.4 V input with 10 µF on the output.
[TPS60140 electrical characteristics and application information][TPS]

The full converter still needs the following evidence. Issue #3 covers the
schematic and its simulations. Record the supply, process, temperature, load
and capacitance for each run. AREA.1 requires the finished layout.

| Rows | Evidence available and still needed |
|---|---|
| OUT.1/OUT.2 | The original N0 held-5 V probe is 0.27 mA short. The auxiliary-well N0 fragment is 0.365 mA short. The low-line RC screen at the 5.20 V ceiling is 0.550 mA short with both plate parasitics. The SOA.2-constrained fixed-bias model at high line misses the rail cap by 0.836 V. Measure the freely regulated mean over P45 at all three loads and loaded reference voltages in §2, and cover the loads between them as the OUT.1 row states. |
| OUT.3, REG.1/REG.2 | At 10 mA, measure maximum minus minimum on the free output over the full steady window, including skipped pulses, at every P45 corner. Record the line and load changes separately. |
| IN.1–IN.3, EFF.1/EFF.2 | The N0 input-power budget is 42.346 mW at 5 mA and 76.082 mW at 10 mA. The `VREF` budget is up to 20 µW at each load, giving combined budgets of 42.366 and 76.102 mW. At both loads record input energy, energy delivered to the load and separate `VREF` power over the same window. Measure enabled no-load and EN pin currents under their own conditions. |
| ST.1, ST.2 | The precharge probes cover only the handoff. Record no-load settling and stress from zero and each §2 pre-bias over P45 with 100 pF ∥ 1 nF. Report the proposed inrush and overshoot checks separately, including the comparison to the same run's settled peak. |
| SD.1, SD.2 | The held-output probe measures isolation. For SD.1 let the output discharge with 100 nF external and measure total `VIN` charge over the last 100 µs of the 1 ms window in all five process sections. Record the powered discharge and powered and unpowered hold-up leakage separately. |
| SOA.1–3, SOA.5, SOA.6, REG.3 | Use the block's own well supply. For each D8 state over P45, retain the output peak, gate-to-terminal peaks and signed junction peaks with their times from the same transient. Include first delivery, skipped pulses, load release, pre-biased restart and shutdown. Record the 5↔10 mA step and recovery for REG.3. |
| AREA.1 | The 0.55 mm² capacitor estimate is analytical. Measure the routed macro bounding box on the DRC-clean, LVS-matched layout. |

[REG]: https://www.ti.com/lit/ds/symlink/reg71050.pdf
[TPS50]: https://www.ti.com/lit/ds/symlink/tps60150.pdf
[TPS]: https://www.ti.com/lit/ds/symlink/tps60140.pdf

## 9. Sources

The original sources were read on 2026-12-20. B.8–B.9 use the pinned
installed build named in §2. The TI datasheets and SKY130 latch-up criteria
were checked on 2026-12-29. The REG71050 and TPS60150 comparisons were
checked on 2026-12-30.

| Tag | Source |
|---|---|
| R | this repository's `README.md` at `cc7d112`: the seven target rows |
| H | this repository's `sim/README.md` and `sim/harness/soa.py` (PR #5): the grid, the checker's metrics and the bring-up findings |
| L | sky130A at the open_pdks revision pinned in §2. The combined library `libs.tech/combined/sky130.lib.spice` (sha256 `48de7c67…`) includes the models under `libs.tech/combined/continuous/`. |
| S | record 0001 Appendix B, especially the committed binned device screens in B.8 |
| W | SkyWater PDK docs, "Device details": <https://skywater-pdk.readthedocs.io/en/main/rules/device-details.html> — read by `2AMLogic/sky130-gate-driver`'s specification on 2026-12-19 and cited from its §3.2; the two selected 5 V devices' `VDS`, `VGS` and `VBS` ranges re-read on 2026-12-31 |
| LU | [SkyWater PDK latch-up/ESD criteria](https://skywater-pdk.readthedocs.io/en/main/rules/assumptions.html#latch-up-esd-criteria) |
| N1 | `2AMLogic/sky130-gate-driver` at `8e5ae8329`: `spec/target-spec.md`, `spec/decision-records/DR-0001-target-spec.md` |
| N2 | `2AMLogic/sky130-ldo` at `f1bcb7dc3`: `spec/target-spec.md` (the corner-name caveat) |
| G1 | `2AMLogic/gf180-charge-pump` at `12d0316f0`: `design/topology-selection.md` (the architecture this block ports, and its open gaps) |
