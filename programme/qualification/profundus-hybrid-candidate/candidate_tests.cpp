// SPDX-License-Identifier: MIT
#include "candidate.hpp"
#include "quantumshield/openssl_provider.hpp"
#include <openssl/core_names.h>
#include <openssl/evp.h>
#include <cstdlib>
#include <iostream>
#include <memory>

using namespace profundus_lab;
namespace {
void require(bool ok, const char* label) {
    if (!ok) { std::cerr << label << '\n'; std::exit(1); }
}
using Key = std::unique_ptr<EVP_PKEY, decltype(&EVP_PKEY_free)>;
using KeyCtx = std::unique_ptr<EVP_PKEY_CTX, decltype(&EVP_PKEY_CTX_free)>;
using Md = std::unique_ptr<EVP_MD_CTX, decltype(&EVP_MD_CTX_free)>;

struct Fault final : quantumshield::VerificationProvider {
    bool supports(quantumshield::Algorithm a) const noexcept override {
        return a == quantumshield::Algorithm::ml_dsa_65;
    }
    Result verify(quantumshield::Algorithm, Bytes, Bytes, Bytes) const override {
        return Result::provider_error;
    }
};

Key generate() {
    KeyCtx ctx(EVP_PKEY_CTX_new_from_name(nullptr, "ML-DSA-65", "provider=default"), EVP_PKEY_CTX_free);
    require(bool(ctx) && EVP_PKEY_keygen_init(ctx.get()) == 1, "ML keygen init");
    EVP_PKEY* raw = nullptr;
    const int rc = EVP_PKEY_generate(ctx.get(), &raw);
    Key key(raw, EVP_PKEY_free);
    require(rc == 1 && bool(key), "ML keygen");
    return key;
}
std::vector<std::uint8_t> public_key(const Key& key) {
    std::vector<std::uint8_t> out(1952);
    std::size_t n = 0;
    require(EVP_PKEY_get_octet_string_param(key.get(), OSSL_PKEY_PARAM_PUB_KEY,
        out.data(), out.size(), &n) == 1 && n == out.size(), "ML public key");
    return out;
}
std::vector<std::uint8_t> sign(const Key& key, Bytes msg) {
    Md md(EVP_MD_CTX_new(), EVP_MD_CTX_free);
    require(bool(md) && EVP_DigestSignInit_ex(md.get(), nullptr, nullptr, nullptr,
        "provider=default", key.get(), nullptr) == 1, "ML sign init");
    std::vector<std::uint8_t> out(3309);
    std::size_t n = out.size();
    require(EVP_DigestSign(md.get(), out.data(), &n, msg.data(), msg.size()) == 1 &&
        n == out.size(), "ML sign");
    return out;
}
} // namespace

int main() {
    // Public, disposable test secret. NEVER use this key for funds.
    std::array<std::uint8_t, 32> secret{};
    secret.back() = 1;
    std::unique_ptr<secp256k1_context, decltype(&secp256k1_context_destroy)>
        ctx(secp256k1_context_create(SECP256K1_CONTEXT_NONE), secp256k1_context_destroy);
    require(bool(ctx), "secp context");
    secp256k1_keypair pair;
    secp256k1_xonly_pubkey pub;
    std::array<std::uint8_t, 32> classical_pub{};
    std::array<std::uint8_t, 64> classical_sig{};
    require(secp256k1_keypair_create(ctx.get(), &pair, secret.data()) == 1, "keypair");
    require(secp256k1_keypair_xonly_pub(ctx.get(), &pub, nullptr, &pair) == 1, "xonly key");
    require(secp256k1_xonly_pubkey_serialize(ctx.get(), classical_pub.data(), &pub) == 1, "serialize");
    quantumshield::OpenSslProvider pq;
    require(pq.supports(quantumshield::Algorithm::ml_dsa_65), "ML provider required");
    const auto ml = generate();
    const auto ml_pub = public_key(ml);
    Commitment chain{}, spending{};
    chain[0] = 7; spending[0] = 9;
    const auto msg = transcript(chain, spending, classical_pub, ml_pub);
    require(secp256k1_schnorrsig_sign_custom(ctx.get(), classical_sig.data(),
        msg.data(), msg.size(), &pair, nullptr) == 1, "classical sign");
    auto ml_sig = sign(ml, msg);
    auto run = [&] { return verify_candidate(ctx.get(), &pq, chain, spending,
        classical_pub, classical_sig, ml_pub, ml_sig); };
    require(run() == Result::valid, "real AND roundtrip");
    classical_sig[0] ^= 1;
    require(run() == Result::invalid, "classical mutation");
    classical_sig[0] ^= 1;
    ml_sig[0] ^= 1;
    require(run() != Result::valid, "ML mutation");
    ml_sig[0] ^= 1;
    chain[0] ^= 1;
    require(run() != Result::valid, "chain binding");
    chain[0] ^= 1;
    spending[0] ^= 1;
    require(run() != Result::valid, "spending binding");
    spending[0] ^= 1;
    const auto other = generate();
    const auto other_pub = public_key(other);
    const auto other_msg = transcript(chain, spending, classical_pub, other_pub);
    const auto other_sig = sign(other, other_msg);
    require(verify_candidate(ctx.get(), &pq, chain, spending, classical_pub,
        classical_sig, other_pub, other_sig) == Result::invalid, "substituted valid PQ key and signature");
    require(verify_candidate(ctx.get(), nullptr, chain, spending, classical_pub,
        classical_sig, ml_pub, ml_sig) == Result::unsupported, "no classical-only fallback");
    require(verify_candidate(nullptr, &pq, chain, spending, classical_pub,
        classical_sig, ml_pub, ml_sig) == Result::unsupported, "no PQ-only fallback");
    Fault fault;
    require(verify_candidate(ctx.get(), &fault, chain, spending, classical_pub,
        classical_sig, ml_pub, ml_sig) == Result::provider_error, "fault preserved");
    ml_sig.push_back(0);
    require(run() == Result::malformed, "suffix rejected");
    ml_sig.pop_back();
    ml_sig.pop_back();
    require(run() == Result::malformed, "truncation rejected");
}
