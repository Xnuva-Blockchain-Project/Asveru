#ifndef AURZOLA_CHAIN_IDENTITY_SECURITY_H
#define AURZOLA_CHAIN_IDENTITY_SECURITY_H

#include <arith_uint256.h>
#include <chain.h>
#include <uint256.h>

#include <string_view>

namespace aurzola::security {

// Local block-template policy, not a new block validity or consensus rule.
struct ChainIdentityPolicy {
    int buried_anchor_height;
    std::string_view genesis_hash;
    std::string_view block1_hash;
    std::string_view buried_anchor_hash;
    std::string_view minimum_chainwork;
    bool production_block_creation_enabled;
};

// RC2 qualification must independently verify block 1, the buried anchor
// and its accumulated work before enabling this policy.
inline constexpr ChainIdentityPolicy MAINNET_CHAIN_IDENTITY_POLICY{
    /* buried_anchor_height = */ -1,
    /* genesis_hash = */ "3371d05fac15f3aa5ceb494538e736ea3b9fcb5c78613ef57c0abe3205ac44a3",
    /* block1_hash = */ "",
    /* buried_anchor_hash = */ "",
    /* minimum_chainwork = */ "",
    /* production_block_creation_enabled = */ false,
};

// Caller holds cs_main when inspecting the live block index.
// The explicit policy parameter permits isolated positive and negative tests.
inline bool CanCreateProductionBlock(const ChainIdentityPolicy& policy,
                                     const CBlockIndex* tip, bool initial_download,
                                     bool has_peer)
{
    if (!policy.production_block_creation_enabled || initial_download ||
        !has_peer || !tip || policy.buried_anchor_height < 1 ||
        tip->nHeight < policy.buried_anchor_height) return false;

    const auto genesis_hash = uint256::FromHex(policy.genesis_hash);
    const auto block1_hash = uint256::FromHex(policy.block1_hash);
    const auto anchor_hash = uint256::FromHex(policy.buried_anchor_hash);
    const auto work = uint256::FromHex(policy.minimum_chainwork);
    if (!genesis_hash || !block1_hash || !anchor_hash || !work ||
        genesis_hash->IsNull() || block1_hash->IsNull() ||
        anchor_hash->IsNull() || work->IsNull()) return false;

    const auto* genesis = tip->GetAncestor(0);
    const auto* block1 = tip->GetAncestor(1);
    const auto* anchor = tip->GetAncestor(policy.buried_anchor_height);
    return genesis && genesis->phashBlock && genesis->GetBlockHash() == *genesis_hash &&
           block1 && block1->phashBlock && block1->GetBlockHash() == *block1_hash &&
           anchor && anchor->phashBlock && anchor->GetBlockHash() == *anchor_hash &&
           anchor->nChainWork >= UintToArith256(*work) &&
           tip->nChainWork >= UintToArith256(*work);
}

} // namespace aurzola::security

#endif // AURZOLA_CHAIN_IDENTITY_SECURITY_H
