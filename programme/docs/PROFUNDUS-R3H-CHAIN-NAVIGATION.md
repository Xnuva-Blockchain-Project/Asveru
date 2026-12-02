# R3H — extend ancestry module

Extract historical block locator spacing and last common ancestor traversal
to the existing generic ancestry header. Native wrappers still own block
hashes, block locator wire format and the core Assume invariant check.
Preserve skip selection, locator order, and fork traversal; both common
ancestor inputs must belong to the same valid rooted index graph. No
fork-choice, locking, chainwork, network or monetary policy changes.

Extend standalone contract with shared and divergent ancestors, equal
nodes, unequal heights, exact locator spacing and fork-specific IDs,
genesis and empty locator. Include the ancestry contract and native
chain_tests in the next core qualification. Tests not yet executed.
Keep these mechanisms in the existing ancestry module branch; no new
repository or separate overlapping module. No Phoenix changes.
