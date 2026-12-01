# PRF-R2B — neutral hashing implementation paths and build interfaces

Staged after R2A on the temporary identity branch. Same eventual Profundus
release. No consensus algorithm, seed, dependency pin or activation change.

- Canonical option XNUVA_ENABLE_RANDOMX; fresh configurations still accept
  TAO_ENABLE_RANDOMX when the canonical option is absent. Once canonical
  value is cached it wins; remove old cache entry when migrating. Default ON
  unchanged. CI will exercise canonical option after integration.
- Actual adapter target xnuva_randomx_adapter, public xnuva::randomx_adapter
  alias, transitional tao_randomx link alias and unchanged archive basename.
  Old direct build target invocation needs migration; aliases are link-only.
- Move RandomX and Scrypt implementations and two fixtures into crypto/pow.
  Old include paths forward to neutral headers; no duplicate implementations.
  Neutral xnuva::pow source aliases reuse the historical symbols for ABI
  compatibility. Actual legacy symbol namespace removal is still outstanding.
- Migrate native CPU mining and block hashing callers, plus both isolated
  fixtures. Other callers using legacy includes continue through shims.
- Retain test executable names and FetchContent identity for existing scripts
  and offline source overrides; historical comments, diagnostic strings and
  ancestry remain. Do not rename chain-specific PoW selector, subsidy,
  deployment or persistent data without a separate reference audit.

Qualification pending: configure fresh legacy ON/OFF and canonical ON/OFF,
reconfigure migrated caches, validate dependency pin and target graph,
build both test executables and core, compare exact reference hashes,
exercise consensus and mining affected tests. No compilation or execution
claimed. No ID gate closed and no change to active release branches.
