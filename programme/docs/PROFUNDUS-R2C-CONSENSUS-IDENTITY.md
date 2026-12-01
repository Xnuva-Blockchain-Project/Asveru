# PRF-R2C — generic PoW consensus interfaces and coin-specific subsidy adapter

Staged on development/profundus-r2-identity after R2B. The five active
parameter-driven PoW headers now live under consensus/pow/ and use the
canonical xnuva::consensus_pow namespace. Legacy header and namespace
aliases remain for other consumers, including the separate experimental
reference headers. Migrate validation, mining RPC, native CPU miner,
headers synchronization and the targeted header-sync regression.
No new consensus policy, algorithm, seed calculation or activation value.

Aurzola's subsidy adapter moves to aurzola/subsidy.{h,cpp}, with
aurzola::monetary::GetBlockSubsidy as the actual implementation.
The historical source include remains a forwarding header/using declaration.
The subsidy adapter continues to call the unchanged monetary_policy.h.
No generic module owns Aurzola's cap, recovery issuance, deduction,
maturity, schedule or activation parameters. The old C++ subsidy symbol
is not ABI-compatible: rebuild all consumers together. Do not mix objects
compiled against old and new internal symbols.

Three experimental test-only headers remain in their original paths for
separate review; historical naming and copyright remain where appropriate.
No exhaustive external consumer audit yet. This is a source migration,
not extraction into an independent module or a tested release.

Qualification: configure and build actual core, exercise existing
subsidy boundary tests, RandomX seed/activation and header sync tests,
mining RPC/native miner, compatibility headers and historical validation.
No tests executed, no ID gate closed, no change to mainnet or Phoenix.
