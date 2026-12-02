# R5H / F2A — development version and historical witness inventory

R5G fixture workflow 46842075244 succeeded at 06eb303604efe989ea3b90dbb1740b85da23d24f.

R5H changes only public development release label to
1.0.0-transition3-dev. Inherited CLIENT_VERSION_* values, subversion
format, copyright and CMake project name remain unchanged. Native
version/help/RPC/GUI and packaging evidence is still required; no release
tag or production binary created.

F2A begins the D3 historical collision investigation with a read-only
offline scanner of contiguous decoded getblock(hash,2) JSONL from genesis
through an explicitly supplied tip. It inventories native witness program
shapes and single-push redeem script candidates; no output version selected.
An authenticated chain export, snapshot consistency, historical P2SH prevout
authentication, current UTXO classification and independent review remain
required. No live node was queried. Structural counts cannot authorize
activation. The synthetic fixture marker f0 is not a witness version.

The provider import failure ambiguity and operational error propagation
remain OPEN. Before wiring consensus, qualify independent ML-DSA vectors,
provider errors and deterministic budget; review synchronous and queued
validation paths, historical collisions, and native wire design. No mainnet
or regtest consensus rule changed. Quantum Shield remains a candidate.

All new tests use synthetic fixtures only.
