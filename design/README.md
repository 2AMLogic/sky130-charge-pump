# Five-port converter candidate

This is the first candidate. Issue #50 replaces it with the
[all-NMOS converter](nmos_pump/README.md), which has the same pins. This design
stays here because its [recorded results](../sim/converter/RESULTS.md) refer to it.

Open [charge_pump.sch](charge_pump.sch) with the SKY130A xschem library. Its
SPICE interface is `charge_pump VIN VSS VOUT EN VREF`. The exported hierarchy
contains 151 five-volt MOSFET instances, including all the clock, control,
power and startup devices. Two main legs share the auxiliary well supply.
The nominal startup records show forward-biased junctions inside this circuit.
The block is at the specification stage.

## Circuit operation

| Schematic | Function |
|---|---|
| [cp_leg](cp_leg.sch) | Each leg charges its flying capacitor through a cross-coupled NMOS input switch. A tapered inverter chain lifts its bottom plate. A PMOS at its top plate delivers to the internal output node `raw`. A pass switch couples the opposite flying node to the transfer gate while pumping. A keeper parks that gate at the output well when inhibited. |
| [cp_clock](cp_clock.sch) | An enabled five-stage ring generates the two main phase inputs. Two intermediate taps decode pulses for the auxiliary rectifiers. Four 32 µm square MiMs provide delay. The phase rate and overlap depend on loading and PVT. |
| [cp_control](cp_control.sch), [cp_divider](cp_divider.sch), [cp_comparator](cp_comparator.sch) | The hysteretic feedback divider and PMOS-input comparator derive from the characterized feedback fragment. An EN-switched poly resistor supplies their mirror bias. A second comparator senses the well. The logic admits main clock pulses after an RC startup delay when the well is ready and the output requests charge. |
| [cp_rails](cp_rails.sch) | Two differential amplifiers compare resistor-weighted sums of VIN and the respective driver rail with VREF. They drive PMOS pass devices from VIN. This reduces the desired bottom-plate swing as VIN rises. The main and auxiliary supplies have separate setpoints, bypass capacitors and compensation. |
| [cp_well](cp_well.sch) | Two auxiliary flying banks, two gate-boost capacitors and NMOS transfer devices charge the well reservoir. A VIN-powered kickoff capacitor lifts the reservoir on enable. A resistive path connects it to VOUT during hold-up. The gate-boost electrodes and their driver devices are included in the audit. |

The top-level enable switch precharges VOUT through an NMOS source follower.
The main flying-node pull-downs and auxiliary clock interlock control the
handoff. The output discharge path consists of two series NMOS devices
enabled during the overlap between the falling EN signal and its delayed
copy. A poly-resistor bank separates VOUT from the output PMOS source
diffusions. Resistively biased logic supply switches provide some headroom
between the logic source rails and their bodies at VIN and VSS. These paths
all draw from the circuit pins and remain present in the leakage and
efficiency measurements.

## Sizing basis

The main design starts from record 0001's two-phase sizing and the measured
switch and comparator fragments. Wider switches and flying banks address
the recorded nominal charge-delivery shortfall. The approximately 25 Ω
series output bank limits current exchanged with a prebiased output at
startup at the cost of full-load headroom. The startup RC is approximately
180 kΩ × 3.22 pF. The well monitor's nominal divider ratio is about 0.23.
The two regulated rail loops and the reservoir determine whether its threshold
is reached. [Topology and delivery probes](../spec/decision-records/0001-stage-topology-and-soa-plan.md)
and [device characterization](../sim/device-char/README.md).

| Element | Per leg or bank | Nominal basis |
|---|---|---|
| Main input NMOS / output PMOS | 25/0.5 µm × 100 / 25/0.5 µm × 60 | 2,500 / 1,500 µm effective width per switch |
| Final NMOS / PMOS plate drivers | 20/0.5 µm × 50 / 25/0.5 µm × 50 | 1,000 / 1,250 µm per leg |
| Main flying bank, two | 150 × 50 µm square | 754.51 pF per leg |
| Auxiliary flying bank, two | 12 × 50 µm square | 60.36 pF per bank |
| Gate-boost capacitor, two | 2 × 40 µm square | 6.45 pF per bank |
| Well kickoff / reservoir | 10 / 60 × 50 µm square | 50.30 / 301.80 pF |
| Output capacitance | 20 × 49.85 µm square | 100.00 pF on die |

Nominal MiM values use the pinned typical model's 2 fF/µm² and 0.15 µm
dimension correction. Explicit bottom and flying-node parasitics use the
drawn-area estimate before that correction. The bottom ratio is 0.8046%,
measured on a 50 µm bare plate, and the flying-node allowance is 1%.
The 40 µm gate-boost plates use the same ratios as an estimate. Each main
leg has 6.0345 pF to VSS at its bottom and 7.5 pF at its top. Each
auxiliary flying bank has 0.48276 / 0.6 pF, each gate boost has
0.0514944 / 0.064 pF, and the kickoff has 0.4023 / 0.5 pF. The well end
of the kickoff remains connected to the self-biased reservoir at startup.
[Parasitic characterization](../sim/mim_parasitics.json).

The two main banks alone occupy 0.750 mm² of drawn plate on the chosen
MiM layer. That exceeds the proposed 0.65 mm² macro-area target even before
routing and device spacing. AREA.1 and Area-Eff require a routed layout.

## Reproduce the export

From the repository root with xschem 3.4.7 on PATH and the pinned SKY130A
install discoverable by the simulation harness, run

```sh
python3 design/export_netlist.py --check
```

Omit `--check` to regenerate [charge_pump.spice](charge_pump.spice) after editing
a sheet. The exporter drops xschem's machine-specific path comments and
terminal deck `.end` so that each experiment can include the same subcircuit.
The live testbenches and frozen run evidence are described in the
[converter experiments](../sim/converter/README.md).
