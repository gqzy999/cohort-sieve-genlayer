# Cohort Sieve

Cohort Sieve lets teams independently check whether a proposed grouping of a public aggregate report can meet a minimum-count policy. It takes pre-aggregated counts with three named dimensions. A caller states the minimum output count and the dimensions that must remain individually visible. The contract returns the most detailed feasible projection or a withholding result.

## Contract and consensus

`plan_report(slug, rows_json, policy)` creates a one-shot record keyed by the caller's wallet and slug. Each input bucket has `[region, band, channel, count]`. No duplicate bucket is accepted. Leader and validators independently compile the policy into a minimum integer and required dimension set. The validator compares both normalized values exactly. A malformed or disputed rule leaves the key unused.

The deterministic planner enumerates all eight dimension subsets, most detailed first. It aggregates counts by the projected keys and keeps the first projection retaining every required dimension and meeting the minimum in every output bucket. Equal-size candidates prefer region, then band, then channel. The record ends as `PLANNED` or `WITHHELD`. Read the result through `get_report(wallet + "/" + slug)`. A used key cannot be replaced, and callers have independent namespaces.

Use public or synthetic aggregate buckets only. Transaction inputs and output records are public. The contract checks a grouping policy, and its result does not establish anonymity, validate upstream counts or prevent differencing across reports.

## Example

Call `plan_report("week-01", '[["north","small","web",2],["north","small","desk",3],["south","small","web",2],["south","small","desk",3]]', "Every output bucket must have at least 5 observations. Keep region. Band and channel are optional.")`. The plan keeps region and band and drops channel. Raising the minimum to six with region still required yields `WITHHELD` under a fresh slug.

## Run

```sh
npm ci
npm test
genvm-lint check contracts/cohort_sieve.py
STUDIO_SIGNERS=ephemeral STUDIO_EVIDENCE_PATH=.private/studionet.json npm run live
npm run verify:live
```

The live runner targets only Stable Studionet (61999), uses official faucet test GEN and sends zero application value. The read-only verification command checks recorded receipts, deployed source bytes and final contract snapshots.

The read-only verifier defaults to `evidence/studionet.json`. To verify another evidence file with the same schema, run `STUDIO_EVIDENCE_PATH=/path/to/studionet.json npm run verify:live`. For expected failures, the live runner records `expectedError` alongside the observed error. The verifier checks the expected reason against the finalized chain receipt.

## Stable Studionet evidence

Contract: [0x3197220e0d05dea0643d67511Afac0d29632ab81](https://explorer-studio.genlayer.com/address/0x3197220e0d05dea0643d67511Afac0d29632ab81)

| Transaction | Final execution |
| --- | --- |
| [deployment](https://explorer-studio.genlayer.com/tx/0x635c184f4620ba4c6776430a1d8e2d1d455ba97b1fec830c9e2cec172ef3283b) | FINALIZED / SUCCESS |
| [published-plan](https://explorer-studio.genlayer.com/tx/0x73ae0f1c660ef4d9bee5c55cd56cadb35e59f533be94dd9ec9add7d016c91548) | FINALIZED / SUCCESS |
| [duplicate-plan](https://explorer-studio.genlayer.com/tx/0x943bb5e65d3b36627e28ddd44de5ab797af58a3be3f3c24c95741c408591fc33) | FINALIZED / ERROR (REPORT_ALREADY_PLANNED) |
| [withheld-plan](https://explorer-studio.genlayer.com/tx/0x4eda6193d1cd9015f3c1854a3ebbda4b0fbd3c4874eaa0f87bd0b1ee0ee8d96d) | FINALIZED / SUCCESS |

[Receipts and state snapshots](evidence/studionet.json) · [GenVM lint and SDK validation](evidence/genvm-lint.txt)
