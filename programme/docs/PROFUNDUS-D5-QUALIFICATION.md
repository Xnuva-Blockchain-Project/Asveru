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

## F2Q–F2S — accelerated integrated qualification preparation

F2O passed at e4505828339d944f83e285959941d721b2b794d3 (run 46871444656).
F2P at 8f57dc719ba53d03860f22c8d269d47689e093e4 was compiling at intake.
Use a cumulative descendant branch to preserve its evidence.

F2Q reuses the existing signed native fixture, CandidateBlockSession
and child CCoinsViewCache. Exercise chained candidate spends, budget
exhaustion, invalid signatures, local failure and discarded staged
state; not ConnectBlock, actual undo/reorg or legacy validation.
F2R observes the existing complete two-input hybrid adapter serially
and with zero/three background workers, 100 samples each after 10
warmups. No timing-derived consensus costs. One native build for
both changes; Python-only identity changes no longer trigger it.

F2S extends run_batch.py with frozen-commit guard, fresh integrated
build, full CTest inventory and JUnit evidence, optional extended
functional suite and CSV results. Core mode does not repeat the older
research harness. After GitHub development and clean dev-machine
build, run on T620 in a separately isolated lab with OpenSSL >=3.5,
CMake, compiler, Qt6 (unless headless), functional dependencies and
adequate free space. Select parallelism to protect production services.

    python3 programme/qualification/profundus-batch/run_batch.py \
      /path/to/new-evidence --core --expected-commit FROZEN_FULL_SHA \
      --isolated --jobs 4 --functional

The isolation flag is an operator declaration, not a network sandbox.
No live data or peers. Headless explicitly omits GUI and requires
separate GUI evidence. Missing, failed, skipped or unrun tests require
review, never silent acceptance. No actual machine campaign or production
gate pass claimed; runner implementation still needs qualification.

Workflow correction: the first grouped push (047d073) failed during
workflow parsing before any build. Corrected the native CTest command
and added a lightweight runner entrypoint/required-arguments check.
No native qualification credited to that failed workflow.

### Historical scan preparation

F3G–F3I extend the existing witness inventory with bounded descriptor
files and same-tip partitioned native comparison. See R5H-F2A for exact
operator instructions. Python-only checks are qualified separately.
Actual archival capture and native UTXO scan require isolated chain
data; do not confuse prepared tooling with the D5-04 evidence gate.

## F3J–F3L — integrated campaign evidence accounting

F3G–F3I exact 3c066504a6e94132fc8ff558030b426828bab307 passed six
historical tooling tests in run 46916238728 at 15:34:37 UTC.
No historical chain data was captured or reconciled.

F3J audits the existing T620 runner and native functional runner
rather than replacing either. With BUILD_BENCH explicitly OFF,
extract the pinned literal extended test inventory (including argument
variants) without importing or executing the runner. F3K checks
JUnit and CSV result identities against expected lists, rejects
missing, duplicate, unexpected, skipped, failed or unknown results
even with zero process exit status, and records individual names.
F3L streams large log hashes, disables Python bytecode writes during
functional tests, and adds a separate Python-only CI workflow.
The complete campaign intentionally reports REVIEW_REQUIRED if a
configured test legitimately skips; the operator must review reasons,
not silently exclude tests. Benchmark expansion is not included.
No full machine campaign has been run, no isolation is created by the
runner, no production or activation gate passed. Targeted fixtures
verify evidence accounting only; exact native build and actual
functional results remain required.

F3J correction: run 46917204679 passed five fixtures but failed the
actual native functional runner inventory test. The existing runner
uses two named literal entries, TOOL_BENCH_SANITY_CHECK and
TEST_FRAMEWORK_UNIT_TESTS (line 239). The parser previously supported
only the former. Explicitly recognise both exact literals; require
both in the inventory, reject unknown names and altered/missing
entries, and keep non-executing AST parsing. No test exclusion or
native source changes. Replacement Python-only qualification pending.
