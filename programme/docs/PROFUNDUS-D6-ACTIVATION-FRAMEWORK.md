# PRF-D6 — activation readiness and deployment proposal framework

Status: DRAFT / BLOCKED. No activation mechanism selected, no height, timestamp,
signaling bit, threshold, output version, production provider or release approved.
Source baseline d7c15679c62c3e42ddbf6c90a09fe1e9d490bb0f.

## Existing chain constraints

At this source revision, aurzola-core/src/kernel/chainparams.cpp disables all
versionbits deployments and preserves historical SegwitHeight=0; the recovery
height is 18000 and RandomX activation height is 19000. These are source
observations, not confirmation of live chain state. Do not change these values
or assume that inherited Taproot signaling is active. Verify Phoenix rescue
and CPU mining recovery separately before considering a new consensus rollout.

## Upgrade mechanism comparison (not selection)

- Height-based enforcement: straightforward deterministic rule, but unsafe
  without demonstrated upgrade readiness; time-to-height estimates are unreliable
  on a stalled or changing-hashrate network.
- Reviewed versionbits-style signaling: can coordinate miner readiness with
  explicit windows and failure/timeout behavior, but signaling alone does not
  prove that miners actually enforce rules or that wallets and nodes upgraded.
  Existing deployment machinery is disabled and cannot be reused unreviewed.
- Do not use a centrally controlled RPC switch, remote configuration,
  operator/IP allowlists, privileged keys, or automatic activation on install.
  Do not choose thresholds by counting reachable nodes or by treating one
  operator's hashpower as independent participants.

An independently reviewed proposal must select the mechanism and parameters,
explain historical witness collision treatment, enforce deterministic rules,
include old/new node behavior, and test on isolated regtest. No mainnet
parameters may be selected until D2-D5 production implementation and evidence,
including compatibility and independent review, are complete.

## Ordered deployment stages

1. Stabilize Phoenix and capture independently verified chain identity,
   current tip, mining conditions and wallet/treasury accounting. Freeze an
   exact Profundus candidate and dependency manifest; no live changes.
2. Complete D2-D4 actual production code, independent crypto vectors,
   historical replay/collision review and deterministic work/failure handling.
   Run D5 against isolated nodes and disposable wallets, not production data.
3. Publish a draft upgrade specification, source/binary hashes, reproducibility
   evidence, risk disclosures, migration instructions and compatibility matrix.
   Collect independent technical review and explicit approval of exact rules.
4. Stage qualified binaries and verified recovery backups. Coordinate miners,
   node operators, explorers, treasury and wallet users. Readiness evidence
   must distinguish independently operated nodes and miners, enforcement
   capability versus mere signaling, and unknown/unreachable participants.
   Do not represent observational coverage as a complete census.
5. Review network readiness against the approved rule. If insufficient, delay
   or abort before activation according to the published mechanism; do not
   silently modify parameters or bypass gates. Prior to activation, protected
   receiving and migration stay disabled.
6. Following approved activation, verify independent enforcing peers, actual
   protected output creation/spending and restored-key spending with small,
   explicitly approved test funds. Record block hashes, wallet and explorer
   accounting, and separate treasury evidence. Only after sustained 24–48h
   operation and Golden Standard evidence may Profundus be called production
   qualified. Do not publish secrets or wallet backups.

## Incident and recovery rules

Before activation: postpone using only the published mechanism. After activation:
never roll back enforcing binaries to versions that accept invalid protected
spends; stop unsafe mining/receiving, preserve keys and evidence, coordinate a
reviewed forward correction and revalidate. A local provider failure must not
permanently mark a potentially valid block invalid or blame peers. Chain reorg
across activation requires re-evaluation of current rules and wallet protection.
Do not confiscate, reset history, force migration, restore old balances by minting,
or change cap/issuance. No assumption of absolute finality.

## Evidence inventory

Use the adjacent activation-evidence.json as a checklist, not as an authorization
token. Each gate requires actual evidence and independent review, scoped to exact
source and binary hashes. Editing a status string or supplying a local file does
not establish truth, operator identity, approval or network readiness. D7 live
evidence is necessarily subsequent to activation. No readiness percentages
or dates inferred from this planning checkpoint.

## Implementation priority after D6 preparation

D2: provider fault classification, official independent vectors, provider pin,
cross-provider and cross-architecture verification. D3: historical collision scan,
reviewed native output/commitment specification, deterministic resource budget,
typed error propagation and isolated consensus adapter. D4: actual protected
wallet key storage, signing, backup-to-spend, fee/change and RPC/GUI. D5: execute
targeted laboratory and isolated multi-node qualification. Then revisit D6
approval; D7 remains blocked until authorized activation. Do not count documents
or laboratory prototypes as completed production integration.
