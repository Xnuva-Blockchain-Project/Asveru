# Aurzola Profundus — Transition Release 3 development register

Established 2026-12-01. Status: DEVELOPMENT ONLY; Phoenix recovery and production qualification remain separate.

## PRF-A baseline evidence

- Verified main and initial Profundus branch: 2bb1815eb17e068efb348d3a6d2cf3aa15c66b68.
- Phoenix resilience and qualification branches pointed to that commit at intake. ASIC rescue branch is separate (460d54bc5abfa7e4ea2a8465621880d1a6b4ac18).
- Historical Release Protection and Historical Tag Protection rulesets reported active; main itself reported protected=false. No changes to rulesets, main, tags, releases or deployment.
- Existing issue #2: GUI worker control height and adaptive hashrate/chart label presentation; #3: identity and compatibility audit.
- Source build root: aurzola-core/. Do not confuse it with legacy src/, modern-core (Bitcoin upstream gitlink), or upstream-bitcoin-core-31.1. Retain historical source and provenance pending dependency audit.

## Module inventory

Observed branch heads are discovery evidence only, NOT selected upgrades. The effective Phoenix build pins take precedence over the older TR2 candidate manifest.

| Repository | Observed main head | Existing Phoenix pin / status |
|---|---|---|
| Xnuva-RandomX-Engine | 276c6d0a09573f26662e44719f639a761dfc880a | 908a466710c252cc7f19563018d0924f24658d5c (CMake) |
| Xnuva-Difficulty-Resilience | b84294fc63fff232b7461d4578853370375a3b82 | 082379b78a55634a85a5eb6d497cd4ed78207a97 (CMake, verified commit) |
| Xnuva-Mining-Module | 066ffffc8102117684ea1ed261313d984848e779 | 57fbf4ad24149f08f6ff51f7052c195653aabc1f (optional CMake integration) |
| Localisation | 7d427426c81537e9e628e9ccf70ed3404824ea5f | 73233b44e093f07a3a43dded29f9fc06cc71d6a2 (gitlink) |
| Xnuva-Migration-Module | 514632afaf20a43df73faac3070d33503556d229 | prior candidate 7c74a5b54a18d4bddc112522d43d048f05600285; effective integration not established by intake |
| Binary-Builder | e1db67fc36094f55e3f7941e804761ffd4d6d4a9 | prior candidate ca217d5ad38f2f2e1745b896a24e02d634d57c0d |
| Xnuva-Proof-of-Stake-Engine | eaff3cf244761035dddb16980e0c289a5efccbce | future Sestovi/Asveru integration; no Aurzola PoS change |
| Golden-Standard-Modernisation | 15cd31b746cda17af56d2a92715f0b160be8c11d | standards reference |
| Xnuva-QuantumShield | d35783e57c727fc134aa42080a53d6f47d977ff5 | research branch research/ml-kem-security-review at 343daac8f3507248311e9344bd7e8ca9e828a794; no production integration |

Operational recovery and treasury accounting: existing implementation to be mapped across node and service adapters; no new repository or replacement module presumed.

## Quantum Shield intake

Research commit tree contains verify.hpp, hybrid.hpp, openssl_provider.hpp, corresponding implementations and contract/lab tests, a CMake library and separate lab build, and research documents. Refer to pinned [chain integration requirements](https://github.com/Xnuva-Blockchain-Project/Xnuva-QuantumShield/blob/343daac8f3507248311e9344bd7e8ca9e828a794/docs/CHAIN-INTEGRATION-REQUIREMENTS.md), [qualification roadmap](https://github.com/Xnuva-Blockchain-Project/Xnuva-QuantumShield/blob/343daac8f3507248311e9344bd7e8ca9e828a794/docs/QUALIFICATION.md) and [wallet migration design](https://github.com/Xnuva-Blockchain-Project/Xnuva-QuantumShield/blob/343daac8f3507248311e9344bd7e8ca9e828a794/docs/STARSHIP-WALLET-MIGRATION.md). Earlier Starship terminology refers to the TR3 quantum workstream; programme codename is Profundus. All QS-001 through QS-009 remain OPEN. OpenSSL lab self-round-trips are not independent known-answer tests. ML-KEM is key establishment, not transaction signatures. No production provider selection, dependency upgrade, consensus or wallet activation authorised.

## Independent architecture policy

No wholesale upstream rebase. Preserve licence, copyright and ancestry; selectively assess and port security fixes with provenance, compatibility review and tests. Generic shared code uses currency-neutral terminology; coin adapters own genesis, monetary policy, address formats, chain identity, consensus and activation. Classify identities A generic, B currency-specific, C historical/protocol/compatibility, D attribution; do not mass rename. Existing TR2 module boundary document is a starting point, not a substitute for source audit.

Six independent currencies: Aurzola (AUZV), Denzuve (DZUV), Duprezo (DPZE), Sestovi (SEZQ), Asveru (ASVR), Numoneta (NUMT). Numoneta requires separate revival qualification. No merger or inherited activation parameters. Princeps / Principes is display nomenclature only; preserve atomic precision, amounts and monetary rules.

## Batch register

| Batch | Status | Next evidence |
|---|---|---|
| PRF-A | initial repository inventory recorded | finish source/dependency mapping and recover operational adapters |
| PRF-B | initial build identity findings available | classify symbols and cross-references, compatibility plan |
| PRF-C | pending | pin audit, compare existing module interfaces |
| PRF-D | research recovered | review API/provider failure, threat model and independent vectors |
| PRF-E | pending | targeted source rebranding, no global replacement |
| PRF-F | issue intake complete | GUI and denomination implementation |
| PRF-G | policy established | maintenance procedures, dependency/security register |
| PRF-H | pending | integration build and targeted qualification |

Golden Standard: real network acceptance, wallet credit and accounting, treasury where applicable, restart/recovery, history preservation, 24–48h sustained operation and security qualification. During development test changed/affected functionality; final integrated release qualification remains mandatory. No chain reset, monetary change, forced migration, premature activation, weakening validation or production disruption. Native compilation and runtime qualification are deferred while Phoenix rescue occupies the development machine. No native tests were performed during this inventory.

## Mandatory deep rebranding and commonality gate

Owner approved 2026-12-01. [Acceptance criteria and delivery sequence](PROFUNDUS-IDENTITY-COMMONALITY-GATE.md) are required alongside Quantum Shield, not optional post-release cleanup. All ID-01–ID-06 remain OPEN.
