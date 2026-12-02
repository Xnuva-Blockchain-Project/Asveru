# R5H / F2A — development version and historical witness inventory

R5G fixture workflow 46842075244 succeeded at 06eb303604efe989ea3b90dbb1740b85da23d24f.

R5H changes only public development release label to
1.0.0-transition3-dev. Inherited CLIENT_VERSION_* values, subversion
format, copyright and CMake project name remain unchanged. Native
version/help/RPC/GUI and packaging evidence is still required; no release
tag or production binary created.

F2A begins the D3 historical collision investigation with a read-only
offline scanner of contiguous decoded getblock(hash,2) JSONL from genesis
through an explicitly supplied tip. It inventories native witness program
shapes and single-push redeem script candidates; no output version selected.
An authenticated chain export, snapshot consistency, historical P2SH prevout
authentication, current UTXO classification and independent review remain
required. No live node was queried. Structural counts cannot authorize
activation. The synthetic fixture marker f0 is not a witness version.

The provider import failure ambiguity and operational error propagation
remain OPEN. Before wiring consensus, qualify independent ML-DSA vectors,
provider errors and deterministic budget; review synchronous and queued
validation paths, historical collisions, and native wire design. No mainnet
or regtest consensus rule changed. Quantum Shield remains a candidate.

All new tests use synthetic fixtures only.

## F2I — pinned historical RPC capture (2 December 2026)

Pre-batch review of the full R5 tree at 39d1d18435f6911d9c3dba38551cfe73142c14b9
and earlier Profundus branches (all ancestors) found the existing offline
scanner but no equivalent pinned historical capture path. Extend that
scanner, do not duplicate it. New optional export mode calls only
getblockchaininfo, getblockhash and getblock(hash,2) via a local CLI.
Requires explicit genesis, tip, height, expected chain (main by default)
and an unpruned node. Checks both boundaries, each RPC block identity,
contiguous links and decoded transaction count via existing inventory.
Preserves JSON numeric tokens and records byte length and SHA256.
A completion manifest appears only after successful validation; partial
directories cannot be reused or passed off as completed captures.

Example after independently verifying the intended node and anchor values:
```sh
python3 programme/qualification/profundus-identity/witness_inventory.py \
  --export-dir /path/to/new-evidence-directory --cli /path/to/aurzola-cli \
  --datadir /path/to/verified-node-data --chain main \
  --genesis VERIFIED_GENESIS --tip VERIFIED_TIP --height VERIFIED_HEIGHT
```
Use a trusted archival node; no RPC secrets or private keys in the report.
Do not upload chain exports to GitHub automatically. Tip changes fail
closed; a fresh destination is needed for retry. Initial block download
and headers are recorded, not used to claim network readiness.
Synthetic fixtures cover valid capture, digest, no overwrite, tip change,
wrong block and pruned node. Real historical capture has not been run.
This is trusted-node evidence, not independent block/merkle authentication
or proof against transient reorgs. P2SH prevout authentication, UTXO
classification, independent review and live activation remain blocked.

## F2J — trusted-node historical prevout binding

F2I exact commit 9437542819170bdf677b035a433c66f3b7421247:
inventory run 46861922317 passed three witness tests at 10:30:58 UTC;
native run 46861922335 passed the adapter suite 1/1 at 10:41:54 UTC.
Before F2J, the R5 tree and ancestry were inspected. Existing scanner
only counted structural redeem candidates. Phoenix main and R5 source
both already support getblock verbosity 3 with undo-derived prevouts.
Reuse that native read-only interface, not a second blockchain parser.

Optional --bind-prevouts requests verbosity 3 for non-genesis blocks;
genesis remains verbosity 2. Require script evidence for every
non-coinbase input. Count exact P2SH HASH160 matches separately from
nonmatching redeem candidates, never treating missing undo as absence.
Use the existing capture command with --bind-prevouts appended.
The mode is also available for offline JSONL analysis. It does not
prove independent historical authenticity, consensus validity or
classify current UTXOs. Unknown P2SH commitments may still conceal
unrevealed redeem scripts. No witness version or activation selected.
Synthetic fixtures pending execution. Actual capture requires a
trusted archival node, and must be undertaken before advancing the
historical compatibility gate. Do not restart or modify a live node.

## F2K — offline evidence verification and candidate unspent replay

F2J inventory run 46864814004 passed four historical fixtures at exact
37c7218ee796cede1ca9bfce086abccc58aa4c53. Its automatically triggered
native job was still running at intake; preserve it on R5. F2K uses a
separate development/profundus-f2k-history branch, with the existing
Python inventory job extended to that branch only. No native build
trigger or production change on this branch.

Reuse the capture, inventory, and undo-derived scripts. New verify mode
checks manifest boundaries, length and SHA256, recomputes the original
inventory, and optionally tracks native witness and P2SH unspent
candidates in transaction order. Genesis outputs excluded, as native
ConnectBlock skips genesis transactions. Unknown/mismatched candidate
spends, ambiguous duplicate tracked outpoints and missing undo evidence
fail closed; historical duplicate exceptions require explicit review,
not silent rewriting. Previously revealed P2SH commitments are separate
from unrevealed or unmatched commitments. This is an in-memory
candidate-only history replay, not a full independently validated UTXO
set. Resource requirements depend on chain history. A later native
chainstate comparison and independent history review remain required.

After obtaining the trusted-node capture using --bind-prevouts:
```sh
python3 programme/qualification/profundus-identity/witness_inventory.py \
  --verify-dir /path/to/capture --track-unspent \
  --genesis VERIFIED_GENESIS --tip VERIFIED_TIP --height VERIFIED_HEIGHT \
  --chain main --output /path/to/new-unspent-report.json
```
Keep source capture private and immutable. Hashes detect byte changes
relative to the supplied manifest, not a maliciously replaced manifest.
No live capture, independent validation, activation or release.

## F2L — offline native chainstate candidate comparison

F2K run 46865788227 passed five historical fixtures at exact
1e2a1a0089629f447debe8b1bc855144c6d6c0ee (10:54:01 UTC).
Pre-batch tree and source inspection established existing native
scantxoutset supports exact raw(script) descriptors and returns
success, height, bestblock and outpoint/script tuples. Reuse it.
No new RPC or node implementation.

The replay now records the set of ALL observed native witness/P2SH
scripts, including spent scripts and genesis shapes, and a sorted
outpoint/script SHA256 commitment for the apparent unspent set.
A later operator can extract candidate_scan_contract.scan_objects
as the descriptor array for native scantxoutset start, then save the
complete JSON result. Only use an isolated archival chainstate copy:
the native RPC can flush chainstate and scan the entire UTXO database.
Do not run it automatically against a production node or assume a
large descriptor array fits CLI argument limits. Plan the operator
invocation after measuring descriptor count. Empty inventories do not
authorize a successful native comparison.

Rerun the local offline --verify-dir ... --track-unspent command
with --native-scan /path/to/saved-scan.json and a fresh --output.
It rejects incomplete/wrong-tip results, unexpected scripts,
duplicates and missing/extra or altered outpoints. Compare only
same-tip results. This is trusted-node corroboration for the
observed script set, not independent UTXO completeness, history
authentication, monetary reconciliation or activation authorization.
No scan executed here. New synthetic comparison fixtures pending CI.

Full-suite regression remains reserved for the final frozen candidate
on the T620, with a fresh development-machine build first, isolated
from production services and wallets. Keep targeted GitHub checks
during development; do not claim release qualification from fixtures.

## F3G–F3I — bounded native historical scan preparation

The F3 consolidated tree at 5ef6067be4ff131f20a6629b80e02092c471ac51
already contains the complete F2I–F2L history tooling. Reuse the existing
scanner, not a second chain parser or RPC transport. F3D–F3F passed
2/2 targeted native suites at that revision (run 46911544229, 15:28:06 UTC).

F3G writes deterministic bounded raw-descriptor JSON argument files
from the verified captured history (512 KiB / 4096 descriptors per file,
operational bounds only). F3H verifies the exact plan and descriptor
bytes, requires every saved native result at the same tip and height,
checks partition membership and consistent native txouts, rejects duplicate,
missing or extra results, and reuses the original complete candidate
outpoint/script digest comparison. F3I tests the negative paths in the
existing Python suite, using path-scoped CI without native compilation.
No new native module. No RPC execution by the tool.

On a verified historical capture, append
`--prepare-scan-plan /path/to/new-plan` to the existing
`--verify-dir ... --track-unspent --output NEW_REPORT` invocation.
The scan-plan.json lists descriptor and result filenames and hashes.
On a separately isolated archival copy at exactly the pinned tip,
the existing CLI supports -stdin (rpc_cli_main.cpp:1251).
Each descriptor file contains one JSON line, so it can be supplied
without putting a large JSON argument in the operating system argv:

    /path/to/aurzola-cli -datadir=/path/to/isolated-copy -stdin scantxoutset start < descriptors-000001.json > scan-000001.json

Run sequentially, not concurrently. Use explicit local configuration
and verify node identity before any scan. Each partition requires a
full native UTXO scan and can flush chainstate; do not run on live
production nodes. Empty inventories are not successful native comparisons.
After all complete scans, use the existing verify invocation with
`--scan-plan /path/to/plan --native-batches /path/to/results` and a
fresh output. Preserve scan evidence privately. This compares only
observed candidate scripts at a trusted snapshot, not independent
historical validation or complete monetary/UTXO reconciliation.
No actual chain data captured or scanned, no production witness decision.
