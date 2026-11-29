# TR2-G — restore native peer discovery

## Root cause and provenance

Europa's maintained source at f4ad062b85bf33205c726b4612714b4ea70c41b8
(src/chainparams.cpp, src/chainparamsseeds.h, README.md) explicitly defines
81.130.208.151:11342 as the public historical bootstrap endpoint. The
modernised Aurzola mainnet constructor cleared both DNS and fixed seeds.
A fresh empty addrman therefore had no automatic discovery source.

Restore the published endpoint, not Bitcoin or TAO seed addresses, using
the modern BIP155 tuple: IPv4 network 01, length 04, address 51 82 d0 97,
port 2c 4e (11342). The existing native network manager imports fixed seeds
when reachable networks have no addresses; normal fallback is after about
60 seconds when DNS seeding is enabled. Existing address gossip, validation,
peers.dat persistence and reconnection paths remain unchanged. No consensus,
chainwork, mining policy, wallet, port or wire identity changes.

TR2-H adds the operator-approved Contabo VPS 1 endpoint 84.247.164.62:11342
(BIP155 tuple 01 04 54 f7 a4 3e 2c 4e). The experimental Aurzola service
was previously configured to listen on this P2P port and synced the
historical chain. Independent inbound public P2P reachability and service
flags remain to be verified for both endpoints. Two hosting locations
reduce single-host dependence but share project administration.
This is a source correction, not a live discovery PASS. DNS seeds remain
empty until actually provisioned and independently qualified; do not invent
DNS hostnames or assume a VPS address is reachable merely because RPC works.
No privileged peer or operator whitelist. Preserve -connect, -fixedseeds=0,
-dnsseed=0, -onlynet and explicit seed/addnode overrides. Regtest stays seedless.

## Release qualification (R029, R040)

1. Compile and run the net_tests seed decoding regression.
2. From a fresh isolated data directory on an independent external host,
   start the candidate with no addnode, connect, seednode or imported peers.dat.
   Use distinct local RPC/P2P ports, wallet disabled, no production datadir.
3. Confirm automatic outbound P2P handshake and expected network service flags.
   Record time to first peer and count of independently learned peers.
4. Verify genesis, block 1, buried anchor, common-height hash and chainwork
   against independent authoritative nodes, then complete historical sync.
5. Stop cleanly; confirm peers.dat exists, restart without manual nodes,
   verify automatic reconnection and subsequent live block acceptance.
6. Qualify additional stable public nodes across independent network providers,
   failure of the original endpoint and DNS/fixed-seed fallback. Use a
   temporary test seed configuration for failure injection, not disruption
   of the live network. Verify opt-out and isolated regtest behaviour.
7. Publish reviewed seed changes in source only after reachability and
   chain identity evidence. DNS seed infrastructure must return eligible
   peers with appropriate service flags; verify service-filtered queries
   and fallback behaviour. Avoid a single operator as sole bootstrap source.

Existing RC1 services and treasury miners must remain untouched.
