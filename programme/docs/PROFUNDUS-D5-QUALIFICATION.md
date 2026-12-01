# PRF-D5 — integrated qualification programme

Status: runner and test matrix only. No node tests, activation or production gate pass.
The consolidated runner reuses D2/D3/D4 tests rather than rebuilding and repeating
the earlier contract suite separately. All evidence is bound to the source revision.

## Fast laboratory batch

From a clean checkout, use a new directory outside the repository:

    python3 programme/qualification/profundus-batch/run_batch.py /tmp/prf-model-evidence

Expected: six protected-output tests and five wallet policy tests. The runner
rejects missing, extra, skipped or failed tests. This is not a native build.

## Native laboratory batch

With CMake >=3.22, OpenSSL >=3.5 development files and C/C++ toolchain:

    python3 programme/qualification/profundus-batch/run_batch.py /tmp/prf-native-evidence --native

Expected: 11 Python model tests and five native CTest entries (two QS contracts,
two QS OpenSSL labs and the classical-plus-PQ candidate). If a model-only run has
already passed on this exact revision, use the native logs as additional evidence;
do not mistake repeated model runs for additional coverage. Exact inventories,
source revisions, dependency pin and logs are checked; results and top-level
logs are checksummed. Build directories are not covered by this manifest.
OpenSSL and compiler availability/version pinning remain external prerequisites.
The runner does not independently prove cryptographic implementation correctness.

## Production-network test matrix — all NOT RUN / BLOCKED

| ID | Evidence needed | Prerequisite |
| --- | --- | --- |
| D5-01 | Independent signature vectors, cross-provider and cross-architecture agreement, malformed encodings, adversarial provider errors | D2 provider selection and independent review |
| D5-02 | Actual protected output creation and spend, both signatures required, wrong chain/key, invalid witnesses, downgrade rejection | D3 reviewed wire format and isolated consensus adapter |
| D5-03 | Deterministic work-budget boundaries, mixed transactions, queue/cache and mempool/block assembly consistency | D3 calibrated resource accounting |
| D5-04 | Historical replay from genesis; compare hashes, UTXO/accounting and subsidy; inventory historical witness collisions | D3 historical compatibility and chain fixture |
| D5-05 | Multiple isolated nodes, old/new rules, preactivation refusal, activation and rollback reorgs | D3 reviewed regtest-only activation |
| D5-06 | Actual encrypted wallet key-pair persistence, backup/restore-to-spend, crash/restart, missing keys and wrong password | D4 implemented wallet storage and signing |
| D5-07 | Voluntary migration, change, fees, rescan, wallet balance accounting, conflicts, no forced migration | D4 real wallet and RPC |
| D5-08 | Treasury accounting, recovery, explorer compatibility; original rotation and maturity preserved | D4 treasury adapter |
| D5-09 | Local provider fault does not mark valid blocks invalid, restart and recovery with no peer misattribution | D2/D3 typed failure propagation |
| D5-10 | Sustained 24–48h operation, reproducible builds and independent review | Integrated isolated candidate |

Use disposable data directories, unique loopback ports, regtest-only peers, no
production wallets, no public peers or mainnet RPC. Before launching actual node
tests, verify binary revision and chain identity; ensure data directories do not
overlap and all processes are cleaned up. No such node harness is implemented here.

## Release boundary

QS-001 through QS-009 remain OPEN. D1 audit, D2 real-provider candidate, D3
synthetic reference, and D4 migration model are not production implementations.
Do not activate, fund protected addresses, deploy or claim mainnet readiness
until the missing implementation and qualification evidence is complete. D6
activation planning cannot approve a height ahead of these prerequisites.
Phoenix rescue remains unchanged. Preserve Golden Standard and six-chain
independent adoption requirements.
