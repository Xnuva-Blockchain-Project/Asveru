# Phoenix P05–P06 — Adaptive advisory profile and local work readiness

P03 targeted regression passed six suites and 17 independent telemetry
checks, with 161 registered suites. P04 harness 35f92ca is retained for
future isolated qualification; not executed or required in this batch.

Owner direction: batch changes and qualify directly affected functionality;
retain previous comprehensive regression evidence. Run the final complete
suite once against the frozen release candidate.

P05 pins shared module 376b53ac5b3ee3b30af7c0759bfe79cd57ca95b6.
Bounded weighted observed-work profile (eight intervals) learns after
at least four intervals, sixteen blocks and thirty minutes. Descriptive
reciprocal 2/4/8 bands and six consecutive elevated or reduced intervals
with minimum exposure and block count lead to fresh warmup. Reset on
observation discontinuity. Local NET debug log only, no change to mining
permissions, peer rules, validation, difficulty or block acceptance.
These are illustrative engineering thresholds, not RC17 statistical
confidence parameters. Variable callback intervals omit silent periods
and can miss rapid updates; cannot assert production hash-rate accuracy.
No live RC17 statistical warning port yet: requires valid predictable
target exposure and coverage across zero-block windows. Do not apply
RC17 likelihood ratios to these event-conditioned samples.

P06 normal native mining readiness uses shared RC01 controller and retains
existing chain identity, connectivity, IBD and freshness gates. Adds
script-validity check. Regtest special path unchanged. Actual work parent
rechecked after dataset preparation. Existing exact-parent opt-in
emergency recovery retained; no new permission or extension, and not
claimed as live RC04 corroboration. The shared engine already owns worker
lifecycle; do not introduce duplicate supervisors. RC04 live peer
evidence and expiry remain open, as do actual runtime monitoring coverage
and the final production qualification. Circuit breaker disabled.
No changes to consensus files or live node/wallet data.

Targeted checks: shared adaptive_profile_test, existing controller_test,
native_cpu_mining_tests and native_mainnet_mining_gate_tests. Existing
peer/network integration previously qualified in P02/P03; additionally
run peerman_tests for modified notification path. Final full regression,
network and wallet accounting and sustained operation remain required.
