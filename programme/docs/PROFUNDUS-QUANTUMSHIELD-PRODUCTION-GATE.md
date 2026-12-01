# PRF-D — Quantum Shield production release decision

Decision: 2026-12-01. Owner direction: Quantum Shield must be live in Profundus (Transition Release 3), not just an isolated research library. This supersedes earlier optional adoption wording for the Profundus release objective. It does not authorize activating unqualified code on the existing network.

## Release gate

Profundus production completion requires a qualified, interoperable mainnet deployment with actual protected output creation, spending and wallet recovery demonstrated. Publishing a binary containing dormant code or laboratory tests is not sufficient. If the gate cannot be met safely, defer the production release rather than silently downgrade this objective or bypass qualification. A development preview, if separately approved, must be explicitly labelled non-production.

## Delivery batches

- PRF-D1: audit the pinned Quantum Shield research implementation and current Aurzola signature, script, address, wallet, treasury and resource-accounting surfaces. Identify public-key exposure and preserve historical validation.
- PRF-D2: select independently reviewed signature algorithms and provider versions after evidence review; implement bounded canonical verification, independent known-answer vectors, negative tests, cross-provider and cross-architecture checks. No laboratory test double in production. Hybrid classical-plus-post-quantum authorization is the design target; require both signatures, authenticate both keys and algorithm identifiers, and prohibit fallback or downgrade. Final policy remains subject to review.
- PRF-D3: specify new versioned output types, authenticated key commitments, transaction signature commitments, replay/domain separation, deterministic validation, transaction/block resource accounting, fees, relay and activation compatibility. A local provider failure must fail-stop safely rather than permanently invalidate a potentially valid block.
- PRF-D4: implement qualified key generation, protected addresses, signing, secure key storage, backup/restore, explicit opt-in migration with clear fee and change handling, and compatible RPC/GUI. Preserve original wallets and keys. Treasury migration requires separate accounting and recovery evidence.
- PRF-D5: isolated multi-node tests with disposable keys and funds; valid and invalid spends, downgrade attempts, wrong chains/keys, reorgs, restart, wallet recovery, resource limits, historical replay, old/new node behavior. Meet QS-001 through QS-008 and applicable Golden Standard requirements.
- PRF-D6: publish an explicit activation proposal with chain-specific upgrade mechanism, compatible node rollout, network readiness, operator communications, failure/recovery procedures and independent approval (QS-009). No activation height selected before review. Do not deploy unilateral consensus rules.
- PRF-D7: after authorized activation, independently demonstrate actual mainnet protected output creation, acceptance and spending, wallet accounting and recovery, treasury handling where applicable, and sustained 24–48h operation. Record exact release commits, activation evidence and limitations.

## Invariants

No chain reset, changes to supply, removal of historic spending rights, forced migration, confiscation, legacy balance disappearance or weakening of consensus. Historical and unmigrated outputs do not acquire quantum resistance automatically. Migration must occur before a legacy signature can be forged by an adversary. Do not claim quantum immunity; communicate residual risks and algorithm agility. ML-KEM key establishment is distinct from transaction authorization; RandomX-Q remains separate research.

Aurzola is the first reference implementation. Denzuve, Duprezo, Sestovi, Asveru and Numoneta adopt qualified reusable interfaces only after separate chain-specific qualification; staking and revival requirements remain applicable.

## Current evidence

Pinned research commit: 343daac8f3507248311e9344bd7e8ca9e828a794. Profundus isolated qualification build: 984593d6d5292e32e411ea7923cf26a4bc113d82. Existing nine QS gates are OPEN. No production provider, wire format, consensus activation, native test result or mainnet proof is claimed here. Phoenix and its rescue work remain unchanged.
