# ASV-REL-04 — Roman artwork and Uminta-aligned GUI participation

## 17 December 2026 — Owner-approved distinctive artwork

ASV-REL-04 artwork is superseded by the Roman aqueduct landscape (deep teal, ivory limestone and gold) and an architectural A emblem. Application icons use the same A as raised silver and gold relief on a metallic teal coin face. The new splash contains only permanent Asveru identity; its existing dynamic startup panel remains unchanged. The same approved coin artwork is packaged in all active platform icon variants. No functional, consensus, activation or wallet changes. The prior compilation is retained as scoped evidence, not a build of the new assets. Native runtime verification remains outstanding.

## Previous ASV-REL-04 record (16 December 2026)

## Artwork

Original Asveru-specific Roman copper mint illustration and matching copper
"A" coin mark generated for the project. Source artwork replaces the
provisional pixel graphics in active Qt resources. The 960 × 540 splash
provides a clear bottom-left area for the existing startup panel. Application
artwork retains alpha; Windows ICO and macOS ICNS contain multiple sizes.
Old internal Qt aliases and previous provisional files are retained for
compatibility/history. The source manifest remains ASVR.

The Asveru Windows resource, Linux desktop installation and macOS bundle
metadata point to the Asveru artwork. Existing installer/bundle enablement
gates have not been changed. Build/portable packaging and native GUI runtime
inspection remain mandatory.

## GUI participation

The Uminta family navigation, staking and Quantum Shield icons and native
Qt conventions are used. Asveru does not have Uminta's native staking and
protected-payment RPC contracts. The Staking page uses Asveru's existing
listunspent and generatestakeblock interfaces for a single explicit native
stake attempt; it does not implement runtime automatic staking start/stop
or protected staking. Continuous staking remains a startup opt-in via
-stakingwallet. Do not represent a kernel miss as acceptance or promise
rewards. Native eligibility, maturity and canonical gates remain authoritative.

Quantum Shield status now reflects the compiled native verifier, validated
active tip, existing witness/Shield schedule, provider availability and
actual wallet RPC compilation. This read-only status change does not
activate Shield or qualify any release. GUI actions are disabled unless
the real native chain/build/provider prerequisites are satisfied. Receiving
uses the existing getquantumshieldaddress RPC with a new fresh backup
destination; spending uses decoderawtransaction, previewquantumshieldspend
and submitquantumshieldspend with an explicit exact-output/fee confirmation
and native tip-bound approval. Advanced payment requires a prepared unsigned
transaction; protected balance inventory, ordinary destination/amount
construction and protected staking are not implemented by this GUI delta.

## Scope and qualification

No changes to consensus parameters, activation heights, monetary policy,
historical identifiers, mining eligibility predicates, wallet custody,
protected validation or existing stake submission rules. The only node-side
change is the read-only status RPC and its build-capability flag.
Run python3 programme/release/verify-asveru-branding.py for source and
asset checks. This is not a build, a live payment, a live stake or
an independent review. Qualify Ubuntu first, inspect the actual GUI,
then include Windows native runtime and relocated macOS portable checks
in the consolidated release programme.
