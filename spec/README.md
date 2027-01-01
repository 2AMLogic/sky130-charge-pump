# spec

The target specification and its decision records. The specification is
**partially ratified** on merge under `CLAUDE.md`. Record 0002 covers the
input conditions IN.1 and IN.3 and device screens SOA.1–3 and SOA.6.
Converter performance, peak output and area remain proposed pending the
measurements listed in the target specification.

| File | What it is |
|---|---|
| [`target-spec.md`](target-spec.md) | the seven target rows with every row's test condition, the bounds added for review, the verification conditions (45-point grid, loads, capacitances), the device SOA mapping, the regulation and dropout budget, the negative controls and the open review items |
| [`decision-records/0001-stage-topology-and-soa-plan.md`](decision-records/0001-stage-topology-and-soa-plan.md) | the decisions behind the rows: the doubler core and its phase sequence, the switch drive, the highest-potential n-well bias strategy, regulation, start-up and shutdown, the linked sizing equations with a worked example, MiM parasitic accounting, the terminal-stress audit, and the device screen the switch resistances come from |
| [`decision-records/0002-partial-ratification.md`](decision-records/0002-partial-ratification.md) | what is ratified and what is not, the graded points per row, the disposition of each review item, the sizing validation and the carried risks |
| [0003 integrated converter candidate](decision-records/0003-integrated-converter-candidate.md) | proposed schematic choice, sizing, nominal delivery measurements and blocking junctions |
| [0004 all-NMOS converter](decision-records/0004-all-nmos-converter.md) | proposed: NMOS output and input switches that need no pumped well, one pumped well left in each level shifter, an output limit set by the plate rail, and nodes kept off the supply rails at rest |

Decision records are named `NNNN-<slug>.md`, one decision set per record,
append-only: a record that turns out wrong is superseded by a new one, never
edited to match a later outcome. A record does not make itself binding.
