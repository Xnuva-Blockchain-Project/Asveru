# R3A — currency-independent PoW transition boundary

Extract the existing algorithm selection and seed-height arithmetic into
a standard-library-only header. Existing Consensus::Params adapter
supplies the network's activation and epoch length. No new activation,
default values, algorithm, difficulty rule or arithmetic. Keep the
historical namespace compatibility alias. The implementation is shared
inside the core, not yet published as a separate pinned repository.

Independent compile-time fixtures use two unrelated parameter sets and
disabled, invalid, transition, rollover and maximum-height cases:
`c++ -std=c++20 -I aurzola-core/src programme/qualification/profundus-identity/pow_transition_contract.cpp -o /tmp/prf-pow-contract && /tmp/prf-pow-contract`.

Tests are added, not yet executed. Integrated build and affected tests
remain necessary; no ID gate closed. The existing identity branch
diverges from main at R2F; merge without discarding GUI qualification.
No change to Phoenix, monetary policy or live network.
