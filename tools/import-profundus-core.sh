#!/usr/bin/env bash
set -euo pipefail

# Development-only import. The copied core retains Aurzola consensus until
# explicitly adapted. Do not compile, run or release it as Asveru.
branch=development/asveru-profundus
base=ce208f007423e7e5b3361796c6b9f96e65bb29df
legacy=3362dbe5bb13a0e0049dcec3cc2a38f4a09afddb
cd "$(git rev-parse --show-toplevel)"
test "$(git branch --show-current)" = "$branch"
test -z "$(git status --porcelain)"
test ! -e asveru-core
git merge-base --is-ancestor "$legacy" HEAD
test "$(git rev-parse HEAD:legacy-source)" = "$(git rev-parse "$legacy^{tree}")"
git fetch --no-tags https://github.com/Xnuva-Blockchain-Project/Aurzola.git "$base"
git cat-file -e "$base^{commit}"
test "$(git rev-parse "$base:aurzola-core/CMakeLists.txt")" != ""
git cat-file -e "$base:aurzola-core/COPYING"
# Gitlinks require an explicit separately verified import; never silently omit.
if git ls-tree -r "$base:aurzola-core" | grep '^160000 '; then
    echo "Core contains gitlinks; resolve and pin these before import." >&2
    exit 1
fi
git merge --allow-unrelated-histories -s ours --no-commit "$base"
git read-tree --prefix=asveru-core/ -u "$base:aurzola-core"
cat > ASVERU-CORE-IMPORT-STATUS.md <<'EOF'
# Native core import checkpoint — NOT an Asveru client

The tree at asveru-core/ is the exact Aurzola core source from
ce208f007423e7e5b3361796c6b9f96e65bb29df. The full source ancestry is retained.
All Aurzola parameters, branding and inherited configuration are UNADAPTED.

Do not build a production candidate, connect this tree to any public network,
open existing wallets, or use it for mining before Asveru integration.

Required native adaptations include:
- Historical signed transaction version and conditional nTime serialization,
  transaction IDs, sighashes, empty outputs and coinstake classification.
- Historical block signatures, version-dependent block IDs and Scrypt PoW.
- Asveru main/test/regtest identities, checkpoints and network separation.
- Branch-context PoS modifiers, separate difficulty, UTXO and signature checks.
- Native mining and wallet staking; shared PoW/PoS issuance cap in chainstate.
- Historical issuance audit; no arbitrary anchor or reset.
- Quantum Shield, shared dependencies, rebranding and genesis regression.
- Production preflight with required features enabled, then Golden Standard.

Root CMakeLists.txt remains the existing isolated shared-module harness.
No production build, consensus change or activation is authorized here.
EOF
git add ASVERU-CORE-IMPORT-STATUS.md
git commit -m "ASV-P06A: import pinned Aurzola core with ancestry; adaptation required"
git merge-base --is-ancestor "$base" HEAD
git merge-base --is-ancestor "$legacy" HEAD
test "$(git rev-parse HEAD:asveru-core)" = "$(git rev-parse "$base:aurzola-core")"
test "$(git rev-parse HEAD:legacy-source)" = "$(git rev-parse "$legacy^{tree}")"
test -z "$(git status --porcelain)"
echo "ASV-P06A source import integrity PASS"
git log -1 --oneline
