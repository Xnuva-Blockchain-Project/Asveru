// SPDX-License-Identifier: MIT
#pragma once
#include "protected_tx.hpp"
#include "provider.hpp"
#include <secp256k1.h>

namespace profundus::validation {
using tx::Bytes;
using tx::Digest;
// Synthetic fixture marker, NOT a valid assigned native witness program.
// Never expose it through address generation or production validation.
inline constexpr std::uint8_t FIXTURE_MARKER = 0xf0;
enum class Result { no_protected_inputs, protected_inputs_valid, inactive,
    malformed, invalid_signature_or_key, over_budget, local_error };
struct InputAuthorization {
    Bytes witness; // exact serialized candidate stack for protected inputs
    bool empty_script_sig;
};
struct WorkBudget {
    std::uint64_t used, cost_per_protected_input, limit;
};
struct Outcome {
    Result result;
    std::uint64_t charged; // resulting budget on successful preflight
};

// Candidate transcript only; matches D2 laboratory domain and field order.
[[nodiscard]] std::vector<std::uint8_t> transcript(const Digest& chain,
    const Digest& spending, Bytes classical_key, Bytes pq_key);

// Caller must supply complete transaction data and authenticated prevouts in
// exact input order. This isolated adapter cannot authenticate chain data,
// check monetary rules, verify legacy inputs, or decide network activation.
// "protected_inputs_valid" NEVER means the whole transaction is valid.
[[nodiscard]] Outcome check_protected_inputs(
    bool lab_active, const Digest& chain, std::uint32_t version,
    std::span<const tx::Prevout> inputs, std::span<const tx::Output> outputs,
    std::uint32_t locktime, std::span<const InputAuthorization> authorizations,
    WorkBudget budget, const secp256k1_context* classical,
    const pq::Provider* provider) noexcept;
} // namespace profundus::validation
