# TR2-J — Aurzola spearhead implementation baseline

29 November 2026. Freeze new proposals and cosmetic redesign, not agreed
functional improvements. Aurzola remains the immediate production target.

1. Clean exact-source build; independently qualify pinned modules and
   reconcile the candidate manifest with actual build declarations.
2. Integrate read-only legacy discovery, allowlisted configuration review,
   wallet conversion, reconciliation, blockchain replay and safe rollback.
3. Complete installer packaging and ordinary-user install/upgrade workflow
   with verified provenance; preserve wallet/chain data.
4. Integrate native consensus-owned mining adapter, historical Scrypt,
   mandatory recovery outputs at height 18000, continuous standalone mining,
   bounded CPU use, stale work handling and opt-in GUI controls. No bypass of
   canonical chain gate. Qualify forward-only RandomX mainnet activation as
   part of the release programme; preserve Scrypt before the activation
   boundary. Activation parameters and deployment require separate approval.
5. Complete functional mining and migration GUI with existing approved artwork and appearance;
   test responsiveness during sync, rescan, mining and recovery.
6. Complete identity/packaging audit and peer discovery, reconnect, indexed
   retrieval, secure RPC and configuration compatibility.
7. Qualify exact candidate: historical replay, independent live block
   acceptance, balances, spendability, rewards/maturity, treasury/EZHScan,
   interrupted recovery, full 157-suite baseline plus any new registrations,
   and 24–48h sustained operation. Explicit approval before publication.

No immediate production cutover, unreviewed consensus changes, monetary
changes or automatic upstream rebases. Preserve hard cap, history, ownership and licences.
Module pins are integration candidates, not build linkage or PASS evidence.
Signed distribution, real adapters, config conversion, profiling and
all executable qualification remain open.

## TR2-K — operator scope correction

RandomX mainnet activation is a target of this release programme, not deferred research. Existing approved graphics are largely complete; retain them and finish only missing functional controls, integration and verification. The current mainnet consensus remains Scrypt until a separately specified, reviewed and qualified forward activation. No activation height, epoch, seed or difficulty transition parameter is selected by this documentation change. See the [RandomX activation gates](AURZOLA-TR2-RANDOMX-ACTIVATION.md).

TR2-M fixes the agreed candidate RandomX height at 19000, following recovery
at 18000. Runtime activation remains disabled until the remaining consensus
parameters and coordinated transition are qualified. See activation gates.

TR2-N supersedes TR2-M's disabled-runtime status: the development candidate
now selects RandomX automatically from 19000 with provisional epoch 2048.
Production remains HOLD; no live deployment, mining guard bypass or approval
of remaining consensus parameters is implied.
