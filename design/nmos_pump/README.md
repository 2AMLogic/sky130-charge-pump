# All-NMOS converter

`charge_pump_nmos VIN VSS VOUT EN VREF` is the redesign requested in
issue #50. It keeps the pin interface of the
[first candidate](../README.md) and replaces its pumped n-well, its hysteretic
control and its logic supplies. Open
[charge_pump_nmos.sch](charge_pump_nmos.sch) with the SKY130A xschem library.
The netlist the simulations use is [charge_pump_nmos.spice](charge_pump_nmos.spice).

At nominal VREF (1.200 V) this netlist passes the 1 nF start-up screens of
issue #50 at all 45 P45 points and the shutdown-current screen at its 20
graded points. It still overstresses devices when it starts into 100 nF
and when EN falls. The
[experiments](../../sim/nmos-pump/README.md) have the results. The reasons for
the topology are in
[record 0004](../../spec/decision-records/0004-all-nmos-converter.md).

## How it works

**No pumped n-well in the main switches.** The input and output switches are
NMOS in the grounded substrate, so raising their diffusions above VIN
reverse-biases the junctions. Their gates are boosted through MiM capacitors
and biased through poly resistors, which have no junctions. PMOS devices sit in
the VIN domain with their bodies at VIN, with one exception: the level shifter
`bp` in each leg. Its source and well share the node `aw`. SOA.2 requires
VSS ≤ `aw` and `b` ≤ `aw` throughout the trace.

**Well bias at enable.** The auxiliary top plate `a` starts discharged. The
level-shifter drain `b` can already be positive through `bn` and `vlo`. A
2/0.5 µm NMOS (`seed`) draws current from VIN with its gate at VREF. That
current flows through `rwell` (48 parallel 2 µm squares of high-resistance
poly) to `a`, raising `aw` above `b` even at time zero. As `a` charges, the
gate drive of `seed` falls and the auxiliary bank supplies the level
shifter through `rwell`. The VIN current measurement includes both legs.

**High-line limit.** A doubler gives VIN plus the plate swing. The main plate
rail `vpr` is regulated so that the resistor-weighted sum of VIN and `vpr`
equals VREF. VIN + `vpr` near 5.1 V is the ideal unloaded estimate. The
coupling capacitor `cg` drives the output-switch gate. Gate overlap on
`out` can inject charge into VOUT. The bench checks the instantaneous
VOUT peak separately. The loop does not sense VOUT.

**Start-up.** The output switches are biased from a small reservoir `gb`. EN
low empties it, so the switches are off at rest whatever VOUT is. EN high
seeds it from VOUT, up to a threshold below EN, and the first pump cycles then
lift it to VOUT. An NMOS follower gated by `gb` feeds the plates, so the plate
supply `vpl` stays about a threshold below `gb` until the output is up. That
limits the charge thrown into a discharged output, and it isolates the plate
rail from a charged one. `pre` lifts VOUT toward VIN − V<sub>th</sub> while EN
is high.

**Nodes that rest at a rail.** A node resting exactly at VSS or VIN has no
margin against the 0 V screen, because any coupled edge pushes it past the
rail. Three measures move such nodes inside the rails first: the logic runs
from `vhi` and `vlo`, about 0.1 V inside VIN and VSS; small MiM capacitors
from EN or `vhi` inject charge of the safe sign at enable; and high-value
resistors or long-channel devices set a small rest offset. The largest such
capacitor, `jr` on the plate rail (about 3.9 pF), has to supply the charge that
the compensation capacitor `cc` takes out of the rail while the pass gate falls
by about a threshold.

**Shutdown.** EN low opens the VIN header, the sense divider and the mirror.
VIN continues to supply leakage, two VREF-gated rest-offset sinks and the
well bias transistors as the auxiliary nodes discharge.

| Sheet | Contents |
|---|---|
| [np_bias](np_bias.sch) | resistor-load enable inverter, switched logic supply `vhi`/`vlo`, mirror bias |
| [np_clock](np_clock.sch) | start delay, five-stage ring, complementary phases `m1`/`m2` |
| [np_rail_main](np_rail_main.sch), [np_rail_aux](np_rail_aux.sch) | the two regulated rails: `vpr` for the main plates, `vx` for the boosted gate level |
| [np_leg](np_leg.sch), used twice | skewed drivers, auxiliary bank and level shifter, main bank, input and output switches |

## Sizes

| Element | Per leg | Value |
|---|---|---|
| Main flying bank | 90 × 50 µm square | about 450 pF |
| Auxiliary flying bank | 12 × 50 µm square | about 60 pF |
| Output-gate coupling capacitor | 4 × 50 µm square | about 20 pF |
| Input and output switch | 25/0.5 µm × 80 each | 2,000 µm |
| Plate pull-up / pull-down | 25/0.5 µm × 24 / × 20 | 600 / 500 µm |
| Plate reservoir `vpl` (one bank) | 32 × 50 µm square | about 160 pF |
| On-die output capacitance (one bank) | 20 × 49.85 µm square | 100 pF |

Values use the typical model's 2 fF/µm². Each main, auxiliary and gate-coupling
capacitor carries explicit parasitics to VSS: 0.8046 % of its value at the
bottom plate and 1 % at the top, the
[same estimates](../../sim/mim_parasitics.json) as the first candidate. The
netlist has 93 MOSFETs, all `g5v0d10v5` (60 NMOS and 33 PMOS).

## Load sensitivity

Each leg transfers charge once per clock period. With complete charge
transfer the capacitive contribution to output resistance is
`1 / (f_clk × C_fly)`, with **both** main banks in `C_fly`
([record 0001, D6](../../spec/decision-records/0001-stage-topology-and-soa-plan.md#d6--sizing-budget)).
The earlier 44–70 Ω estimate would require 25.3–15.9 MHz at 900 pF from
this term alone. We have no measured clock range under load. Using D6's
explicit clock and capacitance assumptions with this design's bank sizes gives
the following estimates.

| Assumptions | Total flying capacitance | Capacitive resistance | Drop at 10 mA | VOUT from 5.10 V |
|---|---|---|---|---|
| 24 MHz, nominal MiM | 2 × 450 pF | 46.3 Ω | 463 mV | 4.64 V |
| 19.2 MHz, MiM −11 % | 2 × 400.5 pF | 65.0 Ω | 650 mV | 4.45 V |

Both estimates fall below the proposed 4.80 V minimum before allowing for
switch and plate-driver losses. The load sweep in #3 must measure the actual
clock, free output and change in mean VOUT from 0 to 10 mA.

## Limits of this revision

- Issue #3 retains load capability, ripple, efficiency and settling.
  The unloaded start-up runs cannot establish any of these.
- The two main banks draw 0.45 mm² of MiM plate before routing. AREA.1 needs
  a layout.
- The well bias and rest-offset sinks need VREF present while VIN is present. The
  specification supplies both, settled, before EN.
- Starting into a 100 nF output overstresses the plate switches. Across the
  P45 points the plates go up to 1.00 V below VSS and `pup` sees up to 5.85 V
  from gate to source. In leg 2, `b` also rises up to 43 mV above `aw`, the well
  of `bp`. The start-up screens use 1 nF and do not show any of this.
- The falling EN edge overstresses devices too, with 1 nF as well as 100 nF.
  The level-shifter driver output `gn` goes up to 0.554 V below VSS. The peak
  on `gb` puts 5.518 V across `Xcgb` and `Xjgb` in the shutdown record,
  above the proposed 5.5 V SOA.4 limit. The peak is sensitive to timestep
  and reaches 5.635 V in a local 1 nF probe. The
  [stress table](../../sim/nmos-pump/README.md#device-stress-in-the-shutdown-run)
  has the details. Issue #3 has to solve this and the 100 nF start.
- The output limit has no room for the ± 1 % VREF tolerance of IN.3. At nominal
  VREF the highest peak is 5.165 V, against the proposed 5.20 V. With VREF at
  1.212 V, a local probe of the same point peaks at 5.213 V. The start-up
  sweeps at 1.188 V and 1.212 V have not run yet.
- VIN collapse with a charged output is not covered here. An EN pulse too short
  for the plate rail to rise is also unchecked. Its falling edge takes back the
  charge that holds the rail above VSS.

## Export

```sh
python3 design/nmos_pump/export_netlist.py           # regenerate
python3 design/nmos_pump/export_netlist.py --check   # exit 3 if it has drifted
```

The script runs `klt netlist` on the top sheet with the pinned SKY130A install.
