// SPDX-License-Identifier: MIT
#include <node/profundus_adapter.h>
#include <wallet_keys.hpp>
#include <coins.h>
#include <checkqueue.h>
#include <consensus/validation.h>
#include <optional>
#include <vector>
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
    using core_adapter::ClassifyCandidate;
    using D=core_adapter::CandidateDisposition;
    BOOST_CHECK(ClassifyCandidate(check())==D::continue_legacy);
    BOOST_CHECK(ClassifyCandidate(check(false))==D::defer_local);
    const auto unavailable=core_adapter::CheckCandidate(CTransaction(mtx),coins,genesis,
        true,{0,5,5},ctx.get(),nullptr);
    BOOST_CHECK(unavailable.result==validation::Result::local_error);
    BOOST_CHECK(ClassifyCandidate(unavailable.result)==D::defer_local);
    BOOST_CHECK(check(true,{0,5,4})==validation::Result::over_budget);
    mtx.vout[0].nValue--;
    BOOST_CHECK(check()==validation::Result::invalid_signature_or_key);
    mtx.vout[0].nValue++;
    mtx.vin[0].scriptWitness.stack.pop_back();
    BOOST_CHECK(check()==validation::Result::malformed);
    mtx.vin[0].prevout.n=1;
    BOOST_CHECK(check()==validation::Result::malformed);
}

BOOST_AUTO_TEST_CASE(candidate_queue_disposition_contract)
{
    using R=profundus::validation::Result;
    using D=profundus::core_adapter::CandidateDisposition;
    using profundus::core_adapter::ClassifyCandidate;
    using profundus::core_adapter::CombineCandidate;
    // Synthetic completed outcomes only; no live consensus, shared coins
    // view, cryptographic worker or peer state is accessed by these jobs.
    struct Check {
        R input;
        std::optional<D>* slot;
        std::optional<int> operator()() const noexcept {
            *slot=ClassifyCandidate(input);
            // Always drain bounded candidate jobs, rather than returning
            // a first-error sentinel that can hide a local failure.
            return std::nullopt;
        }
    };
    BOOST_CHECK(ClassifyCandidate(R::no_protected_inputs)==D::continue_legacy);
    BOOST_CHECK(ClassifyCandidate(R::protected_inputs_valid)==D::continue_legacy);
    BOOST_CHECK(ClassifyCandidate(R::inactive)==D::defer_local);
    BOOST_CHECK(ClassifyCandidate(R::malformed)==D::reject_candidate);
    BOOST_CHECK(ClassifyCandidate(R::invalid_signature_or_key)==D::reject_candidate);
    BOOST_CHECK(ClassifyCandidate(R::over_budget)==D::reject_candidate);
    BOOST_CHECK(ClassifyCandidate(R::local_error)==D::defer_local);
    BOOST_CHECK(ClassifyCandidate(static_cast<R>(255))==D::defer_local);
    BOOST_CHECK(CombineCandidate(static_cast<D>(255),D::continue_legacy)==D::defer_local);
    const std::array outcomes{R::no_protected_inputs,R::protected_inputs_valid,R::inactive,
        R::malformed,R::invalid_signature_or_key,R::over_budget,R::local_error};
    for (const int workers:{0,3}) {
        CCheckQueue<Check> queue(2,workers);
        // Every ordered pair, repeated with the same queue to detect stale
        // results. Independent slots are read only after Complete joins.
        for (const R a:outcomes) for (const R b:outcomes) {
            std::array<std::optional<D>,2> slots{};
            CCheckQueueControl<Check> control(queue);
            std::vector<Check> work{{a,&slots[0]},{b,&slots[1]}};
            control.Add(std::move(work));
            BOOST_REQUIRE(!control.Complete().has_value());
            BOOST_REQUIRE(slots[0].has_value() && slots[1].has_value());
            const auto combined=CombineCandidate(*slots[0],*slots[1]);
            BOOST_CHECK(combined==CombineCandidate(ClassifyCandidate(a),ClassifyCandidate(b)));
            BOOST_CHECK(combined==CombineCandidate(*slots[1],*slots[0]));
            const bool defer=a==R::local_error || b==R::local_error ||
                             a==R::inactive || b==R::inactive;
            const bool reject=ClassifyCandidate(a)==D::reject_candidate ||
                              ClassifyCandidate(b)==D::reject_candidate;
            BOOST_CHECK(combined==(defer?D::defer_local:reject?D::reject_candidate:D::continue_legacy));
            // Demonstrate the existing native Error channel. This does not
            // alter ConnectBlock, mempool, caching or peer punishment.
            if (combined==D::defer_local) {
                TxValidationState tx_state;
                BlockValidationState block_state;
                tx_state.Error("profundus-candidate-local-error");
                block_state.Error("profundus-candidate-local-error");
                BOOST_CHECK(tx_state.IsError() && !tx_state.IsInvalid());
                BOOST_CHECK(block_state.IsError() && !block_state.IsInvalid());
            }
        }
    }
}
BOOST_AUTO_TEST_SUITE_END()
