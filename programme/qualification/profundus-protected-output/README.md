# PRF-D3 — protected-output laboratory reference

Development-only proposal. No witness version or activation height is assigned, no address is generated, and no production validation is changed. The Python reference is not a signer, verifier, transaction parser, wallet, or consensus adapter.

Run from this directory: python3 -m unittest -v test_reference.py

## Candidate format

- Output payload: 32-byte SHA-256 of a fixed laboratory domain, 32-byte x-only Schnorr key and 1952-byte ML-DSA-65 key, in that order. No actual script opcode/version allocated.
- Exactly four witness items in order: classical key, PQ key, classical signature, PQ signature. Lengths 32/1952/64/3309. Canonical CompactSize prefixes. 5357 payload bytes, 5366 serialized witness-stack bytes including count and length prefixes. Transaction overhead and other inputs/outputs are additional.
- No annex, optional fields, extra items, trailing bytes or alternate encodings. The reference only checks shape and output key commitment; signatures still require D2 verification.
- The reference hashes an explicit laboratory all-input/all-output serialization, using unsigned little-endian fixed-width integers, raw 32-byte identifiers (lab byte order), uint32 script lengths, all outpoints, prevout amounts and scripts, sequences, output amounts/scripts, version and locktime, and chain domain. It then hashes the transaction digest, input count and index in a separate domain. D2's transcript binds the chain and both keys again. No scriptSig or witness signatures in the digest; mixed-input malleability and wallet/PSBT semantics still require review. No new transaction hash or txid definition.
- The reference uses raw SHA-256 digest bytes, not display hex. Production byte order, script serialization, amount checks, input semantics and authenticated prevout sourcing require an independent specification. Synthetic inputs are not proof of ownership. No ANYONECANPAY, SINGLE, NONE, alternate sighash modes or key fallback in this candidate.
- Reuse precomputed transaction digest across inputs; no per-input rehash of all inputs. Exact witness shape validation precedes crypto. Work budget is a checked arithmetic example, NOT a choice of consensus costs. Laboratory count/preimage limits do not define mainnet limits.

## Qualification boundaries

Tests cover literal byte serialization, field binding, canonical encoding, key substitution, truncation, suffix, bounds and arithmetic overflow. They do not establish cryptographic security, actual node enforcement or compatibility. Independent cross-language vectors, malformed-input fuzzing and D2 native-provider qualification remain required. No test result is claimed at publication.

See programme/docs/PROFUNDUS-D3-CONSENSUS-DESIGN.md for the activation, resource accounting and validation-error blockers.
