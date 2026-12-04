// SPDX-License-Identifier: MIT
#pragma once
#include <consensus/amount_arithmetic.h>
#include <xnuva/pos.hpp>
#include <algorithm>
#include <limits>
namespace asveru::experimental {
using Amount = xnuva::amount::AtomicAmount;
constexpr Amount issuance_cap = 110000000LL * 100000000;
constexpr Amount amount_limit = std::numeric_limits<Amount>::max();
enum class RewardKind { work, stake };
// Host must derive all values from validated transactions on the candidate
// parent branch. Historical replay and activation are separate native gates.
// issued is cumulative positive net issuance, not UTXO supply.
struct RewardContext {
    RewardKind kind;
    Amount issued;
    Amount scheduled_subsidy;
    Amount ordinary_fees;
    Amount coinbase_outputs;
    Amount coinstake_inputs;
    Amount coinstake_outputs;
};
struct IssuanceResult {
    Amount newly_issued;
    Amount next_issued;
    Amount available_subsidy;
};
inline std::optional<IssuanceResult> check_reward(const RewardContext& c) {
    using namespace xnuva::amount;
    if (!InRange(c.ordinary_fees,amount_limit) ||
        !InRange(c.coinbase_outputs,amount_limit) ||
        !InRange(c.coinstake_inputs,amount_limit) ||
        !InRange(c.coinstake_outputs,amount_limit)) return {};
    const auto budget=xnuva::pos::asveru_cap(c.issued,c.scheduled_subsidy);
    if (!budget) return {};
    Amount gross_reward=0;
    switch(c.kind) {
        case RewardKind::work:
            if(c.coinstake_inputs || c.coinstake_outputs) return {};
            gross_reward=c.coinbase_outputs;
            break;
        case RewardKind::stake:
            if(c.coinbase_outputs || !c.coinstake_inputs) return {};
            // Stake principal is not new issuance. A principal burn does not
            // reopen previously consumed issuance capacity.
            if(c.coinstake_outputs>c.coinstake_inputs)
                gross_reward=*CheckedSubtract(c.coinstake_outputs,c.coinstake_inputs,amount_limit);
            break;
        default: return {};
    }
    const Amount newly_issued=gross_reward>c.ordinary_fees
        ? *CheckedSubtract(gross_reward,c.ordinary_fees,amount_limit) : 0;
    if(newly_issued>*budget) return {};
    const auto next=CheckedAdd(c.issued,newly_issued,issuance_cap);
    if(!next) return {};
    return IssuanceResult{newly_issued,*next,*budget};
}
}
