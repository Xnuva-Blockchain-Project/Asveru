# Asveru native integration checkpoint — not release qualified

P06I applies the previously prepared wire and network identity changes to native source.
The original source snapshots remain unchanged in ancestry and legacy-source.
Mainnet and test/regtest genesis hashes and the Merkle root were independently reconstructed with Python SHA256d/Scrypt.

Production qualification build defaults: GUI, wallet, daemon, CLI, tests, native CPU mining, RandomX and Quantum Shield ON. CMake rejects disabled required features in the default qualification profile. Four pinned Aurzola Profundus security module subtrees are imported unchanged because the native build references them.

**No production activation or deployment.** These edits are uncompiled. The historical mainnet identity is staged, but the RandomX activation height and seed epoch remain unset pending Asveru-specific approval; inherited Aurzola activation must never be used. Native mining still has inherited Aurzola identity/recovery interlocks. The native hybrid validation, PoS, issuance, wallet staking, CashAddr codec, script-rule compatibility, Quantum Shield consensus/wallet integration and full rebranding are incomplete. Historical chain anchors, live chainwork and issuance must be verified. Do not connect this incomplete client to mainnet, open live wallets, or qualify it on T620. Do not interpret enabled CMake options as operational functionality.

No diagnostic or production test result claimed. No change to any live node.
