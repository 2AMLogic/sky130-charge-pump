# Work Log

Chronological record of completed work in this repository, maintained by the Guide role.

Entries are grouped by date, newest first. Each entry references the merged PR or closed issue.

<!-- Maintained automatically by the Guide triage agent. Manual edits are fine but may be overwritten. -->

## Archives

## Entries

### 2027-01-01

- **PR #49**: sim: integrated charge-pump candidate and its measured SOA and regulation misses

### 2026-12-31

- **PR #40**: spec: partially ratify the charge-pump target specification (rows and SOA limits)

### 2026-12-30

- **PR #39**: sim: feedback divider and hysteretic comparator, trip points at 45 corners
- **Issue #36** (closed): Design the feedback divider and hysteretic comparator and check trip points at 45 corners

### 2026-12-29

- **PR #7**: docs: draft proposed target spec and topology/SOA decision record
- **PR #38**: sim: well-bias selector bench; no candidate meets 0 V (steady record pending)
- **PR #37**: sim: 5 V switch on-resistance and gate/drain charge per micron at 45 corners
- **Issue #35** (closed): Measure on-resistance and gate charge of the 5 V switches at all 45 corners

### 2026-12-28

- **PR #22**: Add T1 signoff manifest and attest item 10 (owner merge required)
- **Issue #17** (closed): Add a T1 signoff manifest and attest item 10 (repo hygiene)

### 2026-12-26

- **PR #29**: refactor(sim): share SOA reporting and record writing between the runners
- **PR #27**: refactor(sim): decide a grid's verdict once, in analyze_results
- **Issue #28** (closed): Share SOA reporting and record writing between the local and batch runners
- **Issue #26** (closed): Use one simulation verdict for local, batch, and recorded runs

### 2026-12-25

- **PR #24**: refactor(soa): remove the test-only extrema_from_traces path
- **PR #23**: feat(sim): send the 45-corner grid through a klt sim batch request
- **Issue #18** (closed): Remove the test-only trace-input path (extrema_from_traces) from the SOA checker
- **Issue #14** (closed): Send the 45-corner grid through a klt sim batch request from the harness
- **PR #21**: Extract MiM plate parasitics and replace the 5 % bottom-plate placeholder
- **PR #20**: Re-take the layout smoke on klt 0.10.10 and gate on clean_partial
- **Issue #16** (closed): Extract the MiM flying capacitor's plate parasitics and replace the 5 % bottom-plate placeholder
- **Issue #15** (closed): Re-take the layout smoke on a released klt and gate on the corrected clean_partial DRC verdict

### 2026-12-24

- **PR #13**: refactor(sim): remove unused SOA _difference and pdk.REPO_ROOT
- **Issue #12** (closed): Remove unused SOA _difference method and pdk.REPO_ROOT constant in sim/harness

### 2026-12-21

- **PR #9**: docs: write the roadmap

### 2026-12-20

- **PR #5**: feat: stand up sky130 harness with 45-corner SOA checker and klt pin
- **Issue #2** (closed): Verify layout/toolchain.json klt DRC/LVS smoke and 45-corner SKY130 g5v0d10v5 + MIM simulation harness
