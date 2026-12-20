# 0001 — Stage topology and SOA plan

- **Status**: proposed
- **Date**: 2026-12-20
- **Author**: Builder agent, issue #1
- **Decides**: the topology, switch drive, well-bias strategy, regulation,
  start-up and shutdown sequencing, sizing budget, MiM parasitic accounting
  and terminal-stress audit behind [`spec/target-spec.md`](../target-spec.md)

## Status notes

This record stays `proposed`. It does not make its own contents binding;
ratification is deferred to a separate, later pull request that changes the
status lines here and in the target specification, as `CLAUDE.md` requires.
Append-only from then on: a later record supersedes a decision, never edits
it. Nothing in this record is evidence about the block: no schematic exists.
The one simulation it rests on is a device screen, labelled as such
(Appendix B).

## Context

Issue #1 asks for the topology and SOA plan of a regulated 3.3 V → 5.0 V
switched-capacitor boost converter on `sky130A`, with closed sizing
equations consistent with every row of the README. The block is the sky130
port of `2AMLogic/gf180-charge-pump`. The record stands on four kinds of
input, each read on 2026-12-20 (source tags are those of §9 of the
specification):

- the README's seven target rows [R];
- the verification harness and what its bring-up found [H];
- the installed models at open_pdks `f6eeac7…`, read directly [L], and a
  45-point device screen of the 5 V switches on the batch fleet [S]
  (Appendix B);
- the gf180 block's topology record [G1] and the sibling sky130
  specifications [N1, N2].

Three findings shape every decision below. From the harness's own bring-up
deck, a cross-coupled doubler with its PMOS wells at `VOUT` [H]:

1. **starts in diode mode.** Until `VIN` passes about twice the NMOS
   threshold the cross-coupled NMOS do not hold the flying nodes, the PMOS
   channels have little `V_SG`, and charge reaches `VOUT` through the p+
   flying-node / n-well junctions: 0.88 V forward at the probe point and
   0.70–1.21 V at the `ss`, `ff` and `sf` extremes, against the 0.3 V bound.
2. **dips below ground on a hard start.** Full-amplitude complementary clocks
   into discharged capacitors pulled a flying node 0.39 V below ground.
3. **says nothing about 10 mA.** The deck is 5 pF at 10 MHz: well under 1 mA.

From the gf180 block this one ports [G1]:

4. its forward body junctions reached **0.67–0.98 V at all five sentinels**
   (PMOS drain-well on every boost edge with the wells at `VOUT`, NMOS at
   start-up) and were reported as an open gap, not closed;
5. its output-shunt regulation gave **33.9 % efficiency at nominal** and
   **145.8 mW of enabled-idle input power**;
6. its clock spanned **141–344 MHz** over the sentinels.

## Decisions

### D1 — Conversion ratio: a 2:1 doubler

The top of the accuracy band at the lowest line needs `VOUT` / `VIN` =
5.20 / 2.97 = 1.75 before any drop. A 3/2 converter reaches 1.5 × 2.97 V =
4.46 V and is excluded. A 2:1 doubler reaches 2 × 2.97 V = 5.94 V and keeps
0.94 V of headroom at that point. Nothing between 3/2 and 2/1 justifies a
second topology for this block. The price of 2:1 is its charge cost (D4).

A MOS-diode Dickson is not a candidate: on the gf180 block the one- and
two-stage Dicksons settled at 1.84–3.00 V and 1.53–3.33 V under 10 mA, each
stage losing a body-effected threshold [G1].

### D2 — Pump core: cross-coupled input switches, clocked output switches

Two equal flying capacitors, two phases, one capacitor charging from `VIN`
while the other is stacked on the driver rail and delivers to `VOUT`.
`n1`, `n2` are the flying nodes (the capacitors' top plates); the bottom
plates are driven by two complementary CMOS drivers from the driver rail
`V_DRV` (D4).

| Phase | C1 bottom | C2 bottom | `n1` | `n2` | N1 (gate `n2`) | N2 (gate `n1`) | P1 | P2 |
|---|---|---|---|---|---|---|---|---|
| A | `V_DRV` | 0 | `VOUT` + `V_sd`: delivers | → `VIN`: charges | off (`V_GS` < 0) | on (`V_GS` ≈ `V_DRV`) | **on** | off |
| B | 0 | `V_DRV` | → `VIN`: charges | `VOUT` + `V_sd`: delivers | on | off | off | **on** |

N1, N2 are `nfet_g5v0d10v5`, source at `VIN`, drain at the flying node,
body at the substrate, **gates cross-coupled** to the opposite flying node.
P1, P2 are `pfet_g5v0d10v5`, source at `VOUT`, drain at the flying node,
body at `VOUT`, **gates clocked**: each is on only while its own capacitor
is boosted, driven by a `VOUT`-referenced level shifter (0 V on, `VOUT`
off), with break-before-make — an output switch turns off before its bottom
plate falls and turns on only after its bottom plate has risen and its
flying node is within `V_sd` of `VOUT`.

- **Input switches stay cross-coupled** because the cross-coupling times
  them by itself: each is on exactly while its capacitor charges and cannot
  conduct into a boosted node. No dead-time logic, no shoot-through path.
- **Output switches are clocked**, not cross-coupled, although the gf180
  block and the bring-up deck cross-couple all four. A PMOS whose gate is
  the opposite flying node has `V_SG` = `VOUT` − `n_other`, which is ≤ 0
  until `VOUT` rises above the other flying node by a threshold. It can only
  start through its body diode — finding 1 — and the same junction
  forward-biases on every transfer thereafter (D3). Its resistance at that
  drive is also the worst in the screen: 16.2 kΩ·µm at N0 and 51.5 kΩ·µm at
  S3, against an estimated 5 kΩ·µm at a full-`VOUT` drive (D6).
- **What it costs.** The output gates swing the whole `VOUT`: about 2.8 mW
  of gate charge drawn from `VOUT` at the worked point, 3.7 mW referred to
  the input (equation 4). It is the largest fixed loss and the first lever
  for the efficiency stretch (D6).

### D3 — Highest-potential n-well bias

**Rule.** Every PMOS n-well is tied to the most positive node its source can
reach, and no PMOS shares a well with a device whose terminal can rise above
that well. The ties: `VOUT` for the output switches and their level
shifters; `V_DRV` for the driver pull-ups; `VIN` for the rail pass device
and every `VIN`-domain PMOS. The library's only isolated NMOS is the 20 V
`nfet_20v0_iso`; `nfet_g5v0d10v5` has four terminals, so every NMOS body is
the common substrate.

**Why the tie alone is not enough.** An output switch sits between a flying
node and `VOUT`. During every transfer its flying-node terminal is
`I` · `R_P` above its well, and that difference is the forward bias of its
drain-well junction. With the wells at `VOUT` the gf180 block measured
0.67–0.96 V here [G1]; the bring-up deck 0.88 V [H]. The spec's SOA.2 row
(≤ 0.3 V) closes that gap with five design rules, each checked by the audit
(D8):

1. **Clocked output gates** (D2), so the switch drops only its own `I` · `R_P`
   and never the whole excess voltage.
2. **Peak current through any output switch ≤ 40 mA in every state.** With
   W_P = 1200 µm the worst-corner resistance is 6.0 Ω: 240 mV.
3. **Excess voltage `VIN` + `V_DRV` − `VOUT` ≤ 0.5 V in every state.** 40 mA
   through the 14 Ω delivery path needs 0.57 V; this is the rule that keeps
   rule 2, and the driver rail (D4) is what makes it hold.
4. **No body-diode start.** A pre-charge NMOS from `VIN` to `VOUT`, gated by
   the sequencer, raises `VOUT` to about `VIN` − `V_th` (2.1–2.8 V) through
   its channel before the first clock edge. Both its junctions stay
   reverse-biased: drain at `VIN`, source at `VOUT`, both at or above the
   substrate.
5. **A defined off state.** Clock stopped with both bottom plates low and
   both output switches on, so the flying nodes follow `VOUT` down through
   channels and never float above a decaying well.

On the input side the only junction at risk is an NMOS drain on a flying
node driven below ground (finding 2). Soft start (D5) and the rule that the
clock never runs at full amplitude into discharged capacitors keep every
flying node at or above −0.3 V.

A dynamic well — each well following max(`VOUT`, `n_i`) through two
cross-driven PMOS well switches — would also bound the drain-well junction,
but it cannot make a cross-coupled output stage start (finding 1), and it
adds four devices whose own junctions need auditing. It is the fallback if
the audit shows a static tie failing, not the plan.

### D4 — Regulation: a regulated driver rail under a hysteretic skip loop

Every unit of charge the pump delivers costs the input two units: one
through the charging switch and one through the bottom-plate driver. The
efficiency ceiling is therefore `VOUT` / (2 · `VIN`): 84.2 % at 2.97 V,
75.8 % at 3.30 V, 68.9 % at 3.63 V (A.2). Holding `VOUT` below 2 · `VIN`
means dropping the excess somewhere. Three places were weighed:

- **An output shunt** (the gf180 scheme) burns the excess at every load:
  33.9 % at nominal and 146 mW idle [G1]. Rejected.
- **Pulse skipping at a full `VIN` drive.** One half-cycle delivers
  C_stage · (2·`VIN` − `VOUT`) · (1 − x) ≈ 606 pC at the worked point.
  The resulting 0.55 V step on 1.1 nF (including 100 pF on-die) exceeds
  the entire start-up accuracy band. The initial current is
  (2·`VIN` − `VOUT`) / `R_path` ≈ 110 mA, almost three times D3's 40 mA
  peak limit. Rejected on its own.
- **A regulated driver rail.** A linear pass element holds the bottom-plate
  drivers' supply at `V_DRV` = `V̄OUT` − `VIN` + δ, and a hysteretic
  comparator (40 mV at `VOUT`) gates the clock. A transfer then delivers
  C_stage · δ · (1 − x): 76 pC at δ = 0.2 V, which is 0.8 mV on 100 nF and
  69 mV on 1 nF. The same rail ramps for soft start, caps the pump's maximum
  output regardless of packet size, and keeps the excess under rule 3. The
  pass element dissipates (`VIN` − `V_DRV`) · `I`, which is part of the same
  2 · `VIN` and costs nothing beyond it (A.2). **Chosen.**

The skip gate is kept beside the rail: at no load the clock stops and the
switching losses stop with it, which a continuously regulated rail alone
would not do.

### D5 — Start-up and shutdown sequence

| State | `EN` | Clock | Bottom plates | Output switches | Pre-charge | Divider | `V_DRV` |
|---|---|---|---|---|---|---|---|
| off | low | stopped | both low | on | off | off | 0 |
| 1 pre-charge | high | stopped | both low | off | on | off | 0 |
| 2 soft start | high | running | switching | clocked | off | on | ramps 0 → regulation point |
| 3 regulate | high | gated | switching | clocked | off | on | regulated |

- **Pre-charge** (about 2 µs) brings `VOUT` to `VIN` − `V_th` through a
  channel: the output switches need about 1.2 V at their source to turn on.
- **Soft start** ramps `V_DRV` over 20 µs with `V_DRV` ≤ `VOUT` − `VIN` +
  0.5 V, so D3's rule 3 holds from the first edge and the inrush is bounded
  by the ramp, not by a resistance. `VOUT` follows; `t_start` ≈ 22–25 µs
  against the 50 µs row.
- **Shutdown** stops the clock with both bottom plates low and the output
  switches on (D3, rule 5); the pre-charge and the divider are switched off.
  With only the on-die 100 pF, `VOUT` falls below 0.5 V within nanoseconds.
  With an external hold-up at 5 V there is no DC path: the capacitors block,
  the divider is open, the pre-charge gate is at 0 V.
- **Restart into a charged output** skips the pre-charge and starts the ramp
  from `V_DRV` = `VOUT` − `VIN`.

### D6 — Sizing budget

**Definitions and units.** `C_stage` is the flying capacitance of one branch
(F); N = 2 branches; `C_fly` = N · `C_stage` is the total flying capacitance.
`f_clk` is the clock frequency (Hz): each capacitor charges once and
discharges once per period. `f_sw` = 2 · `f_clk` is the effective switching
frequency, the number of charge transfers per second. m = 2 is the open-loop
conversion ratio and k_I = 2 the current factor (input charge per output
charge). Topology factor k_C = 1: the output resistance's capacitive part is
k_C / (`f_sw` · `C_stage`) = 1 / (`f_clk` · `C_fly`). Switch resistance is
R_on = ρ / W, with ρ in Ω·µm from the screen at the switch's own gate drive
and corner (specification §3.3) and W in µm.

**Equations.**

1. *Output resistance, first order*: `R_out` ≈ 1 / (`f_sw` · `C_stage`) +
   `R_on` = 1 / (`f_clk` · `C_fly`) + `R_on`, with `R_on` the sum of the
   resistances in the charge and the delivery path. An upper bound: it adds
   two asymptotes the exact solution interpolates.
2. *Output resistance, exact* (A.1), for a two-phase doubler in continuous
   conduction: `R_out` = (T / 2·`C_stage`) · (1 − x·y) / ((1 − x)(1 − y)),
   x = exp(−T / (2·`R_d`·`C_stage`)), y = exp(−T / (2·`R_c`·`C_stage`)), T =
   1/`f_clk`, `R_d` = `R_drv` + `R_P` the delivery path and `R_c` = `R_drv` +
   `R_N` the charge path.
3. *Dropout* (OUT.1, OUT.2): `I_LOAD,max` · `R_out` ≤ 2 · `VIN,min` −
   `V_SET,max` − `V_rip`/2 = 0.885 V.
4. *Efficiency* (EFF.1): η = `VOUT` · `I` / (2 · `VIN` · `I` + `P_fixed`),
   with `P_fixed` the losses beyond the charge cost: gate charge (a loss `L`
   drawn from `VOUT` costs 2 · `VIN` / `VOUT` · `L` at the input), driver and
   level-shifter gates, parasitic capacitance, controller quiescent current.
   Gate charge: P_g = Σ c_g · W · ΔV_g² · `f_clk`, c_g from §3.3 of the
   specification.
5. *Parasitic loss* (D7). Each bottom plate and flying node swings by about
   `V_DRV` once per clock period. Their combined loss is
   P_par ≈ (α_bp + α_fn) · `C_fly` · `V_DRV`² · `f_clk`.
6. *Packet* (A.3): Q = `C_stage` · δ · (1 − exp(−T / (2·`R_d`·`C_stage`))).
7. *Ripple* (OUT.3): `V_pp` ≈ `V_HYS` + Q / `C_OUT,ext`.
8. *Junction forward bias* (SOA.2, D3): `V_sd` = `I_pk` · ρ_P,worst / W_P
   ≤ 0.3 V.
9. *Area* (AREA.1): A_MiM = (`C_fly` + `C_OUT`) / 2 fF·µm⁻².

**How the rows constrain the choices.** Headroom (equation 3) sets the
product `f_clk` · `C_fly` at the binding corner. Ripple sets the hysteresis
and, through equation 6, the excess δ. Efficiency caps `P_fixed` at 8.7 mW
at 5 mA for the row and 3.8 mW for the stretch — and every term of
`P_fixed` but the quiescent current scales with `f_clk`, so capacitance buys
frequency buys efficiency, until the area row stops it. SOA.2 sets a floor
on W_P for the burst current D3 allows. The parasitic ratio α enters
`P_fixed` directly.

**Worked point.** `C_stage` = 400 pF (`C_fly` = 800 pF, 0.40 mm² of MiM),
`f_clk` = 30 MHz, input switches W = 1000 µm each at ρ = 4.35 kΩ·µm (4.35 Ω),
output switches W = 1200 µm each at an estimated ρ = 5 kΩ·µm (4.2 Ω),
driver legs `R_drv` = 10 Ω. Full numbers are in Appendix C; the outcome:

| Row | Requires | Worked point | Margin |
|---|---|---|---|
| OUT.1, OUT.2 dropout | `R_out` ≤ 88.5 Ω at 10 mA | 46 Ω at N0, 64 Ω with MiM −11 %, clock −20 % and corner resistances stacked | 248 mV at the stacked corner |
| Same dropout bound as a clock floor | ≈ 11.5 mS for `f_clk` · `C_fly` (≈ 16.2 MHz at 712 pF) | 24 MHz × 712 pF = 17.1 mS | 5.6 mS, or 7.8 MHz at 712 pF |
| OUT.3 ripple | `V_HYS` + Q / `C_OUT` ≤ 60 mV | 40 + 0.8 mV | 19 mV |
| EFF.1 | `P_fixed` ≤ 8.7 mW at 5 mA | 7.6 mW at α_bp = 2 % and α_fn = 1 % | 1.1 mW at 5 mA. Estimated η is 61.6 % at 5 mA and 67.96 % at 10 mA. |
| EFF.1 stretch | `P_fixed` ≤ 3.8 mW at 5 mA | 7.6 mW | 3.8 mW short at 5 mA |
| SOA.2 drain-well | `I_pk` · ρ_P,worst / W_P ≤ 0.3 V | 40 mA × 6.0 Ω = 240 mV | 60 mV |
| ST.1 | ramp + settling ≤ 50 µs | 20 + ~3 µs | 27 µs |
| ST.2 inrush | 2 · `I_OUT` + `I_fixed` ≤ 50 mA | 22 mA with 10 mA loading the output | 28 mA |
| AREA.1 | MiM + circuitry ≤ 0.65 mm² | 0.45 mm² of MiM + an estimated 0.05–0.10 mm² | about 0.1 mm² |

The clock floor solves equation 2 with `R_out` = 88.5 Ω from equation 3,
`C_stage` = 356 pF, `R_d` = 19.0 Ω and `R_c` = 18.0 Ω. At 16.2 MHz the
result is 88.3 Ω, compared with 63.7 Ω at the worked 24 MHz.

**Levers, in order of what they buy.**

| Lever | Change from the worked point | Effect |
|---|---|---|
| Output-switch gate swing | 5 V → 2.5 V, W 1200 → 2200 µm at an estimated 9 kΩ·µm | Saves 2.0 mW, giving η = 69.8 % / 64.8 % (10 / 5 mA). Needs a regulated low level in the level shifter |
| α_bp | 2 % → 0.6 % (plates over bare field) | −1.0 mW |
| `C_fly` and `f_clk` together | 1.0 nF at 24 MHz | Gate losses fall 20 %. Equation 5 gives the same parasitic loss at fixed ratios and swing. Flying MiM occupies 0.50 mm², or 0.55 mm² including `C_OUT`, leaving 0.10 mm² for circuitry under the area target. |
| Controller quiescent current | 0.2 → 0.1 mA | −0.33 mW |
| `C_fly` down | 600 pF at 40 MHz | Gate losses rise 33 %. The same `C_fly` · `f_clk` gives the same parasitic loss and saves 0.10 mm² of MiM. |

**Not a lever:** the charge cost 2 · `VIN` · `I`. Only a converter with a
smaller conversion ratio at high line (a 3/2 ↔ 2/1 gain switch) could beat
75.8 % at 3.3 V, and the efficiency row is defined at 3.3 V.

### D7 — MiM parasitic accounting

- **The model has no parasitic.** `cap_mim_m3_1` is one ideal capacitor. So
  every simulation of this block carries the parasitic explicitly, as
  `CLAUDE.md` requires: each flying capacitor with C_bp = α_bp · `C_stage`
  from its bottom plate to `VSS` (the harness's `cp_ratio`), and each flying
  node with C_fn = α_fn · `C_stage` to `VSS`.
- **Which plate pays.** Both swing `V_DRV` every half-cycle — the bottom
  plate by the driver, the flying node by the charge transfer — so each
  costs about C_par · `V_DRV`² · `f_clk` whichever way the capacitor is
  drawn. Nothing is gained by choosing.
- **Budget.** Pre-layout: α_bp ≤ 0.02 and α_fn ≤ 0.01, together P_par ≤
  2.1 mW at N0 at the worked point. The library's metal-3-to-field value
  (0.0126 fF/µm²) puts the floor at 0.6 % for a plate over bare field; metal
  beneath the plate raises it. At the harness's provisional α_bp = 0.05
  and α_fn = 0.01, the two parasitics cost 4.16 mW together and efficiency
  falls to 58.6 % at 5 mA. Issue #3's pre-layout decks use both budgets.
- **Skew.** The mandated grid runs at nominal MiM value. The two additional
  S1 cases use −11 % capacitance at opposite resistor skews (specification §2).
- **After layout.** Extraction replaces both ratios with extracted values on
  the pre-layout and extracted efficiency runs alike, and a record supersedes.
  The plate voltage is reported under SOA.4 in every run.

### D8 — Terminal-stress audit

Every SOA row is scored by the harness's checker (`sim/harness/soa.py`),
which resolves every PDK device to its nets and measures the signed extrema
of each node pair over the whole transient, start-up included. This record
fixes what it is run against and how it is read.

**States** × **P45**: start-up from `VOUT` = 0 and into 5.0 V; steady no-load;
steady full-load (10 mA, 15 mA for the stretch); load step 0 ↔ 10 mA; line
step 2.97 ↔ 3.63 V; shutdown with and without an external hold-up.

**Metrics and bounds**: `vgs`, `vgd` ≤ 5.5 V and `vds` ≤ 10.5 V on every
`*_g5v0d10v5`; `vbs_forward`, `vbd_forward` and `well_forward` ≤ 0.3 V on
every FET; `vr` by a diode's name and `vf_forward` ≤ 0.3 V; `device_family`
restricted to the 5 V pair; `plate` ≤ 5.5 V (proposed). The checker's two
CLAUDE.md bounds can be tightened, never relaxed; issue #3 sets its
`junction_forward_v` and `mim_plate_v` to this record's values.

**Polarity map.** Where each device's stress comes from, and which metric
binds (analytical, at N0; the audit replaces each estimate):

| Device | Role | Largest `V_GS` | Largest `V_GD` | Largest `V_DS` | Binding metric |
|---|---|---|---|---|---|
| N1, N2 | input switches, gate = opposite flying node | `V_DRV` + `V_sd`: 1.7 V, 2.8 V at the lowest line | ≈ `VOUT` − `VIN` ≈ 1.7 V | ≈ `VOUT` − `VIN`: 1.7 V, 2.2 V at the lowest line | `vbd_forward`: drain below ground at start |
| P1, P2 | output switches, gate = level-shifted clock | `VOUT` ≤ 5.20 V | `VOUT` + `V_sd`, about 5.17 V at N0 for a 40 mA burst | ≈ `VOUT` − `VIN`: 2.2 V at the lowest line | `vgd` (SOA.1) and `vbd_forward` (SOA.2) |
| driver NMOS | bottom-plate pull-down | `VIN` ≤ 3.63 V | `VIN` ≤ 3.63 V | `V_DRV` ≤ 2.97 V | none close |
| driver PMOS | bottom-plate pull-up on `V_DRV` | `V_DRV` | `VIN` ≤ 3.63 V | `V_DRV` | none close |
| level-shifter PMOS | output gates, source at `VOUT` | `VOUT` | `VOUT` | `VOUT` | SOA.5 |
| level-shifter NMOS | output gates, drain near `VOUT` | `VIN` | ≈ `VIN` | `VOUT` | SOA.5 |
| pre-charge NMOS | `VIN` → `VOUT` at start | `VIN` | ≈ 2.2 V | ≈ 2.2 V | none: both junctions reverse |
| rail pass PMOS | `VIN` → `V_DRV` | ≤ 2.3 V | ≤ 2.3 V | ≤ 2.3 V | none close |
| controller | comparators, oscillator, buffers on `VIN` | ≤ `VIN` | ≤ `VIN` | ≤ `VIN` | none close |

**Reading the audit.**

- A forward bias is the junction's anode-minus-cathode voltage, so a
  reverse-biased junction reads negative; the bound is on the positive peak.
- The NMOS body junction has no modeled forward conduction (Appendix B): a
  forward-biased NMOS body diode injects nothing in simulation. The audit
  bounds its voltage and reports no current; no "the current was small"
  argument is available for it.
- **Near-limit re-run.** Any metric within 50 mV of its bound at the
  testbench's maximum timestep is re-run at half that step; the re-run value
  is the recorded one.
- Issue #3 checks the SOA.5 peak `VOUT` limit of 5.20 V alongside the
  terminal metrics in every transient. With an output switch on (gate at
  0 V), its gate-drain magnitude is `VOUT` + `V_sd`. At 5.20 V and the
  worked-corner 241 mV rise this is 5.441 V, leaving 59 mV to SOA.1.
  A measured gate-drain peak of 5.45 V reaches the 50 mV re-run band.

### D9 — Verification grid

Process {`tt`, `ff`, `ss`, `fs`, `sf`} × temperature {−40, 27, 125} °C ×
`VIN` {2.97, 3.30, 3.63} V, the grid the harness builds; loads 0, 5 and
10 mA (15 mA for the stretch); the output capacitances and initial states of
specification §2; the states of D8 for the SOA rows. The R/C-skewed sections
at S1 and a mismatch Monte Carlo are proposed there for review. Rows are
graded at N0, at every point, or at the named sentinels as the table says.

## Alternatives considered

- **The gf180 core as it stands** — all four switches cross-coupled, wells
  at `VOUT`. It delivers 10 mA and keeps its reverse terminal voltages in
  bound, which is why it was selected there. It cannot meet SOA.2: it starts
  through a body diode and forward-biases on every transfer (D2, D3).
- **Dynamic well tracking** — bounds the drain-well junction but not the
  start, and adds four audited devices (D3). Fallback, not plan.
- **Isolated-well NMOS** — the library's only one is the 20 V `nfet_20v0_iso`,
  outside this block's device class (D3).
- **Output shunt regulation** — the gf180 scheme; 33.9 % nominal (D4).
- **Pure pulse skipping** — bursts of 110 mA and 0.55 V packets on the
  start-up load (D4).
- **A regulated rail without the skip gate** — regulates well, but keeps
  every switching loss at no load; the gate is one comparator (D4).
- **Clocked input switches** — a full-`VIN` gate drive halves their
  resistance (2.19 against 4.35 kΩ·µm) but needs dead time against the
  boost edge. Left to issue #3: the budget closes with either.
- **A 3/2 ↔ 2/1 gain switch** for efficiency at high line — deferred; the
  efficiency row is at 3.3 V (D6).
- **External flying capacitors** — rejected: the clock-driven plate carries
  the full switching current, the boosted plate exceeds 5 V on a 3.3 V pad
  ring, and pad and package parasitics would sit in the charge path.
- **1.8 V devices in the controller** — outside model validity on a 3.3 V
  rail (specification §3.2).

## Consequences

- **Unblocks issue #3.** The schematic has a topology, a phase sequence, a
  well rule, drive schemes, a sequencing table and a sizing budget to
  implement, and the audit that will grade it.
- **Fixes in the harness** (issue #3): the checker's `junction_forward_v`
  becomes this record's 0.3 V and `mim_plate_v` 5.5 V; the decks' `cp_ratio`
  becomes 0.02 with a flying-node capacitance beside it.
- **Hands to design unresolved:**
  - the oscillator's low-end frequency and skip-loop timing, with a dropout
    floor of about 16.2 MHz at the stacked corner (specification §7, item 3);
  - the 5 mA efficiency margin, 1.1 mW at the worked point (D6);
  - the level shifter's drive scheme, full swing or regulated;
  - the comparator's offset at a 1.2 V common mode on 5 V devices;
  - the pre-charge device's size against a loaded start;
  - the extracted parasitic ratios, unknown until layout.
- **Costs.** Driving the output-switch gates costs about 3.7 mW at the
  input. The design adds six devices to the bare cross-coupled core
  (pre-charge, rail pass device, two level shifters and their bias).
  Every phase edge needs break-before-make timing, and the driver rail
  needs its own sequencing.
- **What must be redone if a ratified row moves:**

| Row that moves | Redo |
|---|---|
| IN.1 | the dropout proof (D6), the driver-rail range (D4) |
| OUT.1 band or IN.3 | the accuracy allocation (specification §5) and the comparator budget |
| OUT.2 or OUT.3 | equation 3's budget, `C_fly` and `f_clk`, the hysteresis |
| EFF.1 | D6's lever table, including `C_fly`, the gate swing, α_bp and α_fn |
| ST.1, ST.2 | the ramp of D5 and the pre-charge |
| SOA.2 | D3 as a whole: a larger bound reopens the cross-coupled core |
| AREA.1 | D6's lever table: capacitance against frequency |

## Appendix A — Derivations

### A.1 Output resistance of the two-phase doubler

One capacitor per phase, output held by a large `C_OUT`, switches with
resistance. In the delivery phase (length T/2) the capacitor discharges
toward `VOUT` − `VIN` through `R_d`; in the charge phase it recharges toward
`VIN` through `R_c`. With x = exp(−T/(2·`R_d`·`C_stage`)) and
y = exp(−T/(2·`R_c`·`C_stage`)), steady state requires the charge delivered
per half-cycle, Q, to equal `I` · T/2. Solving the two exponential segments
for the drop D = 2·`VIN` − `VOUT` gives D = `I` · (T / 2·`C_stage`) ·
(1 − x·y) / ((1 − x)(1 − y)), so `R_out` = D / `I`. Limits: full settling
(x, y → 0) gives `R_out` = T / (2·`C_stage`) = 1 / (`f_clk` · `C_fly`), the
capacitive floor; strong resistance (x, y → 1) gives `R_out` = `R_d` + `R_c`.
The first-order sum of the two asymptotes (equation 1) is therefore an upper
bound; at the worked point it reads 70 Ω where the exact value is 46 Ω.
Sizing uses the exact form.

### A.2 Efficiency ceiling

Charge conservation fixes the input: every unit delivered to `VOUT` draws
one unit from `VIN` through the charging switch and one through the
bottom-plate driver, whether the driver is fed from `VIN` directly or
through the rail pass device (which then dissipates the difference). So
`P_IN` = 2 · `VIN` · `I` + `P_fixed` and η → `VOUT` / (2 · `VIN`) as
`P_fixed` → 0. At 3.3 V and 5.0 V that is 75.8 %. The 60 % row at 10 mA
allows 17.3 mW of `P_fixed`; at 5 mA, 8.7 mW; the 68 % stretch allows 7.5 and
3.8 mW.

### A.3 Packet size

From a fully charged flying capacitor with its boosted voltage initially δ
above the held output, one half-cycle moves Q = `C_stage` · δ · (1 − x) into
`VOUT`. With the driver rail at `VIN` and no rail regulation, δ is the whole
excess 2·`VIN` − `VOUT` = 1.6 V at N0. With x = 0.053, the packet is
400 pF × 1.6 V × 0.947 ≈ 606 pC, or 0.55 V on 1.1 nF total at start-up.
The initial current is about 110 mA through a 14 Ω path. With the rail
regulated, δ is the loop's residual, a few tenths of a volt: 76 pC at 0.2 V.

### A.4 What the market review should compare

For each benchmark part: regulated output voltage and tolerance, input
range, maximum load current, whether the flying capacitors are external,
efficiency at its best point and at a tenth of full load, quiescent and
shutdown currents, start-up time and inrush, and package area. This block's
differences to account for: an order of magnitude or more less current, no
external flying capacitors, a 75.8 % ceiling, and an open PDK.

## Appendix B — Device screen (not evidence)

`klt sim` on the batch fleet (runner 0.10.0, ngspice 47, the worker's PDK
stamp `open_pdks f6eeac7…` at executed scope, library sha256 `48de7c67…`
identical on submitting host and worker), `op` analysis, 45 units = process
{`tt`, `ss`, `ff`, `sf`, `fs`} × `VIN` {2.97, 3.30, 3.63} V × {−40, 27,
125} °C, all 45 completed. One device per bias point, W = 100 µm, L = 0.5 µm,
`VDS` = 50 mV, ideal rails, no parasitics. Circuit body without its comment
lines (file sha256 `abb5931d…`); the request adds the 12 expressions below:

```spice
vvin vin 0 3.3
vvout vout 0 5.0
vdsn dsn 0 0.05
bgn gn 0 v = 'v(vout) - v(vin)'
xnc dsn gn 0 0 sky130_fd_pr__nfet_g5v0d10v5 w=100 l=0.5
vdsnf dsnf 0 0.05
bgnf gnf 0 v = 'v(vin)'
xnf dsnf gnf 0 0 sky130_fd_pr__nfet_g5v0d10v5 w=100 l=0.5
vsdp vout dsp 0.05
bgp gp 0 v = 'v(vin)'
xpc dsp gp vout vout sky130_fd_pr__pfet_g5v0d10v5 w=100 l=0.5
vsdpf vin dspf 0.05
xpf dspf 0 vin vin sky130_fd_pr__pfet_g5v0d10v5 w=100 l=0.5
vdst dnt 0 0.05
vgt gnt 0 0.80
xnt dnt gnt 0 0 sky130_fd_pr__nfet_g5v0d10v5 w=100 l=0.5
vspt vout dspt 0.05
bgpt gpt 0 v = 'v(vout) - 0.85'
xpt dspt gpt vout vout sky130_fd_pr__pfet_g5v0d10v5 w=100 l=0.5
vbn3 bn3 0 -0.3
xn3 0 0 0 bn3 sky130_fd_pr__nfet_g5v0d10v5 w=100 l=0.5
vbn5 bn5 0 -0.5
xn5 0 0 0 bn5 sky130_fd_pr__nfet_g5v0d10v5 w=100 l=0.5
vbn7 bn7 0 -0.7
xn7 0 0 0 bn7 sky130_fd_pr__nfet_g5v0d10v5 w=100 l=0.5
vpf3 pf3 0 0.3
xp3 pf3 pf3 0 0 sky130_fd_pr__pfet_g5v0d10v5 w=100 l=0.5
vpf5 pf5 0 0.5
xp5 pf5 pf5 0 0 sky130_fd_pr__pfet_g5v0d10v5 w=100 l=0.5
vpf7 pf7 0 0.7
xp7 pf7 pf7 0 0 sky130_fd_pr__pfet_g5v0d10v5 w=100 l=0.5
```

The measurements: `0.05/(-i(vdsn))*100` (ρ, cross-coupled NMOS drive),
likewise for `vdsnf`, `vsdp`, `vsdpf`; drain currents at the threshold
indicators; `abs(i(vbnN))/2` and `abs(i(vpfN))` for the junctions.

| Quantity | N0 | Minimum over P45 | Maximum over P45 |
|---|---|---|---|
| ρ NMOS, `VGS` = `VOUT` − `VIN` (kΩ·µm) | 4.35 | 2.48 (`sf`, −40 °C, 2.97 V) | 9.96 (`fs`, 125 °C, 3.63 V) |
| ρ NMOS, `VGS` = `VIN` (kΩ·µm) | 2.19 | 1.61 (`sf`, −40 °C, 3.63 V) | 3.36 (`fs`, 125 °C, 2.97 V) |
| ρ PMOS, `VSG` = `VOUT` − `VIN`, well at `VOUT` (kΩ·µm) | 16.2 | 9.15 (`fs`, −40 °C, 2.97 V) | 51.5 (`sf`, −40 °C, 3.63 V) |
| ρ PMOS, `VSG` = `VIN`, well at `VIN` (kΩ·µm) | 6.77 | 4.89 (`ff`, −40 °C, 3.63 V) | 9.79 (`ss`, 125 °C, 2.97 V) |
| `I_D` NMOS at `VGS` = 0.80 V, W = 100 µm | 19 µA | 0.17 µA (`fs`, −40 °C, 2.97 V) | 176 µA (`sf`, 125 °C, 3.63 V) |
| `I_D` PMOS at `VSG` = 0.85 V, W = 100 µm | 1.4 µA | 2.3 nA (`sf`, −40 °C, 2.97 V) | 48 µA (`fs`, 125 °C, 3.63 V) |
| NMOS body junction at 0.3 / 0.5 / 0.7 V forward, per junction | 0.31 / 0.51 / 0.71 pA | same at all 45 points | same at all 45 points |
| PMOS drain-well junction at 0.3 V (per 100 µm) | 51 pA | 50 pA | 3.7 nA (`fs`, 125 °C, 3.63 V) |
| at 0.5 V | 14 nA | 2.5 nA (`sf`, 125 °C, 2.97 V) | 0.85 µA (`fs`, −40 °C, 3.63 V) |
| at 0.7 V | 4.2 µA | 70 nA (`sf`, 125 °C, 2.97 V) | 0.60 mA (`tt`, −40 °C, 3.63 V) |

At `VIN` = 2.97 V the largest cross-coupled NMOS resistance is 5.00 kΩ·µm
(`fs`, 125 °C), the largest cross-coupled PMOS 15.2 kΩ·µm (`sf`, 125 °C);
the two slowest devices are in different sections there, and `ss` (4.88 and
15.1 kΩ·µm) has the largest sum.

A companion `ngspice -b` run at N0 only (deck sha256 `6318caf3…`) sweeps
the gate of each device: by transconductance extrapolation the threshold is
0.855 V (NMOS) and 0.988 V (PMOS, well at its source); by a 1 MHz
small-signal current at a 1.7 V drive the gate capacitance is 168.8 fF and
154.2 fF for W = 100 µm. Neither was run at another corner.

Known optimism: ideal rails, no Miller coupling from the driven terminal, no
parasitics, one geometry, 50 mV `VDS`. The screen is an input to sizing, not
a result: issue #3's simulations supersede every number here.

## Appendix C — Worked sizing example

Design point: `C_stage` = 400 pF, N = 2, `f_clk` = 30 MHz, `R_drv` = 10 Ω,
W_N = 1000 µm at ρ_N = 4.35 kΩ·µm (4.35 Ω), W_P = 1200 µm at ρ_P = 5 kΩ·µm
(4.17 Ω; an estimate, extrapolated from the 6.77 kΩ·µm measured at 3.3 V),
`V_DRV` = 1.70 V at N0, hysteresis 40 mV.

| Quantity | N0 | Stacked worst case |
|---|---|---|
| `R_d` = `R_drv` + `R_P`; `R_c` = `R_drv` + `R_N` | 14.2 Ω; 14.35 Ω | 19.0 Ω (ρ_P × 1.44, `R_drv` × 1.3); 18.0 Ω |
| τ_d = `R_d`·`C_stage`; τ_c | 5.7 ns; 5.7 ns | 6.8 ns; 6.4 ns at `C_stage` −11 % |
| `f_clk`, `C_stage` | 30 MHz, 400 pF | 24 MHz, 356 pF |
| x; y | 0.053; 0.055 | 0.046; 0.039 |
| capacitive floor 1 / (`f_clk` · `C_fly`) | 41.7 Ω | 58.5 Ω |
| **`R_out`**, exact | **46 Ω** | **64 Ω** |
| `I` · `R_out` at 10 mA | 0.46 V | 0.64 V |
| Available open-loop output at `VIN` = 2.97 V, less half ripple | 5.45 V | 5.27 V |
| margin over `V_SET,max` = 5.025 V | 0.42 V | 0.25 V |

The N0 loss budget refers each term to the input and uses both D7 ratios.

| Term | Value | Note |
|---|---|---|
| output-switch gate charge | 2.77 mW from `VOUT` → 3.66 mW | 2 × 1200 µm × 1.54 fF/µm × 5.0² × 30 MHz |
| input-switch gate charge | 0.39 mW | charged from the flying nodes at `V_DRV` |
| driver and level-shifter gates | 0.78 mW | includes the pre-driver chain |
| bottom-plate parasitic | 1.39 mW | 0.02 × 800 pF × 1.70² × 30 MHz |
| flying-node parasitic | 0.69 mW | 0.01 × 800 pF × 1.70² × 30 MHz |
| controller quiescent current | 0.66 mW | 0.2 mA |
| **`P_fixed`** | **7.6 mW** | 7.57 mW before rounding |
| η at 10 mA and at 5 mA | 67.96 % and 61.6 % | equation 4, ceiling 75.8 % |

Areas: `C_fly` 0.40 mm², `C_OUT` 0.05 mm², MiM total 0.45 mm²; the
switches, drivers, wells and controller are estimated below 0.10 mm² and sit
under the MiM where the stack allows. Junction: the output-switch
drain-well forward bias is 167 mV at N0 and 241 mV at the worst corner for a
40 mA burst.

Every figure in this appendix is an analytical estimate. None is a
simulation of the block.
