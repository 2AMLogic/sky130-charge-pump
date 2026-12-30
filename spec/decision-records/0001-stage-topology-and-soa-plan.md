# 0001 — Stage topology and SOA plan

- **Status**: proposed, except D1, D7's accounting rule, D8 and D9, ratified
  in the scope stated by record [0002](0002-partial-ratification.md)
- **Date**: 2026-12-20
- **Author**: Builder agent, issue #1
- **Decides**: the topology, switch drive, well-bias strategy, regulation,
  start-up and shutdown sequencing, sizing budget, MiM parasitic accounting
  and terminal-stress audit behind [`spec/target-spec.md`](../target-spec.md)

## Status notes

Record [0002](0002-partial-ratification.md) partially ratifies this record:
D1, the accounting rule of D7, and the audit and grid of D8 and D9 in the scope
it states. D2–D6, the numeric parasitic budgets and the appendices stay
`proposed` and bind nothing. The body below is unchanged from its review,
including statements that ratification is still to come. Append-only: a later
record supersedes a decision, never edits it. Nothing in this record is
evidence about the block: no schematic exists. Appendix B identifies the device
screen and the scoped probes used here.

The worked example budgets the output-gate current, reserves time for the
phase handover and checks both sides of each boost edge. Appendix B gives
the device, single-edge and restart-precharge stimuli. Appendix C gives
the charge, headroom and power budgets.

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
0.74 V of headroom at 5.20 V output, or 0.94 V at 5.00 V. Nothing between
3/2 and 2/1 justifies a second topology for this block. The price of 2:1 is
its charge cost (D4).

A MOS-diode Dickson is not a candidate: on the gf180 block the one- and
two-stage Dicksons settled at 1.84–3.00 V and 1.53–3.33 V under 10 mA, each
stage losing a body-effected threshold [G1].

### D2 — Pump core: cross-coupled input switches, clocked output switches

The two-phase architecture is the draft's sizing basis. The fixed-`VOUT`
well ties below define the **failing reference circuit**. An implementation
for issue #3 needs both a junction-safe output path (D3, B.9) and sufficient
charge delivery (D6).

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
   drain is within 50 mV of `VOUT`, then turn that switch off with the
   plate still held. Lower the plate so the cross-coupled input switch on
   the incoming flying node releases. Interlock the two output gates.
2. With the incoming output switch off, sample its flying node and lift
   its bottom plate toward equality with `VOUT`. Limit this first increment
   to the sampled gap plus 50 mV (a floating top plate follows by at most the
   bottom-plate increment in the capacitive model). Hold the plate. Sense
   the drain-to-`VOUT` voltage and aim for 0–50 mV at turn-on, including
   sampling and settling error. If the node is below the window, approach
   in bounded increments. Hold the plate through gate settling. With a
   separately biased well, independently require both p+ terminals to stay
   at or below the well throughout the handover.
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
  drive is also the worst in the screen: 16.2 kΩ·µm at N0 and 51.6 kΩ·µm at
  S3, against 5.05 kΩ·µm measured at N0 with a full-`VOUT` drive
  (B.8).
- **The input switches' source is at `VIN`, their body at ground.** Their
  resistance is therefore that of a body-affected device: at the
  cross-coupled drive `VGS` = `VOUT` − `VIN`, 5.17 kΩ·µm at 2.97 V, 9.58 at
  3.30 V and 137.5 at 3.63 V (`tt`, 27 °C, B.8). At 3.63 V and
  `VOUT` = 5.00 V the gate is the opposite flying node. With fixed wells
  SOA.2 does not permit that node above 5.00 V, where B.8 gives 137.5 kΩ·µm.
  The fixed-well reference misses the estimated gross delivery required
  for 10 mA at 5.00 V (D6).
- **What it costs.** The output gates swing the whole `VOUT`: 1.85 mW of
  gate charge drawn from `VOUT` at the worked point, 2.44 mW referred to
  the input (equation 4). D6 compares the savings at reduced swing with
  those available from the bottom-plate layout.

### D3 — Highest-potential n-well bias

**Well ties in the fixed-well reference.** The output switches and their level
shifters use `VOUT`. The driver pull-ups use `V_DRV`, and the rail pass
device and `VIN`-domain PMOS use `VIN`. Where nodes can exchange which is
highest, verify the well against both terminals. The library's only isolated
NMOS is the 20 V `nfet_20v0_iso`. The `nfet_g5v0d10v5` has four terminals,
so every NMOS body is the common substrate.

An output switch sits between a flying
node and `VOUT`. During every transfer its flying-node terminal is
`I` · `R_P` above its well, and that difference is the forward bias of its
drain-well junction. With the wells at `VOUT` the gf180 block measured
0.67–0.96 V here [G1], and the bring-up deck measured 0.88 V [H]. SOA.2 is
≤ 0 V. Positive transfer current through a finite channel resistance makes
this fixed-well candidate **fail** it during delivery. The limits below bound
the drain rise for SOA.1 and SOA.5 headroom; meeting them does not pass
SOA.2.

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
   which keeps `VOUT` + rise 10 mV under SOA.1's 5.50 V. At reduced gate drive during soft start,
   reduce the limit to keep `I_lim × R_P,max` ≤ 0.270 V or hold the plate.
   The +20 mV allowance includes well motion and other coupled currents
   during delivery and release. Verify this allowance, the limiter and
   large-signal resistance with the actual drivers and extracted parasitics.
   B.8 checks full gate drive directly at S1–S4 and applies 36 mA at the
   5.20 V output ceiling with a 5.45 V well. The largest sampled static
   drop is 230 mV at S1. With the 20 mV allowance it would give 5.450 V
   at that point. This is a static screen, and the 7.5 Ω envelope still
   needs the transient audit with the realized well supply and limiter.
3. **Rail cap.** Limit `D` = `VIN` + `V_DRV` − `VOUT` to 0.75 V on every
   admitted lift, including the first after start-up or restart. This bounds
   available charge. In the zero-parasitic continuous RC model the conducting
   channel sees `e_0 × R_P / R_d` (equation 8).
   At 10 mA external load that gives 162 mV nominal and 237 mV stacked.
   The preceding interval with an open channel is governed by rule 1.
4. **Pre-charge through the PMOS channel.** On a fresh start the sequencer
   ramps the pre-charge PMOS gate down. Its channel charges `VOUT` from
   `VIN` until the rails are within 0.1 V before the first clock edge. The off command
   ties the gate to the shared n-well. Two cross-driven PMOS selectors aim
   to hold that well at max(`VIN`, `VOUT`). Near equal rails both have
   little gate drive, so the well can lag the rising rail. In B.6 the
   output-to-well peak is +305.8 mV from the DC operating point and
   +275.3 mV with the well initialized to `VIN`. Both fail SOA.2, and the
   second relies on an imposed initial state. No selector that holds the well
   without it has been shown. D8 grades the actual startup and restart
   waveforms for all three devices.

   An NMOS pre-charge was rejected: it stops one threshold below
   `VIN`, at least 0.855 V (N0, no body effect; the source follower has some).
   The first transfer would then see `e_0` of at least 0.855 V with the
   output switch driven at about 2.4 V, where interpolating Appendix B's
   16.2 kΩ·µm at 1.7 V and 6.77 kΩ·µm at 3.3 V gives about 10 kΩ·µm: `V_sd` =
   0.855 V × 10 / (10 + 10) = 0.43 V, over the bound (D5).
5. **A defined off state.** Clock stopped, both bottom plates low, both
   output switches **off** (gates held at `VOUT` by a keeper), both flying
   nodes pulled to ground through a 50 Ω NMOS each, the pre-charge off. With
   an external hold-up on `VOUT`, the static probe draws 1.3 nA at
   `VIN` = 0 V and 1.0 nA at 3.3 V (B.3). The first
   draft left both output switches on, so a 5 V hold-up raised the flying
   nodes and turned the cross-coupled input switches on into an unpowered
   `VIN`. A reviewer's simulation of that state drew 0.617 A.

On the input side, audit each NMOS body junction when its flying node
falls toward ground during startup or switching. The soft start (D5) and
pull-downs aim to keep the node at or above ground for the strict
criterion. The NMOS body
junction conducts forward (B.8, binned N0): 2.48 µA at 0.5 V and 1.74 mA
at 0.7 V per 100 µm of width.

**Candidate well schemes.** A separately biased rail with headroom above
both p+ terminals can carry current through the channel while keeping both
junctions reverse-biased. B.8 and B.9 probe a 5.45 V auxiliary rail. Issue #3
would have to generate that bias from `VIN`, establish it before enabling
transfer, and hold it through startup, restart and shutdown, including
`VIN` loss with external output pre-bias. SOA.6 allows one diffusion of a
5.45 V well to reach 0 V while the other stays within 5.5 V of the well;
with both at 0 V only 50 mV remains. At the full 5.490 V drain envelope
a 5.45 V rail is already too low for SOA.2. The useful well-voltage window
is a function of both terminals, process, swing and rail droop. Include the
rail's quiescent and switching power in the budget. The separate source in
the probes establishes feasibility only at the recorded biases.

Tracking max(`VOUT`, `n_i`) with cross-driven selectors is another option.
It has zero ideal margin at the junction that sets the maximum. Check the
selector for dead zone and lag at crossings, audit its own junctions, and
check the NMOS body junctions independently. A suitable well generator or
selector is still an open schematic task.

### D4 — Regulation: a regulated driver rail under a hysteretic skip loop

Every unit of charge the pump delivers costs the input two units: one
through the charging switch and one through the bottom-plate driver. The
efficiency ceiling is therefore `VOUT` / (2 · `VIN`): 84.2 % at 2.97 V,
75.8 % at 3.30 V, 68.9 % at 3.63 V (A.2). Holding `VOUT` below 2 · `VIN`
means dropping the excess somewhere. Three places were weighed:

- **An output shunt** (the gf180 scheme) burns the excess at every load:
  33.9 % at nominal and 146 mW idle [G1]. Rejected.
- **Pulse skipping at a full `VIN` drive.** At N0 a fully recharged
  flying capacitor and a freely moving 1.1 nF output share about 540 pC
  over the full half-period at no load (A.3). The resulting 0.491 V step
  exceeds the 0.40 V start-up band. The initial 1.6 V across 15.05 Ω
  gives 106 mA and 0.54 V across the output switch in the RC model.
  That current exceeds D3's 36 mA limit. Rejected on its own.
- **A regulated driver rail.** A linear pass element holds the bottom-plate
  drivers' supply at `V_DRV` = `V̄OUT` − `VIN` + `D`, where the loop sets
  `D` to what the load needs. In the zero-parasitic reference model `D` = `I_del × R_out`,
  where `I_del` includes every load supplied by `VOUT` (D6). A hysteretic
  comparator (40 mV at `VOUT`) gates the clock. At 10 mA external load the
  nominal pump supplies 216 pC per half-cycle, about 2.16 mV on 100 nF.
  After a long skip, use the fully recharged packet bound of A.3. The rail
  ranges from 0 to `VIN` − `V_pass`, with `V_pass` = 50 mV allowed
  (specification §5). It ramps for soft start and limits the transfer
  drive. The skip loop must meet SOA.5 on the actual output waveform.
  The pass element dissipates
  (`VIN` − `V_DRV`) · `I_rail`, where `I_rail` is the charge drawn through the
  drivers; that is part of the same 2 · `VIN` (A.2). **Chosen.**
- **Rail swings by load** (N0, `VOUT` = 5.0 V): the ideal zero-transfer
  rail is 1.70 V. Leakage and the divider require occasional pulses at
  no external load. With both plate parasitics the periodic branch model
  needs 2.002 V at 5 mA and 2.267 V at 10 mA. In the stacked low-line
  screen (2.97 V with `VOUT` held at the 5.20 V SOA.5 ceiling), that
  model needs 2.9576 V at 10 mA against a 2.920 V limit (Appendix C).

The skip gate is kept beside the rail: at no load the clock stops and the
switching losses stop with it, which a continuously regulated rail alone
would not do.

### D5 — Start-up and shutdown sequence

| State | `EN` | Clock | Bottom plates | Output switches | Flying-node pull-downs | Pre-charge | Divider | `V_DRV` |
|---|---|---|---|---|---|---|---|---|
| off | low | stopped | both low | **off** | on | off | off | 0 |
| 1 pre-charge | high | stopped | both low | on once `VOUT` > 1.2 V | off | gate ramped on | off | 0 |
| 1′ restart into pre-bias | high | stopped | both low | slew each flying node from `VOUT`, then both off | off | forward make-up only | off | 0 |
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
- **Restart into pre-bias.** With `VIN` present, use state 1 for an
  initial `VOUT` below `VIN − 0.1 V`, and state 1′ from that boundary
  through 5.0 V. In 1′, release the flying-node pull-downs and keep
  both bottom plates at zero. The kick amplitude is **0 V** throughout
  precharge. The two output PMOS channels now charge their respective
  flying nodes from `VOUT`. Slew each node toward `VIN − 50 mV` at
  2 V/µs (about 1 mA per 500 pF branch). Use feedback from each flying
  node to taper its PMOS drive as it reaches the target. Both gates may
  conduct together during precharge with the plates held low.
- A capacitor pre-biased to 4.10 V can fall below `VIN` as it charges
  the flying capacitors. Admit forward make-up current through the
  ramped pre-charge PMOS when `VOUT` falls below `VIN`, and keep that
  path off against reverse current when an external source holds
  `VOUT` high. Budget 18 mA for make-up (10 mA load plus both ramps
  and settling). Verify the current limit and reverse blocking with
  the gate and well selector in #3.
- Release both output gates to their wells with the bottom plates held.
  Enter state 2 once both gate-to-well magnitudes are below 50 mV,
  `VOUT ≥ VIN − 0.1 V`, both flying nodes are within 0.1 V of `VIN`,
  and both output-PMOS flying-node junctions meet the junction
  condition below. Hold the clock and continue precharge while these
  conditions are unmet.
- **Junction condition at handoff (SOA.2).** `n_i − V_well ≤ 0 V` must
  hold for both `i` through gate release and clock admission. There is
  no forward allowance. The sequencer therefore requires, on sensed
  values, `V_well − n_i ≥ M`, where `M` covers the sensing error, the
  flying-node rise at gate release and the fall or lag of the well. The
  budget for the last two is 70 mV (50 mV of release rise plus D3's
  20 mV for coupling and well motion), so `M` is 70 mV plus the sensing
  error, which is not yet allocated. This is separate from the 50 mV
  channel-voltage window in the `VIN − 50 mV` slew target above. With
  the well at `VIN`, that target leaves only 50 mV and does not meet
  `M`. Issue #3 must lower the node target or raise the well, and show
  that the handoff window stays non-empty at `VOUT = VIN − 0.1 V`.
  Neither has been demonstrated.
- Apply D2's sampled pre-lift and gate interlock on the first
  delivery. Measure time to handoff and to regulation from `EN` so a
  stalled precharge fails ST.1. Appendix B.5 tests the former 4.10 V
  kick boundary and the 5.00 V restart.
- **Shutdown** stops the clock, drives both bottom plates low, turns both
  output switches **off**, switches both pull-downs on, and gates the
  pre-charge off (gate to its well). The driver rail is disabled and
  settles at 0 V. With only the on-die 100 pF a
  discharge one-shot, an NMOS of about 10 kΩ gated for 8 µs, brings `VOUT`
  below 0.5 V in 2.3 time constants, 2.3 µs against SD.2's 10 µs, so
  the pull-downs win the race against the decaying `VOUT`: the flying nodes
  (τ ≈ 25 ns at 50 Ω and 500 pF) reach ground well before `VOUT`
  (τ = 1 µs). Audit the actual drain-to-well peak through that transition.
  With an external hold-up at 5 V, a static probe of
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
2. *Continuous RC reference, zero plate parasitics* (A.1): `R_out` = (T / (2 × `C_stage`)) ×
   (1 − x·y) / ((1 − x)(1 − y)), with x = exp(−t_d / (`R_d × C_stage`)),
   y = exp(−t_c / (`R_c × C_stage`)) and T = 1 / `f_clk`.
   `R_d = R_drv + R_P`, `R_c = R_drv + R_N`. Reserve **4 ns per half-period**
   for non-overlap, pre-lift, gate settling and the final ramp. The worked
   estimate takes t_d = t_c = T/2 − 4 ns and credits zero transfer during
   that time. This assumes negligible net reverse charge and no current
   clipping in the remaining interval. For finite plate parasitics, use the
   two-node charge balance in A.1 over the same apertures.
3. *Dropout*: at a given held `VOUT`, the required
   `D = VIN + V_DRV − VOUT` must be
   ≤ min(0.75 V, 2 × `VIN` − `VOUT` − `V_pass`). Size low line at
   the 5.20 V SOA.5 ceiling (specification §5), giving
   5.94 − 5.20 − 0.050 = 0.690 V. Solve
   `2 × f_clk × Q_del(V_DRV) = I_del` for the rail, with signed `Q_del`
   per branch per period from A.1. Equation 2 gives `D = I_del × R_out`
   when both parasitics are zero.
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
6. *Delivered packet, held-output zero-parasitic reference*: `Q_cont = C_stage × e_0 × (1 − x) = I_del / (2 × f_clk)`
   in continuous operation, with `e_0 = D × (1 − y) / (1 − x·y)`.
   A fully recharged first packet has `Q_first = C_stage × D × (1 − x)`
   for the same delivery interval. For a freely moving output, use the
   series capacitance in A.3.
7. *Ripple*: estimate `V_pp ≈ V_HYS + Q / C_OUT,total` for one admitted
   packet at the hysteresis threshold. Measure skip bursts, peak-to-peak
   ripple and the excursion above the mean on the full transient
   (specification §5).
8. *On-state rise*: `I_pk = e_0 / R_d`, `V_sd = I_pk × R_P` in the zero-parasitic RC
   model. D3 gives the separate full-edge budget for SOA.1 and SOA.5.
9. *Area*: A_MiM = (`C_fly` + `C_OUT`) / 2 fF·µm⁻².

**How the rows constrain the choices.** Headroom (equation 3) sets the
product `f_clk` · `C_fly` at the binding corner. Ripple sets the hysteresis
and, through equation 6, the packet. Efficiency caps `P_fixed` at 8.7 mW
at 5 mA for the row and 3.8 mW for the stretch. The switching terms depend
on clock activity and rail voltage. More capacitance can buy a lower clock
frequency at the cost of area. D3's drain-rise envelope sets a floor
on W_P for the peak current D3 rule 2 allows. The parasitic ratio α enters
`P_fixed` directly, and `V_DRV` rises with the load, so the loss at 10 mA is
higher than at 5 mA even though the efficiency is better.

**Worked point.** `C_stage` = 500 pF (`C_fly` = 1.0 nF, 0.50 mm² of MiM),
`f_clk` = 24 MHz, input switches W = 1500 µm each, output switches W = 1000 µm
each, driver legs `R_drv` = 10 Ω. Resistances come from Appendix B at N0: the
input switches at ρ = 9.59 kΩ·µm (6.39 Ω; source at `VIN` = 3.3 V, `VGS` =
1.7 V) and the output switches at ρ = 5.05 kΩ·µm (5.05 Ω; full `VOUT` drive).
The stacked corner (2.97 V, MiM −11 %, clock −20 %, `R_drv` × 1.3, output
switches × 1.44) uses ρ_N = 7.6 kΩ·µm, which is the earlier screen's 5.00
kΩ·µm at 2.97 V times 1.52, the body-effect ratio at N0 and 2.97 V
(5.17 / 3.40). These multipliers are assumptions in Appendix C. B.8 measures
6.51 kΩ·µm for the full-drive PMOS at S1, below the stacked 7.27 kΩ·µm
assumption. At S2 the input switch is 8.18 kΩ·µm at a 5.00 V gate and
7.04 kΩ·µm at 5.1375 V. Neither device screen establishes time-varying
resistance or a worst case over P45. The worked estimates give:

The OUT.1/OUT.2 entries below are sizing screens at fixed or prescribed
bias. No fragment or model here grades the regulated rows. Those grades
stay open until issue #3 runs the freely regulated output over P45.

| Row | Requires | Worked point | Margin |
|---|---|---|---|
| OUT.1, OUT.2 low-line dropout at the sizing ceiling | 10.318 mA delivered at `V_DRV` ≤ 2.920 V | 9.767 mA at the rail limit with both parasitics | 0.550 mA short, required rail exceeds limit by 37.6 mV |
| Same low-line screen as a clock floor | 21.764 MHz at 890 pF in the periodic RC model | stacked 19.2 MHz | 2.564 MHz short |
| OUT.2 high line, 10 mA | `D` ≤ 0.75 V | 1.586 V at the 5.00 V gate SOA.2 permits with fixed wells (below) | **misses the rail cap** in the fixed-bias model at 5.00 V |
| OUT.2 stretch, 15 mA | same rail and edge limits | zero-parasitic, unclipped `D` = 0.812 V nominal, 1.043 V stacked | exceeds the rail cap even at N0 |
| OUT.1, OUT.2 at N0, two-phase probe | 10.38 mA delivered | 10.11 mA with ideal gate drive (B.7) | **misses the sizing target**, 2.6 % short |
| OUT.3 ripple | ≤ 60 mVpp at 10 mA with 100 nF external | 40 mV hysteresis + 2.16 mV per required nominal packet, 2.69 mV per required stacked packet | measure skip bursts, including the first packet after a skip (A.3) |
| EFF.1 at 5 / 10 mA | `P_fixed` ≤ 8.67 / 17.33 mW | 9.35 / 10.08 mW, η = 59.0 / 65.7 % | 0.68 mW short at 5 mA, 7.25 mW spare at 10 mA |
| EFF.1 stretch | `P_fixed` ≤ 3.76 / 7.53 mW | same worked point | 5.58 / 2.55 mW short |
| SOA.2, whole delivery edge | drain-to-well ≤ 0 V | staged edge +0.141 V, two-phase +0.143 V (nominal) | **fails** |
| ST.1 | ramp + settling ≤ 50 µs | fresh-start estimate 20 + ~3 µs | full restart through regulation remains open |
| ST.2 inrush | ≤ 50 mA over the 100 ns averaging window | about 23 mA mean at regulated 10 mA, N0 (Appendix C) | startup peak requires D5 transient with the actual ramps |
| AREA.1 | MiM + circuitry ≤ 0.65 mm² | 0.55 mm² of MiM + an estimated 0.05–0.10 mm² beside it | 0 to 0.05 mm², before guard rings, spacing and power routing: at risk |
| AREA.1 stretch | ≤ 0.45 mm² | 0.55 mm² of MiM alone | **not met**: the MiM alone exceeds the stretch |

At 19.2 MHz the zero-parasitic reference needs 12.8 mV more rail than
available. With full settling, the flying-node capacitance alone costs
`α_fn × (VOUT − VIN)` = 22.3 mV of equivalent drive (A.1).
Appendix C holds the rail at 2.920 V and varies frequency, updating
both the aperture and output-gate current. The crossing is 21.764 MHz
with both plate parasitics and 19.939 MHz for the zero-parasitic control.
The physical margin depends on signed delivery through the real handover,
driver and limiter.

**High-line charge path.** At 3.63 V, `tt`, 27 °C, use the N0 geometry,
24 MHz clock and 5.00 V output. Substituting B.8's measured **fixed**
gate biases into the zero-parasitic equation 2 shows the sensitivity to the charging path:

| Opposite flying node (gate) | `VGS` | ρ_N | `R_out` | `D` at 10.380 mA delivered |
|---|---|---|---|---|
| 5.00 V | 1.37 V | 137.5 kΩ·µm | 152.8 Ω | 1.586 V |
| 5.15 V | 1.52 V | 23.13 kΩ·µm | 61.7 Ω | 0.641 V |
| 5.30 V (not permitted by SOA.2 with fixed wells) | 1.67 V | 11.47 kΩ·µm | 53.9 Ω | 0.560 V |

The opposite node rises and decays during the charge interval. Holding
it at the maximum overestimates conductance. Under SOA.2 with a fixed well,
5.00 V is the gate ceiling at 5.00 V output.
With a 0.75 V cap the model
allows 72.3 Ω, or an equivalent ρ_N ≤ 37.3 kΩ·µm. For a time-dependent
linearized path, use y = exp(−∫dt / (`R_c(t) × C_stage`)) over the actual
charge aperture. Measure integrated charging current and net delivery over
both phases in #3, including lower output set points, lag through the
handover, and high-line process and temperature extremes. Verify low- and high-line delivery independently.

**Efficiency levers.** N0, every cycle active. Each row recomputes the gate
load, the rail from A.1 with both parasitics, and VIN-referred power from
equations 4–5. For the
half-swing option the 5 V pull-up charges a gate from 2.5 to 5 V and the
low rail sinks the return charge without recovery. Power at the pull-up is
`5 V × C_g × 2.5 V × f_a`. At 1800 µm per switch this draws 0.333 mA from
`VOUT` and costs **2.20 mW at VIN**, against 2.44 mW for the 1000 µm
full-swing devices. These estimates allow no extra low-rail bias beyond
the listed overhead. Any additional regulator bias reduces the saving.

| Lever | Change from the worked point | Estimated η at 5 / 10 mA |
|---|---|---|
| Baseline | 2 % bottom-plate, full swing, 0.2 mA controller | 59.0 / 65.7 % |
| Bottom plate | α_bp = 0.6 % (plates over bare field, D7) | 62.31 / 67.97 % |
| Output gates | 2.5 V swing, W_P = 1800 µm at estimated 9 kΩ·µm | 59.4 / 65.9 %, still short at 5 mA |
| Controller | 0.1 mA quiescent | 59.5 / 66.0 % |
| All three | `P_fixed` = 6.55 / 6.99 mW | 63.2 / 68.5 %, short of the 5 mA stretch |
| Smaller flying capacitors | 800 pF total at 30 MHz, same 4 ns handover | 57.7 / 64.8 %, saves 0.10 mm² of MiM |
| Harness bottom-plate value | α_bp = 5 %, α_fn = 1 % | 53.1 / 61.4 % |

### D7 — MiM parasitic accounting

- **The model has no parasitic.** `cap_mim_m3_1` is one ideal capacitor. So
  every simulation of this block carries the parasitic explicitly, as
  `CLAUDE.md` requires: each flying capacitor with C_bp = α_bp · `C_stage`
  from its bottom plate to `VSS` (the harness's `cp_ratio`), and each flying
  node with C_fn = α_fn · `C_stage` to `VSS`.
- **Power and charge.** Equation 5 budgets one rail swing per active cycle
  for each parasitic. This VIN-referred power estimate uses `V_DRV` for
  both swings. For delivered charge, use the actual top and bottom node
  voltages separately (A.1). Issue #3 integrates the supply currents.
- **Budget.** α_bp ≤ 0.015 and α_fn ≤ 0.01. EFF.1 at 5 mA needs
  α_bp ≤ about 0.0157 (interpolating D6's 2 % and 0.6 % rows), so plates sit
  over bare field and all circuitry sits beside them, not under: that is the
  choice AREA.1 is charged for. The
  [pinned typical-interconnect extraction](https://github.com/2AMLogic/sky130-charge-pump/blob/8f15afd4fb099ce399455a0bf2b1e13ffc535287/layout/mim_parasitics/reports/20261225-101332-a798840b/findings.md)
  (record 20261225-101332-a798840b) estimates a bottom-plate ratio of
  0.931 % for a bare 30 × 30 µm plate, 0.805 % for a bare 50 × 50 µm
  plate, and 4.616 % for a 50 × 50 µm plate over met2 treated as AC ground.
  The 50 µm examples exceed the PDK generator's 30 µm side limit and
  serve as extraction comparisons. The worked power figures use 2 %. At N0, 5 mA,
  equation 5 gives 4.76 mW (3.3 V × 0.03 × 1.0 nF × 2.002 V × 24 MHz),
  rising to 5.39 mW at 10 mA and 2.267 V. The library's metal-3-to-field
  value (0.0126 fF/µm²) puts the floor at 0.6 % for a plate over bare field.
  Metal beneath the plate raises it. At the harness's provisional α_bp =
  0.05 and α_fn = 0.01, the two parasitics cost 9.52 mW together at 5 mA.
  Issue #3's pre-layout decks use both budgets.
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

**States** × **P45**: start from 0 V and restart from the pre-biases of
specification §2, including `VIN + 0.8 V` and 5.0 V. Capture both
drain-to-well peaks from pull-down release through the first delivery,
the flying-node levels at handoff, inrush and settling time. For the
pre-charge well, carry its voltage and charge from the preceding disabled
or pre-biased state. Record the well voltage at `EN` and through each
crossing in either direction. Capture both selector gate drives and channel
currents to locate the handover relative to the crossing. For the pre-charge
PMOS and both selectors, report each source- and drain-to-well signed peak,
its time and junction current, and grade the signed bias against 0 V.
B.6 gives a prescribed ramp for comparison. Also audit
steady operation at no load and full load (10 mA, 15 mA for stretch),
0 ↔ 10 mA load steps, 2.97 ↔ 3.63 V line steps, and powered shutdown with
and without an external hold-up. Add a power-down case with `VIN` falling
to 0 V while an external source holds `VOUT` at 5.00 V. Capture the
transition and the settled hold-up in each case.

**Metrics and bounds.** Score `vgs`, `vgd` ≤ 5.5 V and `vds` ≤ 10.5 V on
every `*_g5v0d10v5`, `vr` by a diode's name, `device_family` against the
5 V pair and `plate` ≤ 5.5 V (proposed). Report the signed peaks of
`vbs_forward`, `vbd_forward`, `well_forward` and `vf_forward` wherever
applicable. Compare those peaks against SOA.2's 0 V. Score `vbs_reverse` and
`vbd_reverse` on every MOSFET against SOA.6: 5.5 V on the source and 10.5 V on
the drain (the harness screens these by netlist terminal; see specification
§3.4). The current harness accepts only
positive values for `junction_forward_v`, so Issue #3 compares the
reported signed peaks directly with zero. Record the phase and time of each peak as well as the
worst value across states and PVT.

**Polarity map.** The estimates below apply to the indicated states.
Triples give the magnitudes of `VGS`, `VGD` and `VDS`, in that order.
The hold-up columns describe the settled B.3 bias, with `VOUT` held at
5.00 V. All-state extrema require the full transient audit.

| Device | Steady pumping estimate | Powered hold-up, `VIN` = 3.30 V | Unpowered hold-up, `VIN` = 0 V |
|---|---|---|---|
| N1, N2 | Gate-source and drain-source reach roughly `VOUT` + `V_sd` − `VIN` (1.9 V at N0, 2.3 V at low line). Gate-drain spans the two flying nodes, about 1.9 V at N0. Audit `vbd_forward` if a flying node dips below ground. | (3.30, ≈0, 3.30) V with both flying nodes pulled low | (≈0.065, ≈0, ≈0.065) V with both flying nodes floating at about 65 mV |
| P1, P2 | Gate-source reaches `VOUT`. Gate-drain reaches `VOUT` + `V_sd` (5.16 V at N0, 5.40 V stacked at 10 mA). Drain-source reaches roughly `VOUT` − `VIN` (2.2 V at low line) during pumping. Check `vbd_forward` on the delivering node. | (0, 5.00, 5.00) V with each gate held at its well | (0, ≈4.94, ≈4.94) V with each gate held at its well |
| Precharge PMOS | The off command ties the gate to the actual well. Its target is max(`VIN`, `VOUT`). During the B.6 crossing the output exceeds the well by +305.8 or +275.3 mV, depending on initialization. Audit the gate and both junctions through handover. | (1.70, 0, 1.70) V with its gate at `VOUT`, source at `VIN` and drain at `VOUT` | (5.00, 0, 5.00) V with the same ties |
| Flying-node pull-downs | Gates held low during pumping. Gate-drain and drain-source see the flying-node swing. | (3.30, 3.30, ≈0) V with gates at `VIN` | (0, ≈0.065, ≈0.065) V with gates low |
| Rail pass PMOS | Drain-source magnitude is `VIN` − `V_DRV`. Gate extrema depend on the regulator. | Drain-source is 3.30 V once the disabled driver rail falls to 0 V, and can reach 3.63 V at high line. Gate extrema open. | Drain-source is 0 V once both rails reach 0 V. Gate extrema and any transient back-feed are open. |

The well selectors, discharge one-shot, driver FETs, level shifters and
controller still need a schematic-level stress map. Their internal gate
and drain biases during disabled operation and power loss depend on the
implementation. Leave their extrema open and include every device in the
audit, including the one-shot while the output is held up. The settled B.3
input and output switches stay within SOA.1 at the tabulated biases. During powered
shutdown without hold-up, also audit the decay of the flying nodes and
`VOUT` from the last pumping state.

**Reading the audit.**

- Junction bias is anode-minus-cathode voltage. A negative peak means the
  entire waveform is reverse-biased. A positive peak fails the zero-bias
  comparison.
- At N0, the binned NMOS probe gives 1.90 nA at 0.3 V, 2.48 µA at 0.5 V and
  1.74 mA at 0.7 V per 100 µm of width (B.8). The first draft's
  "no modeled forward conduction" drove the junction in reverse. Record
  current along with the signed voltage. The current in this testbench
  depends on the model and the junction geometry.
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
- **Separately biased well rail** — B.8–B.9 test it with an auxiliary source.
  Its generator, startup and disabled bias still need a circuit (D3).
- **Dynamic well tracking** — candidate for the strict polarity criterion.
  It adds four audited devices and needs separate startup control (D3, D5).
- **Isolated-well NMOS** — the library's only one is the 20 V `nfet_20v0_iso`,
  outside this block's device class (D3).
- **Output shunt regulation** — the gf180 scheme; 33.9 % nominal (D4).
- **Pure pulse skipping** — the fully recharged, full-swing first pulse
  gives 106 mA and a 0.491 V step on the freely moving start-up capacitor
  at no load (D4, A.3).
- **A regulated rail without the skip gate** — regulates well, but keeps
  every switching loss at no load; the gate is one comparator (D4).
- **Clocked input switches** — a full-`VIN` gate drive (`VGS` = `VIN`)
  cuts their resistance from 9.58 to 2.62 kΩ·µm at N0 and at
  3.63 V (2.44 against 137.5 kΩ·µm), but it needs a gate level of
  2 · `VIN` = 6.6 V at N0, above anything this block makes, and dead time against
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
- **Verification in issue #3.** Grade SOA.2 at 0 V. Use `mim_plate_v` = 5.5 V for the
  proposed plate check and `cp_ratio` = 0.02 with a separate flying-node
  capacitance in the decks.
- **Hands to design unresolved:**
  - the oscillator's low-end frequency and skip-loop timing, with a
    modeled dropout floor of 21.764 MHz versus the stacked 19.2 MHz clock
    (specification §7, item 3);
  - the 5 mA efficiency shortfall of 0.68 mW (59.0 %) and D6's layout lever;
  - the 15 mA stretch, which exceeds the rail cap even at N0;
  - the input switches' high-line charging conductance, the 4 ns handover
    and the current-limiter and well-tracking allowances (D2, D3, D6);
  - the plate-low restart gate control, forward make-up and first delivery (D5);
  - the level shifter's drive scheme, full swing or regulated;
  - the comparator's offset at a 1.2 V common mode on 5 V devices;
  - the pre-charge device's size against a loaded start;
  - the extracted parasitic ratios, unknown until layout.
- **Costs.** Driving the output-switch gates costs about 2.4 mW at the
  input. The area and power allowances must also accommodate the level
  shifters, pre-charge and well selectors, discharge and pull-downs,
  rail pass device, plate sensing, restart gate control, hold function and current limiter.
  Both plate-lift steps are budgeted from the same regulated rail.
  Verify the handover time and control overhead in the schematic.
- **What must be redone if a ratified row moves:**

| Row that moves | Redo |
|---|---|
| IN.1 | the dropout proof (D6), the driver-rail range (D4) |
| OUT.1 band or IN.3 | the accuracy allocation (specification §5) and the comparator budget |
| OUT.2 | equation 3's budget, `C_fly` and `f_clk` |
| OUT.3 | equation 7 and the hysteresis |
| EFF.1 | D6's lever table, including `C_fly`, the gate swing, α_bp and α_fn |
| ST.1, ST.2 | the ramp of D5 and the pre-charge |
| SOA.2 | D3 well selection, D8 grading, and D6's available charging bias |
| SOA.5 | equation 3's sizing ceiling and D3's transient allowances |
| AREA.1 | D6's lever table: capacitance against frequency |

## Appendix A — Derivations

### A.1 Output resistance of the two-phase doubler

The zero-parasitic reference uses one capacitor per phase, a large
`C_OUT` holding the output and resistive switches. In delivery the capacitor voltage approaches `VOUT − V_DRV`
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

**Including both plate parasitics.** Write `n` and `b` for the top and
bottom voltages of one branch, and `C` for its flying capacitance. The
node charges are

```text
q_n = (C + C_fn) n − C b
q_b = (C + C_bp) b − C n
```

With complete settling, delivery takes the branch from `(VIN, 0)` to
`(VOUT, V_DRV)`. The charge delivered is the decrease in `q_n`,
so `Q_del = C × D − C_fn × (VOUT − VIN)`. At finite settling use
these same charges at the actual phase endpoints. In each conducting
interval solve the two linear equations

```text
dq_n/dt = (V_top_supply − n) / R_switch
dq_b/dt = (V_driver − b) / R_drv
```

Recharge uses `(VIN, 0, R_N)` for the top supply, driver and switch.
Delivery uses `(VOUT, V_DRV, R_P)`. During each 4 ns handover isolate
the top plate (`q_n` constant). On return set `b = 0`. On pre-lift
set `n = VOUT + 50 mV` and obtain `b` from the conserved charge.
These prescribed endpoints assume the driver reaches each level in time.
Advance both conducting intervals for `T/2 − 4 ns` and repeat to the
periodic state. Subtract end-of-delivery `q_n` from its turn-on value
and multiply by `2 × f_clk` for the signed current into the held output.
This model uses constant resistances, ideal isolation and an unclipped
driver. It excludes gate feedthrough and reverse current during handover.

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

For the full-drive skip case, start with a fully recharged flying capacitor
and let the output capacitor charge at no load. Each coulomb transferred
lowers the flying voltage by `1/C_stage` V and raises the output by
`1/C_OUT,total` V. The initial difference `D` decays with time constant
`R_d × C_series`, where
`C_series = C_stage × C_OUT,total / (C_stage + C_OUT,total)`. Over interval
`t`, the charge is `C_series × D × (1 − exp(−t/(R_d × C_series)))`
and the output rise is that charge divided by `C_OUT,total`.
At N0, `D` = 2 × 3.30 − 5.00 = 1.60 V and 500 pF in series with
1.1 nF is 343.75 pF. Across 15.05 Ω for 20.83 ns the packet is 540.2 pC
and the rise is 0.491 V. The initial current is 1.6 V / 15.05 Ω ≈ 106 mA
and the output-switch drop is 106 mA × 5.05 Ω ≈ 0.54 V.

The regulated-rail, held-output reference uses
`Q_first = C_stage × D × (1 − x)`, the limit at large output capacitance.
At N0 with the 4 ns allowance,
`D` = 0.548 V and x = 0.107.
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

## Appendix B — Device screens and probes

B.1–B.6 are the earlier, uncommitted runs; their "≤ +300 mV" columns refer to
the withdrawn allowance and grade nothing. B.7 gives the committed
testbenches. B.8 supersedes the device values used for the sizing and
terminal-stress decisions with model checks enabled. B.9 tests an auxiliary
well rail. None is a simulation of the block.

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
`VIN` = 0 V) drew 0.617 A. This static probe covers the off state. B.5
exercises restart precharge.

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

| Stimulus | Driver command (time, voltage) | Output gate (time, voltage) | Peak drain minus well | ≤ 0 V | ≤ +300 mV |
|---|---|---|---|---|---|
| Full boost with delayed gate | (0,0), (1,0), (2,2.248) | (0,5), (4,5), (4.5,0) | **+466.6 mV** before turn-on | Fail | Fail |
| Staged boost | (0,0), (1,0), (2,1.81), (3.5,1.81), (4.5,2.248) | (0,5), (2.5,5), (3,0) | **+141.2 mV** at 4.61 ns | Fail | Pass |

At gate turn-on the staged drain was 21.9 mV above the well. The peak driver
current on the final ramp was 29.9 mA. Halving the 2 ps step to 1 ps gave
the same staged peak to 0.1 mV. Integrating current into the held 5 V
source over one nominal half-period (1 to 21.833 ns) gives **206.9 pC**,
9.4 pC short of the 216.2 pC required by the nominal charge budget. The
gate waveform has a separate ideal source. This initialized edge covers
only one transfer. Measure signed charge over both phases with actual
drivers, including turn-off, skips, startup and the high-line corners.

### B.5 Restart with the bottom plates held low

Use ngspice 47 with `sim/spiceinit`, the pinned library at `tt`,
27 °C and `VIN` = 3.30 V. Connect both cross-coupled branches, with
the B.4 geometry and 500/10/5 pF flying/bottom/top capacitances per
branch. Start both plates and flying nodes at 0 V. Connect each bottom
plate to ground through 10 Ω. Initialize the 1.1 nF output capacitor
to the listed pre-bias. For a held output, also connect an ideal source.

For the precharge interval, drive each output gate through 2 kΩ from
the command below. Use seconds, volts, ohms and amperes. Model the
forward make-up from `VIN` into `VOUT` with the last expression.

```text
r(t) = min(VIN − 0.050, 2e6 × t)
gate_i = VOUT − enable(t) × min(VOUT, max(0, 50 × (r(t) − n_i)))
I_makeup = min(0.018, max(0, (VIN − VOUT) / 6.8))
```

For this probe hold `enable` at 1 through 2.100 µs, ramp it to zero
over 5 ns and sample the handoff at 2.120 µs. Use Gear integration and
a DC operating point with the specified node voltages imposed by `.ic`. The peak below is the largest
signed drain-minus-well voltage of either output PMOS over the interval.
Results at 50 ps maximum step agree with 100 ps to within 0.1 mV.

| Initial output and external load | Both flying nodes at handoff | Output at handoff | Peak drain minus well |
|---|---|---|---|
| 4.10 or 5.00 V capacitor, 0 mA | 3.236 V | 3.301 V | −58.46 mV |
| 4.10 or 5.00 V capacitor, 10 mA | 3.232 V | 3.232 V | +0.07 mV |
| 4.10 V held, 0 mA | 3.237 V | 4.100 V | −863.27 mV |
| 5.00 V held, 0 mA | 3.237 V | 5.000 V | −1762.85 mV |

Both nodes are within 0.1 V of `VIN`, and the gates are within
0.1 mV of their wells at the sample. The probe ties each well to `VOUT`.
The unloaded capacitor case hands off 65 mV below its well and the loaded
one level with it, so neither meets D5's junction margin of 70 mV plus
sensing error. The held cases do. The loaded capacitor case exceeds the
0 V criterion by 0.07 mV and passes the proposed +300 mV allowance.
The make-up path and gate control
are behavioral. Issue #3 must check their implementation, gain, slew
and settling over PVT, then follow the first delivery through regulation.

**Fixed-kick control.** At 4.10 V initial output and no load, hold both
gates at their wells, disable make-up, and drive the plates through
the same 10 Ω with alternating 1.3 V pulses at 24 MHz. Use 1 ns linear
edges with 4 ns between one falling edge ending and the next rise.
The first drain exceeds its well by 0.300 V at 1.67 µs and the larger
peak reaches 0.475 V within 4 µs. B.4's gated delivery edge and this
off-gate kick exercise different switch states.

### B.6 Pre-charge well as the output crosses the input

Use ngspice 47, `sim/spiceinit`, and the pinned `tt` library at 27 °C.
Hold `VIN` at 3.30 V and ramp `VOUT` linearly from 3.20 to 5.00 V over
20 µs. Use ten parallel 100 µm pre-charge PMOS devices with drain at
`VOUT`, source at `VIN` and gate at the common well (off command).
Each 10 µm selector has its source on one rail, gate on the opposite rail
and drain on the well. All bodies share the well, all lengths are 0.5 µm
and only the device model capacitances load the well. Run the transient
from its DC operating point, then repeat with `.ic V(well)=3.30` applied
during the operating-point solve.

| Initial well voltage | Peak `VOUT − Vwell` | SOA.2 ≤ 0 V | Proposed ≤ +300 mV |
|---|---|---|---|
| 3.2585 V (DC operating point) | +305.8 mV | Fails | Exceeds by 5.8 mV |
| 3.3000 V (initialized at `VIN`) | +275.3 mV | Fails | Passes by 24.7 mV |

Halving the maximum timestep from 5 to 2.5 ns changed each peak by less
than 0.01 mV. The rails cross at 1.11 µs. The peaks occur at 8.15 and
8.31 µs, respectively. The full-converter startup peak remains open until
D8 captures the actual well history, rail slew and selector timing.

### B.7 Committed testbenches and reports

[`sim/probes/spec-0001/`](../../sim/probes/spec-0001/) holds netlists,
requests and `klt sim` reports. The netlists were rewritten from B.2–B.6.

| Probe | Result | Against the criterion |
|---|---|---|
| Off state (B.3) | 1.26 nA at `VIN` = 0 V, 0.97 nA at 3.3 V | agrees with B.3 |
| Two-phase staged delivery, N0, periodic (ideal gate sources, `VOUT` held at 5 V) | 421.1 pC per clock period, 210.6 pC per half-period: 10.11 mA at 24 MHz | **misses the sizing target**: 10.38 mA required, 2.6 % short; no OUT.1/OUT.2 grade |
| same run, drain minus well | +143.4 mV both phases | **fails** SOA.2 |
| Restart precharge, 10 mA (B.5) | +0.15 mV | **fails** SOA.2 |
| Restart precharge, 0 mA; held output | −58 mV; −863 mV and below | the two output-PMOS drain junctions stay ≤ 0 V; other junctions not measured, so no SOA.2 grade |
| Pre-charge well from the operating point, N0 (B.6) | +305.8 mV | **fails** SOA.2 |
| Pre-charge well, imposed initial well voltage | +275.3 mV | **fails** SOA.2 |

The two-phase stimulus per half-period, from its start (ns): driver 0 to
1.81 V over 1–2, to 2.248 V over 3.5–4.5, held, back to 0 over the first 1 ns
of the next half-period; output gate 5 to 0 V over 2.5–3, back over
19.8–20.3.

Device screen, single corners (source at `VIN`, `VOUT` = 5.0 V gate):

| Quantity | N0 | S1 (`ss`, 125 °C, 2.97 V) | S2 (`fs`, 125 °C, 2.97 V) |
|---|---|---|---|
| ρ_N, gate 5.00 V (kΩ·µm) | 9.59 | 7.91 | 8.17 |
| ρ_N, gate 5.1375 V | 7.12 | 6.87 | 7.03 |
| NMOS body junction at 0.3 V, per 100 µm | 0.47 nA | 0.034 nA | 0.034 nA |
| PMOS junction at 0.3 V, per 100 µm | 0.051 nA | 0.40 nA | 3.7 nA |

At a 5.00 V gate the screened ρ_N at S2 is 7.5 % above D6's 7.6 kΩ·µm
estimate; at 5.1375 V it is 7.5 % below. The gate moves between these during
a transfer, and D6's low-line rail shortfall (12.8 mV without plate
parasitics, 37.6 mV with them) has not been recomputed
with a time-varying resistance, so **low-line OUT.1/OUT.2 is not shown to
pass**. The NMOS junction current is lower at 125 °C than at 27 °C in this
model, which is not expected physically; do not rely on it. The P45 screens
for ρ_N, both junctions and the pre-charge well, and the low-line two-phase
run, have no results yet (see the probe README).

### B.8 Model-checked device characterization

[The binned decks and reports](../../sim/probes/spec-0001/README.md)
reproduce the B.1/B.2 bias points that the sizing and power budget use.
They use the pinned combined model library, ngspice 47, L = 0.5 µm and
W = 25 µm per finger, with `m=4` for 100 µm and `m=40` for 1 mm. Both
model cards cover 25 µm at this length. These runs complete with ngspice
model checks enabled and no `model_bin_range_preflight` warning. The
historical `w=100` screens used `ng_nomodcheck` and emitted that warning.
B.8 supplies the reproducible values below; it does not reproduce the
uncommitted source files or replace the historical P45 sample coverage.

| PVT point | NMOS ρ at gate 5.00 V | NMOS ρ at gate 5.15 V | NMOS ρ at gate 5.30 V | PMOS ρ at full 5.00 V drive | PMOS ρ at full 5.20 V drive |
|---|---:|---:|---:|---:|---:|
| `tt`, 27 °C, 2.97 V | 5.17 | 4.46 | 3.96 | 5.05 | 4.94 |
| N0 | 9.58 | 6.97 | 5.58 | 5.05 | 4.94 |
| `tt`, 27 °C, 3.63 V | 137.46 | 23.13 | 11.47 | 5.05 | 4.94 |
| S1 (`ss`, 125 °C, 2.97 V) | 7.92 | 6.80 | 6.01 | 6.51 | 6.35 |
| S2 (`fs`, 125 °C, 2.97 V) | 8.18 | 6.96 | 6.11 | 6.13 | 5.99 |
| S3 (`sf`, −40 °C, 3.63 V) | 48.11 | 11.76 | 6.77 | 4.26 | 4.17 |
| S4 (`ff`, −40 °C, 3.63 V) | 93.44 | 13.98 | 7.27 | 4.01 | 3.93 |

All resistances are kΩ·µm, measured at 50 mV across the channel. For the
NMOS, source is at `VIN` and body at ground. For the PMOS, source and body
are at the drive voltage and the gate is at 0 V. In a separate branch of
the same deck, force 36 mA from the higher PMOS terminal to the held 5.20 V
output, with gate at 0 V and well at 5.45 V:

| Point | Channel drop | Effective resistance | Higher p+ terminal minus well |
|---|---:|---:|---:|
| N0 | 179.9 mV | 5.00 Ω | −70.1 mV |
| S1 | 229.7 mV | 6.38 Ω | −20.3 mV |
| S2 | 217.1 mV | 6.03 Ω | −32.9 mV |
| S3 | 152.2 mV | 4.23 Ω | −97.8 mV |
| S4 | 143.5 mV | 3.98 Ω | −106.5 mV |

The static branch meets the D3 7.5 Ω budget at N0 and S1–S4. At S1 the higher terminal is 5.4297 V, with 70.3 mV to SOA.1 before
any switching allowance. The raised well has only 20.3 mV of DC margin to
SOA.2 at the same point. The test does not cover the switching transient,
rail tolerance or full P45.

The nominal gate sweep uses the highest centered slope of the current
magnitude on a 50 mV grid and extrapolates its tangent to zero current.
The intercepts are 0.854 V (NMOS) and 0.987 V (PMOS), compared with the
historical 0.855 V and 0.988 V. The corresponding 1 MHz AC test at 1.7 V
reads the imaginary gate current, divided by 2π·1 MHz and total width,
with 1 V AC amplitude. It gives 1.688 and 1.542 fF/µm. The source-tied
bodies in these tests do not represent the input NMOS body bias in the pump.

The junction branches leave the diffusion geometry at the PDK defaults,
like B.1/B.2. Multiplicity changes the equivalent junction current, even
where the channel resistance is close. At +0.30 V, nominal PMOS drain-well
current is 0.20 nA per 100 µm; it rises to 57.7 nA at +0.50 V. The same
+0.30 V test gives 3.75 nA at S2. These currents contextualize the 0 V
polarity criterion (specification §3.4). They cannot bound injected charge
or the latch-up threshold for a finished layout.

### B.9 Auxiliary well rail in transient fragments

The [delivery and precharge testbenches](../../sim/probes/spec-0001/README.md)
use a separate DC well source through 10 Ω into a 2 pF well node, with
explicit illustrative source/drain diffusion stripes. The staged delivery
uses the B.7 24 MHz timing and rail at N0 (2.248 V). At 3.63 V input it uses
2.120 V, the D3 rail cap at a 5.00 V held output. A DC solve with both
flying nodes initialized at 3.2 V establishes device charge before the
first edge. The output voltage and the clock and gate drives are ideal
sources. Signed output charge is integrated over each of the last two
complete periods of eight, which agree within 0.001 %. The junction peaks
cover the entire transient, including the first edge.

| Point | Well feed | Peak PMOS anode − well | Delivered charge × 24 MHz | SOA.2 in fragment |
|---|---:|---:|---:|---|
| N0 control | 5.00 V | +149.2 mV | 10.045 mA | fails |
| N0 auxiliary well | 5.45 V | −296.7 mV | 10.015 mA | passes |
| `tt`, 27 °C, 3.63 V control | 5.00 V | +176.6 mV | 12.681 mA | fails |
| `tt`, 27 °C, 3.63 V auxiliary well | 5.45 V | −268.4 mV | 12.666 mA | passes |
| S3 auxiliary well | 5.45 V | −233.6 mV | 13.775 mA | passes |
| S4 auxiliary well | 5.45 V | −247.5 mV | 13.547 mA | passes |

At 5.45 V feed the measured well range across the delivery runs was
5.425–5.480 V and the maximum measured feed current magnitude was 3.00 mA.
The largest measured gate-terminal magnitude was 5.182 V and the largest
source/drain-to-body reverse bias was 5.194 V. The reported well voltage
relative to the substrate stayed positive. At N0 the auxiliary-well
fragment falls **0.365 mA (3.5 %) short** of the required 10.380 mA gross
current. Its high-line points exceed that current in the held-output
fragment. The 5.00 V high-line control also exceeds it by letting the
flying node forward-bias the output-well junction. Under the strict
polarity condition that rise is unavailable with an output-tied well,
which is the constraint used in D6's fixed-bias estimate.

For the precharge PMOS, the well supply is established before a prescribed
0-to-5.20 V output ramp takes the terminal through the 3.30 V input. The
worst p+ bias is about −250 mV and the worst reverse body bias is 5.450 V.
This tests the well headroom during a rail crossing. The source forces the
output ramp, so this probe gives no pump inrush, settling or restart grade.
The driver, limiter, bias supply and controller need a schematic and their
own terminal audits before using these voltages in the complete block.

## Appendix C — Worked sizing example

Both columns use two branches with W_N = 1500 µm and W_P = 1000 µm each,
full gate swing, 4 ns reserved in each half-cycle and 10 µA for other
output-fed loads. The stacked estimate uses MiM −11 %, clock −20 %,
`R_drv` × 1.3, ρ_P × 1.44 and estimated ρ_N = 7.6 kΩ·µm. All tabulated
operating points assume the target 10 mA external load unless indicated.
The first table is the zero-parasitic transfer reference (equation 2).
The low-line column holds the output at the proposed SOA.5 ceiling to
screen the worst available drive for either output capacitance.

| Quantity | N0 | Stacked low line |
|---|---|---|
| `VIN`, `VOUT` used for sizing | 3.30 V, 5.00 V | 2.97 V, 5.20 V (SOA.5 ceiling) |
| `R_d`, `R_c` | 15.05 Ω, 16.39 Ω | 20.27 Ω, 18.07 Ω |
| `f_clk`, `C_stage`, charge and delivery aperture | 24 MHz, 500 pF, 16.83 ns | 19.2 MHz, 445 pF, 22.04 ns |
| x, y | 0.1068, 0.1283 | 0.0869, 0.0645 |
| capacitive floor, modeled `R_out` | 41.7 Ω, **52.78 Ω** | 58.5 Ω, **68.12 Ω** |
| `I_gate`, total `I_del` | 0.370 mA, **10.380 mA** | 0.308 mA, **10.318 mA** |
| `D = I_del × R_out`, `V_DRV` | 0.548 V, 2.248 V | 0.703 V, 2.933 V |
| `Q_cont`, `e_0`, peak channel current, on-state `V_sd` | 216.2 pC, 0.484 V, 32.2 mA, 162 mV | 268.7 pC, 0.661 V, 32.6 mA, 237 mV |
| Rail limit (equation 3), margin to required rail | 2.450 V, +202 mV | 2.920 V, −12.8 mV |
| 15 mA external, extrapolation before clipping | `D` = 0.812 V, 47.7 mA peak | `D` = 1.043 V, 48.4 mA peak |

The 15 mA extrapolations exceed the 0.75 V rail cap and the 36 mA current
limit, so neither is a feasible operating point. The zero-parasitic
10 mA channel peaks leave only 3.4–3.8 mA to that limit for simultaneous parasitic
charging and variation. If a ramp clips or needs more than 4 ns, measure
the net packet and recompute headroom. The nominal and low-line columns
use a constant on-resistance. D6 treats high line separately.

**Periodic plate-charge calculation (A.1).** Use the same stacked
geometry, 13 Ω driver, 7.272 Ω output switch and 5.067 Ω input switch.
At 19.2 MHz, each conducting interval is 22.04 ns. The gross target
includes the output-gate and auxiliary currents. For the clock crossing
recompute the gate current at each frequency. Reproduce these numbers and
the A.3 first packet with
[`python3 sim/probes/spec-0001/sizing.py`](../../sim/probes/spec-0001/sizing.py).

| Stacked low line | Zero plate parasitics | 8.90 pF bottom, 4.45 pF top per branch |
|---|---|---|
| Delivered at the 2.920 V rail limit (10.318 mA required) | 10.129 mA | 9.767 mA |
| Rail required at 19.2 MHz | 2.9328 V | 2.9576 V |
| Rail limit minus required rail | −12.8 mV | **−37.6 mV** |
| Low-frequency crossing at the rail limit | 19.939 MHz | **21.764 MHz** |

At 19.2 MHz the model with both parasitics is short by 550 µA, or
14.3 pC per delivery. Issue #3 must measure the delivered and required
charge per branch, the output peak above the mean and the driver-rail
margin with a freely moving output.

For the nominal power budget both external loads run every cycle at 24 MHz.
Total delivered currents are 5.380 and 10.380 mA. With 10 pF bottom and
5 pF top per branch, A.1 gives rails of 2.002 and 2.267 V. The gate and
auxiliary rows translate internal output current to input power, so the
charge-cost row uses external load only.

| Term at VIN | 5 mA | 10 mA | Basis |
|---|---|---|---|
| Output-switch gates | 2.439 mW | 2.439 mW | 2 × 1000 µm × 1.54 fF/µm × 5 V × 24 MHz = 0.3696 mA from `VOUT` (1.848 mW there), charged at 2 × `VIN` |
| Other output loads | 0.066 mW | 0.066 mW | 10 µA × 2 × `VIN` |
| Input-switch gates | 0.804 mW | 0.910 mW | `VIN` × 2 × 1500 µm × 1.69 fF/µm × `V_DRV` × 24 MHz |
| Driver and level-shifter gates on VIN side | 0.620 mW | 0.620 mW | switching allowance at 24 MHz, scaled with active frequency |
| Bottom-plate parasitic | 3.171 mW | 3.591 mW | `VIN` × 0.02 × 1 nF × `V_DRV` × 24 MHz |
| Flying-node parasitic | 1.586 mW | 1.795 mW | same with α_fn = 0.01 |
| VIN-domain controller bias | 0.660 mW | 0.660 mW | 0.2 mA × 3.3 V |
| **`P_fixed`** (unrounded sum) | **9.346 mW** | **10.082 mW** | allowed 8.667 and 17.333 mW |
| External charge cost | 33.000 mW | 66.000 mW | 2 × `VIN` × `I_LOAD` |
| `P_OUT / P_IN` | **25 / 42.346 = 59.0 %** | **50 / 76.082 = 65.7 %** | external output power and input power at `VIN`, in mW |

The 0.370 mA output-gate load multiplies a differential capacitance
(1.542 fF/µm, read at 1.7 V) by the full 5 V swing. It is a
constant-capacitance estimate, and so are the `P_fixed` and efficiency
figures that include it. Issue #3 measures the actual charge per
transition by integrating supply current.

Report `VREF` power beside `P_IN` under EFF.1. At its proposed 20 µW
allocation the combined input budget is 42.366 mW at 5 mA and 76.102 mW at
10 mA. These estimates exclude implementation overhead for a new well
rail. Measure both supplies and include any derived well-rail power at the
`VIN` pin in the realized circuit.

Areas: `C_fly` 0.50 mm², `C_OUT` 0.05 mm², MiM total 0.55 mm²; the
switches, drivers, wells and controller are estimated below 0.10 mm² and sit
beside the MiM, not under it (D7), so AREA.1 has 0–0.05 mm² of margin for
guard rings, spacing and power routing.
The 162 and 237 mV on-state rises above are conditional RC estimates.
The entire-edge SOA test and the measured nominal edge are in D3 and B.4.

Every figure in this appendix is an analytical estimate. None is a
simulation of the block.
