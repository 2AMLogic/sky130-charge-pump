# signoff

The block's [`klt signoff`](https://github.com/2AMLogic/klayout-tools/blob/main/docs/design-evidence-tiers.md)
evidence-tier record. Run from the repository root with klayout-tools
**0.10.10**, the release CI installs.

| File | What it is |
|---|---|
| `block-manifest.json` | The manifest: block, kind (`analog`) and one pointer per item with evidence. |
| `item10.inventory.json` | What item 10 (repo hygiene) attests: the files and the commands that must pass. |
| `item10.attestation.json` | The minted item 10 envelope. The manifest cites it by content hash. |
| `t1-report.json` | The graded report. |
| `repo_hygiene.py` | `npm run lint`: Python and JSON syntax, no stub `package.json` script, the README reproduce section. |

## Grade and check

```
klt signoff --manifest signoff/block-manifest.json
klt signoff --attest 10 --inventory signoff/item10.inventory.json --check signoff/item10.attestation.json
klt signoff --manifest signoff/block-manifest.json --check signoff/t1-report.json
```

The first exits **3** (tier not reached) while any T1 item is unmet: expected,
not a failure. The two `--check` forms exit 0 when the committed record still
holds and 3 on drift.

## What is bound

`LICENSE` and `repo_hygiene.py` are bound by their bytes and
`.github/workflows/ci.yml` by its parsed YAML. `README.md` is presence-only:
routine documentation passes and spec ratification edit it, and lint holds its
reproduce section. Nothing a Loom or Repo-Skills resync rewrites is listed.
Cite the bring-up smoke and harness for no item: they prove the toolchain, not
the block.

## Re-attesting

**Attesting is the repo owner's sign-off.** A red drift check is not a reason
for an agent to regenerate the envelope. A PR whose declared subject is the
hygiene evidence may carry a new one; its body names the files, and the owner
reviews and merges it. After an owner-approved change:

```
klt signoff --attest 10 --inventory signoff/item10.inventory.json -o signoff/item10.attestation.json
# copy provenance.input.content_hash into block-manifest.json, then:
klt signoff --manifest signoff/block-manifest.json --format json -o signoff/t1-report.json
```
