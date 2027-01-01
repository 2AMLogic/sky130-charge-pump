# sim

Testbenches and PVT corner results (ngspice). `harness/` carries the generic
sim-harness core (see `harness/README.md`) plus this block's layer on it: the
45-corner deck generator for sky130A 5 V thick-oxide switches, met3 MiM
capacitors and poly resistors, and the transient SOA checker.

The first record for a part of the block is the feedback divider and
comparator (`fb-comparator/`, graded against proposed limits only). The
[integrated converter experiments](converter/README.md) now exercise the
captured circuit. Its [recorded conditions](converter/RESULTS.md) include
failed device screens. The fleet grid and block qualification remain open.

| Path | What it is |
|---|---|
| `harness/` | Generic sim-harness core (PDK resolution, five-corner sweep, deck composition, append-only evidence records) plus `soa.py` and `charge_pump.py`, this block's layer. |
| `nmos-pump/`, `nmos-pump-*/` | The [all-NMOS converter](../design/nmos_pump/README.md): P45 start-up stress and shutdown current, with the generator and the reduction ([README](nmos-pump/README.md)). |
| `device-char/` | On-resistance, gate charge and drain charge per micron of the 5 V switches at all 45 corners: decks, `klt sim` reports and the reduced tables. Device data, not a result for the block. |
| `fb-comparator*/` | Feedback divider and hysteretic comparator: 45-corner bench, ramp-rate control and planted-fault control ([README](fb-comparator/README.md), [results](fb-comparator/RESULTS.md)). |
| `smoke/`, `smoke-fault/` | The bring-up deck -- a cross-coupled doubler on this block's three device families, **not the pump design** -- and its twin with four DC-stressed probe devices planted beside it (the SOA checker's negative control). |
| `tests/` | Hermetic pytest over a stand-in sky130 install: the 45-corner deck generator, the SOA checker on planted faults, the corner wiring. The live probes skip, with their reason, without the PDK or ngspice. |
| `pdk.json` | Which sky130 install and model library the harness resolves (`libs.tech/combined/sky130.lib.spice`). |
| `toolchain.json` | The pin every simulated point is checked against before it runs: open_pdks `f6eeac7dad`, ngspice >= 47, Python >= 3.12. |
| `spiceinit` | The ngspice start-up settings every sky130 canary runs with (`ngbehavior=hsa`, KLU); the runner copies it into every point's workdir as `.spiceinit`, so a result never depends on `~/.spiceinit`. |

The building-block bench in [`well-bias/`](well-bias/README.md) (issue #34,
`well-*/` directories) has records; it is not the pump and grades no spec row.

## Running it

From `sim/`, with the pinned PDK (`~/.ciel/sky130A`) and `ngspice` on `PATH`:

```
python3 -m harness.cli list
python3 -m harness.cli soa smoke [--json]     # device inventory and SOA node pairs; no PDK
python3 -m harness.cli probe                  # ONE point of sim/smoke, scored by the SOA checker
python3 -m harness.cli probe --fault          # ONE point of sim/smoke-fault: the planted faults must be flagged
python3 -m harness.cli probe --corner ss --temp 125 --vin 2.97
```

From the repository root, with nothing but `python3` and pytest:

```
python3 -m pytest layout/tests sim/tests signoff/tests -q -rs
```

That is exactly what `.github/workflows/ci.yml` runs (through
`npm run check:ci`). The live probes run when the pinned tools are present
and skip, printing why, when they are not.

`probe` is a single debug probe and writes no evidence. A grid is never
launched from it: on a fleet worker the 45-corner grid goes to the batch
fleet (`run --backend batch`, below), never a hand-launched loop of ngspice.
On a developer box the generic `python3 -m harness.cli run <slug>` (the
default, `--backend local`) is the grid runner. When a deck needs SOA voltage
measurements, its manifest must specify one `tran` analysis with literal times. Omit `tstart`
or set it to zero so the measurements include startup. Both
recorded and disposable runs score each completed point. A violation makes
`run` exit 1 and identifies the corner, device and metric in the diagnostics
and any saved record. Only `probe` treats the bring-up deck's known violations
as an expected result.

## The 45-corner grid

`harness.charge_pump.SKY130_45_GRID` is process {tt, ff, ss, fs, sf} x
temperature {-40, 27, 125 C} x VIN {2.97, 3.30, 3.63 V}: 45 points, built by
the core's own `corners.build_grid`, each one complete ngspice deck through
`runner.compose_deck`. A sky130 `.lib` section is one *combined* corner (it
fixes the MOS, poly-resistor and MIM-capacitor skews together and includes
every model file), so a corner is a single section name.

The five grid corners pair each MOS skew with nominal resistor and MIM
values. The R/C-skewed sections the library ships (`ss_hh`, `ff_ll`, the bare
`ll` / `hh` / `hl` / `lh` for typical MOS, ...) are registered too, as the
`mos_rc` corner set, for a manifest that needs the flying-capacitor or load
axis; MIM area density is 2 fF/um^2, -11 % / +11.5 % at cap low / high, and
`res_high_po` 325 ohm/sq, -48 / +45 at res low / high. One advertised section
does not exist at the pinned revision: the library's header lists `sf_lh`, the
file never defines it. It is not registered, and a run is refused if its
library lacks a section it asks for.

## The batch backend

```
python3 -m harness.cli run <slug> --backend batch             # generate, submit, collect
python3 -m harness.cli run <slug> --backend batch --step generate          # prints the bundle
python3 -m harness.cli run <slug> --backend batch --step submit  --bundle <dir>
python3 -m harness.cli run <slug> --backend batch --step collect --bundle <dir>
```

The grid goes out as one `klt sim` request (`harness/batch.py`); submission
waits up to 600 s for fleet capacity. `generate` needs no PDK or simulator.
It freezes the manifest and netlist into the bundle
(`sim/<slug>/_build/batch-*/`), and the later steps use those copies, so
editing the testbench after `generate` changes nothing. `--corners`,
`--claim`, `--supersedes`, `--subset-reason`, `--timeout-s` and `--no-write`
are fixed at `generate`.

- **Nothing falls back to local.** A refused submission exits 1 and writes no
  record. Run `submit` again against the same bundle. A job with any unit
  that never ran (still running, interrupted, lost or failed) writes no record
  either; run `collect` again. For lost or failed shards of a split grid,
  the error prints the `klt sim ... --resume` command to run first.
- **The toolchain checked is the worker's**, read from the report: ngspice
  banner and PDK revision. One that drifts from `toolchain.json`, or is not
  stated, exits 3 with no record unless `--allow-toolchain-drift` is given to
  `collect` (or to the all-in-one run).
- **The record is the local path's**: same fields, limits, reconciliation and
  SOA scoring, so a missing, repeated or errored point makes it `error`. Its
  bundle under `corners/<record-id>/` also keeps the request, the circuit
  body and `klt`'s report.
- **`.spiceinit`** travels as `options.ngspice_init`. `klt` warns that it
  cannot verify a batch worker applied it (`batch_ngspice_init_unverified`).
- **Timeouts.** The fleet kills a job at its whole-job ceiling, so a grid
  whose `--timeout-s` (default 300) x points could exceed it is split into
  several jobs. A short deck can lower `--timeout-s` to stay in one.

## Deck conventions

- **Geometry is plain micrometres.** The library sets `.option scale=1.0u`:
  `w=100 l=0.5`, never `100u` / `0.5u`. A suffixed value fails the device
  model's bin lookup ("could not find a valid modelname"); it does not
  silently simulate the wrong size. The 5 V FET model's shortest channel is
  0.5 um.
- **The fragment supplies only the circuit.** Models, the corner section,
  `.temp` and the measurement block are the harness's (see
  `harness/README.md`).
- **MiM bottom-plate parasitic is explicit.** Each flying capacitor carries
  one (`cp_ratio`), as CLAUDE.md requires of pre-layout runs. No deck sets
  it: the harness defines it from `mim_parasitics.json`, which cites the
  record it comes from (`layout/mim_parasitics/`, the measured 50 x 50 um
  plate with nothing underneath). It is an extracted estimate from a curated
  deck, not silicon data, and it supports no efficiency claim; metal routed
  under the plate raises it several times over.
- **PMOS bodies name their n-well.** A PFET's fourth terminal is its well, and
  the SOA checker reads it as such.

## The SOA checker (`harness/soa.py`)

The checker enforces CLAUDE.md's voltage-domain rule on a simulated transient.
It requires fixed device connections and rejects conditional device declarations.
It resolves every `sky130_fd_pr__` device in a deck to its top-level nets,
derives the node pairs each metric needs, and adds one measurement per pair
per sign to the deck (`soa_p<i>_min` / `_max`), which the generic runner
prints back and the checker scores:

| Metric | On every | Bound |
|---|---|---|
| `vgs`, `vgd` | 5 V FET | `<= 5.5 V` (CLAUDE.md) |
| `vds` | 5 V FET | `<= 10.5 V` (CLAUDE.md) |
| `vbs_forward`, `vbd_forward` | every FET's body junctions | `<= 0.3 V` (harness default, pending the spec record) |
| `well_forward` | a PFET's n-well against the substrate | `<= 0.3 V` |
| `vbs_reverse`, `vbd_reverse` | every FET's body junctions, reverse biased | `<= 5.5 V` (model validity; may only be tightened) |
| `vr`, `vf_forward` | a well-bias diode, rated by its own name | `_05v5` -> 5.5 V, `_11v0` -> 11.0 V; `0.3 V` |
| `device_family` | any MOSFET that is not `nfet_g5v0d10v5` / `pfet_g5v0d10v5` | never allowed in the pumped path |
| `plate` | a MiM capacitor | reported only; no ratified value |

Peaks are taken over the whole transient, transients included. A forward
bias is the maximum of the junction's anode-minus-cathode voltage, so a
reverse-biased junction reads negative and a forward-biased one positive,
whatever the device's polarity. The two CLAUDE.md bounds can be tightened in
`Limits` but never relaxed; a node pair whose extrema are missing or not two
finite numbers is an error, never a skipped device; a device the checker
cannot rate is an error too, so a new family forces a decision.

`sim/tests/test_soa.py` proves every metric on inputs with known answers and
every planted fault rejected: a 6 V gate, an 11 V drain, forward-biased NMOS
body, PMOS body and n-well junctions, a 1.8 V FET in the path, an over-rated
diode -- each at its bound (passing) and just past it (flagged). During
bring-up that suite caught a real checker bug (a junction stored in sorted
node order lost its anode/cathode orientation, so a PMOS body 0.45 V above
its source read as reverse-biased): the planted fault was not flagged, and
the checker was fixed.

## What bring-up found

These are properties of the bring-up deck on the pinned models -- inputs to
the topology issue, not results:

- **A cross-coupled doubler with PMOS bodies at VOUT starts in diode mode.**
  Until VIN passes about twice the NMOS threshold the cross-coupled NMOS do
  not hold the flying nodes at VIN - Vth, the PMOS channels have little
  V_SG, and the charge reaches VOUT through the p+ flying-node / n-well
  junctions. The checker reads their forward bias at 0.88 V on the probe
  point and 0.70-1.21 V at the ss / ff / sf extremes of the grid it was
  probed at (0.85-0.94 V over clock edges of 5-20 ns and either soft-start
  ramp tried), against the 0.3 V bound; every gate-oxide, drain,
  NMOS-junction and well-to-substrate metric stays in bounds. A plain n-well process offers no
  other well tie, so the design has to bias or sequence its wells -- hence
  the well-bias diodes CLAUDE.md names. `probe` takes exactly this result as
  the deck's known outcome, so a new violation on the deck is news.
- **A hard start drags a flying node below ground.** Full-amplitude
  complementary clocks on discharged capacitors pulled one 0.39 V below
  ground on the first edge, forward-biasing an NMOS body diode. The bring-up
  deck ramps VIN (and, with it, the clocks) up instead, which removes it.
- **5 pF at 10 MHz is well under 1 mA.** The bring-up deck is sized for the
  harness, with a load of about 50 kohm; it says nothing about the spec's
  10 mA.

## Evidence

Only `run` writes evidence (`sim/<slug>/records/`, append-only; see
`harness/README.md`). The bring-up deck has no record: its grid has been
*composed* for all 45 points, and four single points of it *simulated* on the
pinned PDK (tt / 27 C / 3.3 V on the clean and the planted-fault decks;
ss / 125 C / 2.97 V, ff / -40 C / 3.63 V and sf / 125 C / 3.63 V on the clean
deck).
