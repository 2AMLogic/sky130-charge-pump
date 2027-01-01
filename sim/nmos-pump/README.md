# Start-up stress and shutdown current of the all-NMOS converter

These runs screen [charge_pump_nmos](../../design/nmos_pump/README.md) against
the start-up and shutdown criteria of issue #50.

## Status

**With VREF at its nominal 1.200 V, the checked-in design passes all six start-up
screens and the shutdown-current screen of issue #50.** At 1.212 V the
design exceeds the proposed 5.20 V ceiling.
The shutdown run also shows device
stress when starting into 100 nF and when EN falls.

### Nominal VREF

| Start of VOUT, 1 nF | SOA.1, SOA.2, SOA.3, SOA.5, SOA.6 | Highest VOUT | Record |
|---|---|---|---|
| 0 V | 45 of 45 pass | 5.165 V | [20270101-104622-47ed7f8](../nmos-pump-start-zero/records/20270101-104622-47ed7f8.md) |
| VIN − 0.11 V | 45 of 45 pass | 5.165 V | [20270101-104622-47ed7f8](../nmos-pump-start-below/records/20270101-104622-47ed7f8.md) |
| VIN − 0.10 V | 45 of 45 pass | 5.165 V | [20270101-104622-47ed7f8](../nmos-pump-start-threshold/records/20270101-104622-47ed7f8.md) |
| VIN − 0.09 V | 45 of 45 pass | 5.165 V | [20270101-104622-47ed7f8](../nmos-pump-start-above/records/20270101-104622-47ed7f8.md) |
| VIN + 0.8 V | 45 of 45 pass | 5.165 V | [20270101-104622-47ed7f8](../nmos-pump-start-high/records/20270101-104622-47ed7f8.md) |
| 5.0 V | 45 of 45 pass | 5.163 V | [20270101-104622-47ed7f8](../nmos-pump-start-charged/records/20270101-104622-47ed7f8.md) |

No junction exceeded 0 V in the 270 traces. The largest signed drain-to-well
peak of `bp` was −309.8 µV across both legs. The largest gate voltage
was 5.216 V and the largest reverse body voltage 5.382 V, against 5.5 V.
In the [tables](results/20270101-free-driver/conditions.csv), the limiting
junction can be a discharged top plate at 0 V at time zero. Its peak gives
no information about margin after enable.

VOUT peaks at fs, 125 °C, 3.63 V, 35 mV below the proposed 5.20 V ceiling
at the nominal 1.200 V VREF required by #50.

### VREF endpoints

At 1.212 V, 11 of 270 traces exceeded the proposed 5.20 V ceiling.
The highest peak was 5.212937 V at fs, 125 °C and 3.63 V.
At 1.188 V, all 45 points from 0 V passed, with a peak of 5.117125 V.
The five prebiased starts at 1.188 V remain unverified.

| VREF | Start of VOUT, 1 nF | SOA.5 passes | Highest VOUT | P45 evidence |
|---|---|---|---|---|
| 1.188 V | 0 V | 45 of 45 | 5.117125 V | [record](../nmos-pump-start-zero-vref-low/records/20270101-212720-ddb5733.md) |
| 1.212 V | 0 V | 43 of 45 | 5.212905 V | [record](../nmos-pump-start-zero-vref-high/records/20270101-211304-7fe6567.md) |
| 1.212 V | VIN − 0.11 V | 43 of 45 | 5.212936 V | [record](../nmos-pump-start-below-vref-high/records/20270101-211304-7fe6567.md) |
| 1.212 V | VIN − 0.10 V | 43 of 45 | 5.212935 V | [record](../nmos-pump-start-threshold-vref-high/records/20270101-211304-7fe6567.md) |
| 1.212 V | VIN − 0.09 V | 43 of 45 | 5.212937 V | [record](../nmos-pump-start-above-vref-high/records/20270101-211304-7fe6567.md) |
| 1.212 V | VIN + 0.8 V | 43 of 45 | 5.212767 V | [record](../nmos-pump-start-high-vref-high/records/20270101-211304-7fe6567.md) |
| 1.212 V | 5.0 V | 44 of 45 | 5.211494 V | [record](../nmos-pump-start-charged-vref-high/records/20270101-211304-7fe6567.md) |

- At ff, 125 °C and 3.63 V, 5 of 6 starts exceeded the ceiling.
- At fs, 125 °C and 3.63 V, 6 of 6 starts exceeded the ceiling.

All the listed endpoint traces pass SOA.1, SOA.2, SOA.3 and SOA.6.
The condition tables for
[1.212 V](results/20270101-vref-high/conditions.csv) and [1.188 V](results/20270101-vref-low-zero/conditions.csv)
give the unrounded peak and its time for every start. SOA.5 uses the
unrounded value. The proposed 5.20 V ceiling stays unchanged under #3.

### Shutdown current at nominal VREF

| Shutdown | Points | VIN draw | Limit (proposed) |
|---|---|---|---|
| 3.30 V, 27 °C | 5 | 0.423–0.751 µA | 1 µA, all pass |
| 125 °C | 15 | 0.747–2.391 µA | 5 µA, all pass |
| Other points | 25 | 0.324–1.098 µA | none |

The [shutdown record](../nmos-pump-off/records/20270101-104622-47ed7f8.md)
measures the final 100 µs of 1 ms with EN low. VOUT moves freely on 100 nF
external plus 100 pF on die. The [table](results/20270101-free-driver/shutdown.csv)
includes its mean voltage and the total draw at VIN, including both well
bias circuits. A system requiring at most 2 µA at 125 °C would miss that
budget at all three `ff` supplies (2.175–2.391 µA), even though each meets
the proposed 5 µA hot limit.

### Device stress in the shutdown run

**The shutdown record fails the device stress checks.** Its current grade
is independent. The following peaks span the complete 100 nF traces.

| Where | Limit | Points that miss | Worst value in the record |
|---|---|---|---|
| Plates `p`, below VSS | SOA.2, 0 V | 45 | 0.997 V |
| Plate supply `vpl`, below VSS | SOA.2, 0 V | 45 | 0.804 V |
| `b` above `aw`, the well of `bp`, leg 2 | SOA.2, 0 V | 45 | 0.043 V |
| Gate of the plate pull-up `pup` | SOA.1, 5.5 V | 32 | 5.853 V |
| Driver output `gn`, below VSS | SOA.2, 0 V | 38 (leg 1 at 29, leg 2 at 26) | 0.554 V |
| `gp`, `q`, `b` and clock nodes, below VSS | SOA.2, 0 V | 45 | 0.373 V |
| `gbx`, below VSS | SOA.2, 0 V | 30 | 29.93 mV |
| `gb`, below VSS | SOA.2, 0 V | 30 | 3.94 mV |
| `vx`, below VSS | SOA.2, 0 V | 17 | 0.127 mV |
| `gb`, on `gbd`, `gbp` and both `gbs` | SOA.6, 5.5 V | 1 | 5.518 V |
| MiM plate voltage on `Xcgb` and `Xjgb` | SOA.4 (proposed), 5.5 V | 1 each | 5.518 V |

The logic supply `vhi` also dips below VSS at 37 points, by up to 5.81 mV
across `Xchi`. Its PMOS diffusions sit in wells tied to VIN. A negative
excursion on that node increases reverse bias at those junctions.

At [fs, 27 °C, 3.63 V](../nmos-pump-off/corners/20270101-104622-47ed7f8/fs_27c_3.63v.log),
the peak on `gb` breaks SOA.1 for `gbd` from gate to source. It also puts
5.518073 V across both `Xcgb` (between `gb` and VSS) and `Xjgb` (between
EN and `gb`). The proposed SOA.4 limit applies to each plate pair.

The shutdown record stores extrema without times. Local diagnostic probes
at fs, 27 °C, 3.63 V show two separate problems for #3. With 100 nF, the
plate, `vpl`, `bp` and `pup` violations occur during start-up. EN falls at
20 µs. With the recorded 10 ns maximum step, both MiM voltages peak at
20.277 µs. Reducing the step to 1 ns brings the 100 nF peak below 5.5 V.
The 1 nF probe still exceeds 5.5 V at 1 ns.

| First 6 µs after EN falls | 100 nF, 10 ns step | 100 nF, 1 ns step | 1 nF, 1 ns step |
|---|---|---|---|
| Lowest `gn`, either leg | −0.478 V | −0.176 V | −0.480 V |
| Peak voltage across each MiM, `Xcgb` and `Xjgb` | 5.518 V | 5.403 V | 5.635 V |

These 26 µs probes cover one corner. The 1 nF falling edge has no recorded
sweep. Issue #3 needs timed traces and a timestep and tolerance convergence
check before closing either stress failure.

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
the new design. The [new trace](../nmos-pump-start-charged/corners/20270101-104622-47ed7f8/tt_27c_3.30v.log)
peaks at −645.7 µV there. Both peaks occur at time zero. The new design biases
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
1.200 V at the pin. An experiment name ending in `-vref-low` or `-vref-high`
means 1.188 V or 1.212 V instead. VOUT is free and unloaded.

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
both VREF extrema against the value the experiment name stands for, even for
older manifests that allowed ±1 %.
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

Add `--vref low` or `--vref high` to `bench.py` for the ends of the VREF
tolerance. The experiment name then ends in `-vref-low` or `-vref-high`.

The nominal and endpoint records above used the local harness with the
pinned PDK and ngspice 47. On a development host the equivalent command
for the charged start is

```sh
python3 -m harness.cli run nmos-pump-start-charged --backend local \
  --jobs 2 --num-threads 1 --timeout-s 1500 --supersedes 20270101-084210-6c4851d
```

The raw decks retain the absolute include paths used by the simulator.
Regenerate them through the harness to resolve those paths on another host.
Regrading needs no PDK install. The reducer checks the recorded tool versions
against the pins and recomposes each local deck from the frozen testbench and
corner. It accepts different host directories but checks the model library,
run ID and frozen fragment. Each corner needs one successful raw entry and
a matching log digest. A completed run can fail a device limit and still
support a current grade. A simulator error invalidates the run.

To regenerate the four nominal tables from the retained records, run from
`sim/` with a new output directory.

```sh
python3 nmos-pump/reduce.py OUT_DIR \
  nmos-pump-start-{zero,below,threshold,above,high,charged}/20270101-104622-47ed7f8 \
  nmos-pump-off/20270101-104622-47ed7f8
```

To reproduce the endpoint tables, run each command from `sim/` in Bash
with a fresh output directory. A completed run with a limit violation
returns 1 and writes its tables. A rejected record returns 2.

```sh
python3 nmos-pump/reduce.py OUT_LOW \
  nmos-pump-start-zero-vref-low/20270101-212720-ddb5733
python3 nmos-pump/reduce.py OUT_HIGH \
  nmos-pump-start-{zero,below,threshold,above,high,charged}-vref-high/20270101-211304-7fe6567
```
