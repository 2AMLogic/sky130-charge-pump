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
The simulations it rests on are a device screen and a few single-corner
probes, labelled as such (Appendix B).

**Corrections in this revision (review of `1d15d70`).** The worked point is
re-derived, not patched, because the corrections interact:

1. Appendix B's NMOS rows grounded the source, but the input switches have
   their source at `VIN` and their body at ground. The resistance is 2.2×
   higher at 3.30 V and the body-junction rows measured the reverse direction
   (Appendix B, "Superseded rows").
2. The driver rail follows the load: `D` = `I` · `R_out`, which the 0.5 V cap
   of the first draft could not carry (D3 rule 3, D4).
3. Every switching load is referred to the supply that feeds it (D6
   equation 4, Appendix C). The worked point no longer meets EFF.1 at 5 mA.
4. The start-up and shutdown sequence is redefined (D5), and the off state
   has a static probe (Appendix B).
5. The accuracy budget sums line regulation and the set-point maximum is
   5.1375 V (specification §5).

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
  S3, against 5.05 kΩ·µm measured at N0 with a full-`VOUT` drive
  (Appendix B).
- **The input switches' source is at `VIN`, their body at ground.** Their
  resistance is therefore that of a body-affected device: at the
  cross-coupled drive `VGS` = `VOUT` − `VIN`, 5.17 kΩ·µm at 2.97 V, 9.59 at
  3.30 V and 139 at 3.63 V (N0, Appendix B). At high line the drive is too
  weak to conduct on its own: it relies on the gate being `VOUT` + `V_sd`
  rather than `VOUT`, and on the rail rising with the load (D4), which
  lifts it to 4.7 kΩ·µm at `VGS` = 2.2 V. Dropout binds at low line, where
  the resistance is lowest, so the sizing uses the 2.97 V values (D6); the
  3.63 V corner is handed to issue #3 to confirm.
- **What it costs.** The output gates swing the whole `VOUT`: 1.85 mW of
  gate charge drawn from `VOUT` at the worked point, 2.44 mW referred to
  the input (equation 4). It is the largest single fixed loss after the
  parasitics and the first lever for the efficiency row (D6).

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
2. **Drain-well rise `V_sd` = `e_0` · `R_P` / `R_d` ≤ 0.3 V in every
   state**, `e_0` the flying node's excess over `VOUT` at the start of a
   transfer and `R_d` = `R_drv` + `R_P` (equation 2). With W_P = 1000 µm and
   `R_drv` = 10 Ω, `R_P` / `R_d` is 0.34 at N0 and 0.36 at the stacked
   corner. At 10 mA this is 149 mV at N0 and 222 mV stacked (D6).
3. **Transfer drop `D` = `VIN` + `V_DRV` − `VOUT` ≤ 0.75 V in every state,
   the first edge included.** Rule 2 turns this into a bound: `e_0` = `D` ·
   (1 − y) / (1 − x·y) is 0.72 V at `D` = 0.75 V, and 0.72 V × 0.36 = 0.26 V.
   Continuous operation at a load `I` needs `D` = `I` · `R_out`: 0.48 V at
   N0 and 0.64 V at the stacked corner for 10 mA, both inside the cap. The
   15 mA stretch needs 0.97 V at the stacked corner, which the cap forbids
   (D6, specification §7 item 9). The driver rail (D4) is what holds the cap.
4. **No body-diode start.** A pre-charge PMOS from `VIN` to `VOUT`, its gate
   ramped by the sequencer, raises `VOUT` to within 0.1 V of `VIN` before the
   first clock edge. Its well is at max(`VIN`, `VOUT`) through two small
   selector PMOS, so every junction of the three devices stays reverse-biased
   whichever of the two is higher, and the gate returns to the well to turn
   it off. An NMOS pre-charge was rejected: it stops one threshold below
   `VIN`, at least 0.855 V (N0, no body effect; the source follower has some).
   The first transfer would then see `e_0` of at least 0.855 V with the
   output switch driven at about 2.4 V, where interpolating Appendix B's
   16.2 kΩ·µm at 1.7 V and 6.77 kΩ·µm at 3.3 V gives about 10 kΩ·µm: `V_sd` =
   0.855 V × 10 / (10 + 10) = 0.43 V, over the bound (D5).
5. **A defined off state.** Clock stopped, both bottom plates low, both
   output switches **off** (gates held at `VOUT` by a keeper), both flying
   nodes pulled to ground through a 50 Ω NMOS each, the pre-charge off. With
   an external hold-up on `VOUT` and `VIN` at 0 V or 3.3 V no device conducts
   (Appendix B probe: 1.3 nA and 1.0 nA from a 5.0 V hold-up). The first
   draft left both output switches on, so a 5 V hold-up raised the flying
   nodes and turned the cross-coupled input switches on into an unpowered
   `VIN`. A reviewer's simulation of that state drew 0.617 A.

On the input side the junctions at risk are an NMOS body against a flying
node driven below ground (finding 2), which the soft start (D5) and the
pull-downs keep at or above −0.3 V, and the same body junction when a flying
node is pulled to ground while another node is boosted. The NMOS body
junction conducts forward (Appendix B): 0.5 µA at 0.5 V and 0.44 mA at
0.7 V per 100 µm of width.

A dynamic well — each well following max(`VOUT`, `n_i`) through two
cross-driven PMOS well switches — would also bound the output switches'
drain-well junction, but it cannot make a cross-coupled output stage start
(finding 1), and it would put four more devices in the pumped path. It is
used here only for the pre-charge device, where `VOUT` and `VIN` swap order
during a sequence (rule 4); for the output switches it is the fallback if the
audit shows a static tie failing, not the plan.

### D4 — Regulation: a regulated driver rail under a hysteretic skip loop

Every unit of charge the pump delivers costs the input two units: one
through the charging switch and one through the bottom-plate driver. The
efficiency ceiling is therefore `VOUT` / (2 · `VIN`): 84.2 % at 2.97 V,
75.8 % at 3.30 V, 68.9 % at 3.63 V (A.2). Holding `VOUT` below 2 · `VIN`
means dropping the excess somewhere. Three places were weighed:

- **An output shunt** (the gf180 scheme) burns the excess at every load:
  33.9 % at nominal and 146 mW idle [G1]. Rejected.
- **Pulse skipping at a full `VIN` drive.** One half-cycle delivers
  C_stage · (2·`VIN` − `VOUT`) · (1 − x) ≈ 750 pC at the worked point.
  The resulting 0.68 V step on 1.1 nF (including 100 pF on-die) exceeds
  the entire start-up accuracy band. The first transfer has `e_0` = 1.6 V
  across a 15 Ω path: 106 mA, and a `V_sd` of 0.54 V against rule 2's 0.3 V.
  Rejected on its own.
- **A regulated driver rail.** A linear pass element holds the bottom-plate
  drivers' supply at `V_DRV` = `V̄OUT` − `VIN` + `D`, where the loop sets
  `D` to what the load needs: `D` = `I` · `R_out`, from 0 at no load to
  0.48 V at 10 mA and N0 (0.64 V stacked). A hysteretic comparator (40 mV at
  `VOUT`) gates the clock. A transfer then delivers C_stage · `D` · (1 − x):
  94 pC at `D` = 0.2 V (0.9 mV on 100 nF, 85 mV on 1.1 nF), and 208 pC per
  half-cycle at 10 mA (2.1 mV on 100 nF). The rail's range is bounded below
  by 0 and above by the pass device, `V_DRV` ≤ `VIN` − `V_pass`, with
  `V_pass` = 50 mV allowed (specification §5). It is also what keeps rule 3.
  The same rail ramps for soft start and caps the pump's maximum output
  regardless of packet size. The pass element dissipates
  (`VIN` − `V_DRV`) · `I_rail`, where `I_rail` is the charge drawn through the
  drivers; that is part of the same 2 · `VIN` (A.2). **Chosen.**
- **Rail swings by load** (N0, `VOUT` = 5.0 V): `V_DRV` = 1.70 V at no load,
  1.94 V at 5 mA, 2.18 V at 10 mA. At the stacked corner (2.97 V, `VOUT`
  5.1675 V with half the ripple) 10 mA needs 2.84 V, 79 mV under the pass
  device's limit of 2.92 V.

The skip gate is kept beside the rail: at no load the clock stops and the
switching losses stop with it, which a continuously regulated rail alone
would not do.

### D5 — Start-up and shutdown sequence

| State | `EN` | Clock | Bottom plates | Output switches | Flying-node pull-downs | Pre-charge | Divider | `V_DRV` |
|---|---|---|---|---|---|---|---|---|
| off | low | stopped | both low | **off** | on | off | off | 0 |
| 1 pre-charge | high | stopped | both low | on once `VOUT` > 1.2 V | off | gate ramped on | off | 0 |
| 1′ kick (restart into `VOUT` ≥ `VIN` + 0.8 V) | high | a few edges | one then the other, at 1.3 V | off | off | off | off | 1.3 V |
| 2 soft start | high | running | switching | clocked | off | off | on | ramps up with `D` ≤ 0.75 V |
| 3 regulate | high | gated | switching | clocked | off | off | on | regulated |

- **Pre-charge** (about 2 µs) ramps the pre-charge PMOS gate down over about
  1 µs and raises `VOUT` to within 0.1 V of `VIN`. Once `VOUT` passes about
  1.2 V the output switches (gates at 0 V) turn on and carry `VOUT` to both
  flying nodes, so each flying capacitor charges to `VIN` with its bottom
  plate low. The ramp bounds the input current at the capacitance times the
  slew: 2.1 nF (1.0 nF flying, 1.1 nF output with the test load) over 3.3 V
  in 2 µs is 3.5 mA, against ST.2's 50 mA. The device is 1000 µm at 6.77
  kΩ·µm (Appendix B, `VSG` = `VIN`): 6.8 Ω, so a 10 mA load costs 70 mV at
  the end. **First-edge condition:** `VOUT` ≥ `VIN` − 0.1 V, so `e_0` ≤ 0.1 V
  at `V_DRV` = 0 and D3's rule 3 holds with 0.65 V to spare for the ramp.
  Reachable by construction, unlike the first draft's `V_DRV` ≤ 0.5 V − `V_th`.
- **Soft start** ramps `V_DRV` over 20 µs with `D` = `VIN` + `V_DRV` − `VOUT`
  ≤ 0.75 V throughout (and ≤ 0.5 V for an unloaded start, so the packet is
  at most 234 pC, 0.21 V on 1.1 nF), so rule 3 holds from the first edge and
  the inrush is bounded by the ramp, not by a resistance. `VOUT` follows;
  `t_start` ≈ 22–25 µs against the 50 µs row.
- **Restart into a charged output** (`VOUT` pre-biased at 5.0 V) has no
  pre-charge: the flying nodes were pulled to ground in the off state and the
  output switches stay off, so nothing charges them from `VOUT`. A kick
  sequence charges them from `VIN` instead. With the output switches off,
  bottom plates alternately pulsed to 1.3 V raise one node, whose gate
  turns the other input switch on, and each pulse ratchets the nodes up by
  about 0.4–0.5 V until both reach `VIN`. Here `D` = 3.3 + 1.3 − 5.0 < 0, so
  rule 3 holds. A `VOUT` between `VIN` − 0.1 V and `VIN` + 0.8 V is outside
  both paths: the sequencer runs the off-state discharge, then the fresh
  start. The ratchet is argued, not simulated.
- **Shutdown** stops the clock, drives both bottom plates low, turns both
  output switches **off**, switches both pull-downs on, and gates the
  pre-charge off (gate to its well). With only the on-die 100 pF a
  discharge one-shot, an NMOS of about 10 kΩ gated for 8 µs, brings `VOUT`
  below 0.5 V in 2.3 time constants, 2.3 µs against SD.2's 10 µs, so
  the pull-downs win the race against the decaying `VOUT`: the flying nodes
  (τ ≈ 25 ns at 50 Ω and 500 pF) reach ground well before `VOUT`
  (τ = 1 µs), so no drain-well junction is forward-biased. With an external
  hold-up at 5 V there is no DC path once the pulse ends: a static probe of
  the core in this state draws 1.3 nA from the hold-up at `VIN` = 0 V and
  1.0 nA at 3.3 V (Appendix B). The one-shot's 0.5 mA lasts 8 µs and sits
  outside SD.2's measurement window. With `VIN` = 0 V nothing can run the
  one-shot, so the discharge time is graded only with `VIN` present.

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
   `V_SET,max` − `V_rip`/2 − `V_pass` = 5.94 − 5.1375 − 0.030 − 0.050 =
   0.7225 V, so `R_out` ≤ 72.2 Ω at 10 mA. `V_SET,max` is the set point's
   upper edge (specification §5) and `V_pass` the rail pass device's drop.
4. *Efficiency* (EFF.1): η = `VOUT` · `I` / (2 · `VIN` · `I` + `P_fixed`),
   with `P_fixed` the losses beyond the charge cost, **each referred to the
   supply that feeds it, at the rail voltage and activity of the load
   point**. Charge drawn through the driver rail at `V_DRV` is drawn from
   `VIN` through the pass device, so a load that takes charge `Q` per clock
   period from the rail costs `VIN` · `Q` · `f_clk`, not `V_DRV` · `Q` ·
   `f_clk`. A load drawn from `VOUT` costs 2 · `VIN` / `VOUT` times its power
   at the input. Gate charge: P_g = Σ c_g · W · ΔV_g² · `f_clk`, c_g from §3.3
   of the specification; the cross-coupled input gates swing `V_DRV`, the
   output gates `VOUT`. The pump is not gated at 5 and 10 mA: it runs every
   cycle at `V_DRV` = `VOUT` − `VIN` + `I` · `R_out`.
5. *Parasitic loss* (D7). Each bottom plate and flying node swings by
   `V_DRV` once per clock period, and the charge for that swing comes from the
   rail: P_par = `VIN` · (α_bp + α_fn) · `C_fly` · `V_DRV` · `f_clk`.
6. *Packet* (A.3): Q = `C_stage` · `D` · (1 − exp(−T / (2·`R_d`·`C_stage`))),
   with `D` = `I` · `R_out` in continuous operation.
7. *Ripple* (OUT.3): `V_pp` ≈ `V_HYS` + Q / `C_OUT,ext`.
8. *Junction forward bias* (SOA.2, D3): `V_sd` = `e_0` · `R_P` / `R_d` ≤
   0.3 V, with `e_0` = `D` · (1 − y) / (1 − x·y) the flying node's excess at
   the start of a transfer (A.1) and `I_pk` = `e_0` / `R_d` the peak current.
9. *Area* (AREA.1): A_MiM = (`C_fly` + `C_OUT`) / 2 fF·µm⁻².

**How the rows constrain the choices.** Headroom (equation 3) sets the
product `f_clk` · `C_fly` at the binding corner. Ripple sets the hysteresis
and, through equation 6, the packet. Efficiency caps `P_fixed` at 8.7 mW
at 5 mA for the row and 3.8 mW for the stretch — and every term of
`P_fixed` but the quiescent current scales with `f_clk`, so capacitance buys
frequency buys efficiency, until the area row stops it. SOA.2 sets a floor
on W_P for the peak current rule 2 allows. The parasitic ratio α enters
`P_fixed` directly, and `V_DRV` rises with the load, so the loss at 10 mA is
higher than at 5 mA even though the efficiency is better.

**Worked point.** `C_stage` = 500 pF (`C_fly` = 1.0 nF, 0.50 mm² of MiM),
`f_clk` = 24 MHz, input switches W = 1500 µm each, output switches W = 1000 µm
each, driver legs `R_drv` = 10 Ω. Resistances come from Appendix B at N0: the
input switches at ρ = 9.59 kΩ·µm (6.39 Ω; source at `VIN` = 3.3 V, `VGS` =
1.7 V) and the output switches at ρ = 5.05 kΩ·µm (5.05 Ω; full `VOUT` drive).
The stacked corner (2.97 V, MiM −11 %, clock −20 %, `R_drv` × 1.3, output
switches × 1.44) uses ρ_N = 7.6 kΩ·µm, which is the earlier screen's 5.00
kΩ·µm worst case at 2.97 V times 1.52, the body-effect ratio at N0 and 2.97 V
(5.17 / 3.40): an estimate, not re-screened. Full numbers are in Appendix C;
the outcome:

| Row | Requires | Worked point | Margin |
|---|---|---|---|
| OUT.1, OUT.2 dropout | `R_out` ≤ 72.2 Ω at 10 mA (equation 3) | 48.0 Ω at N0; 64.4 Ω stacked | 78 mV at the stacked corner |
| Same dropout bound as a clock floor | ≈ 14.7 mS for `f_clk` · `C_fly` (16.5 MHz at 890 pF) | stacked clock 19.2 MHz at 890 pF: 17.1 mS | 2.7 MHz at the stacked clock; the 24 MHz nominal may fall 31 % before dropout binds there |
| OUT.2 stretch, 15 mA | `R_out` ≤ 48.2 Ω | 48.0 Ω at N0; 64.4 Ω stacked | **fails stacked**: needs `D` = 0.97 V, over the 0.7225 V budget and D3's 0.75 V cap |
| OUT.3 ripple | `V_HYS` + Q / `C_OUT,ext` ≤ 60 mV | 40 + 2.1 mV (208 pC at 10 mA on 100 nF) | 18 mV |
| EFF.1 | `P_fixed` ≤ 8.7 mW at 5 mA, 17.3 mW at 10 mA | 9.1 mW at 5 mA, 9.8 mW at 10 mA: η = 59.4 % and 66.0 % | **fails at 5 mA by 0.45 mW**; 7.5 mW to spare at 10 mA |
| EFF.1 stretch | `P_fixed` ≤ 3.8 mW at 5 mA, 7.5 mW at 10 mA | 9.1 and 9.8 mW | 5.3 mW and 2.3 mW short |
| SOA.2 drain-well | `V_sd` = `e_0` · `R_P` / `R_d` ≤ 0.3 V | 30.6 mA peak: 222 mV stacked at 10 mA; 149 mV at N0 | 78 mV (41 mV at D3's `D` cap) |
| ST.1 | ramp + settling ≤ 50 µs | 20 + ~3 µs | 27 µs |
| ST.2 inrush | 2 · `I_OUT` + `I_fixed` ≤ 50 mA | 22 mA with 10 mA loading the output | 28 mA |
| AREA.1 | MiM + circuitry ≤ 0.65 mm² | 0.55 mm² of MiM + an estimated 0.05–0.10 mm² | 0 to 0.05 mm² |
| AREA.1 stretch | ≤ 0.45 mm² | 0.55 mm² of MiM alone | **not met**: the MiM alone exceeds the stretch |

The clock floor solves equation 2 with `R_out` = 72.2 Ω from equation 3,
`C_stage` = 445 pF, `R_d` = 20.3 Ω and `R_c` = 18.1 Ω. At 16.5 MHz the
result is 72.2 Ω, against 64.4 Ω at the stacked 19.2 MHz. A smaller
capacitance does not fit: 800 pF at 24 MHz needs 0.77 V of drop at the
stacked corner, over the budget.

**The worked point does not close the 5 mA efficiency row.** Referring every
load to its supply (equation 4) puts `P_fixed` at 9.1 mW against the 8.7 mW
the row allows. The earlier draft charged the bottom-plate and flying-node
parasitics at `V_DRV`² and so understated them by `V_DRV` / `VIN`; it
reported 61.6 %. This revision does not tune the allowances to recover the
row. The levers below say what closes it, and the reviews decide whether to
adopt one, move the row, or strike the row at 5 mA.

**Levers, in order of what they buy.** η at 5 mA / 10 mA, each lever alone
from the worked point (59.4 % / 66.0 %), N0, by equation 4:

| Lever | Change from the worked point | Effect |
|---|---|---|
| α_bp | 2 % → 0.6 % (plates over bare field) | η = 62.6 % / 68.2 %: −2.15 mW at 5 mA. Needs the layout to achieve the library's floor (D7) |
| Output-switch gate swing | 5 V → 2.5 V, W 1000 → 1800 µm at an estimated 9 kΩ·µm | η = 61.3 % / 67.2 %: −1.36 mW. Needs a regulated low level in the level shifter, and the on-state gate-drain voltage falls to 2.5 V + `V_sd` |
| Controller quiescent current | 0.2 → 0.1 mA | η = 59.8 % / 66.3 %: −0.33 mW |
| The three together | | η = 65.3 % / 69.8 %, `P_fixed` 5.3 mW / 5.7 mW. Closes the row at both loads and the 68 % stretch at 10 mA; the 5 mA stretch (3.8 mW) stays 1.5 mW short |
| `C_fly` down | 800 pF at 30 MHz (same `C_fly` · `f_clk`, same dropout) | η = 58.0 % / 65.1 %: gate losses rise 25 %. Saves 0.10 mm² of MiM |
| α_bp at the harness's provisional 5 % | with α_fn = 1 % | η = 53.5 % / 61.8 %: the 5 mA row fails by 5.1 mW |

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
  draws C_par · `V_DRV` · `f_clk` from the rail, which costs `VIN` ·
  C_par · `V_DRV` · `f_clk` at the input, whichever way the capacitor is
  drawn. Nothing is gained by choosing.
- **Budget.** Pre-layout: α_bp ≤ 0.02 and α_fn ≤ 0.01, together P_par ≤
  4.6 mW at N0, 5 mA, at the worked point (3.3 V × 0.03 × 1.0 nF × 1.94 V ×
  24 MHz; 5.2 mW at 10 mA, where `V_DRV` is 2.18 V). The library's
  metal-3-to-field value (0.0126 fF/µm²) puts the floor at 0.6 % for a plate
  over bare field; metal beneath the plate raises it. At the harness's
  provisional α_bp = 0.05 and α_fn = 0.01, the two parasitics cost 9.2 mW
  together and efficiency falls to 53.5 % at 5 mA. Issue #3's pre-layout
  decks use both budgets.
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
| N1, N2 | input switches, gate = opposite flying node | `VOUT` + `V_sd` − `VIN`: 1.9 V, 2.3 V at the lowest line | ≈ the same, 1.9 V | ≈ `VOUT` + `V_sd` − `VIN`: 1.9 V, 2.3 V at the lowest line | `vbd_forward`: drain below ground at start, off state and kick |
| P1, P2 | output switches, gate = level-shifted clock | `VOUT` ≤ 5.20 V | `VOUT` + `V_sd`: 5.35 V at N0 and 5.42 V stacked for 10 mA | ≈ `VOUT` − `VIN`: 2.2 V at the lowest line | `vgd` (SOA.1) and `vbd_forward` (SOA.2) |
| driver NMOS | bottom-plate pull-down | `VIN` ≤ 3.63 V | `VIN` ≤ 3.63 V | `V_DRV` ≤ 2.97 V | none close |
| driver PMOS | bottom-plate pull-up on `V_DRV` | `V_DRV` | `VIN` ≤ 3.63 V | `V_DRV` | none close |
| level-shifter PMOS | output gates, source at `VOUT` | `VOUT` | `VOUT` | `VOUT` | SOA.5 |
| level-shifter NMOS | output gates, drain near `VOUT` | `VIN` | ≈ `VIN` | `VOUT` | SOA.5 |
| pre-charge PMOS and its two well-selector PMOS | `VIN` → `VOUT` at start; well at max(`VIN`, `VOUT`) | `VIN`; with a 5 V hold-up and `VIN` = 0 V, 5.0 V | ≤ `VOUT` − `VIN` | ≈ `VOUT` − `VIN` | `vgs` in the hold-up state: 5.0 V against 5.5 V |
| flying-node pull-downs, discharge one-shot | off state | `VIN` | `VOUT` (5.0 V in hold-up) | `VOUT` | `vgd`, `vds` in the hold-up state |
| rail pass PMOS | `VIN` → `V_DRV` | ≤ 2.3 V | ≤ 2.3 V | ≤ 2.3 V | none close |
| controller | comparators, oscillator, buffers on `VIN` | ≤ `VIN` | ≤ `VIN` | ≤ `VIN` | none close |

**Reading the audit.**

- A forward bias is the junction's anode-minus-cathode voltage, so a
  reverse-biased junction reads negative; the bound is on the positive peak.
- The NMOS body junction does conduct forward (Appendix B): 0.5 nA at 0.3 V,
  0.62 µA at 0.5 V and 0.44 mA at 0.7 V per 100 µm of width at N0. The first
  draft's "no modeled forward conduction" came from a stimulus that biased
  it in reverse. The audit bounds the voltage and reports the current; the
  0.3 V bound sits three decades below the 0.5 V conduction.
- **Near-limit re-run.** Any metric within 50 mV of its bound at the
  testbench's maximum timestep is re-run at half that step; the re-run value
  is the recorded one.
- Issue #3 checks the SOA.5 peak `VOUT` limit of 5.20 V alongside the
  terminal metrics in every transient. With an output switch on (gate at
  0 V), its gate-drain magnitude is `VOUT` + `V_sd`. At 5.20 V and the
  worked 10 mA rise of 222 mV (stacked) this is 5.422 V, leaving 78 mV to
  SOA.1; at D3's `D` cap the rise is 259 mV, 5.459 V and 41 mV, which is
  inside the 50 mV re-run band. A measured gate-drain peak of 5.45 V
  reaches the band.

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
- **Clocked input switches** — a full-`VIN` gate drive (`VGS` = `VIN`)
  cuts their resistance from 9.59 to 2.62 kΩ·µm at N0 and tames the
  3.63 V corner (2.44 against 139 kΩ·µm), but it needs a gate level of
  2 · `VIN` = 6.6 V, above anything this block makes, and dead time against
  the boost edge. Left to issue #3, which should weigh it against the
  cross-coupled switches' weak high-line drive (D2).
- **An NMOS pre-charge** — stops a body-affected threshold below `VIN`;
  the first transfer then breaks `V_sd` (D3, rule 4).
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
    floor of about 16.5 MHz at the stacked corner (specification §7, item 3);
  - **the 5 mA efficiency row, which the worked point misses by 0.45 mW**
    (59.4 %), and the lever that closes it (D6);
  - the 15 mA stretch, which the stacked corner cannot reach (D6);
  - the input switches' drive at 3.63 V (D2) and the 3.63 V corner's sizing;
  - the restart kick sequence and the pre-bias band it leaves undefined (D5);
  - the level shifter's drive scheme, full swing or regulated;
  - the comparator's offset at a 1.2 V common mode on 5 V devices;
  - the pre-charge device's size against a loaded start;
  - the extracted parasitic ratios, unknown until layout.
- **Costs.** Driving the output-switch gates costs about 2.4 mW at the
  input. The design adds nine devices and a bias to the bare cross-coupled core
  (a pre-charge PMOS with two well-selector PMOS, two flying-node
  pull-downs, a discharge one-shot device, the rail pass device, and two
  level shifters). Every phase edge needs break-before-make
  timing, and the driver rail needs its own sequencing.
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
bound; at the worked point it reads 73 Ω where the exact value is 48 Ω.
Sizing uses the exact form.

The flying node's excess over `VOUT` at the start of a delivery, `e_0`, follows
from the same two segments. The charge-phase recovery gives `D` − `e_0` =
y · (`D` − x · `e_0`), so `e_0` = `D` · (1 − y) / (1 − x·y) with
`D` = 2·`VIN` − `VOUT` for a rail at `VIN`, or `VIN` + `V_DRV` − `VOUT`
for a regulated one. The peak current is `e_0` / `R_d`, and the drain-well
rise is `e_0` · `R_P` / `R_d`. At the worked point and 10 mA, `D` = 0.48 V
gives `e_0` = 0.445 V at N0 (29.5 mA, 149 mV), and the stacked 0.644 V gives
0.620 V (30.6 mA, 222 mV).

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

From a fully charged flying capacitor with its boosted voltage initially `D`
above the held output, one half-cycle moves Q = `C_stage` · `D` · (1 − x) into
`VOUT`. With the driver rail at `VIN` and no rail regulation, `D` is the whole
excess 2·`VIN` − `VOUT` = 1.6 V at N0. With x = 0.063, the packet is
500 pF × 1.6 V × 0.937 ≈ 750 pC, or 0.68 V on 1.1 nF total at start-up.
The initial current is 1.6 V / 15.05 Ω ≈ 106 mA, and the drain-well rise
106 mA × 5.05 Ω = 0.54 V. With the rail regulated, `D` is what the load
needs: 94 pC at 0.2 V, and `I` · T / 2 = 208 pC per half-cycle at 10 mA
(`D` = 0.48 V at N0), 2.1 mV on 100 nF.

### A.4 What the market review should compare

For each benchmark part: regulated output voltage and tolerance, input
range, maximum load current, whether the flying capacitors are external,
efficiency at its best point and at a tenth of full load, quiescent and
shutdown currents, start-up time and inrush, and package area. This block's
differences to account for: an order of magnitude or more less current, no
external flying capacitors, a 75.8 % ceiling, and an open PDK.

## Appendix B — Device screens and probes (not evidence)

### B.1 The 45-point screen, as recorded

Two of its rows are superseded (B.2): the NMOS resistances, whose stimulus
grounded the source although the input switches' source is at `VIN` and their
body at ground, and the NMOS body-junction row, whose stimulus drove the body
negative, the reverse direction. The rows are kept below, marked, because a
result is superseded by a later record that says why, not by deletion.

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
| ~~ρ NMOS, `VGS` = `VOUT` − `VIN`, source grounded (kΩ·µm)~~ superseded, B.2 | 4.35 | 2.48 (`sf`, −40 °C, 2.97 V) | 9.96 (`fs`, 125 °C, 3.63 V) |
| ~~ρ NMOS, `VGS` = `VIN`, source grounded (kΩ·µm)~~ superseded, B.2 | 2.19 | 1.61 (`sf`, −40 °C, 3.63 V) | 3.36 (`fs`, 125 °C, 2.97 V) |
| ρ PMOS, `VSG` = `VOUT` − `VIN`, well at `VOUT` (kΩ·µm) | 16.2 | 9.15 (`fs`, −40 °C, 2.97 V) | 51.5 (`sf`, −40 °C, 3.63 V) |
| ρ PMOS, `VSG` = `VIN`, well at `VIN` (kΩ·µm) | 6.77 | 4.89 (`ff`, −40 °C, 3.63 V) | 9.79 (`ss`, 125 °C, 2.97 V) |
| `I_D` NMOS at `VGS` = 0.80 V, W = 100 µm | 19 µA | 0.17 µA (`fs`, −40 °C, 2.97 V) | 176 µA (`sf`, 125 °C, 3.63 V) |
| `I_D` PMOS at `VSG` = 0.85 V, W = 100 µm | 1.4 µA | 2.3 nA (`sf`, −40 °C, 2.97 V) | 48 µA (`fs`, 125 °C, 3.63 V) |
| ~~NMOS body junction at 0.3 / 0.5 / 0.7 V "forward", per junction~~ superseded, B.2: measured at −0.3 / −0.5 / −0.7 V, the reverse direction | 0.31 / 0.51 / 0.71 pA | same at all 45 points | same at all 45 points |
| PMOS drain-well junction at 0.3 V (per 100 µm) | 51 pA | 50 pA | 3.7 nA (`fs`, 125 °C, 3.63 V) |
| at 0.5 V | 14 nA | 2.5 nA (`sf`, 125 °C, 2.97 V) | 0.85 µA (`fs`, −40 °C, 3.63 V) |
| at 0.7 V | 4.2 µA | 70 nA (`sf`, 125 °C, 2.97 V) | 0.60 mA (`tt`, −40 °C, 3.63 V) |

At `VIN` = 2.97 V the largest source-grounded NMOS resistance is 5.00 kΩ·µm
(`fs`, 125 °C; superseded as above, and the basis of D6's stacked estimate),
the largest cross-coupled PMOS 15.2 kΩ·µm (`sf`, 125 °C);
the two slowest devices are in different sections there, and `ss` (4.88 and
15.1 kΩ·µm) has the largest sum.

A companion `ngspice -b` run at N0 only (deck sha256 `6318caf3…`) sweeps
the gate of each device: by transconductance extrapolation the threshold is
0.855 V (NMOS) and 0.988 V (PMOS, well at its source); by a 1 MHz
small-signal current at a 1.7 V drive the gate capacitance is 168.8 fF and
154.2 fF for W = 100 µm. Neither was run at another corner.

### B.2 Corrections at N0 (single corner)

A single `ngspice -b` run, ngspice-47, `tt`, 27 °C, the pinned library
(file sha256 `48de7c67…`), W = 100 µm, L = 0.5 µm, `VDS` = 50 mV, deck sha256
`8eae344e…` (`op`; one device per row). It is a probe at one corner, not a
re-screen; the 45-point ranges of the superseded rows are withdrawn and
their replacement is issue #3's. The deck's NMOS input switch has its source
at `VIN`, its body at 0 V and its gate at source + `VGS`, in the form

```spice
vs2 s2 0 3.30
vd2 d2 s2 0.05
bg2 g2 0 v = 'v(s2) + 5.0 - 3.30'
xn2 d2 g2 s2 0 sky130_fd_pr__nfet_g5v0d10v5 w=100 l=0.5
```

and its body junction has the p-body **above** its source and drain by the
stated voltage. Results:

| Quantity | 2.97 V | 3.30 V (N0) | 3.63 V |
|---|---|---|---|
| ρ NMOS, source at `VIN`, `VGS` = `VOUT` − `VIN` (kΩ·µm) | 5.17 | 9.59 | 139 |
| ρ NMOS, source at `VIN`, `VGS` = `VIN` (kΩ·µm) | 2.87 | 2.62 | 2.44 |
| ρ NMOS, source grounded, `VGS` = 2.03 V (the superseded stimulus) | 3.40 | | |
| ρ PMOS, source = well = `VOUT` = 5.0 V, gate 0 V (kΩ·µm) | | 5.05 | |

Source-at-`VIN` resistance against overdrive at `VIN` = 3.63 V (a separate
N0 run): 139 kΩ·µm at `VGS` = 1.37 V, 8.2 at 1.8 V, 4.7 at 2.2 V, 3.5 at
2.6 V. The body effect is the whole change: at 3.30 V the source-grounded
value at `VGS` = 1.7 V is the 4.35 kΩ·µm of the first screen, and the
source-at-`VIN` value is 9.59.

| NMOS body junction, p-body above source and drain, per junction | 0.3 V | 0.5 V | 0.7 V | −0.7 V |
|---|---|---|---|---|
| current at N0 | 0.47 nA | 0.62 µA | 444 µA | 0.71 pA |

The −0.7 V column is the first screen's number: it was the reverse leakage.
The forward junction conducts, and D8's audit therefore reads its current.

### B.3 Off-state probes (static, N0)

The core in the D5 off state: input switches 1500 µm, output switches
1000 µm, 500 pF flying capacitors with bottom plates at 0 V, output switches'
gates at `VOUT`, flying nodes through 50 µm pull-down NMOS, the pre-charge
PMOS (1000 µm) and two well-selector PMOS (10 µm), `VOUT` held at 5.0 V by an
ideal source, `op`. Deck sha256 `894a3476…` (`VIN` = 0 V, pull-down gates at
0 V) and `ebdb6810…` (`VIN` = 3.3 V, pull-down gates at 3.3 V).

| `VIN` | Current from the 5.0 V hold-up | Flying nodes |
|---|---|---|
| 0 V | 1.3 nA | 65 mV, floating |
| 3.3 V | 1.0 nA | ≈ 0 V |

A reviewer's simulation of the first draft's state (output switches on,
`VIN` = 0 V) drew 0.617 A. This is a static state: no transient of
shutdown, discharge or restart has been run.

Known optimism: ideal rails, no Miller coupling from the driven terminal, no
parasitics, one geometry, 50 mV `VDS`. The screens are inputs to sizing, not
results: issue #3's simulations supersede every number here.

## Appendix C — Worked sizing example

Design point: `C_stage` = 500 pF, N = 2, `f_clk` = 24 MHz, `R_drv` = 10 Ω,
W_N = 1500 µm at ρ_N = 9.59 kΩ·µm (6.39 Ω, N0: source at `VIN`, `VGS` =
1.7 V), W_P = 1000 µm at ρ_P = 5.05 kΩ·µm (5.05 Ω, measured at a full
`VOUT` drive), hysteresis 40 mV. `V_DRV` follows the load (D4): 1.94 V at
5 mA and 2.18 V at 10 mA, N0. The stacked column is 2.97 V, MiM −11 %, clock
−20 %, `R_drv` × 1.3, ρ_P × 1.44, and ρ_N = 7.6 kΩ·µm (D6).

| Quantity | N0 | Stacked worst case |
|---|---|---|
| `R_d` = `R_drv` + `R_P`; `R_c` = `R_drv` + `R_N` | 15.05 Ω; 16.39 Ω | 20.27 Ω (13 Ω + 7.27 Ω); 18.07 Ω (13 Ω + 5.07 Ω) |
| τ_d = `R_d`·`C_stage`; τ_c | 7.5 ns; 8.2 ns | 9.0 ns; 8.0 ns at `C_stage` −11 % |
| `f_clk`, `C_stage` | 24 MHz, 500 pF | 19.2 MHz, 445 pF |
| x; y | 0.063; 0.079 | 0.056; 0.039 |
| capacitive floor 1 / (`f_clk` · `C_fly`) | 41.7 Ω | 58.5 Ω |
| **`R_out`**, exact | **48.0 Ω** | **64.4 Ω** |
| `D` = `I` · `R_out` at 10 mA | 0.48 V | 0.644 V |
| `e_0`; peak current; `V_sd` at 10 mA | 0.445 V; 29.5 mA; 149 mV | 0.620 V; 30.6 mA; 222 mV |
| `V_DRV` at 10 mA | 2.18 V (`VOUT` 5.0 V) | 2.84 V (`VOUT` 5.1675 V), against the pass limit 2.92 V |
| Available open-loop output, less `V_pass` and half ripple | 6.04 V at 3.3 V | 5.216 V at 2.97 V |
| margin over `V_SET,max` = 5.1375 V | 0.90 V | 78 mV |
| 15 mA stretch: `D`; `e_0`; `V_sd` | 0.72 V; 0.667 V; 224 mV | 0.965 V; 0.930 V; 333 mV: over the budget and over 0.3 V |

The N0 loss budget refers each term to the supply that feeds it, at the rail
voltage of its load point. The pump runs every cycle at both loads, 24 MHz;
the rail charge per cycle is `C_fly` · 3 % · `V_DRV` for the parasitics and
`C_g,in` · `V_DRV` for the input gates, drawn from `VIN`.

| Term | 5 mA | 10 mA | Note |
|---|---|---|---|
| output-switch gate charge | 1.85 mW from `VOUT` → 2.44 mW | 2.44 mW | 2 × 1000 µm × 1.54 fF/µm × 5.0² × 24 MHz, × 2 · `VIN` / `VOUT` |
| input-switch gate charge | 0.78 mW | 0.88 mW | 3.3 V × 2 × 1500 µm × 1.69 fF/µm × `V_DRV` × 24 MHz |
| driver and level-shifter gates | 0.62 mW | 0.62 mW | estimated allowance: 0.78 mW at 30 MHz, scaled with `f_clk` |
| bottom-plate parasitic | 3.07 mW | 3.45 mW | 3.3 V × 0.02 × 1.0 nF × `V_DRV` × 24 MHz |
| flying-node parasitic | 1.54 mW | 1.73 mW | 3.3 V × 0.01 × 1.0 nF × `V_DRV` × 24 MHz |
| controller quiescent current | 0.66 mW | 0.66 mW | 0.2 mA × 3.3 V |
| **`P_fixed`** | **9.11 mW** | **9.78 mW** | allows 8.67 mW and 17.33 mW |
| charge cost 2 · `VIN` · `I` | 33.0 mW | 66.0 mW | |
| η = `VOUT` · `I` / `P_IN` | **59.4 %** | **66.0 %** | ceiling 75.8 % |

The 5 mA row misses by 0.45 mW (0.6 points). The earlier draft's 61.6 %
used `V_DRV`² for the parasitics, a flat 1.70 V, and a 0.39 mW input-gate
term; each of the three was corrected here. The model is analytical and is
reproducible from the table; it is not a simulation.

Areas: `C_fly` 0.50 mm², `C_OUT` 0.05 mm², MiM total 0.55 mm²; the
switches, drivers, wells and controller are estimated below 0.10 mm² and sit
under the MiM where the stack allows, so AREA.1 has 0–0.05 mm² of margin.
Junction: the output-switch drain-well forward bias is 149 mV at N0 and
222 mV at the worst corner for 10 mA.

Every figure in this appendix is an analytical estimate. None is a
simulation of the block.
