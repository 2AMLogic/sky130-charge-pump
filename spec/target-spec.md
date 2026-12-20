# Target specification — sky130-charge-pump

**Status: proposed**

This is a draft for review (issue #1), not a ratified specification. This
document defers ratification to a separate, later pull request; until that
happens no number here is a limit anyone may cite. Every value is a design
target, never a measured result ("no claim without a testbench"). The
topology, the regulation strategy, the well-bias strategy and the sizing
budget behind each row are in
[`decision-records/0001-stage-topology-and-soa-plan.md`](decision-records/0001-stage-topology-and-soa-plan.md)
(record 0001). Nothing of the block has been simulated: no schematic exists
yet. What exists is the verification harness (issue #2) and a device screen
of the pinned models that this spec cites for its switch resistances
(record 0001, Appendix B).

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
| `VIN` | power | 3.3 V | the only power source for the block |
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
(the start-up test load: ST.*), **none** (SD.2).

**Model set.** `sky130A` as built by open_pdks `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`
— the pin `sim/toolchain.json` checks — through
`libs.tech/combined/sky130.lib.spice` (file sha256 `48de7c67…`), ngspice 47 or
later. A record names the library section and the `SOURCES` line it ran
against. Every run includes both the bottom-plate and flying-node parasitics
of each flying capacitor (D7).

**Evaluation.** Unless a row says otherwise:

- *Steady state* begins 200 µs after `EN` (or after a step) and lasts 100 µs.
  `V̄OUT` is the time average over the window; ripple is max − min of `VOUT`.
- *Input power* `P_IN` = `V̄IN` · `ĪIN`, with `ĪIN` the charge through `VIN`
  in the window divided by its length, so switching spikes are counted. Power
  drawn from `VREF` is excluded from `P_IN` and reported beside it (≤ 20 µW).
- *Input source*: ideal, with 100 nF at the `VIN` pin. `EN` edges are 10 ns.
- *Initial state*: `VIN` and `VREF` present and settled; `VOUT` and the flying
  nodes at 0 V; `EN` rises at t = 0. ST.1 and the SOA rows also run with
  `VOUT` pre-biased at 5.0 V (a restart into a charged output).
- *Averaging for peak currents*: a moving average over 100 ns.

**Grading.** An N0 bound is checked at N0. An every-point bound is checked at
all 45 and at the R/C-skewed points when the row names them. A row with no
explicit point is an every-point row.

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
validity as the operating ceiling and takes CLAUDE.md's bounds, which are
tighter than model validity by 0.5 V, as the row values. The MiM capacitor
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

Read from the installed library [L] and from a 45-point device screen of the
pinned models on the batch fleet [S] (record 0001, Appendix B: one device per
bias point, W = 100 µm, L = 0.5 µm, `VDS` = 50 mV; not evidence).

- **Gate oxide and capacitance [L, S].** `toxe` = 11.6 nm. Gate capacitance
  1.69 fF/µm (NMOS) and 1.54 fF/µm (PMOS) at a 1.7 V drive, L = 0.5 µm.
- **Threshold [S].** At N0, by transconductance extrapolation: 0.855 V
  (NMOS) and 0.988 V (PMOS). A cross-coupled gate drive of `VOUT` − `VIN`
  (1.37–2.03 V) leaves an overdrive of 0.4–1.2 V: the switches run in
  moderate inversion, and their resistance depends strongly on where they
  are driven.
- **Switch resistance [S].** ρ = `R_on` · W, in Ω·µm:

| Drive | Device | N0 | range over P45 |
|---|---|---|---|
| cross-coupled, `VGS` = `VOUT` − `VIN` | NMOS | 4.35 k | 2.48 k (`sf`, −40 °C, 2.97 V) … 9.96 k (`fs`, 125 °C, 3.63 V) |
| full rail, `VGS` = `VIN` | NMOS | 2.19 k | 1.61 k … 3.36 k |
| cross-coupled, `VSG` = `VOUT` − `VIN` | PMOS | 16.2 k | 9.15 k … 51.5 k (`sf`, −40 °C, 3.63 V) |
| full rail, `VSG` = `VIN` | PMOS | 6.77 k | 4.89 k … 9.79 k (`ss`, 125 °C, 2.97 V) |

  The cross-coupled PMOS is 3.7× the cross-coupled NMOS at N0 (16.2 k
  against 4.35 k), and at high line, cold it reaches 51.5 kΩ·µm. At `VIN` =
  2.97 V the worst input switch is 5.00 kΩ·µm (`fs`, 125 °C) and the worst
  full-rail-driven PMOS 9.79 kΩ·µm (`ss`, 125 °C). An output switch driven
  by the full `VOUT` (about 5 V) was not screened; record 0001 (D6)
  extrapolates it from the 3.3 V row and marks it an estimate.
- **Corner letters [S, N2].** At `VGS` = 0.80 V the NMOS drain current is
  lowest in `fs` and highest in `sf`, at every temperature: this library
  orders the NMOS corners against the names. `2AMLogic/sky130-ldo`'s
  specification records the same caveat for the PMOS. Measure, per device,
  per bias point.
- **Mismatch [L].** Threshold mismatch coefficient 8.2 mV·µm (NMOS, SkyWater
  "data") and 12 mV·µm (PMOS, "estimated"), scaling as 1/√(W·L) per
  instance; poly resistor 2.06 %, MiM 0.47 %, same scaling.
- **Junctions [S].** The NMOS body junction has no modeled forward
  conduction: 0.31 pA at 0.3 V and 0.71 pA at 0.7 V for a 100 µm device, the
  same at every one of the 45 points. A forward-biased NMOS body diode
  injects nothing in simulation, so no simulated current can show one; the
  audit (SOA.2) bounds its *voltage*. The PMOS p+ / n-well junction is
  modeled: per 100 µm of width it conducts 0.05–3.7 nA at 0.3 V forward
  (about 0.05 nA at 27 °C, most at 125 °C), 2.5 nA to 0.85 µA at 0.5 V, and
  70 nA to 0.60 mA at 0.7 V.
- **MiM [L].** The model is one ideal capacitor: no parasitic, no voltage
  dependence. The library's metal-3-to-field capacitance is 1.26 × 10⁻⁵ F/m²
  (typical), 0.0126 fF/µm²: 0.6 % of the MiM density for a plate over bare
  field. Metal routed beneath the plate raises it.
- **Isolation.** The only isolated NMOS in the pinned library is
  `nfet_20v0_iso` (a fifth substrate terminal, a 20 V device): outside this
  block's class. `nfet_g5v0d10v5` has four terminals, so every NMOS shares
  the p-substrate.

### 3.4 Terminal rules

| ID | Rule | Bound | Basis |
|---|---|---|---|
| SOA.1 | every `*_g5v0d10v5` terminal, in every analysis | `VGS` and `VGD` magnitudes ≤ 5.5 V; `VDS` ≤ 10.5 V | CLAUDE.md; model validity is 11.0 V [W] |
| SOA.2 | every body, well and diode junction, in every analysis | forward bias ≤ 0.3 V: for an NMOS its p-substrate body against source and drain; for a PMOS its p+ source and drain against the n-well and the n-well against the substrate | harness default, proposed here for ratification (§3.3: 0.3 V is one to three decades below the 0.5 V conduction) |
| SOA.3 | any MOSFET in the block | `nfet_g5v0d10v5` or `pfet_g5v0d10v5` only | CLAUDE.md; the checker's `device_family` rule covers the controller too (§3.2) |
| SOA.4 | every MiM plate pair | ≤ 5.5 V | proposed; nothing is published (§3.1) |
| SOA.5 | instantaneous `VOUT` in every transient | ≤ 5.20 V | An on-state output PMOS has its gate at 0 V and its drain at `VOUT` + `V_sd`. Reserving SOA.2's full 0.30 V drain-to-well rise leaves 5.50 − 0.30 = 5.20 V under SOA.1. Audit the actual gate-to-terminal voltages on each device (record 0001, D8). |

The two CLAUDE.md bounds can be tightened in the harness's `Limits`, never
relaxed. No tighter device-model limit than CLAUDE.md's was found; the
tighter *design* limits are SOA.2 and SOA.5.

## 4. Target table

The README's seven rows appear here as IN.1, OUT.1–3, EFF.1, ST.1, SD.1 and
AREA.1, verbatim in value, unit, condition and stretch (SOA.1 restates the
device limits the start-up row carries). The rows marked **(proposed)** are
bounds this draft adds inside the README's envelope for the reviews to
accept, move or strike (§7).

| ID | Parameter | Target | Stretch | Definition and condition |
|---|---|---|---|---|
| IN.1 | Input supply `VIN` | 3.3 V ± 10 % (2.97–3.63 V) across −40 °C to 125 °C | 2.7–3.63 V | grid axis |
| IN.2 | Enable `EN` | 3.3 V CMOS: `VIH` ≥ 0.7·`VIN`, `VIL` ≤ 0.3·`VIN`; `EN` = 0 V is shutdown | — | input current ≤ 1 µA at either level |
| IN.3 | Reference `VREF` | 1.200 V ± 1 %, source impedance ≤ 1 kΩ | — | condition (§5): the reference's tolerance is charged to the accuracy budget; the stretch needs ± 0.5 % |
| OUT.1 | Regulated output `VOUT`, `I_LOAD` = 0–10 mA | 5.00 V ± 4 % (4.80–5.20 V) across all 45 PVT corners, `C_LOAD` = 100 pF ∥ 100 nF | ± 2.5 % | `V̄OUT` at each of the three loads; every point, plus the R/C-skewed points |
| OUT.2 | Continuous load current `I_LOAD,max` | ≥ 10 mA across all PVT corners | ≥ 15 mA | the largest `I_LOAD` at which OUT.1 still holds at each point |
| OUT.3 | Output peak-to-peak voltage ripple | ≤ 60 mVpp at `I_LOAD` = 10 mA, on-die + 100 nF decoupling | ≤ 30 mVpp | every point; steady-state window |
| REG.1 **(proposed)** | Line regulation | `V̄OUT` moves ≤ ±0.5 % (25 mV) over `VIN` 2.97 → 3.63 V | — | at each load; N0 and S1; inside the OUT.1 envelope (§5) |
| REG.2 **(proposed)** | Load regulation | `V̄OUT` moves ≤ ±0.5 % (25 mV) over `I_LOAD` 0 → 10 mA | — | at each `VIN`; N0 and S1; inside the OUT.1 envelope |
| REG.3 **(proposed)** | Load transient | 5 ↔ 10 mA, 1 µs edges: \|Δ`VOUT`\| ≤ 150 mV, back inside the OUT.1 band within 20 µs | — | N0, S1, S3; 100 nF decoupling |
| EFF.1 | Peak power conversion efficiency | ≥ 60 % at `VIN` = 3.3 V, `I_LOAD` = 5 mA **and** 10 mA, `tt`, 27 °C | ≥ 68 % | η = `V̄OUT`·`I_LOAD` / `P_IN` (§2); 100 nF decoupling; both loads must pass |
| EFF.2 **(proposed)** | No-load input current | `ĪIN` ≤ 1 mA at N0, ≤ 2.5 mA at every point, `EN` high, `I_LOAD` = 0 | ≤ 0.5 mA | after 1 ms at no load |
| ST.1 | Startup settling time | `t_start` ≤ 50 µs (`C_LOAD` = 100 pF ∥ 1 nF), with peak device `VGS`, `VGD` ≤ 5.5 V and `VDS` ≤ 10.5 V | — | from `EN` crossing 0.5·`VIN` to `VOUT` entering 4.80–5.20 V and staying; every point; SOA.1–SOA.5 hold through the transient |
| ST.2 **(proposed)** | Startup inrush and overshoot | `I_IN,peak` ≤ 50 mA; `VOUT` ≤ 5.10 V at any time | — | `C_LOAD` = 100 pF ∥ 1 nF, at no load and at 10 mA; every point; restart into 5.0 V pre-biased output included |
| SD.1 | Shutdown leakage | `I_Q,off` ≤ 1 µA at `EN` = 0, 27 °C, `VIN` = 3.3 V | — | `ĪIN` over the last 100 µs of a 1 ms window after `EN` falls. Proposed addition: ≤ 5 µA at 125 °C, every point |
| SD.2 **(proposed)** | Output leakage and discharge | `I(VOUT)` ≤ 1 µA with `EN` = 0 and `VOUT` held at 5.0 V, `VIN` = 3.3 V or 0 V; with no external capacitor `VOUT` < 0.5 V within 10 µs of `EN` falling | — | the divider is disconnected when off |
| SOA.1–5 | Terminal voltages | §3.4, every point and every state of §6 (record 0001, D8) | — | §3.4 |
| AREA.1 | Post-layout macro area `Area` | ≤ 0.65 mm² | ≤ 0.45 mm² | bounding-box area of the DRC-clean, LVS-matched block, wells, guard rings and power metal included, pads and sealring excluded |

A provisional bound is a reasoned starting value with no external source; §7
lists them for the reviews to accept, move or strike.

## 5. Regulation budget and the headroom proof

**Accuracy allocation (OUT.1).** The ± 4 % band (± 200 mV) is spent as
follows, worst case summed. The line- and load-regulation rows live inside
the same band: no setpoint error + line + load + half ripple may exceed 4 %.

| Element | Allocation | Basis |
|---|---|---|
| `VREF` tolerance (IN.3, a condition) | ± 1.0 % = ± 50 mV | external to this block |
| feedback divider ratio | ± 0.25 % = ± 12 mV | resistor mismatch 2.06 %·µm-normalized over ≥ 2,400 µm² per resistor: 3σ ≈ 0.14 % [L] |
| comparator offset and hysteresis centre | ± 0.5 % = ± 25 mV | 6 mV referred to the comparator input at 3σ; input devices need W·L ≥ 100 µm² at 8.2 mV·µm [L] |
| ripple (OUT.3) | ± 30 mV | half of 60 mVpp |
| load regulation (REG.2) | ± 0.5 % = ± 25 mV | the loop's finite gain |
| **sum** | **142 mV = 2.84 %** | 58 mV inside the band; root-sum-square 69 mV |

If the reference is ± 2 % instead, the sum is 192 mV = 3.84 % and the band
closes to 8 mV. That is why IN.3 is a condition the reviews must settle (§7).

**Dropout headroom.** The loop holds `VOUT` at its set point only while the
pump can still deliver. With `R_out` the pump's output resistance (record
0001, D6), `V_SET,max` = 5.025 V the highest set point the allocation allows,
and 30 mV half the ripple, holding `VOUT` at the lowest line requires
`I_LOAD,max` · `R_out` ≤ 2 · 2.97 V − `V_SET,max` − 30 mV = 0.885 V, so
**`R_out` ≤ 88.5 Ω at 10 mA at the binding corner**. The worked sizing of
record 0001 gives 46 Ω at N0 and 64 Ω with the worst cases stacked (MiM −11 %,
clock −20 %, corner resistances). At low line this gives 5.27 V of available
open-loop output after the ripple allowance, 248 mV above the set point.

**The one junction this topology must watch (SOA.2).** An output switch
sits between a flying node and `VOUT`, its well at `VOUT`. During a charge
transfer its flying-node terminal is `I` · `R_P` above its well, and that is
the forward bias of its drain-well junction. It is held under 0.3 V by
bounding the current through every output switch to 40 mA (record 0001, D3,
D6), which the regulated driver rail makes possible. The gf180 block this one
ports measured 0.67–0.96 V here on every boost edge and reported it as an
open gap [G1]; this spec makes closing it a row.

## 6. States and negative controls

Every SOA row is checked in each of these states, at every point of P45:
**start-up** (EN rising from `VOUT` = 0, and into 5.0 V), **steady no-load**,
**steady full-load** (10 mA; 15 mA for the stretch), **load step** (0 ↔ 10 mA,
1 µs edges), **line step** (2.97 ↔ 3.63 V, 100 ns), **shutdown** (EN falling,
with and without an external hold-up on `VOUT`).

The controls are defined here; their testbenches belong to issue #3. Each one
names a stimulus, a measurement, a pass rule and a known-bad variant that must
make the check fail. A control whose known-bad variant passes is a broken
control, not a passing block.

| ID | Name | Stimulus and measurement | Pass rule | Known-bad variant that must fail |
|---|---|---|---|---|
| NC-1 | SOA checker is live | the harness's planted-fault deck (`sim/smoke-fault`, issue #2) | every planted fault flagged | exists and passes on `main` [H] |
| NC-2 | Corner switching is live | the harness self-test, normal and sabotaged | the sabotaged run's per-axis sensitivity checks fail | exists on `main` [H] |
| NC-3 | Regulation is live | S4 with the skip comparator disabled and the driver rail at `VIN` | OUT.1 fails: `VOUT` rises above 5.20 V | by construction |
| NC-4 | Start-up audit sees a hard start | ST.1 at N0 with soft start removed, full-amplitude clock into discharged capacitors | a flying node below −0.3 V or `I_IN,peak` over 50 mA is flagged | the harness's bring-up deck measured a flying node 0.39 V below ground this way [H] |
| NC-5 | The audit reads the well node | steady full-load at N0 with one output switch's well tied to `VIN` | SOA.2 fails on that device's source-well junction | the bring-up deck's 0.88 V is this control in real life [H] |
| NC-6 | Divider is in the loop | N0 with the divider ratio raised 3 % | OUT.1 fails | by construction |
| NC-7 | Off state is gated | SD.1 with the pre-charge switch held on | `I_Q,off` exceeds 1 µA: `VOUT` is pulled up | by construction |

## 7. Open items for the EE and market reviews

1. **Efficiency at 5 mA is the binding feasibility risk.** A 2:1 pump
   regulated by dropping voltage spends 2 · `VIN` per unit of output charge,
   so its ceiling is `VOUT` / (2 · `VIN`) = 75.8 % at 3.3 V (68.9 % at
   3.63 V). At 5 mA the 60 % row leaves 8.7 mW for everything beyond that
   charge. With 2 % bottom-plate and 1 % flying-node parasitics, the worked
   sizing estimates 7.6 mW of fixed losses, giving 61.6 % efficiency and
   1.1 mW of margin. Raising the bottom-plate ratio to the harness's
   provisional 5 % with the same flying-node budget gives 58.6 %. Reviews
   should confirm the row, its two loads and both D7 parasitic budgets.
2. **Reference tolerance (IN.3).** ± 1 % is assumed; ± 2 % nearly closes the
   accuracy band (§5). Which source supplies `VREF`?
3. **Clock frequency range.** At the stacked corner (712 pF total), dropout
   sets a floor of about 16.2 MHz, 46 % below the 30 MHz nominal clock
   (record 0001, D6). The 24 MHz worked corner leaves 7.8 MHz of headroom.
   Check the oscillator across P45 and the low-capacitance corners, including
   regulation and skip-loop timing at its slow end. If the clock falls below
   the dropout floor, options include compensation, an external clock pin
   (a sixth port), or more flying capacitance.
4. **Output-switch drive (record 0001, D2).** Clocked output switches instead
   of the cross-coupled gates of the gf180 block. A cross-coupled PMOS
   cannot start without its body diode and forward-biases on every transfer
   [H, G1]; the clocked drive draws 2.8 mW from `VOUT` (3.7 mW at the input)
   and buys the SOA.2 row. A reduced gate swing recovers about 2.0 mW.
5. **Forward-bias bound 0.3 V (SOA.2).** Ratifies the harness default. The
   reviews may prefer a different number; none is published.
6. **Proposed rows and conditions:** IN.2, IN.3, REG.1–3, EFF.2, ST.2, SD.2,
   the 125 °C reading of SD.1, SOA.4, SOA.5, the R/C-skewed points, the
   mismatch Monte Carlo, and grading OUT.1 also at 1 nF.
7. **Startup under load.** ST.1 is graded at no load; ST.2 adds 10 mA.
   Should `t_start` also be bounded with a 10 mA load from `VOUT` = 0?
8. **Flying capacitors off-die** are not supported by this draft: the
   clock-driven plate carries the full switching current and the boosted
   plate exceeds 5 V (record 0001, D7). Confirm, or scope a variant.

## 8. Commercial context

Regulated 5 V switched-capacitor doublers are established commercial parts,
typically at tens to hundreds of milliamps from a single cell, with external
flying capacitors. This block is far smaller in current, integrates its
flying capacitors on a 5 V thick-oxide open-PDK process, and pays for the
integration with a higher switching loss and a 75.8 % ceiling. No datasheet
was fetched for this record and no number above is copied from one; the
market review should benchmark it (record 0001, Appendix A.4 lists what to
compare).

## 9. Sources

All read on 2026-12-20. Model facts are from the installed build named in §2;
the device screen ran on the batch fleet against the same revision.

| Tag | Source |
|---|---|
| R | this repository's `README.md` at `cc7d112`: the seven target rows |
| H | this repository's `sim/README.md` and `sim/harness/soa.py` (PR #5): the grid, the checker's metrics and the bring-up findings |
| L | sky130A at the open_pdks revision pinned in §2. The combined library `libs.tech/combined/sky130.lib.spice` (sha256 `48de7c67…`) includes the models under `libs.tech/combined/continuous/`. |
| S | the 45-point device screen of record 0001, Appendix B (not evidence) |
| W | SkyWater PDK docs, "Device details": <https://skywater-pdk.readthedocs.io/en/main/rules/device-details.html> — read by `2AMLogic/sky130-gate-driver`'s specification on 2026-12-19 and cited from its §3.2; not re-read for this record |
| N1 | `2AMLogic/sky130-gate-driver` at `8e5ae8329`: `spec/target-spec.md`, `spec/decision-records/DR-0001-target-spec.md` |
| N2 | `2AMLogic/sky130-ldo` at `f1bcb7dc3`: `spec/target-spec.md` (the corner-name caveat) |
| G1 | `2AMLogic/gf180-charge-pump` at `12d0316f0`: `design/topology-selection.md` (the architecture this block ports, and its open gaps) |
