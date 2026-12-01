# PRF-R2A — canonical internal library target migration

Staged from b7acdeea644a1a77ab1aa2f77105613887a9d10d while its integrated core build is running. This is a
temporary integration candidate for the same Profundus release, not another
product or independent chain. Do not merge before the baseline result is reviewed.

The actual first-party static targets crypto, util, consensus, common, node,
wallet, CLI and client version now use xnuva_core_* canonical identifiers.
Their xnuva::core_* public CMake aliases remain. Legacy bitcoin_* link aliases
and archive OUTPUT_NAME values are deliberately retained for compatibility.
CMake aliases are not buildable targets: scripts invoking a legacy library
name directly via cmake --build --target must be migrated or explicitly
supported before merging. Executable targets and install components remain
unchanged. No source paths, ABI, protocol, license or attribution changed.

Inspected non-vendored first-party core CMake target consumers (including
kernel TARGET_OBJECTS and mutation calls, Qt, unit tests, fuzz, benchmark,
wallet tests and Profundus integration). Mutation calls use real targets,
not aliases. This is not a full textual or packaging audit. Future R2 batches
must check other tracked consumers, CI/tooling, direct build targets, RandomX
option migration, generic source paths and exception dispositions. No
dependencies, mining/consensus rules, wallet or monetary behavior changed.

Qualification: configure daemon/wallet GUI ON and OFF, kernel, fuzz and bench
configurations as applicable; inspect real target inventory and archive
names, link affected targets, run targeted tests; check old link aliases
and direct build tooling. No configure/build/test executed on this candidate.
No ID gate closed. No production deployment authorized.
