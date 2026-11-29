# Universal module integration boundaries — proposed implementation contract

No new production module is claimed by this document. Adopt independently
versioned and qualified module commits only; no rebasing or importing a
different cryptocurrency's chain identity.

## Mining (R008, R009, R028, R031–R038)

The currency adapter owns consensus parameters, candidate-block creation,
proof-of-work selection by height, seed/epoch policy, submission, validation,
and reward destination resolution. The reusable engine owns cancellation,
worker lifecycle, CPU/thread limits, nonce partitioning, work refresh,
hash-rate accounting and immutable status snapshots. Existing RandomX
foundation remains pinned. Scrypt is the historical mainnet algorithm;
RandomX mainnet activation is an agreed release target (TR2-K); the
current mainnet rules remain Scrypt until the separately approved forward
activation boundary. See [activation gates](AURZOLA-TR2-RANDOMX-ACTIVATION.md).

GUI and RPC must share the same local block-template safety boundary.
Opt-in mining is off by default. Wallet locking, reorganisation, stale
templates, loss of connectivity, sync and shutdown must be handled explicitly.
Do not expose private keys to the worker or introduce operator/IP quotas.
Do not report a locally found candidate as accepted until validation and
submission succeed. Wallet credit/maturity and treasury reconciliation are
separate release gates. External miners must remain supported.

## Migration (R011–R017, R022, R023)

The shared module orchestrates discovery, preflight, backup, staging,
conversion, reconciliation, explicit commit and rollback. Each adapter
supplies approved legacy paths, chain identity, address and key semantics,
native conversion entry points and compatibility checks.

Use existing native BDB-to-SQLite conversion functionality where applicable.
Do not open the original wallet for modification. Never copy an active
database without a qualified snapshot method. Preserve a verified offline
backup, handle encrypted wallets with local passphrase prompts, and never
log private keys or passphrases. Verify wallet ownership, balances, mature
and immature credits, transaction history and spendability independently.
Chain data must be revalidated or rebuilt when incompatible. Preserve the
legacy installation unless the operator explicitly authorises retirement.

## Qualification boundary

The independent modules must pass unit, integration, restart, failure
injection and recovery tests before Aurzola adopts a pinned version.
Prove isolated regtest behaviour and then real historical-chain operation.
Do not enable mainnet production or change consensus in an adapter merely
because a generic module passes tests.

TR2-N: mainnet development parameters now encode automatic activation at
19000 and provisional epoch 2048. The actual live network has not been
upgraded. Preserve all separate mining and production qualification gates.
