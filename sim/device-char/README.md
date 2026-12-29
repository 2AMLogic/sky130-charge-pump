# 5 V switch characterization

On-resistance, gate charge and drain charge per micron of
`sky130_fd_pr__nfet_g5v0d10v5` and `pfet_g5v0d10v5`, L = 0.5 µm, for switch
sizing. Schematic-level model data: no layout parasitics. It grades no spec
row.

## Reading the tables

`results/` holds plain CSV (and one JSON summary):

| File | Contents |
|---|---|
| `ron.csv` | `ron_ohm_um` for every device, `vgs_v`, `vsb_v`, finger width and corner. |
| `charge.csv` | `charge_fc_per_um` for every device, `quantity`, `level_v`, `vsb_v` and corner. |
| `worst.csv` | Per device, quantity and bias: the largest value and its corner (25 µm fingers). |
| `b8.csv` | Record 0001 section B.8 beside the values measured here. |
| `summary.json` | Finger-width scaling, charge numerics, toolchain and batch job ids. |

Resistance is Ω·µm: divide by the total width in µm to get Ω. Charge is
fC/µm: multiply by the total width. Magnitudes are tabulated; signs are in the
reports.

- `vgs_v`, `vsb_v` and `level_v` are magnitudes; for the PFET read `V_SG` and
  `V_BS` (well above source). `vsb_v = vin` is the corner's input rail.
- The grid is process {tt, ff, ss, fs, sf} × {−40, 27, 125 °C} × `VIN`
  {2.97, 3.30, 3.63 V}. `VIN` enters only through `vsb_v = vin`; elsewhere the
  three `VIN` rows are the same device state and `worst.csv` says `any`.
- `ron`: `V_DS` = 50 mV, DC.
- `qg_gate`: gate charge from `V_GS` = 0 to `level_v`, drain tied to source.
  `qg_drain` is the drain's share of that transition (the source takes a
  like share).
- `qd_drain`: drain charge from `V_DS` = 0 to `level_v` with the device off
  (junction plus overlap). `qd_gate` is the gate's share (Miller charge).
  A hard-switched estimate adds `qg_gate` and `qd_gate`; it is not a
  simulated gate-charge curve under load.

## Worst case at a glance

Largest over the 45 corners, with `tt` 27 °C in brackets. `VIN` = 3.30 V for
the typical value where `vsb_v = vin`. The full bias grid is in `worst.csv`.

| Quantity | NMOS, `V_SB` = 0 | NMOS, `V_SB` = `VIN` | PMOS, `V_BS` = 0 | PMOS, `V_BS` = `VIN` |
|---|---|---|---|---|
| R_on at 5.0 V drive (Ω·µm) | 2414 (1786) | 2787 (1998) | 6514 (5053) | 8090 (6096) |
| R_on at 3.3 V drive (Ω·µm) | 3090 (2193) | 3906 (2623) | 8904 (6774) | 12782 (9364) |
| Gate charge to 5.0 V (fC/µm) | 8.39 (8.18) | 7.95 (7.66) | 7.36 (7.13) | 6.66 (6.32) |
| Off-state drain charge to 5.0 V (fC/µm) | 3.82 (3.36) | 3.36 (2.98) | 3.29 (3.08) | 2.73 (2.55) |

The worst corner differs by device and quantity (R_on: hot, `fs` or `ss` for
the NMOS, `ss` for the PMOS; gate charge: hot `ff`; drain charge: hot `fs`
for the NMOS, `sf` for the PMOS), so size each from its own row.

## Width scaling

On-resistance is measured at 100 µm total width drawn as 25 µm fingers
(`m=4`) and as 5 µm fingers (`m=20`), which fall in different model width
bins. Ratio of the 5 µm value to the 25 µm value over all corners and `V_SB`:

| `V_GS` range | NMOS | PMOS |
|---|---|---|
| ≥ 4.5 V | 0.957 – 0.995 | 1.018 – 1.051 |
| ≥ 2.97 V | 0.957 – 1.002 | 1.018 – 1.052 |
| all (from 1.5 V) | 0.940 – 1.169 | 0.339 – 1.052 |

Per-micron scaling holds to about 5 % with 2.97 V of drive or more. It does
**not** hold near threshold (low `V_GS` with the body at `VIN`): there the
finger width moves the threshold, and the PMOS differs by up to a factor of
three. Do not scale the low-drive rows to another finger width. Multiplicity
(`m`) is exact in simulation and was not tested as a separate variable.
Charge is measured with 25 µm fingers only.

## Record 0001 section B.8

Every number in B.8 (the resistance table, the 36 mA branch, the junction
currents, both thresholds and both gate capacitances) is reproduced within
0.2 %, which is the rounding of the record's printed values; see
`results/b8.csv`. B.8 is on PR #7 (head `c929c01`), not on `main`, so its
values are transcribed in `b8_reference.json`.

The transient gate charge is not the B.8 capacitance times voltage: that
capacitance is taken at one bias (1.7 V), while the charge integrates the
whole curve.

## Assumptions and limits

- Junction capacitance needs diffusion geometry, which the subcircuits default
  to zero. The charge decks assume a 0.5 µm stripe at each end of each finger
  (as record 0001 B.9). Shared diffusions or a longer HV drain change
  `qd_drain`. The resistance deck keeps the default geometry, as B.8 does.
- At `ss` 125 °C 2.97 V, a 10× finer time step changes no charge measurement
  by more than 0.03 %; a 10× slower ramp by no more than 1.5 %
  (`summary.json`).
- Model bin checks are on (`ng_nomodcheck` is not set, unlike
  `sim/spiceinit`).
- Biases stay within `|V_GS|`, `|V_GD|` ≤ 5.5 V and `|V_DS|` ≤ 10.5 V by
  construction. The B.8 junction-current branches forward-bias a junction on
  purpose.

## Regenerating

From this directory:

```
python3 gen.py
klt sim ron.request.json    --backend batch --wait-for-capacity 600 -o _build/ron    --portable-paths --report-out reports/ron.json.gz
klt sim charge.request.json --backend batch --wait-for-capacity 600 -o _build/charge --portable-paths --report-out reports/charge.json.gz
for s in check-fine check-slow b8-threshold b8-gatecap; do   # one corner each
  klt sim $s.request.json --backend local -o _build/$s --portable-paths --report-out reports/$s.json.gz
done
python3 reduce.py
```

Committed reports are evidence: a rerun that changes them needs a note saying
why. `sim/tests/test_device_char.py` checks, without a PDK, that the decks are
the generator's and the tables follow from the reports.
