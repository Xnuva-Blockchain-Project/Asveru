# PRF-D4 — protected wallet lifecycle and treasury design

Status: source audit and synthetic policy model, not production implementation.
Aurzola source pin: 155e2ec2861f59a90f98f5fdb5437b63272d5981.

## Verified wallet surfaces

- aurzola-core/src/outputtype.h IsAurzolaWalletOutputType allows only LEGACY,
  P2SH_SEGWIT, BECH32. wallet/rpc/addresses.cpp uses it for receive and change.
  Preserve existing defaults/restrictions; no alias of BECH32M to Quantum Shield.
- wallet/scriptpubkeyman.h offers IsMine, GetNewDestination, Encrypt,
  SignTransaction and FillPSBT; evaluate a dedicated protected manager with
  separate versioned key records. No change to legacy descriptor semantics.
- wallet/walletdb.h has existing CPubKey-based crypted/descriptor records,
  transaction begin/commit/abort and RunWithinTxn. New records and feature
  compatibility must be reviewed; atomic persistence is necessary but alone
  does not prove crash durability. Old clients must refuse unsupported wallet
  formats rather than silently omit protected holdings.
- wallet/crypter.h documents existing AES-256-CBC and EncryptSecret/DecryptSecret.
  Do not assume these formats support authenticated PQ secret records. Review
  audited authenticated encryption, key separation, nonce management, secure
  memory and KDF policy before any new persistence implementation. No new
  cryptographic primitive or secret schema is selected here.
- wallet/spend.h CalculateMaximumSignedInputSize, coin selection and
  wallet/rpc/spend.cpp CreateTransaction/CommitTransaction/FillPSBT require
  actual witness size and independently calibrated resource/fee rules.
- qt/walletmodel.h prepareTransaction, sendCoins and requestUnlock are GUI
  integration points. Keep address/receive/change defaults and existing RPC
  behavior unchanged pending activation.

## Proposed lifecycle

1. Before enabling protected receiving, require a qualified release and
   activation on the current validated chain, synchronization, approved
   provider self-tests, and a separately reviewed confirmation policy.
   Re-evaluate after every tip/reorg. Do not generate a fundable protected
   address before this. A research preview must not offer real addresses.
2. Generate both keys with approved CSPRNG/provider. Bind both public keys
   to the reviewed output commitment. Validate pair consistency. Require
   encrypted wallet for initial candidate; persist both secrets, suite,
   chain identity, ownership metadata and record version atomically, using
   audited encryption with authenticated metadata and no secret logging.
   Do not invent deterministic PQ derivation from existing BIP32 seeds.
3. Prove durable storage, create a consistent encrypted backup, independently
   restore into an isolated wallet and demonstrate both signatures on a
   synthetic challenge before exposing a newly funded key pair. Backup
   integrity alone is not proof of key recovery. No plaintext exports.
   Version backup manifests without secrets; test wrong password, tampering,
   interrupted write, power loss, restored key ownership, rescan and pruning.
   Protect preexisting wallet.dat backups and legacy secrets throughout.
4. Separate confirmed/unconfirmed/immature/watch-only/spendable accounting;
   protected holdings are a classification of existing wallet balances, not
   extra issuance. Both keys are needed for protected spendability. Missing
   keys must be explicitly surfaced; do not make balances disappear.
5. Migration is voluntary and per-transaction. Preview exact selected
   spendable inputs, destination, protected value, legacy change, fees and
   network. Initially no automatic change to protected output unless recovery
   verified for that destination. Bind approval to the complete unsigned
   transaction and fee limit, revalidate current activation, current coins
   and wallet lock before signing/broadcast. Do not reuse approval after
   change, tip change or conflict without a fresh preview. Do not delete
   original keys or auto-sweep; only a normal confirmed on-chain transaction
   moves ownership. Verify both signatures for protected spends and never
   downgrade. If unsupported PSBT/hardware wallets, fail closed and disclose.
6. On restart, reconcile pending migrations against chain/mempool and wallet
   records. On conflict/reorg or activation rollback pause protected operations,
   retain all keys, reconcile actual UTXOs and notify users. No synthetic
   credits, compensating issuance, automatic rebroadcast or fallback spend.
7. Treasury uses the same qualified primitives but separate operator approval,
   verified reserve and recovery, dedicated accounting and coinbase maturity
   checks. Preserve destination rotation, original addresses and scanner
   continuity. No automatic transfer from existing treasury. Explorer and
   payout adapters require independent protected-output classification and
   accounting tests; historical outputs continue to be displayed.

## Qualification matrix

Require isolated test wallet and disposable funds; no real wallet copies.
Cover crash before/after DB commit and backup, wrong password and partial key
restore, old-client rejection, mixed legacy/protected watch/spend accounting,
fee and dust boundaries, stale preview, concurrent spending, locked wallet,
provider faults, unsupported PSBT, rescan, reorg across activation, restart,
and actual backup-to-spend proof. Treasury must reconcile independently.
D2 provider/independent vectors and D3 wire/activation design remain blockers;
do not reserve output type, change production wallet records, activate mainnet
or claim QS-006 passed from this checkpoint.

Initial reusable adoption targets remain all six XNUVA currencies, each with
its own chain-specific activation, wallet, monetary and (where applicable)
staking/revival qualification.

## F2O — native database backup-to-candidate-spend fixture (2 December 2026)

Pre-batch inspection of the consolidated F2N tree, wallet_keys.hpp/cpp,
wallet_keys_tests.cpp, migration model and native wallet/db.h and
wallet/sqlite.cpp confirmed that authenticated envelope generation,
recovery and hybrid signing already exist. No durable database I/O
or native backup-to-spend proof was present in the candidate module.
Reuse the native SQLiteDatabase and DatabaseBatch; no additional
storage engine or candidate cryptographic implementation.

The existing native adapter fixture creates two fresh test directories
under BasicTestingSetup's temporary root. It writes only the encrypted
candidate envelope under a test-only label in a native database
transaction, verifies no-overwrite behavior, leaves a second update
uncommitted, reopens the database, verifies rollback and calls the
existing native Backup API. It opens the separate backup, recovers
both public keys from the persisted envelope and uses that envelope
for the existing signed candidate spend. No real wallet, real funds,
production record names or changes to the wallet loader. The independent
wrapping key and expected commitment remain in memory: this does NOT
prove independent recovery of the wrapping key, process/power-loss
durability, wallet format compatibility, KDF integration or restored
production wallet ownership. No activation or release. Targeted
native fixture execution pending.

## F2P — recovery of the disposable wrapping key from native backup

F2O exact e4505828339d944f83e285959941d721b2b794d3 passed native
adapter suite 1/1 in run 46871444656 at 11:39:17 UTC.
The F2P audit inspected the existing encrypted envelope, native SQLite
backend, CMasterKey serialization and CCrypter. Reuse these rather than
introduce another wallet storage engine, KDF or cryptographic primitive.

The extended test-only fixture commits the encrypted wrapping key and
hybrid envelope in one SQLite transaction. It explicitly cleanses the
original wrapping buffer, reopens the backup, checks bounded fixture
metadata, rejects a wrong passphrase and altered wrapped ciphertext,
and reconstructs the wrapping key and both signing keys from the backup.
All candidate signatures use the recovered envelope and wrapping key.
The authenticated inner envelope is the recovery check, not CBC padding.
Passphrases and keys are disposable, with no secrets logged. Native
legacy passphrase derivation and CBC wrapping are reused only to test
recovery compatibility, not chosen as a production PQ key-management
scheme. No production wallet record names, encryption format, KDF,
wallet loader, or live consensus changes. Same-process fixture, not
a fresh-process/power-loss test; explicit cleansing does not establish
complete erasure of all memory copies. Production authenticated
metadata, KDF review, wallet locking, old-client refusal and independent
restore-to-spend remain open. Targeted CI pending.

## F3A–F3C — reusable native laboratory wallet records

F2W–F2Y exact f87cc5a947c478a5d76789181d34f2b66962f076 passed
2/2 affected suites in run 46884460158 at 12:57:59 UTC. The F3 audit
found the existing encrypted envelope and F2O/F2P SQLite fixture,
but no reusable native database record adapter. Extract record storage,
strict read, authenticated recovery and candidate signing into
wallet/profundus_records.{h,cpp}; compile only into the existing
candidate test executable, not the production wallet library.
No new cryptographic or database engine. Fixed-size v1 laboratory
record keyed by chain and commitment; reject unknown version and
trailing bytes. Caller owns the native transaction; no overwrite,
no automatic commit, check authenticated key ownership before store.
Reading ciphertext is not ownership. No retained unlock state.
The existing fixture now writes and reads the adapter record in its
native transaction and signs its primary candidate spend directly
from the reopened backup. Add negative cases: no transaction,
wrong chain, duplicate, absent/wrong key, missing record, unsupported
version, trailing bytes, altered authenticated ciphertext, rollback
and successful recovery. Existing wrapping-key compatibility fixture
is retained, not a production KDF choice. Targeted execution pending.

This is a laboratory database, not a CWallet record schema. Native
wallet loader's unknown non-tolerable flag rejection exists, but no
production flag is chosen. Before using a real wallet: independently
review authenticated metadata, KDF/key custody and version compatibility,
integrate wallet lock, ownership, backup and migration lifecycle.
No protected receiving, addresses, real funds or mainnet activation.

F3A–F3C correction: run 46887184868 failed to compile the trailing-byte
negative fixture because DatabaseBatch::Write cannot serialize a
DataStream value. Use the existing pair serializer (first then second,
no length prefix) to append exactly one byte. Strict record decoding
and all negative assertions retained. No wallet adapter or production
code change. Replacement targeted qualification pending.

## F3D–F3F — transaction-bound native laboratory signing

F3A–F3C correction 444ce30ead46266b34412ff8518e654e6d41e703 passed
2/2 targeted suites (run 46893561765, 13:49:49 UTC). The existing
record adapter accepted a precomputed candidate spending digest; the
existing migration model is synthetic. Reuse the adapter, shared
transaction commitment and native CheckTransaction/CheckTxInputs,
rather than inventing a second signing or monetary engine.

F3D adds PreviewSpend for unsigned native transactions against an
authenticated coins view: exact chain/tip/height, key commitment,
transaction digest and native fee. Initial laboratory scope is
non-coinbase, confirmed inputs belonging to one protected record.
F3E rechecks the preview, fee cap and dedicated wrapping key before
signing each input from one recovered encrypted record. The original
transaction remains unchanged; no partially signed result is returned.
Recheck the same view before returning. The caller must hold the
appropriate locks; the snapshot is not a cryptographic approval token
or authoritative wallet unlock/activation state. F3F extends the
existing fixture with stale tip, missing input, changed prevout value,
output/sequence changes, duplicate input, preexisting witness,
wrong chain approval, fee cap and key failures, successful one/two
input signing, and injected provider failure with recovery. Existing
candidate validator checks the returned witness. No new module,
network parameters, real wallet or broadcast path. Native script,
sequence/locktime, fee policy, actual CWallet lock and independent
approval integration remain required. Targeted CI pending.
