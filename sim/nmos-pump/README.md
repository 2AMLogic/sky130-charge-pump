# Start-up stress and shutdown current of the all-NMOS converter

These runs screen [charge_pump_nmos](../../design/nmos_pump/README.md) against
the start-up and shutdown criteria of issue #50.

## Status

**The checked-in design has no fleet record yet, so none of the screens of
issue #50 has passed.** Three of the seven experiments ran on an earlier
revision of the same topology. Two of them found a fault, and the design was
changed because of it. All seven experiments still have to run on the
checked-in netlist.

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

Changes since those runs:

- The gates of the output switches are emptied in shutdown, so a charged VOUT
  no longer flows into a discharged flying capacitor at enable.
- The plate-rail follower takes its gate from that same bias node.
- The plate reservoir is four times larger.
- The auxiliary rail has twice the rest offset, and more of the resting nodes
  get charge of the safe sign on the enable edge.

The larger rest offset adds an estimated 0.2 µA to the shutdown current, so
that result has to be measured again too.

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

The 100 pF on-die bank is part of the schematic. The flying nodes, and the
bottom plates of the gate-coupling capacitors, start at 0 V. Every other
internal node takes the DC solution with EN low. The maximum timestep is
0.5 ns for the start-up runs and 10 ns for shutdown.

The start-up runs measure every body, well and substrate junction directly as
anode minus cathode. The limit is exactly 0 V, with no tolerance. The netlist
has 191 junctions between different nets and 24 that are tied
together by construction. The model exposes junction current for all but the 33
n-well-to-substrate junctions, whose current is left blank.

Shutdown current is the mean VIN current over the last 100 µs of the
millisecond after EN falls.

## Files

| File | What it is |
|---|---|
| [bench.py](bench.py) | writes one experiment's testbench from the exported netlist |
| [reduce.py](reduce.py) | turns recorded runs into the tables in `results/`; stops if a point is missing, repeated, truncated or not finite |
| `results/*/shutdown.csv` | one row per shutdown condition: VIN draw, VOUT and verdict |
| `results/*/conditions.csv` | one row per start-up condition: peaks, limiting device, first delivery, VOUT at each microsecond, verdicts |
| `results/*/junctions.csv.gz` | every junction at every condition: signed peak, its time and its current |
| `results/*/stress.csv.gz` | every MOSFET at every condition: gate, drain and reverse-body peaks |

## Reproduce

From `sim/`:

```sh
python3 nmos-pump/bench.py --case start --prebias charged
python3 -m harness.cli run nmos-pump-start-charged --backend batch \
  --timeout-s 1500 --job-timeout-s 3300
python3 nmos-pump/reduce.py OUT_DIR nmos-pump-start-charged/RECORD_ID
```
