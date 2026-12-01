# PRF-F1 — native core build and coins-view adapter integration

The development branch now includes an explicit AURZOLA_ENABLE_QUANTUMSHIELD
build option (OFF by default). ON requires OpenSSL >=3.5 and uses the existing
core secp256k1 target. It adds E1/E2/E3 libraries to the node's target graph,
E4 to the wallet target graph when enabled, and a native coins-view adapter.
The read-only RPC probes actual candidate provider availability without
claiming consensus enforcement or wallet readiness. The static wallet notice
remains accurate. No mainnet or regtest consensus flags have changed.

The adapter accepts core CTransaction and CCoinsView, copies authoritative
prevouts, checks duplicate/missing inputs and MoneyRange, preserves raw
serialized hash byte order, extracts the canonical four-item candidate witness
and passes the resulting data to E3. It is internal, not registered as an RPC
or called from block acceptance. The synthetic marker is not a real output
version. A success only describes candidate protected inputs, not full validity.
Caller synchronization and full consensus checks are still required.

Build from full repository, preserving sibling programme/modules directory:

    cmake -S aurzola-core -B /tmp/prf-core -DAURZOLA_ENABLE_QUANTUMSHIELD=ON -DENABLE_IPC=OFF -DENABLE_WALLET=ON -DBUILD_TESTS=ON -DTAO_ENABLE_RANDOMX=ON
    cmake --build /tmp/prf-core
    ctest --test-dir /tmp/prf-core --output-on-failure -R '^(profundus\.|profundus_adapter_tests$)'

Expect four module CTest entries and one core Boost suite. The core test creates
disposable keys, signs from the encrypted envelope and checks a native transaction
against a synthetic coins view; it is not a mined block, wallet database or
network qualification. Run targeted RPC functional test separately. No compilation
or execution claimed. Build prerequisites include existing core dependencies
and separately installed OpenSSL 3.5+; exact production dependency pins remain
open. The opt-in option is not an activation mechanism.

Next required work: independently qualify E1 provider error semantics and vectors,
review wire/version and historical collision evidence, deterministic resource
limits and activation mechanism, then add an isolated regtest consensus path
including block/mempool/miner rules and typed errors. Implement actual wallet
database, ownership, key wrapping and backup restore-to-spend. Static library
linkage is not proof all objects are included in shipped binaries or invoked in
production. No real addresses, keys, funds, activation or release authorized.

## Integrated release requirement

Profundus must deliver a coherent working node, consensus, wallet, RPC/GUI,
mining, treasury and explorer path rather than a set of dormant modules.
The production gate in PROFUNDUS-QUANTUMSHIELD-PRODUCTION-GATE.md remains
mandatory. The branch-specific GitHub smoke workflow builds the actual core
and runs only the five new candidate test entries. Its Debian 13 image and
packages are mutable smoke-test dependencies, not approved release pins.
It deliberately does not build the GUI, run the full historical suite, start
nodes, or publish/deploy binaries. A successful smoke is not F2 completion,
QS approval or production release authorization. No workflow result is
claimed at publication.
