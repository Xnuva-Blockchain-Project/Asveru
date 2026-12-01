// SPDX-License-Identifier: MIT
#pragma once
#include <validation.hpp>
#include <uint256.h>
class CTransaction;
class CCoinsView;
namespace profundus::core_adapter {
// Development-only native core adapter. Deliberately not invoked by
// ConnectBlock, mempool, mining, RPC or production wallet operations.
// Caller must hold the relevant chainstate synchronization and supply the
// authenticated current coins view. The synthetic marker is NOT a witness
// version or a spendable production output. No whole-transaction validity.
[[nodiscard]] validation::Outcome CheckCandidate(
    const CTransaction& transaction, const CCoinsView& coins,
    const uint256& genesis, bool lab_active, validation::WorkBudget budget,
    const secp256k1_context* classical, const pq::Provider* provider) noexcept;
}
