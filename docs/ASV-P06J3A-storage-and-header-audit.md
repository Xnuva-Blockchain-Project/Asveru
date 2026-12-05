# P06J.3A — full-block and historical storage paths

Native full-block checks distinguish PoW and PoS. Historical version and parent timestamp predicates are restored. Two unrelated Europa checkpoints removed; pinned Hopium checkpoint map contains genesis only. Independently verified live historical anchors still required.

Stake disk data is authenticated through expected block identity, classification, Merkle root, signature, target and timestamp instead of Scrypt proof. Startup checks connected stake records and parent-derived modifiers; missing/pruned/unconnected stake context fails closed. Known work modifiers are checked. Native regression added, not yet compiled.

Remaining: P2P header admission, pre-sync anti-DoS, compact blocks, contextual header retarget and provisional claimed work must be adapted together. Do not remove PoW anti-spam barrier without replacement. UTXO/issuance, staking wallet, historical anchors, prune-safe metadata, native build and historical replay remain incomplete. All production switches remain enabled. No network deployment or T620 qualification.
