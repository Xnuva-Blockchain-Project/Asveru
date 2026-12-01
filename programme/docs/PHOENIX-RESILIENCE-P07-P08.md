# Phoenix P07–P08 — Statistical monitoring and recovery evidence

Previous targeted P05–P06 qualification: exact Phoenix 98fed43a8d4d1f8f7c95422f38f4a3ae837bc2db;
module 376b53ac5b3ee3b30af7c0759bfe79cd57ca95b6; 43 adaptive checks,
3072 controller combinations and six transitions, three directly affected
CTest suites passed in 34.37 seconds. No production deployment.

P07–P08 module pin 082379b78a55634a85a5eb6d497cd4ed78207a97.
P07 uses existing node scheduler, ten-second nominal snapshots of validated
active chain, including zero-block periods. Mainnet only, timestamp-independent
target rules only. Bounds the baseline intensity exposure using minimum proof
work of the actual observed extension and next required target. Resets on
unavailable chain state, non-ancestral tips, >64-block intervals, PoW switch,
or invalid elapsed time. Bounded 30-window scan; baseline learned over at
least one hour and sixteen observed blocks, frozen for at most six hours.
Nominal ideal-known-baseline threshold is not a calibrated false-alarm
probability with a learned reference, batched receipts or network delays.
Reorgs occurring and reversing between snapshots cannot be identified.
Coverage gaps can hide extreme bursts; logs are diagnostic, not permission
to intervene. No claim of RC17 simulation parity or prevention.

P08 records last connecting validated header and monotonic observation time
in existing per-peer state. Uses connected peer IDs and existing keyed
network group, then checks local index under cs_main. At stale-tip checks
every sixty seconds, RC04 evidence assessment reports unknown, conflicting
or corroborated. Ten-minute lifetime; node-state removal on disconnect.
Announcements may echo known headers, not prove independent mining or
a peer's full-chain validation. Connection snapshot is not atomic with
chain state, and no explicit challenge or independent operator proof exists.
No authority to grant or extend recovery permission. Existing exact-parent
opt-in recovery unchanged. No new mining restrictions, circuit breaker,
difficulty, chain selection, transaction or block validation rules.

Targeted qualification: compile/run statistical_profile_test and evidence_test
at exact module pin, build Phoenix incrementally, and run peerman_tests
for affected peer-manager code. The mainnet-only scheduled path remains
unqualified in real operation; use isolated fixture/targeted runtime
qualification before enabling any stronger policy. No additional broad
regression here. Full release qualification remains outstanding.
