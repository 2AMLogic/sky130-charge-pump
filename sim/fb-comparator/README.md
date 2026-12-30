# fb-comparator: feedback divider and hysteretic comparator (issue #36)

The part of the regulator that starts and stops pumping. It is the same for
every topology under discussion, and the pump core is not here: the bench
drives `VOUT` and `VREF` itself.

| Directory | What it is |
|---|---|
| `fb-comparator/` | The bench: 45 corners, `VOUT` ramped at 1 mV/us, then delay steps. |
| `fb-comparator-slow/` | Ramp-rate control: same netlist, ramp at 0.25 mV/us. |
| `fb-comparator-settle/` | Same circuit with Gear integration for static states and delay steps at a 1 ns maximum timestep. |
| `fb-comparator-settle-half/` | Timestep comparison at 0.5 ns using the same method. |
| `fb-comparator-fault/` | Negative control: same netlist with a planted divider ratio error. |

The clean, slow-ramp and both settle 45-corner records are under their
`records/`; the summary against the proposed limits is in
[`RESULTS.md`](RESULTS.md). The planted-fault bench has **no 45-corner record**
(the fleet refused it for lack of capacity); it was run at one corner, in
`fb-comparator-fault/probe/`.

## Circuit

Transistor level, in `testbench/netlist.spice` (hand-written; no xschem
schematic yet). Every device is `sky130_fd_pr__res_high_po` or a 5 V
thick-oxide `g5v0d10v5` FET.

- **Divider**: about 1.0 Mohm of `res_high_po` (w = 2 um), mostly identical
  40 kohm units, ratio 1.2/5.0; about 5 uA from `VOUT`.
- **Hysteresis**: an NFET shorts a 2.57 kohm segment at the bottom of the
  divider while `pump_en` is high. The comparator input stays on one tap.
  The NFET's on-resistance (32-65 ohm at 5 uA) is in series with the bottom
  leg, and its tt value is taken out of the trim segment.
- **Comparator**: PMOS input pair (the input common mode is 1.2 V), NMOS
  mirror load, common-source second stage at the mirror's current density,
  one inverter. `pump_en` is high while `VOUT` is low.

A first attempt selected between two divider taps with transmission gates.
It was dropped: with `pump_en` at mid-rail both gates were off, the
comparator input floated at its own threshold, and the trip points depended
on the simulator's integration method.

## Ideal elements other than supplies, VREF and stimulus

| Element | What it stands for |
|---|---|
| `ibias`, 2 uA from the bias diode to ground | a bias generator, not designed yet. It does not move with PVT, so bias spread is not covered |
| `rvref`, 1 kohm in series with `VREF` | the largest source impedance proposed for the reference (spec IN.3) |
| `cload`, 100 fF on `pump_en` | the clock gate's input |

`VIN` (the supply), `VREF` (1.200 V, nominal only) and `VOUT` (the stimulus)
are ideal sources. `VREF`'s +/- 1 % is not swept.

## Method

- **Trip points** are `VOUT` at the sample where `pump_en` crosses `VIN`/2.
  They include the comparator's lag behind the ramp; `fb-comparator-slow`
  measures how much that is.
- **Chatter** is a time: last sample before the transition minus first sample
  after it. Positive means the output went back, and the corner fails. A
  missing trip reads 105 V (rising) or 0 V (falling) and fails.
- **Delay** (settle benches) is from `VOUT` crossing the nominal threshold
  (5.02 V rising, 4.98 V falling) at the middle of a 10 ns, 200 mV step (100 mV
  overdrive) to the first sample with `pump_en` past `VIN`/2, so up to one
  timestep late. A smaller overdrive is slower.
- **Currents** (settle benches) use signed time averages in 10–19 us (`pump_en`
  high, `VOUT` = 4.92 V) and 30–39 us (`pump_en` low, 5.12 V). Each window
  must pass its output-state and signed peak-to-peak ripple checks. The
  average integrates the windowed current and divides by the integral of
  the same window mask, using the simulator's actual sample times.
  Switching peaks cover 20–30 us and 60–70 us and require both transitions.
  `VOUT` feeds the divider, so `idiv` is the whole current drawn from `VOUT`.
- **Superseded measurements.** The delay and current values of the 50 ns clean
  and slow records are not to be used; the settle records replace them. Their
  trip points stand. Slow record `20261229-211314-f39a72d`, whose delay
  trigger sat 5 ns off the input midpoint, is superseded by
  `20261230-001955-c97ea6f`.
- **Gear integration** damps timestep-to-timestep alternation in the
  off-state VIN current. At tt / −40 C / 3.63 V the archived 1 ns trapezoidal
  record had 78.51 nA peak-to-peak against the 10 nA check. A Gear probe at
  1 ns and 0.5 ns yielded 15.4879 uA with less than 1 fA ripple at both steps.
  The report uses the archived trapezoidal pair until both Gear records
  are available. To collect the replacement records from `sim/`:

  ```sh
  python3 -m harness.cli run fb-comparator-settle --backend batch --timeout-s 60 --supersedes 20261230-001547-c97ea6f
  python3 -m harness.cli run fb-comparator-settle-half --backend batch --timeout-s 60 --supersedes 20261230-001850-c97ea6f
  python3 fb-comparator/reduce.py
  ```
- **FET diffusion** `ad/as/pd/ps` is stated on every FET (0.29 um, single
  finger). Without it, internal nodes have no junction capacitance.

## Planted fault

`kbot = 1.12` lengthens the bottom leg's trim segment by 12 %, which adds
4.62 kohm (+1.93 % of the 238.7 kohm bottom leg). `VOUT_trip = VREF x
R_total / R_bottom`, so the prediction is -72 mV at the falling trip (4.980
to 4.908 V) and -74 mV at the rising one (5.021 to 4.947 V). The same
`checks` grade both benches.

## Running

From `sim/`: `python3 -m harness.cli run fb-comparator --backend batch`
(likewise the other benches; `--timeout-s 90`).

## Not covered

- **Mismatch.** The 45 corners have none, so they do not show compliance with
  the +/- 12.5 mV divider or +/- 25 mV comparator allocations.
- **Resistor skew.** The grid uses nominal resistor values; the `mos_rc`
  corner set covers that axis and was not run.
- **SOA** covers this bench only: `VIN` is DC, so supply start-up, enable and
  shutdown are not exercised.
- No layout, no enable switch (PR #7's SD.2), no bias generator.
