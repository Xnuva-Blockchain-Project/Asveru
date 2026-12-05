// SPDX-License-Identifier: MIT
#pragma once
#include <chain_identity_security.h>

namespace asveru::security {
// Reuse the qualified identity predicate, not Europa's chain anchors.
// Block 1, buried anchor and exact chainwork still need independently
// corroborated Hopium network evidence. Empty values cannot pass the
// existing predicate. This does not change mining build switches or
// consensus rules, and is not a stale-tip recovery authorization.
inline constexpr aurzola::security::ChainIdentityPolicy MAINNET_CHAIN_IDENTITY_POLICY{
    0,
    "00000270333dc42277a321c31bf0107115d8d6b551279e4c13c187a36ec6e133",
    "", "", "", true,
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
