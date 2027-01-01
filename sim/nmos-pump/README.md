# Start-up stress and shutdown current of the all-NMOS converter

These runs screen [charge_pump_nmos](../../design/nmos_pump/README.md) against
the start-up and shutdown criteria of issue #50.

## Status

The previous runs held both level-shifter drains at 0 V and cannot
certify the start-up or shutdown screens of issue #50. The revised design
has a VIN-fed well bias. The revised benches discharge the six flying top
plates and leave both driver outputs free. **The full P45 grades are
pending.**

On the revised design, a local probe from 0 V at fs, 125 °C, 3.63 V
peaks at 5.117 V with VREF at 1.188 V and 5.213 V with VREF at 1.212 V.
The latter misses the proposed ceiling by 13 mV. At fs, 27 °C, 3.63 V,
`gb` still exceeds 5.5 V after EN falls with 100 nF and 1 nF. These
diagnostics leave the same problems open for #3.

## Previous revision with constrained drains

The tables below describe the previous netlist with `b` constrained and
`go` free. The 100 nF shutdown run also shows two device stress failures.

| Start of VOUT, 1 nF | SOA.1, SOA.2, SOA.3, SOA.5, SOA.6 | Highest VOUT | Record |
|---|---|---|---|
| 0 V | 45 of 45 pass | 5.165 V | [20270101-084643-6c4851d](../nmos-pump-start-zero/records/20270101-084643-6c4851d.md) |
| VIN − 0.11 V | 45 of 45 pass | 5.165 V | [20270101-084426-6c4851d](../nmos-pump-start-below/records/20270101-084426-6c4851d.md) |
| VIN − 0.10 V | 45 of 45 pass | 5.165 V | [20270101-084646-6c4851d](../nmos-pump-start-threshold/records/20270101-084646-6c4851d.md) |
| VIN − 0.09 V | 45 of 45 pass | 5.165 V | [20270101-084216-6c4851d](../nmos-pump-start-above/records/20270101-084216-6c4851d.md) |
| VIN + 0.8 V | 45 of 45 pass | 5.165 V | [20270101-084806-09ec347](../nmos-pump-start-high/records/20270101-084806-09ec347.md) |
| 5.0 V | 45 of 45 pass | 5.163 V | [20270101-084210-6c4851d](../nmos-pump-start-charged/records/20270101-084210-6c4851d.md) |

No junction went above 0 V at any of the 270 points. The worst gate voltage was
5.220 V and the worst reverse body voltage 5.382 V, against 5.5 V. VOUT peaks at
fs, 125 °C, 3.63 V, 35 mV below the proposed 5.20 V limit
([tables](results/20270101-enable-charge/conditions.csv)). In those tables
`limiting_junction` is the 0 V initial condition at time zero, not a measure of
the margin after enable.

These runs use the nominal VREF of 1.200 V, as issue #50 asks. IN.3 allows
± 1 %, and the margin does not cover it. A local probe of the worst point from
0 V, with VREF at 1.212 V, peaks at 5.213 V during start-up and at 5.208 V
between 5 and 12 µs.

| Shutdown | Points | VIN draw | Limit (proposed) |
|---|---|---|---|
| 3.30 V, 27 °C | 5 | 0.39–0.73 µA | 1 µA, all pass |
| 125 °C | 15 | 0.54–1.01 µA | 5 µA, all pass |
| Other points | 25 | 0.32–1.09 µA | none |

Record: [20270101-084647-6c4851d](../nmos-pump-off/records/20270101-084647-6c4851d.md),
[table](results/20270101-enable-charge/shutdown.csv).

### Device stress in the shutdown run

**That record has status fail, for device stress.** There are two separate
causes, and issue #3 has to solve both.

| Where | Limit | Points that miss | Worst value in the record | When |
|---|---|---|---|---|
| Plates `p`, below VSS | SOA.2, 0 V | 45 | 1.00 V | start into 100 nF |
| Plate supply `vpl`, below VSS | SOA.2, 0 V | 45 | 0.79 V | start into 100 nF |
| `b` above `a`, the well of `bp`, leg 2 | SOA.2, 0 V | 45 | 0.048 V | start into 100 nF |
| Gate of the plate pull-up `pup` | SOA.1, 5.5 V | 33 | 5.87 V | start into 100 nF |
| Driver output `gn`, below VSS | SOA.2, 0 V | 40 (leg 1: 29, leg 2: 32) | 0.69 V | after EN falls |
| `gp`, `q`, `b` and clock nodes, below VSS | SOA.2, 0 V | 45 | 0.38 V | after EN falls |
| `gb`, on `gbd`, `gbp` and both `gbs` | SOA.6, 5.5 V | 1 | 5.502 V | 0.3 µs after EN falls |

At that last point `gbd` also misses SOA.1 by the same amount, from gate to
source. `gbx` goes up to 30 mV below VSS at 30 points, during the start. `hold`,
the ring nodes, `gb` and `vx` have misses under 10 mV that the probes do not
place in time.

The record keeps peaks but not their times. The last column comes from local
single-corner probes of the same circuit, which are not recorded evidence: fs at
−40 and 27 °C, 3.63 V, and ss, −40 °C, 2.97 V.

**The EN-fall failures do not need the 100 nF capacitor.** Probes at fs, 27 °C,
3.63 V give:

| After EN falls | 100 nF | 1 nF |
|---|---|---|
| Lowest `gn`, either leg, in the first 6 µs | −0.51 V | −0.48 V |
| Highest `gb` | 5.48–5.52 V, depending on the timestep | 5.61–5.64 V with steps of 0.5, 1 and 10 ns |

While EN is high, `gn` stays above 0 V in both cases. With 100 nF, `gb` ends up
so close to 5.5 V that the timestep decides the verdict. With 1 nF it misses
clearly. No recorded run covers the falling edge with 1 nF.

## Superseded initial conditions

The [previous start-up tables](results/20270101-enable-charge/conditions.csv)
and [shutdown table](results/20270101-enable-charge/shutdown.csv) used
`.ic` on `b`, the bottom plate of `cg`, leaving the top plate `go` free.
That forced the drain and well of `bp` to the same voltage at time zero.
The first revision below also used that initialization. Keep both sets for
comparison. Neither establishes a pass with discharged flying top plates.

With the [previous circuit](../nmos-pump-start-charged/corners/20270101-084210-6c4851d/frozen/converter.spice)
and the corrected bench, leg 2 reaches +65.2 µV from drain to well at
tt, 27 °C, 3.30 V with VOUT initially at 5 V. The
[regression](../tests/test_nmos_pump.py) runs this negative control alongside
the new design. The corrected circuit peaks at −645.7 µV in the same
single-corner check. Both peaks occur at time zero. The new design biases
the source and well of `bp` from VIN through `seed` and connects them to `a`
through `rwell`.

## First revision

Three experiments ran on an earlier revision of the same topology, and the
design was changed because of what they found.

Results of the first revision, 45 of 45 points completed in each run
([tables](results/20270101-first-revision/conditions.csv)):

| Screen | VOUT from 5.0 V | VOUT from VIN − 0.10 V |
|---|---|---|
| SOA.1, gate and drain voltage | 45 pass, worst gate 5.205 V | 45 pass, worst gate 5.209 V |
| SOA.2, forward bias | **45 miss**, worst +1.405 V | **45 miss**, worst +1.146 V |
| SOA.3, device types | pass | pass |
| SOA.5 (proposed), VOUT peak | 45 pass, worst 5.193 V | 45 pass, worst 5.188 V |
| SOA.6, reverse body voltage | 45 pass, worst 5.367 V | 45 pass, worst 5.369 V |
| Record | [20270101-073344-e5dbece](../nmos-pump-start-charged/records/20270101-073344-e5dbece.md) | [20270101-073334-e5dbece](../nmos-pump-start-threshold/records/20270101-073334-e5dbece.md) |

Both worst SOA.2 cases are at sf, −40 °C, 3.63 V, on the drain-to-well
junction of the level shifter in leg 1, within 0.4 ns of enable. Both VOUT
peaks are at fs, 125 °C, 3.63 V. They leave only 7 mV and 12 mV to the 5.20 V
limit.

| Shutdown, first revision | Points | VIN draw | Limit (proposed) |
|---|---|---|---|
| 3.30 V, 27 °C | 5 | 0.24–0.59 µA | 1 µA, all pass |
| 125 °C | 15 | 0.35–0.62 µA | 5 µA, all pass |
| Other points | 25 | 0.19–2.13 µA | none |

Record: [20270101-073345-e5dbece](../nmos-pump-off/records/20270101-073345-e5dbece.md),
[table](results/20270101-first-revision/shutdown.csv).

"All pass" here means shutdown current (SD.1) only. This record also has status
fail for device stress: up to +1.03 V of forward bias and 5.92 V from gate to
source.

**Do not use `first_clock_s` and `first_delivery_s` in the first-revision
tables and records.** The clock time was already true at time zero, and the
delivery time counted current flowing back out of VOUT. Both are redefined in
the current bench (see [Timing columns](#timing-columns)). The records stay as
they were written.

Changes since those runs:

- The gates of the output switches are emptied in shutdown, so a charged VOUT
  no longer flows into a discharged flying capacitor at enable.
- The plate-rail follower takes its gate from that same bias node.
- The plate reservoir is four times larger.
- The auxiliary rail has twice the rest offset, and more of the resting nodes
  get charge of the safe sign on the enable edge.
- The plate rail `vpr` gets four times the enable-edge charge, and each plate
  gets charge from the rising logic supply. Before this, the rail went 7.1 mV
  below VSS and leg 2's plate 0.45 mV below it at ss, −40 °C, 2.97 V.

## Conditions

Every run covers the 45 P45 points: tt, ff, ss, fs and sf; −40, 27 and 125 °C;
VIN of 2.97, 3.30 and 3.63 V. The bench drives only the five pins. VREF is
1.200 V at the pin. VOUT is free and unloaded.

| Experiment | Start of VOUT | External capacitor | Trace |
|---|---|---|---|
| `nmos-pump-start-zero` | 0 V | 1 nF | 10 µs from the 10 ns EN edge |
| `nmos-pump-start-below` | VIN − 0.11 V | 1 nF | as above |
| `nmos-pump-start-threshold` | VIN − 0.10 V | 1 nF | as above |
| `nmos-pump-start-above` | VIN − 0.09 V | 1 nF | as above |
| `nmos-pump-start-high` | VIN + 0.8 V | 1 nF | as above |
| `nmos-pump-start-charged` | 5.0 V | 1 nF | as above |
| `nmos-pump-off` | 0 V | 100 nF | EN high for 20 µs, then low for 1 ms |

The 100 pF on-die bank is part of the schematic. In each leg the main
top plate `f`, auxiliary top plate `a` and output-switch gate `go` start at
0 V. The bench records the initial voltage at all six nodes. Every other
internal node, including the driven bottom plate `b` and the well `aw`, takes
the DC solution with EN low. The maximum timestep is 0.5 ns for the start-up
runs and 10 ns for shutdown.

The start-up runs measure every body, well and substrate junction directly as
anode minus cathode. The limit is exactly 0 V, with no tolerance. The netlist
has 195 junctions between different nets and 24 that are tied
together by construction. The model exposes junction current for all but the 33
n-well-to-substrate junctions, whose current is left blank.

Shutdown current is the mean VIN current over the last 100 µs of the
millisecond after EN falls.

### Timing columns

- `first_clock_s` is the first rise of clock phase `m2` after the clock hold has
  gone high and been released.
- `first_delivery_s` is the first time the two output switches together pass at
  least 1 mA into VOUT. It uses channel current, with its direction taken from
  the switch's own drain-source voltage. Current flowing back out of VOUT counts
  against it. Gate-overlap displacement current is left out: in a start from
  5.0 V it exceeds 1 mA at a clock edge while the flying node is almost 1 V
  below VOUT.

Every junction and VOUT peak must have a time in `[0, end_s]`. The same
holds for the first clock and delivery unless their measurement is exactly
1 s, the sentinel that the table prints as “not seen”. The reducer checks
both VREF extrema against 1.200 V even for older manifests that allowed ±1 %.
A bad condition or timestamp prevents writing any tables.

## Files

| File | What it is |
|---|---|
| [bench.py](bench.py) | writes one experiment's testbench from the exported netlist |
| [reduce.py](reduce.py) | turns recorded runs into the tables in `results/`; refuses a record whose report belongs to another circuit or request, or that has a missing, repeated, failed or truncated point, a wrong averaging window, or wrong pin conditions |
| `results/*/shutdown.csv` | one row per shutdown condition: VIN draw, VOUT and verdict |
| `results/*/conditions.csv` | one row per start-up condition: peaks, limiting device, first delivery, VOUT at each microsecond, verdicts |
| `results/*/junctions.csv.gz` | every junction at every condition: signed peak, its time and its current |
| `results/*/stress.csv.gz` | every MOSFET at every condition: gate, drain and reverse-body peaks |

## Reproduce

From `sim/`, use the batch runner on fleet workers.

```sh
python3 nmos-pump/bench.py --case start --prebias charged
python3 -m harness.cli run nmos-pump-start-charged --backend batch \
  --timeout-s 1500 --job-timeout-s 3300
python3 nmos-pump/reduce.py OUT_DIR nmos-pump-start-charged/RECORD_ID
```


On a development host with the pinned PDK and ngspice 47, run the charged start with

```sh
python3 -m harness.cli run nmos-pump-start-charged --backend local \
  --jobs 2 --num-threads 1 --timeout-s 1500 --supersedes 20270101-084210-6c4851d
```

The raw decks retain the absolute include paths used by the simulator.
Regenerate them through the harness to resolve those paths on another host.
