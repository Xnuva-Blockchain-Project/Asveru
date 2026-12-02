# R5B — source-level operator compatibility review

Reviewed against c730ddc472d593cabc055b4be216ee121c04a8ba.

| Path or interface | Classification | Disposition |
|---|---|---|
| src/common/args.cpp BITCOIN_CONF_FILENAME | C | Keep symbol temporarily; actual runtime filename is aurzola.conf. |
| contrib/init/bitcoind.service | B/C | OPEN: inherited unit launches /usr/bin/bitcoind and uses Bitcoin paths/user. Do not install or start as Aurzola. Design an explicit operator-owned migration; qualify service and RandomX execution/hardening. |
| contrib/devtools/gen-bitcoin-conf.sh | B/C/D | OPEN: inherited tool defaults to bitcoind, bitcoin.conf and root-relative paths. Retain attribution; replace with reviewed neutral tooling before shipping. |
| doc/man/bitcoind.1 | B/C/D | OPEN: header and content describe Bitcoin Core v31.1.0, including foreign defaults. Generate manuals from the exact qualified Aurzola executable rather than text substitution. |
| cmake/module/InstallBinaryComponent.cmake | C | OPEN: renames installed manpage but not content; filename alone does not establish identity qualification. Historical component and build handles intentionally retained. |
| src/CMakeLists.txt TAO_ENABLE_RANDOMX | C | Keep explicit compatibility alias with XNUVA_ENABLE_RANDOMX precedence. |
| src/CMakeLists.txt taox_shared_randomx_foundation and legacy test output names | A/C | OPEN: audit external build/cache/test consumers before migration; do not silently alter working scripts. |

These are individual inspected examples, not completion of the whole identity
inventory. Service templates and manuals must not be presented as qualified
Aurzola operator documentation. No production or consensus changes.
