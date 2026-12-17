// SPDX-License-Identifier: MIT
#pragma once
#include <chain_identity_security.h>

namespace asveru::security {
// Reuse the qualified identity predicate, not Europa's chain anchors.
// T620 native replay candidate: genesis through height 151084, issuance and restart passed.
// 2026-12-17: Node01, mail server and Contabo legacy nodes reported matching
// genesis, block 1, buried anchor and anchor chainwork at common height 157973.
// Native continuation and release remain unqualified.
// This development candidate retains the identity, peer and IBD predicates.
// It is not a stale-tip recovery authorization.
inline constexpr aurzola::security::ChainIdentityPolicy MAINNET_CHAIN_IDENTITY_POLICY{
    151084,
    "00000270333dc42277a321c31bf0107115d8d6b551279e4c13c187a36ec6e133",
    "b50de3a8509d4d8e2e4a43b925f6ced489df85cc6ebab7e6214e8519d86c3027",
    "8125feac1b9a85c45ac85d39971f503b51ccd124d5ee02397c14ca0a981ca743",
    "000000000000000000000000000000000000000000000009d311265e9a6ce7a6", true,
};
inline constexpr aurzola::security::StaleTipRecoveryPolicy MAINNET_STALE_TIP_RECOVERY{
    -1, "", "",
};
inline constexpr std::string_view REGTEST_GENESIS{
    "00006df14898b89ab69bee0a544e010b26b946c030060d2d363f0f3f3c570db3"
};
using aurzola::security::CanCreateProductionBlock;
using aurzola::security::CanRecoverStaleTip;
} // namespace asveru::security
