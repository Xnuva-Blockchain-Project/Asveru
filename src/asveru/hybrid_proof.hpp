// SPDX-License-Identifier: MIT
#pragma once
#include <xnuva/host.hpp>
#include <xnuva_randomx/engine.h>
#include <consensus/pow/transition.h>
#include <array>
#include <memory>
#include <optional>
namespace asveru::experimental {
using Hash = xnuva::pos::Hash;
using Header = std::array<std::byte,80>;
// Host is the future native chainstate adapter, not a network-facing interface.
// Parent, height and proof classification must come from validated chain context.
struct PowHost {
    virtual ~PowHost() = default;
    virtual std::optional<Hash> ancestor(const Hash& parent, int height) const = 0;
    virtual bool legacy_scrypt(const Header&, const Hash& parent, int height) const = 0;
    virtual bool verify_pow_digest(const Header&, const Hash& parent, int height,
                                   const Hash& raw_digest) const = 0;
};
struct Transition {
    int activation = -1;
    int epoch = 0;
};
enum class ProofResult { rejected, legacy_pow, randomx_pow, stake };
// Success means only the selected proof check passed; NEVER full block acceptance.
class ProofAdapter {
    std::optional<Hash> seed_;
    std::unique_ptr<xnuva::randomx_foundation::LightHasher> hasher_;
public:
    // Per-validation-worker instance; never share across threads.
    ProofResult pow(const PowHost& host, const Header& header, const Hash& parent,
                    int height, Transition policy) {
        using namespace xnuva::consensus_pow;
        const auto algorithm = SelectPoWAlgorithm(height,policy.activation,policy.epoch);
        if (!algorithm) return ProofResult::rejected;
        if (*algorithm == PoWAlgorithm::Scrypt)
            return host.legacy_scrypt(header,parent,height) ? ProofResult::legacy_pow : ProofResult::rejected;
        const auto sh = RandomXSeedHeight(height,policy.activation,policy.epoch);
        if (!sh) return ProofResult::rejected;
        const auto seed = host.ancestor(parent,static_cast<int>(*sh));
        if (!seed) return ProofResult::rejected;
        if (!hasher_ || seed_ != seed) {
            hasher_.reset(); seed_.reset();
            hasher_ = std::make_unique<xnuva::randomx_foundation::LightHasher>(std::as_bytes(std::span(*seed)));
            seed_ = seed;
        }
        return host.verify_pow_digest(header,parent,height,hasher_->Hash80ByteHeader(header))
            ? ProofResult::randomx_pow : ProofResult::rejected;
    }
    ProofResult stake(const xnuva::pos::Host& host, const xnuva::pos::StakeContext& c) const {
        return xnuva::pos::check_candidate(host,c)==xnuva::pos::StakeResult::accepted
            ? ProofResult::stake : ProofResult::rejected;
    }
};
}
