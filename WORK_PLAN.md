# Work Plan

Backlog snapshot from current GitHub label state, maintained by the Guide role.

The body below is a snapshot of GitHub label state as of the last merged docs-maintenance PR — it may lag live labels until the next one merges. The `_Generated:` stamp at the top of the generated region dates the snapshot; `git log -1 -- WORK_PLAN.md` finds the merge that wrote it.

<!-- Maintained automatically by the Guide triage agent. Manual edits are fine but may be overwritten. -->

<!-- guide:plan-body:start -->
_Generated: 2027-01-01T09:22:36Z (snapshot; compare against live labels)_
## Operator Attention: Merge-Risk-Hold Pileup

Judge-approved PRs under a hold (`loom:blocked` or `loom:operator`) — a human merge decision, or the prerequisite shown, is missing.

_None._

## Very Important

`loom:very-important` (one counts per workspace); every stage takes these first.

- **#1**: Draft 3.3 V-to-5.0 V regulated charge-pump target specification and g5v0d10v5 SOA / MIM parasitic budget *(held)*
- **#3**: Capture regulated cross-coupled charge-pump schematic and run 45-corner load, ripple, efficiency, startup, and SOA sweeps *(held)*

## Important

`loom:important`; taken before unlabelled work.

- **#34**: Design a well-bias selector that keeps the flying-node junctions from turning on *(held)*

## Ready

Human-approved issues (`loom:issue`) ready for implementation — excluding held (`loom:blocked`/`loom:operator`/`loom:frozen`), `loom:building`, and issues with an open linked PR (native admission `OPEN_PR`; listed under Issues with Open PRs).

_None._

## Issues with Open PRs (Not Dispatchable)

`loom:issue` issues an open linked PR already holds — native admission would refuse them (`OPEN_PR`); listed with the PR and its stage, not counted above.

_None._

## In Progress

Issues currently being built (`loom:building`).

- **#50**: Redesign the converter: self-biased well and startup, high-line overvoltage limit, shutdown leakage

## PRs Awaiting Review

PRs waiting on Judge (`loom:review-requested`).

- **#52**: Add an all-NMOS converter with start-up and shutdown benches (P45 screens still to run)

## Approved (Awaiting Merge)

PRs that passed review (`loom:pr`); unmarked PRs are queued for Champion auto-merge, PRs marked `*(held …)*` are not (the hold decides), and PRs marked `*(draft: not queued)*` are drafts the Champion queue skips.

_None._

## Proposed

Issues carrying `loom:curated`.

- **#1**: Draft 3.3 V-to-5.0 V regulated charge-pump target specification and g5v0d10v5 SOA / MIM parasitic budget *(curated)* *(held)*
- **#3**: Capture regulated cross-coupled charge-pump schematic and run 45-corner load, ripple, efficiency, startup, and SOA sweeps *(curated)* *(held)*
- **#8**: Champion: Merge-Risk Hold Digest *(curated)*
- **#34**: Design a well-bias selector that keeps the flying-node junctions from turning on *(curated)* *(held)*
- **#50**: Redesign the converter: self-biased well and startup, high-line overvoltage limit, shutdown leakage *(curated)*

## Proposed (Architect / Hermit)

- **#41**: Remove the unused unswept-axis sensitivity override *(hermit)* *(held)*
- **#43**: Remove the unused extra_subckts deck-injection hook and on_result callback from the sim runner *(hermit)* *(held)*
- **#45**: Initialize SKY130 corner tables without runtime registration hooks *(hermit)*
- **#46**: Build simulation records from manifest-validated evidence *(hermit)*
- **#47**: Retire the per-call manifest key allowlist override *(hermit)*
- **#48**: Eliminate live circuit validation during batch replay *(hermit)*

## Epics

_None._

## Backlog Balance

| Bucket | Count |
|------|-------|
| Operator merge-risk holds | 0 |
| Very important | 2 |
| Important | 1 |
| Ready (`loom:issue`, net of holds/building/open-linked-PRs) | 0 |
| In Progress (`loom:building`) | 1 |
| Held, no other bucket | 1 |
| PRs awaiting review | 1 |
| Approved PRs awaiting merge | 0 |
| Curated | 5 |
| Architect / Hermit proposals | 6 |
| Active epics | 0 |
<!-- guide:plan-body:end -->
