# spec

The target specification and its decision records. The specification is
**partially ratified**: only the rows marked `RATIFIED` in it, with the scope
record 0002 states, are limits. The rest is `proposed`. Ratification follows
`CLAUDE.md`.

| File | What it is |
|---|---|
| [`target-spec.md`](target-spec.md) | the seven target rows with every row's test condition, the bounds added for review, the verification conditions (45-point grid, loads, capacitances), the device SOA mapping, the regulation and dropout budget, the negative controls and the open review items |
| [`decision-records/0001-stage-topology-and-soa-plan.md`](decision-records/0001-stage-topology-and-soa-plan.md) | the decisions behind the rows: the doubler core and its phase sequence, the switch drive, the highest-potential n-well bias strategy, regulation, start-up and shutdown, the linked sizing equations with a worked example, MiM parasitic accounting, the terminal-stress audit, and the device screen the switch resistances come from |
| [`decision-records/0002-partial-ratification.md`](decision-records/0002-partial-ratification.md) | what is ratified and what is not, the graded points per row, the disposition of each review item, the sizing validation and the carried risks |

Decision records are named `NNNN-<slug>.md`, one decision set per record,
append-only: a record that turns out wrong is superseded by a new one, never
edited to match a later outcome. A record does not make itself binding.
