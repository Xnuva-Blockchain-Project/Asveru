# F2B–F2D — independent vector and work accounting qualification

Added a standalone workflow compiling the actual candidate provider and
protected transaction arithmetic. No full node build or Phoenix changes.
Pinned external NIST ACVP-Server c719d09ba78c58c8a2083f0967c23fafb2e088bc
sigVer group 3 case 40 (negative, empty context) and C2SP Wycheproof
c0cfeee0654850a5f407628a00381e6e685227cd cases 1 and 2 (positive,
empty/default context). Fetch public vectors at immutable commits; record
derived fixture SHA256 in CI. No private keys or production data used.
This is a limited independent verification sample, not FIPS certification,
full ACVP coverage or cross-provider qualification.

The contract checks rejection/acceptance, mutation and subsequent valid
verification, malformed key length, exact budget, one-over, overflow,
zero protected inputs and accumulated work. No numeric consensus costs
selected. Benchmark and calibrate CPU, memory and parallelism independently.

F2C remains OPEN: ambiguous provider import failures must not be changed
to consensus-invalid by assumption. Actual fault injection, peer-controlled
input classification and synchronous/queued native error propagation
remain necessary. F2D arithmetic fixtures are not block-wide enforcement.
No production output version, native enforcement, activation or release.

## Continuation checkpoint — F2C/F2E (2 December 2026)

F2C extends the existing vector harness at 69a8db9487d7077eb3caf7817a4793df2753ea6c
with full-length alternate-key probes and test-only import fault injection.
Execution evidence is not yet verified. Import ambiguity remains open.

F2E reuses the native adapter and CCheckQueue. Source review established
that the legacy queue stops after its first error, and ConnectBlock maps
script failures to consensus-invalid. Do not route candidate operational
faults through that path. The isolated candidate disposition reducer
preserves local deferral over candidate rejection, irrespective of order.
The existing native fixture tests missing-provider handling; the queue
contract tests 49 ordered pairs with zero and three worker threads,
using only synthetic outcomes and independent result slots. The native
Error state is demonstrated without modifying its live callers.
No candidate disposition proves whole-transaction or block validity.

The existing core workflow now has an R5-specific job limited to the
affected native adapter suite. The full integrated workflow on the
consolidated branch remains unchanged. Compilation and execution are
unverified at this checkpoint. The next unfinished task is actual bounded
cryptographic work dispatch with immutable authenticated prevouts and
per-worker provider ownership, followed by native state/cache/peer error
propagation and activation qualification. No mainnet, Phoenix, witness
version, wallet or monetary changes. Do not merge or activate on this
evidence alone.

## F2F — bounded candidate cryptographic dispatch (2 December 2026)

Source checkpoint 6bf64d960fcc62629661481d8096243985081269 descends
from F2E 44da0741b947cad5c35432fcae22196b4b2896c7. Reused the
existing native adapter, shared validation module, native check queue,
authenticated coins fixture and R5 core CI job. No additional module.

The caller authenticates and copies prevouts, encodes witnesses, checks
structure, charges the caller-supplied work budget and computes one
transaction commitment before dispatch. Prepared tasks borrow immutable
witness bytes; the dedicated caller-owned queue is joined before the
adapter returns. Up to four laboratory chunks each own a separate
ML-DSA provider and secp256k1 context. Workers do not access the coins
view or mutate chainstate. Both paths use the same signature routine
and deterministic signature-result reduction, with local errors taking
precedence. This changes candidate-only signature-stage short-circuit
behaviour; no native legacy queue or consensus rule was changed.

The existing native test now builds two independently bound protected
inputs, compares synchronous and queued verification with zero and
three additional workers, checks budget/inactive paths, corrupts each
classical signature and a PQ signature, and checks recovery and output
binding. CI execution and compilation have not been verified; the
tests do not prove simultaneous scheduling or worker fault injection.

Still open: F2C executed evidence and import ambiguity, bounded
resource calibration and block-wide accounting, actual queued provider
fault injection, native error propagation into mempool/ConnectBlock
without invalid caching or peer punishment, authenticated historical
witness collision investigation, production wire/activation design,
wallet recovery and release qualification. Four chunks is a scheduling
choice only, not a consensus limit. No release or mainnet activation.

## Verified evidence and F2G — queued local failure (2 December 2026)

R4 exact commit 3695833ca2507d546994631bd2db9a7ad47024af:
core run 46841072774 (five affected native and five candidate suites),
GUI run 46841073089 (localisation on and off) succeeded.
R5 inventory run 46852771711 succeeded at b1912293c045762ed47197c5dbceb3c316d5ef4d.
F2B–F2D standalone run 46842679717 succeeded at 314d62af53c81e41032fae4421339d55bf9a4ace.
F2C run 46851126791 succeeded at 69a8db9487d7077eb3caf7817a4793df2753ea6c:
NIST-40, Wycheproof-1/2, alternate-key probes, arithmetic and injected
import failure/recovery passed. This limited evidence does not resolve
all import ambiguity or exhaust provider faults.
F2E/F2F native run 46852700791 succeeded at 6bf64d960fcc62629661481d8096243985081269:
profundus_adapter_tests 1/1 passed at 09:50:02 UTC.
The superseded intermediate builds were cancelled, not failed.

Pre-batch review confirmed the existing candidate adapter already
charges a transaction-level budget and handles ordinary queued failures.
Native validation.cpp has no candidate call site. Do not duplicate
the verification engine or change live consensus to test this gap.

F2G source checkpoint a5e400c235b660bbe5d40ceb04ae62207a693078 extends
the existing native fixture and R5 CI job with opt-in Linux linker
wrapping on test_bitcoin only. Both real queued hybrid inputs encounter
a simulated EVP_PKEY_fromdata failure; verify invocation counts,
local-error priority over a classical mismatch in either input,
recovery, and zero imports for an over-budget transaction. No fault
injection in production binaries; no new consensus or work-limit
constants. Tests not yet executed/verified at this checkpoint.
Block-wide accounting, actual native state/cache/peer propagation,
resource calibration and authenticated historical collision evidence
remain open. No activation, merge or release authorised.

## F2G verified; F2H block-scoped candidate accounting (2 December 2026)

F2G run 46857206968, exact source a5e400c235b660bbe5d40ceb04ae62207a693078,
passed the native adapter suite 1/1 at 10:14:28 UTC. Log confirms
PROFUNDUS_TEST_QUEUED_IMPORT_FAULT:BOOL=ON. Scope remains candidate-only.

Pre-batch inspection: full R5 tree at 1c39fe36607068171690ee398c2454bd9b8a3a02
and D3 design, reference arithmetic, existing native adapter and vector
fixtures inspected. Arithmetic and transaction budgets already exist;
no native block-scoped candidate accumulator found. F2H adds a serial
attempt-scoped session around CheckCandidate, preserving its checked
arithmetic. It carries charged work across caller-supplied non-coinbase
transactions, stops on failure/deferral and requires a fresh instance
for retry. Legacy inputs do not consume PQ work. It neither validates a
block nor updates UTXO state. The caller must supply the correct view at
each transaction including in-block spends; no live callers added.

The existing native suite adds distinct protected prevouts and a legacy
input, exact aggregate budget, one-over before imports, terminal
rejection, local fault and fresh recovery. No new module, chosen
consensus costs or activation parameters. Pending targeted CI.
Production block-wide enforcement, resource calibration, mixed block
connection/reorg, historical collisions, state/cache/peer propagation
and activation remain open. No production changes.

## F2H verified; F2I evidence acquisition (2 December 2026)

Exact F2H commit 39d1d18435f6911d9c3dba38551cfe73142c14b9,
native run 46859569963: adapter suite 1/1 passed at 10:28:49 UTC;
queued import fault option confirmed ON. Candidate accounting only.
F2I extends the existing historical witness scanner with pinned,
read-only RPC capture and integrity manifest; see PROFUNDUS-R5H-F2A.md.
No new native or consensus code. Existing R5 review workflow runs the
extended fixture; no native rebuild is required for the changed files.
Real chain evidence, historical collision review and all production
activation gates remain outstanding.

## F2I verified; F2J trusted historical prevout binding

At 9437542819170bdf677b035a433c66f3b7421247, R5 inventory run
46861922317 and native smoke run 46861922335 both passed. F2J reuses
existing witness inventory and Phoenix's read-only verbosity-3 RPC
to bind candidate redeem scripts to the supplied undo-derived P2SH
commitment. See PROFUNDUS-R5H-F2A.md for limitations. No native source
changes. Actual chain evidence and independent review remain open.

## F2M — observational provider resource benchmarking (2 December 2026)

F2L historical workflow 46866298706 passed five fixtures at exact
e4c2aed132db7d5bb14ed436dc8cad327517ddb6 (10:57:12 UTC).
F2J native smoke remained running when this batch was prepared.
Use a descendant development/profundus-f2m-resources branch so
neither the ongoing R5 build nor historical qualification is cancelled.

Pre-batch inspection found existing native general benchmarks,
independent pinned vectors, provider implementation and work arithmetic,
but no candidate-provider resource harness in the inspected tree.
Default-branch search of Xnuva-QuantumShield returned no equivalent;
this is not proof of absence from every external repository.
Reuse the existing vector harness in an optional --benchmark mode,
without repeating the existing vector/arithmetic qualification job.
Observe valid and invalid pinned cases, warm verification (200 samples
per case), create/verify/destroy (30 per case), and one/four independent
provider workers (200 checks per worker). All measured calls must return
the expected verdict. Record compiler/provider versions, architecture,
input SHA256, median/p95/max elapsed time, aggregate throughput and
process peak RSS/CPU time. GitHub uses a separate lightweight job;
no full node compilation, native consensus change or local machine work.

CI timings are observational, variable and not worst-case evidence.
Process peak RSS is not a per-worker allocation measurement. The
worker mix includes context creation and scheduling, and does not prove
simultaneous execution. No calibrated consensus resource constants,
cross-architecture equivalence, adversarial coverage, or complete hybrid
pipeline costs are inferred. Native hybrid/end-to-end resource calibration,
independent review and T620 measurements remain required.
Pending execution evidence.

## F2M verified; F2N candidate native deferral boundary (2 December 2026)

F2J native run 46864813939 passed adapter suite 1/1 at 11:03:39 UTC,
exact 37c7218ee796cede1ca9bfce086abccc58aa4c53, fault injection ON.
F2M run 46866982606 passed at exact dc13bc51ff052dd7b9a70de533310fa4a0e0f4fe
at 11:01:27 UTC. Warm valid median 127.307/127.298 us; p95
133.547/133.947 us. Fresh provider valid median 484.723/487.458 us.
Mixed 1/4 worker throughput 10865.785/23892.907 checks/s, process
peak RSS 10476 KiB, user CPU 0.24 s, system CPU 0.00 s.
These are observations, not worst-case or complete hybrid evidence.

Pre-batch audit of the consolidated descendant tree, existing
adapter, typed result reducer and actual native ValidationState found
an unhandled prerequisite: the candidate adapter mapped missing/spent
or out-of-range coins to malformed despite requiring an authenticated
view. F2N defers on those local prerequisites, and rejects invalid
caller budget configuration before examining a candidate. Legacy
input availability and monetary checks remain the caller's responsibility.
No change to live input validity or missing-input policy.

Reuse ClassifyCandidate and native Error, not another result enum.
TransportCandidate overloads report an actual candidate deferral on a
fresh TxValidationState or BlockValidationState without setting a native
invalid code; preserve a preexisting native failure. Candidate rejection
is still only a disposition, never a new consensus rule. Callers must
branch on the disposition and must not rely on IsValid alone.
Extend the existing signed native fixture: actual provider unavailable,
inactive, budget misconfiguration, missing and spent coin evidence,
recovery, zero queued imports on missing coin, candidate rejection and
preexisting native state preservation. Existing targeted native job
runs on descendant development/profundus-f2n-native. Pending execution.

Source review: validation.cpp CheckInputScripts (2063), ConnectBlock
(2575-2582, 2651), ConnectTip (3114-3120) and InvalidBlockFound (1990)
at F2M confirm legacy synchronous/queued failure paths are not ready
for production PQ operational faults. No live call-site, cache,
peer handling or index mutation changed; actual propagation through
block connection, mempool, mining, reorg and restart remains open.
No witness identifier or activation selected. Native hybrid resource
measurements, real history and wallet persistence remain open.

## F2N verified; F2O native wallet storage evidence

F2N exact 3f618d8f9e5f2dd2abdde08427a2fb0787f3ab8f, run 46867964585,
native adapter suite 1/1 passed at 11:22:54 UTC, fault injection ON.
The production state/cache/peer propagation gate remains open.
F2O extends that same fixture to persist the encrypted laboratory
envelope using existing native SQLite wallet database transactions,
verify rollback, reopen, back up and restore the envelope and use it
for candidate signing. See PROFUNDUS-D4-WALLET-DESIGN.md for scope.
Only test and documentation files changed; no production record,
wrapping-key persistence or native consensus integration selected.
Targeted execution pending.

## F2O verified; F2P complete disposable key recovery

Exact F2O e4505828339d944f83e285959941d721b2b794d3, run 46871444656,
native suite 1/1 passed 11:39:17 UTC; fault injection ON.
F2P closes a fixture evidence gap by recovering the wrapping key from
the backup using the native wallet crypter, not simply retaining the
original key. See D4 design for caveats. No production wallet record or
KDF selected. Targeted native execution pending.

## F2Q–F2S grouped checkpoint

Reuse existing candidate native session, coins cache, signed wallet
fixture and batch runner. Chained-spend rollback fixtures and full
hybrid-path timing share a targeted native build. Final integrated
campaign prepared separately, deferred until source freeze. F2P
remained pending at intake. No production wallet schema, live
consensus, cost constants or activation selected. See D5.

## F2T–F2V grouped checkpoint

F2Q–F2S native run 46878053870 passed at exact 0914be4ef136124bd524b7d2f331a52356f82386.
F2T–F2V reuse the native adapter and actual block dry-run path with
explicit regtest-only checks and a disposable-chain fixture. See D3.
No production output identifier, resource limit, rule activation or
wallet address selected. Pending execution; historical evidence remains
mandatory before any production encoding decision.

## F2T–F2V verified; F2W–F2Y combined checkpoint

Run 46881284265 exact fd22add95c1b7ba1f2c23460cc06fb7de507503c passed
native adapter suite at 12:39:24 UTC; real disposable regtest fixture
entered and completed, fault injection enabled. F2W–F2Y remove candidate
record limits from legacy-only checks, extend native mixed/dependent
block dry-run and verify native legacy checks and callback fault
transport. See D3. No new module or production rule. Targeted tests pending.

## F3A–F3C checkpoint

F2W–F2Y verified 2/2 affected tests at f87cc5a, run 46884460158.
F3A–F3C extract native laboratory wallet record storage, strict read,
authenticated recovery and signing from the already qualified SQLite
fixture, with negative cases in the same targeted native build. See
D4. No production wallet schema, flag, KDF or consensus change.
Pending qualification.

## F3A–F3C verified; F3D–F3F combined checkpoint

Exact 444ce30ead46266b34412ff8518e654e6d41e703 passed run 46893561765,
2/2 at 13:49:49 UTC. F3D–F3F bind native laboratory signing to a fresh
authenticated spend preview and fee cap, with all-or-nothing return
and negative/recovery fixtures. Reuse existing native value checks
and hybrid commitment, no new production rules or wallet schema.
See D4. Pending targeted qualification.

## F3M–F3O — expanded independent vector and architecture qualification

F3J–F3L exact 95becc5aeaa2473007efea554c5d64dcd954d855 passed all
six campaign fixtures (46917547230, 15:40:58 UTC). Prior F2 evidence
uses three vectors on x86-64. The shared Quantum Shield repository
branch inventory and existing F2 vector/provider code were inspected;
reuse the same implementation and pinned vector inputs.

F3M expands the existing fetcher to all 210 pinned Wycheproof ML-DSA-65
verification cases plus the applicable NIST case 40. Source inventory
inspection found 79 valid, 124 canonical-length invalid, seven invalid
noncanonical-length cases, all empty context and in the message limit.
The NIST case adds one canonical invalid. Enforce exact counts and
unique identifiers, preserve old three-vector mode. Seven dimension
failures must return malformed, not ordinary invalid. F3N adds the
expanded verification mode with exact outcome accounting and one
injected import fault followed by recovery. F3O extends the existing
standalone CI to native x86-64 and ARM64 runners, with architecture
checks, compiler/provider versions, exact source and corpus digest.
No core build trigger intended except the existing C++ qualification
path; production provider and consensus source are unchanged.
Runner availability and execution pending. This is cross-architecture
evidence for the same OpenSSL provider, not independent implementation
agreement or exhaustive adversarial proof. Production review remains
open. No activation selected.

## F3O corrective — context schema and corpus scope

Run 46918296463 at 5e9faf96 failed on wycheproof-3 on both x86-64
and ARM64. Inspection of the exact pinned Wycheproof JSON identified
its optional context field as ctx, not context. Cases 3 and 4 are valid
with 7- and 255-byte contexts; cases 5 and 153–156 are invalid with
256-byte contexts. The provider intentionally accepts only empty
context. The previous assertion that all 210 cases had empty context
was incorrect. The corrected loader accounts for every original ID,
checks exact excluded IDs, context lengths and verdicts, retains the
203 applicable Wycheproof cases plus NIST 40 (204), and separately
checks cases 3 and 4 as derived empty-context rejection probes (206
executed checks: 77 valid, 122 invalid, 7 malformed). Five overlength
context tests are outside the API and are not claimed as executed.
The runner checks both derived IDs and logs expected/actual result on
failure. No provider, consensus, wallet or activation change. Pending
fresh cross-architecture execution; no success inferred from this fix.
