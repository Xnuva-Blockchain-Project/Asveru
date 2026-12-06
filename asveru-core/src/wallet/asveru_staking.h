// SPDX-License-Identifier: MIT
#pragma once
#include <uint256.h>
#include <cstdint>
#include <optional>

class COutPoint;
namespace wallet {
class CWallet;
struct WalletContext;

// Shared native stake submission for explicit RPC and automatic worker.
// No wallet or chain locks may be held by the caller.
std::optional<uint256> TryAsveruStake(CWallet& wallet, const COutPoint& prevout, uint32_t timestamp);
void StartAsveruStaking(WalletContext& context);
void StopAsveruStaking(WalletContext& context);
}
