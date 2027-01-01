# 0004 — All-NMOS pumped path and a rail-defined output limit

**Status** proposed. This record describes a design revision under issue #50.
It changes no specification row or bound. Record 0002 still governs the
ratified rows.

**Date** 2027-01-01

**Follows** [record 0003](0003-integrated-converter-candidate.md), whose
disposition asks for a self-biased start-up and an output overvoltage limit
at high line.

## Context

The candidate in record 0003 forward-biased junctions at every P45 point and
every start condition, peaked at 6.727 V, and drew 437–716 µA in hot
shutdown. Its output switches are PMOS in a pumped n-well. That well must
lead every p+ node it holds from the first nanosecond, and it is itself
charged by the circuit it protects.

## Decisions

**1. NMOS output and input switches.** An n+ node above VIN in the grounded
substrate is reverse-biased by construction, so no start-up sequence has to
establish a well for these switches first. The cost is a boosted gate for each
switch. An auxiliary bank and a level shifter supply it, and its coupling to
the output switch passes only through MiM capacitors and poly resistors, which
have no junctions.

One pumped n-well remains in each leg. The level-shifter PMOS `bp` has its
source and well tied together at `aw`. A VREF-gated NMOS feeds this node from
VIN through the start of enable. A short poly resistor connects it to the
auxiliary top plate `a`. The drop across that resistor gives the well a head
start while `a` is discharged and the driver output `b` is free. SOA.2 requires
`b` ≤ `aw` at the drain and `aw` ≥ VSS against the substrate. The 1 nF
start-up runs check both conditions from time zero. The first fails in leg 2
when starting into 100 nF (see Open).

This decision replaces the PMOS output switch of record 0001 D2 and, with it,
the highest-potential well of D3. D3 also rejected an NMOS pre-charge, because
the first transfer would overdrive a PMOS output switch whose well sits at VOUT.
Here the pre-charge is NMOS, and the output switch has no well to overdrive.

**2. Limit VOUT through the plate rail.** The rail amplifier holds
VIN + `vpr` near 5.1 V, the ideal unloaded estimate. Switching the output
gate can couple charge into VOUT, so SOA.5 checks the transient peak directly.
This keeps the regulated driver rail of record 0001 D4 and drops its
hysteretic skip loop. A skip comparator acts only after the output has crossed
its threshold, and one more packet of charge can follow. Without VOUT feedback
the full output resistance appears in the load line. The clock keeps running
with EN high, so switching losses persist even at no load.

**3. Keep resting nodes off the rails.** SOA.2 is 0 V with no allowance, and
a node resting at a rail is pushed past it by the first coupled edge. Logic
runs about 0.1 V inside VIN and VSS. Enable-edge injection and small standing
offsets cover the nodes that switched logic cannot. The cost is a standing
current of a few tenths of a microamp in shutdown, which counts against SD.1.

**4. Switches off at rest.** Decisions 1 and 4 replace the sequence in
record 0001 D5 for this candidate. It uses NMOS pre-charge and omits the
switched flying-node pull-downs and the VOUT discharge one-shot.
The output-switch gates are emptied in shutdown.
In the first revision they rested near VOUT. A prebiased restart then charged
the discharged flying capacitors through switches that were already on, and a
level-shifter junction went forward at every P45 point
([5.0 V start](../../sim/nmos-pump-start-charged/records/20270101-073344-e5dbece.md),
[VIN − 0.10 V start](../../sim/nmos-pump-start-threshold/records/20270101-073334-e5dbece.md)).

**5. Separate name and evidence.** The new design is
[`design/nmos_pump/`](../../design/nmos_pump/README.md) and its runs are
`sim/nmos-pump-*`. The first candidate and its records stay as they are.

## Alternatives set aside

- A larger or earlier kickoff for the pumped well. It changes the size of
  the forward bias but leaves a window in which the well follows its loads.
- A passive clamp on VOUT. It bounds the peak only by conducting, and it adds
  a shunt path to the load budget and the shutdown budget. Not simulated.

## Evidence

The checked-in netlist passes SOA.1, SOA.2, SOA.3, SOA.6 and the proposed SOA.5
at all 45 P45 points from each of the six starting voltages, with 1 nF on VOUT
and VREF at its nominal 1.200 V.
Shutdown current passes the proposed SD.1 at all 20 graded points. The
[experiment notes](../../sim/nmos-pump/README.md) link the records.

The [endpoint records](../../sim/nmos-pump/README.md#vref-endpoints)
use the same 10 µs, no-load start-up screen and initial conditions.
At 1.212 V, 11 of 270 traces exceeded the proposed 5.20 V ceiling.
The highest peak was 5.212937 V at fs, 125 °C and 3.63 V.
At 1.188 V, all 45 points from 0 V passed, with a peak of 5.117125 V.
The five prebiased starts at 1.188 V remain unverified.
All recorded endpoint traces pass SOA.1, SOA.2, SOA.3 and SOA.6.
These screens do not establish a pass across the IN.3 tolerance.

In the two start-up runs of the first revision SOA.2 failed at every point.
Decision 4, the larger plate reservoir and the larger enable-edge capacitors
answer those failures and the smaller ones found after them.

The next bench held the driver drains `b` at 0 V in the DC solution, masking
forward bias when the wells were tied directly to `a`. The superseding runs
discharge the flying gates `go` instead, measure all six initial top-plate
voltages and test the separate well bias of decision 1.

## Open

Issue #3 has to resolve three failures. The 100 nF extrema in the first two come from
the [shutdown record](../../sim/nmos-pump-off/records/20270101-104622-47ed7f8.md),
which starts into 100 nF and then drops EN. Local single-corner probes, which
are not recorded evidence, show when each one happens. The
[experiment notes](../../sim/nmos-pump/README.md#device-stress-in-the-shutdown-run)
have the details.

- **Starting into 100 nF breaks SOA.1 and SOA.2.** The plate switches see up to
  1.00 V of forward bias and 5.85 V from gate to source. The drain of `bp` in
  leg 2 goes up to 43 mV above its well, at all 45 points.
- **The falling EN edge breaks SOA.1, SOA.2, SOA.6 and proposed SOA.4.**
  The driver output `gn` goes as far as 0.554 V below VSS and other driver
  and clock nodes as far as 0.373 V below VSS. At fs, 27 °C, 3.63 V,
  `gb` reaches 5.518073 V. Both MiM capacitors `Xcgb` and `Xjgb` see that
  voltage across their plates, above 5.5 V. The peak depends on timestep.
  At a 1 ns step the probes give 5.403 V with 100 nF and 5.635 V with 1 nF.
  No recorded run covers this edge with 1 nF.
- **SOA.5 fails at the upper end of IN.3.** At 1.200 V the worst peak
  of 5.165 V leaves 35 mV of margin. At 1.212 V the worst recorded peak
  exceeds the unchanged 5.20 V ceiling by 12.94 mV. Issue #3 must resolve
  this overvoltage before the rail limit can cover the full ±1 % tolerance.

The [nominal VREF traces](../../sim/nmos-pump/results/20270101-free-driver/conditions.csv)
show up to 128.5 mA drawn at VIN (sf, −40 °C, 3.63 V, VOUT initially 0 V).
That instantaneous peak cannot grade ST.2. The proposed 50 mA limit applies
to the maximum **100 ns moving average**. Issue #3 must measure it, check
convergence of the signed junction and falling-edge peaks, and test SD.2
discharge with only the on-die capacitor. The shutdown-current bench uses
100 nF and cannot establish the discharge time. NC-3, NC-5 and NC-8 need
controls suited to the new regulator, well and off-state switches.

Decision 2 covers unloaded start-up only. Issue #3 must reconcile the
pulse-skipping regulator in [specification §1](../target-spec.md#1-block-function-and-interface)
and the [§5 divider and comparator allocation](../target-spec.md#5-regulation-budget-and-the-dropout-screen)
with a rail loop that never senses VOUT. The
[capacitor estimate](../../design/nmos_pump/README.md#load-sensitivity)
alone predicts 463–650 mV of droop at 10 mA under the two sizing assumptions.
OUT.1 and OUT.2 remain open pending the loaded P45 sweeps. Report the full
0–10 mA change in mean VOUT separately for REG.2. Its proposed 25 mV budget
allows an effective slope of only 2.5 Ω. If the pump cannot meet that budget,
the rail loop needs VOUT feedback. Issue #3 also keeps ripple, efficiency,
settling, VIN collapse, R/C skews and mismatch.
