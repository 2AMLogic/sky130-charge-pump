# Record 0001 probes

Testbenches behind Appendix B of
[record 0001](../../../spec/decision-records/0001-stage-topology-and-soa-plan.md).
They are device and fragment probes, **not** simulations of the converter.
The B.2–B.7 testbenches were rewritten from the appendix. The historical
decks cited by hash remain unavailable. B.8 and B.9 record new runs against
the exact decks and requests alongside them.

`python3 gen.py` writes the netlists and requests. Run one against the
pinned SKY130 install with `klt sim <name>.request.json --timeout-s 120 --report-out <new-report.json>`.
`python3 summarize.py` prints the committed results. Reports are append-only.
The well delivery requests grade the signed junction peaks against 0 V.
They include fixed-well controls that are expected to return `fail` while
still producing measurements.

| Probe | Appendix | Committed result |
|---|---|---|
| `off-state` | B.3 | `tt` 27 °C, VIN 0 and 3.3 V |
| `two-phase-n0` | B.4, both phases | `tt` 27 °C, 3.30 V |
| `restart`, `restart-held` | B.5 | `tt` 27 °C, 3.30 V |
| `precharge-well-op-n0`, `precharge-well-ic` | B.6 | `tt` 27 °C, 3.30 V |
| `screen-n0`, `screen-s1`, `screen-s2` | B.7 | N0, S1, S2 (historical width warning) |
| `screen-binned-tt`, `screen-binned-hot`, `screen-binned-cold` | B.8 | `tt` at all three input voltages, S1/S2 and S3/S4, with model checks enabled |
| `threshold-binned`, `gate-cap-binned` | B.8 | N0, tangent extrapolation and 1 MHz gate capacitance |
| `well-delivery-n0`, `well-delivery-highline`, `well-delivery-cold` | B.9 | Two-phase held-output tests at N0, `tt` 27 °C at 3.63 V, and S3/S4 |
| `well-precharge` | B.9 | Prescribed output ramp at N0, with the auxiliary well biased before the ramp |

Historical requests without a collected result:

- `screen` over P45: batch job `klt-sim-2805d1942cbe`, still pending.
- `precharge-well-op` over P45: batch job `klt-sim-52f77ff4700f`, still pending.
- `two-phase-lowline` (S1, S2, rail 2.920 V): batch job
  `klt-sim-9fc280cea424`, still pending; a local single-corner attempt did not
  finish within its time limit.

Collect a pending job with `klt sim <name>.request.json --attach <job id>`.
