# layout

Physical verification (DRC/LVS) and its tooling, on sky130A through
[klayout-tools](https://github.com/2AMLogic/klayout-tools) (`klt`). Nothing
here is the charge pump's layout yet -- no schematic exists -- so nothing here
is DRC or LVS evidence for the block. What exists is the toolchain, pinned and
proven on this block's three device families.

| Path | What it is |
|---|---|
| `toolchain.json` | The klt / klayout pin: the exact `klt` commit every layout/ runner verifies against, the subcommands they invoke, and the `klayout` floor. Its `_comment` is append-only (a new paragraph per pin bump, never an edit). |
| `toolchain_pin.py` | The one shared check every layout/ runner imports before it does anything (`require_pinned()`), and a CLI: `python3 layout/toolchain_pin.py [--json]`. |
| `smoke/run_smoke.py` | The device-recognition smoke: draws one `sky130_fd_pr__nfet_g5v0d10v5`, one `pfet_g5v0d10v5` and one `cap_mim_m3_1` with `klt gen`, composes them, and runs `klt drc` / `extract` / `lvs` with three planted LVS corruptions as negative controls. The DRC gate takes zero violations with either `clean` or a `clean_partial` whose unchecked rule families are all named in `DISCLOSED_UNCHECKED`. |
| `smoke/reports/<record-id>/` | Append-only evidence: one directory per run, `findings.md` and `record.json` beside every raw report, the stream, the references and the request documents. `smoke/reports/LATEST` names the newest. |
| `mim_parasitics/run_mim_parasitics.py` | Plate parasitics of the met3 MiM unit at several sizes (`klt gen` / `draw` / `extract --parasitics`), with metal under the plate, a hand calculation, and a plate-tied-to-substrate negative control. |
| `mim_parasitics/reports/<record-id>/` | Append-only evidence, `findings.md` first; `LATEST` names the newest. `sim/mim_parasitics.json` cites one and carries the harness's `cp_ratio`. |
| `tests/` | Hermetic pytest: the pin against a stand-in `klt`, and the committed record read as a reviewer would (no `klt` needed). |

## The pin

`layout/toolchain_pin.py` is checked, not merely recorded. It reads
`klt --help` for every `klt_required_commands` entry, `klt version --format
json` for the pinned commit and a clean checkout, and the `klayout` release
`klt` runs on against `klayout_package_min`. Exit 0 when every check holds; 1
when `klt` cannot run or lacks a required subcommand (a tooling error: the
runner needs it, and the message names the install command); 2 for a
malformed pin; 3 for drift, a build that is not the pinned one.

A fleet worker's `klt` moves forward on its own schedule, so a moved build
is refused (exit 3) until the smoke is re-run on it and the pin bumped with
its append-only paragraph. That is deliberate: a deck or report taken on a
different build is not comparable with the records under `smoke/reports/`.

## Running it

From the repository root, with `klt` on `PATH` and a sky130A install
resolvable (`~/.ciel/sky130A`, the pin `sim/pdk.json` names). If the `klt` on
`PATH` is not the pinned build, leave it in place and pass the pinned release to
any runner with `--klt "uvx --from klayout-tools==0.10.10 klt"`:

```
python3 layout/toolchain_pin.py                      # the pin against the installed klt
python3 layout/smoke/run_smoke.py                    # draw, check, record a new report
python3 layout/smoke/run_smoke.py --check layout/smoke/reports/$(cat layout/smoke/reports/LATEST)
python3 layout/mim_parasitics/run_mim_parasitics.py  # extract, record a new report
python3 layout/mim_parasitics/run_mim_parasitics.py --check layout/mim_parasitics/reports/$(cat layout/mim_parasitics/reports/LATEST)
python3 -m pytest layout/tests -q                    # hermetic: no klt, no PDK
```

`--check` verifies the toolchain pin, the mandatory gates and the bundle's
input digests. It checks each placed block against its GDS cell and geometry
digest, and the extraction report against the stream, netlist and device
terminals. Each LVS report must identify the expected reference and comparison
options and support its recorded outcome. The klt extraction, DRC and LVS
checks read their inputs from the bundle.

## What the smoke found

The record under `smoke/reports/LATEST` is the evidence; in short, on
klt `0.10.10` (`a798840becfa`) and open_pdks `f6eeac7dad`:

- **Device recognition works.** `klt extract --pdk sky130A` writes
  `sky130_fd_pr__nfet_g5v0d10v5`, `sky130_fd_pr__pfet_g5v0d10v5` and
  `sky130_fd_pr__cap_mim_m3_1` for the three devices: the `hvi` (75/20) marker
  selects the 5 V FET, the `capm`/`met3` stack the met3 MiM. `klt lvs` matches
  that layout against a reference written in the PDK's simulation form and
  refuses a reference that substitutes a 1.8 V FET, miswires the capacitor or
  drops the PFET.
- **`compare_mos_flavour` is load-bearing.** The same 1.8 V reference
  *matches* the 5 V layout without it. Every LVS request this repo writes sets
  it (and `anchor_top_level_pins`).
- **`klt drc` is `clean_partial`, and that is not a sign-off.** Zero violations
  from the 68 rules of the curated `sky130` deck that apply to this stream (it
  models 154 and lists 348 it does not). It names two unchecked families: the
  `capm` MiM rules it has not transcribed, and the thick-oxide `hvi`,
  `hvdifftap`, `hvpoly` and `hv.*` rules. The deck reports `released: true`,
  which is a release label and says nothing about these devices being signed
  off. The PDK's own decks do not close the gap on their own: its default
  `sky130A.lydrc` ships with `FEOL = false`, and the maintained
  `sky130A_mr.drc` (`-rd feol=true`) runs the `capm` and `hvi` rules but
  reports `coverage_unknown`. No DRC result from `klt` covers this block's
  devices' own rules.
- **The earlier record said `clean`.** `smoke/reports/20261220-094615-213e27f1`
  was taken on a build that answered `clean` with the same rules unchecked
  ([klayout-tools#10032](https://github.com/2AMLogic/klayout-tools/issues/10032),
  fixed by
  [klayout-tools#10040](https://github.com/2AMLogic/klayout-tools/pull/10040)).
  It is kept unchanged as historical evidence; the current record says why it
  supersedes it. Re-running its `--check` needs the old build and a checkout at
  `803b1c6`.
- **Two limits of a matching `klt lvs`** are recorded with it: the MiM
  capacitance is not compared (the reference is in `subckt-call` form), and
  only `L` / `W` of each FET are compared (`AS`, `AD`, `PS`, `PD` are secondary
  parameters the comparer never reads).
