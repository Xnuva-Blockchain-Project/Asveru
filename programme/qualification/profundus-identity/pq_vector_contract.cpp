// SPDX-License-Identifier: MIT
#include "provider.hpp"
#include "protected_tx.hpp"
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>
#include <algorithm>
#include <chrono>
#include <thread>
#include <array>
#include <exception>
#include <iomanip>
#include <set>
#include <sstream>
#ifdef PROFUNDUS_TEST_IMPORT_FAULT
#include <openssl/evp.h>
// GNU ld wrapping is restricted to this qualification executable.
// No production API, provider implementation, or consensus rule is changed.
namespace {
bool fail_import = false;
unsigned injected_imports = 0;
}
extern "C" int __real_EVP_PKEY_fromdata(EVP_PKEY_CTX*, EVP_PKEY**, int, OSSL_PARAM[]);
extern "C" int __wrap_EVP_PKEY_fromdata(EVP_PKEY_CTX* ctx, EVP_PKEY** key,
                                      int selection, OSSL_PARAM params[]) {
    if (fail_import) {
        ++injected_imports;
        return 0; // Simulate ambiguous local provider import failure.
    }
    return __real_EVP_PKEY_fromdata(ctx, key, selection, params);
}
#endif

using namespace profundus;
void require(bool ok, const char* reason) {
    if (!ok) throw std::runtime_error(reason);
}
std::vector<std::uint8_t> hex(const std::string& s) {
    if (s=="-") return {};
    require(s.size()%2==0, "hex size");
    std::vector<std::uint8_t> out;
    auto nibble=[](char c)->unsigned {
        if(c>='0'&&c<='9') return c-'0';
        if(c>='a'&&c<='f') return c-'a'+10;
        if(c>='A'&&c<='F') return c-'A'+10;
        throw std::runtime_error("hex character");
    };
    for(std::size_t i=0;i<s.size();i+=2)
        out.push_back(static_cast<std::uint8_t>((nibble(s[i])<<4)|nibble(s[i+1])));
    return out;
}
// Observational resource measurements only, on the existing pinned
// vectors. No timing-dependent correctness or consensus decisions.
using Clock = std::chrono::steady_clock;
struct Probe {
    std::string label;
    std::vector<std::uint8_t> key, msg, sig;
    pq::Result expected;
};
void benchmark(const char* path) {
    std::ifstream f(path);
    require(bool(f),"benchmark vectors unavailable");
    std::vector<Probe> probes;
    std::string label,k,m,s;
    int valid=0;
    while(f>>label>>valid>>k>>m>>s) {
        require(valid==0||valid==1,"unexpected expected result");
        probes.push_back({label,hex(k),hex(m),hex(s),
                          valid?pq::Result::valid:pq::Result::invalid});
    }
    require(f.eof()&&probes.size()==3,"incomplete benchmark vectors");
    constexpr unsigned warm_count=200, cold_count=30;
    auto verify=[&](pq::Provider& provider,const Probe& probe) {
        require(provider.verify(probe.key,probe.msg,probe.sig)==probe.expected,
                "benchmark verification mismatch");
    };
    auto summary=[](const std::string& label,std::vector<double> times) {
        require(!times.empty(),"no timing samples");
        std::sort(times.begin(),times.end());
        const auto p95=(times.size()*95+99)/100-1;
        std::cout<<std::fixed<<std::setprecision(3)
                 <<"BENCH "<<label<<" samples="<<times.size()
                 <<" median_us="<<times[times.size()/2]
                 <<" p95_us="<<times[p95]<<" max_us="<<times.back()<<'\n';
    };
    for(const auto& probe:probes) {
        pq::Provider provider;
        require(provider.ready(),"benchmark provider unavailable");
        for(unsigned i=0;i<10;++i) verify(provider,probe);
        std::vector<double> warm,cold;
        warm.reserve(warm_count); cold.reserve(cold_count);
        for(unsigned i=0;i<warm_count;++i) {
            auto start=Clock::now();
            verify(provider,probe);
            warm.push_back(std::chrono::duration<double,std::micro>(Clock::now()-start).count());
        }
        for(unsigned i=0;i<cold_count;++i) {
            auto start=Clock::now();
            {
                pq::Provider fresh;
                require(fresh.ready(),"fresh provider unavailable");
                verify(fresh,probe);
            }
            cold.push_back(std::chrono::duration<double,std::micro>(Clock::now()-start).count());
        }
        summary(probe.label+"-warm",warm);
        summary(probe.label+"-create-verify-destroy",cold);
    }
    for(unsigned workers:{1U,4U}) {
        std::array<std::exception_ptr,4> errors{};
        const auto start=Clock::now();
        std::vector<std::jthread> threads;
        threads.reserve(workers);
        for(unsigned i=0;i<workers;++i) {
            threads.emplace_back([&,i] {
                try {
                    pq::Provider provider;
                    require(provider.ready(),"worker provider unavailable");
                    for(unsigned j=0;j<warm_count;++j)
                        verify(provider,probes[(i+j)%probes.size()]);
                } catch(...) { errors[i]=std::current_exception(); }
            });
        }
        for(auto& thread:threads) thread.join();
        for(unsigned i=0;i<workers;++i) if(errors[i]) std::rethrow_exception(errors[i]);
        const auto seconds=std::chrono::duration<double>(Clock::now()-start).count();
        require(seconds>0,"invalid observed elapsed time");
        std::cout<<"BENCH mixed-workers="<<workers<<" verifications="<<workers*warm_count
                 <<" elapsed_s="<<seconds<<" observed_per_s="<<workers*warm_count/seconds<<'\n';
    }
    std::cout<<"BENCH COMPLETE (observational only; no consensus limits selected)\n";
}

void expanded(const char* path) {
    pq::Provider provider;
    require(provider.ready(),"expanded provider unavailable");
    std::ifstream f(path);
    require(bool(f),"expanded vectors unavailable");
    std::array<unsigned,3> counts{};
    std::set<std::string> seen;
    std::string line;
    bool recovery_checked=false;
    while(std::getline(f,line)) {
        std::istringstream row(line);
        std::string label,k,m,s,extra;
        int expected=-1;
        require(bool(row>>label>>expected>>k>>m>>s) && !(row>>extra),
                "malformed expanded row");
        require(expected>=0 && expected<=2 && seen.insert(label).second,
                "unexpected or repeated expanded vector");
        const auto key=hex(k),msg=hex(m),sig=hex(s);
        const auto wanted=expected==1?pq::Result::valid:
            expected==0?pq::Result::invalid:pq::Result::malformed;
        const auto actual=provider.verify(key,msg,sig);
        if(actual!=wanted)
            throw std::runtime_error("expanded vector mismatch: "+label+
                " expected="+std::to_string(static_cast<int>(wanted))+
                " actual="+std::to_string(static_cast<int>(actual)));
        ++counts[expected];
        if(expected==1 && !recovery_checked) {
#ifdef PROFUNDUS_TEST_IMPORT_FAULT
            const auto before=injected_imports;
            fail_import=true;
            const auto fault=provider.verify(key,msg,sig);
            fail_import=false;
            require(injected_imports==before+1 && fault==pq::Result::operational_error,
                    "expanded provider fault classification");
#endif
            require(provider.verify(key,msg,sig)==pq::Result::valid,"expanded provider recovery");
            recovery_checked=true;
        }
    }
    require(f.eof() && counts==std::array<unsigned,3>{122,77,7} &&
            recovery_checked && seen.count("nist-40")==1 &&
            seen.count("empty-context-reject-wycheproof-3")==1 &&
            seen.count("empty-context-reject-wycheproof-4")==1,"expanded inventory incomplete");
    std::cout<<"EXPANDED PASS valid="<<counts[1]<<" invalid="<<counts[0]
             <<" malformed="<<counts[2]<<" total="<<seen.size()<<'\n';
#ifdef PROFUNDUS_TEST_IMPORT_FAULT
    require(injected_imports==1,"expanded fault probe missing");
    std::cout<<"EXPANDED import fault and recovery PASS\n";
#endif
}

int main(int argc,char** argv) {
    try {
        if(argc==3 && std::string(argv[1])=="--expanded") {
            expanded(argv[2]);
            return 0;
        }
        if(argc==3 && std::string(argv[1])=="--benchmark") {
            benchmark(argv[2]);
            return 0;
        }
        require(argc==2,"vector path required");
        pq::Provider provider;
        require(provider.ready(),"provider unavailable");
        std::ifstream f(argv[1]);
        require(bool(f),"vector file unavailable");
        std::string label,k,m,s;
        int valid=0, count=0, positives=0, negatives=0;
        while(f>>label>>valid>>k>>m>>s) {
            require(valid==0||valid==1,"unexpected expected result");
            const auto key=hex(k), msg=hex(m), sig=hex(s);
            const auto result=provider.verify(key,msg,sig);
            require(result==(valid?pq::Result::valid:pq::Result::invalid),"external vector mismatch or local provider error");
            if(valid) {
                ++positives;
#ifdef PROFUNDUS_TEST_IMPORT_FAULT
                const auto before = injected_imports;
                fail_import = true;
                const auto fault = provider.verify(key,msg,sig);
                fail_import = false;
                require(injected_imports == before+1,"import failure not injected");
                require(fault == pq::Result::operational_error,"import fault misclassified");
                require(provider.verify(key,msg,sig)==pq::Result::valid,"recovery after import fault");
#endif
                // Deterministic, full-length alternate public keys: these
                // are peer-input probes, not proof of exhaustive coverage.
                for (unsigned variant=0; variant<18; ++variant) {
                    auto altered=key;
                    if (variant<2) {
                        for (auto& b:altered) b=variant==0 ? 0 : 255;
                    } else {
                        altered[(variant-2)*altered.size()/16]^=1;
                    }
                    if (altered==key) continue;
                    require(provider.verify(altered,msg,sig)==pq::Result::invalid,
                            "alternate full-length key did not reject normally");
                }
                auto changed=msg;
                if(changed.empty()) changed.push_back(1); else changed[0]^=1;
                require(provider.verify(key,changed,sig)==pq::Result::invalid,"changed message");
                require(provider.verify(key,msg,sig)==pq::Result::valid,"provider recovery after invalid input");
                require(provider.verify(pq::Bytes(key).first(key.size()-1),msg,sig)==pq::Result::malformed,"short key");
            } else ++negatives;
            ++count;
            std::cout<<label<<" PASS\n";
        }
        require(f.eof()&&count==3&&positives==2&&negatives==1,"incomplete vectors");
        const auto max=std::numeric_limits<std::uint64_t>::max();
        require(tx::charge(3,2,5,13)==13,"exact budget");
        require(!tx::charge(3,2,5,12),"one over budget");
        require(!tx::charge(0,max,2,max),"multiplication overflow");
        require(!tx::charge(max,1,1,max),"addition overflow");
        require(tx::charge(max,0,1,max)==max,"zero protected inputs");
        require(!tx::charge(0,1,0,max),"invalid zero cost");
        require(!tx::charge(9,0,1,8),"invalid existing budget");
        require(tx::charge(*tx::charge(0,2,5,20),2,5,20)==20,"accumulated work");
        std::cout<<"External vectors, alternate-key probes and arithmetic contract PASS\n";
#ifdef PROFUNDUS_TEST_IMPORT_FAULT
        require(injected_imports==2,"incomplete import fault coverage");
        std::cout<<"Injected import failure and recovery contract PASS\n";
#endif
    } catch(const std::exception& e) {
        std::cerr<<e.what()<<'\n'; return 1;
    }
}
