# Phoenix P03 — Passive observation adapter

P02 targeted development-machine qualification passed: six suites, 205.01
seconds, 161 registered suites; exact source 75705f4aeea781868e9d451f64bdf60146e09982
and resilience pin 656ff02777a4f0caad42f893cfa04e0444aff177.
Full network and regression qualification remains outstanding.

P03 pins 97d926f346c8cd8e227fb3e86d61abfe849e553b.
The existing peer manager observes only current, script-valid active-tip
extensions, after initial download, using the existing validation callback.
Try-lock chain state; discard stale or contended observations rather than
stall validation. Reorgs, skipped/batched notifications, clock reversal,
invalid inputs and gaps over one hour reset the sample. Aggregate block
count and approximate work over at least 60 seconds. Diagnostic NET logs
only; no new thread, scheduler, mining permission, difficulty change or
automatic action. No additional work for the mainnet validation algorithm.

This is the data adapter, not a live RC17 statistical detector. The
notification clock is local callback time, not proven hash/receipt time.
No sample is emitted during a complete halt, or until a qualifying tip
arrives. Coalesced callbacks are discarded, and sampling can be biased
toward quiet periods. Do not use this telemetry as independent chain
evidence, measured hash rate, or a warning/actuation trigger. Subsequent
qualification must address sampling coverage and baseline calibration.

Run module tip_observation_test and the six P02 targeted suites on
the exact P03 candidate; no live wallet, service or mainnet changes.
Then assess actual regtest notification and reset behaviour, including
reorg, before implementing the RC09/RC14/RC17 diagnostic signal adapter.
