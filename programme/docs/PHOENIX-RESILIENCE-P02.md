# Phoenix P02 — Shared stale-tip policy integration

Development baseline b5fe6c2d544223131e0b41bb0683230fb6ba415a.
Shared resilience pin 656ff02777a4f0caad42f893cfa04e0444aff177.
P02 integrates the RC07 stale-tip predicate into the existing
PeerManagerImpl::TipMayBeStale path; existing initialization, locks,
scheduler, connection controls and eviction behaviour remain owned by
the existing peer manager. Header-only dependency; no Python research
runtime, automatic circuit breaker, mining permission or block-validity
changes. This is parity-oriented modularization, not a new recovery
mechanism. The dependency must be verified at its exact commit.

The development-machine inventory shows an older clean 63d9062 build;
updating from it also includes seventeen intervening Phoenix commits.
Preserve previous binaries and source ref, do not touch real datadirs.
Run the existing denialofservice, miner, native CPU mining and related
regression tests before considering further integration. Confirm the
exact CTest inventory and no skips in the selected qualification batch.
Review protected consensus file diffs against the integration base.
Full regression, independent network acceptance, wallet and treasury
accounting, recovery and sustained operation remain release gates.

No changes to live services or mainnet. The candidate remains unqualified.
Adaptive monitoring and recovery adapters are subsequent steps, and
the last-resort circuit breaker remains disabled.
