# PRF-E5A — read-only core RPC and Qt overview integration

Development branch only. Adds a read-only getquantumshieldinfo blockchain RPC
and an explicit inactive-build notice in the wallet overview. Both deliberately
report the current build limitation, not an inferred network activation state.
No crypto provider is linked to the core. No new output type, address, signing
RPC, migration button, wallet database record or treasury operation is exposed.

The existing rpc_blockchain.py functional test asserts the exact RPC response.
Run that targeted functional test against a freshly built development binary.
Verify the Qt overview renders the translated source string without clipping.
No compilation, functional execution, or GUI inspection performed at publication.
Translation catalog updates remain pending. These changes are development-only
and do not alter Phoenix, historical rules, balances or monetary policy.

## E5B implementation remains blocked

Use authoritative node activation state and independently qualified provider
readiness before replacing the static build status. Integrate wallet-owned
key records, verified backup recovery, explicit transaction approval and
spending checks before offering protected receiving or migration. Readiness
must update on reorg, provider failure, wallet lock and synchronization
changes. Never make a static flag or RPC caller input an activation authority.
Preserve legacy defaults and distinguish unsupported PSBT/hardware wallet
flows. No network protection is claimed by these interface changes.
