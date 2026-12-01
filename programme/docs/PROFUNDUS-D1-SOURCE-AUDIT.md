# PRF-D1 — pinned-source integration audit and D2/D3 entry criteria

Status: initial static audit, 2026-12-01. No production algorithm, provider, output version, activation height or consensus implementation approved. No tests executed. All QS gates remain OPEN.

## Immutable inputs

- Aurzola: b90d348dd6b371f4d92237a50e07698420f9fdf2.
- Quantum Shield: 343daac8f3507248311e9344bd7e8ca9e828a794.
- Modern production source is under aurzola-core/, not the legacy root src/. Do not modify legacy sources as a shortcut.

## Findings

| ID | Pinned evidence | Consequence |
| --- | --- | --- |
| D1-01 | Quantum Shield include/quantumshield/hybrid.hpp and src/hybrid.cpp combine ML-DSA-65 and SLH-DSA-SHA2-128s; both are PQ algorithms. | The lab hybrid is not the classical-plus-PQ authorization required by PRF-D. Retain it as research; do not alias its transcript or identifiers to a production suite. |
| D1-02 | Quantum Shield src/openssl_provider.cpp uses default provider in a fresh library context; failed key import returns provider_error. | Separate deterministic invalid encoding from local operational failure. An attacker-controlled malformed key must not become an unconditional node shutdown vector. Distinguish errors with a reviewed contract; prove fault injection and identical results on independent implementations. Measure context allocation overhead. |
| D1-03 | Quantum Shield verify.hpp allows messages up to 1 MiB; hybrid.cpp uses caller-supplied 32-byte chain and transaction commitments. | Lab size bounds are not consensus bounds. Consensus must construct commitments from authoritative input data, not trust supplied digests. |
| D1-04 | aurzola-core/src/script/script.h:28 (520 byte stack element), :40 (10000 byte script); interpreter.cpp:447 and :1860 enforce element bounds; policy/policy.h:53-61 sets additional standardness bounds. | Pinned ML-DSA-65 key (1952 bytes) and signature (3309 bytes) exceed legacy element limits. Do not raise global legacy limits or split signatures into unchecked chunks. A separately versioned, bounded path needs review. |
| D1-05 | interpreter.h:200,272,277-310,376-378; interpreter.cpp:1917-1993; validation.cpp:2063,2252,2478,2575-2578; script/sigcache.h:38-70. | Audit the full validation path, activation-derived flags, queued script checks, caches, mempool, reorg and block rejection semantics. Existing bool signature-check interfaces cannot alone distinguish local verifier failure from consensus invalidity. Cache only proven valid results with suite/domain/activation context separated. |
| D1-06 | consensus/consensus.h:14-19 (serialized size, weight, sigops constants); policy/policy.h:37-43, policy.cpp:251. | PQ CPU cost must be independently bounded as well as serialized bytes and weight. Define worst-case per-input/transaction/block work, overflow-safe accounting, early limits, fee estimation, relay and miner selection before consensus integration. |
| D1-07 | script/solver.h:6,22,55; addresstype.h:95-143; key_io.h:25-27. | Solver is wallet/policy, not consensus. Existing unknown witness destinations do not imply protected outputs. Never generate or market a protected address before activation; old-node interpretation and preactivation spends must be explicitly assessed. |
| D1-08 | wallet/wallet.h:417-435,783,885; wallet/scriptpubkeyman.h:80-134; wallet/walletdb.h:247-254; wallet/rpc/addresses.cpp:68,365; wallet/spend.cpp:1454. | New key type requires ownership detection, durable encrypted storage, signing, fee/change handling, backup/restore and compatible RPC/GUI. Existing CPubKey/CKey storage cannot be assumed suitable. Preserve legacy secrets and descriptors. Treasury must separately prove accounting and recovery. |
| D1-09 | consensus/params.h:35-39,113-118; kernel/chainparams.cpp:101,188. | Existing RandomX activation is independent (mainnet 19000, regtest 2 at this pin). No change to PoW, subsidy, genesis, historical validation or existing activation is proposed. |
| D1-10 | aurzola-core/src/key.h:148; pubkey.h:209; interpreter.h:277-310. | Classical ECDSA and Schnorr paths exist. Candidate classical authorization must use an explicitly reviewed scheme, not extend old signatures by guessing formats. Existing output public-key exposure is not retroactively repaired. |

## D2 proposal — candidate investigation, not selection

Evaluate BIP340-style Schnorr plus pure ML-DSA-65 as one candidate AND authorization suite. A distinct alternative may be considered after review. Both signatures must authorize the same chain-specific spending intent and bind both keys and suite/version; no OR/fallback. Research SLH-DSA remains an independent option for agility. A 32-byte x-only classical key, 64-byte classical signature and pinned ML-DSA key/signature imply 5357 bytes of raw authorization material before framing; quantify actual witness and verification overhead before parameter selection.

Primary standards/API references: https://csrc.nist.gov/pubs/fips/204/final ; https://docs.openssl.org/3.5/man7/EVP_SIGNATURE-ML-DSA/ ; https://docs.openssl.org/3.5/man7/EVP_PKEY-ML-DSA/ . These establish candidate algorithm/API availability, not production suitability. Review current errata, advisories, provider versions, licensing, supported toolchains, independent vectors, raw message/context semantics and cross-provider behavior before approving a pin. Test independent verification rather than self-generated round trips only.

## D3 proposal — separate review before implementation

Evaluate a new activation-gated witness/output type with a commitment to canonical suite and both public keys. No witness version or wire identifiers reserved here. Require exact parsing, fixed canonical lengths for each approved suite, no ignored suffixes, chain/genesis and input/outpoint binding, all relevant prevout amounts/scripts and transaction outputs, version/locktime/sequence commitments, explicit sighash semantics (initial candidate: all inputs/outputs, no partial signing), replay/domain separation and non-malleable encodings. Specify byte order and serialization by test vectors before coding. Old nodes may not enforce new rules; deployment review must establish compatibility and safety. Define preactivation relay and wallet refusal, new-node consensus enforcement after activation, and rollback/reorg behavior. No protected addresses, production key handling or consensus flags in this checkpoint.

## Required next evidence

- Review remaining source bodies: exact witness dispatch, script check queue and validation state propagation, sigcache keys, transaction serialization, policy and block accounting, address encoding, descriptors/PSBT, wallet database load, encryption and migration, treasury adapters and GUI.
- Establish candidate provider comparison, independent known-answer vector provenance and fault classification; verify malformed peer input cannot induce fail-stop through normal invalid encodings.
- Produce a standalone canonical transcript/authorization test fixture only after reviewed serialization and suite proposal; include truncation, suffix, wrong key/chain/input, changed outputs, downgrade and boundary cases.
- Qualify isolated build with complete logs and both architecture/provider comparisons; no tests claimed here.
- Keep mainnet activation and production release blocked until PRF-D1–D7 and applicable Golden Standard gates are satisfied.

This checkpoint is an initial static audit, not completion of D1 or D2/D3. No production source, wallet, monetary policy, Phoenix rescue branch or live node changed.
