# R3G — generic ancestry navigation

Move the original skip-height calculation and ancestor traversal into a
standard-library-only template. Native CBlockIndex delegates to it.
Preserve the exact skip selection expression, boundary checks, assertion
and parent fallback. The caller owns the index graph and authenticates
its ancestry. No block locator, common ancestor, fork selection, chainwork,
database, locking or network policy changes. No new consensus rule.

Standalone synthetic fixture checks all heights on two branching chains,
invalid heights, skip-height bounds and parent-only fallback. Existing
chain_tests exercise randomized native ancestry and common-ancestor queries.
Compile contract with C++20 and core include path; add it and chain_tests
to the next qualification batch. No tests executed at commit time.
The module branch is for future repository extraction, not a released
dependency. No change to Phoenix, monetary policy or activation.
