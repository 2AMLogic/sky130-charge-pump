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

The worked example budgets the output-gate current, reserves time for the
phase handover and checks both sides of each boost edge. Appendix B gives
the device and single-edge stimuli. Appendix C gives the charge, headroom
and power budgets.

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
| A | `V_DRV` | 0 | `VOUT` + `V_sd`: delivers | → `VIN`: charges | off | on (`V_GS` = `n1` − `VIN`) | **on** | off |
| B | 0 | `V_DRV` | → `VIN`: charges | `VOUT` + `V_sd`: delivers | on | off | off | **on** |

N1, N2 are `nfet_g5v0d10v5`, source at `VIN`, drain at the flying node,
body at the substrate, **gates cross-coupled** to the opposite flying node.
P1, P2 are `pfet_g5v0d10v5`, source at `VOUT`, drain at the flying node,
body at `VOUT`, **gates clocked**: each is on only while its own capacitor
is boosted, driven by a `VOUT`-referenced level shifter (0 V on, `VOUT`
off). At each handover:

1. Stop the outgoing pull-up from sourcing current and hold its bottom
   plate at the attained voltage. Keep its output switch on until the
   drain is within 50 mV of the well, then turn that switch off with the
   plate still held. Lower the plate so the cross-coupled input switch on
   the incoming flying node releases. Interlock the two output gates.
2. With the incoming output switch off, sample its flying node and lift
   its bottom plate toward equality with `VOUT`. Limit this first increment
   to the sampled gap plus 50 mV (a floating top plate follows by at most the
   bottom-plate increment in the capacitive model). Hold the plate. Sense
   the actual drain-to-well voltage and aim for 0–50 mV at turn-on,
   including sampling and settling error. If the node is below the window,
   approach in bounded increments. Hold the plate through gate settling.
3. Once the switch reaches its specified on-resistance, complete the ramp
   through the current-limited driver (D3). Keep the switch on for the
   delivery interval. D6 budgets the time left after the handover. Apply
   the same interlock on the first transfer after a skipped pulse.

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
  3.30 V and 139 at 3.63 V (`tt`, 27 °C, Appendix B). At 3.63 V and
  `VOUT` = 5.00 V the gate is the opposite flying node: even at SOA.2's
  ceiling it reaches only 5.30 V (`VGS` = 1.67 V). The strongest legal
  drive anywhere under SOA.5 is 5.50 V (`VGS` = 1.87 V). B.2 gives probes
  at reachable biases and D6 shows why OUT.2 at high line is open.
- **What it costs.** The output gates swing the whole `VOUT`: 1.85 mW of
  gate charge drawn from `VOUT` at the worked point, 2.44 mW referred to
  the input (equation 4). D6 compares the savings at reduced swing with
  those available from the bottom-plate layout.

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
(≤ 0.3 V) applies even while a switch is off. The proposed limits below
are design requirements for the sequencer and drivers. D8 grades the
terminal voltages over the entire transient.

1. **Before and during gate switching**, hold the incoming plate at its
   intermediate level and hold the outgoing plate through gate release as
   described in D2. Budget +50 mV for pre-lift or residual channel drop and
   +20 mV for feedthrough, sensing error and motion of `VOUT`. A fixed
   delay after a full boost fails this test (B.4).
2. **After turn-on**, bound current into the bottom plate while completing
   the monotone ramp. With the gate fixed and `VOUT` held, the driver's
   current divides between bottom-plate parasitics and the flying capacitor.
   At a peak of the drain voltage the top parasitic takes no further current,
   so the rise is bounded by the larger of the initial rise and
   `I_lim × R_P,max`. Specify the maximum strong-drive current, including
   tolerance, as 36 mA and the effective channel resistance as ≤ 7.5 Ω over
   that current range. This gives max(0.050, 0.036 × 7.5) + 0.020 = **0.290 V**,
   a **10 mV conditional margin**. At reduced gate drive during soft start,
   reduce the limit to keep `I_lim × R_P,max` ≤ 0.270 V or hold the plate.
   The +20 mV allowance includes well motion and other coupled currents
   during delivery and release. Verify this allowance, the limiter and
   large-signal resistance with the actual drivers and extracted parasitics.
3. **Rail cap.** Limit `D` = `VIN` + `V_DRV` − `VOUT` to 0.75 V, including
   start-up and restart. This bounds available charge. In the continuous
   RC model the conducting channel sees `e_0 × R_P / R_d` (equation 8).
   At 10 mA external load that gives 162 mV nominal and 237 mV stacked.
   The preceding interval with an open channel is governed by rule 1.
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
- **Pulse skipping at a full `VIN` drive.** With a fully recharged
  capacitor and a full T/2 delivery interval, one pulse delivers
  C_stage · (2·`VIN` − `VOUT`) · (1 − x) ≈ 750 pC at N0.
  The resulting 0.68 V step on 1.1 nF (including 100 pF on-die) exceeds
  the entire start-up accuracy band. The first transfer has `e_0` = 1.6 V
  across a 15 Ω path: 106 mA, and a `V_sd` of 0.54 V against rule 2's 0.3 V.
  Rejected on its own.
- **A regulated driver rail.** A linear pass element holds the bottom-plate
  drivers' supply at `V_DRV` = `V̄OUT` − `VIN` + `D`, where the loop sets
  `D` to what the load needs. In continuous operation `D` = `I_del × R_out`,
  where `I_del` includes every load supplied by `VOUT` (D6). A hysteretic
  comparator (40 mV at `VOUT`) gates the clock. At 10 mA external load the
  nominal pump supplies 216 pC per half-cycle, about 2.16 mV on 100 nF.
  After a long skip, use the fully recharged packet bound of A.3. The rail
  ranges from 0 to `VIN` − `V_pass`, with `V_pass` = 50 mV allowed
  (specification §5). It ramps for soft start and caps the maximum output
  regardless of packet size. The pass element dissipates
  (`VIN` − `V_DRV`) · `I_rail`, where `I_rail` is the charge drawn through the
  drivers; that is part of the same 2 · `VIN` (A.2). **Chosen.**
- **Rail swings by load** (N0, `VOUT` = 5.0 V): the zero-transfer
  rail is 1.70 V. Leakage and the divider require occasional pulses at
  no external load. Continuous operation needs 1.984 V at 5 mA and
  2.248 V at 10 mA. At the stacked corner (2.97 V, `VOUT` = 5.1675 V
  including half the ripple), 10 mA needs 2.900 V against a 2.920 V limit.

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
  at most 250 pC for a fully recharged 500 pF branch, 0.23 V on 1.1 nF).
  D2's handover and D3's reduced-current limit apply on every ramp edge.
  The timing estimate assumes the pre-charge and soft-start circuit
  can deliver the required net charge at that limit:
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

1. *Output resistance, first order*: `R_out` ≈ 1 / (`f_clk × C_fly`) +
   `R_d` + `R_c` for ideal half-phases. Use equation 2 for timing budgets.
2. *Continuous RC model* (A.1): `R_out` = (T / (2 × `C_stage`)) ×
   (1 − x·y) / ((1 − x)(1 − y)), with x = exp(−t_d / (`R_d × C_stage`)),
   y = exp(−t_c / (`R_c × C_stage`)) and T = 1 / `f_clk`.
   `R_d = R_drv + R_P`, `R_c = R_drv + R_N`. Reserve **4 ns per half-period**
   for non-overlap, pre-lift, gate settling and the final ramp. The worked
   estimate takes t_d = t_c = T/2 − 4 ns and credits zero transfer during
   that time. This assumes negligible net reverse charge and no current
   clipping in the remaining interval. Check signed charge in #3.
3. *Dropout*: `I_del × R_out` ≤ min(0.75 V, 2 × `VIN` − `V_SET,max` −
   `V_rip`/2 − `V_pass`). At low line the available drop is
   5.94 − 5.1375 − 0.030 − 0.050 = 0.7225 V.
   `I_del = I_LOAD + I_gate + I_aux`. At active-cycle rate f_a,
   `I_gate = 2 × W_P × c_g,P × ΔV_g × f_a`; it comes from the output
   pull-up. Reserve `I_aux` = 10 µA for all other output-fed circuitry,
   including the enabled divider and level-shifter bias. Check that
   allocation over PVT. Worked loaded points use f_a = `f_clk`.
4. *Efficiency*: η = `VOUT × I_LOAD` / (2 × `VIN × I_LOAD` + `P_fixed`).
   Include 2 × `VIN` × (`I_gate + I_aux`) in `P_fixed` exactly once.
   Equivalently the charge cost is 2 × `VIN × I_del` plus VIN-domain
   overhead. A capacitor taking charge Q from the linear driver rail costs
   `VIN × Q × f_a` at the input. At the output-gate pull-up it costs
   `VOUT × Q × f_a` at `VOUT` and `2 × VIN × Q × f_a` at `VIN`.
5. *Parasitics*: `P_par = VIN × (α_bp + α_fn) × C_fly × V_DRV × f_a`
   in the rail-charge model (D7).
6. *Delivered packet*: `Q_cont = C_stage × e_0 × (1 − x) = I_del / (2 × f_clk)`
   in continuous operation, with `e_0 = D × (1 − y) / (1 − x·y)`.
   A fully recharged first packet has `Q_first = C_stage × D × (1 − x)`
   for the same delivery interval (A.3).
7. *Ripple*: estimate `V_pp ≈ V_HYS + Q / C_OUT,ext`. Use the largest
   admitted packet for the mode under test and check skip bursts in transient.
8. *On-state rise*: `I_pk = e_0 / R_d`, `V_sd = I_pk × R_P` in the RC
   model. D3 gives the separate full-edge constraint for SOA.2.
9. *Area*: A_MiM = (`C_fly` + `C_OUT`) / 2 fF·µm⁻².

**How the rows constrain the choices.** Headroom (equation 3) sets the
product `f_clk` · `C_fly` at the binding corner. Ripple sets the hysteresis
and, through equation 6, the packet. Efficiency caps `P_fixed` at 8.7 mW
at 5 mA for the row and 3.8 mW for the stretch. The switching terms depend
on clock activity and rail voltage. More capacitance can buy a lower clock
frequency at the cost of area. SOA.2 sets a floor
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
| OUT.1, OUT.2 low-line dropout | `D` ≤ 0.7225 V (≤ 70.0 Ω at the stacked delivered current) | 52.8 Ω at N0, 68.1 Ω stacked | 19.8 mV stacked, conditional on the handover and output-load allocations |
| Same low-line bound as a clock floor | 18.22 MHz at 890 pF, or 16.22 mS | stacked 19.2 MHz, 17.09 mS | 0.98 MHz at the stacked clock |
| OUT.2 high line, 10 mA | `D` ≤ 0.75 V | 0.560–1.599 V for two fixed gate biases at `tt`, 27 °C (below) | unresolved with the actual cross-coupled waveform |
| OUT.2 stretch, 15 mA | same rail and edge limits | unclipped `D` = 0.812 V nominal, 1.043 V stacked | exceeds the rail cap even at N0 |
| OUT.3 ripple | ≤ 60 mVpp | 40 mV hysteresis + 2.16 mV per nominal continuous packet, 2.69 mV stacked | first packet after a skip can be larger (A.3) |
| EFF.1 at 5 / 10 mA | `P_fixed` ≤ 8.67 / 17.33 mW | 9.30 / 10.03 mW, η = 59.1 / 65.8 % | 0.63 mW short at 5 mA, 7.30 mW spare at 10 mA |
| EFF.1 stretch | `P_fixed` ≤ 3.76 / 7.53 mW | same worked point | 5.53 / 2.50 mW short |
| SOA.2, whole delivery edge | drain-to-well ≤ 0.300 V | staged edge 0.141 V in one nominal probe; D3 envelope 0.290 V | 10 mV if the D2–D3 limits hold over PVT |
| ST.1 | ramp + settling ≤ 50 µs | 20 + ~3 µs | 27 µs |
| ST.2 inrush | ≤ 50 mA over the 100 ns averaging window | about 23 mA mean at regulated 10 mA, N0 (Appendix C) | startup peak requires D5 transient with the actual ramps |
| AREA.1 | MiM + circuitry ≤ 0.65 mm² | 0.55 mm² of MiM + an estimated 0.05–0.10 mm² | 0 to 0.05 mm² |
| AREA.1 stretch | ≤ 0.45 mm² | 0.55 mm² of MiM alone | **not met**: the MiM alone exceeds the stretch |

The low-line floor solves `I_del(f) × R_out(f) = 0.7225 V` with 445 pF
per branch, `R_d` = 20.27 Ω, `R_c` = 18.07 Ω, `VOUT` = 5.1675 V and the
4 ns handover. Recompute x, y and output-gate current at each trial
frequency. The low-frequency crossing is 18.224 MHz, about 24 % below
24 MHz. Timing lost to a longer handover or clipping reduces the margin.

**High-line charge path.** At 3.63 V, `tt`, 27 °C, use the N0 geometry,
24 MHz clock and 5.00 V output. Substituting B.2's measured **fixed**
gate biases into equation 2 shows the sensitivity to the charging path:

| Opposite flying node (gate) | `VGS` | ρ_N | `R_out` | `D` at 10.380 mA delivered |
|---|---|---|---|---|
| 5.00 V | 1.37 V | 139.1 kΩ·µm | 154.1 Ω | 1.599 V |
| 5.15 V | 1.52 V | 23.22 kΩ·µm | 61.8 Ω | 0.642 V |
| 5.30 V (SOA.2 ceiling here) | 1.67 V | 11.49 kΩ·µm | 53.9 Ω | 0.560 V |

The opposite node rises and decays during the charge interval. Holding
it at the maximum overestimates conductance. With a 0.75 V cap the model
allows 72.3 Ω, or an equivalent ρ_N ≤ 37.3 kΩ·µm. For a time-dependent
linearized path, use y = exp(−∫dt / (`R_c(t) × C_stage`)) over the actual
charge aperture. Measure integrated charging current and net delivery over
both phases in #3, including lower output set points, lag through the
handover, and high-line process and temperature extremes. The low-line
margin does not establish a high-line pass.

**Efficiency levers.** N0, every cycle active. Each row recomputes the gate
load, rail voltage and VIN-referred power using equations 2–5. For the
half-swing option the 5 V pull-up charges a gate from 2.5 to 5 V and the
low rail sinks the return charge without recovery. Power at the pull-up is
`5 V × C_g × 2.5 V × f_a`. At 1800 µm per switch this draws 0.333 mA from
`VOUT` and costs **2.20 mW at VIN**, against 2.44 mW for the 1000 µm
full-swing devices. These estimates allow no extra low-rail bias beyond
the listed overhead. Any additional regulator bias reduces the saving.

| Lever | Change from the worked point | Estimated η at 5 / 10 mA |
|---|---|---|
| Baseline | 2 % bottom-plate, full swing, 0.2 mA controller | 59.1 / 65.8 % |
| Bottom plate | α_bp = 0.6 % (plates over bare field, D7) | 62.35 / 67.99 % |
| Output gates | 2.5 V swing, W_P = 1800 µm at estimated 9 kΩ·µm | 59.5 / 66.0 %, still short at 5 mA |
| Controller | 0.1 mA quiescent | 59.6 / 66.1 % |
| All three | `P_fixed` = 6.52 / 6.96 mW | 63.3 / 68.5 %, short of the 5 mA stretch |
| Smaller flying capacitors | 800 pF total at 30 MHz, same 4 ns handover | 57.7 / 64.9 %, saves 0.10 mm² of MiM |
| Harness bottom-plate value | α_bp = 5 %, α_fn = 1 % | 53.2 / 61.4 % |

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
  4.72 mW at N0, 5 mA, at the worked point (3.3 V × 0.03 × 1.0 nF ×
  1.984 V × 24 MHz; 5.34 mW at 10 mA and 2.248 V). The library's
  metal-3-to-field value (0.0126 fF/µm²) puts the floor at 0.6 % for a plate
  over bare field; metal beneath the plate raises it. At the harness's
  provisional α_bp = 0.05 and α_fn = 0.01, the two parasitics cost 9.43 mW
  together and efficiency falls to 53.2 % at 5 mA. Issue #3's pre-layout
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
| P1, P2 | output switches, gate = level-shifted clock | `VOUT` ≤ 5.20 V | `VOUT` + `V_sd`: 5.16 V at N0 and 5.40 V stacked for the continuous 10 mA on-state estimate | ≈ `VOUT` − `VIN`: 2.2 V at the lowest line | `vgd` (SOA.1) and `vbd_forward` (SOA.2) |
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
  conditional 0.290 V whole-edge envelope the terminal can reach 5.490 V,
  only 10 mV below SOA.1. Re-run both this metric and the drain-well metric
  in the near-limit band. Record extrema during pre-lift, turn-on, boost,
  gate release and plate fall, including the first edge after a skip or
  restart. Compare with the deliberately delayed gate in B.4.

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
- **Pure pulse skipping** — the fully recharged, full-swing first pulse
  gives 106 mA and a 0.68 V step on the start-up load (D4, A.3).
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

- **Ratification remains in issue #1.** This PR delivers the proposed
  documents. Issue #3 depends on a merged ratifying PR, with the independent
  EE and market reviews and operator ratification on its final head.
- **Fixes in the harness** (issue #3): the checker's `junction_forward_v`
  becomes this record's 0.3 V and `mim_plate_v` 5.5 V; the decks' `cp_ratio`
  becomes 0.02 with a flying-node capacitance beside it.
- **Hands to design unresolved:**
  - the oscillator's low-end frequency and skip-loop timing, with a dropout
    floor of about 18.22 MHz at the stacked corner (specification §7, item 3);
  - the 5 mA efficiency shortfall of 0.63 mW (59.1 %) and D6's layout lever;
  - the 15 mA stretch, which exceeds the rail cap even at N0;
  - the input switches' high-line charging conductance, the 4 ns handover
    and the current-limiter and well-tracking allowances (D2, D3, D6);
  - the restart kick sequence and the pre-bias band it leaves undefined (D5);
  - the level shifter's drive scheme, full swing or regulated;
  - the comparator's offset at a 1.2 V common mode on 5 V devices;
  - the pre-charge device's size against a loaded start;
  - the extracted parasitic ratios, unknown until layout.
- **Costs.** Driving the output-switch gates costs about 2.4 mW at the
  input. The area and power allowances must also accommodate the level
  shifters, pre-charge and well selectors, discharge and pull-downs,
  rail pass device, plate sensing, hold function and current limiter.
  Both plate-lift steps are budgeted from the same regulated rail.
  Verify the handover time and control overhead in the schematic.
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
resistance. In delivery the capacitor voltage approaches `VOUT − V_DRV`
through `R_d`; in recharge it approaches `VIN` through `R_c`. The
exponential residuals are x and y from D6 equation 2. In the two-interval
model the capacitor holds its charge through each handover. Let `e_0` be
the initial excess referred to the held output for an ideal step to the
final driver level. It is an equivalent capacitor state, **not** a measured
drain overshoot. Of the demand `D = VIN + V_DRV − VOUT`, incomplete recharge
leaves `D − e_0 = y × (D − x × e_0)`. Thus `e_0 = D × (1 − y)/(1 − x·y)`.

In steady operation `Q_cont = C_stage × e_0 × (1 − x) = I_del × T/2`.
Solving for `D / I_del` gives equation 2. Full settling gives
1 / (`f_clk × C_fly`); with negligible handover and strong resistance the
limit is `R_d + R_c`. At nominal 10 mA the zero-handover model would give
48.0 Ω and 0.498 V with internal loads. With the 4 ns allowance it gives
52.8 Ω and 0.548 V. The charge duty, output-gate supply and SOA timing thus
enter the same sizing point.

### A.2 Efficiency ceiling

Charge conservation fixes the input: every unit delivered to `VOUT` draws
one unit from `VIN` through the charging switch and one through the
bottom-plate driver, whether the driver is fed from `VIN` directly or
through the rail pass device (which then dissipates the difference). So
`P_IN` = 2 · `VIN` · `I_LOAD` + `P_fixed` and η → `VOUT` / (2 · `VIN`) as
`P_fixed` → 0. At 3.3 V and 5.0 V that is 75.8 %. The 60 % row at 10 mA
allows 17.3 mW of `P_fixed`; at 5 mA, 8.7 mW; the 68 % stretch allows 7.5 and
3.8 mW.

### A.3 Packet size

From a fully charged flying capacitor with its boosted voltage initially `D`
above the held output, one half-cycle moves Q = `C_stage` · `D` · (1 − x) into
`VOUT`. With the driver rail at `VIN` and no rail regulation, `D` is the whole
excess 2·`VIN` − `VOUT` = 1.6 V at N0. The full T/2 interval of the
rejected pure-skip case gives x = 0.063 and hence
500 pF × 1.6 V × 0.937 ≈ 750 pC, or 0.68 V on 1.1 nF total at start-up.
The initial current is 1.6 V / 15.05 Ω ≈ 106 mA, and the drain-well rise
106 mA × 5.05 Ω = 0.54 V. With the rail regulated, `D` is what the load
needs. At N0 with the 4 ns allowance, `D` = 0.548 V and x = 0.107.
A fully recharged 500 pF branch would deliver 245 pC. In continuous
operation `e_0` = 0.484 V and the net packet is 216 pC, including 208.3 pC
of external 10 mA load per half-period. With a skipped pulse, the loose
capacitive bound is `C_stage × D_cap`: even at +11.5 % capacitance this
is 418 pC, or 4.18 mV on 100 nF for one packet. Check comparator delay,
multiple admitted packets and net handover charge in the ripple transient.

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
`tt`, 27 °C run): 139 kΩ·µm at `VGS` = 1.37 V, 8.2 at 1.8 V, 4.7 at
2.2 V, 3.5 at 2.6 V. The upper sweep points characterize the device beyond
the gate drive available in this pump. A DC sweep of the B.2 connection,
source at 3.63 V, drain 50 mV above source, gate swept from 4.80 to 5.50 V
in 50 mV steps, gives 139.1, 23.22 and 11.49 kΩ·µm at 5.00, 5.15 and
5.30 V gate respectively. Use −0.05 V × 100 µm / I(vd2). D6 uses those
fixed biases to test high-line sensitivity.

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

### B.4 One delivery edge with and without the D2 handover

ngspice 47, library and initialization as in §2 of the specification,
`tt`, 27 °C. Hold output and well at 5.00 V, input and opposite flying node
at 3.30 V. Use one branch with 15 parallel W = 100 µm input NMOS and
10 parallel W = 100 µm output PMOS, all L = 0.5 µm. Start with the flying
node at 3.2364 V and bottom plate at 0 V (`tran` with `uic`). Connect 500 pF
between plates, 10 pF from the bottom and 5 pF from the top to ground.
Drive the bottom through 10 Ω. Times below are ns and levels are V;
interpolate linearly between knots and hold the last value through 24 ns.

| Stimulus | Driver command (time, voltage) | Output gate (time, voltage) | Peak drain above well |
|---|---|---|---|
| Full boost with delayed gate | (0,0), (1,0), (2,2.248) | (0,5), (4,5), (4.5,0) | **466.6 mV**, fails SOA.2 before turn-on |
| Staged boost | (0,0), (1,0), (2,1.81), (3.5,1.81), (4.5,2.248) | (0,5), (2.5,5), (3,0) | **141.2 mV**, at 4.61 ns |

At gate turn-on the staged drain was 21.9 mV above the well. The peak driver
current on the final ramp was 29.9 mA. Halving the 2 ps step to 1 ps gave
the same staged peak to 0.1 mV. Integrating current into the held 5 V
source over one nominal half-period (1 to 21.833 ns) gives **206.9 pC**,
9.4 pC short of the 216.2 pC required by the nominal charge budget. The
gate waveform has a separate ideal source. This is one initialized edge,
with no periodic recharge or feedback. Its SOA result does not demonstrate
full-load delivery. Measure signed charge over both phases with actual
drivers, including turn-off, skips, startup and the high-line corners.

## Appendix C — Worked sizing example

Both columns use two branches with W_N = 1500 µm and W_P = 1000 µm each,
full gate swing, 4 ns reserved in each half-cycle and 10 µA for other
output-fed loads. The stacked estimate uses MiM −11 %, clock −20 %,
`R_drv` × 1.3, ρ_P × 1.44 and estimated ρ_N = 7.6 kΩ·µm. All tabulated
operating points assume the target 10 mA external load unless indicated.

| Quantity | N0 | Stacked low line |
|---|---|---|
| `VIN`, `VOUT` used for sizing | 3.30 V, 5.00 V | 2.97 V, 5.1675 V (set-point maximum + half ripple) |
| `R_d`, `R_c` | 15.05 Ω, 16.39 Ω | 20.27 Ω, 18.07 Ω |
| `f_clk`, `C_stage`, charge and delivery aperture | 24 MHz, 500 pF, 16.83 ns | 19.2 MHz, 445 pF, 22.04 ns |
| x, y | 0.1068, 0.1283 | 0.0869, 0.0645 |
| capacitive floor, modeled `R_out` | 41.7 Ω, **52.78 Ω** | 58.5 Ω, **68.12 Ω** |
| `I_gate`, total `I_del` | 0.370 mA, **10.380 mA** | 0.306 mA, **10.316 mA** |
| `D = I_del × R_out`, `V_DRV` | 0.548 V, 2.248 V | 0.703 V, 2.900 V |
| `Q_cont`, `e_0`, peak channel current, on-state `V_sd` | 216.2 pC, 0.484 V, 32.2 mA, 162 mV | 268.6 pC, 0.661 V, 32.6 mA, 237 mV |
| 2 × `VIN` − `V_pass` − half ripple − `D` | 5.972 V | 5.1573 V, **19.8 mV** above `V_SET,max` |
| 15 mA external, extrapolation before clipping | `D` = 0.812 V, 47.7 mA peak | `D` = 1.043 V, 48.4 mA peak |

The 15 mA extrapolations exceed the 0.75 V rail cap and the 36 mA current
limit, so neither is a feasible operating point. At 10 mA the predicted
channel peaks leave only 3.4–3.8 mA to that limit for simultaneous parasitic
charging and variation. If a ramp clips or needs more than 4 ns, measure
the net packet and recompute headroom. The nominal and low-line columns
use a constant on-resistance. D6 treats high line separately.

For the nominal power budget both external loads run every cycle at 24 MHz.
Total delivered currents are 5.380 and 10.380 mA. The corresponding rails
are 1.984 and 2.248 V. The gate and auxiliary rows translate internal
output current to input power, so the charge-cost row uses external load only.

| Term at VIN | 5 mA | 10 mA | Basis |
|---|---|---|---|
| Output-switch gates | 2.439 mW | 2.439 mW | 2 × 1000 µm × 1.54 fF/µm × 5 V × 24 MHz = 0.3696 mA from `VOUT` (1.848 mW there), charged at 2 × `VIN` |
| Other output loads | 0.066 mW | 0.066 mW | 10 µA × 2 × `VIN` |
| Input-switch gates | 0.797 mW | 0.903 mW | `VIN` × 2 × 1500 µm × 1.69 fF/µm × `V_DRV` × 24 MHz |
| Driver and level-shifter gates on VIN side | 0.620 mW | 0.620 mW | switching allowance at 24 MHz, scaled with active frequency |
| Bottom-plate parasitic | 3.143 mW | 3.561 mW | `VIN` × 0.02 × 1 nF × `V_DRV` × 24 MHz |
| Flying-node parasitic | 1.571 mW | 1.780 mW | same with α_fn = 0.01 |
| VIN-domain controller bias | 0.660 mW | 0.660 mW | 0.2 mA × 3.3 V |
| **`P_fixed`** (unrounded sum) | **9.296 mW** | **10.029 mW** | allowed 8.667 and 17.333 mW |
| External charge cost | 33.000 mW | 66.000 mW | 2 × `VIN` × `I_LOAD` |
| `P_OUT / P_IN` | **25 / 42.296 = 59.1 %** | **50 / 76.029 = 65.8 %** | external output power and total input power in mW |

Areas: `C_fly` 0.50 mm², `C_OUT` 0.05 mm², MiM total 0.55 mm²; the
switches, drivers, wells and controller are estimated below 0.10 mm² and sit
under the MiM where the stack allows, so AREA.1 has 0–0.05 mm² of margin.
The 162 and 237 mV on-state rises above are conditional RC estimates.
The entire-edge SOA test and the measured nominal edge are in D3 and B.4.

Every figure in this appendix is an analytical estimate. None is a
simulation of the block.
