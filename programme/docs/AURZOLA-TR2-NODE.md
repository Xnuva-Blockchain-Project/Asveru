# Release 2 isolated node installation reference (unqualified)

This is a staging guide, not approval for production deployment. The
experimental RC1 installations can continue to run unchanged. Never stop
other currencies, replace their binaries or share RPC credentials.

The sample systemd service and configuration in aurzola-core/contrib/aurzola/
are for a dedicated Linux service account. Create an aurzola system user
and group, a mode-0700 /srv/coins/aurzola/data owned by that account,
and a root-owned /etc/aurzola directory. Install the configuration mode 0640
root:aurzola. Copy only verified binaries to /opt/aurzola/bin; install the
service into /etc/systemd/system only after reviewing existing ports and paths.

The native mainnet fixed-seed fallback includes the historical Europa T620
endpoint and operator-approved Contabo VPS 1 candidate. External P2P reachability
and automatic discovery remain release qualification gates. The sample does not
require manual addnode entries if bootstrap succeeds.
Use additional independently verified Aurzola peers if necessary; no private LAN
addresses or unverified DNS names belong in release code.
For parallel staging alongside a legacy node, select distinct P2P and RPC
ports in an isolated config. Never share a data directory.

Use systemctl daemon-reload, start the service explicitly, and inspect logs.
Before enabling it at boot, verify genesis, historical anchor, tip, chainwork,
peers, IBD status, txindex and restart recovery. Use the installed CLI with
the exact conf/datadir and service account, not a legacy executable.

RPC stays on loopback. Explorer access uses constrained authenticated tunnels
and narrowly scoped cookie retrieval. On node migration, check the helper
reads the new cookie and keep the unrelated currencies' paths unchanged.
Do not print cookies or widen their permissions. Verify actual RPC responses
and indexing progress; loader success alone is not a successful RPC test.

Do not enable mining on an experimental build. Complete 24–48 hours of
sustained live-network operation and record evidence before production release.
