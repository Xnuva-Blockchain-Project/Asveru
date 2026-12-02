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
#ifdef PROFUNDUS_TEST_QUEUED_IMPORT_FAULT
#include <atomic>
#include <openssl/core_names.h>
#include <openssl/evp.h>
#include <openssl/params.h>
namespace {
// Enabled only around the isolated candidate fixture; the owning scope
// ends after the adapter joins every queued job.
std::atomic<bool> fail_pq_import{false};
std::atomic<unsigned> injected_pq_imports{0};
struct ImportFaultScope {
    ImportFaultScope() { injected_pq_imports.store(0); fail_pq_import.store(true); }
    ~ImportFaultScope() { fail_pq_import.store(false); }
};
}
extern "C" int __real_EVP_PKEY_fromdata(EVP_PKEY_CTX*,EVP_PKEY**,int,OSSL_PARAM[]);
extern "C" int __wrap_EVP_PKEY_fromdata(EVP_PKEY_CTX* ctx,EVP_PKEY** key,int selection,OSSL_PARAM params[]) {
    if(fail_pq_import.load() && ctx && params &&
       EVP_PKEY_CTX_is_a(ctx,"ML-DSA-65") && selection==EVP_PKEY_PUBLIC_KEY) {
        const auto* p=OSSL_PARAM_locate_const(params,OSSL_PKEY_PARAM_PUB_KEY);
        if(p && p->data_size==profundus::pq::PUBLIC_KEY_BYTES) {
            ++injected_pq_imports;
            return 0;
        }
    }
    return __real_EVP_PKEY_fromdata(ctx,key,selection,params);
}
#endif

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

    // Extend the existing authenticated fixture: two protected prevouts
    // with distinct spending transcripts, exercising two real crypto jobs.
    uint256 txid2=txid;
    txid2.begin()[0]=10;
    tx::Digest raw_txid2{};
    std::copy(txid2.begin(),txid2.end(),raw_txid2.begin());
    const COutPoint outpoint2(Txid::FromUint256(txid2),0);
    coins.AddCoin(outpoint2,Coin{CTxOut{1000,previous_script},1,false},false);
    CMutableTransaction two=mtx;
    two.vin.emplace_back(outpoint2);
    two.vin[1].nSequence=2;
    two.vout[0].nValue=1900;
    const std::array two_prevouts{tx::Prevout{raw_txid,0,1000,fixture,1},
                                 tx::Prevout{raw_txid2,0,1000,fixture,2}};
    const std::array two_outputs{tx::Output{1900,destination}};
    tx::Digest two_digest{};
    BOOST_REQUIRE(tx::transaction_commitment(chain,2,two_prevouts,two_outputs,0,two_digest)==tx::Result::ok);
    for(std::uint32_t i=0;i<2;++i) {
        tx::Digest bound{};
        BOOST_REQUIRE(tx::spending_commitment(two_digest,i,2,bound)==tx::Result::ok);
        const auto signed_input=wallet::sign_candidate(chain,commitment,bound,wrapping.bytes,created->encrypted);
        BOOST_REQUIRE(signed_input.has_value());
        const auto fields=tx::parse_witness(*signed_input);
        BOOST_REQUIRE(fields.has_value());
        auto& stack=two.vin[i].scriptWitness.stack;
        stack.clear();
        for(const auto item:{fields->classical_key,fields->pq_key,fields->classical_signature,fields->pq_signature})
            stack.emplace_back(item.begin(),item.end());
    }
    using R=validation::Result;
    for(const int workers:{0,3}) {
        core_adapter::CandidateQueue queue(2,workers);
        auto run=[&](validation::WorkBudget budget={0,5,10},bool queued=true,bool active=true) {
            return core_adapter::CheckCandidate(CTransaction(two),coins,genesis,active,budget,
                queued?nullptr:ctx.get(),queued?nullptr:&provider,queued?&queue:nullptr);
        };
        const auto valid=run();
        BOOST_CHECK(valid.result==R::protected_inputs_valid && valid.charged==10);
        const auto sync=run({0,5,10},false);
        BOOST_CHECK(sync.result==valid.result && sync.charged==valid.charged);

#ifdef PROFUNDUS_TEST_QUEUED_IMPORT_FAULT
        // Both genuine hybrid checks encounter the injected local import
        // failure. Check exact invocation count, budget and recovery.
        {
            ImportFaultScope fault;
            const auto result=run();
            BOOST_CHECK(result.result==R::local_error && result.charged==10);
            BOOST_CHECK_EQUAL(injected_pq_imports.load(),2U);
        }
        BOOST_CHECK(run().result==R::protected_inputs_valid);
        // A classical mismatch in one input and local provider failure in
        // the other: never collapse this to a peer-invalid candidate.
        for(unsigned i=0;i<2;++i) {
            two.vin[i].scriptWitness.stack[2][0]^=1;
            {
                ImportFaultScope fault;
                const auto result=run();
                BOOST_CHECK(result.result==R::local_error && result.charged==10);
                BOOST_CHECK_EQUAL(injected_pq_imports.load(),1U);
            }
            two.vin[i].scriptWitness.stack[2][0]^=1;
            BOOST_CHECK(run().result==R::protected_inputs_valid);
        }
        // Over-budget must reject before any provider import.
        {
            ImportFaultScope fault;
            const auto result=run({0,5,9});
            BOOST_CHECK(result.result==R::over_budget && result.charged==0);
            BOOST_CHECK_EQUAL(injected_pq_imports.load(),0U);
        }
#endif

        BOOST_CHECK(run({0,5,9}).result==R::over_budget);
        BOOST_CHECK(run({0,5,10},true,false).result==R::inactive);
        // Corrupt each classical signature independently, then restore.
        for(unsigned i=0;i<2;++i) {
            two.vin[i].scriptWitness.stack[2][0]^=1;
            BOOST_CHECK(run().result==R::invalid_signature_or_key);
            BOOST_CHECK(run({0,5,10},false).result==R::invalid_signature_or_key);
            two.vin[i].scriptWitness.stack[2][0]^=1;
            BOOST_CHECK(run().result==R::protected_inputs_valid);
        }
        // Wrong PQ signature also fails, without contaminating the queue.
        two.vin[1].scriptWitness.stack[3][0]^=1;
        BOOST_CHECK(run().result==R::invalid_signature_or_key);
        two.vin[1].scriptWitness.stack[3][0]^=1;
        BOOST_CHECK(run().result==R::protected_inputs_valid);
        two.vout[0].nValue--;
        BOOST_CHECK(run().result==R::invalid_signature_or_key);
        two.vout[0].nValue++;
        BOOST_CHECK(run().result==R::protected_inputs_valid);
    }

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
