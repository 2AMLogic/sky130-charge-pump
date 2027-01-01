# Integrated converter experiments

The live circuit comes from [the xschem hierarchy](../../design/README.md).
The canonical deck contains the controller, oscillator, drivers, switched
capacitors and well supply. A normal bench connects only VIN, VSS, VOUT, EN
and VREF. The selected device models, pad conditions, capacitor dimensions
and gate loads are present during simulation. Each named negative control
has a separate netlist and manifest.

## Reproduce

From `sim/`, materialize a testbench with the generator, then run its printed
slug through the harness. These examples choose a single nominal point for
diagnosis and a full fleet grid for characterization.

```sh
python3 converter/bench.py --grid n0 --case start --prebias charged --half
python3 -m harness.cli run converter-start-n0-charged-0ma-1nf-half --num-threads 1 \
  --subset-reason 'N0, freely moving 5 V prebias, first 10 us only'

python3 converter/bench.py --grid p45 --case start --prebias zero --half
python3 -m harness.cli run converter-start-p45-zero-0ma-1nf-half --backend batch \
  --timeout-s 900 --job-timeout-s 3600
```

The fleet command requires an authorized submitter with the batch provisioner.
The [0 V startup record](../converter-start-p45-zero-0ma-1nf-half/records/20261231-215507-19c55fb.md)
completed all 45 points and found forward-biased junctions at every corner.
The [full-load P45 input](../converter-steady-p45-zero-10ma-100nf/testbench/tb.json)
and [S1 R/C input](../converter-steady-s1rc-zero-10ma-100nf/testbench/tb.json)
have generated batch requests for 45 and two unique points respectively.
[Request inventory](results/request-20261231-180423/inventory.csv)
Choose `--grid s1rc` for the two R/C skews. For a recorded subset,
include `--subset-reason 'Two required S1 R/C skews'` on the batch run. `--reference-mv` accepts 1188,
1200 and 1212. The output capacitor and source impedance are independent
of the reference setting. Steady windows run from 200.005 to 300.005 µs,
measured from the half-VIN crossing of the 10 ns enable edge. A disconnected
PWL source marks the boundaries. The manifest checks the saved window start
and duration. VIN charge, mean voltage, external-load energy, reference pin
current and reference power come from integrals on that same window.

| Generator | Conditions |
|---|---|
| [bench.py](bench.py) | Freely moving output. Select the load, external capacitance, loaded reference, initial bias and grid. `start` covers the first 10 µs. `steady` includes 300 µs for regulation, ripple and efficiency. |
| [startup.py](startup.py) | Free VOUT with 1 or 100 nF external. Full settling window, 100 ns moving-average inrush and relative overshoot. The 100 nF results are startup characterization. The NC-4 `--fault` bench starts both full-amplitude phase drivers immediately. |
| [controls.py](controls.py) | NC-5 changes only the first output switch's well. Free shutdown, discharge and powered/unpowered hold-up run 1 ms after EN falls. `off --grid p5` selects all five process sections at 3.30 V/27 °C, and `off --grid hot` selects 125 °C and all three input voltages. NC-7 and NC-8 each have a matched baseline. `off-branches` places ideal ammeters at the top-level VIN consumers and reconciles their signed late-window currents with total pin draw. `off-equilibrium` measures the same feeds from the natural DC solution with EN continuously low. |
| [feedback_controls.py](feedback_controls.py) | S4 no-load NC-3 with bypassed skip decision and driver rail at VIN. N0 no-load NC-6 raises the nominal divider fraction by 10%. Both use 100 nF and have active counterparts. The first complete inhibited interval in the steady window gives the skip dwell and VOUT and comparator levels at inhibit and resume, valid when `skip_cycle_seen` is 1. |
| [operating.py](operating.py) | `idle` averages enabled no-load VIN current over the 100 µs after the first millisecond. `en-high` and `en-low` step EN to 0.7 VIN and 0.3 VIN respectively and record its pin current while VOUT moves freely. |
| [steps.py](steps.py) | Bidirectional 0↔10 or 5↔10 mA load steps with 1 µs edges, and 2.97↔3.63 V line steps with 100 ns edges. Each post-step window starts 200 µs after the edge midpoint. P45 line tests start at the requested corner's VIN before dwelling at the first endpoint. |
| [handoff.py](handoff.py) | Series 0 V ammeters in both output switches, the precharge path and the well-reservoir branch. The loaded bench lets VOUT move. The other two hold it at VIN + 0.8 V or 5 V to measure backflow. |

The startup observer copies VIN current into an isolated capacitor, scaled
so its voltage represents accumulated input charge divided by 100 ns. A
unity-gain buffer drives a matched lossless line. Subtracting the charge
100 ns ago from the present charge gives the trailing mean. The initial
settled current supplies the part of a window before t = 0. This method
avoids accumulating delay-interpolation errors over thousands of cycles.
Settling uses the first saved sample following the last
band excursion and also requires the final sample in band. It gives an upper
bound on the crossing time. First-delivery and clock timestamps in the handoff
bench are valid only when their respective `*_seen` flag is 1.

## Signed junction and energy reduction

The mandatory one-transient harness audit supplies independent node-pair
extrema for all PDK devices. [audit.py](audit.py) also enumerates each
source/body, drain/body, n-well/substrate and explicit diode orientation.
It saves the signed maximum anode-minus-cathode voltage, the first sampled
time of the maximum, and the BSIM4 `ibs` or `ibd` readback at that sample.
A tied diffusion has exactly 0 V and takes its current at the first sample.
Each signed comparison uses **0 V**. The four-terminal PMOS model exposes
no separate n-well/substrate current. The missing branch is marked in the
junction CSV. The current sign in that file is the simulator branch sign.

[reduce.py](reduce.py) verifies the frozen input hashes and snapshots,
requested corner identities, completed simulation count, finite measurements
and terminal-pair agreement before writing CSV files to a new directory.
Each junction entry carries the experiment, record, corner, terminals,
time, signed peak and branch. Stress rows retain both reverse body voltages,
the gate/drain screens, MiM voltage and the n-well/substrate reverse value.
Observation rows keep the manifest limits alongside the actual measurements.
The four CSVs for observations, per-condition extrema, stress and junctions
retain their numerical grades at the recorded condition. A fifth CSV grades
the paired controls and flags any missing or inapplicable measurement.
For local ngspice runs the reducer regenerates each deck from the frozen
inputs and corner, checks the recorded tool versions against the pins, and
matches the log title and digest to the run. The first candidate's local
logs predate digests and are checked against their published extrema.
For batch runs it checks the report's
request identity against the retained request and compares its analysis
and measurement expressions with the frozen manifest and SOA instrumentation.
Timed observations require their window, sample or event guards to pass.
Controls can still use independent whole-trace evidence.
[grade_controls.py](grade_controls.py) compares each planted fault with its
baseline on the quantity named in specification §6.

The [evidence summary](RESULTS.md) lists the selected records, conditions,
blocking screens, control status and coverage gaps.

## Fleet limits met on this circuit

The strict audit saves hundreds of vectors. A 300 µs transient of this deck
is memory-heavy, and concurrent points on one worker are OOM-killed. Each
such point also needs a large share of the fleet's one-hour job ceiling. `klt sim`
accepts `options.max_workers` to cap that, which this harness does not yet
expose. Capped points run in waves, so a complete steady P45 record also needs
a lighter capture or smaller jobs that fit the ceiling. Batch bundles store `report.json.gz`; the reducer
reads either form.
