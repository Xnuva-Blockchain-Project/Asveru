// SPDX-License-Identifier: MIT
#include <consensus/asveru_hybrid_target.h>
#include <boost/test/unit_test.hpp>
#include <array>
#include <optional>
using namespace asveru::consensus;

BOOST_AUTO_TEST_SUITE(asveru_hybrid_target_tests)
BOOST_AUTO_TEST_CASE(historical_mixed_ancestry)
{
    constexpr uint32_t bits = 0x1d00ffff;
    constexpr uint32_t time = 1739372000;
    const auto limit = xnuva::pos::decode_compact(0x1e0fffff);
    const HybridTargetPolicy policy{limit,limit,limit,120,120,3600,
                                   1739371451,1739371452,1739371453,false,false};
    std::array<CBlockIndex,5> chain;
    for (size_t i=0;i<chain.size();++i) {
        chain[i].nHeight = static_cast<int>(i);
        chain[i].nBits = bits;
        chain[i].nTime = time+static_cast<uint32_t>((i/2)*120+(i%2)*30);
        if (i) chain[i].pprev = &chain[i-1];
    }
    const auto resolve=[](const CBlockIndex& p)->std::optional<ProofKind> {
        return p.nHeight%2 ? ProofKind::work : ProofKind::stake;
    };
    const auto work=next_hybrid_target(&chain[4],ProofKind::work,policy,resolve);
    const auto stake=next_hybrid_target(&chain[4],ProofKind::stake,policy,resolve);
    BOOST_REQUIRE(work);
    BOOST_REQUIRE(stake);
    BOOST_CHECK_EQUAL(*work,bits);
    BOOST_CHECK_EQUAL(*stake,bits);
    const auto genesis=next_hybrid_target(nullptr,ProofKind::work,policy,resolve);
    BOOST_REQUIRE(genesis);
    BOOST_CHECK_EQUAL(*genesis,0x1e0fffffU);
    BOOST_CHECK(!next_hybrid_target(nullptr,ProofKind::stake,policy,resolve));
    const auto initial=next_hybrid_target(&chain[1],ProofKind::stake,policy,resolve);
    BOOST_REQUIRE(initial);
    BOOST_CHECK_EQUAL(*initial,0x1e0fffffU);
    const auto unknown=[](const CBlockIndex& p)->std::optional<ProofKind> {
        if(p.nHeight==4) return {};
        return p.nHeight%2 ? ProofKind::work : ProofKind::stake;
    };
    BOOST_CHECK(!next_hybrid_target(&chain[4],ProofKind::work,policy,unknown));
    auto fixed=policy;
    fixed.no_pos_retarget=true;
    chain[4].nTime+=3600;
    const auto fixed_stake=next_hybrid_target(&chain[4],ProofKind::stake,fixed,resolve);
    BOOST_REQUIRE(fixed_stake);
    BOOST_CHECK_EQUAL(*fixed_stake,bits);
    const auto adjusted=next_hybrid_target(&chain[4],ProofKind::stake,policy,resolve);
    BOOST_REQUIRE(adjusted);
    BOOST_CHECK_GT(*adjusted,bits);
    BOOST_CHECK(!policy.v2(1739371452));
    BOOST_CHECK(policy.v2(1739371453));
    BOOST_CHECK(!policy.v3(1739371453));
    BOOST_CHECK(policy.v3(1739371454));
}
BOOST_AUTO_TEST_SUITE_END()
