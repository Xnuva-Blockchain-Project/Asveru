# R4D — canonical internal archives and diagnostic targets

Nine core static archives and the RandomX adapter now use their actual
XNUVA target names by default. Existing legacy CMake link aliases remain.
External tooling that explicitly opens historical private archive filenames
must use a fresh configuration with XNUVA_LEGACY_ARCHIVE_NAMES=ON;
canonical and legacy files are not generated simultaneously. Clean builds
avoid stale archive ambiguity. No change to installed public executables
or public kernel API/library naming. Legacy compatibility option and
canonical archive presence must be qualified before release.

Three RandomX/headersync diagnostic executable targets use neutral roles;
their historical filenames and compatibility build handles remain. The
FetchContent key taox_shared_randomx_foundation is deliberately retained
to avoid breaking offline source overrides and cache paths; the pinned
dependency revision is unchanged. TAO_ENABLE_RANDOMX remains a legacy
cache option. No algorithm/consensus changes. Generated config header
has canonical guard and retains legacy marker, clientversion includes
canonical header. CMake project name and remaining platform packaging,
GUI translations and third-party names require separate review.

Add archive presence checks to R4 qualification. R4D staged only; new
builds, legacy archive option, diagnostic targets and platform packaging
not yet qualified. Preserve provenance and no Phoenix/mainnet changes.
