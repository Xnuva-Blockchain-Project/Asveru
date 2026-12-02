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

// Candidate-only disposition. Not a consensus validity decision. Inactive
// means the laboratory check is unavailable, not that an input is invalid.
enum class CandidateDisposition { continue_legacy, reject_candidate, defer_local };
[[nodiscard]] constexpr CandidateDisposition ClassifyCandidate(validation::Result result) noexcept {
    using R = validation::Result;
    using D = CandidateDisposition;
    switch (result) {
    case R::no_protected_inputs:
    case R::protected_inputs_valid: return D::continue_legacy;
    case R::malformed:
    case R::invalid_signature_or_key:
    case R::over_budget: return D::reject_candidate;
    case R::inactive:
    case R::local_error: return D::defer_local;
    }
    return D::defer_local;
}

// Combine completed candidate results without order dependence. A local
// fault takes precedence over rejection until a retry can establish validity.
// Never pass individual failures into a first-error/short-circuit queue if
// this precedence is required. Work must already be bounded before dispatch.
[[nodiscard]] constexpr CandidateDisposition CombineCandidate(
    CandidateDisposition left, CandidateDisposition right) noexcept {
    using D = CandidateDisposition;
    const auto known = [](D d) {
        return d == D::continue_legacy || d == D::reject_candidate || d == D::defer_local;
    };
    if (!known(left) || !known(right) || left == D::defer_local || right == D::defer_local)
        return D::defer_local;
    if (left == D::reject_candidate || right == D::reject_candidate)
        return D::reject_candidate;
    return D::continue_legacy;
}
}
