# PRF-B/C — Neutral build interfaces and effective pins

Development only. Introduce namespaced CMake aliases for existing crypto, util, common and optional RandomX adapter targets. Legacy target names, physical archive names, build options, output names, dependency repository URLs, FetchContent identifiers and consensus implementations remain intact. The consensus library and node use neutral aliases for their existing crypto and RandomX links respectively. CMake aliases do not themselves change target implementation or generate a separate archive.

Centralise the three exact effective Phoenix revisions in aurzola-core/cmake/XnuvaModulePins.cmake. Do not substitute the latest module main heads or the older TR2 candidate manifest. The localisation gitlink remains separately pinned; other candidates are not automatically adopted.

No claim of standalone currency-independent libraries: inspect dependencies on chain parameters, logging, amounts, client version, headers and global state before extracting shared code. No rename of persisted configuration, protocol, scripts, consensus symbols or ABI. Retain all inherited attribution.

Qualification pending: configure with RandomX ON/OFF, native mining ON/OFF (ON requires RandomX), GUI and daemon builds, inspect resolved dependency revisions and link targets. Run affected hash and mining tests after native build. No activation changes.

## R1 interface coverage

Added neutral aliases for consensus, node, CLI, client version and optional wallet targets; underlying implementation and archive names remain unchanged. This is a transitional compatibility layer, not completion of deep rebranding. See PROFUNDUS-IDENTITY-COMMONALITY-GATE.md.
