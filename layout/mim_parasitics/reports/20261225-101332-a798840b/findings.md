# MiM plate parasitics, record 20261225-101332-a798840b

klt 0.10.10 (`a798840becfaaf58afc60767ee10e6721539611d`), klayout 0.30.14, open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7, deck `sha256:293a797ec83ffe99843aefb706a2af006bb4a99ebb918687cc7f4ada0c7fa257`. Layout hashes are in `record.json`.

- Extracted estimate from klt's curated `sky130` deck; not silicon data, not a DRC or LVS result, and no efficiency claim.
- Nominal (typical) interconnect corner only.
- The extractor charges coupling only between vertically adjacent metal levels and models no fringe shielding: metal two levels down (met1) does not change the reported substrate term.
- A substrate tie is seen only when the substrate net is also labelled elsewhere; every layout here carries a labelled `VSS` tap for that reason.

## Bare plate, by size

Ratios are to the device capacitance. `cp_top` is the top (flying-node) plate, kept
separate from the bottom-plate `cp_ratio`.

| plate um | device fF | bottom-sub fF | top-sub fF | cp_ratio | cp_top | beyond PDK generator limit |
|---|---|---|---|---|---|---|
| 5 | 53.8 | 1.426 | 0.385 | 2.651% | 0.716% | no |
| 10 | 207.6 | 3.298 | 0.577 | 1.589% | 0.278% | no |
| 20 | 815.2 | 8.896 | 0.962 | 1.091% | 0.118% | no |
| 30 | 1822.8 | 16.968 | 1.346 | 0.931% | 0.074% | no |
| 50 | 5038.0 | 40.534 | 2.115 | 0.805% | 0.042% | yes |

The PDK's Magic generator stops at 30 um per side; `klt gen cap_array` does not.
No rule check here says a larger single plate is legal.

## Area / perimeter fit

`C = area * w^2 + perimeter * 4w + constant`, `w` the drawn `capm` side in um. An array of N
separate units is estimated as N times the unit value; routing between units is not included.

- bottom_to_substrate_ff: area 0.012370 fF/um^2, perimeter 0.047175 fF/um, constant 0.1737 fF (worst residual 0.00%)
- top_to_substrate_ff: area 0.000000 fF/um^2, perimeter 0.009612 fF/um, constant 0.1928 fF (worst residual 0.00%)

## Metal under the bottom plate (50 um)

| layout | bottom-sub fF | bottom-metal fF | ratio to substrate | ratio with metal as AC ground |
|---|---|---|---|---|
| bare | 40.534 | 0.000 | 0.805% | 0.805% |
| under_met2 | 8.362 | 224.180 | 0.166% | 4.616% |
| under_met1 | 40.534 | 0.000 | 0.805% | 0.805% |

## Hand calculation, bottom plate to substrate

`C = Ca * s^2 + Cf * 4s`, `s` the drawn met3 side.

- `magic_tech` (libs.tech/magic/sky130A.tech): Ca = 0.01237 fF/um^2, Cf = 0.04099 fF/um
- `ngspice_table` (libs.tech/ngspice/parameters/typical.spice): Ca = 0.01260 fF/um^2, Cf = 0.03090 fF/um

| plate um | s um | extracted fF | magic_tech fF (diff) | ngspice_table fF (diff) |
|---|---|---|---|---|
| 5 | 6 | 1.426 | 0.445 + 0.984 = 1.429 (+0.2%) | 0.454 + 0.742 = 1.195 (-16.2%) |
| 10 | 11 | 3.298 | 1.497 + 1.804 = 3.300 (+0.1%) | 1.525 + 1.360 = 2.884 (-12.5%) |
| 20 | 21 | 8.896 | 5.455 + 3.443 = 8.898 (+0.0%) | 5.557 + 2.596 = 8.152 (-8.4%) |
| 30 | 31 | 16.968 | 11.888 + 5.083 = 16.970 (+0.0%) | 12.109 + 3.832 = 15.940 (-6.1%) |
| 50 | 51 | 40.534 | 32.174 + 8.362 = 40.536 (+0.0%) | 32.773 + 6.304 = 39.076 (-3.6%) |

`magic_tech` is the source the deck's table was transcribed from, so its agreement checks the
extractor's geometry, not the coefficient. `ngspice_table` is the PDK's separate interconnect
table (widest wire, widest spacing entry, its fringe read as per edge length), applied well
outside the wire widths it tabulates.
Largest difference: 16.2% (explanation threshold 20%).

## Negative control

`w50_tied_to_substrate`: refused = True; labels merged onto one net (CB|VSS): a plate is shorted.

## Default used by the harness

`cp_ratio` = 0.008046 from case `w50_bare` (measured 50 x 50 um plate, the bring-up decks' `mwim=50`; no metal underneath; not the fit).
Top plate, not used by any deck: 0.00042.
