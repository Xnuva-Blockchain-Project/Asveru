// SPDX-License-Identifier: MIT
#include "provider.hpp"
#include "protected_tx.hpp"
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>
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
int main(int argc,char** argv) {
    try {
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
        std::cout<<"External vectors and arithmetic contract PASS\n";
    } catch(const std::exception& e) {
        std::cerr<<e.what()<<'\n'; return 1;
    }
}
