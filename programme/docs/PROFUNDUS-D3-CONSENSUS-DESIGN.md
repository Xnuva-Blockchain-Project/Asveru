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
