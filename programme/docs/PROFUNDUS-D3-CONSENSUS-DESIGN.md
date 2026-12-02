# PRF-D3 — consensus integration design and blockers

Status: candidate design plus isolated Python reference; no production changes or approved consensus rules. Source pin 5af6b6e257954929efae4e5ce0e2eb3e9087c6d1.

## Verified source constraints

- aurzola-core/src/kernel/chainparams.cpp: mainnet SegwitHeight=0, DisableAllVersionBits; historical recovery height 18000 and RandomX transition height 19000 at source pin. This does not establish live network state or approve either activation. Preserve these values.
- validation.cpp GetBlockScriptFlags explicitly preserves historical P2SH and does not activate Taproot or new witness rules. Do not enable Taproot as a shortcut.
- script/interpreter.cpp VerifyWitnessProgram handles v0/v1 and otherwise returns success for unknown witness combinations unless discouraged by policy. A new witness version is therefore NOT protected on old nodes or before activation. Do not create addresses, receive funds or advertise protection ahead of a qualified activation.
- CheckInputScripts obtains prevouts from the coins view, caches witness hash plus flags, and dispatches CScriptCheck. ConnectBlock currently converts synchronous and parallel script failures to BLOCK_CONSENSUS. consensus/validation.h distinguishes Error from Invalid. Both paths, downstream invalid-block flags, peer attribution and recovery must be reviewed and tested before integrating an operational-failure result. Do not add a new ScriptError and assume that is sufficient.
- script/sigcache.cpp uses distinct salted domains for ECDSA and Schnorr. A future hybrid cache must commit to the entire suite, exact keys/signatures, authenticated spending commitment and applicable rules. Only proven-valid results cacheable; initially prefer no new hybrid cache.
- consensus/tx_verify.cpp GetTransactionSigOpCost and validation.cpp ConnectBlock enforce legacy/witness sigops before script queue. PQ verification requires a separate deterministic work budget, not merely witness weight or a new uncalibrated sigop multiplier.
- policy/policy.cpp IsWitnessStandard handles v0 and v1 standardness checks; it is not a consensus security boundary.

## Proposed integration sequence

1. Review candidate native witness-only output type and scan historical chain/UTXO data for any colliding unknown witness programs (including P2SH-wrapped forms). Decide and document treatment of preactivation outputs, reorgs and already-existing scripts before reserving an identifier. Avoid restricting historic outputs inadvertently. If activation is rolled back, disable protected wallet operations, reconcile mempool and warn about unsafe old-rule spends. Establish activation confirmation policy with no claim of absolute finality. Old nodes do not enforce the new rule.
2. Specify complete byte-level authenticated spending intent, chain identity and canonical key commitment. Use authoritative prevout data and independently recompute per-input digests. The laboratory reference is not a final wire format. No funding or address creation ahead of activation. Do not globally increase script element limits.
3. Separate structural malformed/invalid results from operational failures. Validate all peer-controlled lengths/encodings early; provider errors require specific review to prevent attacker-triggered halts. True inability to verify must never count as success, be cached as invalid, permanently mark a potentially valid block invalid, or cause peer punishment. Propagate local Error in both synchronous and queued checks; halt validation/mining safely if needed, preserve recovery state, and resume only after provider readiness and revalidation. Test fault injection, reorg, restart and invalid-index persistence.
4. Count candidate protected inputs from authenticated prevout scripts, charge even cached checks, enforce transaction/block budget before expensive verification and dispatch. Define deterministic costs by suite after reproducible worst-case CPU and memory benchmarking across supported architectures. Bound parsing, aggregate memory, queues, invalid input costs and parallelism; update mempool, package validation, block assembly, relay and wallet fee estimation consistently. No wall-clock consensus limits. Explicitly test mixed legacy/PQ blocks, exact limit and one-over, overflow and reorg.
5. Build isolated chain-adapter prototype only after wire/activation/provider review; qualify history replay and multiversion nodes. Keep legacy code paths and monetary rules unchanged. Do not choose mainnet activation or modify Phoenix.

## Entry criteria for production implementation

D2 independent vectors and provider fault classification; independent review of proposed D3 encoding and activation compatibility; historical collision inventory; deterministic resource budget and validation failure propagation tests; D4 wallet/treasury recovery and migration evidence; all applicable QS and Golden Standard gates. None is implied satisfied by this document.

## F2T–F2V — explicit regtest block-validation dry run

F2Q–F2S exact 0914be4ef136124bd524b7d2f331a52356f82386, run
46878053870 passed native suite at 12:21:48 UTC. Two-input candidate
median serial 454.032 us; queue zero workers 1485.8 us; queue three
workers 891.069 us. Scheduling overhead dominates this small fixture;
not worst-case evidence or a consensus resource decision.

F2T reuses the existing protected-input parser/commitments/validator
with an explicit lab encoding selector: synthetic remains default;
regtest v2/32 is a test-only encoding, NOT a reserved mainnet version.
The actual script bytes remain bound in the transaction commitment.
F2U adds a narrowly scoped optional callback to the existing
TestBlockValidity/ConnectBlock dry-run path. It is refused outside
regtest or without fJustCheck, and requires legacy script verification.
It runs after native input, sequence and sigop checks and before
UpdateCoins. Ordinary callers pass null. No actual block connection,
mining, mempool, policy, address, activation or production rule changed.
The dry-run result cannot establish chain activation. Existing legacy
script cache is not a candidate-signature cache; candidate checks run
separately each time. F2V exercises real regtest funding and block
validation on disposable chainstate: legacy acceptance of an unknown
witness, explicit lab rejection of corrupted signature and exhausted
budget, local Error on injected provider fault and successful retry;
chain tip and UTXO ownership must remain unchanged. Actual production
block connection/peer/cache/reorg handling remains open. Targeted CI
pending. Do not fund this encoding on any real network.

## F2W–F2Y — mixed-block compatibility and legacy safeguards

F2T–F2V at fd22add95c1b7ba1f2c23460cc06fb7de507503c passed native
dry-run qualification (run 46881284265, 12:39:24 UTC). Reuse the actual
regtest block fixture rather than create a new chain or parallel validator.
The inspected native and module adapters applied laboratory transcript
record-count limits before identifying whether a transaction had protected
inputs. F2W moves that limit to the protected-input path. An oversized
legacy-only transaction is not judged by candidate transcript limits;
authenticated prevout prerequisites and ordinary native checks still apply.
The oversized native path avoids allocating a candidate transcript.
The isolated module test and native fixture exercise both branches.

F2X exercises two dependent protected spends with an intervening ordinary
transaction in one real native regtest block dry run, exact cumulative
budget and one-under rejection, corrupted second authorization and no
committed coins. F2Y proves legacy script failure still rejects the mixed
block despite candidate success, and that incomplete/throwing callbacks
return local Error. Fresh retry must succeed. Targeted native and changed
module suite in one build. Repeated resource timing disabled in this batch
because that code has not changed. No production activation, wire format
selection, mempool or actual block enforcement; dry-run only. Pending CI.
