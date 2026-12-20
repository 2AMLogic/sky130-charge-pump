# Layout device-recognition smoke -- 20261220-094615-213e27f1

Status: **PASS**. Run 2026-12-20T09:46:15+00:00 with klt 0.10.8.dev285+g213e27f14aa3 at `213e27f14aa3cf0a262a84777996603f456c2a48` (klayout 0.30.14) on sky130A `open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7` (resolved via search root: ~/.ciel). Curated deck `sky130`: `sha256:4c9f613f8c991fb5bac882b4db0ee4a22cb6b8a6b8c93bc7e7869c2c8ceefc7a`, **not a released deck**.

This is the layout harness's gating proof on sky130A -- one `sky130_fd_pr__nfet_g5v0d10v5`, one `sky130_fd_pr__pfet_g5v0d10v5` and one `sky130_fd_pr__cap_mim_m3_1` drawn with `klt gen` and composed with `klt gen-compose` -- not the charge pump's layout.

## Verdicts

| verdict | result | gated | what was seen |
|---|---|---|---|
| pdk_version | pass | yes | klt pdk find --pdk sky130A reports 'open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7'; sim/toolchain.json pins 'open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7' |
| gen | pass | yes | three klt gen blocks drawn on sky130A: nfet_g5v0d10v5 (hvi marker present), pfet_g5v0d10v5 (hvi marker present), one 5 x 5 um met3 MiM unit |
| compose | pass | yes | klt gen-compose placed the three blocks in a row and labelled 10 of 10 top-level nets |
| drc_curated | pass | yes | klt drc --deck sky130: status 'clean', 0 violation(s), 68 rule(s) checked |
| extract_devices | pass | yes | klt extract --pdk names nfet -> sky130_fd_pr__nfet_g5v0d10v5, pfet -> sky130_fd_pr__pfet_g5v0d10v5, sky130_fd_pr__model__cap_mim -> sky130_fd_pr__cap_mim_m3_1 |
| lvs_match | pass | yes | klt lvs against reference.spice (the reference names the three drawn devices): status 'match', 0 error(s), devices matched 3/3 |
| lvs_wrong-flavour | pass | yes | klt lvs against reference.wrong-flavour.spice (the NFET is a 1.8 V core device (sky130_fd_pr__nfet_01v8) where the layout drew the 5 V thick-oxide one): status 'mismatch', 6 error(s), device.class error naming the layout's nfet__hvi |
| lvs_broken-topology | pass | yes | klt lvs against reference.broken-topology.spice (the MiM top plate is wired to the NFET drain (ND) instead of CT): status 'mismatch', 3 error(s) |
| lvs_missing-device | pass | yes | klt lvs against reference.missing-device.spice (the PFET is absent from the reference): status 'mismatch', 6 error(s) |
| lvs_wrong-flavour-unchecked | pass | no | the same 1.8 V reference without compare_mos_flavour: status 'match' |
| no_host_paths | pass | yes | no report carries an absolute host path |

## What `klt extract --pdk` recognized

| deck class | model written | nets |
|---|---|---|
| nfet | `sky130_fd_pr__nfet_g5v0d10v5` | ND NG NS NB |
| pfet | `sky130_fd_pr__pfet_g5v0d10v5` | PD PG PS PB |
| sky130_fd_pr__model__cap_mim | `sky130_fd_pr__cap_mim_m3_1` | CB CT |

The `hvi` (75/20) marker is what selects the 5 V device: without `--pdk` the same devices extract as bare `M` cards, and a layout without the marker binds the deck's default 1.8 V flavour.

`compare_mos_flavour` is what makes `klt lvs` refuse the wrong-flavour control: the same 1.8 V reference compares `match` without the flag and `mismatch` with it. Every LVS request this repo writes sets it.

## How far `klt drc` reaches on these devices

The curated deck models 154 rules (68 of them applied to this stream) and lists 347 it does not model. Of those, 4 `hvi.*`, 14 `hvdifftap.*`, 2 `hvpoly.*`, 6 `hvtp.*`, 3 `hvtr.*`, 7 `hvntm.*`, 8 `capm.*`, 5 `cap2m.*` concern exactly these device families.
A `clean` verdict from the curated deck therefore does **not** establish that the thick-oxide devices or the MiM capacitor meet their own design rules; it establishes that the stream passes every rule the deck does model. No DRC sign-off for this block's devices exists until that changes: 2AMLogic/klayout-tools#10032.

> klt: hvi (75/20) marks sky130's 5V-gate/10.5V-drain thick-oxide voltage domain (see sky130.lvs's ngate_high_voltage/pgate_high_voltage). This curated deck models it for MOS device recognition/model binding (issue #1369: sky130_fd_pr__nfet_g5v0d10v5/pfet_g5v0d10v5 under --pdk) and for one DRC rule (nwell.enclosed.hvi.1, nwell.9, issue #3031); no other DRC rule here reads hvi, so every rule still applies its general-case threshold to geometry drawn inside hvi (e.g. diff.width.1 checks difftap.1's 0.15 um where the real DRM's medium-voltage column, difftap.14, requires 0.29 um -- not transcribed in this deck yet).

## The PDK's own decks through `klt drc --engine klayout`

| run | deck | status | what ran |
|---|---|---|---|
| default | `sky130A.lydrc` | coverage_unknown (exit 4) | 145 rule categories, 0 violation(s); capm rules absent, hvi rules absent; klayout 0.30.12 (differs from the tested engine) |
| mr-feol | `sky130A_mr.drc` | coverage_unknown (exit 4) | 244 rule categories, 0 violation(s); capm rules present, hvi rules present; klayout 0.30.12 (differs from the tested engine) |

The default `sky130A.lydrc` this PDK ships hardcodes `FEOL = false`, so `--engine
klayout --pdk sky130A` alone checks only BEOL and OFFGRID -- none of the diffusion,
well, poly, implant or MiM rules. `sky130A_mr.drc` exposes `feol` / `beol` /
`offgrid` / `seal` / `thr` as `-rd` globals (see `klt pdk decks`); with `feol=true`
it is the route on this install that exercises the `capm` and `hvi` rules. Both runs
report `coverage_unknown` (exit 4): klt cannot measure which rules a native deck
executed, so neither is a clean verdict either. A native run also uses the standalone
`klayout` application, which is a separate install from the pip module `klt` itself
runs on; a version difference is reported, not refused.

## What `klt lvs` did not compare

- `AS`, `AD`, `PS` and `PD` are secondary parameters that KLayout's comparer never reads: only `L` and `W` of each FET were compared.
- The MiM capacitance was **not compared**: the reference is in the PDK's simulation form (`reference.form: subckt-call`) and klt has no sheet-capacitance data for it, so `C` is a placeholder on the reference side and the capacitor was matched on topology and class alone. A plain-element reference carrying a real `C` value is the way to compare it.

## Reading the record

Every file beside this one is the run's own: `*.json` are verbatim `klt --format json` reports, `*.request.json` the request documents, `reference*.spice` the LVS references, `smoke_devices.gds` the composed stream and `record.json` the digests and verdicts (`provenance.klt` is the build; the pin it was checked against is layout/toolchain.json). Re-verify with `python3 layout/smoke/run_smoke.py --check <this directory>`.
