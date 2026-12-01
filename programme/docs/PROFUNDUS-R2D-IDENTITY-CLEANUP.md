# PRF-R2D — actual hashing namespaces and test-only source boundaries

Canonical C++ hashing implementations now live in xnuva::pow, not merely
using declarations into inherited namespaces. Keep source compatibility
using declarations and forwarding headers until all consumers are reviewed.
This changes internal mangled symbols: full rebuild required; no claim of
binary ABI compatibility. No algorithm or hash-byte change. Preserve
historical Scrypt provenance. Two error messages use neutral RandomX names.

Move three experimental PoW reference headers to test/pow, with a neutral
test namespace and source alias. No production use authorized. Rename two
header synchronization regression source files; keep existing executable
and build target names for operator-script compatibility until R4. Do not
remove historical copyright or protocol names. Other inherited first-party
source identifiers, generated configuration, external scripts, Qt branding
and compatibility exceptions still need inventory and migration.

The parent Profundus baseline b7acdeea644a1a77ab1aa2f77105613887a9d10d
passed its integrated GitHub core smoke (run 46755266798); that result
does not qualify R2A–R2D. Bring the staged commits into the same Profundus
branch for integrated compilation and targeted tests. No mainnet rules,
coin policy, deployment or historical data changes. No ID gate closed.
