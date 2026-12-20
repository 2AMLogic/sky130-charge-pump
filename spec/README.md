# spec

The target specification and its decision records. Both files carry
`Status: proposed`: they are drafts for the EE and market reviews that
`CLAUDE.md` requires, not limits anyone may cite yet. Ratification is a
later pull request that changes the status lines; until then the README's
own table and this directory can differ.

| File | What it is |
|---|---|
| [`target-spec.md`](target-spec.md) | the seven target rows with every row's test condition, the bounds added for review, the verification conditions (45-point grid, loads, capacitances), the device SOA mapping, the regulation and dropout budget, the negative controls and the open review items |
| [`decision-records/0001-stage-topology-and-soa-plan.md`](decision-records/0001-stage-topology-and-soa-plan.md) | the decisions behind the rows: the doubler core and its phase sequence, the switch drive, the highest-potential n-well bias strategy, regulation, start-up and shutdown, the linked sizing equations with a worked example, MiM parasitic accounting, the terminal-stress audit, and the device screen the switch resistances come from |

Decision records are named `NNNN-<slug>.md`, one decision set per record,
append-only: a record that turns out wrong is superseded by a new one, never
edited to match a later outcome. A record does not make itself binding.
