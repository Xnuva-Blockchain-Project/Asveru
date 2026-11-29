# TR2-I — GUI freeze investigation

Source baseline: 8d04dd70483da78b95eb6e4da23453115d4e661c.

Confirmed code path: TransactionTablePriv::index -> Wallet::tryGetTxStatus
acquires cs_wallet with TRY_LOCK but then calls Chain::findBlock, whose
implementation waits for cs_main. This can block the Qt event loop during
validation. Replace only that indexed metadata lookup with tryGetBlockTime
using TRY_LOCK; no disk access, no consensus change. If unavailable, leave
existing transaction status intact and retry on later requests. Other chain
implementations may return false until they implement this optional method.
Add a regression with a separate thread attempting lookup while cs_main is
held; require timely false and successful exact timestamp when uncontended.

This is a confirmed blocking path, not proof that it caused the reported
GNOME unresponsive prompts. Other source candidates include synchronous
initial ClientModel cache fills, getWalletTx on CT_NEW, wallet balance
calculation on the GUI thread, notification bursts after rescans, sorting
and table invalidation. Do not rewrite those paths blindly or drop events.

Instrumentation: a 250ms GUI timer logs event-loop gaps of >=1000ms after
the event loop resumes. Wallet poll logs elapsed time >=250ms including
balance/model refresh. No transaction IDs, addresses, keys or balances in
new diagnostics. No graphical redesign or changes to mining or migration.
A prolonged freeze can prevent the heartbeat itself from running; collect
thread backtraces if it does not recover. Compare CPU, I/O and lock contention.

Qualification:
- Compile exact candidate, run wallet_tests and native Qt regression.
- Fresh sync with no wallet, then a disposable migrated development-fund
  wallet with substantial historical transactions; compare freeze frequency.
- Compare sync from network and local block replay, wallet rescan, and
  ordinary fully synced use. Check transaction confirmation/maturity updates,
  sorting, reorg handling, wallet unload, restart and shutdown.
- Record heartbeat gaps, refresh durations, CPU/I/O and stack traces during
  stalls. Test navigation, window repaint and responsive shutdown during IBD.
- Verify that deferred transaction status converges without dropped events
  once the lock is available. Balance and ownership must reconcile.
- Only then decide if additional notification batching or asynchronous
  wallet snapshots are required. Full 157-suite and 24–48h gates remain.

No compilation or runtime profiling claimed by this commit.
