# R3C — generic contextual seed tracking

Extract the original state machine into a standard-library-only template
parameterised by hash, header and context adapter. The core adapter retains
the existing RandomXSeedTracker name and supplies native header hashes,
ancestry linkage and network-specific transition parameters. Preserve
sequential advancement, authenticated-anchor preconditions, rollover and
all-or-nothing batch behavior. No changes to difficulty, hashing, network
defaults or activation. The generic tracker is not a PoW verifier.

Independent contract fixture exercises two synthetic parameter sets,
discontinuous headers, verifier rejection, rollback, rollover and anchor
restoration. Compile with:
`c++ -std=c++20 -Wall -Wextra -Werror -I aurzola-core/src programme/qualification/profundus-identity/seed_tracker_contract.cpp -o /tmp/prf-seed-contract && /tmp/prf-seed-contract`

Staged separately while R3B core and GUI qualification run. Tests not yet
executed; integrate the new contract in CI and qualify native header-sync
regressions. Still an internal shared boundary, not a separately released
module. No gate closure, no Phoenix or mainnet changes.
