# R5G — native reference manuals and remaining build identity

R5F targeted workflow 46841800796 succeeded at
c1fcd7b42bbb29f472df04fe1d9646d56b7b6b9b. Native service/packaging remains open.

New manual generator reads canonical executable names from the identity
manifest, captures actual help/version and attribution, escapes roff control
sequences, records exact binary SHA256 values, and refuses existing staging
directories. All requested binaries must be available before writing output.
Partial role selection is development-only; production packaging needs every
enabled executable. Run only trusted, reviewed native binaries in an isolated
environment. No manuals generated from real binaries are supplied here.

Example after native build (run from the repository root):
```sh
python3 aurzola-core/contrib/devtools/generate-manuals.py \
  --manifest aurzola-core/localisation/identity/aurzola.json \
  --bin-dir /tmp/prf-build/bin --output-dir /tmp/prf-reviewed-manuals
```
Review actual defaults, rendering, attribution and exact release identity.
Configure a separate packaging build with INSTALL_MAN=ON and
XNUVA_MANPAGE_DIR pointing to reviewed manuals, then stage-install and verify
binary hashes against evidence. INSTALL_MAN remains OFF until reviewed.

Remaining build identity findings: top-level project(BitcoinCore) remains
a compatibility-sensitive CMake project name; inventory downstream project
variables, generated packages, dependencies and external consumers before
changing it. AURZOLA_RELEASE_VERSION currently says 1.0.0-transition2-dev.
Select a reviewed Profundus development version and check RPC/GUI/version
consumers separately; do not alter CLIENT_VERSION_* or network handshake
fields for branding. No version or project name changed in this batch.

Fixture tests are not native generation, rendering or installation evidence.
No consensus, monetary, wallet, activation, or Phoenix change.
