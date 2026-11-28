# Europa reliability and wallet accounting investigation

28 November 2026 — investigation pending. Reports of apparently disappearing funds, synchronisation/RPC problems and explorer interruptions are not yet diagnosed.

## Preserve before intervention

Inventory deployed versions, source commits where known, configuration (redacted), chain heights, tip hashes, peer counts and timestamps independently on the development host, T620 and relevant VPS nodes. Use read-only diagnostics first; no service shutdown, reindex, wallet rescan, repair, migration or node replacement without separately approved backups and a recovery plan. Never copy live database files as though they were a consistent backup. Protect wallet backups offline and verify integrity; never publish secrets.

## Reconcile evidence

Select a common confirmed block height and compare independent block hashes, chainwork (where exposed), chain state, transaction history and wallet-owned outputs. Record exact base-unit amounts, txid/vout, block hash and height, coinbase maturity, spent/unspent status, confirmations, conflicts and reorg evidence. Compare wallet balances by category (confirmed/spendable, immature, pending, watch-only or locked as supported). Treat explorer and treasury records as secondary views, not consensus authority.

Investigate competing hypotheses: stale or forked node, orphaned rewards, reorganisation, wallet scan or indexing lag, spent/change accounting, database inconsistency, RPC failures, treasury ingestion/duplication and actual consensus defects. Do not assume a cause. Preserve original records before correcting anything.

## Exit evidence

Reproduce confirmed faults in isolated environments where possible. Produce a redacted discrepancy ledger with expected and observed values, reproducibility, source location, severity, remediation and regression coverage. Independently verify supply/UTXO totals against original issuance rules, not just displayed wallet totals. Distinguish unresolved reports from verified defects. A successful repair must preserve valid historical balances and survive restart and appropriate reorg/recovery tests.

Public evidence must exclude private keys, wallet backups, credentials, internal host details and sensitive raw logs. Follow the Golden Standard Handbook; operator-reported evidence is not independent verification.
