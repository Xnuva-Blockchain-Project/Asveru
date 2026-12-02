# R5F — operator tooling safety and identity

The inherited Bitcoin files remain as historical references with attribution.
Do not install them as Aurzola documentation or services.

- Added an isolated **regtest-only** systemd example. It is not installed,
  enabled, or started by the build. Provision a dedicated aurzola account,
  fresh configuration, dedicated directories and exact reviewed binary
  first. Type=exec is process launch, not RPC readiness. Runtime service
  and RandomX hardening tests remain required. No existing service is migrated.
- The new configuration reference generator accepts an explicit trusted
  Aurzola daemon and writes only commented help/version text to a new
  aurzola.conf.example. Existing files are refused. It is not a migration
  tool or a complete validated configuration. Run against a qualified binary
  in a disposable staging directory.
- INSTALL_MAN now defaults OFF. Explicit ON requires canonical manuals
  in XNUVA_MANPAGE_DIR; historical filenames are no longer silently renamed.
  Prepare manuals from the exact qualified executables, review chain-specific
  defaults and stage-install before enabling. No qualified manuals are supplied
  by this batch. Packaging completeness therefore remains OPEN.

The new targeted workflow checks a synthetic executable, isolated service
arguments and the static manual guard. It does not prove native daemon
behaviour, systemd runtime or CMake packaging. Those are next affected
qualification gates. No production deployment, mainnet, wallet, or
consensus changes. Keep existing operator configuration and backups intact.
