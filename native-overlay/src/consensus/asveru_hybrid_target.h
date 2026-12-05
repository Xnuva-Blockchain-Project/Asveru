// SPDX-License-Identifier: MIT
// Hopium legacy consensus provenance: legacy-source/src/pow.cpp,
// chain.cpp and consensus/params.h at 3362dbe5bb13a0e0049dcec3cc2a38f4a09afddb.
// Native overlay candidate: not yet applied to the imported core.
#pragma once
#include <chain.h>
#include <xnuva/retarget.hpp>
#include <optional>

namespace asveru::consensus {
using xnuva::pos::Target;
enum class ProofKind { work, stake };
struct HybridTargetPolicy {
    Target pow_limit, pos_limit, pos_limit_v2;
    int64_t spacing_v1, spacing_v2, timespan;
    int64_t negative_fix_time, protocol_v2_time, protocol_v3_time;
    bool no_pow_retarget, no_pos_retarget;
    bool v2(int64_t t) const { return t > protocol_v2_time && t != 1739371452; }
    bool v3(int64_t t) const { return t > protocol_v3_time && t != 1739371453; }
    bool negative_fix(int64_t t) const { return t > negative_fix_time && t != 1739371451; }
    Target limit(ProofKind kind, int64_t time) const {
        return kind == ProofKind::work ? pow_limit : v2(time) ? pos_limit_v2 : pos_limit;
    }
};

// The resolver MUST derive proof type from validated full-block metadata on
// the candidate branch. A header alone cannot distinguish historical staking
// blocks. An unresolved index is never silently assumed to be proof-of-work.
template<class Resolve>
std::optional<const CBlockIndex*> last_same_proof(const CBlockIndex* p,
                                                 ProofKind kind, Resolve&& resolve)
{
    while (p && p->pprev) {
        const auto proof = resolve(*p);
        if (!proof) return std::nullopt;
        if (*proof == kind) break;
        p = p->pprev;
    }
    return p;
}

// Preserve legacy initial-block boundaries, protocol-time predicates and
// same-proof ancestry; reuse the pinned engine's actual retarget arithmetic.
// An unresolved result is a qualification blocker, not a valid target.
template<class Resolve>
std::optional<uint32_t> next_hybrid_target(const CBlockIndex* parent,
                                         ProofKind kind,
                                         const HybridTargetPolicy& policy,
                                         Resolve&& resolve)
{
    using namespace xnuva::pos;
    if (!parent) {
        if (kind != ProofKind::work || policy.pow_limit == 0) return {};
        return encode_compact(policy.pow_limit);
    }
    const auto initial_limit = policy.limit(kind,parent->GetBlockTime());
    if (initial_limit == 0) return {};
    const auto prev = last_same_proof(parent,kind,resolve);
    if (!prev || !*prev) return {};
    if (!(*prev)->pprev) return encode_compact(initial_limit);
    const auto earlier = last_same_proof((*prev)->pprev,kind,resolve);
    if (!earlier || !*earlier) return {};
    if (!(*earlier)->pprev) return encode_compact(initial_limit);
    const auto t = (*prev)->GetBlockTime();
    const auto spacing = policy.v2(t) ? policy.spacing_v2 : policy.spacing_v1;
    const auto limit = policy.limit(kind,t);
    const auto no_retarget = kind == ProofKind::stake ? policy.no_pos_retarget : policy.no_pow_retarget;
    return next_target(Retarget{(*prev)->nBits,spacing,policy.timespan,
        t-(*earlier)->GetBlockTime(),limit,no_retarget,policy.negative_fix(t),policy.v3(t)});
}
} // namespace asveru::consensus
