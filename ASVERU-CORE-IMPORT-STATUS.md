# Native core import checkpoint — NOT an Asveru client

The tree at asveru-core/ is the exact Aurzola core source from
ce208f007423e7e5b3361796c6b9f96e65bb29df. The full source ancestry is retained.
All Aurzola parameters, branding and inherited configuration are UNADAPTED.

Do not build a production candidate, connect this tree to any public network,
open existing wallets, or use it for mining before Asveru integration.

Required native adaptations include:
- Historical signed transaction version and conditional nTime serialization,
  transaction IDs, sighashes, empty outputs and coinstake classification.
- Historical block signatures, version-dependent block IDs and Scrypt PoW.
- Asveru main/test/regtest identities, checkpoints and network separation.
- Branch-context PoS modifiers, separate difficulty, UTXO and signature checks.
- Native mining and wallet staking; shared PoW/PoS issuance cap in chainstate.
- Historical issuance audit; no arbitrary anchor or reset.
- Quantum Shield, shared dependencies, rebranding and genesis regression.
- Production preflight with required features enabled, then Golden Standard.

Root CMakeLists.txt remains the existing isolated shared-module harness.
No production build, consensus change or activation is authorized here.
