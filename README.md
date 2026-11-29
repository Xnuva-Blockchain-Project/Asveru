# Aurzola Core (AUZV)

Part of the XNUVA Blockchain Project.

## Development status

Aurzola Transition Release 2 continues the modernisation
of the historical Europa (ERA) cryptocurrency.

[Transition Release 1](https://github.com/Xnuva-Blockchain-Project/Aurzola/releases/tag/v1.0.0-rc1)
is the unstable experimental "Frankenstein" release: non-mining node testing only.
Retain existing Europa wallets and mining installations until Release 2 is qualified.

See [the Release 2 requirements register](programme/docs/AURZOLA-TR2-REGISTER.md)
and [installation guide](INSTALL).

The development objective is a qualified production release.

The current development source is not approved for production deployment.
Mainnet block-template creation remains disabled pending qualification.

## Project identity

- Cryptocurrency: Aurzola
- Ticker: AUZV
- Historical cryptocurrency: Europa (ERA)
- Smallest monetary unit: Princeps
- Plural monetary unit: Principes
- Atomic units per AUZV: 100,000,000

Princeps is named in memory of Prince,
a beloved companion of the project founder.

## Blockchain continuity

Aurzola is the continuation of the Europa blockchain.

Modernisation does not authorise a blockchain reset,
coin swap or arbitrary balance alteration.

Historical ownership, genesis, transaction history,
address compatibility and monetary rules must be preserved.

The proposed release includes a specific legacy recovery
mechanism which requires independent historical and
monetary qualification before production deployment.

## Monetary policy

- Maximum lifetime issuance: 4,200,000 AUZV.
- Original base subsidy: 10 AUZV.
- Mainnet subsidy halving interval: 210,000 blocks.
- Coinbase maturity: 20 blocks.

The existing development recovery policy must be qualified
against historical chain data and the lifetime issuance cap.

No adaptive lost-coin emission is activated by this release.

## Technology

- Modernised Bitcoin Core 31.1-derived foundation.
- Historical Scrypt proof-of-work compatibility.
- Shared modular XNUVA RandomX Engine.
- Native Qt graphical wallet.
- Shared modular localisation infrastructure.
- Independent software development and release lifecycle.

RandomX mainnet activation remains disabled.

Future development follows an independent project roadmap,
with selectively reviewed upstream security improvements
and continued upstream attribution.

## Engineering status

The preserved functional development foundation achieved
156 cumulative regression passes across development builds.

This does not constitute qualification of the final
branded release candidate.

The final release requires fresh regression testing,
historical blockchain replay, monetary reconciliation,
wallet compatibility, independent network acceptance,
proxy qualification, restart and recovery testing,
and sustained operation verification.

## Repository structure

The modernised application source is under aurzola-core/.

The active source directory is independently named for Aurzola. Some internal
build targets and implementation identifiers retain inherited names pending a
coordinated compatibility audit. Root src/, upstream snapshots and TAO
migration research are historical references, not the active application.

Active development branch:

modernisation/aurzola-transition-release-2

Preserved functional foundation:

20fc7ddd5933ffe6770b54f4815f93e368213f85

## Historical repository

https://github.com/Xnuva-Blockchain-Project/Europa

## Shared project components

https://github.com/Xnuva-Blockchain-Project/Xnuva-RandomX-Engine

https://github.com/Xnuva-Blockchain-Project/Localisation

## Engineering standards

https://github.com/Xnuva-Blockchain-Project/Golden-Standard-Modernisation

Reliability first. Release second.

## Licence and attribution

Distributed under the applicable MIT software licence.

Existing upstream copyright notices, third-party
licences and Git development ancestry are preserved.

## Project website

https://europazeus.org
