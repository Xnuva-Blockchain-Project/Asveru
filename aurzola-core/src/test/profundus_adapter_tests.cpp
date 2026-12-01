// SPDX-License-Identifier: MIT
#include <node/profundus_adapter.h>
#include <wallet_keys.hpp>
#include <coins.h>
#include <primitives/transaction.h>
#include <test/util/setup_common.h>
#include <openssl/crypto.h>
#include <openssl/rand.h>
#include <boost/test/unit_test.hpp>
#include <memory>

BOOST_FIXTURE_TEST_SUITE(profundus_adapter_tests, BasicTestingSetup)
BOOST_AUTO_TEST_CASE(native_coins_view_recovery_and_spend)
{
    using namespace profundus;
    struct WrappingKey {
        std::array<std::uint8_t,32> bytes{};
        ~WrappingKey(){OPENSSL_cleanse(bytes.data(),bytes.size());}
    } wrapping;
    BOOST_REQUIRE(RAND_priv_bytes(wrapping.bytes.data(),32)==1);
    uint256 genesis{}, txid{};
    genesis.begin()[0]=7;
    txid.begin()[0]=9;
    tx::Digest chain{}, raw_txid{};
    std::copy(genesis.begin(),genesis.end(),chain.begin());
    std::copy(txid.begin(),txid.end(),raw_txid.begin());
    const auto created=wallet::generate(chain,wrapping.bytes);
    BOOST_REQUIRE(created.has_value());
    const auto& commitment=created->public_pair.commitment;
    std::array<std::uint8_t,34> fixture{};
    fixture[0]=validation::FIXTURE_MARKER;fixture[1]=32;
    std::copy(commitment.begin(),commitment.end(),fixture.begin()+2);
    const CScript previous_script(fixture.begin(),fixture.end());
    const COutPoint outpoint(Txid::FromUint256(txid),0);
    CCoinsView base;
    CCoinsViewCache coins(&base);
    coins.AddCoin(outpoint,Coin{CTxOut{1000,previous_script},1,false},false);
    CMutableTransaction mtx;
    mtx.version=2;mtx.nLockTime=0;
    mtx.vin.emplace_back(outpoint);
    mtx.vin[0].nSequence=1;
    const std::array<std::uint8_t,1> destination{0x51};
    mtx.vout.emplace_back(900,CScript(destination.begin(),destination.end()));
    const std::array prevouts{tx::Prevout{raw_txid,0,1000,fixture,1}};
    const std::array outputs{tx::Output{900,destination}};
    tx::Digest digest{},spending{};
    BOOST_REQUIRE(tx::transaction_commitment(chain,2,prevouts,outputs,0,digest)==tx::Result::ok);
    BOOST_REQUIRE(tx::spending_commitment(digest,0,1,spending)==tx::Result::ok);
    const auto witness=wallet::sign_candidate(chain,commitment,spending,wrapping.bytes,created->encrypted);
    BOOST_REQUIRE(witness.has_value());
    const auto parsed=tx::parse_witness(*witness);
    BOOST_REQUIRE(parsed.has_value());
    for(const auto item:{parsed->classical_key,parsed->pq_key,parsed->classical_signature,parsed->pq_signature})
        mtx.vin[0].scriptWitness.stack.emplace_back(item.begin(),item.end());
    std::unique_ptr<secp256k1_context,decltype(&secp256k1_context_destroy)>
        ctx(secp256k1_context_create(SECP256K1_CONTEXT_NONE),secp256k1_context_destroy);
    pq::Provider provider;
    BOOST_REQUIRE(ctx && provider.ready());
    auto check=[&](bool active=true,validation::WorkBudget budget={0,5,5}){
        return core_adapter::CheckCandidate(CTransaction(mtx),coins,genesis,active,budget,ctx.get(),&provider).result;
    };
    BOOST_CHECK(check()==validation::Result::protected_inputs_valid);
    BOOST_CHECK(check(false)==validation::Result::inactive);
    BOOST_CHECK(check(true,{0,5,4})==validation::Result::over_budget);
    mtx.vout[0].nValue--;
    BOOST_CHECK(check()==validation::Result::invalid_signature_or_key);
    mtx.vout[0].nValue++;
    mtx.vin[0].scriptWitness.stack.pop_back();
    BOOST_CHECK(check()==validation::Result::malformed);
    mtx.vin[0].prevout.n=1;
    BOOST_CHECK(check()==validation::Result::malformed);
}
BOOST_AUTO_TEST_SUITE_END()
