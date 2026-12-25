# Record 0001 probes

Testbenches behind Appendix B.2–B.7 of
[record 0001](../../../spec/decision-records/0001-stage-topology-and-soa-plan.md).
They are device and fragment probes, **not** simulations of the converter.
They were rewritten from the appendix's text; the original decks named there
by sha256 were never committed and these files do not reproduce those hashes.

`python3 gen.py` writes the netlists and requests. Run one with
`klt sim <name>.request.json --report-out reports/<name>.json`.
`python3 summarize.py` prints the committed results. Reports are append-only.

| Probe | Appendix | Committed result |
|---|---|---|
| `off-state` | B.3 | `tt` 27 °C, VIN 0 and 3.3 V |
| `two-phase-n0` | B.4, both phases | `tt` 27 °C, 3.30 V |
| `restart`, `restart-held` | B.5 | `tt` 27 °C, 3.30 V |
| `precharge-well-op-n0`, `precharge-well-ic` | B.6 | `tt` 27 °C, 3.30 V |
| `screen-n0`, `screen-s1`, `screen-s2` | B.2 | N0, S1, S2 (single corners) |

Not obtained (no result is claimed for these):

- `screen` over P45: batch job `klt-sim-2805d1942cbe`, still pending.
- `precharge-well-op` over P45: batch job `klt-sim-52f77ff4700f`, still pending.
- `two-phase-lowline` (S1, S2, rail 2.920 V): batch job
  `klt-sim-9fc280cea424`, still pending; a local single-corner attempt did not
  finish within its time limit.

Collect a pending job with `klt sim <name>.request.json --attach <job id>`.
