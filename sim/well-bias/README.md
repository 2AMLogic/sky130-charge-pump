# Well-bias selector bench (issue #34)

Which transistor-level circuit can hold the n-well of the output switches at or
above every p+ terminal on it (junctions <= 0 V) without exceeding 5.5 V of
well voltage or body reverse bias? The grade is in
[`results/summary.md`](results/summary.md).

This is a building-block bench with **prescribed waveforms**. It gives no pump
efficiency, inrush or regulation result, and it chooses no topology.

| Path | What it is |
|---|---|
| `gen.py` | The one source of the circuits, waveforms and measurements. It writes `sim/well-{startup,steady,restart,collapse}/testbench/`; do not edit those. |
| `report.py` | Grades the newest record of each scenario and writes `results/`. |
| `results/<scenario>.csv` | One row per corner per candidate. `junction_pass` and `junction_worst` cover the candidate-well junctions (`j_<device>_<s or d>`, `j_substrate_well`). The row also records well maximum, body reverse bias, SOA.1 voltages, well feed currents and supply currents in volts and amperes. |

## What is on every well

Each candidate has its own copy of these, all `pfet_g5v0d10v5`, L = 0.5 um,
forty 25 um fingers (1000 um):

- `xsw1`, `xsw2`: the output switches, drain on flying node `n1` / `n2`,
  source on the output. Gate at 0 V while its node delivers, otherwise at the
  output voltage (ideal gate drive).
- `xpre`: the pre-charge device, drain on the output, source on `VIN`, held
  off with its gate on the well.

Their bodies reach the well through a 0 V ammeter. Each well also has 2 pF to
ground. Every FET card states 0.29 um source/drain stripes, because the model's
default diffusion area is zero and would hide the junctions.

## Candidates

All FETs are `g5v0d10v5`. The frozen `startup` and `collapse` decks use two
ideal 1 pF flying capacitors in `pump` and omit both bottom-plate and
flying-node parasitics. Their measured peaks characterize those fragments.
D7 requires both parasitics on every flying capacitor in complete-converter
performance and stress verification.
[D7 scope](../../spec/decision-records/0002-partial-ratification.md#decisions-of-record-0001)

| Key | Circuit |
|---|---|
| `tied` | Control: well tied to the output through the ammeter. |
| `xsel` | PFET from `VIN` to well gated by `VOUT`, and from `VOUT` to well gated by `VIN` (20 um each). |
| `peak` | `xsel` plus a PFET from each flying node to the well, gated by the other flying node (100 um). |
| `hold` | The `peak` flying-node trackers, plus diode-connected PFETs (gate on the well) from `VIN` and `VOUT` (20 um). |
| `pump` | Five-stage ring oscillator on `VIN` (2/1 um, L = 2 um, 100 fF per stage), buffer and two antiphase drivers, 2 x 1 pF, cross-coupled NFET precharge and PFET transfer (10 um) into the well, three diode-connected NFETs (10 um) clamping the well to `VIN`, and a diode-connected PFET from `VOUT`. |

Not tried: a generated rail regulated against a reference (a comparator and
feedback around a pump), which needs a schematic of its own.

## Gaps

- **`steady` has no record.** Its 45-corner job (`klt-sim-f09d203e7c44`, submitted
  2026-12-29T21:03Z with all five candidates) had not finished when this was
  written. Its testbench is committed; no steady-state figure is claimed.
- **`restart` omits `pump`.** The ring oscillator makes a deck much slower, and
  the fleet queue left no time for the full one. `pump` already fails both
  bounds in the `startup` and `collapse` records.

## Waveforms

Rails and flying nodes are ideal piecewise-linear and behavioural sources
behind 5 ohm. Flying nodes switch at 10 MHz with 2 ns edges, node 2 the
complement of node 1; the high level is 5.15 V (`VOUT` + 0.15 V) at the
regulated point. The levels, times and output pre-bias of each scenario are
written into its `tb.json` description, its netlist header and
`results/summary.md`. All edges are linear.

## Running it

From `sim/`:

```
python3 well-bias/gen.py
python3 -m harness.cli run well-startup --backend batch --timeout-s 1500 --job-timeout-s 3000   # and steady, restart, collapse
python3 well-bias/report.py
```

The records are `characterized` or `fail` by the harness's own SOA limits,
whose junction bound is its 0.3 V default. The 0 V and 5.5 V grade of this
issue is `report.py`'s, computed from the signed peaks each record keeps.
The report's 0 V check covers the diffusion junctions on the candidate
well and its junction to the substrate. The complete SOA.2 audit covers
every body, well and diode junction in the converter.
