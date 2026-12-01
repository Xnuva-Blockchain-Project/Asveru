// SPDX-License-Identifier: MIT
#pragma once
// Research-only. Not a wire format, wallet API, or consensus verifier.
#include "quantumshield/verify.hpp"
#include <secp256k1.h>
#include <secp256k1_extrakeys.h>
#include <secp256k1_schnorrsig.h>
#include <array>
#include <stdexcept>
#include <string_view>
#include <vector>

namespace profundus_lab {
using quantumshield::Bytes;
using quantumshield::Result;
using Commitment = std::array<std::uint8_t, 32>;

// Lab commitments are synthetic. A future chain adapter MUST independently
// derive them, authenticate the previous output's key commitment, and enforce
// activation, resource bounds and consensus error semantics.
inline std::vector<std::uint8_t> transcript(const Commitment& chain,
    const Commitment& spending, Bytes schnorr_key, Bytes ml_key)
{
    if (schnorr_key.size() != 32 || ml_key.size() != 1952)
        throw std::invalid_argument("candidate key size");
    constexpr std::string_view domain = "XNUVA-PRF-LAB-SCHNORR-MLDSA65-V1";
    std::vector<std::uint8_t> out;
    out.reserve(domain.size() + 64 + 32 + 1952);
    out.insert(out.end(), domain.begin(), domain.end());
    out.insert(out.end(), chain.begin(), chain.end());
    out.insert(out.end(), spending.begin(), spending.end());
    out.insert(out.end(), schnorr_key.begin(), schnorr_key.end());
    out.insert(out.end(), ml_key.begin(), ml_key.end());
    return out;
}

[[nodiscard]] inline Result verify_candidate(
    const secp256k1_context* classical,
    const quantumshield::VerificationProvider* pq,
    const Commitment& chain, const Commitment& spending,
    Bytes schnorr_key, Bytes schnorr_signature, Bytes ml_key,
    Bytes ml_signature) noexcept
{
    if (schnorr_key.size() != 32 || schnorr_signature.size() != 64 ||
        ml_key.size() != 1952 || ml_signature.size() != 3309)
        return Result::malformed;
    if (!classical || !pq) return Result::unsupported;
    try {
        secp256k1_xonly_pubkey key;
        if (!secp256k1_xonly_pubkey_parse(classical, &key, schnorr_key.data()))
            return Result::invalid;
        const auto message = transcript(chain, spending, schnorr_key, ml_key);
        if (!secp256k1_schnorrsig_verify(classical, schnorr_signature.data(),
                message.data(), message.size(), &key))
            return Result::invalid;
        return quantumshield::verify(pq, quantumshield::Algorithm::ml_dsa_65,
            ml_key, message, ml_signature);
    } catch (...) {
        return Result::provider_error;
    }
}
} // namespace profundus_lab
