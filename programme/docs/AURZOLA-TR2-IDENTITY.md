# TR2-E — Independent source identity

The active source tree is aurzola-core/. This is a Git tree relocation
with targeted branding changes, not a consensus change or rebasing operation.

New build: cmake -S aurzola-core -B build-aurzola-tr2
Use the full flags and dependency instructions in INSTALL. Do not reuse old
CMake caches. External scripts referencing taox-core must be updated.

## Identity boundaries

- Product: Aurzola Core; currency AUZV, formerly Europa ERA.
- Executables: aurzola, aurzolad, aurzola-cli, aurzola-qt, aurzola-wallet,
  aurzola-tx, aurzola-util.
- Configuration: aurzola.conf; Unix data directory ~/.aurzola; PID aurzolad.pid.
- GUI settings identity: Aurzola / Aurzola-Qt. Preserve existing settings.
- Roman heritage icons and splash already referenced by active GUI resources.
- Windows wrapper resource now uses Aurzola rather than Denzuve.
- Historical root src/, TaoCoin-qt.pro, migration records, upstream snapshots
  and modern-core submodule remain provenance, not active Aurzola source.

## Still required

Audit internal src/tao paths, namespaces, CMake project and target names,
TAO_ENABLE_RANDOMX and related flags, test harness identifiers, translation
contexts/catalogues, manpages, installer metadata, platform-specific icons,
packaging and CI. Rename coordinated dependencies together; preserve
compatibility aliases where appropriate. Do not globally replace upstream
copyright, cryptographic standards, historical records, wire identifiers,
signed-message prefixes or wallet database formats.

Compile from a clean source checkout; run complete regression and install
qualification, including staged desktop launch and Windows resource
inspection when supported. No runtime or build PASS claimed.
