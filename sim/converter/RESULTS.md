# Integrated converter measurements

**The candidate fails the ratified SOA.1, SOA.2 and SOA.6 screens.**
Every one of the 45 points has a forward-biased junction in the first 10 µs.
Hot, high-line corners reach 6.84 V gate/source, 7.21 V reverse body and a
6.73 V output peak.
The block remains at the specification stage.

## P45 fleet runs

These runs follow the nominal records below and supersede their statements that
no converter fleet result exists. All used the fleet backend with the pinned
ngspice 47 and SKY130A revision. SOA counts are corners with at least one
miss. SOA.2 is graded at 0 V. Every observed MOSFET is a 5 V device (SOA.3).

### First 10 µs after enable, 45 points each

No load, 1 nF external, 1.200 V at VREF, 0.25 ns maximum step.

| Initial VOUT | Corners failing SOA.1 / .2 / .6 | Worst forward (V) | Max. gate/source (V) | Max. reverse body (V) | VOUT peak, highest (V) | Corners above 5.20 V |
|---|---|---:|---:|---:|---:|---:|
| [0 V](../converter-start-p45-zero-0ma-1nf-half/records/20261231-215507-19c55fb.md) | 22 / 45 / 36 | 0.519 | 6.837 | 7.209 | 6.727 | 13 |
| [VIN − 0.11 V](../converter-start-p45-below-0ma-1nf-half/records/20261231-220248-3b1efa5.md) | 25 / 45 / 36 | 0.549 | 6.834 | 7.210 | 6.724 | 13 |
| [VIN − 0.10 V](../converter-start-p45-threshold-0ma-1nf-half/records/20261231-221146-3b1efa5.md) | 25 / 45 / 36 | 0.578 | 6.822 | 7.211 | 6.723 | 13 |
| [VIN − 0.09 V](../converter-start-p45-above-0ma-1nf-half/records/20261231-225838-3b1efa5.md) | 24 / 45 / 36 | 0.576 | 6.824 | 7.211 | 6.725 | 13 |
| [VIN + 0.8 V](../converter-start-p45-high-0ma-1nf-half/records/20261231-232334-3b1efa5.md) | 27 / 45 / 36 | 0.602 | 6.812 | 7.211 | 6.697 | 15 |
| [5.0 V](../converter-start-p45-charged-0ma-1nf-half/records/20261231-223516-3b1efa5.md) | 19 / 45 / 35 | 0.890 | 6.518 | 7.207 | 5.994 | 9 |

[0 V reduction](results/p45-start-zero/conditions.csv) ·
[other pre-bias and shutdown reductions](results/p45-prebias-off/conditions.csv) ·
[VIN + 0.8 V reduction](results/p45-prebias-high/conditions.csv)
(junction, stress and observation CSVs are gzip-compressed beside them).

### Powered shutdown leakage

| Points | Completed | VIN mean draw | Proposed limit | Grade |
|---|---:|---:|---:|---|
| [Five processes, 27 °C, 3.30 V](../converter-off-p5/records/20261231-223808-3b1efa5.md) | 5 / 5 | 556.7–625.4 µA | 1 µA | unmet |
| [125 °C, five processes, three VIN](../converter-off-hot/records/20261231-224941-3b1efa5.md) | 13 / 15 | 436.7–715.8 µA | 5 µA | unmet on completed points; record is `error` |

The two missing hot points (tt at 2.97 V, ss at 3.30 V) were killed by the
worker's memory limit. No reduction grades that record.

### Full load, 10 mA and 100 nF external

Each process is a separate nine-point record. All four carry an `error`
verdict because concurrent ngspice processes exceeded the worker's memory.
The ss slice was refused for fleet capacity, and a one-job-per-point retry
was refused because its serial time bound exceeds the fleet's one-hour ceiling.
**The fleet completed 14 of 45 points.**

| Process | Temperature (°C) | VIN (V) | Mean VOUT (V) | Ripple (mV) |
|---|---:|---:|---:|---:|
| ff | -40 | 3.63 | 2.101 | 0.1 |
| ff | 27 | 3.63 | 2.287 | 0.2 |
| ff | 125 | 3.63 | 4.977 | 154.0 |
| fs | -40 | 3.30 | 1.619 | 0.0 |
| fs | -40 | 3.63 | 1.944 | 0.1 |
| fs | 27 | 3.63 | 2.180 | 0.2 |
| fs | 125 | 3.63 | 4.978 | 175.3 |
| sf | -40 | 3.63 | 2.109 | 0.0 |
| sf | 27 | 3.30 | 2.036 | 0.2 |
| sf | 27 | 3.63 | 2.105 | 0.1 |
| sf | 125 | 3.63 | 2.375 | 0.2 |
| tt | -40 | 3.63 | 2.012 | 0.0 |
| tt | 27 | 3.63 | 2.097 | 0.2 |
| tt | 125 | 3.63 | 4.930 | 1.5 |

Records: [tt](../converter-steady-p45-zero-10ma-100nf/records/20261231-220233-19c55fb.md) ·
[ff](../converter-steady-p45-zero-10ma-100nf/records/20261231-220620-19c55fb.md) ·
[fs](../converter-steady-p45-zero-10ma-100nf/records/20261231-222002-19c55fb.md) ·
[sf](../converter-steady-p45-zero-10ma-100nf/records/20261231-222844-19c55fb.md)

OUT.1 and OUT.2 are unmet on 11 of the 14 fleet points. The nominal
`tt_27c_3.30v` point recorded below runs the identical frozen netlist, analysis
and measurements and is absent from those 14, so across both backends 15 of 45
points are measured, 12 of them miss the mean-voltage band, and 30 remain
unmeasured. The three in-band means are all hot at 3.63 V, and two of those
(ff, fs) exceed the 60 mVpp OUT.3 target.

The 0 V startup stress also misses the proposed SOA.4 MiM plate bound at 17 of
45 corners, up to 6.727 V on the output capacitor `xdut.xout` and 6.514 V on
the well reservoir `xdut.xwell.xreservoir`
([stress](results/p45-start-zero/stress.csv.gz)). All six paired controls in
that reduction (NC-3 to NC-8) are graded `unverified (missing or invalid
measurement)` in [controls.csv](results/p45-start-zero/controls.csv); NC-7, the
stuck-on-precharge control, is among them.

## First 10 µs after enable at N0

The freely moving output has 100 pF on die and 1 nF external, with zero
external load and VREF at 1.200 V. These measurements cover startup through
10 µs. ST.1 has a longer observation window.

| Initial VOUT | Maximum step | Well at half VIN on EN | VOUT at 10 µs | VOUT peak | Worst anode − cathode | Junctions above 0 V / observed |
|---|---:|---:|---:|---:|---:|---:|
| 0 V | 0.5 ns | 1.87316 V | 5.07256 V | 5.10953 V | +0.254014 V | 28 / 376 |
| 0 V | 0.25 ns | 1.87309 V | 5.09365 V | 5.11021 V | +0.268428 V | 27 / 376 |
| [3.19 V](../converter-start-n0-below-0ma-1nf-half/records/20261231-180211-0a77d53.md) | 0.25 ns | 3.19071 V | 5.07959 V | 5.09266 V | +0.255926 V | 21 / 376 |
| [3.20 V](../converter-start-n0-threshold-0ma-1nf-half/records/20261231-180258-0f4dc99.md) | 0.25 ns | 3.20071 V | 5.08548 V | 5.09247 V | +0.215291 V | 20 / 376 |
| [3.21 V](../converter-start-n0-above-0ma-1nf-half/records/20261231-180349-0f4dc99.md) | 0.25 ns | 3.21071 V | 5.08673 V | 5.09235 V | +0.258397 V | 22 / 376 |
| [4.10 V](../converter-start-n0-high-0ma-1nf-half/records/20261231-180437-31172a8.md) | 0.25 ns | 4.10069 V | 5.08051 V | 5.08051 V | +0.257842 V | 23 / 376 |
| 5 V | 0.25 ns | 5.00063 V | 5.07156 V | 5.07156 V | +0.104194 V | 13 / 376 |

The peak on the tighter cold start occurs at 5.750585 µs on
`xdut.xleg1.x_na` from substrate to source. The BSIM4 `ibs` branch reads
+17.18 pA at that sample. The same node also serves as the drain of the
lower stacked NMOS. With 5 V prebias the worst peak occurs in the auxiliary
plate driver at 0.518044 µs. The inventory contains 151 MOSFETs and
376 signed junction measurements, of which 74 n-well/substrate currents
lack a corresponding branch in the four-terminal device model.

[Cold start, 0.5 ns](../converter-start-n0-zero-0ma-1nf/records/20261231-171404-7de0305.md) ·
[Cold start, 0.25 ns](../converter-start-n0-zero-0ma-1nf-half/records/20261231-171404-7de0305.md) ·
[5 V restart](../converter-start-n0-charged-0ma-1nf-half/records/20261231-171404-7de0305.md)

## Handoff and held-output diagnostics

With a freely moving 100 nF output and 10 mA load, the first admitted
main-switch transfer over 1 mA occurs at 3.412474 µs. The well is at
5.31176 V, the two flying nodes are at 2.38193 V and 3.75714 V, and the
precharge path still contributes 26.494 mA. The well reservoir has acquired
1.037 nC since the initial solution. One measured clock cycle after 5 µs
lasts 52.191 ns. The legs deliver net charges of 176.86 pC and 186.39 pC
during that cycle. VOUT reaches 1.84488 V by 10 µs in this loaded startup.
[Loaded handoff](../converter-handoff-n0-loaded/records/20261231-172806-5b30d80.md)

| Held VOUT | Minimum precharge branch current | Peak total draw from held output source | Admitted transfer above 1 mA | Max. gate/source magnitude |
|---|---:|---:|---|---:|
| 4.10 V | −6.834 nA | 8.728 mA | observed | 5.52730 V |
| 5.00 V | −4.033 nA | 57.08 µA | absent through 10 µs | 5.44994 V |

The precharge ammeter measures positive current toward VOUT. The held-pin
current includes all paths connected to the externally held output. The
`delivery_seen` flag excludes a fallback final sample when no delivery
crossing exists.
[4.10 V held](../converter-handoff-n0-held-high/records/20261231-172806-5b30d80.md) ·
[5.00 V held](../converter-handoff-n0-held-5v/records/20261231-172806-5b30d80.md)

## Provenance

The circuits were exported from xschem 3.4.7, with ngspice 47, Gear
integration, the KLU solver, and SKY130A `SOURCES` line
`open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`. The combined
`libs.tech/combined/sky130.lib.spice` SHA-256 is
`48de7c677e2c6e7d09b2559279de9f818be71010a4aa933d728eb4db3b133c84`.
Each record carries its own frozen manifest and netlist hashes, PVT identity
and toolchain verdict. Concurrently generated evidence can set the harness's
working-tree dirty flag. The hashes identify the measured inputs.

The batch generator produced 45 distinct P45 identities and both S1 R/C
skews for 10 mA, 100 nF and 1.200 V at VREF. The first builder runtime had no
batch submission profile, so that inventory records zero fleet submissions.
The P45 fleet runs above came later. S1 R/C skews and the two seeded mismatch
populations with their controls remain outstanding.
[Batch request inventory](results/request-20261231-180423/inventory.csv)

## Powered shutdown at nominal input

After 200 µs of enabled operation into a free 100 nF external capacitor,
EN fell in 10 ns. The final 100 µs of the following 1 ms had **591.833 µA**
mean VIN draw. This misses the proposed SD.1 limit of 1 µA at N0. Mean VOUT
in that interval was 4.71438 V. SD.2 discharge uses a different load.
[Free nominal shutdown](../converter-off-n0/records/20261231-171949-76ae3af.md)

A separate equilibrium diagnostic held EN low from the initial DC solve,
left VOUT free and supplied the same 100 nF external capacitance. VOUT
settled to 1.683543 V and VIN supplied 610.238 µA. The direct VIN feed to
the driver-rail circuit took 437.914 µA, the logic supply PMOS took
142.673 µA, the well block took 18.399 µA and the logic foot-bias divider
took 11.246 µA. Summing every signed feed reconciled to pin draw within
3.30 pA. The two largest paths account for 95.14% of the static draw.
The SD.1 grade above uses the EN-fall record. A prior equilibrium attempt
lacked the physical VIN trace after the series meters were inserted.
[Complete equilibrium record](../converter-off-equilibrium-n0/records/20261231-184702-774ee5d.md) ·
[Incomplete first extraction](../converter-off-equilibrium-n0/records/20261231-184302-90af90f.md)

Five earlier supplementary attempts ended with simulator interruption during
local memory pressure and carry an error verdict. They contribute zero
completed conditions. Any repeated experiment retains the earlier bundle
and names it as superseded.
[NC-5](../converter-nc5-n0/records/20261231-171949-76ae3af.md) ·
[VIN collapse](../converter-collapse-n0/records/20261231-171949-76ae3af.md) ·
[NC-8](../converter-nc8-n0/records/20261231-171949-76ae3af.md) ·
[100 kΩ baseline](../converter-off-load-n0/records/20261231-172248-76ae3af.md) ·
[NC-7](../converter-nc7-n0/records/20261231-172248-76ae3af.md)

The first settling and hard-start attempts reached 5.179 and 97.430 µs
respectively before ngspice reported a timestep error. Neither reached the
300.005 µs endpoint. The first lossless-LTRA retry reached 300.005 µs. Its 5.212481 V steady
mean and 5.212496 V peak exceed the proposed regulation band and ceiling.
The final sample was outside the band, so it has no qualifying settling
time. A repeated-pulse test exposed drift in the former method of
integrating the difference of instantaneous and delayed current. The
reducer excludes that inrush value from control grading. The replacement
differences accumulated input charge across the window. A 52.191 ns pulse
train with a known 36.500 mA moving-mean peak measured 36.5015 mA in both
the first and last microseconds of a 300.005 µs Gear transient with the
replacement observer. The earlier observer gave −35.0284 mA in the last
microsecond. [Recorded observer comparison](results/inrush-20261231-1831/comparison.csv)
[First complete settling trace](../converter-settling-n0-zero-0ma-1nf/records/20261231-180248-0f4dc99.md)
[First settling attempt](../converter-settling-n0-zero-0ma-1nf/records/20261231-175252-986c38f.md) ·
[First hard-start attempt](../converter-nc4-n0-zero-0ma-1nf/records/20261231-175332-986c38f.md)

The matching hard-start run using the cumulative observer was stopped
after its calibration failed. Its record carries an error and contributes
zero graded points. The corrected startup pair uses a 0.25 ns maximum step.
[Superseded hard-start observer](../converter-nc4-n0-zero-0ma-1nf/records/20261231-180653-3d59e6e.md)

Two baseline launchers stopped before ngspice returned when the local queue
was reordered. Their frozen inputs and incomplete markers have no numerical
result. [Divider baseline attempt](../converter-nc6-active-n0/corners/20261231-182033-7f74a2a/INCOMPLETE) ·
[Shutdown baseline attempt](../converter-off-load-n0/corners/20261231-183114-98bfba9/INCOMPLETE)

## Harness controls

NC-1 at `tt`, 27 °C and 3.30 V detected all nine expected planted
device/metric violations beside the smoke deck's known startup violation.
[Harness verdict](results/nc1-20261231-173125/harness.txt) ·
[Raw simulator output](results/nc1-20261231-173125/ngspice.txt) ·
[Composed deck](results/nc1-20261231-173125/tt_27c_3.30v.spice)

NC-2 ran the harness self-test on the original bring-up netlist at 27 °C
and 3.30 V. The output peaks at the normal `tt` and `ff` sections were
5.170996 V and 5.119281 V. Sabotaging section selection made both peaks
5.170996 V and collapsed the process sensitivity. These four diagnostic
points verify NC-2. The frozen control manifest and digest table identify
the inputs and outputs. [Harness verdict](results/nc2-20261231-180338/selftest.txt) ·
[Section selection and peaks](results/nc2-20261231-180338/vout-peaks.csv)

NC-5 tied only the first leg’s output-switch well to VIN. The largest
steady source-minus-well voltage was −1.109250 V. The baseline’s maximum
over the entire transient was −1.771092 V. The planted connection produced
no positive source-well bias at this load, so NC-5 remains unverified.
The fault variant’s 1.904197 V output mean is below VIN.
[NC-5 steady well probe](../converter-nc5-n0/records/20261231-180652-3d59e6e.md)

## Steady load and efficiency at N0

These runs use the unforced output, 100 nF external, 1.200 V at VREF,
3.30 V VIN, 27 °C and the `tt` section. Both finished the 100 µs window
beginning 200 µs after the EN midpoint. The proposed OUT.1 mean band is
4.80–5.20 V and EFF.1 requires at least 60% at both loads.

| External load | Minimum / mean / maximum VOUT (V) | Peak − mean | Ripple | VIN charge | Input / load energy | EFF.1 |
|---|---|---:|---:|---:|---:|---:|
| 5 mA | 4.559640 / 4.560631 / 4.560885 | 0.254 mV | 1.245 mV | 1.346906 µC | 4.444790 / 2.280316 µJ | 51.303%, unmet |
| 10 mA | 1.951135 / 1.951281 / 1.951383 | 0.103 mV | 0.248 mV | 2.047391 µC | 6.756391 / 1.951281 µJ | 28.881%, unmet |

Both means miss OUT.1. The 10 mA result also misses OUT.2. The efficiencies
use total VIN energy and external load energy at these measured voltages.
At 10 mA the ripple is below the 60 mVpp OUT.3 target at this condition,
while its mean is 2.849 V below the bottom of the regulation band. Mean
VREF current into the block was −4.686 nA at 5 mA and −3.102 nA at 10 mA,
or −5.623 and −3.723 nW of reference-pin power respectively. EFF.1 uses
the integral of total VIN charge times mean VIN for its denominator.
[5 mA record](../converter-steady-n0-zero-5ma-100nf/records/20261231-171404-7de0305.md) ·
[10 mA record](../converter-steady-n0-zero-10ma-100nf/records/20261231-171404-7de0305.md)

A separate DC test uses the captured 240 µm precharge NMOS with VIN and EN
at 3.30 V, VSS at 0 V, and VOUT held at each recorded steady minimum and
maximum. At the 5 mA extrema it draws about 55 pA **from** VOUT. At the
10 mA extrema it supplies 2.602–2.607 mA **to** VOUT. Determining the
precharge and switched-stage contributions to steady load energy requires
their branch currents throughout the same 200–300 µs window.
[Pinned-model DC deck](results/precharge-dc-20270101/precharge.spice) ·
[ngspice output](results/precharge-dc-20270101/ngspice.txt)

## VIN collapse with VOUT held at 5 V

At nominal temperature and process, EN fell and VIN ramped from 3.30 V to
0 V over 100 ns. In the unmodified circuit the held output supplied **5.004
µA** in the final 100 µs of the following millisecond. This misses the
proposed SD.2 limit of 1 µA. At 200.115 µs the drain of
`xdut.xcontrol.xwellok.xi1p` was 1.007481 V above its well tied to VIN.
The `ibd` readback was +33.388 µA at that sample. This is a separate
ratified SOA.2 failure inside the well-ready comparator during supply loss.
[Collapse baseline](../converter-collapse-n0/records/20261231-175302-986c38f.md)

With VIN held at 3.30 V after EN fell, the 5 V output source supplied
26.410 µA, also above the 1 µA limit. Mean VIN draw was 591.833 µA.
[Powered hold at 5 V](../converter-hold-n0/records/20261231-180452-31172a8.md)

Grounding both output-switch gates and removing both flying-node pull-downs
raised the held-pin draw to 91.831 mA. NC-8 is unverified because its
baseline also exceeded 1 µA. The planted fault’s data do not enter the
candidate’s device-stress or leakage grade.
[NC-8 known-bad variant](../converter-nc8-n0/records/20261231-175312-986c38f.md)

With only the on-die 100 pF and no external load, VOUT measured 2.536436 V
10 µs after the falling EN midpoint. The proposed SD.2 target is below
0.5 V. The final 100 µs of shutdown averaged 1.683544 V at VOUT. The
transient maximum was 5.212450 V, above the proposed 5.20 V SOA.5 ceiling.
All three nominal SD.2 conditions completed. Discharge, powered hold and
unpowered hold each missed its own limit.
[Free on-die discharge](../converter-discharge-n0/records/20261231-180702-3d59e6e.md)
