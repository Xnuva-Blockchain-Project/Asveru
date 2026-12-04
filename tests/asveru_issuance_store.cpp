#include "asveru/issuance_store.hpp"
#include <cstdlib>
#include <filesystem>
#include <iostream>
using namespace asveru::experimental;
void require(bool ok,const char* label){
    if(!ok){std::cerr<<"FAIL: "<<label<<'\n';std::exit(1);}
    std::cout<<"PASS: "<<label<<'\n';
}
int main(int argc,char** argv){
    if(argc!=2||std::filesystem::exists(argv[1])) return 2;
    const std::string path=argv[1],a(64,'a'),b(64,'b'),c(64,'c'),d(64,'d'),e(64,'e');
    const RewardContext pow{RewardKind::work,0,500000000,3,8,0,0};
    const RewardContext pos{RewardKind::stake,0,500000000,3,0,100,108};
    {
        IssuanceStore s(path);
        require(!s.tip(),"empty database");
        require(!s.connect(b,a,101,pow),"unanchored connect rejected");
        require(!s.initialise({a,100,issuance_cap+1}),"invalid anchor rejected");
        require(s.initialise({a,100,issuance_cap-10}),"synthetic anchor");
        require(!s.initialise({e,100,0}),"anchor replacement rejected");
        require(s.connect(b,a,101,pow),"PoW connected");
        require(s.tip()->issued==issuance_cap-5,"caller cannot override persisted issuance");
        require(!s.connect(c,a,102,pos),"wrong parent rejected");
        require(!s.connect(c,b,103,pos),"wrong height rejected");
        require(s.connect(c,b,102,pos),"PoS connected");
        require(s.tip()->issued==issuance_cap,"combined budget exhausted");
        require(!s.connect(d,c,103,pow),"over-cap write rejected");
        require(s.tip()->id==c&&s.tip()->issued==issuance_cap,"failed connect preserves tip");
    }
    {
        IssuanceStore s(path);
        require(s.tip()->id==c&&s.tip()->issued==issuance_cap,"restart retains tip and issuance");
        require(!s.disconnect(b),"non-tip rollback rejected");
        require(s.disconnect(c)&&s.tip()->id==b&&s.tip()->issued==issuance_cap-5,"disconnect restores prior budget");
        require(s.disconnect(b)&&s.tip()->id==a&&s.tip()->issued==issuance_cap-10,"two-block reorganisation");
        require(!s.disconnect(a),"cannot cross audited anchor");
        require(s.connect(d,a,101,pos)&&s.connect(e,d,102,pow),"alternate branch PoS then PoW");
        require(s.tip()->id==e&&s.tip()->issued==issuance_cap,"alternate branch exhausts shared cap");
    }
    {
        IssuanceStore s(path);
        require(s.tip()->id==e&&s.tip()->height==102&&s.tip()->issued==issuance_cap,"reorganised tip survives second restart");
    }
    std::filesystem::remove(path);
}
