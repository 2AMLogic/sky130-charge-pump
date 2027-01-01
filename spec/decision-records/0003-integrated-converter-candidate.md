# 0003 — Integrated converter candidate and the first delivery

**Status** proposed. This record describes a design experiment under issue #3.
Record 0002 governs the specification rows. The nominal runs show blocking
device-stress misses.

**Date** 2026-12-31

## Topology choice

Use a two-phase cross-coupled power stage, a gated resistor-divider comparator,
a self-oscillating clock and separate regulated supplies for the main and
auxiliary bottom plates. Drive each main PMOS gate from the opposite flying
node during admitted pulses. Park it at the reservoir well during inhibition.
Precharge VOUT with an input-fed NMOS and disconnect its discharge path after
the falling-EN pulse. This permits independent tests of a freely moving
output, held-output reverse current and shutdown leakage using the same circuit.

The startup fragments in record 0002 showed that a PMOS selector supplied
from the largest observed drain voltage could still forward-bias its own
junction before it established the well. This candidate pumps the well with
NMOS rectifiers whose gates receive capacitive boost. Their bodies stay at
VSS. A separate input-powered kickoff lifts the well on EN. This topology
exchanges the PMOS selector's initial supply problem for auxiliary NMOS
reverse-bias, timing and leakage constraints. The well rises from its own
operating point, including in the 5 V prebiased test.

The captured legs have 754.51 pF each at nominal process. Record 0001 used
a 500 pF sizing example and found insufficient load delivery when main
parasitics were included. The larger bank, wider switches, roughly 25 Ω
series output resistance and larger reservoir constitute a single candidate.
The extracted 50 µm plate estimate supplies the bottom-plate allowance,
with an explicit 1% flying-node allowance throughout. The detailed dimensions
and the sheet hierarchy are in [the design notes](../../design/README.md).

## Measured consequences

At N0 the free, no-load 1 nF output reaches 5.094 V in the 10 µs cold-start
record at a maximum timestep of 0.25 ns. Its worst signed forward peak is
+0.268428 V on the internal NAND stack of the first main leg. At a 0.5 ns
maximum timestep the same junction reaches +0.254014 V. Both fail SOA.2.
In the 5 V prebiased restart the auxiliary plate driver reaches +0.104194 V
of drain/body forward bias. Auxiliary NMOS diffusion-to-body reverse bias
also crosses the SOA.6 limit. Holding VOUT at VIN + 0.8 V during the
precharge diagnostic produces a 5.527 V gate/source magnitude against
the 5.5 V SOA.1 limit. The sign of the voltage controls the grade,
including for junctions with a small BSIM4 body-current readback.

The separate series-ammeter diagnostic with 100 nF and 10 mA sees a first
admitted transfer over 1 mA at 3.412 µs. The well is at 5.312 V and the
output precharge path is still supplying 26.49 mA at that sample. The ring
period near 5 µs is 52.19 ns. The net transfer from the two PMOS branches
over that cycle is about 363 pC. These are startup samples with a changing
VOUT. The efficiency and steady-load windows have separate records.

The nominal 100 nF tests reach steady means of 4.561 V at 5 mA and
1.951 V at 10 mA. Both miss the 4.80–5.20 V band. Whole-block VIN-to-load
efficiencies are 51.30% and 28.88%, below the 60% target at both loads.
At the 5 mA output extrema, VOUT exceeds the 3.30 V gate and input biases.
The isolated precharge NMOS draws about 55 pA from VOUT at those DC biases.
At the 10 mA extrema it supplies 2.602–2.607 mA to VOUT. The steady
transients record pin energies. Determining how much charge each branch
delivers requires branch currents over the 200–300 µs window.
[DC deck](../../sim/converter/results/precharge-dc-20270101/precharge.spice) ·
[Signed currents](../../sim/converter/results/precharge-dc-20270101/ngspice.txt)

The free-output shutdown still draws 591.83 µA from VIN.
With VOUT held at 5 V, the block draws 26.41 µA from the held output in
powered shutdown and 5.004 µA after VIN collapses. During collapse, the
well-ready comparator’s output diffusion rises 1.0075 V above its well
at the end of the 100 ns VIN fall. A correction confined to the main
switch wells would leave this separate control-circuit violation.

## P45 results

The first 10 µs from 0 V, three prebiases around the precharge threshold,
VIN + 0.8 V and 5 V show forward-biased junctions at all 45 points for
each initial voltage. From 0 V, SOA.1 is unmet at 22 of 45 points, and
SOA.6 at 36 of 45, including eight at −40 °C (`tt_-40c_3.30v` among them).
The output peaks at 6.727 V.
That same start exceeds the proposed SOA.4 plate bound at 17 of 45 points,
reaching 6.727 V on the output capacitor and 6.514 V on the well reservoir.
Across all six starts, 27 distinct PVT points miss SOA.1 and 18 miss SOA.4.
The 13 completed hot shutdown points draw 437–716 µA.
At 10 mA, 15 of 45 steady points are measured across
both backends — 14 on the fleet plus the identical local `tt_27c_3.30v` point —
12 miss the mean-voltage band and 30 are unmeasured.

## Disposition

The observed violations rule out this revision for qualification. The
two main banks alone require 0.750 mm² of drawn MiM plate, which also
rules out fitting the present bank sizing inside the proposed 0.65 mm²
macro. The body-junction problem includes auxiliary and logic devices in
addition to the delivered output switches. A replacement needs an
integrated, self-biased startup and collapse test, followed by the complete
D8 and P45 evidence. It also needs an output overvoltage limit at high line. The four-terminal PFET has no separate
n-well/substrate current in the pinned model. A physically supported
well-current model or measurement remains open for that D8 quantity.

The [record index and reductions](../../sim/converter/RESULTS.md) distinguish
free output, held output and intentionally faulted designs. The block
stage is `spec`; the layout and silicon grades remain open.
